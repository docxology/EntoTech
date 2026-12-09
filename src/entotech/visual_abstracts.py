"""Full-page visual abstracts for the EntoTech corpus.

Four 16x9 dashboards sit ahead of the numbered body figures in the manuscript:

* page 2 — the market landscape in one page
* page 3 — one capability core connects twelve sectors
* page 4 — evidence first, uncertainty explicit
* page 5 — decision surfaces, not single scores

Every displayed domain value is read from the live corpus or an analysis helper.
The module owns only presentation choices (positions, font sizes, colors); the
``*_summary`` / ``market_landscape_rows`` builders are matplotlib-free so tests
can bind each plotted value to its engine source.
"""

from __future__ import annotations

import textwrap
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TypedDict

import matplotlib

matplotlib.use("Agg")  # headless
import matplotlib.pyplot as plt  # noqa: E402
import networkx as nx  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Patch, Rectangle  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

from . import analysis as an  # noqa: E402
from . import figures  # noqa: E402
from .corpus import EntoTechCorpus  # noqa: E402
from .methodology import BUSINESS_PLAN_HURDLE_RATE, HORIZON_YEARS  # noqa: E402

# --------------------------------------------------------------------------- #
# Registry
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class VisualAbstractEntry:
    """One full-page visual abstract and its output filename."""

    page: int
    slug: str
    title: str
    caption: str
    alt_text: str
    renderer_key: str

    @property
    def filename(self) -> str:
        """PNG filename written by :func:`render_visual_abstracts`."""
        return f"{self.slug}.png"


VISUAL_ABSTRACT_ENTRIES: tuple[VisualAbstractEntry, ...] = (
    VisualAbstractEntry(
        page=2,
        slug="02_market_landscape",
        title="The market landscape in one page",
        caption=(
            "Ranked market size for every sector with growth and readiness "
            "annotations beside aggregate gross, net, horizon, and TAM-capped totals."
        ),
        alt_text=(
            "Horizontal bars rank each sector by current market size, annotated with "
            "CAGR and TRL, beside four KPI cards for gross market, net-of-overlap "
            "market, the horizon base projection, and the 2035 total capped at each "
            "sector's TAM."
        ),
        renderer_key="render_market_landscape",
    ),
    VisualAbstractEntry(
        page=3,
        slug="03_capability_core",
        title="One capability core connects twelve sectors",
        caption=(
            "Capability counts by layer, the critical dependency chain, the "
            "downstream reach of the shared foundations, and the bio-inspired transfer layer."
        ),
        alt_text=(
            "Capability-layer bar counts, a numbered critical dependency chain, a "
            "ranked downstream-reach chart for the shared foundations, and bio-inspired "
            "transfer tiles for principles, physical bounds, linked capabilities, "
            "linked sectors, and the lowest linked TRL."
        ),
        renderer_key="render_capability_core",
    ),
    VisualAbstractEntry(
        page=4,
        slug="04_evidence_uncertainty",
        title="Evidence first, uncertainty explicit",
        caption=(
            "Evidence provenance and source-type mix, the feed-protein Fermi band, "
            "Monte Carlo precision diagnostics, and source-reconciliation status."
        ),
        alt_text=(
            "Evidence source-type and provenance-tag bars, a feed-protein Fermi "
            "P10-P50-P90 band, Monte Carlo finite-draw precision tiles, and "
            "accessible, blocked, and partial source-reconciliation counts."
        ),
        renderer_key="render_evidence_uncertainty",
    ),
    VisualAbstractEntry(
        page=5,
        slug="05_decision_surface",
        title="Decision surfaces, not single scores",
        caption=(
            "Risk-return scatter with a complete sector table, risk-adjusted portfolio "
            "weights, and wrapped business-plan tiles carrying NPV and IRR values."
        ),
        alt_text=(
            "Composite risk versus CAGR scatter with bubble area for market size, a "
            "complete risk/return table covering every sector, ranked risk-adjusted "
            "portfolio weights with full sector names, and business-plan tiles with "
            "wrapped plan names plus NPV and IRR values."
        ),
        renderer_key="render_decision_surface",
    ),
)


def expected_visual_abstract_filenames() -> list[str]:
    """Return the four PNG filenames owned by the visual-abstract lane."""
    return [entry.filename for entry in VISUAL_ABSTRACT_ENTRIES]


# --------------------------------------------------------------------------- #
# Matplotlib-free data builders
# --------------------------------------------------------------------------- #


class MarketLandscapeRow(TypedDict):
    """One sector's ranked market-landscape row."""

    sector_id: str
    name: str
    market_2024_musd: float
    cagr: float
    trl: int
    market_2035_base_musd: float
    frontier: bool


def market_landscape_rows(corpus: EntoTechCorpus) -> list[MarketLandscapeRow]:
    """Rank every sector by 2024 market size with growth and readiness values.

    Sorted largest-market first; each row carries the exact engine values plotted
    in the page-2 bars and rankings.
    """
    rows: list[MarketLandscapeRow] = [
        {
            "sector_id": sector.id,
            "name": sector.name,
            "market_2024_musd": sector.market_size_2024,
            "cagr": sector.cagr,
            "trl": sector.trl,
            "market_2035_base_musd": sector.projected(HORIZON_YEARS),
            "frontier": sector.frontier,
        }
        for sector in corpus.sectors
    ]
    return sorted(rows, key=lambda row: row["market_2024_musd"], reverse=True)


