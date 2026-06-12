"""Cross-cutting analytical methods over the EntoTech corpus.

These are the portfolio-level methods that combine sectors: composite risk scoring,
risk-adjusted capital allocation, corpus-level Monte-Carlo projection, and a
CAGR-vs-logistic projection comparison. All inputs come from the corpus (which
sources them from YAML); this module holds only calculations.
"""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import networkx as nx
import numpy as np

from . import projections as pj
from . import visualization_scholarship as vs
from .config import load_yaml
from .corpus import HORIZON_YEARS, EntoTechCorpus
from .evidence import EvidenceRecord
from .methodology import (
    BASE_YEAR,
)
from .methodology import (
    CONFIDENCE_RANK as _CONFIDENCE_RANK,
)
from .methodology import (
    CONFIDENCE_RISK as _CONFIDENCE_RISK,
)
from .methodology import (
    DILIGENCE_GATE_TOPICS as _DILIGENCE_GATE_TOPICS,
)
from .methodology import (
    EVIDENCE_MIN_HIGH_CONFIDENCE_PER_SECTOR as _EVIDENCE_MIN_HIGH_CONFIDENCE_PER_SECTOR,
)
from .methodology import (
    EVIDENCE_MIN_RECORDS_PER_SECTOR as _EVIDENCE_MIN_RECORDS_PER_SECTOR,
)
from .methodology import (
    EVIDENCE_MIN_SOURCE_TYPES_PER_SECTOR as _EVIDENCE_MIN_SOURCE_TYPES_PER_SECTOR,
)
from .methodology import (
    EVIDENCE_MIN_TOPICS_PER_SECTOR as _EVIDENCE_MIN_TOPICS_PER_SECTOR,
)
from .methodology import (
    MATURITY_WEIGHT_DEFAULT as _MATURITY_WEIGHT_DEFAULT,
)
from .methodology import (
    MAX_WEIGHT_DEFAULT as _MAX_WEIGHT_DEFAULT,
)
from .methodology import (
    ONE_PCT_SHOCK as _ONE_PCT_SHOCK,
)
from .methodology import (
    RECALIBRATION_DECISIONS as _RECALIBRATION_DECISIONS,
)
from .methodology import (
    RETURN_CEILING_DEFAULT as _RETURN_CEILING_DEFAULT,
)
from .methodology import (
    RETURN_WEIGHT_DEFAULT as _RETURN_WEIGHT_DEFAULT,
)
from .methodology import (
    RISK_EPS as _RISK_EPS,
)
from .methodology import (
    RISK_FLOOR_DEFAULT as _RISK_FLOOR_DEFAULT,
)
from .methodology import (
    SATURATION_HORIZON_YEAR as _SATURATION_HORIZON_YEAR,
)
from .methodology import (
    SOURCE_STALE_AFTER_DAYS as _SOURCE_STALE_AFTER_DAYS,
)
from .methodology import (
    SOURCE_TYPE_RANK as _SOURCE_TYPE_RANK,
)
from .project_paths import RECALIBRATION_DECISIONS_YAML, SECTOR_DEPTH_YAML
from .provenance import parse_metric

SECTOR_DEPTH_TOP_KEYS = {"meta", "thresholds", "fermi_model_sector_links"}


@dataclass(frozen=True)
class SectorRiskReturn:
    """Per-sector risk/return profile used by portfolio analysis."""

    sector_id: str
    name: str
    market_2024_musd: float
    return_cagr: float
    maturity_risk: float  # (9 - TRL)/8 in [0,1]
    confidence_risk: float  # from the market metric's provenance confidence
    risk: float  # composite in [0,1]
    weighting_risk: float  # max(risk, risk_floor): the risk actually used for weighting

    @property
    def return_per_risk(self) -> float:
        return self.return_cagr / self.risk if self.risk > 0 else float("inf")


def sector_risk_return(
    corpus: EntoTechCorpus,
    *,
    maturity_weight: float = _MATURITY_WEIGHT_DEFAULT,
    risk_floor: float = _RISK_FLOOR_DEFAULT,
) -> list[SectorRiskReturn]:
    """Compute a composite risk/return profile for every sector.

    Risk = ``maturity_weight`` * maturity_risk + (1-w) * confidence_risk, both in
    [0,1]. Return = sector CAGR. ``maturity_weight`` is tunable.

    ``risk_floor`` is the irreducible execution+market risk no venture escapes; the
    ``weighting_risk`` field is ``max(composite_risk, risk_floor)`` and is what
    risk-adjusted weighting divides by, so a near-zero-risk sector cannot acquire an
    unbounded return/risk ratio.
    """
    if not 0.0 <= maturity_weight <= 1.0:
        raise ValueError("maturity_weight must be in [0, 1]")
    if risk_floor < 0.0:
        raise ValueError("risk_floor must be >= 0")
    out: list[SectorRiskReturn] = []
    for s in corpus.sectors:
        maturity_risk = (9 - s.trl) / 8.0
        conf = s.market_size_2024_metric.provenance.confidence
        confidence_risk = _CONFIDENCE_RISK[conf]
        risk = maturity_weight * maturity_risk + (1 - maturity_weight) * confidence_risk
        out.append(
            SectorRiskReturn(
                sector_id=s.id,
                name=s.name,
                market_2024_musd=s.market_size_2024,
                return_cagr=s.cagr,
                maturity_risk=maturity_risk,
                confidence_risk=confidence_risk,
                risk=risk,
                weighting_risk=max(risk, risk_floor),
            )
        )
    return out


def _water_fill_cap(weights: dict[str, float], max_weight: float) -> dict[str, float]:
    """Cap each weight at ``max_weight`` and redistribute the excess proportionally.

    Iterative water-filling: weights above the cap are clamped to the cap; the freed
    mass is shared among the still-uncapped weights in proportion to their current
    value, repeating until no weight exceeds the cap. Input weights sum to 1; output
    sums to 1. Requires ``max_weight >= 1/N`` (else no feasible capped allocation
    sums to 1).
    """
    n = len(weights)
    if n == 0:
        return {}
    if max_weight < 1.0 / n - 1e-12:
        raise ValueError(
            f"max_weight {max_weight} too small: cannot sum to 1 across {n} sectors "
            f"(need max_weight >= 1/N = {1.0 / n:.4f})"
        )
    w = dict(weights)
    capped: set[str] = set()
    for _ in range(n + 1):  # at most N rounds can newly cap a sector; +1 guard
        over = {k for k, v in w.items() if v > max_weight + 1e-12 and k not in capped}
        if not over:
            break
        excess = sum(w[k] - max_weight for k in over)
        for k in over:
            w[k] = max_weight
            capped.add(k)
        free = {k: w[k] for k in w if k not in capped}
        free_total = sum(free.values())
        if free_total <= 0:  # everything capped; remaining excess distributes evenly
            for k in w:
                w[k] += excess / n
            break
        for k in free:
            w[k] += excess * (free[k] / free_total)
    total = sum(w.values())
    return {k: v / total for k, v in w.items()}


def portfolio_allocation(
    corpus: EntoTechCorpus,
    *,
    method: str = "risk_adjusted",
    maturity_weight: float = _MATURITY_WEIGHT_DEFAULT,
    risk_floor: float = _RISK_FLOOR_DEFAULT,
    max_weight: float = _MAX_WEIGHT_DEFAULT,
) -> dict[str, float]:
    """Return capital weights (summing to 1) across sectors.

    Methods:
      - ``risk_adjusted``: weight ∝ return / ``weighting_risk`` (Sharpe-like; rewards
        growth per unit of risk). ``weighting_risk`` = ``max(composite_risk,
        risk_floor)`` — the additive irreducible-risk floor keeps a near-zero-risk
        sector from acquiring an unbounded ratio. Raw weights are then capped at
        ``max_weight`` via iterative water-filling (excess redistributed
        proportionally) and renormalized to sum 1.
      - ``equal``: uniform weights.
      - ``market_cap``: weight ∝ 2024 market size.

    ``max_weight`` and ``risk_floor`` apply to the ``risk_adjusted`` policy.
    """
    rr = sector_risk_return(corpus, maturity_weight=maturity_weight, risk_floor=risk_floor)
    if method == "equal":
        raw = {x.sector_id: 1.0 for x in rr}
    elif method == "market_cap":
        raw = {x.sector_id: x.market_2024_musd for x in rr}
    elif method == "risk_adjusted":
        raw = {x.sector_id: x.return_cagr / max(x.weighting_risk, _RISK_EPS) for x in rr}
    else:
        raise ValueError(f"unknown method: {method!r}")
    total = sum(raw.values())
    if total <= 0:
        raise ValueError("non-positive weight total")
    weights = {k: v / total for k, v in raw.items()}
    if method == "risk_adjusted":
        weights = _water_fill_cap(weights, max_weight)
    return weights


@dataclass(frozen=True)
class AggregateMC:
    """Corpus-level Monte-Carlo projection result (USD millions at horizon)."""

    samples: np.ndarray
    p10: float
    p50: float
    p90: float
    mean: float


def aggregate_projection_mc(
    corpus: EntoTechCorpus, *, seed: int = BASE_YEAR, n: int = 40000, comonotonic: bool = False
) -> AggregateMC:
    """Corpus-level 2035 market distribution.

    Each draw samples every sector's CAGR from a triangular band defined by the
    scenario multipliers (bear·CAGR, CAGR, bull·CAGR), projects to the horizon, and
    sums. Captures aggregate uncertainty the single-point roll-up hides. Reproducible.

    ``comonotonic=False`` (default): sectors are sampled INDEPENDENTLY, so the
    aggregate band benefits from diversification and is a *lower bound* on true
    spread. ``comonotonic=True``: one shared quantile drives every sector (a common
    regulatory/feedstock shock moving all sectors together), giving the *upper bound*
    on spread — no diversification. The true band lies between; the ratio of the two
    band widths is the computed correlation-widening factor (see
    :func:`aggregate_correlation_widening`), which replaces any hand-asserted number.
    """
    from .fermi import _triangular_ppf

    rng = np.random.default_rng(seed)
    m = corpus.scenario_multipliers
    totals = np.zeros(n, dtype=float)
    shared_u = rng.uniform(size=n) if comonotonic else None
    for s in corpus.sectors:
        lo, mid, hi = s.cagr * m["bear"], s.cagr * m["base"], s.cagr * m["bull"]
        if lo >= hi:
            rates = np.full(n, mid)
        elif shared_u is not None:  # comonotonic: one shared quantile drives every sector
            rates = _triangular_ppf(shared_u, lo, mid, hi)
        else:
            rates = rng.triangular(lo, mid, hi, size=n)
        totals += s.market_size_2024 * (1.0 + rates) ** HORIZON_YEARS
    return AggregateMC(
        samples=totals,
        p10=float(np.percentile(totals, 10)),
        p50=float(np.percentile(totals, 50)),
        p90=float(np.percentile(totals, 90)),
        mean=float(np.mean(totals)),
    )


