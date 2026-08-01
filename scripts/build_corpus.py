#!/usr/bin/env python3
"""Build the EntoTech corpus and print a summary (thin orchestrator).

All computation lives in ``entotech``; this script only loads and reports.
"""

from __future__ import annotations

import _bootstrap  # noqa: F401  (sys.path setup)
from entotech import tech_tree as tt
from entotech.corpus import EntoTechCorpus
from entotech.methodology import (
    BASE_YEAR,
    HORIZON_YEAR,
    HORIZON_YEARS,
    SIMULATION_DEFAULT_SEED,
    SIMULATION_FERMI_SAMPLE_SIZE,
)


def _fmt_m(musd: float) -> str:
    sign = "-" if musd < 0 else ""
    return f"{sign}${abs(musd):.1f}M"


def main() -> int:
    corpus = EntoTechCorpus.load()
    print("=" * 70)
    print("EntoTech corpus loaded")
    print("=" * 70)
    print(f"sectors:               {len(corpus.sectors)}")
    print(f"total market {BASE_YEAR}:     ${corpus.total_market_2024() / 1000:.1f}B (USD)")
    print(f"total market {HORIZON_YEAR} base: ${corpus.total_market_2035_base() / 1000:.1f}B (USD)")
    fg = corpus.fastest_growing_sector()
    lg = corpus.largest_sector_2024()
    print(f"fastest growing:       {fg.name} ({fg.cagr * 100:.0f}% CAGR)")
    print(f"largest {BASE_YEAR}:          {lg.name} (${lg.market_size_2024 / 1000:.1f}B)")
    print(
        f"tech-tree nodes/edges: {corpus.tech_tree.number_of_nodes()}/{corpus.tech_tree.number_of_edges()}"
    )
    print(f"critical depth:        {tt.longest_chain_length(corpus.tech_tree)}")
    print(f"horizon:               {HORIZON_YEARS} years ({BASE_YEAR}->{HORIZON_YEAR})")
    revised = sum(row.decision == "revised" for row in corpus.recalibration_decisions)
    print(
        f"recalibrations:        {revised} revised / "
        f"{len(corpus.recalibration_decisions)} validated decisions"
    )
    bd = corpus.provenance_breakdown()
    print(
        f"provenance:            FACT={bd['FACT']:.0%} ESTIMATE={bd['ESTIMATE']:.0%} MODEL={bd['MODEL']:.0%}"
    )
    print("-" * 70)
    print(corpus.summary_table().to_string(index=False))
    print("-" * 70)
    for mid, model in corpus.fermi_models.items():
        mc = model.monte_carlo(seed=SIMULATION_DEFAULT_SEED, n=SIMULATION_FERMI_SAMPLE_SIZE)
        print(
            f"FERMI {mid}: point={model.estimate():,.0f} P10={mc.p10:,.0f} P50={mc.p50:,.0f} P90={mc.p90:,.0f} {model.unit}"
        )
    print("-" * 70)
    for pid, plan in corpus.business_plans.items():
        e = plan.economics
        print(
            f"PLAN {pid}: GM={e.gross_margin:.0%} break-even={e.break_even_units:,.0f} {plan.unit} NPV={_fmt_m(plan.npv())} IRR={plan.irr():.1%}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