def capability_core_summary(corpus: EntoTechCorpus) -> dict[str, Any]:
    """Capability layers, critical chain, reach ranking, and bio-inspired totals."""
    graph = corpus.tech_tree
    layer_counts = Counter(graph.nodes[node]["layer"] for node in graph.nodes())
    # Preserve the curated first-seen layer order from the Tech-Tree data.
    layer_order = list(layer_counts)
    chain = list(nx.dag_longest_path(graph))
    reach_rows = [
        {
            "capability_id": capability_id,
            "name": graph.nodes[capability_id]["name"],
            "reach": reach,
            "trl": graph.nodes[capability_id]["trl"],
        }
        for capability_id, reach in an.capability_reach_scores(corpus)
    ]
    reach_by_id = {row["capability_id"]: row["reach"] for row in reach_rows}
    return {
        "layer_counts": dict(layer_counts),
        "layer_order": layer_order,
        "critical_chain": [
            {
                "capability_id": capability_id,
                "name": graph.nodes[capability_id]["name"],
                "trl": graph.nodes[capability_id]["trl"],
            }
            for capability_id in chain
        ],
        "critical_chain_length": len(chain),
        "mass_rearing_reach": reach_by_id["mass_rearing"],
        "reach_rows": reach_rows,
        "biomimetic": corpus.biomimetic_summary(),
    }


def evidence_uncertainty_summary(corpus: EntoTechCorpus) -> dict[str, Any]:
    """Evidence mix, Fermi band, Monte Carlo precision, and reconciliation status."""
    tag_counts = Counter(record.tag for record in corpus.evidence_records)
    source_type_counts = Counter(record.source_type for record in corpus.evidence_records)
    confidence_counts = Counter(record.confidence for record in corpus.evidence_records)
    fermi_model = corpus.fermi_models["feed_protein_displaceable"]
    fermi = fermi_model.monte_carlo()
    aggregate = an.aggregate_projection_mc(corpus)
    diagnostics = an.aggregate_projection_mc_diagnostics(aggregate)
    reconciliation = corpus.source_reconciliation_summary()
    raw_unit = fermi_model.unit.replace("_", " ").strip()
    display_unit = "USD billions" if raw_unit.lower() == "usd millions" else raw_unit
    return {
        "evidence_count": len(corpus.evidence_records),
        "tag_counts": dict(tag_counts),
        "source_type_counts": dict(source_type_counts),
        "confidence_counts": dict(confidence_counts),
        "fermi_band": {
            "model_id": fermi_model.id,
            "name": fermi_model.name,
            "unit": fermi_model.unit,
            "display_unit": display_unit,
            "p10": fermi.p10,
            "p50": fermi.p50,
            "p90": fermi.p90,
            "mean": fermi.mean,
        },
        "monte_carlo": {
            "n": diagnostics.n,
            "relative_mcse": diagnostics.relative_mcse,
            "max_relative_quantile_spread": diagnostics.max_relative_quantile_spread,
            "converged": diagnostics.converged,
            "confidence_level": diagnostics.confidence_level,
            "p10_musd": aggregate.p10,
            "p50_musd": aggregate.p50,
            "p90_musd": aggregate.p90,
        },
        "reconciliation": reconciliation,
    }


def decision_surface_summary(corpus: EntoTechCorpus) -> dict[str, Any]:
    """Risk/return rows, risk-adjusted weights, and business-plan NPV/IRR rows."""
    frontier_ids = {sector.id for sector in corpus.frontier_sectors()}
    risk_return = [
        {
            "sector_id": row.sector_id,
            "name": row.name,
            "market_2024_musd": row.market_2024_musd,
            "return_cagr": row.return_cagr,
            "risk": row.risk,
            "weighting_risk": row.weighting_risk,
            "frontier": row.sector_id in frontier_ids,
        }
        for row in an.sector_risk_return(corpus)
    ]
    plans = [
        {
            "plan_id": plan.id,
            "name": plan.name,
            "npv_musd": plan.npv(),
            "irr": plan.irr(),
            "discount_rate": plan.discount_rate,
        }
        for plan in corpus.business_plans.values()
    ]
    return {
        "risk_return": risk_return,
        "weights": an.portfolio_allocation(corpus),
        "plans": sorted(plans, key=lambda row: row["npv_musd"], reverse=True),
        "portfolio": an.corpus_risk_return_frontier(corpus),
    }


# --------------------------------------------------------------------------- #
# Presentation helpers
# --------------------------------------------------------------------------- #

_BG = "#f4f7f2"
_INK = "#173d36"
_MUTED = "#596b64"
_PANEL_EDGE = "#d3e0d9"
_CANVAS = "#ffffff"
_BODY = 9.4
_TICK = 9.2
_CHART_TITLE = 12.8


def _entry_for(renderer_key: str) -> VisualAbstractEntry:
    for entry in VISUAL_ABSTRACT_ENTRIES:
        if entry.renderer_key == renderer_key:
            return entry
    raise KeyError(f"unknown visual-abstract renderer key: {renderer_key!r}")


