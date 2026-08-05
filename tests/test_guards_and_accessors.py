"""Edge-case guard + accessor coverage (real temp YAML + real objects).

Closes the last uncovered branches: loader fail-closed guards, the sum-combine and
degenerate-factor Monte-Carlo paths, the logistic-floor solver, small accessors, and
the water-filling even-distribution fallback. Every test drives the real code against
real data or a real temporary YAML file parsed by the real loader.
"""

from __future__ import annotations

import textwrap

import pytest

from entotech import analysis as an
from entotech import projections as pj
from entotech import sectors as sc
from entotech.fermi import Factor, FermiModel, load_fermi_models
from entotech.project_paths import FIGURES_DIR, ensure_output_dirs

# --- fermi: sum-combine MC, degenerate comonotonic factor, empty-models guard -----


def test_fermi_sum_combine_monte_carlo():
    # combine="sum" exercises the np.sum branch of _combine inside monte_carlo.
    m = FermiModel(
        id="s",
        name="sum model",
        description="",
        combine="sum",
        point_method="linear",
        unit="x",
        factors=[Factor("a", "a", 1.0, 2.0, 3.0), Factor("b", "b", 4.0, 5.0, 6.0)],
    )
    r = m.monte_carlo(seed=1, n=2000)
    assert r.p10 < r.p50 < r.p90
    # symmetric triangulars: mean of the sum ≈ 2 + 5 = 7
    assert r.mean == pytest.approx(7.0, abs=0.2)


def test_fermi_comonotonic_degenerate_factor_reproducible():
    # A low==high factor takes the `draws[:, j] = f.mid` branch in the comonotonic MC.
    m = FermiModel(
        id="d",
        name="degenerate",
        description="",
        combine="product",
        point_method="geometric",
        unit="x",
        factors=[Factor("k", "k", 5.0, 5.0, 5.0), Factor("v", "v", 1.0, 2.0, 3.0)],
    )
    a = m.monte_carlo_comonotonic(seed=7, n=1000)
    b = m.monte_carlo_comonotonic(seed=7, n=1000)
    assert (a.p10, a.p50, a.p90) == (b.p10, b.p50, b.p90)  # reproducible
    assert a.p50 == pytest.approx(5.0 * 2.0, rel=0.05)  # k pinned at 5, median v == 2


def test_fermi_loader_empty_models_raises(tmp_path):
    p = tmp_path / "fermi.yaml"
    p.write_text("meta:\n  note: empty\nmodels: []\n", encoding="utf-8")
    with pytest.raises(ValueError, match="no Fermi models"):
        load_fermi_models(path=p)


# --- projections: logistic-floor solver branches + loader guards ------------------


def test_solve_logistic_floor_above_t50_reanchors():
    # t > t50 drives the x>=0 sigmoid branch; the solved floor must make the logistic
    # pass through target_at_t at t exactly.
    target, t, ceiling, t50, steep = 500.0, 2035.0, 1000.0, 2030.0, 0.5
    floor = pj.solve_logistic_floor(target, t, ceiling, t50, steep)
    assert pj.logistic_adoption(t, ceiling, t50, steep, floor=floor) == pytest.approx(target)


def test_solve_logistic_floor_raises_when_sigmoid_saturates():
    # t far above t50 → sigmoid ≈ 1 → denominator ≈ 0 → fail-closed.
    with pytest.raises(ValueError, match="sigmoid at t is ~1"):
        pj.solve_logistic_floor(500.0, 3000.0, 1000.0, 2030.0, 1.0)


def test_load_projection_params_empty_raises(tmp_path):
    p = tmp_path / "projections.yaml"
    p.write_text("meta:\n  note: x\nsectors: {}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="no sector projection params"):
        pj.load_projection_params(path=p)


def test_load_scenario_multipliers_bad_order_raises(tmp_path):
    p = tmp_path / "projections.yaml"
    p.write_text(
        textwrap.dedent(
            """
            defaults:
              scenarios:
                bear:
                  cagr_multiplier: {value: 1.5, source: x, confidence: low, tag: MODEL}
                base:
                  cagr_multiplier: {value: 1.0, source: x, confidence: low, tag: MODEL}
                bull:
                  cagr_multiplier: {value: 0.5, source: x, confidence: low, tag: MODEL}
            """
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="must be ordered"):
        pj.load_scenario_multipliers(path=p)


# --- sectors: Subsector.cagr accessor ---------------------------------------------


def test_subsector_cagr_accessor():
    sectors = sc.load_sectors()
    feed = next(s for s in sectors if s.id == "insect_feed")
    assert feed.subsectors  # has subsectors
    for sub in feed.subsectors:
        assert 0.0 < sub.cagr < 1.0  # exercises the .cagr property


# --- project_paths: ensure_output_dirs (idempotent, real fs) ----------------------


def test_ensure_output_dirs_creates_figures_dir():
    ensure_output_dirs()
    assert FIGURES_DIR.exists() and FIGURES_DIR.is_dir()


# --- analysis: water-fill even-distribution fallback ------------------------------


def test_water_fill_even_distribution_when_all_capped():
    # One weight over the cap, the rest at zero: capping it leaves the residual
    # uncapped total == 0, so the freed excess must go to the uncapped (zero) sector
    # only. The old "all" branch also pushed the capped sector back above max_weight,
    # silently violating the documented cap contract.
    out = an._water_fill_cap({"a": 1.0, "b": 0.0}, 0.5)
    assert sum(out.values()) == pytest.approx(1.0)
    assert set(out) == {"a", "b"}
    assert max(out.values()) <= 0.5 + 1e-12
    assert out["a"] == pytest.approx(0.5)


def test_water_fill_respects_cap_with_zero_weight_sector():
    # Two sectors over the cap and a third at zero: after capping both, the residual
    # excess goes to the zero-weight sector. Regression for the branch that previously
    # re-inflated the capped weights above max_weight.
    out = an._water_fill_cap({"a": 0.5, "b": 0.5, "c": 0.0}, 0.35)
    assert sum(out.values()) == pytest.approx(1.0)
    assert set(out) == {"a", "b", "c"}
    assert max(out.values()) <= 0.35 + 1e-12
    assert out["a"] == pytest.approx(0.35)
    assert out["b"] == pytest.approx(0.35)
    assert out["c"] == pytest.approx(0.30)