def aggregate_correlation_widening(
    corpus: EntoTechCorpus, *, seed: int = BASE_YEAR, n: int = 40000
) -> dict[str, float]:
    """Computed factor by which a fully-correlated shock widens the aggregate band.

    Returns the independent and comonotonic P10–P90 widths and their ratio
    (``widening`` = comonotonic_width / independent_width ≥ 1). This *computes* the
    "correlated shocks would widen the band ~N×" claim instead of asserting it — the
    honest companion to the independence caveat. Reproducible (seeded).
    """
    ind = aggregate_projection_mc(corpus, seed=seed, n=n, comonotonic=False)
    com = aggregate_projection_mc(corpus, seed=seed, n=n, comonotonic=True)
    ind_width = ind.p90 - ind.p10
    com_width = com.p90 - com.p10
    return {
        "independent_width_musd": ind_width,
        "comonotonic_width_musd": com_width,
        "widening": com_width / ind_width if ind_width > 0 else float("inf"),
    }


@dataclass(frozen=True)
class ProjectionComparison:
    """CAGR vs logistic trajectories for one sector over the horizon."""

    sector_id: str
    years: list[int]
    cagr: list[float]
    logistic: list[float]


def cagr_vs_logistic(corpus: EntoTechCorpus, sector_id: str) -> ProjectionComparison:
    """Compare unbounded CAGR compounding against a saturating logistic S-curve.

    The logistic saturates toward the sector's adoption ceiling while the CAGR path
    compounds without bound. They are different model *choices*, not a calibrated
    interval. The logistic floor is re-anchored (via
    :func:`projections.solve_logistic_floor`) so the S-curve equals the 2024 market
    EXACTLY at the base year — both paths share a start, and the bracket width
    thereafter is model uncertainty, not estimated uncertainty.
    """
    s = corpus.sector_by_id(sector_id)
    params = corpus.projection_params[sector_id]
    years = list(range(BASE_YEAR, BASE_YEAR + HORIZON_YEARS + 1))
    cagr = [pj.cagr_project(s.market_size_2024, s.cagr, y - BASE_YEAR) for y in years]
    floor = pj.solve_logistic_floor(
        s.market_size_2024,
        float(BASE_YEAR),
        params.adoption_ceiling,
        float(params.t50_year),
        params.steepness,
    )
    logistic = [
        pj.logistic_adoption(
            float(y),
            params.adoption_ceiling,
            float(params.t50_year),
            params.steepness,
            floor=floor,
        )
        for y in years
    ]
    return ProjectionComparison(sector_id=sector_id, years=years, cagr=cagr, logistic=logistic)


@dataclass(frozen=True)
class SectorAttractiveness:
    """Composite attractiveness of a sector (higher = more attractive)."""

    sector_id: str
    name: str
    return_cagr: float
    risk: float
    market_2024_musd: float
    score: float  # in [0,1]


def sector_attractiveness(
    corpus: EntoTechCorpus,
    *,
    return_weight: float = _RETURN_WEIGHT_DEFAULT,
    maturity_weight: float = _MATURITY_WEIGHT_DEFAULT,
    return_ceiling: float = _RETURN_CEILING_DEFAULT,
) -> list[SectorAttractiveness]:
    """Rank sectors by a composite attractiveness score in [0,1].

    ``score = return_weight * normalized_return + (1-return_weight) * (1 - risk)``,
    where return is normalized against the FIXED reference band ``[0,
    return_ceiling]`` (clamped to [0,1]) rather than the sample min/max, and risk is
    the composite from :func:`sector_risk_return`. The fixed band makes the ranking
    *rank-stable*: adding or removing a sector cannot rescale the others' scores (the
    old min/max normalization always pinned the lowest-CAGR sector to 0 and shifted
    everyone when the sample changed). Returns sectors sorted most-attractive first.
    Both weights are tunable; ``return_weight`` trades growth against safety.
    """
    if not 0.0 <= return_weight <= 1.0:
        raise ValueError("return_weight must be in [0, 1]")
    if return_ceiling <= 0.0:
        raise ValueError("return_ceiling must be > 0")
    rr = sector_risk_return(corpus, maturity_weight=maturity_weight)
    out = [
        SectorAttractiveness(
            sector_id=x.sector_id,
            name=x.name,
            return_cagr=x.return_cagr,
            risk=x.risk,
            market_2024_musd=x.market_2024_musd,
            score=return_weight * min(max(x.return_cagr / return_ceiling, 0.0), 1.0)
            + (1 - return_weight) * (1 - x.risk),
        )
        for x in rr
    ]
    return sorted(out, key=lambda a: a.score, reverse=True)


@dataclass(frozen=True)
class GrowthContribution:
    """A sector's absolute and share contribution to 2024→horizon market growth."""

    sector_id: str
    name: str
    market_2024_musd: float
    market_2035_musd: float
    growth_musd: float
    growth_share: float  # fraction of total corpus growth


def growth_contribution(corpus: EntoTechCorpus) -> list[GrowthContribution]:
    """Decompose aggregate 2024→horizon growth into per-sector contributions.

    Each sector's base-CAGR-projected dollar growth and its share of the corpus
    total growth. Sorted largest-contributor first — the input to a growth
    waterfall and to "where does the expansion actually come from?"
    """
    rows: list[tuple[str, str, float, float, float]] = []
    total_growth = 0.0
    for s in corpus.sectors:
        m35 = s.projected(HORIZON_YEARS)
        g = m35 - s.market_size_2024
        total_growth += g
        rows.append((s.id, s.name, s.market_size_2024, m35, g))
    denom = total_growth or 1.0
    out = [GrowthContribution(sid, name, m24, m35, g, g / denom) for sid, name, m24, m35, g in rows]
    return sorted(out, key=lambda c: c.growth_musd, reverse=True)


@dataclass(frozen=True)
class AggregateScenarioBand:
    """Corpus-level bear/base/bull trajectories (sum of per-sector scenario bands)."""

    years: list[int]
    bear: list[float]
    base: list[float]
    bull: list[float]


def aggregate_scenario_band(corpus: EntoTechCorpus) -> AggregateScenarioBand:
    """Sum every sector's bear/base/bull scenario band into a corpus-level fan.

    Deterministic companion to the Monte-Carlo aggregate: scenarios scale each
    sector's CAGR by the bear/base/bull multipliers, then sum elementwise across
    sectors and over the horizon. The bear↔bull spread brackets the scenario range.
    """
    years: list[int] = []
    bear: list[float] = []
    base: list[float] = []
    bull: list[float] = []
    for s in corpus.sectors:
        band = corpus.scenario_band_for(s.id)
        if not years:
            years = [BASE_YEAR + y for y in band.years]
            bear = list(band.bear)
            base = list(band.base)
            bull = list(band.bull)
        else:
            bear = [a + b for a, b in zip(bear, band.bear, strict=True)]
            base = [a + b for a, b in zip(base, band.base, strict=True)]
            bull = [a + b for a, b in zip(bull, band.bull, strict=True)]
    return AggregateScenarioBand(years=years, bear=bear, base=base, bull=bull)


@dataclass(frozen=True)
class ScenarioExpectedValue:
    """Probability-weighted expectation over the bear/base/bull aggregate endpoints."""

    bear_musd: float
    base_musd: float
    bull_musd: float
    probabilities: dict[str, float]
    expected_value_musd: float  # Σ pₛ · valueₛ
    base_musd_modal: float  # the modal (base) endpoint, for the EV-vs-mode comparison


def scenario_expected_value(corpus: EntoTechCorpus) -> ScenarioExpectedValue:
    """Probability-weighted expected 2035 aggregate over the bear/base/bull scenarios.

    The base case is the *modal* path; this reports the **expected value** ``Σ pₛ·valueₛ``
    using the subjective scenario probabilities from ``projections.yaml`` (tag MODEL).
    The two need not coincide: a right-skewed scenario set (a large bull magnitude) can
    pull the probability-weighted mean ABOVE the modal base even when the bear
    probability is heavier — surfacing that the headline base case is not the
    distribution's mean. Decision-theoretic companion to the scenario fan (§7).
    """
    band = aggregate_scenario_band(corpus)
    p = corpus.scenario_probabilities
    ends = {"bear": band.bear[-1], "base": band.base[-1], "bull": band.bull[-1]}
    ev = sum(p[k] * ends[k] for k in ends)
    return ScenarioExpectedValue(
        bear_musd=ends["bear"],
        base_musd=ends["base"],
        bull_musd=ends["bull"],
        probabilities=dict(p),
        expected_value_musd=ev,
        base_musd_modal=ends["base"],
    )


def aggregate_cagr_sensitivity(
    corpus: EntoTechCorpus, *, bump: float = _ONE_PCT_SHOCK
) -> list[tuple[str, float]]:
    """Rank sectors by how much a +``bump`` CAGR shock moves the aggregate 2035 market.

    For each sector, recompute the aggregate horizon market with that sector's CAGR
    raised by ``bump`` (others held); the delta is its aggregate sensitivity. Sorted
    largest-swing first — the corpus-level tornado: where a growth surprise matters
    most to the whole portfolio.
    """
    base_total = corpus.total_market_2035_base()
    out: list[tuple[str, float]] = []
    for target in corpus.sectors:
        total = 0.0
        for s in corpus.sectors:
            rate = s.cagr + bump if s.id == target.id else s.cagr
            total += s.market_size_2024 * (1.0 + rate) ** HORIZON_YEARS
        out.append((target.id, total - base_total))
    return sorted(out, key=lambda kv: kv[1], reverse=True)