def _wrap_label(name: str, width: int = 31) -> str:
    """Wrap a full display label onto at most two lines without ever ellipsizing.

    The split is chosen at a word boundary that keeps both lines within ``width``
    characters, preferring balanced lines and avoiding a leading connector such as
    ``&``. Every character of ``name`` survives, so chart ticks and table rows keep
    the complete sector, plan, or capability label.
    """
    text = " ".join(name.split())
    if len(text) <= width:
        return text
    words = text.split()
    connectors = {"&", "and", "of", "to", "the", "a", "vs"}
    best: tuple[tuple[int, int], str] | None = None
    for split_at in range(1, len(words)):
        first = " ".join(words[:split_at])
        second = " ".join(words[split_at:])
        if len(first) > width or len(second) > width:
            continue
        starts_with_connector = 1 if second.split()[0] in connectors else 0
        rank = (starts_with_connector, abs(len(first) - len(second)))
        if best is None or rank < best[0]:
            best = (rank, f"{first}\n{second}")
    if best is not None:
        return best[1]
    return textwrap.fill(text, width=width, break_long_words=False, break_on_hyphens=False)


def _pct(value: float, decimals: int = 1) -> str:
    return figures._fmt_pct(value * 100.0, decimals)


def _panel(canvas: plt.Axes, x: float, y: float, w: float, h: float) -> None:
    canvas.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.004,rounding_size=0.012",
            linewidth=1.2,
            edgecolor=_PANEL_EDGE,
            facecolor=_CANVAS,
            zorder=0.5,
        )
    )


def _figure_frame(entry: VisualAbstractEntry, subtitle: str) -> tuple[plt.Figure, plt.Axes]:
    fig = plt.figure(figsize=(16, 9), facecolor=_BG)
    fig.set_layout_engine("none")
    canvas = fig.add_axes((0.0, 0.0, 1.0, 1.0), zorder=0)
    canvas.set_xlim(0.0, 1.0)
    canvas.set_ylim(0.0, 1.0)
    _text_axis(canvas)
    canvas.add_patch(Rectangle((0.0, 0.902), 1.0, 0.098, facecolor=_INK, edgecolor="none"))
    canvas.add_patch(
        Rectangle((0.0, 0.885), 1.0, 0.017, facecolor=figures.C_NEUTRAL_GREEN, edgecolor="none")
    )
    canvas.text(
        0.035,
        0.958,
        entry.title,
        ha="left",
        va="center",
        fontsize=27,
        fontweight="bold",
        color="white",
    )
    canvas.text(
        0.035,
        0.918,
        subtitle,
        ha="left",
        va="center",
        fontsize=12.5,
        color="#dceee6",
        style="italic",
    )
    canvas.text(
        0.965,
        0.958,
        f"EntoTech visual abstract {entry.page:02d}",
        ha="right",
        va="center",
        fontsize=12,
        fontweight="bold",
        color="#f3d39b",
    )
    return fig, canvas


def _chart_ax(fig: plt.Figure, rect: tuple[float, float, float, float]) -> plt.Axes:
    ax = fig.add_axes(rect, zorder=2)
    ax.set_facecolor("none")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#c7d5ce")
    ax.tick_params(colors=_MUTED)
    ax.set_axisbelow(True)
    return ax


def _text_axis(ax: plt.Axes) -> None:
    """Turn an axes into a tick-free text canvas (no phantom layout labels)."""
    ax.set_xticks([])
    ax.set_yticks([])
    ax.axis("off")


def _chart_title(ax: plt.Axes, text: str, *, wrap: int | None = None) -> None:
    if wrap is not None:
        text = textwrap.fill(text, width=wrap)
    ax.set_title(text, loc="left", fontsize=_CHART_TITLE, pad=8)


def _kpi_card(
    canvas: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    label: str,
    value: str,
    note: str,
    color: str,
) -> None:
    canvas.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.005,rounding_size=0.010",
            linewidth=1.4,
            edgecolor=color,
            facecolor="#fbfdfb",
            zorder=1,
        )
    )
    canvas.add_patch(
        Rectangle((x + 0.008, y + 0.018), 0.006, h - 0.036, facecolor=color, edgecolor="none")
    )
    canvas.text(
        x + w / 2,
        y + h - 0.035,
        label,
        ha="center",
        va="center",
        fontsize=10.2,
        fontweight="bold",
        color=_INK,
    )
    canvas.text(
        x + w / 2,
        y + h * 0.50,
        value,
        ha="center",
        va="center",
        fontsize=26,
        fontweight="bold",
        color=color,
    )
    canvas.text(
        x + w / 2,
        y + 0.030,
        note,
        ha="center",
        va="center",
        fontsize=9.1,
        color=_MUTED,
        linespacing=1.25,
    )


def _mini_stat(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    label: str,
    value: str,
    color: str,
) -> None:
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.008,rounding_size=0.018",
            linewidth=1.2,
            edgecolor=color,
            facecolor="#fbfdfb",
        )
    )
    ax.text(
        x + w / 2,
        y + h * 0.70,
        label,
        ha="center",
        va="center",
        fontsize=9.2,
        fontweight="bold",
        color=_INK,
    )
    ax.text(
        x + w / 2,
        y + h * 0.34,
        value,
        ha="center",
        va="center",
        fontsize=19,
        fontweight="bold",
        color=color,
    )


