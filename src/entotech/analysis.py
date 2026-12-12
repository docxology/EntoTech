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
from datetime import date, timedelta
from typing import Any, cast

import networkx as nx
import numpy as np

from . import projections as pj
from . import visualization_scholarship as vs
from .config import load_yaml, validate_meta
from .corpus import EntoTechCorpus
from .methodology import (
    BASE_YEAR,
    CONFIDENCE_RANK,
    CONFIDENCE_RISK,
    DILIGENCE_GATE_TOPICS,
    EVIDENCE_AS_OF,
    HORIZON_YEARS,
    MATURITY_WEIGHT_DEFAULT,
    MAX_WEIGHT_DEFAULT,
    NUMERICAL_TOLERANCE,
    ONE_PCT_SHOCK,
    PORTFOLIO_SENSITIVITY_CONCENTRATION_CAPS,
    PORTFOLIO_SENSITIVITY_CONFIDENCE_WEIGHTS,
    PORTFOLIO_SENSITIVITY_RISK_FLOORS,
    PORTFOLIO_SENSITIVITY_SCENARIO_DEPENDENCE,
    RETURN_CEILING_DEFAULT,
    RISK_EPS,
    RISK_FLOOR_DEFAULT,
    SATURATION_HORIZON_YEAR,
    SIMULATION_AGGREGATE_SAMPLE_SIZE,
    SIMULATION_CONFIDENCE_LEVEL,
    SIMULATION_DEFAULT_SEED,
    SIMULATION_DIAGNOSTIC_BATCH_COUNT,
    SIMULATION_QUANTILE_METHOD,
    SIMULATION_QUANTILE_STABILITY_TARGET,
    SIMULATION_RELATIVE_MCSE_TARGET,
    SOURCE_STALE_AFTER_DAYS,
    SOURCE_TYPE_RANK,
)
from .project_paths import SECTOR_DEPTH_YAML
from .provenance import parse_metric
from .simulation import (
    MonteCarloDiagnostics,
    monte_carlo_diagnostics,
    sample_triangular,
    sample_uniforms,
)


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
        # Report on the same floored basis the allocation weights by
        # (max(risk, risk_floor)); otherwise the headline ratio overstates the
        # return-per-risk actually used to construct the portfolio.
        return self.return_cagr / self.weighting_risk if self.weighting_risk > 0 else float("inf")


