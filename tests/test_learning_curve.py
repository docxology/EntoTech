"""Tests for the experience-curve (Wright's law) parity model (hand calc)."""

import pytest

from entotech import learning_curve as lc


def test_wright_exponent_and_cost_halving():
    # learning_rate 0.5 -> exponent log2(0.5) = -1; doubling cum halves cost.
    assert lc.wright_exponent(0.5) == pytest.approx(-1.0)
    assert lc.wright_cost(100.0, 10.0, 20.0, 0.5) == pytest.approx(50.0)
    assert lc.wright_cost(100.0, 10.0, 40.0, 0.5) == pytest.approx(25.0)  # two doublings


def test_wright_exponent_validation():
    for bad in (0.0, 1.0, -0.1, 1.5):
        with pytest.raises(ValueError, match="learning_rate"):
            lc.wright_exponent(bad)


def test_doublings_to_parity_hand_calc():
    # cost0 100, benchmark 50, lr 0.5 -> exactly 1 doubling (cost halves per doubling).
    assert lc.doublings_to_parity(100.0, 50.0, 0.5) == pytest.approx(1.0)
    # Already at/below benchmark -> 0 doublings.
    assert lc.doublings_to_parity(40.0, 50.0, 0.5) == 0.0


def test_parity_cumulative_round_trip():
    # The cumulative at parity, fed back into wright_cost, must equal the benchmark.
    cum = lc.parity_cumulative(2200.0, 200.0, 1500.0, 0.15)
    assert lc.wright_cost(2200.0, 200.0, cum, 0.15) == pytest.approx(1500.0, rel=1e-9)


def test_loaded_curve_cost_declines_and_reaches_parity():
    curve = lc.load_learning_curves()["insect_feed_meal"]
    # Cost is monotone non-increasing as cumulative production grows.
    costs = [curve.cost_in_year(y) for y in range(2024, 2036)]
    assert all(b <= a + 1e-9 for a, b in zip(costs, costs[1:], strict=False))
    # Starts at the initial cost in the base year.
    assert costs[0] == pytest.approx(curve.initial_cost_usd_per_t)
    # Reaches fishmeal parity within the projection window (a real, dated answer).
    py = curve.parity_year()
    assert py is not None and 2024 < py <= 2035
    # At the parity year the modeled cost is at/below the benchmark.
    assert curve.cost_in_year(py) <= curve.benchmark_price_usd_per_t + 1e-6


def test_cumulative_is_increasing():
    curve = lc.load_learning_curves()["insect_feed_meal"]
    cums = [curve.cumulative_kt(y) for y in range(2024, 2036)]
    assert all(b > a for a, b in zip(cums, cums[1:], strict=False))
    assert cums[0] == pytest.approx(curve.cumulative_2024_kt)


def test_loader_empty_raises(tmp_path):
    p = tmp_path / "learning_curves.yaml"
    p.write_text("meta:\n  note: x\ncurves: []\n", encoding="utf-8")
    with pytest.raises(ValueError, match="no learning curves"):
        lc.load_learning_curves(path=p)


def test_loader_rejects_unknown_meta_key(tmp_path):
    p = tmp_path / "learning_curves.yaml"
    p.write_text("meta:\n  typo: x\ncurves: []\n", encoding="utf-8")
    with pytest.raises(ValueError, match="meta unknown keys"):
        lc.load_learning_curves(path=p)


