"""Regression guards from the RedTeam re-assessment (real data + engine).

Each test pins a finding the adversarial pass surfaced so it cannot silently regress:
the TAM breach, the terminal-value-vs-capacity gap, headline-prose engine binding,
an independent percentile oracle, and the disclosed subsector-partition gap.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

from entotech import analysis as an
from entotech import business_plan as bp
from entotech.corpus import EntoTechCorpus
from entotech.fermi import Factor, FermiModel
from entotech.methodology import SIMULATION_DEFAULT_SEED, SIMULATION_FERMI_SAMPLE_SIZE
from entotech.project_paths import MANUSCRIPT_DIR
from entotech.simulation import triangular_ppf

# --- rank 1: the TAM breach is real, quantified, and pinned ----------------------


def test_aggregate_vs_tam_breach_is_pinned():
    c = EntoTechCorpus.load()
    avt = an.aggregate_vs_tam(c)
    # The recalibration pass pulls the uncapped roll-up back below the sum of TAMs;
    # individual sectors can still breach their own ceilings and remain auditable.
    assert avt.uncapped_total_musd < avt.sum_of_tams_musd
    assert avt.tam_capped_total_musd <= avt.sum_of_tams_musd
    # Exactly these 5 sectors breach their own TAM by 2035 — pinned so any CAGR/TAM
    # edit forces a re-review of the §7.1 / §7.5 upper-rail framing. farming_infrastructure
    # joined after the 2026-08-05 market refresh (900 -> 1400) lifted its 2035 CAGR path
    # above its TAM ceiling; the breach stays auditable via the saturation lens (fig 30).
    breaching = {b.sector_id for b in avt.breaches}
    assert breaching == {
        "structural_pest_control",
        "insect_feed",
        "insect_food",
        "insect_biomaterials",
        "farming_infrastructure",
    }
    # Structural pest control is now the largest multiple (~1.56x its $9B TAM).
    structural = next(b for b in avt.breaches if b.sector_id == "structural_pest_control")
    assert structural.multiple == pytest.approx(14059.973 / 9000, rel=0.01)
    # Insect feed remains a material breach (~1.46x its $12B TAM).
    feed = next(b for b in avt.breaches if b.sector_id == "insect_feed")
    assert feed.multiple == pytest.approx(17462.298 / 12000, rel=0.01)
    # Farming infrastructure joined after the market refresh (~1.30x its $8B TAM).
    farming = next(b for b in avt.breaches if b.sector_id == "farming_infrastructure")
    assert farming.multiple == pytest.approx(10402.1 / 8000, rel=0.01)


# --- rank 3: terminal-value perpetuity seed vs nameplate operating-profit ceiling -


def test_terminal_value_seed_exceeds_nameplate_capacity_is_bounded():
    # The Gordon perpetuity capitalizes the year-5 cashflow, which for every gordon
    # plan EXCEEDS that plan's own unit-economics steady-state operating profit. Pin
    # the ratio so the (disclosed, §8.3) overstatement cannot silently grow.
    for p in bp.load_business_plans().values():
        if p.terminal_method != "gordon":
            continue
        nameplate_musd = p.economics.annual_operating_profit / 1e6
        seed = p.cashflows_musd[-1]
        assert nameplate_musd > 0
        ratio = seed / nameplate_musd
        # Currently 4.7x–9.4x; bound at 12x to catch silent growth (documented in §8.3).
        assert 1.0 < ratio < 12.0, (
            f"{p.id}: TV seed {seed} vs nameplate {nameplate_musd:.1f} = {ratio:.1f}x"
        )


# --- rank 10: independent percentile oracle (not the engine asserting itself) -----


def test_monte_carlo_percentiles_match_closed_form_triangular():
    # A single triangular factor: the MC percentiles must match the analytic inverse
    # CDF (_triangular_ppf), an oracle independent of the percentile() call under test.
    m = FermiModel(
        id="t",
        name="single triangular",
        description="",
        combine="product",
        point_method="geometric",
        unit="x",
        factors=[Factor("a", "a", 0.0, 5.0, 10.0)],
    )
    r = m.monte_carlo(seed=2024, n=200000)
    import numpy as np

    q = triangular_ppf(np.array([0.10, 0.50, 0.90]), 0.0, 5.0, 10.0)
    assert r.p10 == pytest.approx(float(q[0]), rel=0.03)
    assert r.p50 == pytest.approx(float(q[1]), rel=0.02)
    assert r.p90 == pytest.approx(float(q[2]), rel=0.02)


def test_comonotonic_band_matches_shared_quantile_closed_form():
    # Comonotonic sampling drives every factor by ONE shared quantile, so the p10/p90
    # equal the product of each factor's inverse-CDF at 0.10/0.90 — a closed-form oracle.
    import numpy as np

    facs = [Factor("a", "a", 1.0, 2.0, 4.0), Factor("b", "b", 10.0, 20.0, 30.0)]
    m = FermiModel(
        id="c",
        name="c",
        description="",
        combine="product",
        point_method="geometric",
        unit="x",
        factors=facs,
    )
    r = m.monte_carlo_comonotonic(seed=2024, n=200000)
    for p_attr, qv in (("p10", 0.10), ("p90", 0.90)):
        expected = 1.0
        for f in facs:
            expected *= float(triangular_ppf(np.array([qv]), f.low, f.mid, f.high)[0])
        assert getattr(r, p_attr) == pytest.approx(expected, rel=0.03)


# --- rank 9: subsector partition gap is disclosed, not silent ---------------------


def test_subsector_partition_gaps_are_disclosed():
    # Subsectors are illustrative slices, not an exhaustive partition. The §4 intro
    # discloses this; assert the disclosure exists so the gap is never silent.
    deep = (MANUSCRIPT_DIR / "04_sector_deep_dives.md").read_text(encoding="utf-8")
    assert "not\nan exhaustive partition" in deep or "not an exhaustive partition" in deep
    # And the two worst-gap sectors (sericulture, pharma) carry an inline note.
    assert "of the $6.0B scope" in deep
    assert "the $0.8B headline includes unlisted" in deep


# --- rank 6: headline prose is bound to the engine (via the assembled manuscript) -


def _assembled() -> str:
    scripts_dir = Path(__file__).resolve().parents[1] / "scripts"
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    spec = importlib.util.spec_from_file_location(
        "_build_ms_rt", scripts_dir / "build_manuscript.py"
    )
    if spec is None or spec.loader is None:
        raise ImportError("could not load build_manuscript.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["_build_ms_rt"] = mod
    spec.loader.exec_module(mod)
    return mod.assemble()


def test_headline_prose_bound_to_engine_in_assembled_manuscript():
    # The exec-summary and conclusion headline figures are now {{placeholders}}; the
    # build fails loud on any unresolved one, so the assembled doc must carry the
    # rounded engine values (closing the previously-unbound-prose gap).
    md = _assembled()
    c = EntoTechCorpus.load()
    feed = c.fermi_models["feed_protein_displaceable"]
    mc = feed.monte_carlo(seed=SIMULATION_DEFAULT_SEED, n=SIMULATION_FERMI_SAMPLE_SIZE)
    assert f"${round(feed.estimate() / 1000, 1)}B point" in md
    assert f"P10 ${round(mc.p10 / 1000, 1)}B" in md
    assert f"P90 ${round(mc.p90 / 1000, 1)}B" in md
    assert f"~${round(c.total_market_2024() / 1000, 1)}B" in md  # conclusion 2024
    assert f"~${round(c.total_market_2035_base() / 1000, 1)}B" in md  # conclusion 2035
    assert "{{" not in md  # nothing unresolved survived assembly


# --- sanity: the BSF Fermi now carries the fresh->dry moisture step ---------------


def test_bsf_fermi_has_dry_matter_step():
    c = EntoTechCorpus.load()
    bsf = c.fermi_models["bsf_farm_unit_economics"]
    factor_ids = [f.id for f in bsf.factors]
    assert "larval_dry_matter_fraction" in factor_ids
    # The dry-matter step precedes the dry-basis protein fraction.
    assert factor_ids.index("larval_dry_matter_fraction") < factor_ids.index("protein_fraction")
    # Corrected point is ~$4-5M (was ~$12.6M before the moisture fix).
    assert 3.0 < bsf.estimate() < 6.0