def _barh(
    ax: plt.Axes,
    labels: list[str],
    values: list[float],
    colors: list[str],
    *,
    label_size: float = _BODY,
    value_labels: list[str] | None = None,
    max_value: float | None = None,
    tick_size: float = _TICK,
    label_linespacing: float = 1.2,
) -> None:
    positions = np.arange(len(values))
    ax.barh(positions, values, color=colors, height=0.66, edgecolor="none")
    ax.set_yticks(positions, labels=labels)
    ax.tick_params(axis="y", length=0, labelsize=label_size)
    for tick_label in ax.get_yticklabels():
        tick_label.set_linespacing(label_linespacing)
    ax.tick_params(axis="x", labelsize=tick_size)
    ax.invert_yaxis()
    top = max_value if max_value is not None else max(values)
    x_max = top * 1.22 if top > 0 else 1.0
    ax.set_xlim(0.0, x_max)
    # The AutoLocator can return one tick beyond the view interval; that artist
    # would sit outside the axes and inflate the clipped-text sidecar.
    ax.set_xticks([tick for tick in ax.get_xticks() if 0.0 <= tick <= x_max])
    if value_labels is not None:
        pad = max(top, 1.0) * 0.018
        for y, value, text in zip(positions, values, value_labels, strict=True):
            ax.text(
                value + pad,
                float(y),
                text,
                ha="left",
                va="center",
                fontsize=label_size,
                color=_INK,
            )
    ax.grid(axis="x", color="#e2ebe6", linewidth=0.8)
    ax.grid(axis="y", visible=False)


# --------------------------------------------------------------------------- #
# Page 2 — market landscape
# --------------------------------------------------------------------------- #


def render_market_landscape(corpus: EntoTechCorpus, path: Path) -> Path:
    """Ranked market bars plus gross, net, horizon, and TAM KPI cards."""
    entry = _entry_for("render_market_landscape")
    fig, canvas = _figure_frame(
        entry,
        "Ranked market size with growth and readiness annotations; aggregate scale on the right",
    )
    _panel(canvas, 0.032, 0.060, 0.610, 0.800)
    rows = market_landscape_rows(corpus)
    markets = [row["market_2024_musd"] for row in rows]
    labels = [_wrap_label(row["name"], 31) for row in rows]
    values = [market / 1000.0 for market in markets]
    colors = [figures.C_FRONTIER if row["frontier"] else figures.C_ESTABLISHED for row in rows]
    ax = _chart_ax(fig, (0.205, 0.105, 0.410, 0.705))
    _barh(
        ax,
        labels,
        values,
        colors,
        value_labels=[
            f"{figures._fmt_b(row['market_2024_musd'])}  {_pct(row['cagr'])} CAGR  TRL {row['trl']}"
            for row in rows
        ],
        max_value=max(values) * 1.18,
        label_size=9.4,
        label_linespacing=1.05,
    )
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _pos: figures._fmt_b(value * 1000, 0)))
    _chart_title(ax, "Ranked market size (bars) with growth and readiness")
    ax.legend(
        handles=[
            Patch(color=figures.C_ESTABLISHED, label="Established"),
            Patch(color=figures.C_FRONTIER, label="Frontier"),
        ],
        loc="lower right",
        fontsize=9.4,
        frameon=False,
    )

    tam = an.aggregate_vs_tam(corpus)
    kpis = [
        (
            "GROSS MARKET",
            corpus.total_market_2024(),
            "naive sum of sector markets",
            figures.C_ESTABLISHED,
        ),
        (
            "NET OF OVERLAP",
            corpus.net_total_market_2024(),
            "pairwise overlap removed",
            figures.C_NEUTRAL_GREEN,
        ),
        (
            "HORIZON BASE PROJECTION",
            corpus.total_market_2035_base(),
            "each sector at its base CAGR",
            figures.C_ACCENT,
        ),
        (
            "TAM-CAPPED 2035 TOTAL",
            tam.tam_capped_total_musd,
            "each sector capped at its TAM",
            figures.C_BASE,
        ),
    ]
    kpi_x, kpi_w = 0.665, 0.302
    for index, (label, value, note, color) in enumerate(kpis):
        _kpi_card(
            canvas,
            kpi_x,
            0.705 - index * 0.163,
            kpi_w,
            0.138,
            label,
            figures._fmt_b(value),
            note,
            color,
        )
    canvas.text(
        kpi_x + kpi_w / 2,
        0.128,
        "TAM-capped = sum of min(2035 projection, sector TAM).\n"
        f"Sum of sector TAMs = {figures._fmt_b(tam.sum_of_tams_musd)} (a ceiling, not revenue).\n"
        "Gross adds every sector; net subtracts configured overlap.\n"
        "The horizon total compounds each sector's base CAGR.",
        ha="center",
        va="center",
        fontsize=9.0,
        color=_MUTED,
        linespacing=1.3,
    )
    return figures._save(fig, path)