def market_concentration(corpus: EntoTechCorpus) -> dict[str, float]:
    """Herfindahl–Hirschman Index (HHI) of 2024 sector-size share across the portfolio.

    NOTE ON NAMING: despite the antitrust-loaded name, this measures the dispersion
    of SECTOR sizes WITHIN the EntoTech portfolio — not the concentration of firms
    within a single product market (the classical HHI use). :func:`portfolio_concentration`
    is the clearer alias for the same computation; the old name is kept for
    compatibility.

    HHI = Σ shareᵢ² with shareᵢ ∈ [0,1] (so HHI ∈ (0,1]); the *normalized* HHI
    rescales to [0,1] removing the floor 1/N that pure equality imposes:
    ``(HHI − 1/N) / (1 − 1/N)``. Low HHI ⇒ a diversified landscape (no single
    sector dominates); high ⇒ concentrated. Reported alongside the growth
    decomposition so "how spread out is the portfolio?" has a single number.
    """
    total = corpus.total_market_2024()
    n = len(corpus.sectors)
    if total <= 0 or n == 0:
        raise ValueError("cannot compute concentration on an empty/zero corpus")
    shares = [s.market_size_2024 / total for s in corpus.sectors]
    hhi = sum(sh * sh for sh in shares)
    floor = 1.0 / n
    normalized = (hhi - floor) / (1 - floor) if n > 1 else 1.0
    return {
        "hhi": hhi,
        "hhi_normalized": normalized,
        "effective_sectors": 1.0 / hhi,  # inverse HHI = equivalent #equal-size sectors
        "max_share": max(shares),
    }


def portfolio_concentration(corpus: EntoTechCorpus) -> dict[str, float]:
    """Sector-size dispersion within the portfolio — clarity alias for
    :func:`market_concentration`.

    Identical computation; the name states honestly that this is a portfolio-internal
    dispersion measure (HHI over sector sizes), not a within-market firm-concentration
    metric. Prefer this name in new code.
    """
    return market_concentration(corpus)


def portfolio_risk(weights: dict[str, float], risks: dict[str, float], *, rho: float) -> float:
    """Markowitz portfolio variance form ``sqrt(Σᵢ Σⱼ wᵢ wⱼ Cᵢⱼ)`` for return STANDARD
    DEVIATIONS under a uniform pairwise correlation ``rho`` (``Cᵢᵢ = riskᵢ²``,
    ``Cᵢⱼ = rho·riskᵢ·riskⱼ`` for i≠j); ``rho=1`` reduces to the weighted mean.

    IMPORTANT: this is only a meaningful "diversified" bound when the ``risks`` are
    return *volatilities* (random variables with a variance to diversify). It is NOT
    applied to the corpus composite-risk SCORE (a deterministic blend of (9-TRL)/8 and
    a provenance constant), which has no variance — splitting capital across two
    equally-immature sectors does not reduce maturity risk, so the ρ=0 form there would
    be a category error (see :func:`corpus_risk_return_frontier`). Retained as a utility
    for genuine volatility inputs (e.g. the Monte-Carlo CAGR draws).
    """
    if not 0.0 <= rho <= 1.0:
        raise ValueError(f"rho must be in [0, 1], got {rho}")
    keys = list(weights)
    var = 0.0
    for i in keys:
        for j in keys:
            cij = risks[i] * risks[j] if i == j else rho * risks[i] * risks[j]
            var += weights[i] * weights[j] * cij
    return math.sqrt(var) if var > 0 else 0.0


def portfolio_expected_returns(corpus: EntoTechCorpus) -> dict[str, float]:
    """Blended expected CAGR under each allocation policy (equal/market_cap/risk_adjusted).

    The capital-weighted average of sector CAGRs for each policy — so the three
    policies can be compared on the same axis (the manuscript's "equal-weight is the
    honest anchor" claim needs all three numbers, not just the risk-adjusted one).
    """
    rr = {x.sector_id: x.return_cagr for x in sector_risk_return(corpus)}
    out: dict[str, float] = {}
    for method in ("equal", "market_cap", "risk_adjusted"):
        w = portfolio_allocation(corpus, method=method)
        out[method] = sum(w[k] * rr[k] for k in w)
    return out


def corpus_risk_return_frontier(corpus: EntoTechCorpus) -> dict[str, float]:
    """Portfolio-level expected return and a capital-weighted composite-risk SCORE
    under risk-adjusted weights.

    Returns ``expected_return``, ``portfolio_composite_risk`` (the capital-weighted
    average of the per-sector composite-risk scores), and ``return_per_risk``. The
    composite risk is a deterministic blend of maturity (9-TRL)/8 and provenance
    confidence — a *quality score*, NOT a return volatility — so it has no variance to
    diversify and the Markowitz ρ=0 "diversified" form does NOT apply (a weighted
    average is the only meaningful aggregation; there is no correlation to assert). The
    genuine diversification bracket lives in :func:`aggregate_projection_mc` /
    :func:`aggregate_correlation_widening`, which sample real CAGR variance.
    """
    rr = {x.sector_id: x for x in sector_risk_return(corpus)}
    w = portfolio_allocation(corpus, method="risk_adjusted")
    exp_return = sum(w[k] * rr[k].return_cagr for k in w)
    composite_risk = sum(w[k] * rr[k].risk for k in w)
    return {
        "expected_return": exp_return,
        "portfolio_composite_risk": composite_risk,
        "return_per_risk": exp_return / composite_risk if composite_risk > 0 else float("inf"),
    }


@dataclass(frozen=True)
class TamBreach:
    """A sector whose uncapped-CAGR 2035 projection exceeds its own TAM ceiling."""

    sector_id: str
    projection_2035_musd: float
    tam_musd: float
    multiple: float  # projection / tam


@dataclass(frozen=True)
class AggregateVsTam:
    """Corpus-level uncapped-vs-TAM-capped aggregate diagnostic."""

    uncapped_total_musd: float
    tam_capped_total_musd: float
    sum_of_tams_musd: float
    uncapped_over_sum_tam: float
    breaches: list[TamBreach]


def aggregate_vs_tam(corpus: EntoTechCorpus) -> AggregateVsTam:
    """Reconcile the uncapped-CAGR 2035 aggregate against the corpus's own TAM ceilings.

    The base-case headline is an *unbounded-CAGR upper rail*; the saturating logistic
    (``projections.logistic_adoption``, bounded by each sector's TAM) is the realistic
    long-horizon lens. This diagnostic makes the gap explicit and auditable: it returns
    the uncapped aggregate, the TAM-capped aggregate (``Σ min(projⱼ, TAMⱼ)``), the sum
    of all sector TAMs, and the per-sector list of TAM breaches (uncapped 2035 > TAM),
    sorted by multiple — the same "report the honest bound" pattern the framework
    applies to gross-vs-net market and independent-vs-comonotonic bands.
    """
    uncapped = capped = sum_tam = 0.0
    breaches: list[TamBreach] = []
    for s in corpus.sectors:
        proj = s.projected(HORIZON_YEARS)
        tam = corpus.projection_params[s.id].funnel.tam
        uncapped += proj
        capped += min(proj, tam)
        sum_tam += tam
        if proj > tam:
            breaches.append(TamBreach(s.id, proj, tam, proj / tam))
    return AggregateVsTam(
        uncapped_total_musd=uncapped,
        tam_capped_total_musd=capped,
        sum_of_tams_musd=sum_tam,
        uncapped_over_sum_tam=uncapped / sum_tam if sum_tam else float("inf"),
        breaches=sorted(breaches, key=lambda b: -b.multiple),
    )


# --------------------------------------------------------------------------- #
# Time-to-saturation and capability reach (added in E5 comprehensive pass).
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class TamSaturation:
    """Per-sector time for the logistic projection to reach ``threshold`` of TAM."""

    sector_id: str
    name: str
    saturation_year: int | None  # None = does not reach threshold within search horizon


def time_to_tam_saturation(
    corpus: EntoTechCorpus,
    *,
    threshold: float = 0.9,
    horizon: int = _SATURATION_HORIZON_YEAR,
) -> list[TamSaturation]:
    """Year each sector's logistic projection first reaches ``threshold`` of its TAM.

    Uses :func:`projections.logistic_adoption` (saturating S-curve bounded by the
    sector's adoption ceiling) — the bounded realistic model, not the unbounded CAGR
    rail. Returns ``None`` for sectors whose logistic never crosses the threshold
    within ``horizon``. Sorted soonest-saturating first (``None`` last).

    Complements :func:`aggregate_vs_tam` (which uses the unbounded CAGR projection)
    by answering a different question: not *whether* the CAGR rail overshoots the TAM,
    but *when* the realistic bounded rail arrives at a stated fraction of it. Together
    they bracket the saturation story.
    """
    if not 0.0 < threshold <= 1.0:
        raise ValueError("threshold must be in (0, 1]")
    results: list[TamSaturation] = []
    for s in corpus.sectors:
        p = corpus.projection_params[s.id]
        floor = pj.solve_logistic_floor(
            s.market_size_2024,
            float(BASE_YEAR),
            p.adoption_ceiling,
            float(p.t50_year),
            p.steepness,
        )
        target = threshold * p.funnel.tam
        sat_year: int | None = None
        for year in range(BASE_YEAR, horizon + 1):
            val = pj.logistic_adoption(
                float(year),
                p.adoption_ceiling,
                float(p.t50_year),
                p.steepness,
                floor=floor,
            )
            if val >= target:
                sat_year = year
                break
        results.append(TamSaturation(sector_id=s.id, name=s.name, saturation_year=sat_year))
    return sorted(results, key=lambda t: (t.saturation_year is None, t.saturation_year or 0))


def capability_reach_scores(corpus: EntoTechCorpus) -> list[tuple[str, int]]:
    """Rank tech-tree nodes by downstream reach: count of all reachable descendant nodes.

    Delegates to ``networkx.descendants`` on the existing DiGraph — each node's reach
    is the number of capabilities/sectors it *transitively* enables. A node with reach
    0 is a leaf (enables nothing downstream); a node with the maximum reach is a
    foundation capability that the entire pipeline depends on. Sorted highest-reach first.

    This answers "which capability is the structural bottleneck?" more directly than
    betweenness centrality: reach counts REACHABILITY (descendants), not appearances on
    shortest paths. On strict DAGs where many node-pairs have no connecting path at all,
    betweenness is misleading; transitive descendant count is the clean alternative.
    """
    G = corpus.tech_tree
    scores = [(node, len(nx.descendants(G, node))) for node in G.nodes()]
    return sorted(scores, key=lambda kv: -kv[1])


