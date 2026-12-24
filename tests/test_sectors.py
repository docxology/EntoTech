"""Tests for the sector model against the real data/sectors.yaml."""

import textwrap

import pytest

from entotech.sectors import load_sectors, total_market_2024


def test_loads_at_least_eight_sectors():
    sectors = load_sectors()
    assert len(sectors) >= 8


def test_every_sector_has_two_subsectors_and_metrics():
    for s in load_sectors():
        assert len(s.subsectors) >= 2, f"{s.id} has <2 subsectors"
        assert s.market_size_2024 > 0
        assert 0 < s.cagr < 1
        assert 1 <= s.trl <= 9
        assert s.players and s.business_models


def test_total_market_is_sum():
    sectors = load_sectors()
    expected = sum(s.market_size_2024 for s in sectors)
    assert total_market_2024(sectors) == pytest.approx(expected)


def test_subsector_market_total():
    s = next(s for s in load_sectors() if s.id == "insect_feed")
    assert s.subsector_market_total() == pytest.approx(700 + 450 + 200)


def test_shipped_subsector_split_never_exceeds_sector_total():
    for s in load_sectors():
        assert s.subsector_market_total() <= s.market_size_2024, (
            f"{s.id} subsectors sum to {s.subsector_market_total()} "
            f"against a {s.market_size_2024} sector total"
        )


def test_subsector_overcount_raises(tmp_path):
    p = tmp_path / "overcount.yaml"
    p.write_text(
        textwrap.dedent(
            """
            sectors:
              - id: a
                name: A
                market_size_2024: {value: 100, source: x, confidence: low, tag: ESTIMATE}
                cagr: {value: 0.1, source: x, confidence: low, tag: ESTIMATE}
                trl: {value: 5, source: x, confidence: low, tag: ESTIMATE}
                subsectors:
                  - id: one
                    name: One
                    market_size_2024: {value: 80, source: x, confidence: low, tag: ESTIMATE}
                    cagr: {value: 0.1, source: x, confidence: low, tag: ESTIMATE}
                  - id: two
                    name: Two
                    market_size_2024: {value: 50, source: x, confidence: low, tag: ESTIMATE}
                    cagr: {value: 0.1, source: x, confidence: low, tag: ESTIMATE}
            """
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="exceeds sector market_size_2024"):
        load_sectors(p)


def test_all_metrics_count():
    s = next(s for s in load_sectors() if s.id == "insect_food")
    # 3 sector metrics (market, cagr, trl) + 2 per subsector * 2 subsectors = 7
    assert len(s.all_metrics()) == 3 + 2 * len(s.subsectors)


def test_duplicate_ids_raise(tmp_path):
    p = tmp_path / "dupe.yaml"
    p.write_text(
        textwrap.dedent(
            """
            sectors:
              - id: a
                name: A
                market_size_2024: {value: 1, source: x, confidence: low, tag: ESTIMATE}
                cagr: {value: 0.1, source: x, confidence: low, tag: ESTIMATE}
                trl: {value: 5, source: x, confidence: low, tag: ESTIMATE}
              - id: a
                name: A2
                market_size_2024: {value: 1, source: x, confidence: low, tag: ESTIMATE}
                cagr: {value: 0.1, source: x, confidence: low, tag: ESTIMATE}
                trl: {value: 5, source: x, confidence: low, tag: ESTIMATE}
            """
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="duplicate sector ids"):
        load_sectors(p)


def test_empty_sectors_raise(tmp_path):
    p = tmp_path / "empty.yaml"
    p.write_text("sectors: []\n", encoding="utf-8")
    with pytest.raises(ValueError, match="no sectors"):
        load_sectors(p)


def test_sector_rejects_non_boolean_frontier(tmp_path):
    p = tmp_path / "bad_frontier.yaml"
    p.write_text(
        textwrap.dedent(
            """
            sectors:
              - id: a
                name: A
                market_size_2024: {value: 1, source: x, confidence: low, tag: ESTIMATE}
                cagr: {value: 0.1, source: x, confidence: low, tag: ESTIMATE}
                trl: {value: 5, source: x, confidence: low, tag: ESTIMATE}
                frontier: "false"
            """
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="frontier must be boolean"):
        load_sectors(p)


def test_sector_projected_matches_compound_formula():
    s = next(x for x in load_sectors() if x.id == "insect_feed")
    assert s.projected(0) == pytest.approx(s.market_size_2024)
    assert s.projected(11) == pytest.approx(s.market_size_2024 * (1.0 + s.cagr) ** 11)
    # Monotone increasing for a positive CAGR.
    assert s.projected(11) > s.projected(5) > s.projected(0)