# --------------------------------------------------------------------------- #
# Page 3 — capability core
# --------------------------------------------------------------------------- #


def render_capability_core(corpus: EntoTechCorpus, path: Path) -> Path:
    """Capability layers, critical chain, foundation reach, bio-inspired layer."""
    entry = _entry_for("render_capability_core")
    fig, canvas = _figure_frame(
        entry,
        "Layers, the critical dependency chain, structural reach, and the bio-inspired layer",
    )
    summary = capability_core_summary(corpus)

    _panel(canvas, 0.032, 0.520, 0.440, 0.335)
    layer_order = summary["layer_order"]
    layer_counts = summary["layer_counts"]
    layer_values = [layer_counts[layer] for layer in layer_order]
    ax_layer = _chart_ax(fig, (0.128, 0.552, 0.318, 0.240))
    _barh(
        ax_layer,
        [figures._humanize(layer) for layer in layer_order],
        layer_values,
        figures._colors(len(layer_order)),
        value_labels=[str(value) for value in layer_values],
        max_value=max(layer_values),
        label_size=10.0,
    )
    _chart_title(ax_layer, "Capabilities by layer")

    _panel(canvas, 0.500, 0.520, 0.468, 0.335)
    ax_chain = fig.add_axes((0.520, 0.535, 0.430, 0.278), zorder=2)
    ax_chain.set_xlim(0.0, 1.0)
    ax_chain.set_ylim(0.0, 1.0)
    _text_axis(ax_chain)
    chain = summary["critical_chain"]
    step = 0.86 / max(len(chain) - 1, 1)
    for index, node in enumerate(chain):
        y = 0.92 - index * step
        ax_chain.plot(0.018, y, marker="o", markersize=7, color=figures.C_ACCENT)
        if index:
            ax_chain.plot(
                [0.018, 0.018],
                [y + step, y],
                color="#c7d5ce",
                linewidth=1.4,
                zorder=1,
            )
        ax_chain.text(
            0.050,
            y,
            f"{index + 1}. {node['name']}",
            ha="left",
            va="center",
            fontsize=9.8,
            color=_INK,
        )
        ax_chain.text(
            0.985,
            y,
            f"TRL {node['trl']}",
            ha="right",
            va="center",
            fontsize=9.2,
            color=_MUTED,
        )
    ax_chain.text(
        0.0,
        1.02,
        f"Critical dependency chain ({summary['critical_chain_length']} capabilities)",
        ha="left",
        va="bottom",
        fontsize=_CHART_TITLE,
        fontweight="bold",
        color=_INK,
        transform=ax_chain.transAxes,
    )

    _panel(canvas, 0.032, 0.070, 0.440, 0.405)
    reach_rows = summary["reach_rows"][:8]
    reach_labels = [row["name"] for row in reach_rows]
    reach_values = [row["reach"] for row in reach_rows]
    reach_colors = [
        figures.C_ACCENT if row["capability_id"] == "mass_rearing" else figures.C_BASE
        for row in reach_rows
    ]
    ax_reach = _chart_ax(fig, (0.175, 0.090, 0.285, 0.315))
    _barh(
        ax_reach,
        reach_labels,
        reach_values,
        reach_colors,
        value_labels=[str(value) for value in reach_values],
        max_value=max(reach_values),
        label_size=9.4,
    )
    _chart_title(
        ax_reach,
        "Downstream reach: shared foundations touch most capabilities",
        wrap=38,
    )

    _panel(canvas, 0.500, 0.070, 0.468, 0.405)
    ax_bio = fig.add_axes((0.520, 0.085, 0.430, 0.355), zorder=2)
    ax_bio.set_xlim(0.0, 1.0)
    ax_bio.set_ylim(0.0, 1.0)
    _text_axis(ax_bio)
    ax_bio.text(
        0.0,
        1.02,
        "Bio-inspired transfer layer",
        ha="left",
        va="bottom",
        fontsize=_CHART_TITLE,
        fontweight="bold",
        color=_INK,
        transform=ax_bio.transAxes,
    )
    biomimetic = summary["biomimetic"]
    status_counts = biomimetic["transfer_status_counts"]
    status_text = "Transfer status: " + " · ".join(
        f"{status} {count}" for status, count in sorted(status_counts.items())
    )
    tiles = [
        (0.01, 0.58, "Principles", str(biomimetic["principle_count"]), figures.C_ESTABLISHED),
        (0.35, 0.58, "Physical bounds", str(biomimetic["bound_count"]), figures.C_BASE),
        (0.69, 0.58, "Linked capabilities", str(biomimetic["capability_count"]), figures.C_ACCENT),
        (0.01, 0.13, "Linked sectors", str(biomimetic["sector_count"]), figures.C_NEUTRAL_GREEN),
        (
            0.35,
            0.13,
            "Lowest linked TRL",
            (
                "n/a"
                if biomimetic["min_capability_trl"] is None
                else str(biomimetic["min_capability_trl"])
            ),
            figures.C_FRONTIER,
        ),
    ]
    for x, y, label, value, color in tiles:
        _mini_stat(ax_bio, x, y, 0.30, 0.30, label, value, color)
    ax_bio.text(
        0.01,
        0.015,
        status_text,
        ha="left",
        va="bottom",
        fontsize=9.2,
        color=_MUTED,
    )
    return figures._save(fig, path)