# --------------------------------------------------------------------------- #
# Source governance and frontier diligence.
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class SourceFreshnessRow:
    """One evidence-register record with its source recency posture."""

    evidence_id: str
    source_key: str
    topic: str
    source_type: str
    confidence: str
    tag: str
    checked_date: date
    days_since_check: int
    is_stale: bool
    sector_ids: tuple[str, ...]
    capability_ids: tuple[str, ...]


def source_freshness_summary(
    corpus: EntoTechCorpus,
    *,
    as_of: date | None = None,
    stale_after_days: int = _SOURCE_STALE_AFTER_DAYS,
) -> list[SourceFreshnessRow]:
    """Return evidence records annotated with days since their last source check.

    ``checked_date`` already lives in ``data/evidence_register.yaml``. This method
    turns that ledger field into a decision surface: every source can be sorted by
    recency, and a stale record is explicit rather than hidden in prose. The default
    stale threshold is a source-governance convention, not a market input.
    """
    if stale_after_days < 0:
        raise ValueError("stale_after_days must be >= 0")
    ref_date = as_of or date.today()
    rows: list[SourceFreshnessRow] = []
    for record in corpus.evidence_records:
        days = (ref_date - record.checked_date).days
        rows.append(
            SourceFreshnessRow(
                evidence_id=record.id,
                source_key=record.source_key,
                topic=record.topic,
                source_type=record.source_type,
                confidence=record.confidence,
                tag=record.tag,
                checked_date=record.checked_date,
                days_since_check=days,
                is_stale=days > stale_after_days,
                sector_ids=record.sector_ids,
                capability_ids=record.capability_ids,
            )
        )
    return sorted(rows, key=lambda r: (-r.days_since_check, r.topic, r.source_key))


@dataclass(frozen=True)
class EvidenceCoverageRow:
    """Coverage status for one sector-topic cell in the evidence matrix."""

    sector_id: str
    sector_name: str
    topic: str
    evidence_count: int
    best_confidence: str | None
    best_source_type: str | None
    newest_checked_date: date | None
    gap_level: str


def evidence_coverage_matrix(corpus: EntoTechCorpus) -> list[EvidenceCoverageRow]:
    """Return sector-by-topic evidence coverage with a simple gap label.

    Rows are exhaustive over ``sectors × evidence topics``. This exposes where a
    sector has no topical support, weak/vendor-only support, or stronger official /
    peer-reviewed support before a diligence claim is made.
    """
    topics = sorted({record.topic for record in corpus.evidence_records})
    rows: list[EvidenceCoverageRow] = []
    for sector in corpus.sectors:
        sector_records = corpus.evidence_for_sector(sector.id)
        for topic in topics:
            records = [record for record in sector_records if record.topic == topic]
            if not records:
                rows.append(
                    EvidenceCoverageRow(
                        sector_id=sector.id,
                        sector_name=sector.name,
                        topic=topic,
                        evidence_count=0,
                        best_confidence=None,
                        best_source_type=None,
                        newest_checked_date=None,
                        gap_level="none",
                    )
                )
                continue
            best_confidence = max(records, key=lambda r: _CONFIDENCE_RANK[r.confidence]).confidence
            best_source_type = max(
                records,
                key=lambda r: _SOURCE_TYPE_RANK[r.source_type],
            ).source_type
            newest = max(record.checked_date for record in records)
            strongest_source = _SOURCE_TYPE_RANK[best_source_type]
            if best_confidence == "high" and strongest_source >= _SOURCE_TYPE_RANK["peer_reviewed"]:
                gap = "strong"
            elif best_confidence in {"high", "medium"}:
                gap = "moderate"
            else:
                gap = "weak"
            rows.append(
                EvidenceCoverageRow(
                    sector_id=sector.id,
                    sector_name=sector.name,
                    topic=topic,
                    evidence_count=len(records),
                    best_confidence=best_confidence,
                    best_source_type=best_source_type,
                    newest_checked_date=newest,
                    gap_level=gap,
                )
            )
    return rows


@dataclass(frozen=True)
class EvidenceSourceMixRow:
    """Evidence-register composition for one source type."""

    source_type: str
    record_count: int
    fact_count: int
    estimate_count: int
    model_count: int
    high_confidence_count: int
    newest_checked_date: date


def evidence_source_mix(corpus: EntoTechCorpus) -> list[EvidenceSourceMixRow]:
    """Summarize evidence records by source type and provenance tag.

    The coverage heatmap answers "which sector-topic cells are supported?" This
    companion answers "what kind of support is in the register?" so filings,
    official sources, peer-reviewed sources, program reports, and trade reports
    are not flattened into one undifferentiated evidence count.
    """
    by_type: dict[str, list[EvidenceRecord]] = {}
    for record in corpus.evidence_records:
        by_type.setdefault(record.source_type, []).append(record)

    rows: list[EvidenceSourceMixRow] = []
    for source_type, records in by_type.items():
        rows.append(
            EvidenceSourceMixRow(
                source_type=source_type,
                record_count=len(records),
                fact_count=sum(1 for record in records if record.tag == "FACT"),
                estimate_count=sum(1 for record in records if record.tag == "ESTIMATE"),
                model_count=sum(1 for record in records if record.tag == "MODEL"),
                high_confidence_count=sum(1 for record in records if record.confidence == "high"),
                newest_checked_date=max(record.checked_date for record in records),
            )
        )
    return sorted(
        rows,
        key=lambda row: (
            -_SOURCE_TYPE_RANK[row.source_type],
            row.source_type,
        ),
    )


@dataclass(frozen=True)
class EvidenceGapPriorityRow:
    """Residual provenance gap for one sector after the current evidence scan."""

    sector_id: str
    sector_name: str
    record_count: int
    topic_count: int
    source_type_count: int
    high_confidence_count: int
    strong_source_count: int
    priority_score: int
    next_source_lane: str


@dataclass(frozen=True)
class SectorDepthConfig:
    """Validated local thresholds and artifact links for the sector-depth audit."""

    min_subsectors: int
    min_capabilities: int
    min_evidence_records: int
    min_evidence_topics: int
    min_source_types: int
    min_strong_sources: int
    min_fermi_models: int
    min_business_plans: int
    fermi_model_sector_links: tuple[tuple[str, tuple[str, ...]], ...]


@dataclass(frozen=True)
class SectorDepthRow:
    """Local analytical depth and coverage row for one sector."""

    sector_id: str
    sector_name: str
    subsector_count: int
    capability_count: int
    evidence_record_count: int
    evidence_topic_count: int
    source_type_count: int
    strong_source_count: int
    fermi_model_count: int
    business_plan_count: int
    has_projection_model: bool
    frontier_burden_count: int
    lanes_passed: int
    lanes_total: int
    depth_score: float
    next_depth_lane: str


@dataclass(frozen=True)
class MethodValidationRow:
    """One manuscript decision lane tied to engine methods, figures, and tests."""

    lane: str
    decision_question: str
    engine_methods: tuple[str, ...]
    data_inputs: tuple[str, ...]
    figure_numbers: tuple[int, ...]
    test_modules: tuple[str, ...]
    validation_contract: str


@dataclass(frozen=True)
class MethodLaneCoverageRow:
    """Compact coverage summary for one validated manuscript decision lane."""

    lane: str
    decision_question: str
    figure_numbers: tuple[int, ...]
    figure_count: int
    engine_method_count: int
    data_input_count: int
    test_module_count: int
    validation_contract: str

    @property
    def validation_surface_count(self) -> int:
        """Total method/input/test surfaces named for this lane."""
        return self.engine_method_count + self.data_input_count + self.test_module_count


@dataclass(frozen=True)
class StatisticalVisualizationAuditRow:
    """One method lane audited against statistical visualization disclosure standards."""

    lane: str
    decision_question: str
    figure_numbers: tuple[int, ...]
    figure_count: int
    primary_statistical_task: str
    magnitude_context: bool
    range_or_distribution_disclosure: bool
    sensitivity_or_comparator_disclosure: bool
    source_or_provenance_disclosure: bool
    method_traceability: bool
    scholarship_keys: tuple[str, ...]

    @property
    def disclosure_score(self) -> int:
        """Count the statistical disclosure channels cleared by this lane."""
        return sum(
            (
                self.magnitude_context,
                self.range_or_distribution_disclosure,
                self.sensitivity_or_comparator_disclosure,
                self.source_or_provenance_disclosure,
                self.method_traceability,
            )
        )

    @property
    def max_score(self) -> int:
        """Maximum score for the disclosure channels in this audit."""
        return 5


@dataclass(frozen=True)
class VisualizationScholarshipStandardRow:
    """One visualization standard summarized across its supporting sources."""

    standard: str
    source_count: int
    channel_count: int
    source_keys: tuple[str, ...]
    source_type_counts: tuple[tuple[str, int], ...]


@dataclass(frozen=True)
class StatisticalVisualizationLaneStrengthRow:
    """Scholarship breadth behind one statistical visualization method lane."""

    lane: str
    decision_question: str
    figure_numbers: tuple[int, ...]
    disclosure_score: int
    source_count: int
    standard_count: int
    weakest_channel_source_count: int
    weakest_channels: tuple[str, ...]
    source_keys: tuple[str, ...]
    standards: tuple[str, ...]


@dataclass(frozen=True)
class VisualizationDisclosureChannelSummaryRow:
    """Source, standard, and lane depth for one disclosure channel."""

    channel: str
    source_count: int
    standard_count: int
    lane_count: int
    source_keys: tuple[str, ...]
    standards: tuple[str, ...]
    lanes: tuple[str, ...]