def sector_risk_return(
    corpus: EntoTechCorpus,
    *,
    maturity_weight: float = 0.5,
    risk_floor: float = RISK_FLOOR_DEFAULT,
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
        confidence_risk = CONFIDENCE_RISK[conf]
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


def _validate_nonnegative_finite(values: dict[str, float], *, function: str, name: str) -> None:
    """Fail closed on negative or non-finite mapping entries, naming key and value."""
    for key, value in values.items():
        if not math.isfinite(value) or value < 0.0:
            raise ValueError(
                f"{function}: {name}[{key!r}] must be finite and non-negative, got {value!r}"
            )


def _water_fill_cap(weights: dict[str, float], max_weight: float) -> dict[str, float]:
    """Cap each weight at ``max_weight`` and redistribute the excess proportionally.

    Input weights must be finite, non-negative, non-empty, and sum to a positive
    finite total; they need not already be normalized (they are normalized to unit
    mass before water-filling, so end-of-run normalization cannot re-inflate a
    capped weight). Iterative water-filling clamps weights above the cap and shares
    the freed mass among the still-uncapped weights in proportion to their current
    value, repeating until no weight exceeds the cap. The output sums to 1 and
    respects ``max_weight``. Requires ``max_weight >= 1/N`` (else no feasible
    capped allocation sums to 1).
    """
    if not math.isfinite(max_weight) or not (0.0 < max_weight <= 1.0):
        raise ValueError(
            f"_water_fill_cap: max_weight must be finite and in (0, 1], got {max_weight!r}"
        )
    _validate_nonnegative_finite(weights, function="_water_fill_cap", name="weights")
    n = len(weights)
    if n == 0:
        raise ValueError("_water_fill_cap: weights must not be empty")
    if max_weight < 1.0 / n - NUMERICAL_TOLERANCE:
        raise ValueError(
            f"max_weight {max_weight} too small: cannot sum to 1 across {n} sectors "
            f"(need max_weight >= 1/N = {1.0 / n:.4f})"
        )
    try:
        total = math.fsum(weights.values())
    except OverflowError as exc:
        raise ValueError("_water_fill_cap: weights sum overflows to a non-finite total") from exc
    if not math.isfinite(total) or total <= 0.0:
        raise ValueError(
            f"_water_fill_cap: weights must sum to a positive finite total, got {total!r}"
        )
    # Normalize up front: redistribution arithmetic assumes unit mass, and
    # normalizing only at the end could push capped weights back above the cap.
    w = {k: v / total for k, v in weights.items()}
    capped: set[str] = set()
    for _ in range(n + 1):  # at most N rounds can newly cap a sector; +1 guard
        over = {k for k, v in w.items() if v > max_weight + NUMERICAL_TOLERANCE and k not in capped}
        if not over:
            break
        excess = math.fsum(w[k] - max_weight for k in over)
        for k in over:
            w[k] = max_weight
            capped.add(k)
        free = {k: w[k] for k in w if k not in capped}
        free_total = math.fsum(free.values())
        if free_total <= 0:  # every remaining uncapped weight is ~0
            # Give the freed excess to the uncapped sectors only. The old "all"
            # branch added it to the CAPPED sectors too, pushing them back above
            # max_weight — a silent violation of this function's documented cap
            # contract (reachable whenever raw weights include a zero-weight
            # sector and two or more sectors exceed the cap). With max_weight >=
            # 1/N and the weights summing to 1, excess/len(free) <= max_weight,
            # so the cap is preserved.
            for k in free:
                w[k] += excess / len(free)
            break
        for k in free:
            w[k] += excess * (free[k] / free_total)
    total = math.fsum(w.values())
    if not math.isfinite(total) or total <= 0.0:
        raise ValueError(
            f"_water_fill_cap: weights must sum to a positive finite total, got {total!r}"
        )
    result = {k: v / total for k, v in w.items()}
    # Renormalizing may move a capped weight a few ulps above the cap; shave any
    # such overshoot and give that mass to weights that still have headroom.
    overshoot = math.fsum(v - max_weight for v in result.values() if v > max_weight)
    if overshoot > 0.0:
        for k, v in result.items():
            if v > max_weight:
                result[k] = max_weight
        headroom = {k: max_weight - v for k, v in result.items() if v < max_weight}
        headroom_total = math.fsum(headroom.values())
        if headroom_total <= 0.0:
            # Every sector is already at the feasible cap (max_weight == 1/N);
            # the apparent overshoot is only normalization rounding.
            return result
        for k, room in headroom.items():
            result[k] += overshoot * (room / headroom_total)
    # Last-bit arithmetic must not leave a weight a hair above the documented cap.
    return {k: min(v, max_weight) for k, v in result.items()}


def portfolio_allocation(
    corpus: EntoTechCorpus,
    *,
    method: str = "risk_adjusted",
    maturity_weight: float = 0.5,
    risk_floor: float = RISK_FLOOR_DEFAULT,
    max_weight: float = MAX_WEIGHT_DEFAULT,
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
        raw = {x.sector_id: x.return_cagr / max(x.weighting_risk, RISK_EPS) for x in rr}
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
class PortfolioRankingSensitivityRow:
    """One point on the configured portfolio-ranking sensitivity surface."""

    parameter: str
    value: float
    ranking: tuple[str, ...]
    top_sector_id: str
    allocation: tuple[tuple[str, float], ...]


def portfolio_ranking_sensitivity(
    corpus: EntoTechCorpus,
) -> list[PortfolioRankingSensitivityRow]:
    """Stress portfolio rankings against configured policy assumptions.

    The surface varies one policy dimension at a time while holding the remaining
    methodology defaults fixed: confidence-versus-maturity weighting, the
    irreducible risk floor, the concentration cap, and shared-overlap dependence.
    Each row reports both the ranking and the normalized allocation, so a ranking
    change cannot be mistaken for a material capital change. These are deterministic
    policy sensitivities, not probabilities or confidence intervals.
    """
    rows: list[PortfolioRankingSensitivityRow] = []
    for value in PORTFOLIO_SENSITIVITY_CONFIDENCE_WEIGHTS:
        rows.append(
            _portfolio_sensitivity_row(
                corpus,
                parameter="confidence_weight",
                value=value,
                maturity_weight=1.0 - value,
                risk_floor=RISK_FLOOR_DEFAULT,
                max_weight=MAX_WEIGHT_DEFAULT,
                dependence=0.0,
            )
        )
    for value in PORTFOLIO_SENSITIVITY_RISK_FLOORS:
        rows.append(
            _portfolio_sensitivity_row(
                corpus,
                parameter="risk_floor",
                value=value,
                maturity_weight=MATURITY_WEIGHT_DEFAULT,
                risk_floor=value,
                max_weight=MAX_WEIGHT_DEFAULT,
                dependence=0.0,
            )
        )
    for value in PORTFOLIO_SENSITIVITY_CONCENTRATION_CAPS:
        rows.append(
            _portfolio_sensitivity_row(
                corpus,
                parameter="concentration_cap",
                value=value,
                maturity_weight=MATURITY_WEIGHT_DEFAULT,
                risk_floor=RISK_FLOOR_DEFAULT,
                max_weight=value,
                dependence=0.0,
            )
        )
    for value in PORTFOLIO_SENSITIVITY_SCENARIO_DEPENDENCE:
        rows.append(
            _portfolio_sensitivity_row(
                corpus,
                parameter="scenario_dependence",
                value=value,
                maturity_weight=MATURITY_WEIGHT_DEFAULT,
                risk_floor=RISK_FLOOR_DEFAULT,
                max_weight=MAX_WEIGHT_DEFAULT,
                dependence=value,
            )
        )
    return rows


def _portfolio_sensitivity_row(
    corpus: EntoTechCorpus,
    *,
    parameter: str,
    value: float,
    maturity_weight: float,
    risk_floor: float,
    max_weight: float,
    dependence: float,
) -> PortfolioRankingSensitivityRow:
    if not 0.0 <= dependence <= 1.0:
        raise ValueError("dependence must be in [0, 1]")
    rr = sector_risk_return(corpus, maturity_weight=maturity_weight, risk_floor=risk_floor)
    overlap_exposure = _sector_overlap_exposure(corpus)
    raw = {
        item.sector_id: item.return_cagr
        / max(item.weighting_risk, RISK_EPS)
        * max(0.0, 1.0 - dependence * overlap_exposure[item.sector_id])
        for item in rr
    }
    total = sum(raw.values())
    if total <= 0.0:
        raise ValueError("portfolio sensitivity produced a non-positive score total")
    weights = _water_fill_cap(
        {sector_id: score / total for sector_id, score in raw.items()}, max_weight
    )
    ranking = tuple(sorted(weights, key=lambda sector_id: (-weights[sector_id], sector_id)))
    return PortfolioRankingSensitivityRow(
        parameter=parameter,
        value=value,
        ranking=ranking,
        top_sector_id=ranking[0],
        allocation=tuple((sector_id, weights[sector_id]) for sector_id in ranking),
    )


def _sector_overlap_exposure(corpus: EntoTechCorpus) -> dict[str, float]:
    """Return each sector's configured pairwise overlap exposure, capped at one."""
    exposure = {sector.id: 0.0 for sector in corpus.sectors}
    for first, second, fraction in corpus.sector_overlaps:
        exposure[first] = min(1.0, exposure[first] + fraction)
        exposure[second] = min(1.0, exposure[second] + fraction)
    return exposure


@dataclass(frozen=True)
class AggregateMC:
    """Corpus-level Monte-Carlo projection result (USD millions at horizon)."""

    samples: np.ndarray
    p10: float
    p50: float
    p90: float
    mean: float
    sampling: str
    comonotonic: bool
    quantile_method: str


def aggregate_projection_mc(
    corpus: EntoTechCorpus,
    *,
    seed: int | None = None,
    n: int | None = None,
    comonotonic: bool = False,
    sampling: str = "random",
) -> AggregateMC:
    """Corpus-level 2035 market distribution.

    Each draw samples every sector's CAGR from a triangular band defined by the
    scenario multipliers (bear·CAGR, CAGR, bull·CAGR), projects to the horizon, and
    sums. Captures aggregate uncertainty the single-point roll-up hides. Reproducible.

    ``comonotonic=False`` (default): sectors are sampled independently, producing a
    diversification scenario. ``comonotonic=True``: one shared quantile drives every
    sector, producing a fully-positive-dependence stress scenario. Comonotonicity is
    an upper bound in convex order for sums with fixed marginals, but it is not a
    universal upper bound for every quantile-width statistic. The ratio of the two
    observed P10–P90 widths is therefore a scenario comparison, not a confidence
    interval or a theorem that the unknown band lies between them.
    """
    seed = SIMULATION_DEFAULT_SEED if seed is None else seed
    n = SIMULATION_AGGREGATE_SAMPLE_SIZE if n is None else n
    rng = np.random.default_rng(seed)
    m = corpus.scenario_multipliers
    totals = np.zeros(n, dtype=float)
    shared_u = sample_uniforms(rng, n, method=sampling) if comonotonic else None
    for s in corpus.sectors:
        lo, mid, hi = s.cagr * m["bear"], s.cagr * m["base"], s.cagr * m["bull"]
        # Sector load enforces cagr >= 0 and the loader orders bear<=base<=bull, so
        # the band is always well-ordered; sample_triangular fails loud otherwise
        # (the old silent lo>=hi collapse could hide an inverted band).
        rates = sample_triangular(rng, lo, mid, hi, n, sampling=sampling, shared_u=shared_u)
        totals += s.market_size_2024 * (1.0 + rates) ** HORIZON_YEARS
    quantiles = np.percentile(totals, [10, 50, 90], method=cast(Any, SIMULATION_QUANTILE_METHOD))
    return AggregateMC(
        samples=totals,
        p10=float(quantiles[0]),
        p50=float(quantiles[1]),
        p90=float(quantiles[2]),
        mean=float(np.mean(totals)),
        sampling=sampling,
        comonotonic=comonotonic,
        quantile_method=SIMULATION_QUANTILE_METHOD,
    )


def aggregate_projection_mc_diagnostics(
    result: AggregateMC,
    *,
    batch_count: int = SIMULATION_DIAGNOSTIC_BATCH_COUNT,
    confidence_level: float = SIMULATION_CONFIDENCE_LEVEL,
    relative_mcse_target: float = SIMULATION_RELATIVE_MCSE_TARGET,
    quantile_stability_target: float = SIMULATION_QUANTILE_STABILITY_TARGET,
) -> MonteCarloDiagnostics:
    """Return finite-draw precision diagnostics for an aggregate MC result."""
    return monte_carlo_diagnostics(
        result.samples,
        sampling=result.sampling,
        quantile_method=result.quantile_method,
        batch_count=batch_count,
        confidence_level=confidence_level,
        relative_mcse_target=relative_mcse_target,
        quantile_stability_target=quantile_stability_target,
    )


def aggregate_correlation_widening(
    corpus: EntoTechCorpus, *, seed: int | None = None, n: int | None = None
) -> dict[str, float]:
    """Compare independent and fully-correlated aggregate scenarios.

    Returns the independent and comonotonic P10–P90 widths and their ratio
    (``widening`` = comonotonic_width / independent_width). This computes a
    scenario contrast rather than asserting a universal dependence bound: convex
    order does not imply that every interquantile width is ordered.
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
    return_weight: float = 0.5,
    maturity_weight: float = 0.5,
    return_ceiling: float = RETURN_CEILING_DEFAULT,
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
    corpus: EntoTechCorpus, *, bump: float = ONE_PCT_SHOCK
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
    _validate_nonnegative_finite(weights, function="portfolio_risk", name="weights")
    _validate_nonnegative_finite(risks, function="portfolio_risk", name="risks")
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
    composite_risk = sum(w[k] * rr[k].weighting_risk for k in w)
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
    sorted by multiple — the same "report the honest comparison" pattern the
    framework applies to gross-vs-net market and independent-vs-comonotonic bands.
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
    horizon: int = SATURATION_HORIZON_YEAR,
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
# Method and visualization traceability contract.
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class MethodValidationRow:
    """One method-validation lane bound to figures, engines, inputs, and tests."""

    lane: str
    figure_numbers: tuple[int, ...]
    engine_methods: tuple[str, ...]
    data_inputs: tuple[str, ...]
    test_modules: tuple[str, ...]
    validation_contract: str

    @property
    def figure_count(self) -> int:
        return len(self.figure_numbers)


@dataclass(frozen=True)
class MethodLaneCoverageRow:
    """Compact coverage summary for a method-validation lane."""

    lane: str
    figure_numbers: tuple[int, ...]
    figure_count: int
    engine_method_count: int
    data_input_count: int
    test_module_count: int


@dataclass(frozen=True)
class VisualizationStandardSummaryRow:
    """Source coverage for one statistical-visualization standard."""

    standard: str
    source_count: int
    channel_count: int
    source_keys: tuple[str, ...]
    channels: tuple[str, ...]


@dataclass(frozen=True)
class StatisticalVisualizationAuditRow:
    """Disclosure-channel support for one method lane."""

    lane: str
    figure_numbers: tuple[int, ...]
    required_channels: tuple[str, ...]
    source_count: int
    standard_count: int
    weakest_channel: str


@dataclass(frozen=True)
class VisualizationDisclosureChannelRow:
    """Source and lane coverage for one disclosure channel."""

    channel: str
    source_count: int
    standard_count: int
    lane_count: int


@dataclass(frozen=True)
class VisualizationScholarshipGapRow:
    """Residual visualization-scholarship coverage gap."""

    standard: str
    source_count: int
    channel_count: int
    lane_count: int
    priority_score: int


@dataclass(frozen=True)
class SectorDepthAuditRow:
    sector_id: str
    name: str
    subsector_count: int
    capability_count: int
    evidence_record_count: int
    evidence_topic_count: int
    source_type_count: int
    strong_source_count: int
    projection_param_count: int
    fermi_model_count: int
    business_plan_count: int
    passed_lanes: int
    total_lanes: int
    depth_score: float
    missing_lanes: tuple[str, ...]
    next_lane: str

    @property
    def lane_count(self) -> int:
        return self.total_lanes

    @property
    def passed_lane_count(self) -> int:
        return self.passed_lanes

    @property
    def score(self) -> float:
        return self.depth_score

    @property
    def complete(self) -> bool:
        return not self.missing_lanes


@dataclass(frozen=True)
class EvidenceQualityRow:
    """Freshness and source-quality audit for one sector's diligence evidence.

    ``quality_score`` is a transparent normalized average of configured source-type
    and confidence ranks. It is a review signal, not a truth probability; stale or
    sparse evidence should trigger diligence rather than mechanically discount a
    market estimate.
    """

    sector_id: str
    name: str
    record_count: int
    topic_count: int
    source_type_count: int
    high_confidence_count: int
    strong_source_count: int
    stale_record_count: int
    gate_topic_count: int
    quality_score: float
    stale_record_ids: tuple[str, ...]


_SECTOR_DEPTH_TOP_KEYS = {"meta", "thresholds", "fermi_model_sector_links"}
_SECTOR_DEPTH_THRESHOLDS = (
    "min_subsectors",
    "min_capabilities",
    "min_evidence_records",
    "min_evidence_topics",
    "min_source_types",
    "min_strong_sources",
    "min_fermi_models",
    "min_business_plans",
)
_SECTOR_DEPTH_LANE_LABELS = {
    "min_subsectors": "subsector coverage",
    "min_capabilities": "Tech-Tree capability links",
    "min_evidence_records": "evidence record depth",
    "min_evidence_topics": "evidence-topic breadth",
    "min_source_types": "source-type breadth",
    "min_strong_sources": "strong-source depth",
    "projection_params": "projection coverage",
    "min_fermi_models": "Fermi uncertainty model",
    "min_business_plans": "business-plan archetype",
}
_STRONG_SOURCE_TYPES = {"official", "filing", "peer_reviewed"}


def _sector_depth_config(
    corpus: EntoTechCorpus,
) -> tuple[dict[str, int], dict[str, tuple[str, ...]]]:
    data = load_yaml(SECTOR_DEPTH_YAML, allowed_top_keys=_SECTOR_DEPTH_TOP_KEYS)
    validate_meta(data.get("meta"), {"note"}, SECTOR_DEPTH_YAML)
    threshold_rows = data.get("thresholds", {})
    if not isinstance(threshold_rows, dict):
        raise ValueError("sector_depth thresholds must be a mapping")
    missing = sorted(set(_SECTOR_DEPTH_THRESHOLDS) - set(threshold_rows))
    unknown = sorted(set(threshold_rows) - set(_SECTOR_DEPTH_THRESHOLDS))
    if missing or unknown:
        raise ValueError(f"sector_depth thresholds mismatch; missing={missing}, unknown={unknown}")
    thresholds: dict[str, int] = {}
    for key in _SECTOR_DEPTH_THRESHOLDS:
        metric = parse_metric(threshold_rows[key], where=f"sector_depth.{key}")
        if metric.tag != "MODEL":
            raise ValueError(f"sector_depth.{key} must be MODEL-tagged")
        raw_value = float(metric)
        if not raw_value.is_integer():
            raise ValueError(f"sector_depth.{key} must be an integer count")
        value = int(raw_value)
        if value < 0:
            raise ValueError(f"sector_depth.{key} must be non-negative")
        thresholds[key] = value

    sector_ids = {sector.id for sector in corpus.sectors}
    linked_models: dict[str, list[str]] = {sector_id: [] for sector_id in sector_ids}
    seen_model_ids: set[str] = set()
    for raw in data.get("fermi_model_sector_links", []):
        if not isinstance(raw, dict):
            raise ValueError("sector_depth Fermi link must be a mapping")
        required_link = {"model_id", "sector_ids", "rationale"}
        missing_link = sorted(required_link - set(raw))
        if missing_link:
            raise ValueError(f"sector_depth Fermi link missing required keys: {missing_link}")
        unknown_link = sorted(set(raw) - required_link)
        if unknown_link:
            raise ValueError(f"sector_depth Fermi link unknown keys: {unknown_link}")
        raw_ids = raw["sector_ids"]
        if (
            not isinstance(raw_ids, list)
            or not raw_ids
            or not all(isinstance(x, str) and x.strip() for x in raw_ids)
        ):
            raise ValueError(
                "sector_depth Fermi link sector_ids must be a non-empty list of strings"
            )
        rationale = raw["rationale"]
        if not isinstance(rationale, str) or not rationale.strip():
            raise ValueError("sector_depth Fermi link rationale must be a non-empty string")
        if len(raw_ids) != len(set(raw_ids)):
            raise ValueError(
                f"sector_depth Fermi link sector_ids must not contain duplicates: {raw_ids}"
            )
        model_id = raw["model_id"]
        if model_id not in corpus.fermi_models:
            raise ValueError(f"sector_depth references unknown Fermi model: {model_id}")
        if model_id in seen_model_ids:
            raise ValueError(f"sector_depth duplicates Fermi model link: {model_id}")
        seen_model_ids.add(model_id)
        unknown_sectors = set(raw["sector_ids"]) - sector_ids
        if unknown_sectors:
            raise ValueError(
                f"sector_depth model {model_id} references unknown sectors: "
                f"{sorted(unknown_sectors)}"
            )
        for sector_id in raw["sector_ids"]:
            linked_models[sector_id].append(model_id)
    return thresholds, {
        sector_id: tuple(sorted(model_ids)) for sector_id, model_ids in linked_models.items()
    }


def sector_depth_audit(corpus: EntoTechCorpus) -> list[SectorDepthAuditRow]:
    thresholds, fermi_by_sector = _sector_depth_config(corpus)
    rows: list[SectorDepthAuditRow] = []
    plan_counts = Counter(plan.sector for plan in corpus.business_plans.values())
    for sector in corpus.sectors:
        sector_evidence = corpus.evidence_for_sector(sector.id)
        capability_count = sum(
            1
            for node in corpus.tech_tree.nodes
            if sector.id in corpus.tech_tree.nodes[node]["enables"]
        )
        strong_source_count = sum(
            1
            for record in sector_evidence
            if record.confidence == "high" and record.source_type in _STRONG_SOURCE_TYPES
        )
        values = {
            "min_subsectors": len(sector.subsectors),
            "min_capabilities": capability_count,
            "min_evidence_records": len(sector_evidence),
            "min_evidence_topics": len({record.topic for record in sector_evidence}),
            "min_source_types": len({record.source_type for record in sector_evidence}),
            "min_strong_sources": strong_source_count,
            "min_fermi_models": len(fermi_by_sector[sector.id]),
            "min_business_plans": plan_counts[sector.id],
        }
        lane_pass = {key: values[key] >= thresholds[key] for key in _SECTOR_DEPTH_THRESHOLDS}
        lane_pass["projection_params"] = sector.id in corpus.projection_params
        missing_lanes = tuple(
            _SECTOR_DEPTH_LANE_LABELS[key] for key, ok in lane_pass.items() if not ok
        )
        passed_lanes = sum(1 for ok in lane_pass.values() if ok)
        total_lanes = len(lane_pass)
        rows.append(
            SectorDepthAuditRow(
                sector_id=sector.id,
                name=sector.name,
                subsector_count=len(sector.subsectors),
                capability_count=capability_count,
                evidence_record_count=len(sector_evidence),
                evidence_topic_count=values["min_evidence_topics"],
                source_type_count=values["min_source_types"],
                strong_source_count=strong_source_count,
                projection_param_count=1 if lane_pass["projection_params"] else 0,
                fermi_model_count=values["min_fermi_models"],
                business_plan_count=values["min_business_plans"],
                passed_lanes=passed_lanes,
                total_lanes=total_lanes,
                depth_score=passed_lanes / total_lanes,
                missing_lanes=missing_lanes,
                next_lane=missing_lanes[0] if missing_lanes else "monitor",
            )
        )
    return sorted(rows, key=lambda row: (row.depth_score, row.name))


def evidence_quality_audit(
    corpus: EntoTechCorpus, *, as_of: date | None = None
) -> list[EvidenceQualityRow]:
    """Audit evidence freshness, source strength, and diligence-gate coverage.

    The method intentionally keeps quality dimensions separate: a high-ranked,
    recent source does not turn an estimate into a fact, and a stale record is not
    deleted from the corpus. When ``as_of`` is omitted it defaults to the
    configured methodology snapshot ``EVIDENCE_AS_OF`` (so a manuscript build is
    reproducible across days); it falls back to ``date.today()`` only when that
    snapshot is unconfigured. An explicit ``as_of`` always wins.
    """
    if as_of is not None:
        audit_date = as_of
    elif EVIDENCE_AS_OF is not None:
        audit_date = EVIDENCE_AS_OF
    else:
        audit_date = date.today()
    stale_cutoff = audit_date - timedelta(days=SOURCE_STALE_AFTER_DAYS)
    max_source_rank = max(SOURCE_TYPE_RANK.values())
    max_confidence_rank = max(CONFIDENCE_RANK.values())
    rows: list[EvidenceQualityRow] = []
    for sector in corpus.sectors:
        records = corpus.evidence_for_sector(sector.id)
        stale_ids = tuple(
            sorted(record.id for record in records if record.checked_date < stale_cutoff)
        )
        quality_values: list[float] = []
        for record in records:
            try:
                source_rank = SOURCE_TYPE_RANK[record.source_type]
                confidence_rank = CONFIDENCE_RANK[record.confidence]
            except KeyError as exc:
                raise ValueError(
                    f"evidence quality config lacks ranking for {exc.args[0]!r}"
                ) from exc
            quality_values.append(
                (source_rank / max_source_rank + confidence_rank / max_confidence_rank) / 2
            )
        rows.append(
            EvidenceQualityRow(
                sector_id=sector.id,
                name=sector.name,
                record_count=len(records),
                topic_count=len({record.topic for record in records}),
                source_type_count=len({record.source_type for record in records}),
                high_confidence_count=sum(record.confidence == "high" for record in records),
                strong_source_count=sum(
                    record.confidence == "high" and record.source_type in _STRONG_SOURCE_TYPES
                    for record in records
                ),
                stale_record_count=len(stale_ids),
                gate_topic_count=sum(record.topic in DILIGENCE_GATE_TOPICS for record in records),
                quality_score=(
                    sum(quality_values) / len(quality_values) if quality_values else 0.0
                ),
                stale_record_ids=stale_ids,
            )
        )
    return sorted(rows, key=lambda row: (row.quality_score, row.name))


_SPEC_BUILDERS = {
    "fig_sector_market_bar": "_build_sector_market_bar_spec",
    "fig_fermi_distribution": "_build_fermi_distribution_spec",
    "fig_projection_fan": "_build_projection_fan_spec",
    "fig_leverage": "_build_leverage_spec",
    "fig_aggregate_mc": "_build_aggregate_mc_spec",
    "fig_sector_attractiveness": "_build_sector_attractiveness_spec",
    "fig_growth_waterfall": "_build_growth_waterfall_spec",
    "fig_aggregate_scenario_fan": "_build_aggregate_scenario_fan_spec",
    "fig_aggregate_cagr_sensitivity": "_build_aggregate_cagr_sensitivity_spec",
    "fig_capability_reach": "_build_capability_reach_spec",
}

_ROLE_DATA_INPUTS = {
    "landscape": ("data/sectors.yaml", "data/sector_overlap.yaml"),
    "frontier": ("data/sectors.yaml", "data/fermi_models.yaml", "data/evidence_register.yaml"),
    "capability": ("data/tech_tree.yaml", "data/sectors.yaml"),
    "uncertainty": ("data/fermi_models.yaml", "data/projections.yaml", "data/sectors.yaml"),
    "projection": ("data/projections.yaml", "data/sectors.yaml", "data/learning_curves.yaml"),
    "portfolio": ("data/sectors.yaml", "data/projections.yaml", "data/methodology.yaml"),
    "provenance": (
        "data/sectors.yaml",
        "data/claim_ledger.yaml",
        "data/evidence_register.yaml",
        "data/methodology.yaml",
    ),
    "venture": ("data/business_plans.yaml", "data/sectors.yaml"),
}

# Narrow overrides for renderers whose role-level lane is intentionally broader
# than their actual data surface. Keeping these explicit prevents the manifest from
# implying that every uncertainty/projection figure consumes every related dataset.
_FIGURE_DATA_INPUT_OVERRIDES = {
    "fig_fermi_distribution": ("data/fermi_models.yaml", "data/methodology.yaml"),
    "fig_fermi_correlation_bands": ("data/fermi_models.yaml", "data/methodology.yaml"),
    "fig_aggregate_mc": (
        "data/projections.yaml",
        "data/sectors.yaml",
        "data/methodology.yaml",
    ),
    "fig_experience_curve": ("data/learning_curves.yaml", "data/methodology.yaml"),
    "fig_mc_convergence": (
        "data/projections.yaml",
        "data/sectors.yaml",
        "data/methodology.yaml",
    ),
    "fig_biomimetic_transfer": (
        "data/biomimetics.yaml",
        "data/tech_tree.yaml",
        "data/evidence_register.yaml",
        "data/methodology.yaml",
    ),
    "fig_physical_scaling_bounds": ("data/biomimetics.yaml", "data/methodology.yaml"),
}

_ROLE_CHANNELS = {
    "landscape": ("magnitude_context", "source_or_provenance", "method_traceability"),
    "frontier": ("source_or_provenance", "sensitivity_or_comparator", "method_traceability"),
    "capability": ("magnitude_context", "source_or_provenance", "method_traceability"),
    "uncertainty": (
        "range_or_distribution",
        "sensitivity_or_comparator",
        "source_or_provenance",
        "method_traceability",
    ),
    "projection": (
        "range_or_distribution",
        "sensitivity_or_comparator",
        "source_or_provenance",
        "method_traceability",
    ),
    "portfolio": (
        "magnitude_context",
        "sensitivity_or_comparator",
        "source_or_provenance",
        "method_traceability",
    ),
    "provenance": ("source_or_provenance", "method_traceability"),
    "venture": (
        "magnitude_context",
        "sensitivity_or_comparator",
        "source_or_provenance",
        "method_traceability",
    ),
}


def method_validation_matrix(corpus: EntoTechCorpus) -> list[MethodValidationRow]:
    """Return the body-figure method matrix used by docs and manifest audits."""
    from . import figures

    sector_ids = {s.id for s in corpus.sectors}
    rows: list[MethodValidationRow] = []
    for entry in figures.FIGURE_ENTRIES:
        renderer = f"figures.{entry.renderer_key}"
        methods = [renderer]
        builder = _SPEC_BUILDERS.get(entry.renderer_key)
        if builder is not None:
            methods.insert(0, f"figures.{builder}")
        data_inputs = _FIGURE_DATA_INPUT_OVERRIDES.get(
            entry.renderer_key, _ROLE_DATA_INPUTS[entry.role]
        )
        if entry.role == "projection" and "insect_feed" not in sector_ids:
            raise ValueError("projection method rows require the insect_feed sector")
        rows.append(
            MethodValidationRow(
                lane=f"{entry.number:02d}_{entry.role}_{entry.slug[3:]}",
                figure_numbers=(entry.number,),
                engine_methods=tuple(methods),
                data_inputs=data_inputs,
                test_modules=("tests/test_figures.py", "tests/test_analysis.py"),
                validation_contract=(
                    "Rendered values, captions, and method metadata are bound to "
                    "the live corpus, registry, and regression tests."
                ),
            )
        )
    return rows


def method_lane_coverage_summary(corpus: EntoTechCorpus) -> list[MethodLaneCoverageRow]:
    """Summarize method matrix coverage by lane."""
    return [
        MethodLaneCoverageRow(
            lane=row.lane,
            figure_numbers=row.figure_numbers,
            figure_count=row.figure_count,
            engine_method_count=len(row.engine_methods),
            data_input_count=len(row.data_inputs),
            test_module_count=len(row.test_modules),
        )
        for row in method_validation_matrix(corpus)
    ]


def visualization_scholarship_rows() -> list[vs.VisualizationScholarshipRecord]:
    """Return the validated statistical-visualization source ledger."""
    return vs.load_visualization_scholarship()


def visualization_scholarship_standard_summary() -> list[VisualizationStandardSummaryRow]:
    """Summarize visualization-scholarship source coverage by standard."""
    records = visualization_scholarship_rows()
    by_standard: dict[str, list[vs.VisualizationScholarshipRecord]] = {}
    for record in records:
        for standard in record.standards:
            by_standard.setdefault(standard, []).append(record)
    rows: list[VisualizationStandardSummaryRow] = []
    for standard, standard_records in by_standard.items():
        channels = sorted({channel for row in standard_records for channel in row.channels})
        rows.append(
            VisualizationStandardSummaryRow(
                standard=standard,
                source_count=len(standard_records),
                channel_count=len(channels),
                source_keys=tuple(sorted(row.key for row in standard_records)),
                channels=tuple(channels),
            )
        )
    return sorted(rows, key=lambda row: (-row.source_count, row.standard))


def _role_from_lane(lane: str) -> str:
    parts = lane.split("_", 2)
    if len(parts) < 2:
        raise ValueError(f"method lane does not include a role: {lane}")
    return parts[1]


def _channels_for_lane(lane: str) -> tuple[str, ...]:
    return _ROLE_CHANNELS[_role_from_lane(lane)]


def statistical_visualization_audit(
    corpus: EntoTechCorpus,
) -> list[StatisticalVisualizationAuditRow]:
    """Bind method lanes to source-backed disclosure channels."""
    records = visualization_scholarship_rows()
    source_count_by_channel = Counter(channel for record in records for channel in record.channels)
    rows: list[StatisticalVisualizationAuditRow] = []
    for method_row in method_validation_matrix(corpus):
        required_channels = _channels_for_lane(method_row.lane)
        supporting = [
            record for record in records if set(record.channels).intersection(required_channels)
        ]
        weakest_channel = min(
            required_channels,
            key=lambda channel: (source_count_by_channel[channel], channel),
        )
        rows.append(
            StatisticalVisualizationAuditRow(
                lane=method_row.lane,
                figure_numbers=method_row.figure_numbers,
                required_channels=required_channels,
                source_count=len({record.key for record in supporting}),
                standard_count=len({std for record in supporting for std in record.standards}),
                weakest_channel=weakest_channel,
            )
        )
    return rows


def statistical_visualization_lane_strength(
    corpus: EntoTechCorpus,
) -> list[StatisticalVisualizationAuditRow]:
    """Return lane support rows sorted by source depth."""
    return sorted(
        statistical_visualization_audit(corpus),
        key=lambda row: (-row.source_count, row.lane),
    )


def visualization_disclosure_channel_summary(
    corpus: EntoTechCorpus,
) -> list[VisualizationDisclosureChannelRow]:
    """Summarize source depth and method-lane use by disclosure channel."""
    records = visualization_scholarship_rows()
    lanes = method_validation_matrix(corpus)
    rows: list[VisualizationDisclosureChannelRow] = []
    for channel in sorted(vs.VALID_DISCLOSURE_CHANNELS):
        source_records = [record for record in records if channel in record.channels]
        rows.append(
            VisualizationDisclosureChannelRow(
                channel=channel,
                source_count=len(source_records),
                standard_count=len({std for record in source_records for std in record.standards}),
                lane_count=sum(1 for lane in lanes if channel in _channels_for_lane(lane.lane)),
            )
        )
    return sorted(rows, key=lambda row: (-row.source_count, row.channel))


def visualization_scholarship_gap_priorities() -> list[VisualizationScholarshipGapRow]:
    """Rank residual standard-coverage gaps without inventing missing evidence."""
    standard_rows = visualization_scholarship_standard_summary()
    lane_rows = statistical_visualization_audit(EntoTechCorpus.load())
    lane_count_by_standard: Counter[str] = Counter()
    records = visualization_scholarship_rows()
    standards_by_channel: dict[str, set[str]] = {
        channel: set() for channel in vs.VALID_DISCLOSURE_CHANNELS
    }
    for record in records:
        for channel in record.channels:
            standards_by_channel[channel].update(record.standards)
    for lane in lane_rows:
        for channel in lane.required_channels:
            for standard in standards_by_channel[channel]:
                lane_count_by_standard[standard] += 1

    rows: list[VisualizationScholarshipGapRow] = []
    for row in standard_rows:
        source_gap = max(0, 3 - row.source_count)
        channel_gap = max(0, 2 - row.channel_count)
        priority = source_gap * 2 + channel_gap
        rows.append(
            VisualizationScholarshipGapRow(
                standard=row.standard,
                source_count=row.source_count,
                channel_count=row.channel_count,
                lane_count=lane_count_by_standard[row.standard],
                priority_score=priority,
            )
        )
    return sorted(rows, key=lambda row: (-row.priority_score, row.standard))