# --------------------------------------------------------------------------- #
# Page 4 — evidence and uncertainty
# --------------------------------------------------------------------------- #


def render_evidence_uncertainty(corpus: EntoTechCorpus, path: Path) -> Path:
    """Evidence mix, Fermi band, Monte Carlo precision, and reconciliation status."""
    entry = _entry_for("render_evidence_uncertainty")
    fig, canvas = _figure_frame(
        entry,
        "Provenance, the Fermi band, finite-draw precision, and source-reconciliation status",
    )
    summary = evidence_uncertainty_summary(corpus)

    _panel(canvas, 0.032, 0.550, 0.440, 0.305)
    source_counts = sorted(
        summary["source_type_counts"].items(), key=lambda item: (-item[1], item[0])
    )
    source_total = sum(count for _, count in source_counts)
    ax_source = _chart_ax(fig, (0.150, 0.575, 0.300, 0.232))
    _barh(
        ax_source,
        [figures._humanize(source) for source, _ in source_counts],
        [count for _, count in source_counts],
        figures._colors(len(source_counts)),
        value_labels=[f"{count} · {_pct(count / source_total, 0)}" for _, count in source_counts],
        max_value=max(count for _, count in source_counts),
        label_size=9.6,
    )
    _chart_title(ax_source, "Evidence source-type mix")

    _panel(canvas, 0.500, 0.550, 0.468, 0.305)
    tag_counts = sorted(summary["tag_counts"].items(), key=lambda item: (-item[1], item[0]))
    tag_total = sum(count for _, count in tag_counts)
    tag_colors = {
        "FACT": figures.C_NEUTRAL_GREEN,
        "ESTIMATE": figures.C_ACCENT,
        "MODEL": figures.C_BASE,
    }
    ax_tag = _chart_ax(fig, (0.610, 0.595, 0.335, 0.205))
    _barh(
        ax_tag,
        [tag for tag, _ in tag_counts],
        [count for _, count in tag_counts],
        [tag_colors.get(tag, figures.C_ESTABLISHED) for tag, _ in tag_counts],
        value_labels=[f"{count} · {_pct(count / tag_total, 0)}" for _, count in tag_counts],
        max_value=max(count for _, count in tag_counts),
        label_size=10.5,
    )
    _chart_title(ax_tag, f"Evidence provenance tags ({summary['evidence_count']} records)")

    _panel(canvas, 0.032, 0.290, 0.440, 0.235)
    fermi = summary["fermi_band"]
    p10, p50, p90 = (fermi[key] / 1000.0 for key in ("p10", "p50", "p90"))
    ax_fermi = _chart_ax(fig, (0.070, 0.325, 0.385, 0.150))
    ax_fermi.set_yticks([])
    ax_fermi.spines["left"].set_visible(False)
    ax_fermi.set_ylim(0.0, 1.0)
    ax_fermi.set_xlim(0.0, p90 * 1.18)
    ax_fermi.xaxis.set_major_formatter(FuncFormatter(lambda value, _pos: f"${value:.0f}B"))
    ax_fermi.tick_params(axis="x", labelsize=9.2)
    ax_fermi.set_xlabel(
        f"{fermi['name']} ({fermi['display_unit']})",
        fontsize=9.2,
        color=_MUTED,
        labelpad=4,
    )
    ax_fermi.hlines(0.45, p10, p90, linewidth=18, color=figures.C_BASE, alpha=0.30)
    ax_fermi.plot([p50], [0.45], marker="o", markersize=13, color=figures.C_ACCENT, zorder=3)
    for position, label, value in (
        (p10, "P10", fermi["p10"]),
        (p50, "P50", fermi["p50"]),
        (p90, "P90", fermi["p90"]),
    ):
        ax_fermi.text(
            position,
            0.80,
            f"{label}\n{figures._fmt_b(value)}",
            ha="center",
            va="center",
            fontsize=10.5,
            fontweight="bold",
            color=_INK,
            linespacing=1.25,
        )
    _chart_title(ax_fermi, "Feed-protein Fermi band")

    _panel(canvas, 0.500, 0.290, 0.468, 0.235)
    ax_mc = fig.add_axes((0.525, 0.305, 0.420, 0.180), zorder=2)
    ax_mc.set_xlim(0.0, 1.0)
    ax_mc.set_ylim(0.0, 1.0)
    _text_axis(ax_mc)
    ax_mc.text(
        0.0,
        1.02,
        "Monte Carlo precision",
        ha="left",
        va="bottom",
        fontsize=_CHART_TITLE,
        fontweight="bold",
        color=_INK,
        transform=ax_mc.transAxes,
    )
    precision = summary["monte_carlo"]
    _mini_stat(
        ax_mc,
        0.01,
        0.55,
        0.46,
        0.38,
        "Configured draws",
        f"{precision['n']:,}",
        figures.C_ESTABLISHED,
    )
    _mini_stat(
        ax_mc,
        0.52,
        0.55,
        0.46,
        0.38,
        "Relative MCSE",
        _pct(precision["relative_mcse"], 2),
        figures.C_NEUTRAL_GREEN,
    )
    _mini_stat(
        ax_mc,
        0.01,
        0.06,
        0.46,
        0.38,
        "Max quantile spread",
        _pct(precision["max_relative_quantile_spread"], 2),
        figures.C_BASE,
    )
    _mini_stat(
        ax_mc,
        0.52,
        0.06,
        0.46,
        0.38,
        "Converged",
        "yes" if precision["converged"] else "no",
        figures.C_POSITIVE if precision["converged"] else figures.C_NEGATIVE,
    )

    _panel(canvas, 0.032, 0.055, 0.936, 0.205)
    ax_recon = fig.add_axes((0.045, 0.065, 0.910, 0.175), zorder=2)
    ax_recon.set_xlim(0.0, 1.0)
    ax_recon.set_ylim(0.0, 1.0)
    _text_axis(ax_recon)
    ax_recon.text(
        0.0,
        1.02,
        "Source reconciliation status",
        ha="left",
        va="bottom",
        fontsize=_CHART_TITLE,
        fontweight="bold",
        color=_INK,
        transform=ax_recon.transAxes,
    )
    reconciliation = summary["reconciliation"]
    status_counts = reconciliation["status_counts"]
    status_colors = {
        "accessible": figures.C_POSITIVE,
        "blocked": figures.C_NEGATIVE,
        "partial": figures.C_ACCENT,
    }
    for index, status in enumerate(sorted(status_counts)):
        x = 0.01 + index * 0.325
        ax_recon.add_patch(
            FancyBboxPatch(
                (x, 0.22),
                0.30,
                0.58,
                boxstyle="round,pad=0.008,rounding_size=0.020",
                linewidth=1.2,
                edgecolor=status_colors.get(status, figures.C_ESTABLISHED),
                facecolor="#fbfdfb",
            )
        )
        ax_recon.text(
            x + 0.15,
            0.66,
            str(status_counts[status]),
            ha="center",
            va="center",
            fontsize=25,
            fontweight="bold",
            color=status_colors.get(status, figures.C_ESTABLISHED),
        )
        ax_recon.text(
            x + 0.15,
            0.36,
            status,
            ha="center",
            va="center",
            fontsize=10.2,
            fontweight="bold",
            color=_INK,
        )
    ax_recon.text(
        0.0,
        0.03,
        (
            f"{reconciliation['total']} advisories · "
            f"{reconciliation['publisher_count']} publishers · "
            f"{reconciliation['unresolved_count']} unresolved (blocked + partial)"
        ),
        ha="left",
        va="bottom",
        fontsize=9.4,
        color=_MUTED,
    )
    return figures._save(fig, path)