@dataclass(frozen=True)
class VisualizationScholarshipGapPriorityRow:
    """Residual scholarship gap for one statistical visualization standard."""

    standard: str
    source_count: int
    channel_count: int
    source_type_count: int
    missing_source_count: int
    missing_channel_count: int
    priority_score: int
    next_action: str
    source_keys: tuple[str, ...]
    source_type_counts: tuple[tuple[str, int], ...]


_VISUAL_TASK_BY_LANE: dict[str, str] = {
    "Executive synthesis": "decision-summary magnitude and ranking",
    "Corpus and provenance": "provenance composition and maturity disclosure",
    "Market landscape": "category ranking, concentration, and readiness comparison",
    "Capability graph": "network reach and dependency ranking",
    "Fermi uncertainty": "multiplicative uncertainty and percentile disclosure",
    "Projection bounds": "time-series scenario and adoption-bound comparison",
    "Venture economics": "cash-flow magnitude, sensitivity, and return bracketing",
    "Frontier diligence": "low-TRL gate progress and speculative-range disclosure",
    "Portfolio allocation": "risk-return comparison, weighting, and sensitivity ranking",
    "Source governance": "source freshness, type diversity, and residual-gap scoring",
    "Render QA": "method coverage and statistical-disclosure audit",
}


def visualization_scholarship_rows() -> list[vs.VisualizationScholarshipRecord]:
    """Return validated statistical visualization scholarship records."""
    return vs.load_visualization_scholarship()


def visualization_scholarship_keys() -> tuple[str, ...]:
    """Return source keys for the statistical visualization standards used here."""
    return tuple(row.key for row in visualization_scholarship_rows())


def visualization_scholarship_standard_summary() -> list[VisualizationScholarshipStandardRow]:
    """Summarize the source breadth behind each statistical visualization standard."""
    rows = visualization_scholarship_rows()
    standards = sorted({standard for row in rows for standard in row.standards})
    summary: list[VisualizationScholarshipStandardRow] = []
    for standard in standards:
        source_rows = tuple(row for row in rows if standard in row.standards)
        source_type_counts = Counter(row.source_type for row in source_rows)
        channels = {channel for row in source_rows for channel in row.channels}
        summary.append(
            VisualizationScholarshipStandardRow(
                standard=standard,
                source_count=len(source_rows),
                channel_count=len(channels),
                source_keys=tuple(row.key for row in source_rows),
                source_type_counts=tuple(sorted(source_type_counts.items())),
            )
        )
    return sorted(summary, key=lambda row: (-row.source_count, row.standard))


def statistical_visualization_lane_strength(
    corpus: EntoTechCorpus,
) -> list[StatisticalVisualizationLaneStrengthRow]:
    """Quantify source and standard breadth behind each visual method lane."""
    records = visualization_scholarship_rows()
    records_by_channel = {
        channel: tuple(record for record in records if channel in record.channels)
        for channel in vs.VALID_DISCLOSURE_CHANNELS
    }
    rows: list[StatisticalVisualizationLaneStrengthRow] = []
    for audit_row in statistical_visualization_audit(corpus):
        channels: list[str] = []
        if audit_row.magnitude_context:
            channels.append("magnitude_context")
        if audit_row.range_or_distribution_disclosure:
            channels.append("range_or_distribution")
        if audit_row.sensitivity_or_comparator_disclosure:
            channels.append("sensitivity_or_comparator")
        if audit_row.source_or_provenance_disclosure:
            channels.append("source_or_provenance")
        if audit_row.method_traceability:
            channels.append("method_traceability")

        channel_counts = {channel: len(records_by_channel[channel]) for channel in channels}
        weakest_count = min(channel_counts.values()) if channel_counts else 0
        source_keys = tuple(
            dict.fromkeys(
                record.key for channel in channels for record in records_by_channel[channel]
            )
        )
        standards = tuple(
            sorted(
                {
                    standard
                    for channel in channels
                    for record in records_by_channel[channel]
                    for standard in record.standards
                }
            )
        )
        rows.append(
            StatisticalVisualizationLaneStrengthRow(
                lane=audit_row.lane,
                decision_question=audit_row.decision_question,
                figure_numbers=audit_row.figure_numbers,
                disclosure_score=audit_row.disclosure_score,
                source_count=len(source_keys),
                standard_count=len(standards),
                weakest_channel_source_count=weakest_count,
                weakest_channels=tuple(
                    channel for channel, count in channel_counts.items() if count == weakest_count
                ),
                source_keys=source_keys,
                standards=standards,
            )
        )
    return rows


def visualization_disclosure_channel_summary(
    corpus: EntoTechCorpus,
) -> list[VisualizationDisclosureChannelSummaryRow]:
    """Summarize source and method-lane depth for each disclosure channel."""
    records = visualization_scholarship_rows()
    audit_rows = statistical_visualization_audit(corpus)
    audit_channels_by_lane = {
        row.lane: tuple(
            channel
            for channel, present in (
                ("magnitude_context", row.magnitude_context),
                ("range_or_distribution", row.range_or_distribution_disclosure),
                ("sensitivity_or_comparator", row.sensitivity_or_comparator_disclosure),
                ("source_or_provenance", row.source_or_provenance_disclosure),
                ("method_traceability", row.method_traceability),
            )
            if present
        )
        for row in audit_rows
    }
    summary: list[VisualizationDisclosureChannelSummaryRow] = []
    for channel in sorted(vs.VALID_DISCLOSURE_CHANNELS):
        channel_records = tuple(record for record in records if channel in record.channels)
        channel_lanes = tuple(
            lane for lane, channels in audit_channels_by_lane.items() if channel in channels
        )
        standards = tuple(
            sorted({standard for record in channel_records for standard in record.standards})
        )
        summary.append(
            VisualizationDisclosureChannelSummaryRow(
                channel=channel,
                source_count=len(channel_records),
                standard_count=len(standards),
                lane_count=len(channel_lanes),
                source_keys=tuple(record.key for record in channel_records),
                standards=standards,
                lanes=channel_lanes,
            )
        )
    return sorted(summary, key=lambda row: (-row.source_count, row.channel))


def visualization_scholarship_gap_priorities(
    *,
    min_sources: int = 5,
    min_channels: int = 2,
) -> list[VisualizationScholarshipGapPriorityRow]:
    """Rank visualization standards that still have thin source/channel support."""
    if min_sources < 0:
        raise ValueError("min_sources must be >= 0")
    if min_channels < 0:
        raise ValueError("min_channels must be >= 0")

    rows: list[VisualizationScholarshipGapPriorityRow] = []
    for standard_row in visualization_scholarship_standard_summary():
        missing_sources = max(0, min_sources - standard_row.source_count)
        missing_channels = max(0, min_channels - standard_row.channel_count)
        priority_score = (missing_sources * 3) + (missing_channels * 2)
        if missing_sources and missing_channels:
            next_action = "add source and apply standard across another disclosure channel"
        elif missing_sources:
            next_action = "add independent source"
        elif missing_channels:
            next_action = "apply standard across another disclosure channel"
        else:
            next_action = "monitor"
        rows.append(
            VisualizationScholarshipGapPriorityRow(
                standard=standard_row.standard,
                source_count=standard_row.source_count,
                channel_count=standard_row.channel_count,
                source_type_count=len(standard_row.source_type_counts),
                missing_source_count=missing_sources,
                missing_channel_count=missing_channels,
                priority_score=priority_score,
                next_action=next_action,
                source_keys=standard_row.source_keys,
                source_type_counts=standard_row.source_type_counts,
            )
        )
    return sorted(
        rows,
        key=lambda row: (
            -row.priority_score,
            row.source_count,
            row.channel_count,
            row.standard,
        ),
    )


def evidence_gap_priorities(
    corpus: EntoTechCorpus,
    *,
    min_records: int = _EVIDENCE_MIN_RECORDS_PER_SECTOR,
    min_topics: int = _EVIDENCE_MIN_TOPICS_PER_SECTOR,
    min_source_types: int = _EVIDENCE_MIN_SOURCE_TYPES_PER_SECTOR,
    min_high_confidence: int = _EVIDENCE_MIN_HIGH_CONFIDENCE_PER_SECTOR,
) -> list[EvidenceGapPriorityRow]:
    """Rank sectors by residual source-governance gaps.

    The register can grow while still remaining lopsided. This method converts the
    evidence layer into a sector worklist: it scores deficits in record count,
    topic breadth, independent source-type diversity, high-confidence coverage,
    and extra frontier/speculative burden. A zero score means "monitor"; a higher
    score means the next scholarship pass should prioritize that sector.
    """
    thresholds = {
        "min_records": min_records,
        "min_topics": min_topics,
        "min_source_types": min_source_types,
        "min_high_confidence": min_high_confidence,
    }
    for name, value in thresholds.items():
        if value < 0:
            raise ValueError(f"{name} must be >= 0")

    rows: list[EvidenceGapPriorityRow] = []
    premium_source_types = {"official", "peer_reviewed", "filing"}
    for sector in corpus.sectors:
        records = corpus.evidence_for_sector(sector.id)
        source_types = {record.source_type for record in records}
        topics = {record.topic for record in records}
        high_confidence_count = sum(1 for record in records if record.confidence == "high")
        strong_source_count = sum(
            1
            for record in records
            if record.confidence == "high" and record.source_type in premium_source_types
        )

        record_deficit = max(0, min_records - len(records))
        topic_deficit = max(0, min_topics - len(topics))
        source_type_deficit = max(0, min_source_types - len(source_types))
        high_confidence_deficit = max(0, min_high_confidence - high_confidence_count)
        premium_source_deficit = 0 if source_types & premium_source_types else 1
        frontier_burden = 1 if sector.frontier or sector.trl <= 4 else 0
        speculative_market_burden = (
            1 if sector.market_size_2024_metric.provenance.confidence == "speculative" else 0
        )

        priority_score = (
            record_deficit * 3
            + topic_deficit * 2
            + source_type_deficit
            + high_confidence_deficit
            + premium_source_deficit * 2
            + frontier_burden * 2
            + speculative_market_burden * 2
        )

        if premium_source_deficit:
            next_lane = "primary or peer-reviewed anchor"
        elif source_type_deficit:
            next_lane = "independent source type"
        elif topic_deficit:
            next_lane = "additional sector topic"
        elif high_confidence_deficit:
            next_lane = "higher-confidence record"
        elif frontier_burden or speculative_market_burden:
            next_lane = "field/product proof"
        else:
            next_lane = "monitor"

        rows.append(
            EvidenceGapPriorityRow(
                sector_id=sector.id,
                sector_name=sector.name,
                record_count=len(records),
                topic_count=len(topics),
                source_type_count=len(source_types),
                high_confidence_count=high_confidence_count,
                strong_source_count=strong_source_count,
                priority_score=priority_score,
                next_source_lane=next_lane,
            )
        )
    return sorted(rows, key=lambda row: (-row.priority_score, row.record_count, row.sector_name))