def test_loader_rejects_non_list_curves(tmp_path):
    p = tmp_path / "learning_curves.yaml"
    p.write_text("curves: {}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="no learning curves"):
        lc.load_learning_curves(path=p)


def test_learning_curve_rejects_invalid_learning_rate():
    with pytest.raises(ValueError, match="learning_rate"):
        lc.LearningCurve(
            id="x",
            name="x",
            initial_cost_usd_per_t=100.0,
            benchmark_price_usd_per_t=50.0,
            learning_rate=1.0,
            cumulative_2024_kt=10.0,
            annual_2024_kt=1.0,
            volume_cagr=0.1,
        )


def test_already_at_parity_returns_base_year():
    # If initial cost is already below benchmark, parity is the base year.
    c = lc.LearningCurve(
        id="x",
        name="x",
        initial_cost_usd_per_t=1000.0,
        benchmark_price_usd_per_t=1500.0,
        learning_rate=0.15,
        cumulative_2024_kt=100.0,
        annual_2024_kt=10.0,
        volume_cagr=0.2,
    )
    assert c.parity_year() == 2024
    assert c.doublings_to_parity() == 0.0


def test_wright_cost_rejects_nonpositive_cumulative():
    with pytest.raises(ValueError, match="positive"):
        lc.wright_cost(2000.0, 0.0, 100.0, 0.15)
    with pytest.raises(ValueError, match="positive"):
        lc.wright_cost(2000.0, 100.0, 0.0, 0.15)


def test_cumulative_kt_zero_growth_is_linear():
    c = lc.LearningCurve(
        id="x",
        name="x",
        initial_cost_usd_per_t=2000.0,
        benchmark_price_usd_per_t=1500.0,
        learning_rate=0.15,
        cumulative_2024_kt=100.0,
        annual_2024_kt=10.0,
        volume_cagr=0.0,
    )
    # With zero volume growth cumulative grows linearly: cum0 + annual*t.
    assert c.cumulative_kt(2024) == pytest.approx(100.0)
    assert c.cumulative_kt(2029) == pytest.approx(100.0 + 10.0 * 5)


def test_parity_year_none_when_unreachable_in_window():
    # A tiny benchmark the cost never reaches within the search window -> None.
    c = lc.LearningCurve(
        id="x",
        name="x",
        initial_cost_usd_per_t=2000.0,
        benchmark_price_usd_per_t=1.0,
        learning_rate=0.15,
        cumulative_2024_kt=100.0,
        annual_2024_kt=10.0,
        volume_cagr=0.05,
    )
    assert c.parity_year(max_year=2030) is None


def _curve_row(**override):
    row = {
        "id": "insect_feed_meal",
        "name": "Insect feed meal",
        "initial_cost_usd_per_t": {
            "value": 2000.0,
            "source": "s",
            "confidence": "low",
            "tag": "ESTIMATE",
        },
        "benchmark_price_usd_per_t": {
            "value": 1500.0,
            "source": "s",
            "confidence": "low",
            "tag": "ESTIMATE",
        },
        "learning_rate": {"value": 0.15, "source": "s", "confidence": "low", "tag": "ESTIMATE"},
        "cumulative_2024_kt": {
            "value": 200.0,
            "source": "s",
            "confidence": "low",
            "tag": "ESTIMATE",
        },
        "annual_2024_kt": {"value": 60.0, "source": "s", "confidence": "low", "tag": "ESTIMATE"},
        "volume_cagr": {"value": 0.20, "source": "s", "confidence": "low", "tag": "ESTIMATE"},
    }
    row.update(override)
    return row


def test_learning_curve_rejects_non_mapping():
    with pytest.raises(ValueError, match="must be mappings"):
        lc._parse("not a mapping")


def test_learning_curve_rejects_missing_required_keys():
    row = _curve_row()
    del row["learning_rate"]
    with pytest.raises(ValueError, match="missing required keys"):
        lc._parse(row)


def test_learning_curve_rejects_unknown_keys():
    with pytest.raises(ValueError, match="unknown keys"):
        lc._parse(_curve_row(typo=1))


def test_learning_curve_rejects_blank_id_and_name():
    with pytest.raises(ValueError, match="id must be a non-empty string"):
        lc._parse(_curve_row(id="   "))
    with pytest.raises(ValueError, match="name must be a non-empty string"):
        lc._parse(_curve_row(name=""))


def test_learning_curve_rejects_duplicate_id(tmp_path):
    curve_yaml = "meta: {note: test}\ncurves:\n" + "".join(
        "  - id: dup\n"
        f"    name: curve {i}\n"
        "    initial_cost_usd_per_t: {value: 2000, source: s, confidence: low, tag: ESTIMATE}\n"
        "    benchmark_price_usd_per_t: {value: 1500, source: s, confidence: low, tag: ESTIMATE}\n"
        "    learning_rate: {value: 0.15, source: s, confidence: low, tag: ESTIMATE}\n"
        "    cumulative_2024_kt: {value: 200, source: s, confidence: low, tag: ESTIMATE}\n"
        "    annual_2024_kt: {value: 60, source: s, confidence: low, tag: ESTIMATE}\n"
        "    volume_cagr: {value: 0.2, source: s, confidence: low, tag: ESTIMATE}\n"
        for i in (1, 2)
    )
    path = tmp_path / "learning_curves.yaml"
    path.write_text(curve_yaml, encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate learning curve id"):
        lc.load_learning_curves(path)