# --------------------------------------------------------------------------- #
# Page 5 — decision surface
# --------------------------------------------------------------------------- #


def render_decision_surface(corpus: EntoTechCorpus, path: Path) -> Path:
    """Risk/return surface, complete sector table, weights, and plan value tiles."""
    entry = _entry_for("render_decision_surface")
    fig, canvas = _figure_frame(
        entry,
        "Risk against return, the allocation surface, and venture-level value tests",
    )
    summary = decision_surface_summary(corpus)
    risk_rows = summary["risk_return"]

    # Top left: the risk/return scatter plus a complete, wrapped sector table.
    _panel(canvas, 0.032, 0.400, 0.445, 0.455)
    max_market = max(row["market_2024_musd"] for row in risk_rows)
    ax_scatter = _chart_ax(fig, (0.070, 0.455, 0.190, 0.335))
    xs = [row["risk"] for row in risk_rows]
    ys = [row["return_cagr"] * 100.0 for row in risk_rows]
    sizes = [40.0 + 330.0 * row["market_2024_musd"] / max_market for row in risk_rows]
    colors = [figures.C_FRONTIER if row["frontier"] else figures.C_ESTABLISHED for row in risk_rows]
    ax_scatter.scatter(xs, ys, s=sizes, c=colors, alpha=0.72, edgecolor="white", linewidth=1.2)
    ax_scatter.set_xlim(min(xs) - 0.04, max(xs) + 0.06)
    ax_scatter.set_ylim(min(ys) - 2.0, max(ys) + 2.5)
    x_low, x_high = ax_scatter.get_xlim()
    y_low, y_high = ax_scatter.get_ylim()
    ax_scatter.set_xticks([tick for tick in ax_scatter.get_xticks() if x_low <= tick <= x_high])
    ax_scatter.set_yticks([tick for tick in ax_scatter.get_yticks() if y_low <= tick <= y_high])
    ax_scatter.set_xlabel("Composite risk score", fontsize=9.6, fontweight="bold")
    ax_scatter.set_ylabel("CAGR (%)", fontsize=9.6, fontweight="bold")
    ax_scatter.tick_params(labelsize=9.2)
    ax_scatter.grid(color="#e2ebe6", linewidth=0.8)
    _chart_title(ax_scatter, "Risk vs return\n(bubble area = market size)")
    ax_scatter.legend(
        handles=[
            Patch(color=figures.C_ESTABLISHED, label="Established"),
            Patch(color=figures.C_FRONTIER, label="Frontier"),
        ],
        loc="lower right",
        fontsize=9.2,
        frameon=False,
    )

    table_rows = sorted(risk_rows, key=lambda item: item["risk"], reverse=True)
    ax_key = fig.add_axes((0.268, 0.415, 0.198, 0.390), zorder=2)
    ax_key.set_xlim(0.0, 1.0)
    ax_key.set_ylim(-0.5, len(table_rows) - 0.5)
    _text_axis(ax_key)
    header_kwargs: dict[str, Any] = {
        "va": "bottom",
        "fontsize": 9.0,
        "fontweight": "bold",
        "color": _INK,
        "transform": ax_key.transAxes,
    }
    ax_key.text(0.0, 1.015, "Sector", ha="left", **header_kwargs)
    ax_key.text(0.72, 1.015, "Risk", ha="right", **header_kwargs)
    ax_key.text(1.0, 1.015, "CAGR", ha="right", **header_kwargs)
    for index, row in enumerate(table_rows):
        y = len(table_rows) - 1 - index
        ax_key.text(
            0.0,
            y,
            _wrap_label(row["name"], 31),
            ha="left",
            va="center",
            fontsize=9.0,
            color=_MUTED,
            linespacing=0.95,
        )
        ax_key.text(
            0.72,
            y,
            f"{row['risk']:.2f}",
            ha="right",
            va="center",
            fontsize=9.0,
            color=_MUTED,
        )
        ax_key.text(
            1.0,
            y,
            _pct(row["return_cagr"], 0),
            ha="right",
            va="center",
            fontsize=9.0,
            color=_MUTED,
        )

    # Top right: full sector names on the portfolio-weight bars.
    _panel(canvas, 0.500, 0.400, 0.468, 0.455)
    weights = summary["weights"]
    weight_rows = sorted(weights.items(), key=lambda item: item[1], reverse=True)
    name_by_id = {row["sector_id"]: row["name"] for row in risk_rows}
    ax_weights = _chart_ax(fig, (0.655, 0.445, 0.295, 0.365))
    _barh(
        ax_weights,
        [_wrap_label(name_by_id[sector_id], 31) for sector_id, _ in weight_rows],
        [weight * 100.0 for _, weight in weight_rows],
        [figures.C_ESTABLISHED] * len(weight_rows),
        value_labels=[_pct(weight) for _, weight in weight_rows],
        max_value=max(weight * 100.0 for _, weight in weight_rows),
        label_size=9.0,
        label_linespacing=0.95,
    )
    ax_weights.xaxis.set_major_formatter(FuncFormatter(lambda value, _pos: f"{value:.0f}%"))
    _chart_title(ax_weights, "Risk-adjusted portfolio weights")

    # Bottom: one wrapped tile per business plan with both value tests, so no
    # plan name is ever truncated and NPV/IRR remain visible without tiny bars.
    _panel(canvas, 0.032, 0.055, 0.936, 0.315)
    ax_plans = fig.add_axes((0.045, 0.068, 0.910, 0.275), zorder=2)
    ax_plans.set_xlim(0.0, 1.0)
    ax_plans.set_ylim(0.0, 1.0)
    _text_axis(ax_plans)
    ax_plans.text(
        0.0,
        1.0,
        "Business-plan value tests (NPV in USD millions; IRR hurdle = "
        f"{_pct(BUSINESS_PLAN_HURDLE_RATE)})",
        ha="left",
        va="bottom",
        fontsize=_CHART_TITLE,
        fontweight="bold",
        color=_INK,
        transform=ax_plans.transAxes,
    )
    for index, plan in enumerate(summary["plans"]):
        column, row_index = divmod(index, 4)
        x = 0.005 + column * 0.333
        tile_y = 0.83 - row_index * 0.24
        positive = plan["npv_musd"] >= 0
        value_color = figures.C_POSITIVE if positive else figures.C_NEGATIVE
        ax_plans.text(
            x,
            tile_y + 0.095,
            _wrap_label(plan["name"], 31),
            ha="left",
            va="center",
            fontsize=9.4,
            fontweight="bold",
            color=_INK,
            linespacing=0.98,
            transform=ax_plans.transAxes,
        )
        ax_plans.text(
            x,
            tile_y + 0.005,
            f"NPV {figures._fmt_m(plan['npv_musd'])} · IRR {_pct(plan['irr'])}",
            ha="left",
            va="center",
            fontsize=9.2,
            color=value_color,
            transform=ax_plans.transAxes,
        )
    return figures._save(fig, path)


# --------------------------------------------------------------------------- #
# Public renderer
# --------------------------------------------------------------------------- #

_ABSTRACT_RENDERERS = {
    "render_market_landscape": render_market_landscape,
    "render_capability_core": render_capability_core,
    "render_evidence_uncertainty": render_evidence_uncertainty,
    "render_decision_surface": render_decision_surface,
}


def render_visual_abstracts(corpus: EntoTechCorpus, out_dir: Path) -> list[Path]:
    """Render all four full-page visual abstracts (PNG plus layout sidecars)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for entry in VISUAL_ABSTRACT_ENTRIES:
        renderer = _ABSTRACT_RENDERERS[entry.renderer_key]
        paths.append(renderer(corpus, out_dir / entry.filename))
    return paths