def load_sector_depth_config(
    corpus: EntoTechCorpus,
    path: Path = SECTOR_DEPTH_YAML,
) -> SectorDepthConfig:
    """Load the local sector-depth audit thresholds and Fermi-sector links.

    This is a methodology configuration, not a market-data source. Thresholds are
    parsed with the same provenance-aware metric parser used elsewhere so the
    local score cannot hide untagged assumptions. Model/sector links are validated
    against the loaded corpus, making stale references fail before the audit runs.
    """
    data = load_yaml(path, allowed_top_keys=SECTOR_DEPTH_TOP_KEYS)
    thresholds = data.get("thresholds", {})
    required = {
        "min_subsectors",
        "min_capabilities",
        "min_evidence_records",
        "min_evidence_topics",
        "min_source_types",
        "min_strong_sources",
        "min_fermi_models",
        "min_business_plans",
    }
    missing = required - set(thresholds)
    unknown = set(thresholds) - required
    if missing:
        raise ValueError(f"{path.name}: missing sector-depth thresholds: {sorted(missing)}")
    if unknown:
        raise ValueError(f"{path.name}: unknown sector-depth thresholds: {sorted(unknown)}")

    def threshold(name: str) -> int:
        value = float(parse_metric(thresholds[name], where=f"sector_depth.{name}"))
        if value < 0 or not value.is_integer():
            raise ValueError(f"sector_depth.{name} must be a non-negative integer")
        return int(value)

    valid_sector_ids = {sector.id for sector in corpus.sectors}
    valid_model_ids = set(corpus.fermi_models)
    links: list[tuple[str, tuple[str, ...]]] = []
    seen_pairs: set[tuple[str, str]] = set()
    for raw in data.get("fermi_model_sector_links", []):
        model_id = raw["model_id"]
        if model_id not in valid_model_ids:
            raise ValueError(f"{path.name}: unknown Fermi model in sector-depth link: {model_id}")
        sector_ids = tuple(raw.get("sector_ids", ()))
        if not sector_ids:
            raise ValueError(f"{path.name}: Fermi model {model_id} has no linked sectors")
        unknown_sectors = set(sector_ids) - valid_sector_ids
        if unknown_sectors:
            raise ValueError(
                f"{path.name}: Fermi model {model_id} links unknown sectors: "
                f"{sorted(unknown_sectors)}"
            )
        for sector_id in sector_ids:
            pair = (model_id, sector_id)
            if pair in seen_pairs:
                raise ValueError(f"{path.name}: duplicate sector-depth link: {pair}")
            seen_pairs.add(pair)
        links.append((model_id, sector_ids))

    return SectorDepthConfig(
        min_subsectors=threshold("min_subsectors"),
        min_capabilities=threshold("min_capabilities"),
        min_evidence_records=threshold("min_evidence_records"),
        min_evidence_topics=threshold("min_evidence_topics"),
        min_source_types=threshold("min_source_types"),
        min_strong_sources=threshold("min_strong_sources"),
        min_fermi_models=threshold("min_fermi_models"),
        min_business_plans=threshold("min_business_plans"),
        fermi_model_sector_links=tuple(links),
    )


def sector_depth_audit(corpus: EntoTechCorpus) -> list[SectorDepthRow]:
    """Score local analytical depth for every sector without changing market claims.

    The score is a coverage audit over already-local artifacts: subsector taxonomy,
    Tech-Tree links, evidence breadth, strong source count, projection coverage,
    Fermi uncertainty-model links, and business-plan archetypes. It is deliberately
    not a source-quality verdict and not an investment recommendation; a low score
    means the next ento-5 pass should add a local analytical artifact or source
    record before making stronger sector-depth claims.
    """
    config = load_sector_depth_config(corpus)
    premium_source_types = {"official", "peer_reviewed", "filing"}
    business_plan_counts = Counter(plan.sector for plan in corpus.business_plans.values())
    fermi_counts: Counter[str] = Counter()
    for _model_id, sector_ids in config.fermi_model_sector_links:
        for sector_id in sector_ids:
            fermi_counts[sector_id] += 1

    rows: list[SectorDepthRow] = []
    for sector in corpus.sectors:
        capability_ids = tuple(
            sorted(
                node
                for node, attrs in corpus.tech_tree.nodes(data=True)
                if sector.id in attrs.get("enables", ())
            )
        )
        records = corpus.evidence_for_sector(sector.id)
        topics = {record.topic for record in records}
        source_types = {record.source_type for record in records}
        strong_source_count = sum(
            1
            for record in records
            if record.confidence == "high" and record.source_type in premium_source_types
        )
        frontier_subsector_count = sum(
            1
            for sub in sector.subsectors
            if sub.market_size_2024_metric.provenance.confidence == "speculative"
        )
        frontier_capability_count = sum(
            1 for node in capability_ids if corpus.tech_tree.nodes[node]["trl"] <= 3
        )
        frontier_burden_count = (
            (1 if sector.frontier or sector.trl <= 4 else 0)
            + frontier_subsector_count
            + frontier_capability_count
        )
        lane_checks = (
            ("subsector taxonomy", len(sector.subsectors) >= config.min_subsectors),
            ("capability map", len(capability_ids) >= config.min_capabilities),
            ("evidence records", len(records) >= config.min_evidence_records),
            ("evidence topic breadth", len(topics) >= config.min_evidence_topics),
            ("independent source types", len(source_types) >= config.min_source_types),
            ("strong-source depth", strong_source_count >= config.min_strong_sources),
            ("projection model", sector.id in corpus.projection_params),
            ("Fermi uncertainty model", fermi_counts[sector.id] >= config.min_fermi_models),
            (
                "business-plan archetype",
                business_plan_counts[sector.id] >= config.min_business_plans,
            ),
        )
        lanes_passed = sum(1 for _lane, passed in lane_checks if passed)
        next_lane = next((lane for lane, passed in lane_checks if not passed), "monitor")
        lanes_total = len(lane_checks)
        rows.append(
            SectorDepthRow(
                sector_id=sector.id,
                sector_name=sector.name,
                subsector_count=len(sector.subsectors),
                capability_count=len(capability_ids),
                evidence_record_count=len(records),
                evidence_topic_count=len(topics),
                source_type_count=len(source_types),
                strong_source_count=strong_source_count,
                fermi_model_count=fermi_counts[sector.id],
                business_plan_count=business_plan_counts[sector.id],
                has_projection_model=sector.id in corpus.projection_params,
                frontier_burden_count=frontier_burden_count,
                lanes_passed=lanes_passed,
                lanes_total=lanes_total,
                depth_score=lanes_passed / lanes_total if lanes_total else 0.0,
                next_depth_lane=next_lane,
            )
        )
    return sorted(
        rows,
        key=lambda row: (
            row.depth_score,
            -row.frontier_burden_count,
            row.sector_name,
        ),
    )


def method_validation_matrix(corpus: EntoTechCorpus) -> list[MethodValidationRow]:
    """Return the tested method-to-figure contract for the manuscript.

    This is deliberately an analysis-level object rather than a hand-drawn figure
    table. It lets the manuscript, Figure 4, and tests agree on the same claim:
    every visual lane is backed by a named engine surface and a concrete regression
    test family. The function does not prove that the authored assumptions are true;
    it proves that the reader-facing analysis is routed through validated code paths.
    """
    if not corpus.sectors:
        raise ValueError("method validation requires at least one sector")
    if not corpus.evidence_records:
        raise ValueError("method validation requires evidence records")
    if corpus.tech_tree.number_of_nodes() == 0:
        raise ValueError("method validation requires a non-empty tech tree")

    rows = [
        MethodValidationRow(
            lane="Executive synthesis",
            decision_question="What should the reader know before entering the details?",
            engine_methods=(
                "generate_manuscript_variables.build_variables",
                "analysis.growth_contribution",
                "analysis.sector_risk_return",
            ),
            data_inputs=("data/*.yaml", "manuscript/_generated/variables.json"),
            figure_numbers=(1,),
            test_modules=("tests/test_manuscript_consistency.py", "tests/test_figures.py"),
            validation_contract=(
                "Generated variables and plotted summary tiles bind to live corpus output."
            ),
        ),
        MethodValidationRow(
            lane="Corpus and provenance",
            decision_question="Are inputs sourced, estimated, modeled, and fail-closed?",
            engine_methods=(
                "provenance.parse_metric",
                "config.load_yaml",
                "EntoTechCorpus.load",
                "corpus.provenance_breakdown",
            ),
            data_inputs=(
                "data/sectors.yaml",
                "data/claim_ledger.yaml",
                "data/evidence_register.yaml",
            ),
            figure_numbers=(2, 3, 4),
            test_modules=(
                "tests/test_provenance.py",
                "tests/test_config.py",
                "tests/test_corpus.py",
                "tests/test_evidence.py",
            ),
            validation_contract=(
                "Bad provenance, schema typos, and cross-reference errors fail before rendering."
            ),
        ),
        MethodValidationRow(
            lane="Market landscape",
            decision_question="How large is the corpus and where is it concentrated?",
            engine_methods=(
                "corpus.summary_table",
                "corpus.net_total_market_2024",
                "sectors.total_market_2024",
            ),
            data_inputs=("data/sectors.yaml", "data/sector_overlap.yaml"),
            figure_numbers=(5, 6, 7, 8, 9),
            test_modules=(
                "tests/test_sectors.py",
                "tests/test_corpus.py",
                "tests/test_figures.py",
            ),
            validation_contract=(
                "Sector tables, gross/net totals, and plotted bars are asserted against the engine."
            ),
        ),
        MethodValidationRow(
            lane="Capability graph",
            decision_question="Which upstream capabilities unlock downstream optionality?",
            engine_methods=(
                "tech_tree.build_graph",
                "tech_tree.leverage_scores",
                "analysis.capability_reach_scores",
            ),
            data_inputs=("data/tech_tree.yaml",),
            figure_numbers=(10, 11, 12),
            test_modules=(
                "tests/test_tech_tree.py",
                "tests/test_analysis.py",
                "tests/test_figures.py",
            ),
            validation_contract=(
                "DAG validity, reach/leverage ranks, and plotted node values are regression-tested."
            ),
        ),
        MethodValidationRow(
            lane="Fermi uncertainty",
            decision_question="Which hard-to-source assumptions drive the range?",
            engine_methods=(
                "fermi.FermiModel.estimate",
                "fermi.FermiModel.monte_carlo",
                "fermi.FermiModel.monte_carlo_comonotonic",
                "LearningCurve.parity_year",
            ),
            data_inputs=("data/fermi_models.yaml", "data/learning_curves.yaml"),
            figure_numbers=(13, 14, 15, 16),
            test_modules=(
                "tests/test_fermi.py",
                "tests/test_learning_curve.py",
                "tests/test_figures.py",
            ),
            validation_contract=(
                "Hand-computed factor products, seeded draws, and parity math "
                "bind uncertainty figures."
            ),
        ),
        MethodValidationRow(
            lane="Projection bounds",
            decision_question="Where do CAGR paths hit finite adoption ceilings?",
            engine_methods=(
                "analysis.aggregate_scenario_band",
                "analysis.aggregate_projection_mc",
                "analysis.aggregate_vs_tam",
                "analysis.time_to_tam_saturation",
                "analysis.scenario_expected_value",
            ),
            data_inputs=("data/projections.yaml", "data/sectors.yaml"),
            figure_numbers=(17, 18, 19, 20, 21, 22, 23),
            test_modules=(
                "tests/test_projections.py",
                "tests/test_analysis.py",
                "tests/test_figures.py",
            ),
            validation_contract=(
                "Scenario ordering, seeded MC, TAM order, and plotted series are tested."
            ),
        ),
        MethodValidationRow(
            lane="Venture economics",
            decision_question="Which archetypes survive unit-economics and capital-return tests?",
            engine_methods=(
                "business_plan.gross_margin",
                "business_plan.npv",
                "business_plan.irr",
                "business_plan.mirr",
                "business_plan.npv_profile",
            ),
            data_inputs=("data/business_plans.yaml",),
            figure_numbers=(24, 25, 26, 27, 28),
            test_modules=(
                "tests/test_business_plan.py",
                "tests/test_redteam_followups.py",
                "tests/test_figures.py",
            ),
            validation_contract=(
                "Cash-flow arithmetic, terminal-value brackets, and plotted "
                "sensitivities are bound."
            ),
        ),
        MethodValidationRow(
            lane="Frontier diligence",
            decision_question="Which low-TRL claims deserve sizing rather than watchlisting?",
            engine_methods=(
                "corpus.frontier_sectors",
                "corpus.frontier_capabilities",
                "analysis.frontier_diligence_ladder",
            ),
            data_inputs=(
                "data/sectors.yaml",
                "data/tech_tree.yaml",
                "data/evidence_register.yaml",
            ),
            figure_numbers=(29, 30, 39),
            test_modules=(
                "tests/test_analysis.py",
                "tests/test_figures.py",
                "tests/test_manuscript_consistency.py",
            ),
            validation_contract=(
                "Frontier counts, diligence gates, and speculative Fermi bands "
                "are generated, not typed."
            ),
        ),
        MethodValidationRow(
            lane="Portfolio allocation",
            decision_question="How do return, risk, concentration, and sensitivity interact?",
            engine_methods=(
                "analysis.sector_risk_return",
                "analysis.portfolio_allocation",
                "analysis.sector_attractiveness",
                "analysis.growth_contribution",
                "analysis.aggregate_cagr_sensitivity",
            ),
            data_inputs=("data/sectors.yaml", "data/projections.yaml"),
            figure_numbers=(31, 32, 33, 34, 35),
            test_modules=("tests/test_analysis.py", "tests/test_figures.py"),
            validation_contract=(
                "Weight sums, risk bounds, ranking stability, and plotted values are tested."
            ),
        ),
        MethodValidationRow(
            lane="Source governance",
            decision_question="Which facts are fresh, strong, moved, or still gapped?",
            engine_methods=(
                "analysis.source_freshness_summary",
                "analysis.evidence_coverage_matrix",
                "analysis.evidence_source_mix",
                "analysis.evidence_gap_priorities",
                "analysis.recalibration_decision_table",
            ),
            data_inputs=(
                "data/evidence_register.yaml",
                "data/recalibration_decisions.yaml",
            ),
            figure_numbers=(36, 37, 38),
            test_modules=(
                "tests/test_analysis.py",
                "tests/test_evidence.py",
                "tests/test_manuscript_consistency.py",
                "tests/test_figures.py",
            ),
            validation_contract=(
                "Checked dates, source keys, gap scores, and revised/held values are asserted."
            ),
        ),
        MethodValidationRow(
            lane="Render QA",
            decision_question=(
                "Did the final PDF/HTML hydrate every generated surface and disclose "
                "statistical visual assumptions?"
            ),
            engine_methods=(
                "analysis.statistical_visualization_audit",
                "analysis.visualization_scholarship_standard_summary",
                "analysis.statistical_visualization_lane_strength",
                "analysis.visualization_disclosure_channel_summary",
                "analysis.visualization_scholarship_gap_priorities",
                "visualization_scholarship.load_visualization_scholarship",
                "figures.render_all",
                "figures._build_statistical_visualization_audit_spec",
                "figures._build_visualization_scholarship_matrix_spec",
                "figures._build_visualization_scholarship_standard_coverage_spec",
                "figures._build_statistical_visualization_lane_strength_spec",
                "figures._build_visualization_disclosure_channel_depth_spec",
                "figures._build_visualization_scholarship_gap_priority_spec",
                "validate_figures.build_figure_manifest",
                "build_manuscript.assemble",
                "audit_rendered_outputs.audit",
            ),
            data_inputs=(
                "data/visualization_scholarship.yaml",
                "manuscript/*.md",
                "output/figures/figure_manifest.json",
            ),
            figure_numbers=(40, 41, 42, 43, 44, 45, 46),
            test_modules=(
                "tests/test_build.py",
                "tests/test_figures.py",
                "tests/test_analysis.py",
                "tests/test_rendered_output_audit.py",
            ),
            validation_contract=(
                "Registry count, captions, contact sheets, statistical disclosure, "
                "raw-token audit, and render hygiene are tested."
            ),
        ),
    ]
    covered = sorted(n for row in rows for n in row.figure_numbers)
    expected = list(range(1, 47))
    if covered != expected:
        raise ValueError(f"method validation figure coverage drifted: {covered!r} != {expected!r}")
    return rows


def statistical_visualization_audit(
    corpus: EntoTechCorpus,
) -> list[StatisticalVisualizationAuditRow]:
    """Audit method lanes against the figure suite's statistical disclosure standards.

    This method translates visualization scholarship into a tested corpus object:
    lanes score whether their figures provide magnitude context, uncertainty/range
    disclosure, comparisons or sensitivity, source/provenance context, and explicit
    method/test traceability. It does not rate aesthetics. It checks whether the
    visual argument gives readers enough statistical context before asking them to
    trust a decision claim.
    """
    range_lanes = {
        "Fermi uncertainty",
        "Projection bounds",
        "Venture economics",
        "Frontier diligence",
        "Portfolio allocation",
    }
    comparator_lanes = {
        "Executive synthesis",
        "Market landscape",
        "Capability graph",
        "Fermi uncertainty",
        "Projection bounds",
        "Venture economics",
        "Portfolio allocation",
        "Source governance",
        "Render QA",
    }
    provenance_lanes = {
        "Executive synthesis",
        "Corpus and provenance",
        "Frontier diligence",
        "Source governance",
        "Render QA",
    }
    scholarship_by_channel: dict[str, list[str]] = {
        channel: [] for channel in vs.VALID_DISCLOSURE_CHANNELS
    }
    for record in visualization_scholarship_rows():
        for channel in record.channels:
            scholarship_by_channel[channel].append(record.key)

    rows: list[StatisticalVisualizationAuditRow] = []
    for row in method_validation_matrix(corpus):
        magnitude_context = True
        range_or_distribution = row.lane in range_lanes
        sensitivity_or_comparator = row.lane in comparator_lanes
        source_or_provenance = row.lane in provenance_lanes
        method_traceability = bool(row.engine_methods and row.data_inputs and row.test_modules)
        present_channels: list[str] = []
        if magnitude_context:
            present_channels.append("magnitude_context")
        if range_or_distribution:
            present_channels.append("range_or_distribution")
        if sensitivity_or_comparator:
            present_channels.append("sensitivity_or_comparator")
        if source_or_provenance:
            present_channels.append("source_or_provenance")
        if method_traceability:
            present_channels.append("method_traceability")
        scholarship = tuple(
            dict.fromkeys(
                key
                for channel in present_channels
                for key in scholarship_by_channel.get(channel, [])
            )
        )
        rows.append(
            StatisticalVisualizationAuditRow(
                lane=row.lane,
                decision_question=row.decision_question,
                figure_numbers=row.figure_numbers,
                figure_count=len(row.figure_numbers),
                primary_statistical_task=_VISUAL_TASK_BY_LANE[row.lane],
                magnitude_context=magnitude_context,
                range_or_distribution_disclosure=range_or_distribution,
                sensitivity_or_comparator_disclosure=sensitivity_or_comparator,
                source_or_provenance_disclosure=source_or_provenance,
                method_traceability=method_traceability,
                scholarship_keys=scholarship,
            )
        )
    return rows


def method_lane_coverage_summary(corpus: EntoTechCorpus) -> list[MethodLaneCoverageRow]:
    """Summarize each validated decision lane by figures, methods, inputs, and tests.

    ``method_validation_matrix`` is the detailed contract. This function compresses
    it into a reader-facing balance audit: each lane must carry at least one figure,
    at least one engine method, at least one data input, and at least one regression
    test module. Figure 40 uses these rows so the visual QA surface is generated
    from the same analysis-level contract it claims to audit.
    """
    out: list[MethodLaneCoverageRow] = []
    for row in method_validation_matrix(corpus):
        if not row.figure_numbers:
            raise ValueError(f"method lane {row.lane!r} has no figures")
        if not row.engine_methods:
            raise ValueError(f"method lane {row.lane!r} has no engine methods")
        if not row.data_inputs:
            raise ValueError(f"method lane {row.lane!r} has no data inputs")
        if not row.test_modules:
            raise ValueError(f"method lane {row.lane!r} has no test modules")
        out.append(
            MethodLaneCoverageRow(
                lane=row.lane,
                decision_question=row.decision_question,
                figure_numbers=row.figure_numbers,
                figure_count=len(row.figure_numbers),
                engine_method_count=len(set(row.engine_methods)),
                data_input_count=len(set(row.data_inputs)),
                test_module_count=len(set(row.test_modules)),
                validation_contract=row.validation_contract,
            )
        )
    return out


@dataclass(frozen=True)
class RecalibrationDecisionRow:
    """One auditable prior-to-current corpus recalibration decision."""

    id: str
    target: str
    sector_id: str
    metric: str
    prior_value: float
    revised_value: float
    current_value: float
    unit: str
    source_keys: tuple[str, ...]
    source_type: str
    confidence: str
    tag: str
    decision: str
    rationale: str

    @property
    def delta(self) -> float:
        """Current-minus-prior delta in the row's native unit."""
        return self.current_value - self.prior_value

    @property
    def pct_change(self) -> float:
        """Current-minus-prior percent change; zero when no prior magnitude exists."""
        return self.delta / self.prior_value if self.prior_value else 0.0


def recalibration_decision_table(
    corpus: EntoTechCorpus,
    path: Path = RECALIBRATION_DECISIONS_YAML,
) -> list[RecalibrationDecisionRow]:
    """Load and validate the explicit quantitative recalibration decision table.

    Rows with ``decision: revised`` must match the live value in ``data/sectors.yaml``.
    This turns recalibration into a tested data artifact: a reader can see which
    values moved, which were held after source review, which source keys drove the
    decision, and what the current corpus value is.
    """
    data = load_yaml(path, allowed_top_keys={"meta", "decisions"})
    rows: list[RecalibrationDecisionRow] = []
    seen: set[str] = set()
    for i, raw in enumerate(data.get("decisions", [])):
        where = f"recalibration_decisions[{i}]"
        row = _parse_recalibration_row(corpus, raw, where=where)
        if row.id in seen:
            raise ValueError(f"duplicate recalibration id: {row.id}")
        if row.decision == "revised" and not math.isclose(
            row.current_value,
            row.revised_value,
            rel_tol=1e-9,
            abs_tol=1e-9,
        ):
            raise ValueError(
                f"{where} revised value {row.revised_value} does not match live "
                f"{row.target}={row.current_value}"
            )
        seen.add(row.id)
        rows.append(row)
    if not rows:
        raise ValueError(f"{path.name}: no recalibration decisions defined")
    return sorted(rows, key=lambda row: (row.decision != "revised", row.sector_id, row.metric))


def _parse_recalibration_row(
    corpus: EntoTechCorpus,
    raw: object,
    *,
    where: str,
) -> RecalibrationDecisionRow:
    """Parse one recalibration row and bind it to the live corpus target."""
    if not isinstance(raw, dict):
        raise ValueError(f"{where} must be a mapping")
    required = {
        "id",
        "target",
        "sector_id",
        "metric",
        "prior_value",
        "revised_value",
        "unit",
        "source_keys",
        "source_type",
        "confidence",
        "tag",
        "decision",
        "rationale",
    }
    missing = sorted(required - set(raw))
    if missing:
        raise ValueError(f"{where} missing required keys: {missing}")
    unknown = sorted(set(raw) - required)
    if unknown:
        raise ValueError(f"{where} unknown keys: {unknown}")

    decision = str(raw["decision"])
    if decision not in _RECALIBRATION_DECISIONS:
        raise ValueError(f"{where}.decision must be one of {sorted(_RECALIBRATION_DECISIONS)}")
    source_type = str(raw["source_type"])
    if source_type not in _SOURCE_TYPE_RANK:
        raise ValueError(f"{where}.source_type {source_type!r} not recognized")
    confidence = str(raw["confidence"])
    if confidence not in _CONFIDENCE_RANK:
        raise ValueError(f"{where}.confidence {confidence!r} not recognized")
    tag = str(raw["tag"])
    if tag not in {"FACT", "ESTIMATE", "MODEL"}:
        raise ValueError(f"{where}.tag {tag!r} not recognized")
    source_keys_raw = raw["source_keys"]
    if not isinstance(source_keys_raw, list) or not source_keys_raw:
        raise ValueError(f"{where}.source_keys must be a non-empty list")
    source_keys = tuple(str(key) for key in source_keys_raw)
    if not all(key and key.isupper() for key in source_keys):
        raise ValueError(f"{where}.source_keys must contain source-key strings")

    target = str(raw["target"])
    current_value = _current_recalibration_target_value(corpus, target, where=where)
    return RecalibrationDecisionRow(
        id=str(raw["id"]),
        target=target,
        sector_id=str(raw["sector_id"]),
        metric=str(raw["metric"]),
        prior_value=float(raw["prior_value"]),
        revised_value=float(raw["revised_value"]),
        current_value=current_value,
        unit=str(raw["unit"]),
        source_keys=source_keys,
        source_type=source_type,
        confidence=confidence,
        tag=tag,
        decision=decision,
        rationale=str(raw["rationale"]),
    )


def _current_recalibration_target_value(
    corpus: EntoTechCorpus,
    target: str,
    *,
    where: str,
) -> float:
    """Resolve a recalibration target string into the current corpus value."""
    parts = target.split(".")
    if len(parts) == 3 and parts[0] == "sectors":
        _scope, sector_id, metric = parts
        sector = corpus.sector_by_id(sector_id)
        if metric == "market_size_2024":
            return sector.market_size_2024
        if metric == "cagr":
            return sector.cagr
        if metric == "trl":
            return float(sector.trl)
    if len(parts) == 4 and parts[0] == "subsectors":
        _scope, sector_id, subsector_id, metric = parts
        sector = corpus.sector_by_id(sector_id)
        for sub in sector.subsectors:
            if sub.id == subsector_id:
                if metric == "market_size_2024":
                    return sub.market_size_2024
                if metric == "cagr":
                    return sub.cagr
                break
    raise ValueError(f"{where}.target {target!r} is not a supported corpus metric target")


@dataclass(frozen=True)
class FrontierDiligenceRow:
    """Diligence-gate status for a frontier sector, subsector, or capability."""

    item_id: str
    item_type: str
    name: str
    trl: int | None
    confidence: str
    market_2024_musd: float | None
    evidence_records: int
    gates_cleared: int
    gates_total: int
    next_gate: str

    @property
    def gate_fraction(self) -> float:
        return self.gates_cleared / self.gates_total if self.gates_total else 0.0


def frontier_diligence_ladder(corpus: EntoTechCorpus) -> list[FrontierDiligenceRow]:
    """Rank frontier items by how much of the diligence ladder they have cleared.

    The ladder is intentionally conservative: a frontier item needs source records,
    non-speculative market inputs, higher readiness, field/regulatory evidence, and
    a defined revenue-bearing artifact. Missing gates are surfaced as the next
    diligence question rather than being buried in an upside narrative.
    """
    rows: list[FrontierDiligenceRow] = []
    for sector in corpus.frontier_sectors():
        records = corpus.evidence_for_sector(sector.id)
        rows.append(
            _frontier_row(
                item_id=sector.id,
                item_type="sector",
                name=sector.name,
                trl=sector.trl,
                confidence=sector.market_size_2024_metric.provenance.confidence,
                market_2024_musd=sector.market_size_2024,
                records=records,
            )
        )

    for sector in corpus.sectors:
        for sub in sector.subsectors:
            confidence = sub.market_size_2024_metric.provenance.confidence
            if not (sector.frontier or confidence == "speculative"):
                continue
            records = corpus.evidence_for_sector(sector.id)
            rows.append(
                _frontier_row(
                    item_id=sub.id,
                    item_type="subsector",
                    name=sub.name,
                    trl=sector.trl,
                    confidence=confidence,
                    market_2024_musd=sub.market_size_2024,
                    records=records,
                )
            )

    graph = corpus.tech_tree
    for capability_id in corpus.frontier_capabilities():
        data = graph.nodes[capability_id]
        records = corpus.evidence_for_capability(capability_id)
        rows.append(
            _frontier_row(
                item_id=capability_id,
                item_type="capability",
                name=str(data["name"]),
                trl=int(data["trl"]),
                confidence=str(data["trl_metric"].provenance.confidence),
                market_2024_musd=None,
                records=records,
            )
        )

    return sorted(
        rows,
        key=lambda r: (r.gate_fraction, r.evidence_records, r.market_2024_musd or 0.0),
        reverse=True,
    )


def _frontier_row(
    *,
    item_id: str,
    item_type: str,
    name: str,
    trl: int | None,
    confidence: str,
    market_2024_musd: float | None,
    records: list[EvidenceRecord],
) -> FrontierDiligenceRow:
    """Build one frontier-diligence row from evidence records and metadata."""
    topics = {record.topic for record in records}
    gates = [
        ("source record", len(records) > 0),
        ("non-speculative market input", confidence != "speculative"),
        ("TRL >= 4", trl is not None and trl >= 4),
        ("field/regulatory evidence", bool(topics & _DILIGENCE_GATE_TOPICS)),
        ("revenue artifact", market_2024_musd is not None and market_2024_musd > 0),
    ]
    next_gate = next((label for label, cleared in gates if not cleared), "all gates clear")
    return FrontierDiligenceRow(
        item_id=item_id,
        item_type=item_type,
        name=name,
        trl=trl,
        confidence=confidence,
        market_2024_musd=market_2024_musd,
        evidence_records=len(records),
        gates_cleared=sum(1 for _label, cleared in gates if cleared),
        gates_total=len(gates),
        next_gate=next_gate,
    )
