"""Figure generation for the EntoTech corpus.

Big, bold, clear visuals driven entirely by the corpus data. Each function takes
the corpus + an output path and returns the written path. No business logic lives
here — all numbers come from the corpus / sub-models.

Structure
---------
The module is organized as three layers so each figure expresses only what is
unique to it:

1. **Formatters** (``_fmt_b`` / ``_fmt_m`` / ``_fmt_pct`` …) — one canonical place
   for every ``$B`` / ``$M`` / ``%`` value-label string.
2. **Primitives** (``_styled_ax`` / ``_labelled_barh`` / ``_frontier_colors`` …) —
   the styled figure/axis factory, the labelled-bar helper, the legend/footer
   savers, plus the pre-existing marker/bubble/unit helpers. These remove the
   repeated axis/label/footer/saving boilerplate.
3. **Spec-driven renderers** (``_render_ranked_barh`` / ``_render_mc_distribution``
   / ``_render_scenario_fan`` / ``_render_waterfall``) — figures that share a shape
   (the several ranked horizontal-bar charts, the Monte-Carlo distributions, the
   bear/base/bull fans, the waterfalls) are driven through ONE parameterized
   renderer fed by a small structured spec (a dataclass), rather than copy-pasted
   bodies. The public ``fig_*`` functions build the spec from corpus/engine objects
   and delegate.

Each spec-backed shape additionally exposes a ``_build_*_spec`` builder that the
``fig_*`` function delegates to. The builder returns the structured spec (the exact
values that will be plotted) WITHOUT touching matplotlib, so a test can bind the
plotted values to the engine output — converting the figure oracle from "rendering
succeeded" to "plotted values equal engine output".

The PUBLIC API is stable: ``FIGURE_CAPTIONS`` (caption registry), ``list_of_figures_markdown``,
``render_all`` (37 PNGs, fixed numbers/filenames), and every individually-named
``fig_*`` function remain importable with unchanged signatures.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import textwrap
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, cast

import matplotlib

matplotlib.use("Agg")  # headless
import matplotlib.pyplot as plt  # noqa: E402
import networkx as nx  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Ellipse, FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402
from matplotlib.text import Annotation, Text  # noqa: E402

from . import analysis as an  # noqa: E402
from . import business_plan as bp  # noqa: E402
from . import tech_tree as tt  # noqa: E402
from .corpus import EntoTechCorpus  # noqa: E402
from .methodology import (  # noqa: E402
    BASE_YEAR,
    BUSINESS_PLAN_HURDLE_RATE,
    EVIDENCE_AS_OF,
    HORIZON_YEAR,
    NPV_SENSITIVITY_MAX_RATE,
    NPV_SENSITIVITY_MIN_RATE,
    NPV_SENSITIVITY_STEP,
    SATURATION_HORIZON_YEAR,
    SIMULATION_DEFAULT_SEED,
    SIMULATION_QUANTILE_METHOD,
)

# Big, bold defaults. DPI bumped to 150 for print sharpness; tick labels held at
# >=12 (>=10 minimum a11y bar) and the smallest on-figure annotations at >=9 (a11y pass).
plt.rcParams.update(
    {
        "figure.dpi": 150,
        "savefig.dpi": 150,
        "font.size": 14,
        "xtick.labelsize": 12,
        "ytick.labelsize": 12,
        # Lowered from 22 so long titles stop clipping the right edge under
        # savefig(bbox_inches="tight"); per-figure titles add `pad` on top.
        "axes.titlesize": 18,
        "axes.titleweight": "bold",
        "axes.titlepad": 14,
        "axes.labelsize": 16,
        "axes.labelweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.autolayout": True,
    }
)

PALETTE = [
    "#1b9e77",
    "#d95f02",
    "#7570b3",
    "#e7298a",
    "#66a61e",
    "#e6ab02",
    "#a6761d",
    "#666666",
    "#1f78b4",
    "#b2182b",
]

# Semantic colors shared across figures (single source of truth, no copy-pasted hexes).
C_FRONTIER = "#b2182b"  # frontier / speculative / "worse" pole
C_ESTABLISHED = "#2166ac"  # established / mature
C_BASE = "#7570b3"  # base-case projection line / MC body
C_BEAR = "#b2182b"  # bear scenario
C_BULL = "#1b9e77"  # bull scenario / "clears" pole
C_POSITIVE = "#1b9e77"  # positive value / good
C_NEGATIVE = "#b2182b"  # negative value
C_ACCENT = "#d95f02"  # secondary accent (tornado, IRR, straddle)
C_NEUTRAL_DARK = "#444444"  # waterfall opening bar
C_NEUTRAL_GREEN = "#1a9850"  # waterfall closing bar / FACT tier


@dataclass(frozen=True)
class CoverInsectMotif:
    x: float
    y: float
    scale: float
    color: str
    angle: float
    winged: bool


# --------------------------------------------------------------------------- #
# Layer 1 — value-label formatters (one canonical place per unit).
# --------------------------------------------------------------------------- #
def _fmt_b(musd: float, decimals: int = 1) -> str:
    """Format a USD-millions value as ``$X.YB`` (billions)."""
    sign = "-" if musd < 0 else ""
    return f"{sign}${abs(musd) / 1000:.{decimals}f}B"


def _fmt_m(musd: float, decimals: int = 0) -> str:
    """Format a USD-millions value as ``$X,YM`` (millions)."""
    sign = "-" if musd < 0 else ""
    return f"{sign}${abs(musd):,.{decimals}f}M"


def _fmt_pct(value: float, decimals: int = 0) -> str:
    """Format an already-scaled percent as ``X%`` (caller scales to percent)."""
    return f"{value:.{decimals}f}%"


def _colors(n: int) -> list[str]:
    """Cycle the palette to exactly ``n`` colors (robust to sector-count growth)."""
    return [PALETTE[i % len(PALETTE)] for i in range(n)]


def _frontier_colors(
    ids: Sequence[str],
    frontier_ids: set[str],
    *,
    frontier: str = C_FRONTIER,
    established: str = C_ESTABLISHED,
) -> list[str]:
    """Map a sequence of sector ids to frontier/established colors (one place)."""
    return [frontier if i in frontier_ids else established for i in ids]


def _clean_unit(unit: str) -> str:
    """Normalize a raw model ``unit`` string (e.g. ``USD_millions``) for display."""
    return unit.replace("_", " ")


# Acronyms that must keep their canonical casing when a snake_case id is humanized,
# and small connector words that stay lowercase mid-phrase. One source of truth so
# every figure renders "CV Monitoring", "Insect Meal Price (USD/t)" — never the raw
# id ("cv_monitoring") nor a naive title-case ("Cv Monitoring", "Usd").
_LABEL_ACRONYMS = {
    "cv": "CV",
    "emf": "EMF",
    "trl": "TRL",
    "bsf": "BSF",
    "sit": "SIT",
    "amp": "AMP",
    "mdt": "MDT",
    "npv": "NPV",
    "irr": "IRR",
    "mirr": "MIRR",
    "tam": "TAM",
    "sam": "SAM",
    "som": "SOM",
    "usd": "USD",
    "eu": "EU",
    "gm": "GM",
    "pap": "PAP",
    "hhi": "HHI",
    "rd": "R&D",
    "mt": "Mt",
    "t": "t",
}
_LABEL_SMALLWORDS = {"per", "of", "and", "vs", "to", "the", "a"}


def _humanize(raw: str) -> str:
    """Turn a snake_case id into a presentation label with correct acronym casing.

    ``"cv_monitoring"`` → ``"CV Monitoring"``; ``"insect_meal_price_usd_per_t"`` →
    ``"Insect Meal Price USD per t"``. The single label-prettifier used by every
    figure so scatter/tree/heatmap labels match the bar charts' human-readable names
    instead of leaking raw ids.
    """
    words = raw.replace("_", " ").split()
    out: list[str] = []
    for k, w in enumerate(words):
        low = w.lower()
        if low in _LABEL_ACRONYMS:
            out.append(_LABEL_ACRONYMS[low])
        elif k > 0 and low in _LABEL_SMALLWORDS:
            out.append(low)
        else:
            out.append(w[:1].upper() + w[1:])
    return " ".join(out)


# --------------------------------------------------------------------------- #
# Layer 2 — styled figure/axis factory + savers.
# --------------------------------------------------------------------------- #
def _styled_ax(
    *,
    figsize: tuple[float, float],
    title: str,
    xlabel: str | None = None,
    ylabel: str | None = None,
    title_pad: float = 12,
    margins: float | tuple[float, float] | None = None,
) -> tuple[plt.Figure, plt.Axes]:
    """Create a single-axes figure with the house style applied in one call.

    Centralizes the ``plt.subplots`` + title(pad) + axis-label + margins boilerplate
    that every figure repeated. ``margins`` accepts a scalar (x only, matching the
    old ``ax.margins(x=...)`` idiom) or an ``(x, y)`` pair.
    """
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_title(title, pad=title_pad)
    if xlabel is not None:
        ax.set_xlabel(xlabel)
    if ylabel is not None:
        ax.set_ylabel(ylabel)
    if margins is not None:
        if isinstance(margins, tuple):
            ax.margins(x=margins[0], y=margins[1])
        else:
            ax.margins(x=margins)
    return fig, ax


LegendLocation = Literal[
    "best",
    "upper right",
    "upper left",
    "lower left",
    "lower right",
    "right",
    "center left",
    "center right",
    "lower center",
    "upper center",
    "center",
]


def _category_legend(
    ax: plt.Axes,
    entries: Sequence[tuple[str, str]],
    *,
    loc: LegendLocation = "lower right",
    fontsize: int = 12,
    framealpha: float = 0.95,
):
    """Add a swatch legend from ``(color, label)`` pairs (replaces inline Patch lists)."""
    from matplotlib.patches import Patch

    handles = [Patch(color=color, label=label) for color, label in entries]
    return ax.legend(handles=handles, loc=loc, fontsize=fontsize, framealpha=framealpha)


# Provenance watermark stamped on EVERY figure so the provenance posture survives
# into the rendered artifacts people circulate (not just the source YAML).
PROVENANCE_FOOTER = (
    "Mixed-provenance corpus: load-bearing anchors sourced (FACT), nascent-niche "
    "figures triangulated (ESTIMATE); tags in data/*.yaml, cites in 99_references.md. "
    "Not investment advice."
)

# Confidence tier -> color, for the provenance figure.
_CONFIDENCE_COLORS = {
    "high": "#1a9850",
    "medium": "#91cf60",
    "low": "#fee08b",
    "speculative": "#d73027",
}


def _save(fig: plt.Figure, path: Path) -> Path:
    """Stamp the provenance footer, write the PNG, and close the figure."""
    fig.text(0.005, 0.004, PROVENANCE_FOOTER, fontsize=8, style="italic", color="#555555")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, bbox_inches="tight")
    png_bytes = path.read_bytes()
    layout_report = _figure_layout_report(fig)
    layout_report["png_sha256"] = hashlib.sha256(png_bytes).hexdigest()
    layout_report["png_size_bytes"] = len(png_bytes)
    path.with_suffix(".layout.json").write_text(
        json.dumps(layout_report, indent=2) + "\n",
        encoding="utf-8",
    )
    plt.close(fig)
    return path


def _figure_layout_report(fig: plt.Figure) -> dict[str, object]:
    fig.canvas.draw()
    renderer = cast(Any, fig.canvas).get_renderer()
    fig_bbox = fig.bbox
    boxes = []
    font_sizes = []
    body_font_sizes = []
    clipped = 0
    for text in fig.findobj(match=Text):
        value = text.get_text().strip()
        if not value or not text.get_visible():
            continue
        fontsize = float(text.get_fontsize())
        font_sizes.append(fontsize)
        if value != PROVENANCE_FOOTER:
            body_font_sizes.append(fontsize)
        bbox = text.get_window_extent(renderer=renderer)
        if not np.all(np.isfinite((bbox.x0, bbox.y0, bbox.x1, bbox.y1))):
            continue
        if bbox.width <= 0 or bbox.height <= 0:
            continue
        if (
            bbox.x0 < fig_bbox.x0 - 4
            or bbox.y0 < fig_bbox.y0 - 4
            or bbox.x1 > fig_bbox.x1 + 4
            or bbox.y1 > fig_bbox.y1 + 4
        ):
            clipped += 1
        if value != PROVENANCE_FOOTER and fontsize >= 8.5:
            boxes.append(bbox)
    overlaps = 0
    for i, a in enumerate(boxes):
        for b in boxes[i + 1 :]:
            x_overlap = max(0.0, min(a.x1, b.x1) - max(a.x0, b.x0))
            y_overlap = max(0.0, min(a.y1, b.y1) - max(a.y0, b.y0))
            if x_overlap * y_overlap > 80:
                overlaps += 1
    min_font = min(font_sizes) if font_sizes else 0.0
    min_body_font = min(body_font_sizes) if body_font_sizes else 0.0
    return {
        "text_count": len(font_sizes),
        "min_font_size": round(min_font, 2),
        "min_body_font_size": round(min_body_font, 2),
        "clipped_text_count": clipped,
        "text_overlap_count": overlaps,
        "provenance_footer_rendered": PROVENANCE_FOOTER
        in {text.get_text().strip() for text in fig.findobj(match=Text) if text.get_visible()},
    }


def _add_bubble_size_legend(
    ax: plt.Axes,
    max_musd: float,
    area_fn: Callable[[float], float],
    *,
    loc: LegendLocation = "lower right",
    bbox_to_anchor: tuple[float, float] | None = None,
    title: str = "2024 market",
) -> None:
    """Add a reference-bubble size key so the bubble-area channel is quantitative.

    ``area_fn`` maps a market value (USD millions) to scatter marker area ``s``;
    the same function the figure used to size its bubbles. Reference bubbles are
    placed at a small/medium/large fraction of the largest market in the figure.
    """
    from matplotlib.lines import Line2D

    # Cap the legend marker size so the largest reference bubble does not overlap
    # its neighbors (the chart's biggest bubble can be far larger than a legend
    # entry should be). The legend is a key, not a scaled reproduction.
    def _legend_markersize(musd: float) -> float:
        return min((area_fn(musd) ** 0.5) / 2.2, 10.0)

    ref_musd = [max_musd * 0.1, max_musd * 0.4, max_musd]
    handles = [
        Line2D(
            [0],
            [0],
            marker="o",
            linestyle="none",
            markerfacecolor="#999999",
            markeredgecolor="black",
            alpha=0.6,
            markersize=_legend_markersize(v),
            label=_fmt_b(v),
        )
        for v in ref_musd
    ]
    legend = ax.legend(
        handles=handles,
        loc=loc,
        bbox_to_anchor=bbox_to_anchor,
        title=title,
        fontsize=10,
        labelspacing=2.6,
        borderpad=1.2,
        handletextpad=1.4,
        title_fontsize=9,
        framealpha=0.92,
    )
    legend.get_frame().set_linewidth(0.6)
    ax.add_artist(legend)


def _annotate_markers_above(
    ax: plt.Axes,
    markers: list[tuple[str, float, str]],
    *,
    fontsize: int = 11,
) -> None:
    """Place vertical-line value labels in axes-fraction space ABOVE the plot area.

    Each ``markers`` entry is ``(label, x_data_value, color)``. Labels are drawn
    just above the axes top (y≈1.02 in axis-fraction units via
    ``ax.get_xaxis_transform``) with a white bbox and staggered vertically so
    adjacent labels do not overprint each other or the bars inside the plot.
    """
    # Stagger heights so neighboring labels (sorted by x) don't collide.
    order = sorted(range(len(markers)), key=lambda i: markers[i][1])
    stagger = [1.015, 1.075, 1.015, 1.075]
    rank = {idx: pos for pos, idx in enumerate(order)}
    for i, (label, xval, color) in enumerate(markers):
        y = stagger[rank[i] % len(stagger)]
        ax.text(
            xval,
            y,
            label,
            transform=ax.get_xaxis_transform(),
            ha="center",
            va="bottom",
            fontsize=fontsize,
            fontweight="bold",
            color=color,
            bbox={"facecolor": "white", "edgecolor": color, "boxstyle": "round,pad=0.25"},
            clip_on=False,
        )


def _labelled_barh(
    ax: plt.Axes,
    labels: Sequence[str],
    values: Sequence[float],
    *,
    colors: Sequence[str] | str,
    annot: Sequence[str],
    annot_fontsize: int = 11,
    annot_pad_frac: float = 0.01,
    edgecolor: str | None = None,
    pad_from_value: bool = True,
) -> matplotlib.container.BarContainer:
    """Draw a horizontal bar chart with a per-bar value label — the shared idiom.

    ``annot[i]`` is the pre-formatted string for bar ``i`` (callers use the ``_fmt_*``
    helpers). ``pad_from_value`` places the label just past each bar's tip (good for
    same-sign bars); when ``False`` the label sits at the bar tip with a leading
    space (good for signed bars that may go negative). Returns the bar container.
    """
    bars = ax.barh(list(labels), list(values), color=colors, edgecolor=edgecolor)
    if pad_from_value:
        span = max((abs(v) for v in values), default=1.0)
        pad = span * annot_pad_frac
        for bar, text in zip(bars, annot, strict=True):
            ax.text(
                bar.get_width() + pad,
                bar.get_y() + bar.get_height() / 2,
                text,
                va="center",
                fontweight="bold",
                fontsize=annot_fontsize,
            )
    else:
        for bar, text in zip(bars, annot, strict=True):
            ax.text(
                bar.get_width(),
                bar.get_y() + bar.get_height() / 2,
                "  " + text,
                va="center",
                fontweight="bold",
                fontsize=annot_fontsize,
            )
    return bars


# --------------------------------------------------------------------------- #
# Layer 3 — structured specs + parameterized renderers for shared shapes.
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class RankedBarSpec:
    """Spec for a sorted, value-labelled horizontal bar chart (figs 1, 8, 12, 21)."""

    title: str
    labels: Sequence[str]
    values: Sequence[float]
    annot: Sequence[str]
    colors: Sequence[str] | str
    xlabel: str
    figsize: tuple[float, float] = (13, 8)
    edgecolor: str | None = "black"
    annot_fontsize: int = 11
    x_margin: float = 0.20
    title_pad: float = 14
    legend: Sequence[tuple[str, str]] | None = None
    legend_loc: LegendLocation = "lower right"


def _render_ranked_barh(spec: RankedBarSpec, path: Path) -> Path:
    """Render any ranked horizontal-bar figure from its structured spec."""
    fig, ax = _styled_ax(
        figsize=spec.figsize,
        title=spec.title,
        xlabel=spec.xlabel,
        title_pad=spec.title_pad,
        margins=spec.x_margin,
    )
    _labelled_barh(
        ax,
        spec.labels,
        spec.values,
        colors=spec.colors,
        annot=spec.annot,
        annot_fontsize=spec.annot_fontsize,
        edgecolor=spec.edgecolor,
    )
    if spec.legend is not None:
        _category_legend(ax, spec.legend, loc=spec.legend_loc)
    return _save(fig, path)


@dataclass(frozen=True)
class MCDistributionSpec:
    """Spec for a Monte-Carlo distribution histogram (figs 5, 11, 14)."""

    title: str
    samples_b: np.ndarray  # samples already in USD billions
    xlabel: str
    p10_b: float
    p50_b: float
    p90_b: float
    bins: int = 60
    color: str = "#1b9e77"
    figsize: tuple[float, float] = (12, 6.5)
    p_decimals: int = 1
    point_b: float | None = None  # optional base-point overlay (green solid line)
    point_label: str = "point"


def _render_mc_distribution(spec: MCDistributionSpec, path: Path) -> Path:
    """Render a seeded Monte-Carlo distribution with P10/P50/P90 (and optional point)."""
    fig, ax = _styled_ax(
        figsize=spec.figsize,
        title=spec.title,
        xlabel=spec.xlabel,
        ylabel="Monte-Carlo frequency",
        title_pad=42,  # headroom for the above-axes percentile labels
    )
    ax.hist(spec.samples_b, bins=spec.bins, color=spec.color, alpha=0.8, edgecolor="white")
    for val, color in [(spec.p10_b, C_FRONTIER), (spec.p50_b, "#000000"), (spec.p90_b, C_FRONTIER)]:
        ax.axvline(val, color=color, ls="--", lw=2)
    markers = [
        (f"P10 ${spec.p10_b:.{spec.p_decimals}f}B", spec.p10_b, C_FRONTIER),
        (f"P50 ${spec.p50_b:.{spec.p_decimals}f}B", spec.p50_b, "#000000"),
        (f"P90 ${spec.p90_b:.{spec.p_decimals}f}B", spec.p90_b, C_FRONTIER),
    ]
    if spec.point_b is not None:
        ax.axvline(spec.point_b, color=C_BULL, ls="-", lw=2.5)
        markers.append(
            (f"{spec.point_label} ${spec.point_b:.{spec.p_decimals}f}B", spec.point_b, C_BULL)
        )
    _annotate_markers_above(ax, markers)
    return _save(fig, path)


@dataclass(frozen=True)
class ScenarioFanSpec:
    """Spec for a bear/base/bull fan chart (figs 6, 23)."""

    title: str
    years: Sequence[float]
    bear_b: Sequence[float]  # all series in USD billions
    base_b: Sequence[float]
    bull_b: Sequence[float]
    ylabel: str
    figsize: tuple[float, float] = (13, 8)
    base_lw: float = 3.0
    legend_loc: LegendLocation = "upper left"
    label_endpoints: bool = False  # label bear/base/bull endpoints (corpus fan)
    label_base_only: bool = False  # label only the base endpoint (per-sector fan)
    ceiling: float | None = None  # optional TAM ceiling line (SAME units as the series)
    ceiling_label: str = "TAM ceiling"


def _render_scenario_fan(spec: ScenarioFanSpec, path: Path) -> Path:
    """Render a bear/base/bull projection fan from its structured spec."""
    fig, ax = _styled_ax(
        figsize=spec.figsize,
        title=spec.title,
        xlabel="Year",
        ylabel=spec.ylabel,
        margins=0.1,
    )
    ax.fill_between(
        spec.years, spec.bear_b, spec.bull_b, color=C_BASE, alpha=0.2, label="bear–bull range"
    )
    ax.plot(spec.years, spec.base_b, color=C_BASE, lw=spec.base_lw, marker="o", label="base")
    ax.plot(spec.years, spec.bear_b, color=C_BEAR, lw=2, ls="--", label="bear")
    ax.plot(spec.years, spec.bull_b, color=C_BULL, lw=2, ls="--", label="bull")
    if spec.ceiling is not None:
        # The base/bull CAGR paths compound past the saturating TAM ceiling — draw it
        # so the overshoot (the optimistic upper rail vs the addressable cap) is visible.
        ax.axhline(spec.ceiling, color="#555555", ls=":", lw=1.8, label=spec.ceiling_label)
    if spec.label_base_only:
        # base_b for the per-sector fan is in USD millions; render it in billions
        # (matching the aggregate fan / Fig 23). Without the /1000 inside _fmt_b
        # this label historically read "$22667.4B" instead of the correct "$22.7B".
        ax.text(spec.years[-1], spec.base_b[-1], "  " + _fmt_b(spec.base_b[-1]), fontweight="bold")
    if spec.label_endpoints:
        for label, series in (("bear", spec.bear_b), ("base", spec.base_b), ("bull", spec.bull_b)):
            ax.text(
                spec.years[-1],
                series[-1],
                f"  {label}: ${series[-1]:.0f}B",
                fontweight="bold",
                fontsize=11,
            )
    ax.legend(fontsize=12, loc=spec.legend_loc)
    return _save(fig, path)


@dataclass(frozen=True)
class WaterfallStep:
    """A single step in a waterfall: a signed delta with its label and color."""

    label: str
    delta_b: float  # signed change in USD billions (negative = deduction)
    color: str


@dataclass(frozen=True)
class WaterfallSpec:
    """Spec for an opening→steps→closing waterfall (figs 22, 26)."""

    title: str
    ylabel: str
    open_label: str
    open_b: float
    steps: Sequence[WaterfallStep]
    close_label: str
    close_b: float
    figsize: tuple[float, float] = (15, 9)
    open_color: str = C_NEUTRAL_DARK
    close_color: str = C_NEUTRAL_GREEN
    total_decimals: int = 1
    step_decimals: int = 1
    xtick_rotation: float = 45
    xtick_label_width: int = 16
    xtick_fontsize: float = 9
    y_margin: float = 0.08
    ylim_top_frac: float | None = None  # set explicit ylim (0, open_b * frac) when given
    step_label_fontsize: int = 9


def _render_waterfall(spec: WaterfallSpec, path: Path) -> Path:
    """Render an opening/steps/closing waterfall from its structured spec."""
    labels = [spec.open_label] + [s.label for s in spec.steps] + [spec.close_label]
    fig, ax = _styled_ax(
        figsize=spec.figsize,
        title=spec.title,
        ylabel=spec.ylabel,
        margins=(0.0, spec.y_margin),
    )
    # Opening bar.
    ax.bar(0, spec.open_b, color=spec.open_color, edgecolor="black")
    ax.text(
        0,
        spec.open_b,
        f"${spec.open_b:.{spec.total_decimals}f}B",
        ha="center",
        va="bottom",
        fontweight="bold",
        fontsize=11,
    )
    # Step bars (each floats on the running total; sign drives bottom vs top + label side).
    running = spec.open_b
    for i, step in enumerate(spec.steps, start=1):
        new = running + step.delta_b
        bottom = min(running, new)
        ax.bar(i, abs(step.delta_b), bottom=bottom, color=step.color, edgecolor="black")
        sign = "+" if step.delta_b >= 0 else "−"
        ax.text(
            i,
            max(running, new) if step.delta_b >= 0 else min(running, new),
            f"{sign}${abs(step.delta_b):.{spec.step_decimals}f}B",
            ha="center",
            va="bottom" if step.delta_b >= 0 else "top",
            fontweight="bold",
            fontsize=spec.step_label_fontsize,
            color=step.color if step.delta_b < 0 else "#222222",
        )
        running = new
    # Closing bar.
    last = len(labels) - 1
    ax.bar(last, spec.close_b, color=spec.close_color, edgecolor="black")
    ax.text(
        last,
        spec.close_b,
        f"${spec.close_b:.{spec.total_decimals}f}B",
        ha="center",
        va="bottom",
        fontweight="bold",
        fontsize=11,
    )
    ax.set_xticks(list(range(len(labels))))
    wrapped_labels = [
        "\n".join(textwrap.wrap(label, width=spec.xtick_label_width, break_long_words=False))
        or label
        for label in labels
    ]
    ax.set_xticklabels(
        wrapped_labels,
        rotation=spec.xtick_rotation,
        ha="right" if spec.xtick_rotation else "center",
        fontsize=spec.xtick_fontsize,
    )
    if spec.ylim_top_frac is not None:
        ax.set_ylim(0, spec.open_b * spec.ylim_top_frac)
    return _save(fig, path)


# Rich registry rows used by the figure validator. The public ``FIGURE_CAPTIONS``
# dict remains the manuscript-caption surface.
@dataclass(frozen=True)
class FigureEntry:
    """Metadata for one rendered figure artifact."""

    number: int
    slug: str
    caption: str
    alt_text: str
    section: str
    role: str
    renderer_key: str
    decision_question: str = ""
    insight_title: str = ""
    data_relationship: str = ""
    interpretation_risk: str = ""
    review_focus: str = ""

    @property
    def filename(self) -> str:
        """PNG filename derived from the stable slug."""
        return f"{self.slug}.png"

    @property
    def editorial_brief(self) -> dict[str, str]:
        return {
            "decision_question": self.decision_question,
            "insight_title": self.insight_title,
            "data_relationship": self.data_relationship,
            "interpretation_risk": self.interpretation_risk,
            "review_focus": self.review_focus,
        }


# Canonical figure registry: number (= filename ordinal) -> (slug, caption). The
# single source of truth for the manuscript's List of Figures and the numbered
# captions. Kept in lockstep with render_all() by test_figures (count + slugs).
#
# Caption standard (every entry): open with a one-clause plain-language description
# of WHAT the figure shows (axes / encoding), then state the takeaway / insight.
# No volatile MC-sampled numbers in caption strings — only stable structural facts.
FIGURE_CAPTIONS: dict[int, tuple[str, str]] = {
    1: (
        "01_sector_market_bar",
        "Horizontal bars rank the EntoTech sectors by 2024 market size (USD billions). "
        "Today's largest sector (sericulture) is not the growth engine: the 2024 ranking "
        "inverts by 2035, so size now is a poor guide to where the expansion lands (cf. Fig 6).",
    ),
    2: (
        "02_landscape_bubble",
        "Bubble plot of CAGR (x) versus technology-readiness level (y), bubble area = 2024 "
        "market. Insect feed is the rare high-CAGR / high-TRL sweet spot; mature biocontrol and "
        "pollination are the low-growth cash base; frontier sectors sit high-growth but "
        "low-readiness.",
    ),
    3: (
        "03_tech_tree",
        "Layered capability dependency diagram (DAG; foundational left → product right), "
        "node color = TRL, frontier nodes red-ringed. Every sector traces back through "
        "bioprocessing to shared mass-rearing roots: an upstream improvement propagates "
        "across the portfolio, and an upstream bottleneck caps multiple sectors at once.",
    ),
    4: (
        "04_fermi_tornado",
        "Tornado chart ranking each Fermi factor by the output swing it produces for the "
        "insect-feed revenue estimate. Substitution share dominates: the binding uncertainty is "
        "regulatory/behavioral adoption, not price — that is where the diligence budget should go.",
    ),
    5: (
        "05_fermi_distribution",
        "Seeded Monte-Carlo histogram of addressable insect-feed protein revenue (USD billions) "
        "with P10/P50/P90 markers. The multiplicative Fermi structure produces a long upper tail "
        "(mean above median), so a single-point estimate understates the upside.",
    ),
    6: (
        "06_projection_fan",
        "Bear/base/bull projection fan for Insect-Based Animal Feed from 2024 to 2035 (market "
        "size on y, year on x), the shaded band spanning the scenario range. The spread is "
        "scenario-driven — bull and bear scale the base CAGR up and down — so the band width is "
        "a growth-rate assumption, not measured uncertainty.",
    ),
    7: (
        "07_tam_sam_som",
        "Concentric funnel of TAM, SAM, and SOM for Insect-Based Animal Feed, each tier's width "
        "proportional to its dollar size and labeled with its share of the TAM. A small SOM "
        "against a large SAM marks a market early on its penetration curve — most of the "
        "addressable opportunity is still uncaptured, and the CAGR-projected 2035 market "
        "overshoots the TAM ceiling the funnel bounds against. Read the funnel as the obtainable "
        "slice, not the optimistic trajectory.",
    ),
    8: (
        "08_frontier_landscape",
        "Horizontal bars of 2024 market size, each annotated with its TRL and colored by maturity "
        "class (blue = established, red = frontier / flagged or TRL ≤ 4). The view separates the "
        "mature cash base from the speculative frontier so size and readiness read together "
        "rather than market size alone.",
    ),
    9: (
        "09_trl_readiness",
        "Histogram of tech-tree capability counts by TRL, with the frontier band (TRL ≤ 3) shaded. "
        "The foundational layer is mature (TRL 7–9) while pharma and gene-edit nodes cluster low: "
        "the near-term ceiling is set by these low-TRL upstream capabilities.",
    ),
    10: (
        "10_market_composition",
        "Pareto bars rank sector share of the 2024 market, with a cumulative-share line and "
        "frontier sectors colored red. The portfolio is concentrated, not even: a few mature "
        "sectors dominate the footprint while the speculative frontier remains outside today's "
        "dominant revenue base.",
    ),
    11: (
        "11_frontier_fermi",
        "Seeded Monte-Carlo histogram of a speculative acoustic/EMF termite-abatement market "
        "(USD billions) with P10/P50/P90 markers. The width is the message: an estimate dominated "
        "by an unvalidated adoption assumption is a hypothesis, not a forecast.",
    ),
    12: (
        "12_capability_leverage",
        "Horizontal bars rank tech-tree capabilities by leverage — sectors unlocked (transitive "
        "reach) with betweenness centrality annotated. Mass-rearing tops betweenness centrality "
        "and ties feedstock_substrate on reach (both unlock all 12 sectors): the computed "
        "restatement of the platform thesis. Leverage measures reach across the portfolio, not "
        "defensibility.",
    ),
    13: (
        "13_risk_return",
        "Scatter of composite risk (x) versus return CAGR (y), bubble area = 2024 market, frontier "
        "sectors red. Insect feed offers the best return-per-risk among the large markets; mature "
        "sectors cluster low-risk/moderate-return; frontier sectors sit at maximal risk.",
    ),
    14: (
        "14_aggregate_mc",
        "Corpus-level Monte-Carlo histogram of the 2035 aggregate market (USD billions) with "
        "P10/P50/P90 markers and the deterministic base point overlaid. The base point sits inside "
        "a wide band; because sectors are sampled independently this is a diversified scenario, "
        "not a universal lower bound on every spread statistic (cf. Figs 17, 23).",
    ),
    15: (
        "15_cagr_vs_logistic",
        "Two projection curves for Insect-Based Animal Feed — unbounded CAGR compounding versus a "
        "saturating logistic S-curve — with the divergence between them shaded. They split sharply "
        "by 2035: the gap is model-choice risk hidden inside any single projection.",
    ),
    16: (
        "16_risk_heatmap",
        "Twin heatmaps with sectors as rows (sorted by composite risk): a left return column and a "
        "right block of maturity-, confidence-, and composite-risk columns. The return column uses "
        "its own high-is-good scale while the risk block uses low-is-good scale, so green = better "
        "in BOTH panels — high return and low risk both read green — letting the safest, "
        "highest-return sectors be spotted at a glance.",
    ),
    17: (
        "17_fermi_correlation_bands",
        "Two horizontal P10–P90 bands for the same Fermi estimate, computed under independent "
        "versus perfectly-correlated (comonotonic) factors, with the P50 marked. Independence "
        "and positive dependence give contrasting scenarios; the comonotonic case is a "
        "convex-order "
        "stress case, not a universal P10–P90 bound — reporting both is the honest alternative "
        "to inventing one dependence width.",
    ),
    18: (
        "18_provenance",
        "Provenance dashboard: a left panel of the corpus FACT/ESTIMATE/MODEL share and a right "
        "panel of each sector's metric-confidence mix (high → speculative). The honesty "
        "watermark — a small FACT share, the rest ESTIMATE — shows where the sourced "
        "anchors actually exist.",
    ),
    19: (
        "19_business_plan_comparison",
        "Three aligned panels compare the archetypal ventures on NPV, IRR spread against a "
        "10% cost-of-capital hurdle, and payback period. The mature biocontrol insectary leads "
        "on IRR and payback despite modest growth; capital-heavy plans can return below cost of "
        "capital — high gross margin does not rescue a slow, heavy ramp.",
    ),
    20: (
        "20_payback_curves",
        "Cumulative cash-flow trajectories per venture (USD millions on y, years from launch "
        "on x), with each plan's payback crossing of the zero line marked. The curves show how "
        "long each venture stays underwater and how steeply it recovers — the capital-light "
        "insectary "
        "crosses first, the heavy CPG and robotic-hive plans last.",
    ),
    21: (
        "21_sector_attractiveness",
        "Horizontal bars rank sectors by a tunable composite attractiveness score (balanced "
        "return versus risk, 0–1), frontier sectors colored red and each bar annotated with its "
        "CAGR and risk. The frontier sector ranks below the high-CAGR leaders because risk, not "
        "growth, dominates the weighting; the lowest scorers are low-TRL/low-confidence "
        "established sectors — this is a triage ordering, not a verdict on truth.",
    ),
    22: (
        "22_growth_waterfall",
        "Waterfall stepping from the 2024 aggregate market up through each sector's 2024→2035 "
        "growth contribution to the 2035 total (USD billions). A few sectors supply over half of "
        "the expansion — the 'twelve sectors' framing overstates how diversified the growth "
        "actually is.",
    ),
    23: (
        "23_aggregate_scenario_fan",
        "Corpus-level bear/base/bull scenario fan for the aggregate market to 2035, summing the "
        "per-sector bands with no diversification credit. This honest wide bracket is wider than "
        "the diversified Monte-Carlo (Fig 14) precisely because it treats the scenarios as "
        "correlated across sectors.",
    ),
    24: (
        "24_npv_discount_sensitivity",
        "NPV-vs-discount-rate curves for the venture archetypes, one line each, "
        "with the NPV=0 hurdle line and each plan's own discount rate marked. "
        "The rate where a curve crosses zero is its IRR: the steep, late-crossing ventures "
        "(robotic hive, edible CPG) are the most "
        "discount-rate-sensitive and break even only below their own cost of capital, while the "
        "insectary clears the hurdle with the most room to spare.",
    ),
    25: (
        "25_terminal_value_bracket",
        "Horizontal bars span each venture's NPV from the truncated floor to the Gordon-perpetuity "
        "ceiling, against an NPV=0 line. The truth lies between truncation and perpetuity, not at "
        "either extreme: any venture that straddles the cost-of-capital line is bracket-dependent "
        "rather than cleanly accepted or rejected by the truncated headline alone.",
    ),
    26: (
        "26_tam_overlap_waterfall",
        "Waterfall stepping from the gross 2024 market headline through each pairwise "
        "sector-overlap deduction and configured higher-order addback to the clamped net market "
        "(USD billions). Removing the "
        "bee-economy, vector-control, and infrastructure-vs-feed overlaps trims the headline only "
        "slightly, but reporting gross and net together makes the no-double-count assumption "
        "auditable rather than silent.",
    ),
    27: (
        "27_mirr_vs_irr",
        "Grouped horizontal bars contrast each venture's headline IRR with its MIRR (interim cash "
        "reinvested at the cost of capital, not at the IRR). IRR's reinvest-at-IRR assumption "
        "overstates return for the strong performers — the insectary's IRR exceeds its MIRR — so "
        "MIRR is the honest companion; for weak performers near the hurdle the order flips and "
        "MIRR can exceed IRR, since reinvesting at the cost of capital beats their own low IRR.",
    ),
    28: (
        "28_experience_curve",
        "Wright's-law cost-down curve for insect-meal production: unit cost ($/tonne) falls with "
        "cumulative output until it undercuts the fishmeal benchmark, with the parity year marked. "
        "This models the thesis's binding price-parity question mechanistically — the takeaway is "
        "WHEN parity arrives under the stated learning rate, not an assumed substitution share; "
        "tune the learning rate or volume trajectory and the crossing moves.",
    ),
    29: (
        "29_scenario_expected_value",
        "Bear/base/bull 2035 aggregates with their subjective probability weights, against the "
        "probability-weighted expected value. The base case is the MODAL path; the EV is the MEAN "
        "— and for this right-skewed scenario set the EV sits slightly above the modal base, "
        "because the large bull magnitude outweighs the heavier bear probability. Makes explicit "
        "that the headline base case is not the distribution's expected value.",
    ),
    30: (
        "30_time_to_tam_saturation",
        "Horizontal bars show the year each sector's saturating logistic projection first reaches "
        "90% of its own TAM ceiling, sorted soonest left. Sectors reaching saturation within the "
        "projection decade face near-term market-ceiling risk — their realistic upside is bounded "
        "regardless of CAGR assumptions — while late-saturating sectors retain runway beyond 2035.",
    ),
    31: (
        "31_capability_reach",
        "Horizontal bars rank the top 15 tech-tree capability nodes by downstream reach "
        "(transitive descendant count), with value labels. High-reach nodes are foundational "
        "bottlenecks: a delay in feedstock supply or mass rearing propagates across essentially "
        "every sector in the portfolio, while leaf-level capabilities affect only their "
        "immediate downstream node.",
    ),
    32: (
        "32_aggregate_cagr_sensitivity",
        "Horizontal tornado bars rank sectors by how much a one-percentage-point CAGR surprise "
        "moves the total 2035 corpus market, all else held constant. The chart separates growth "
        "share from sensitivity: the largest existing markets and the fastest growers are not "
        "always the same assumptions the aggregate forecast rides on most.",
    ),
    33: (
        "33_mc_convergence",
        "Two-panel Monte Carlo precision audit: cumulative P10/P50/P90 paths on the left and "
        "split-batch means with a finite-draw error interval on the right. The display separates "
        "numerical simulation error from model uncertainty and makes the configured draw count "
        "and stability gate inspectable.",
    ),
    34: (
        "34_evidence_quality",
        "Horizontal bars audit sector evidence quality as a normalized source-strength "
        "and confidence signal, with stale-record and diligence-gate counts annotated. "
        "The ranking identifies where review effort is most urgent; it does not turn "
        "a recent or official record into a true market forecast.",
    ),
    35: (
        "35_milestone_timeline",
        "Horizontal milestone timeline plots dated EntoTech sector events (facility, "
        "funding, regulatory, distress, deployment) across 2025-2026, color-coded by "
        "kind. It renders a cohort snapshot of who opened, scaled, funded, regulated, "
        "or failed when - a diligence map, not a market claim.",
    ),
    36: (
        "36_biomimetic_transfer",
        "Horizontal bars rank each bio-inspired morphology principle by the lowest TRL "
        "among the capabilities it links, with evidence-key, sector, and formal-bound "
        "counts annotated. The wasp-comb, termite-mound, wing-patterning, silk, "
        "tissue-morphogenesis, and tracheal-scaling principles all attach to "
        "research-stage capabilities, so the transfer is a diligence worklist rather "
        "than a market.",
    ),
    37: (
        "37_physical_scaling_bounds",
        "Horizontal bars compare the scaling exponent attached to each physical bound, "
        "with the flight-power 3.5 exponent highlighted against the muscle-power 3.0 "
        "reference. The chart separates exact similarity identities from empirical "
        "exponents: the 0.5 residual is a formal consequence of the stated model, "
        "while the coefficients themselves remain sourced estimates.",
    ),
}

_FIGURE_SECTIONS: dict[int, str] = {
    1: "00 Executive Summary — Market, Capability, and Diligence Findings",
    2: "03 Cross-Sector Market Landscape and Evidence Depth",
    3: "05 EntoTech Capability Tech Tree",
    4: "06 Fermi Estimates, Monte Carlo Bands, and Price-Parity Assumptions",
    5: "06 Fermi Estimates, Monte Carlo Bands, and Price-Parity Assumptions",
    6: "07 Market Projections, TAM Caps, and Scenario Expected Value",
    7: "07 Market Projections, TAM Caps, and Scenario Expected Value",
    8: "03 Cross-Sector Market Landscape and Evidence Depth",
    9: "10 Frontier Technologies and Speculative Insect Applications",
    10: "03 Cross-Sector Market Landscape and Evidence Depth",
    11: "10 Frontier Technologies and Speculative Insect Applications",
    12: "05 EntoTech Capability Tech Tree",
    13: "11 Portfolio Construction and Capital Allocation",
    14: "07 Market Projections, TAM Caps, and Scenario Expected Value",
    15: "07 Market Projections, TAM Caps, and Scenario Expected Value",
    16: "11 Portfolio Construction and Capital Allocation",
    17: "06 Fermi Estimates, Monte Carlo Bands, and Price-Parity Assumptions",
    18: "02 Methodology — Configurable Data, Tested Engines, and Analytical Invariants",
    19: "08 Business Plans and Illustrative Unit Economics",
    20: "08 Business Plans and Illustrative Unit Economics",
    21: "11 Portfolio Construction and Capital Allocation",
    22: "11 Portfolio Construction and Capital Allocation",
    23: "07 Market Projections, TAM Caps, and Scenario Expected Value",
    24: "08 Business Plans and Illustrative Unit Economics",
    25: "08 Business Plans and Illustrative Unit Economics",
    26: "03 Cross-Sector Market Landscape and Evidence Depth",
    27: "08 Business Plans and Illustrative Unit Economics",
    28: "06 Fermi Estimates, Monte Carlo Bands, and Price-Parity Assumptions",
    29: "07 Market Projections, TAM Caps, and Scenario Expected Value",
    30: "07 Market Projections, TAM Caps, and Scenario Expected Value",
    31: "05 EntoTech Capability Tech Tree",
    32: "11 Portfolio Construction and Capital Allocation",
    33: "02 Methodology — Configurable Data, Tested Engines, and Analytical Invariants",
    34: "09 Risk, Diligence Gates, and Evidence Limits",
    35: "09 Risk, Diligence Gates, and Evidence Limits",
    36: "05 EntoTech Capability Tech Tree",
    37: "05 EntoTech Capability Tech Tree",
}

_FIGURE_ROLES: dict[int, str] = {
    1: "landscape",
    2: "landscape",
    3: "capability",
    4: "uncertainty",
    5: "uncertainty",
    6: "projection",
    7: "projection",
    8: "frontier",
    9: "capability",
    10: "landscape",
    11: "frontier",
    12: "capability",
    13: "portfolio",
    14: "uncertainty",
    15: "projection",
    16: "portfolio",
    17: "uncertainty",
    18: "provenance",
    19: "venture",
    20: "venture",
    21: "portfolio",
    22: "portfolio",
    23: "projection",
    24: "venture",
    25: "venture",
    26: "landscape",
    27: "venture",
    28: "uncertainty",
    29: "projection",
    30: "projection",
    31: "capability",
    32: "portfolio",
    33: "uncertainty",
    34: "provenance",
    35: "provenance",
    36: "capability",
    37: "capability",
}

_FIGURE_RENDERERS: dict[int, str] = {
    1: "fig_sector_market_bar",
    2: "fig_market_cagr_bubble",
    3: "fig_tech_tree",
    4: "fig_fermi_tornado",
    5: "fig_fermi_distribution",
    6: "fig_projection_fan",
    7: "fig_tam_sam_som",
    8: "fig_frontier_landscape",
    9: "fig_trl_readiness",
    10: "fig_market_composition",
    11: "fig_fermi_distribution",
    12: "fig_leverage",
    13: "fig_risk_return",
    14: "fig_aggregate_mc",
    15: "fig_cagr_vs_logistic",
    16: "fig_sector_risk_heatmap",
    17: "fig_fermi_correlation_bands",
    18: "fig_provenance",
    19: "fig_business_plan_comparison",
    20: "fig_payback_curves",
    21: "fig_sector_attractiveness",
    22: "fig_growth_waterfall",
    23: "fig_aggregate_scenario_fan",
    24: "fig_npv_discount_sensitivity",
    25: "fig_terminal_value_bracket",
    26: "fig_tam_overlap_waterfall",
    27: "fig_mirr_vs_irr",
    28: "fig_experience_curve",
    29: "fig_scenario_expected_value",
    30: "fig_time_to_tam_saturation",
    31: "fig_capability_reach",
    32: "fig_aggregate_cagr_sensitivity",
    33: "fig_mc_convergence",
    34: "fig_evidence_quality",
    35: "fig_milestone_timeline",
    36: "fig_biomimetic_transfer",
    37: "fig_physical_scaling_bounds",
}

_FIGURE_QUESTIONS: dict[int, str] = {
    1: "Which sectors are large today, and how does today's size mislead the growth thesis?",
    2: "Which sectors combine growth with maturity, and which are frontier options?",
    3: "Which upstream capabilities gate the rest of the portfolio?",
    4: "Which Fermi factor moves the insect-feed revenue estimate most?",
    5: "How wide is the insect-feed revenue range under seeded Monte-Carlo sampling?",
    6: "How much does the feed projection depend on scenario CAGR assumptions?",
    7: "How much of the feed TAM is realistically reachable through SAM and SOM?",
    8: "How much of today's market is established versus frontier?",
    9: "Where do low-readiness capability bottlenecks sit in the Tech Tree?",
    10: "How concentrated is the 2024 sector mix, and where does frontier exposure sit?",
    11: "How uncertain is the speculative acoustic-abatement option?",
    12: "Which capabilities unlock the most downstream sectors?",
    13: "Which sectors offer the best return for their composite risk?",
    14: "How wide is the aggregate 2035 market range under diversified sector sampling?",
    15: "How much model-choice risk hides between CAGR and logistic adoption?",
    16: "Which sectors combine higher returns with lower composite risk?",
    17: "How much does factor correlation widen a Fermi uncertainty band?",
    18: "How much of the corpus is sourced, estimated, or model-derived?",
    19: "Which venture archetypes survive the NPV, IRR, and payback checks?",
    20: "How long does each venture remain cash-flow negative before payback?",
    21: "Which sectors rank highest when return is balanced against risk?",
    22: "Which sectors contribute most of the projected 2024 to 2035 growth?",
    23: "How wide is the correlated aggregate scenario bracket?",
    24: "Which ventures are most sensitive to discount-rate assumptions?",
    25: "Which ventures flip decision status when terminal value is included?",
    26: "How much does overlap de-duplicate the gross 2024 market headline?",
    27: "How much does MIRR temper or lift the headline IRR story?",
    28: "When does the insect-meal cost curve reach fishmeal parity?",
    29: "How does scenario probability weighting shift the aggregate expected value?",
    30: "Which sectors hit TAM saturation soonest under the logistic lens?",
    31: "Which capability nodes have the broadest downstream reach?",
    32: "Which sector CAGR assumptions move the aggregate forecast most?",
    33: (
        "Are the aggregate Monte Carlo mean and quantiles numerically stable "
        "at the configured draw count?"
    ),
    34: "Where is evidence stale, sparse, or weak enough to change diligence priority?",
    35: (
        "Which dated 2025-2026 events mark capacity, funding, regulation, and "
        "distress across the sectors?"
    ),
    36: "Which bio-inspired morphology principles attach to the earliest-stage capabilities?",
    37: "Which physical bounds are exact scaling identities, and which exponents are empirical?",
}

_FIGURE_DATA_RELATIONSHIPS: dict[int, str] = {
    1: "Ordered sector-size comparison linking current scale to later growth contribution.",
    2: "Three-variable sector comparison: CAGR, TRL, and market-size bubble area.",
    3: "Directed capability dependency graph from foundations to products.",
    4: "One-factor-at-a-time sensitivity ranking for the insect-feed Fermi model.",
    5: "Seeded Monte-Carlo distribution with percentile markers and point estimate.",
    6: "Scenario time series comparing bear, base, and bull feed trajectories.",
    7: "Nested funnel comparison of TAM, SAM, and SOM for feed penetration.",
    8: "Market-size ranking crossed with maturity class and TRL annotation.",
    9: "Capability-count distribution by TRL with the frontier band highlighted.",
    10: "Pareto concentration view combining sector share bars and cumulative share.",
    11: "Speculative frontier distribution for acoustic/EMF abatement addressability.",
    12: "Capability-leverage ranking combining downstream reach and betweenness.",
    13: "Risk-return scatter using CAGR, composite risk, market size, and frontier status.",
    14: "Aggregate Monte-Carlo distribution from independently sampled sector projections.",
    15: "Projection model comparison between CAGR compounding and logistic adoption.",
    16: "Sector-by-metric heatmap separating return and risk dimensions.",
    17: "Interval-band comparison between independent and comonotonic Fermi factors.",
    18: "Corpus provenance composition by tag and metric confidence.",
    19: "Venture-archetype comparison across NPV, IRR, and payback metrics.",
    20: "Cumulative cash-flow trajectories showing time below and above payback.",
    21: "Attractiveness ranking from a tunable return-versus-risk score.",
    22: "Contribution waterfall from 2024 aggregate market to 2035 aggregate total.",
    23: "Correlated aggregate scenario fan summing per-sector bear/base/bull paths.",
    24: "Discount-rate sensitivity curves with NPV=0 and plan-rate reference lines.",
    25: "Terminal-value bracket spanning truncated NPV and perpetuity-sensitive upside.",
    26: "Overlap-deduction waterfall from gross market headline to net de-duplicated total.",
    27: "Paired return-metric comparison between IRR and MIRR by venture archetype.",
    28: "Experience-curve crossing between insect-meal unit cost and fishmeal benchmark.",
    29: "Weighted-scenario comparison of bear/base/bull outcomes and expected value.",
    30: "Logistic saturation timing rank by sector against each sector's TAM ceiling.",
    31: "Tech-tree downstream-reach ranking for the broadest capability bottlenecks.",
    32: "One-percentage-point CAGR sensitivity ranking by aggregate 2035 market impact.",
    33: (
        "Cumulative quantile stability and split-batch Monte Carlo error diagnostics "
        "for the aggregate projection."
    ),
    34: (
        "Sector evidence audit linking source-type rank, confidence rank, "
        "freshness, and gate-topic coverage."
    ),
    35: (
        "Dated sector milestone/distress events from the milestone register, "
        "grouped by diligence kind along a 2025-2026 timeline."
    ),
    36: (
        "Morphology-principle comparison linking evidence depth, capability TRL, "
        "formal bounds, and sector reach."
    ),
    37: (
        "Scaling-exponent comparison separating geometric identities from empirical coefficients."
    ),
}

_ROLE_INTERPRETATION_RISKS: dict[str, str] = {
    "executive_synthesis": (
        "Treat this as a coverage map, not proof that every estimate is equally certain."
    ),
    "landscape": (
        "Do not infer attractiveness from size alone; market values mix FACT anchors "
        "with ESTIMATE priors."
    ),
    "capability": (
        "Do not read reach as defensibility or ease of execution; Tech-Tree links are "
        "model structure."
    ),
    "uncertainty": (
        "Do not collapse the range to the median; distribution width is part of the claim."
    ),
    "projection": (
        "Do not treat scenario or logistic bands as measured forecasts; they are "
        "assumption surfaces."
    ),
    "frontier": (
        "Do not treat frontier sizes as verified markets; low-TRL evidence and source "
        "absence are part of the view."
    ),
    "portfolio": (
        "Do not treat composite scores as truth; they are triage views sensitive to method weights."
    ),
    "provenance": (
        "Do not treat citation as a truth upgrade; FACT, ESTIMATE, and MODEL tags define "
        "confidence."
    ),
    "venture": (
        "Do not read archetype economics as investment advice; inputs are illustrative "
        "and source-tagged."
    ),
}

_ROLE_REVIEW_FOCUS: dict[str, str] = {
    "executive_synthesis": (
        "Check that corpus scope, provenance mix, and figure coverage remain legible "
        "at cover scale."
    ),
    "landscape": (
        "Check rank order, units, frontier coloring, and whether the caption prevents "
        "size-only reading."
    ),
    "capability": (
        "Check node labels, dependency direction, and whether bottlenecks are visually separable."
    ),
    "uncertainty": (
        "Check percentile labels, tail visibility, and whether uncertainty is visible "
        "without zooming."
    ),
    "projection": (
        "Check scenario labels, time axis, ceiling language, and whether model assumptions "
        "stay visible."
    ),
    "frontier": (
        "Check that speculative status, TRL, and source limits are obvious before any "
        "market reading."
    ),
    "portfolio": (
        "Check risk/return sign conventions, score labels, and sensitivity caveats at small format."
    ),
    "provenance": (
        "Check that tag shares and confidence bands remain readable and cannot be "
        "mistaken for certainty."
    ),
    "venture": (
        "Check hurdle lines, payback markers, and terminal-value caveats before reading "
        "venture rankings."
    ),
}


def _insight_from_caption(caption: str) -> str:
    parts = [part.strip() for part in caption.split(". ") if part.strip()]
    return parts[1] if len(parts) > 1 else caption


def _make_figure_entries() -> tuple[FigureEntry, ...]:
    """Build the validator registry from the public caption registry.

    Every registry dictionary (captions, sections, roles, renderers, questions,
    data relationships) is keyed by the same figure numbers; a figure added to one
    but not its siblings would otherwise fail late or drift. Guard the sync here so
    a mismatch raises at import with a clear message.
    """
    _REGISTRY_DICTS = (
        FIGURE_CAPTIONS,
        _FIGURE_SECTIONS,
        _FIGURE_ROLES,
        _FIGURE_RENDERERS,
        _FIGURE_QUESTIONS,
        _FIGURE_DATA_RELATIONSHIPS,
    )
    for registry_dict in _REGISTRY_DICTS:
        if set(registry_dict) != set(FIGURE_CAPTIONS):
            raise ValueError(
                "figure registry dicts out of sync: expected the same figure "
                f"numbers as FIGURE_CAPTIONS in {type(registry_dict).__name__} "
                f"({sorted(set(registry_dict) ^ set(FIGURE_CAPTIONS))})"
            )
    rows: list[FigureEntry] = []
    for number in sorted(FIGURE_CAPTIONS):
        slug, caption = FIGURE_CAPTIONS[number]
        rows.append(
            FigureEntry(
                number=number,
                slug=slug,
                caption=caption,
                alt_text=f"EntoTech Figure {number}: {caption}",
                section=_FIGURE_SECTIONS[number],
                role=_FIGURE_ROLES[number],
                renderer_key=_FIGURE_RENDERERS[number],
                decision_question=_FIGURE_QUESTIONS[number],
                insight_title=_insight_from_caption(caption),
                data_relationship=_FIGURE_DATA_RELATIONSHIPS[number],
                interpretation_risk=_ROLE_INTERPRETATION_RISKS[_FIGURE_ROLES[number]],
                review_focus=_ROLE_REVIEW_FOCUS[_FIGURE_ROLES[number]],
            )
        )
    return tuple(rows)


FIGURE_ENTRIES: tuple[FigureEntry, ...] = _make_figure_entries()
COVER_FIGURE_ENTRY = FigureEntry(
    number=0,
    slug="00_graphical_abstract",
    caption=(
        "Cover infographic synthesizing the EntoTech corpus: four headline KPI blocks "
        f"(net {BASE_YEAR} market, {HORIZON_YEAR} base case, {HORIZON_YEAR} TAM cap, "
        "evidence volume), one evidence-to-models-to-decisions chain, and a compact "
        f"provenance strip. It fronts the {len(FIGURE_ENTRIES)} body figures and four "
        "full-page visual abstracts."
    ),
    alt_text=(
        "Cover infographic with four KPI blocks "
        f"(net {BASE_YEAR} market, {HORIZON_YEAR} base case, {HORIZON_YEAR} TAM cap, "
        "evidence records), an evidence-to-models-to-decisions flow, a "
        "FACT/ESTIMATE/MODEL provenance strip, and a marker for four visual "
        f"abstracts inside; {len(FIGURE_ENTRIES)} body figures follow."
    ),
    section="Cover",
    role="executive_synthesis",
    renderer_key="fig_graphical_abstract",
    decision_question="What does the whole EntoTech corpus and method surface contain?",
    insight_title="The framework ties market scale, provenance mix, and figure coverage together.",
    data_relationship="Cover-level synthesis of corpus scale, provenance mix, and method coverage.",
    interpretation_risk=_ROLE_INTERPRETATION_RISKS["executive_synthesis"],
    review_focus=_ROLE_REVIEW_FOCUS["executive_synthesis"],
)
RENDERED_FIGURE_ENTRIES: tuple[FigureEntry, ...] = (COVER_FIGURE_ENTRY, *FIGURE_ENTRIES)


def expected_figure_filenames() -> list[str]:
    """Return every PNG filename that is allowed in ``output/figures``."""
    return [entry.filename for entry in RENDERED_FIGURE_ENTRIES]


def corpus_source_keys(corpus: EntoTechCorpus) -> list[str]:
    """Return stable source labels exposed by corpus metrics and claim ledger rows."""
    keys = {m.provenance.source for m in corpus.all_metrics() if m.provenance.source}
    for claim in corpus.claims:
        for field in ("source", "source_key", "citation"):
            value = claim.get(field)
            if isinstance(value, str) and value.strip():
                keys.add(value.strip())
    return sorted(keys)


def figure_provenance_payload(entry: FigureEntry, corpus: EntoTechCorpus) -> dict[str, object]:
    """Build the manifest provenance payload for a figure entry.

    ``source_keys`` is intentionally corpus-wide: it is the ledger visible through
    the shared provenance footer, not a claim that every citation feeds every mark.
    ``data_files`` is figure-lane-specific and records the narrower input surface.
    """
    keys = corpus_source_keys(corpus)
    if not keys:
        raise ValueError("figure provenance requires at least one corpus source")
    if entry.number == 0:
        data_files = [
            "data/sectors.yaml",
            "data/tech_tree.yaml",
            "data/fermi_models.yaml",
            "data/projections.yaml",
            "data/learning_curves.yaml",
            "data/business_plans.yaml",
            "data/claim_ledger.yaml",
            "data/evidence_register.yaml",
            "data/recalibration_decisions.yaml",
            "data/sector_depth.yaml",
            "data/methodology.yaml",
            "data/visualization_scholarship.yaml",
            "data/biomimetics.yaml",
            "data/source_reconciliation.yaml",
        ]
    else:
        method_row = next(
            row for row in an.method_validation_matrix(corpus) if entry.number in row.figure_numbers
        )
        data_files = sorted(set(method_row.data_inputs) | {"data/methodology.yaml"})
    return {
        "source_keys": keys,
        "source_key_count": len(keys),
        "source_key_scope": "corpus-wide ledger; figure-specific inputs are listed separately",
        "provenance_tag_share": {
            key: round(value, 6) for key, value in corpus.provenance_breakdown().items()
        },
        "data_files": data_files,
        "provenance_scope": "cover" if entry.number == 0 else "body",
    }


_FIGURE_REFERENCE = re.compile(
    r"(?<!\[)\b(Figures?|Figs?)(\.?)\s+(\d+(?:\s*(?:,|and|,\s*and)\s*\d+)*)"
)


def figure_anchor(number: int) -> str:
    return f"figure-{number:02d}"


def figure_href(number: int) -> str:
    return f"#{figure_anchor(number)}"


def link_figure_references(text: str, *, skip_self: int | None = None) -> str:
    skip = {skip_self} if skip_self is not None else set()

    def linked_number(match: re.Match[str]) -> str:
        raw = match.group(0)
        num = int(raw)
        if num in skip or num not in FIGURE_CAPTIONS:
            return raw
        return f"[{raw}]({figure_href(num)})"

    def repl(match: re.Match[str]) -> str:
        label, dot, number_text = match.groups()
        nums = [int(value) for value in re.findall(r"\d+", number_text)]
        linkable = [num for num in nums if num in FIGURE_CAPTIONS and num not in skip]
        if not linkable:
            return match.group(0)
        if len(nums) == 1:
            num = nums[0]
            if num not in FIGURE_CAPTIONS or num in skip:
                return match.group(0)
            label_text = f"{label}{dot} {number_text}"
            return f"[{label_text}]({figure_href(num)})"
        return f"{label}{dot} " + re.sub(r"\d+", linked_number, number_text)

    return _FIGURE_REFERENCE.sub(repl, text)


def figure_caption_markdown(number: int, *, include_anchor: bool = True) -> str:
    _slug, caption = FIGURE_CAPTIONS[number]
    caption = link_figure_references(caption, skip_self=number)
    anchor = f'<span id="{figure_anchor(number)}"></span>\n' if include_anchor else ""
    return f"{anchor}*Figure {number}. {caption}*"


def figure_image_markdown(entry: FigureEntry) -> str:
    """Keep accessible image text and let the authored caption own numbering."""
    alt = entry.alt_text.replace("\\", "\\\\").replace('"', '\\"')
    return f'![](figures/{entry.filename}){{alt="{alt}"}}'


def figure_block_markdown(number: int, *, include_anchor: bool = True) -> str:
    caption = figure_caption_markdown(number, include_anchor=include_anchor)
    entry = next(entry for entry in FIGURE_ENTRIES if entry.number == number)
    return f"{figure_image_markdown(entry)}\n\n{caption}"


def list_of_figures_markdown() -> str:
    """Render the manuscript List of Figures from the canonical registry."""
    lines = ["# List of Figures", "", "| # | Figure description |", "| ---: | --- |"]
    for num in sorted(FIGURE_CAPTIONS):
        _slug, caption = FIGURE_CAPTIONS[num]
        caption = link_figure_references(caption, skip_self=num).replace("|", "\\|")
        lines.append(f"| [{num}]({figure_href(num)}) | {caption} |")
    return "\n".join(lines) + "\n"


def _cover_insect_motifs(corpus: EntoTechCorpus) -> tuple[CoverInsectMotif, ...]:
    df = corpus.summary_table().sort_values("market_2024_musd", ascending=False).head(9)
    total = float(df["market_2024_musd"].sum())
    winged_ids = {
        "managed_pollination",
        "vector_control_tech",
        "biocontrol",
        "apiculture_tech",
        "insect_feed",
        "insect_food",
    }
    motifs: list[CoverInsectMotif] = []
    for idx, row in enumerate(df.itertuples(index=False)):
        share = float(row.market_2024_musd) / total
        motifs.append(
            CoverInsectMotif(
                x=0.1 + idx * 0.1,
                y=0.84 + (0.018 if idx % 2 == 0 else -0.012),
                scale=0.72 + min(share * 3.2, 0.48),
                color=PALETTE[idx % len(PALETTE)],
                angle=(-18, 10, -7, 18, -13, 8, -4, 15, -11)[idx],
                winged=str(row.id) in winged_ids,
            )
        )
    motifs.extend(
        (
            CoverInsectMotif(0.29, 0.745, 1.05, C_NEUTRAL_GREEN, -16, True),
            CoverInsectMotif(0.38, 0.745, 0.95, C_ACCENT, 14, False),
            CoverInsectMotif(0.62, 0.725, 1.02, C_ACCENT, 18, True),
            CoverInsectMotif(0.70, 0.735, 0.9, C_ESTABLISHED, -15, False),
            CoverInsectMotif(0.91, 0.745, 1.08, C_ESTABLISHED, 12, True),
            CoverInsectMotif(0.14, 0.255, 0.88, C_NEUTRAL_GREEN, -8, False),
            CoverInsectMotif(0.86, 0.255, 0.88, C_ESTABLISHED, 8, True),
        )
    )
    return tuple(motifs)


def _rotated_point(
    x: float,
    y: float,
    dx: float,
    dy: float,
    angle: float,
) -> tuple[float, float]:
    theta = np.deg2rad(angle)
    return (
        float(x + dx * np.cos(theta) - dy * np.sin(theta)),
        float(y + dx * np.sin(theta) + dy * np.cos(theta)),
    )


def _draw_cover_insect(ax: Any, motif: CoverInsectMotif, *, alpha: float = 0.9) -> None:
    body_w = 0.028 * motif.scale
    body_h = 0.014 * motif.scale
    head = _rotated_point(motif.x, motif.y, body_w * 0.62, 0.0, motif.angle)
    tail = _rotated_point(motif.x, motif.y, -body_w * 0.54, 0.0, motif.angle)
    wing_offset = body_h * 0.92
    if motif.winged:
        for side in (-1, 1):
            center = _rotated_point(
                motif.x,
                motif.y,
                -body_w * 0.12,
                wing_offset * side,
                motif.angle,
            )
            ax.add_patch(
                Ellipse(
                    center,
                    width=body_w * 1.02,
                    height=body_h * 1.22,
                    angle=motif.angle + side * 24,
                    facecolor="white",
                    edgecolor=motif.color,
                    linewidth=1.1,
                    alpha=0.32 * alpha,
                    zorder=1.3,
                )
            )
    ax.add_patch(
        Ellipse(
            (motif.x, motif.y),
            width=body_w,
            height=body_h,
            angle=motif.angle,
            facecolor=motif.color,
            edgecolor=motif.color,
            linewidth=1.0,
            alpha=alpha,
            zorder=1.5,
        )
    )
    ax.add_patch(
        Ellipse(
            head,
            width=body_h * 0.92,
            height=body_h * 0.82,
            angle=motif.angle,
            facecolor=motif.color,
            edgecolor=motif.color,
            linewidth=1.0,
            alpha=alpha,
            zorder=1.5,
        )
    )
    for offset in (-0.45, 0.0, 0.45):
        base_left = _rotated_point(motif.x, motif.y, body_w * offset, body_h * 0.42, motif.angle)
        end_left = _rotated_point(
            motif.x,
            motif.y,
            body_w * (offset - 0.15),
            body_h * 1.18,
            motif.angle,
        )
        base_right = _rotated_point(
            motif.x,
            motif.y,
            body_w * offset,
            -body_h * 0.42,
            motif.angle,
        )
        end_right = _rotated_point(
            motif.x,
            motif.y,
            body_w * (offset - 0.15),
            -body_h * 1.18,
            motif.angle,
        )
        for start, end in ((base_left, end_left), (base_right, end_right)):
            ax.plot(
                [start[0], end[0]],
                [start[1], end[1]],
                color=motif.color,
                linewidth=1.0 * motif.scale,
                alpha=alpha,
                solid_capstyle="round",
                zorder=1.4,
            )
    for side in (-1, 1):
        antenna = _rotated_point(
            head[0],
            head[1],
            body_w * 0.35,
            side * body_h * 0.45,
            motif.angle,
        )
        ax.plot(
            [head[0], antenna[0]],
            [head[1], antenna[1]],
            color=motif.color,
            linewidth=0.9 * motif.scale,
            alpha=alpha,
            solid_capstyle="round",
            zorder=2.9,
        )
    ax.plot(
        [tail[0], motif.x],
        [tail[1], motif.y],
        color="white",
        linewidth=0.9 * motif.scale,
        alpha=0.4 * alpha,
        solid_capstyle="round",
        zorder=1.6,
    )


# --------------------------------------------------------------------------- #
# Public figure functions.
# --------------------------------------------------------------------------- #
def fig_graphical_abstract(corpus: EntoTechCorpus, path: Path) -> Path:
    """Cover infographic: four headline KPIs over one evidence-to-decision chain."""
    bd = corpus.provenance_breakdown()
    tam = an.aggregate_vs_tam(corpus)
    source_counts = Counter(
        record.source_type.replace("_", " ") for record in corpus.evidence_records
    )
    official = source_counts.get("official", 0)
    peer_reviewed = source_counts.get("peer reviewed", 0)
    official_or_peer = official + peer_reviewed
    fact_records = sum(1 for record in corpus.evidence_records if record.tag == "FACT")
    estimate_records = sum(1 for record in corpus.evidence_records if record.tag == "ESTIMATE")
    latest_check = max(record.checked_date for record in corpus.evidence_records)
    frontier_count = len(corpus.frontier_sectors())
    frontier_unit = "sector" if frontier_count == 1 else "sectors"
    breach_count = len(tam.breaches)
    breach_unit = "breach" if breach_count == 1 else "breaches"
    figure_count = len(FIGURE_ENTRIES)
    source_key_count = len(corpus_source_keys(corpus))
    # Fixed document structure: the cover fronts four full-page visual abstracts.
    visual_abstract_count = 4
    n_nodes = corpus.tech_tree.number_of_nodes()
    n_edges = corpus.tech_tree.number_of_edges()
    fact_share = bd.get("FACT", 0.0) * 100
    estimate_share = bd.get("ESTIMATE", 0.0) * 100
    model_share = bd.get("MODEL", 0.0) * 100

    ink = "#18332c"
    muted = "#5d6f68"
    page = "#f4f7f2"
    header = "#143a33"
    card_edge = "#d8e2db"
    header_bottom = 0.79

    fig, ax = plt.subplots(figsize=(18, 10.125))
    fig.set_layout_engine("none")
    fig.patch.set_facecolor(page)
    fig.subplots_adjust(left=0.0, right=1.0, top=1.0, bottom=0.0)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.add_patch(Rectangle((0.0, 0.0), 1.0, 1.0, facecolor=page, edgecolor="none", zorder=0))

    # Dark header: title, framing line, and the "inside" marker.
    ax.add_patch(
        Rectangle(
            (0.0, header_bottom),
            1.0,
            1.0 - header_bottom,
            facecolor=header,
            edgecolor="none",
            zorder=1,
        )
    )
    ax.add_patch(
        Rectangle(
            (0.0, header_bottom - 0.006),
            1.0,
            0.006,
            facecolor=C_ACCENT,
            edgecolor="none",
            zorder=2,
        )
    )
    # Motif texture belongs to the dark header band; the cards stay clean.
    for motif in _cover_insect_motifs(corpus):
        if motif.y >= header_bottom:
            _draw_cover_insect(ax, motif, alpha=0.18)
    ax.text(
        0.04,
        0.970,
        "ENTOTECH  ·  COVER GRAPHICAL ABSTRACT",
        ha="left",
        va="center",
        fontsize=12,
        fontweight="bold",
        color="#8fd0b6",
        zorder=6,
    )
    ax.text(
        0.04,
        0.900,
        "EntoTech",
        ha="left",
        va="center",
        fontsize=56,
        fontweight="bold",
        color="white",
        zorder=6,
    )
    ax.text(
        0.04,
        0.820,
        "Evidence-registered insect technology diligence",
        ha="left",
        va="center",
        fontsize=21,
        color="#dceee6",
        zorder=6,
    )
    badge_x, badge_y, badge_w, badge_h = 0.735, 0.845, 0.225, 0.110
    ax.add_patch(
        FancyBboxPatch(
            (badge_x, badge_y),
            badge_w,
            badge_h,
            boxstyle="round,pad=0.008,rounding_size=0.018",
            facecolor=C_ACCENT,
            edgecolor="none",
            zorder=5,
        )
    )
    ax.text(
        badge_x + badge_w / 2,
        0.912,
        f"{visual_abstract_count} visual abstracts inside",
        ha="center",
        va="center",
        fontsize=14,
        fontweight="bold",
        color="white",
        zorder=6,
    )
    ax.text(
        badge_x + badge_w / 2,
        0.870,
        "full-page syntheses follow the cover",
        ha="center",
        va="center",
        fontsize=12,
        color="#fff1e3",
        zorder=6,
    )

    def card(
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        face: str = "white",
        edge: str = card_edge,
        accent: str | None = None,
    ) -> None:
        ax.add_patch(
            FancyBboxPatch(
                (x + 0.003, y - 0.006),
                w,
                h,
                boxstyle="round,pad=0.008,rounding_size=0.016",
                linewidth=0,
                facecolor="#dbe4dd",
                alpha=0.35,
                zorder=1,
            )
        )
        ax.add_patch(
            FancyBboxPatch(
                (x, y),
                w,
                h,
                boxstyle="round,pad=0.008,rounding_size=0.016",
                linewidth=1.3,
                edgecolor=edge,
                facecolor=face,
                zorder=2,
            )
        )
        if accent is not None:
            ax.add_patch(
                Rectangle(
                    (x + 0.014, y + h - 0.007),
                    w - 0.028,
                    0.005,
                    facecolor=accent,
                    edgecolor="none",
                    zorder=3,
                )
            )

    kpi_y, kpi_w, kpi_h, kpi_gap = 0.594, 0.218, 0.170, 0.016
    kpis = (
        (
            f"{BASE_YEAR} NET MARKET",
            _fmt_b(corpus.net_total_market_2024()),
            "net of sector overlap",
            C_NEUTRAL_DARK,
        ),
        (
            f"{HORIZON_YEAR} BASE CASE",
            _fmt_b(corpus.total_market_2035_base()),
            "uncapped CAGR projection",
            C_ESTABLISHED,
        ),
        (
            f"{HORIZON_YEAR} TAM CAP",
            _fmt_b(tam.tam_capped_total_musd),
            f"{breach_count} above TAM ceiling",
            C_NEUTRAL_GREEN,
        ),
        (
            "EVIDENCE RECORDS",
            f"{len(corpus.evidence_records)}",
            f"{fact_records} FACT · {estimate_records} ESTIMATE",
            "#7b3294",
        ),
    )
    for idx, (label, value, context, color) in enumerate(kpis):
        x = 0.04 + idx * (kpi_w + kpi_gap)
        card(x, kpi_y, kpi_w, kpi_h, accent=color)
        ax.text(
            x + 0.022,
            kpi_y + kpi_h - 0.031,
            label,
            ha="left",
            va="center",
            fontsize=13,
            fontweight="bold",
            color=color,
            zorder=4,
        )
        ax.text(
            x + 0.022,
            kpi_y + 0.088,
            value,
            ha="left",
            va="center",
            fontsize=40,
            fontweight="bold",
            color=ink,
            zorder=4,
        )
        ax.text(
            x + 0.022,
            kpi_y + 0.026,
            context,
            ha="left",
            va="center",
            fontsize=13,
            color=muted,
            zorder=4,
        )

    ax.text(
        0.04,
        0.566,
        "THE EVIDENCE-TO-DECISION CHAIN",
        ha="left",
        va="center",
        fontsize=12,
        fontweight="bold",
        color="#36534a",
    )
    ax.text(
        0.96,
        0.566,
        "one auditable path from source rows to gated review",
        ha="right",
        va="center",
        fontsize=12,
        color=muted,
    )

    def stage_card(
        x: float,
        number: str,
        label: str,
        value: str,
        details: Sequence[str],
        color: str,
        fill: str,
    ) -> None:
        y, w, h = 0.300, 0.2833, 0.245
        card(x, y, w, h, face=fill, accent=color)
        ax.text(
            x + 0.030,
            0.518,
            number,
            ha="left",
            va="center",
            fontsize=15,
            fontweight="bold",
            color=color,
            zorder=4,
        )
        ax.text(
            x + 0.078,
            0.518,
            label,
            ha="left",
            va="center",
            fontsize=15,
            fontweight="bold",
            color=ink,
            zorder=4,
        )
        ax.text(
            x + 0.030,
            0.466,
            value,
            ha="left",
            va="center",
            fontsize=28,
            fontweight="bold",
            color=ink,
            zorder=4,
        )
        ax.plot(
            [x + 0.030, x + w - 0.030],
            [0.433, 0.433],
            color=card_edge,
            linewidth=1.4,
            zorder=3,
        )
        for idx, detail in enumerate(details):
            ax.text(
                x + 0.030,
                0.401 - idx * 0.037,
                detail,
                ha="left",
                va="center",
                fontsize=14,
                color=muted,
                zorder=4,
            )

    stages = (
        (
            "01",
            "EVIDENCE",
            f"{len(corpus.evidence_records)} records",
            (
                f"{fact_records} FACT · {estimate_records} ESTIMATE",
                f"{official_or_peer} official or peer-reviewed",
                f"checked through {latest_check.isoformat()}",
            ),
            C_NEUTRAL_GREEN,
            "#f6fbf7",
        ),
        (
            "02",
            "MODELS",
            f"{len(corpus.sectors)} sectors",
            (
                f"{n_nodes} tech-tree nodes · {n_edges} links",
                f"{frontier_count} frontier {frontier_unit}",
                f"{_fmt_pct(fact_share, 1)} FACT-tagged metrics",
            ),
            C_ESTABLISHED,
            "#f4f8fc",
        ),
        (
            "03",
            "DECISIONS",
            f"{figure_count} figures",
            (
                f"{breach_count} TAM-ceiling {breach_unit} flagged",
                f"{_fmt_b(tam.tam_capped_total_musd)} TAM-capped {HORIZON_YEAR} total",
                "every mark bound to corpus data",
            ),
            "#7b3294",
            "#faf6fc",
        ),
    )
    stage_origins = (0.04, 0.3583, 0.6766)
    for x, (number, label, value, details, color, fill) in zip(stage_origins, stages, strict=True):
        stage_card(x, number, label, value, details, color, fill)
    for x0, x1 in ((0.3233, 0.3583), (0.6416, 0.6766)):
        ax.add_patch(
            FancyArrowPatch(
                (x0 + 0.003, 0.4225),
                (x1 - 0.003, 0.4225),
                arrowstyle="-|>",
                mutation_scale=30,
                linewidth=3.0,
                color="#57776b",
                zorder=3,
            )
        )

    strip_x, strip_y, strip_w, strip_h = 0.04, 0.155, 0.92, 0.108
    ax.add_patch(
        FancyBboxPatch(
            (strip_x, strip_y),
            strip_w,
            strip_h,
            boxstyle="round,pad=0.008,rounding_size=0.018",
            facecolor="#e9efe9",
            edgecolor="#d3ddd5",
            linewidth=1.2,
            zorder=2,
        )
    )
    ax.text(
        strip_x + 0.022,
        0.233,
        "PROVENANCE MIX",
        ha="left",
        va="center",
        fontsize=12,
        fontweight="bold",
        color=ink,
    )
    ax.text(
        strip_x + 0.022,
        0.194,
        "share of sector metrics",
        ha="left",
        va="center",
        fontsize=12,
        color=muted,
    )
    provenance_stats = (
        ("FACT", fact_share, C_NEUTRAL_GREEN, 0.270),
        ("ESTIMATE", estimate_share, C_ACCENT, 0.385),
        ("MODEL", model_share, "#7b3294", 0.500),
    )
    for label, share, color, cx in provenance_stats:
        ax.text(
            cx,
            0.230,
            _fmt_pct(share, 1),
            ha="center",
            va="center",
            fontsize=22,
            fontweight="bold",
            color=color,
        )
        ax.text(
            cx,
            0.191,
            label,
            ha="center",
            va="center",
            fontsize=12,
            fontweight="bold",
            color=color,
        )
    ax.plot(
        [0.575, 0.575],
        [strip_y + 0.020, strip_y + strip_h - 0.020],
        color="#c5d1c8",
        linewidth=1.2,
    )
    ax.text(
        0.660,
        0.230,
        f"{source_key_count}",
        ha="center",
        va="center",
        fontsize=22,
        fontweight="bold",
        color=ink,
    )
    ax.text(
        0.660,
        0.191,
        "source keys",
        ha="center",
        va="center",
        fontsize=12,
        color=muted,
    )
    ax.text(
        0.845,
        0.230,
        latest_check.isoformat(),
        ha="center",
        va="center",
        fontsize=17,
        fontweight="bold",
        color=ink,
    )
    ax.text(
        0.845,
        0.191,
        "latest source check",
        ha="center",
        va="center",
        fontsize=12,
        color=muted,
    )

    ax.text(
        0.04,
        0.095,
        f"{figure_count} body figures follow",
        ha="left",
        va="center",
        fontsize=12,
        fontweight="bold",
        color="#36534a",
    )
    ax.text(
        0.96,
        0.095,
        "every value generated from data/*.yaml",
        ha="right",
        va="center",
        fontsize=12,
        color=muted,
    )
    return _save(fig, path)


def _build_sector_market_bar_spec(corpus: EntoTechCorpus) -> RankedBarSpec:
    """Build the ranked-bar spec for fig 1 from the corpus summary table.

    Plotted bar values are the per-sector 2024 markets (USD millions from
    ``summary_table()``) converted to billions, ascending. Exposed separately from
    the renderer so a test can bind the plotted values to the engine output.
    """
    df = corpus.summary_table().sort_values("market_2024_musd")
    vals = df["market_2024_musd"].tolist()
    return RankedBarSpec(
        title="EntoTech Sectors by 2024 Market Size",
        labels=df["sector"].tolist(),
        values=[v / 1000 for v in vals],
        annot=[_fmt_b(v) for v in vals],
        colors=_colors(len(df)),
        xlabel="2024 market size (USD billions)",
        figsize=(12, 7),
        edgecolor=None,
        annot_fontsize=13,
        x_margin=0.14,
        title_pad=16,
    )


def fig_sector_market_bar(corpus: EntoTechCorpus, path: Path) -> Path:
    """Horizontal bar chart of 2024 market size, sorted, with value labels."""
    return _render_ranked_barh(_build_sector_market_bar_spec(corpus), path)


def fig_market_cagr_bubble(corpus: EntoTechCorpus, path: Path) -> Path:
    """Quadrant bubble: x=CAGR, y=TRL, bubble area=2024 market."""
    df = corpus.summary_table()
    mx = df["market_2024_musd"].max()

    def _area(musd: float) -> float:
        if mx <= 0:
            return 200.0
        return musd / mx * 3000 + 200

    fig, ax = _styled_ax(
        figsize=(13, 8),
        title="EntoTech Landscape: Growth vs Maturity\n(bubble area = 2024 market)",
        xlabel="CAGR (%)",
        ylabel="Technology Readiness Level (TRL)",
        margins=0.12,
    )
    ax.scatter(
        df["cagr"] * 100,
        df["trl"],
        s=df["market_2024_musd"].map(_area),
        c=_colors(len(df)),
        alpha=0.7,
        edgecolors="black",
        linewidths=1.5,
    )
    # De-collide the id labels. Each label is offset clear of its own bubble's
    # radius (large bubbles need a larger offset than the old fixed 11pt), and
    # crowded clusters (points sharing a similar x at the same TRL) are fanned
    # apart in alternating directions with a thin leader line back to the bubble.
    rows = list(df.iterrows())
    # Group by (TRL, coarse CAGR bin) to detect crowding among neighbors.
    from collections import defaultdict

    groups: dict[tuple[int, int], list[int]] = defaultdict(list)
    for k, (_idx, r) in enumerate(rows):
        groups[(int(round(r["trl"])), int(round(r["cagr"] * 100 / 4)))].append(k)
    # Directions to fan a crowded group's labels (above-left, above-right, below).
    fan = [(-1, 1), (1, -1), (0, 1), (-1, -1), (1, 1)]
    # The structural-pest and apiculture bubbles sit close enough that their
    # otherwise sensible default labels can still meet after the recalibration
    # moves the mean lines. Give those labels a deliberate vertical lane.
    manual_dirs = {"apiculture_tech": (1, -2), "structural_pest_control": (1, 2)}
    for (_idx, r), k in zip(rows, range(len(rows)), strict=True):
        area = _area(r["market_2024_musd"])
        radius_pt = (area**0.5) / 2.0  # scatter marker radius in points
        members = groups[(int(round(r["trl"])), int(round(r["cagr"] * 100 / 4)))]
        crowded = len(members) > 1
        if crowded:
            dx, dy = fan[members.index(k) % len(fan)]
        else:
            dx, dy = 0, 1
        if r["id"] in manual_dirs:
            dx, dy = manual_dirs[r["id"]]
        pad = radius_pt + 8
        xoff, yoff = dx * pad, dy * pad
        ax.annotate(
            _humanize(r["id"]),
            (r["cagr"] * 100, r["trl"]),
            textcoords="offset points",
            xytext=(xoff, yoff),
            fontsize=9,
            fontweight="bold",
            ha="left" if dx > 0 else ("right" if dx < 0 else "center"),
            va="bottom" if dy >= 0 else "top",
            bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.7, "pad": 0.8},
            arrowprops=({"arrowstyle": "-", "color": "#888888", "lw": 0.8} if crowded else None),
        )
    mean_cagr = df["cagr"].mean() * 100
    mean_trl = df["trl"].mean()
    ax.axvline(mean_cagr, color="grey", ls="--", lw=1)
    ax.axhline(mean_trl, color="grey", ls="--", lw=1)
    _halo = {"facecolor": "white", "edgecolor": "none", "alpha": 0.75, "pad": 0.5}
    ax.text(
        mean_cagr, 9.8, "mean CAGR", color="#666666", fontsize=9, ha="center", va="top", bbox=_halo
    )
    ax.text(
        df["cagr"].min() * 100,
        mean_trl,
        "mean TRL",
        color="#666666",
        fontsize=9,
        ha="left",
        va="bottom",
        bbox=_halo,
    )
    ax.set_ylim(0, 10)
    _add_bubble_size_legend(ax, mx, _area, loc="lower center", bbox_to_anchor=(0.66, 0.03))
    return _save(fig, path)


def fig_tech_tree(corpus: EntoTechCorpus, path: Path) -> Path:
    """Layered DAG of capabilities: depth-positioned, TRL-colored, frontier-ringed.

    Frontier capabilities (TRL <= 3) get a thick red dashed ring so the speculative
    edge of the landscape reads at a glance.
    """
    import matplotlib.patches as mpatches
    from matplotlib.lines import Line2D

    g = corpus.tech_tree
    depth = tt.node_depth(g)
    by_depth: dict[int, list[str]] = {}
    for node, d in depth.items():
        by_depth.setdefault(d, []).append(node)
    # Generous gaps so each node has room for a readable label placed BELOW its
    # marker (the old 3.0/1.6 layout packed tiny wrapped labels inside the nodes).
    pos, x_gap, y_gap = {}, 4.2, 2.8
    for d, ns in by_depth.items():
        for i, node in enumerate(sorted(ns)):
            pos[node] = (d * x_gap, (i - (len(ns) - 1) / 2) * y_gap)

    node_list = list(g.nodes)
    trls = np.array([g.nodes[n]["trl"] for n in node_list])
    is_frontier = [g.nodes[n]["trl"] <= 3 for n in node_list]
    edge_colors = [C_FRONTIER if f else "black" for f in is_frontier]
    edge_widths = [3.6 if f else 1.6 for f in is_frontier]
    node_size = 5200

    # Wider canvas; vertical extent scales with the tallest layer so the layered
    # DAG stays readable as the tree grows.
    max_layer = max(len(ns) for ns in by_depth.values())
    fig, ax = plt.subplots(figsize=(26, max(15, max_layer * y_gap * 1.05)))
    # Shade depth bands + depth headers above the tallest column.
    max_d = max(by_depth)
    header_y = (max_layer - 1) / 2 * y_gap + y_gap
    for d in range(max_d + 1):
        if d % 2 == 0:
            ax.axvspan(d * x_gap - x_gap / 2, d * x_gap + x_gap / 2, color="#f5f5f5", zorder=0)
        ax.text(
            d * x_gap,
            header_y,
            f"depth {d}",
            ha="center",
            fontsize=14,
            fontweight="bold",
            color="#888888",
        )

    nx.draw_networkx_edges(
        g,
        pos,
        ax=ax,
        edge_color="#8f8f8f",
        arrows=True,
        arrowsize=16,
        width=1.3,
        node_size=node_size,
        connectionstyle="arc3,rad=0.04",
    )
    drawn = nx.draw_networkx_nodes(
        g,
        pos,
        ax=ax,
        nodelist=node_list,
        node_color=trls,
        cmap="viridis",
        node_size=node_size,
        edgecolors=edge_colors,
        linewidths=edge_widths,
        vmin=1,
        vmax=9,
    )
    # Readable labels placed just BELOW each node marker (outside it), with a
    # white halo bbox so they stay legible over edges/shading. Long ids wrap on
    # word/underscore boundaries to at most ~16 chars per line.
    import textwrap

    label_offset = y_gap * 0.42
    for n in g.nodes:
        x, y = pos[n]
        wrapped = "\n".join(textwrap.wrap(_humanize(n), width=16, break_long_words=False)) or n
        ax.text(
            x,
            y - label_offset,
            wrapped,
            ha="center",
            va="top",
            fontsize=12,
            fontweight="bold",
            color="#111111",
            bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.78, "pad": 1.2},
            zorder=5,
        )
    cbar = fig.colorbar(drawn, ax=ax, shrink=0.5, pad=0.015, aspect=30)
    cbar.set_label("TRL (1 = research → 9 = mature)", fontweight="bold", labelpad=10)
    cbar.ax.tick_params(labelsize=11)
    legend = [
        Line2D(
            [0],
            [0],
            marker="o",
            color="w",
            markerfacecolor="#5ec962",
            markeredgecolor="black",
            markeredgewidth=1.5,
            markersize=16,
            label="established",
        ),
        Line2D(
            [0],
            [0],
            marker="o",
            color="w",
            markerfacecolor="#3b528b",
            markeredgecolor=C_FRONTIER,
            markeredgewidth=3.2,
            markersize=16,
            label="FRONTIER (TRL ≤ 3)",
        ),
        mpatches.Patch(color="#bbbbbb", label="prerequisite → dependent"),
    ]
    ax.legend(handles=legend, loc="lower right", fontsize=13, framealpha=0.95)
    ax.set_title(
        "EntoTech Tech Tree — Capability Dependency DAG\n"
        "left = foundational · right = product · color = TRL · red ring = frontier"
    )
    ax.axis("off")
    # Extra bottom headroom so the below-marker labels on the lowest row are not
    # clipped under savefig(bbox_inches="tight").
    ax.margins(x=0.04, y=0.10)
    return _save(fig, path)


def _build_frontier_landscape_spec(corpus: EntoTechCorpus) -> RankedBarSpec:
    """Build the ranked-bar spec for fig 8 (markets split by maturity class).

    Plotted values are the same ascending per-sector 2024 markets (in billions) as
    fig 1; bar colors encode frontier vs established. Exposed for value-binding.
    """
    df = corpus.summary_table().sort_values("market_2024_musd")
    frontier_ids = {s.id for s in corpus.frontier_sectors()}
    vals = df["market_2024_musd"].tolist()
    annot = [f"{_fmt_b(v, 2)} · TRL{trl}" for v, trl in zip(vals, df["trl"], strict=True)]
    return RankedBarSpec(
        title="EntoTech: Established vs Frontier Sectors",
        labels=df["sector"].tolist(),
        values=[v / 1000 for v in vals],
        annot=annot,
        colors=_frontier_colors(df["id"].tolist(), frontier_ids),
        xlabel="2024 market size (USD billions)",
        x_margin=0.20,
        legend=[
            (C_ESTABLISHED, "established"),
            (C_FRONTIER, "frontier sector (flagged or TRL ≤ 4)"),
        ],
    )


def fig_frontier_landscape(corpus: EntoTechCorpus, path: Path) -> Path:
    """Established vs frontier sectors: market (bar) split by maturity class."""
    return _render_ranked_barh(_build_frontier_landscape_spec(corpus), path)


def fig_trl_readiness(corpus: EntoTechCorpus, path: Path) -> Path:
    """Histogram of capability TRLs with the frontier band shaded."""
    g = corpus.tech_tree
    trls = [g.nodes[n]["trl"] for n in g.nodes]
    fig, ax = _styled_ax(
        figsize=(12, 6.5),
        title="Tech-Tree Capability Readiness Distribution",
        xlabel="Technology Readiness Level (TRL)",
        ylabel="Number of capabilities",
    )
    ax.axvspan(0.5, 3.5, color="#fde0dd", label="frontier band (TRL ≤ 3)")
    ax.hist(trls, bins=range(1, 11), color="#238b45", edgecolor="white", align="left", rwidth=0.85)
    ax.set_xticks(range(1, 10))
    ax.legend(fontsize=12)
    return _save(fig, path)


def fig_market_composition(corpus: EntoTechCorpus, path: Path) -> Path:
    df = corpus.summary_table().sort_values("market_2024_musd", ascending=False)
    frontier_ids = {s.id for s in corpus.frontier_sectors()}
    total = df["market_2024_musd"].sum()
    shares = (df["market_2024_musd"] / total * 100).tolist() if total > 0 else [0.0] * len(df)
    cumulative = np.cumsum(shares)
    labels = [
        "\n".join(textwrap.wrap(label, width=15, break_long_words=False, break_on_hyphens=False))
        for label in df["sector"].tolist()
    ]
    colors = _frontier_colors(df["id"].tolist(), frontier_ids, established="#4393c3")
    fig, ax = _styled_ax(
        figsize=(17, 9),
        title="Market Composition Pareto — 2024 Share and Cumulative Concentration",
        ylabel="Share of gross 2024 market (%)",
        margins=(0.02, 0.08),
    )
    x = np.arange(len(labels))
    bars = ax.bar(x, shares, color=colors, edgecolor="black", linewidth=1.2, label="sector share")
    for bar, share, market in zip(bars, shares, df["market_2024_musd"], strict=True):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.8,
            f"{share:.0f}%\n{_fmt_b(market)}",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
        )
    ax.plot(
        x,
        cumulative,
        color="#111111",
        lw=2.8,
        marker="o",
        label="cumulative share",
    )
    ax.axhline(80, color="#666666", ls="--", lw=1.4)
    ax.text(
        len(labels) - 1,
        80,
        " 80% concentration line",
        ha="right",
        va="bottom",
        fontsize=10,
        fontweight="bold",
        color="#444444",
    )
    for idx in (0, 2, 4, len(labels) - 1):
        ax.text(
            idx,
            cumulative[idx] + 2.4,
            f"{cumulative[idx]:.0f}%",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
            color="#111111",
        )
    ax.set_ylim(0, 105)
    ax.set_xticks(x, labels, fontsize=9)
    ax.set_xlabel("Sectors sorted by 2024 market share")
    _category_legend(
        ax,
        [
            ("#4393c3", "established sector share"),
            (C_FRONTIER, "frontier sector share"),
            ("#111111", "cumulative share"),
        ],
        loc="upper left",
        fontsize=10,
    )
    return _save(fig, path)


def fig_fermi_tornado(corpus: EntoTechCorpus, model_id: str, path: Path) -> Path:
    """Tornado chart of factor sensitivity for a Fermi model."""
    model = corpus.fermi_models[model_id]
    ranking = model.sensitivity()
    ids = [_humanize(r[0]) for r in ranking][::-1]
    swings = [r[1] for r in ranking][::-1]
    fig, ax = _styled_ax(
        figsize=(12, 6),
        title=f"Fermi Sensitivity (Tornado)\n{model.name}",
        xlabel=f"Output swing ({_clean_unit(model.unit)})",
        margins=0.15,
    )
    ax.barh(ids, swings, color=C_ACCENT, edgecolor="black")
    for i, v in enumerate(swings):
        ax.text(v, i, f"  {v:,.0f}", va="center", fontweight="bold", fontsize=11)
    return _save(fig, path)


def _build_fermi_distribution_spec(corpus: EntoTechCorpus, model_id: str) -> MCDistributionSpec:
    """Build the MC-distribution spec for figs 5/11 from a Fermi model.

    Plotted samples and P10/P50/P90 markers are the configured seeded Monte Carlo
    output converted to billions. Exposed so a test can bind the markers
    to the engine percentiles, catching a unit slip or a swapped percentile.
    """
    model = corpus.fermi_models[model_id]
    res = model.monte_carlo(seed=SIMULATION_DEFAULT_SEED)
    return MCDistributionSpec(
        title=f"Fermi Distribution (seeded, reproducible)\n{model.name}",
        samples_b=res.samples / 1000,
        xlabel="Estimate (USD billions)",
        p10_b=res.p10 / 1000,
        p50_b=res.p50 / 1000,
        p90_b=res.p90 / 1000,
        color="#1b9e77",
    )


def fig_fermi_distribution(corpus: EntoTechCorpus, model_id: str, path: Path) -> Path:
    """Monte-Carlo distribution with P10/P50/P90 markers."""
    return _render_mc_distribution(_build_fermi_distribution_spec(corpus, model_id), path)


def _build_projection_fan_spec(corpus: EntoTechCorpus, sector_id: str) -> ScenarioFanSpec:
    """Build the scenario-fan spec for fig 6 (one sector's bear/base/bull fan).

    The bear/base/bull series are the engine ``scenario_band_for`` trajectories (in
    USD millions, as this per-sector fan plots millions); years are shifted to
    absolute calendar years. Exposed so a test can bind the plotted base path to the
    engine band, catching a swapped/mis-scaled series.
    """
    s = corpus.sector_by_id(sector_id)
    band = corpus.scenario_band_for(sector_id)
    years = [BASE_YEAR + y for y in band.years]
    _tam = corpus.projection_params[sector_id].funnel.tam
    return ScenarioFanSpec(
        title=(
            f"Market Projection — {s.name}\n"
            f"(CAGR {s.cagr * 100:.0f}% base; scenarios scale the rate)"
        ),
        years=years,
        bear_b=list(band.bear),
        base_b=list(band.base),
        bull_b=list(band.bull),
        ylabel="Market size (USD millions)",
        figsize=(12, 7),
        label_base_only=True,
        ceiling=_tam,
        ceiling_label=f"TAM ceiling (${_tam / 1000:.0f}B)",
    )


def fig_projection_fan(corpus: EntoTechCorpus, sector_id: str, path: Path) -> Path:
    """Bear/base/bull fan chart for one sector to the horizon year."""
    return _render_scenario_fan(_build_projection_fan_spec(corpus, sector_id), path)


def fig_tam_sam_som(corpus: EntoTechCorpus, sector_id: str, path: Path) -> Path:
    """Concentric funnel for TAM/SAM/SOM of one sector."""
    s = corpus.sector_by_id(sector_id)
    params = corpus.projection_params[sector_id]
    f = params.funnel
    fig, ax = plt.subplots(figsize=(10, 6.5))
    levels = [("TAM", f.tam, "#1f78b4"), ("SAM", f.sam, "#33a02c"), ("SOM", f.som, "#e31a1c")]
    max_w = f.tam
    # Stack the tiers across most of the vertical space (less empty whitespace
    # below the funnel than the old 0.75→0.25 layout).
    band_h, gap, top = 0.24, 0.04, 0.92
    for i, (label, val, color) in enumerate(levels):
        w = val / max_w if max_w else 0.0
        y0 = top - (i + 1) * band_h - i * gap
        cy = y0 + band_h / 2
        ax.add_patch(plt.Rectangle((0.5 - w / 2, y0), w, band_h, color=color, alpha=0.85))
        text = f"{label}: {_fmt_b(val)}"
        if w < 0.30:
            # Narrow tier: label OUTSIDE the rectangle with a short leader line.
            # Clamp the label x so the text (drawn right-aligned) stays inside the
            # frame rather than spilling past x=1.0 (clipped).
            x_edge = 0.5 + w / 2
            label_x = min(x_edge + 0.04, 0.97)
            ax.annotate(
                text,
                xy=(x_edge, cy),
                xytext=(label_x, cy),
                ha="right",
                va="center",
                color=color,
                fontweight="bold",
                fontsize=15,
                arrowprops={"arrowstyle": "-", "color": color, "lw": 1.5},
            )
        else:
            ax.text(
                0.5,
                cy,
                text,
                ha="center",
                va="center",
                color="white",
                fontweight="bold",
                fontsize=16,
            )
        # Capture share of each tier against the TAM, placed just left of the
        # rectangle (inside the frame) so the funnel also reads quantitatively.
        share = (val / max_w * 100) if max_w else 0.0
        ax.text(
            0.5 - w / 2 - 0.02,
            cy,
            f"{share:.0f}% of TAM",
            ha="right",
            va="center",
            color=color,
            fontweight="bold",
            fontsize=11,
        )
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title(f"TAM / SAM / SOM — {s.name}", pad=10)
    return _save(fig, path)


def _build_leverage_spec(corpus: EntoTechCorpus) -> RankedBarSpec:
    """Build the ranked-bar spec for fig 12 (capability leverage).

    Plotted values are ``sectors_unlocked`` for the top-12 leverage capabilities,
    reversed for bottom-up barh. Exposed so a test can bind the bars to
    ``tech_tree.leverage_scores`` rather than to a re-rendered image.
    """
    rows = tt.leverage_scores(corpus.tech_tree)[:12][::-1]
    return RankedBarSpec(
        title="Tech-Tree Capability Leverage\n(highest-leverage capabilities to advance first)",
        labels=[_humanize(r["capability"]) for r in rows],
        values=[r["sectors_unlocked"] for r in rows],
        annot=[
            f"{r['sectors_unlocked']} "
            f"{'sector' if r['sectors_unlocked'] == 1 else 'sectors'} "
            f"· btw {r['betweenness']:.3f}"
            for r in rows
        ],
        colors=C_ESTABLISHED,
        xlabel="Sectors unlocked (transitive reach)",
        annot_fontsize=10,
        x_margin=0.22,
        title_pad=12,
    )


def fig_leverage(corpus: EntoTechCorpus, path: Path) -> Path:
    """Tech-Tree capabilities ranked by leverage (sectors unlocked + betweenness)."""
    return _render_ranked_barh(_build_leverage_spec(corpus), path)


def fig_risk_return(corpus: EntoTechCorpus, path: Path) -> Path:
    """Risk/return scatter: x=risk, y=CAGR, bubble=market, red=frontier."""
    rr = an.sector_risk_return(corpus)
    frontier_ids = {s.id for s in corpus.frontier_sectors()}
    mx = max(x.market_2024_musd for x in rr)

    def _area(musd: float) -> float:
        if mx <= 0:
            return 200.0
        return musd / mx * 3000 + 200

    fig, ax = _styled_ax(
        figsize=(13, 9),
        title="EntoTech Risk / Return\n(bubble = 2024 market; red = frontier)",
        xlabel="Composite risk (0 = mature/sourced → 1 = frontier/speculative)",
        ylabel="Return (CAGR %)",
        margins=0.12,
    )
    # Revert to a measure-first label placement that prevents overlap: after
    # drawing every bubble, measure each label's bounding box in display space
    # and nudge any colliding label vertically until no two overlap. Crowded
    # mid-risk labels also draw a thin leader line back to their bubble.
    label_offsets = {
        "sericulture_biomaterials": (44, 14),
        "vector_control_tech": (-44, 8),
        "insect_biomaterials": (-44, -12),
        "apiculture_tech": (44, -16),
        "farming_infrastructure": (44, 12),
        "insect_pharma": (-44, 0),
        "structural_pest_control": (44, 20),
    }
    crowded = {
        "sericulture_biomaterials",
        "vector_control_tech",
        "insect_biomaterials",
        "apiculture_tech",
        "farming_infrastructure",
        "insect_pharma",
        "structural_pest_control",
    }
    annotations: list[tuple[Annotation, float, float, str, str, float]] = []
    for x in rr:
        color = C_FRONTIER if x.sector_id in frontier_ids else C_ESTABLISHED
        ax.scatter(
            x.risk,
            x.return_cagr * 100,
            s=_area(x.market_2024_musd),
            color=color,
            alpha=0.65,
            edgecolors="black",
            linewidths=1.5,
        )
        dx, dy = label_offsets.get(x.sector_id, (0, 9))
        is_crowded = x.sector_id in crowded
        ann = ax.annotate(
            _humanize(x.sector_id),
            (x.risk, x.return_cagr * 100),
            textcoords="offset points",
            xytext=(dx, dy),
            fontsize=8.5,
            fontweight="bold",
            ha="left" if dx > 0 else ("right" if dx < 0 else "center"),
            va="bottom" if dy >= 0 else "top",
            bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.75, "pad": 0.8},
            arrowprops=({"arrowstyle": "-", "color": "#888888", "lw": 0.8} if is_crowded else None),
        )
        annotations.append((ann, x.risk, x.return_cagr * 100, x.sector_id, color, dx))
    # Measure-first de-collision: after every label is drawn, measure each label's
    # display bounding box and nudge any pair that still overlaps vertically apart
    # (labels riding the same x side rarely collide horizontally once fanned). This
    # keeps the figure provably overlap-free rather than tuned by hand.
    fig.canvas.draw()
    renderer = cast(Any, fig.canvas).get_renderer()
    boxes = [(ann, ann.get_window_extent(renderer=renderer)) for ann, *_ in annotations]
    for _ in range(40):
        moved = False
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                a, ba = boxes[i]
                b, bb = boxes[j]
                ix = max(0.0, min(ba.x1, bb.x1) - max(ba.x0, bb.x0))
                iy = max(0.0, min(ba.y1, bb.y1) - max(ba.y0, bb.y0))
                if ix > 0 and iy > 0:
                    shift = (iy + 1.0) if ba.y0 < bb.y0 else -(iy + 1.0)
                    a.xyann = (a.xyann[0], a.xyann[1] + shift)
                    moved = True
            if moved:
                break
        if not moved:
            break
        fig.canvas.draw()
        renderer = cast(Any, fig.canvas).get_renderer()
        boxes = [(ann, ann.get_window_extent(renderer=renderer)) for ann, *_ in annotations]
    # Category legend lower-right (high-risk/low-return corner is sparse) so it
    # does not occlude the insect_feed point in the high-CAGR upper-left region.
    cat_legend = _category_legend(
        ax, [(C_ESTABLISHED, "established"), (C_FRONTIER, "frontier")], loc="lower right"
    )
    ax.add_artist(cat_legend)
    # Size key in the empty high-risk/high-return upper-center band (no points
    # there) so it occludes none of the sector bubbles.
    _add_bubble_size_legend(ax, mx, _area, loc="center left", bbox_to_anchor=(0.02, 0.55))
    return _save(fig, path)


def _build_aggregate_mc_spec(corpus: EntoTechCorpus) -> MCDistributionSpec:
    """Build the MC-distribution spec for fig 14 (corpus-level 2035 aggregate).

    Plotted samples/percentiles use the configured aggregate Monte Carlo convention
    in billions; the overlaid point is ``total_market_2035_base()`` in billions.
    Exposed so a test binds both the band and the deterministic point to the engine.
    """
    res = an.aggregate_projection_mc(corpus, seed=SIMULATION_DEFAULT_SEED)
    point = corpus.total_market_2035_base()
    return MCDistributionSpec(
        title=(
            "Corpus-Level 2035 Projection — Aggregate Uncertainty\n"
            "(each draw samples every sector's CAGR)"
        ),
        samples_b=res.samples / 1000,
        xlabel="Aggregate EntoTech market, 2035 (USD billions)",
        p10_b=res.p10 / 1000,
        p50_b=res.p50 / 1000,
        p90_b=res.p90 / 1000,
        bins=70,
        color=C_BASE,
        figsize=(13, 7),
        p_decimals=0,
        point_b=point / 1000,
        point_label="point",
    )


def fig_aggregate_mc(corpus: EntoTechCorpus, path: Path) -> Path:
    """Corpus-level 2035 market Monte-Carlo distribution with point + percentiles."""
    return _render_mc_distribution(_build_aggregate_mc_spec(corpus), path)


def fig_mc_convergence(corpus: EntoTechCorpus, path: Path) -> Path:
    """Show aggregate Monte Carlo quantile stability and finite-draw MC error."""
    result = an.aggregate_projection_mc(corpus, seed=SIMULATION_DEFAULT_SEED)
    diagnostics = an.aggregate_projection_mc_diagnostics(result)
    cumulative_n = np.linspace(
        result.samples.size // diagnostics.batch_count,
        result.samples.size,
        diagnostics.batch_count,
        dtype=int,
    )
    running = np.asarray(
        [
            np.percentile(
                result.samples[:n],
                [10, 50, 90],
                method=cast(Any, SIMULATION_QUANTILE_METHOD),
            )
            for n in cumulative_n
        ]
    )
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7), gridspec_kw={"width_ratios": [1.4, 1]})
    x = cumulative_n
    for col, label, color in zip(
        range(running.shape[1]), ("P10", "P50", "P90"), (C_FRONTIER, "#222222", C_BULL), strict=True
    ):
        ax1.plot(x, running[:, col] / 1000, marker="o", lw=2.5, color=color, label=label)
    ax1.set_title("Quantile stability as draws accumulate", pad=14)
    ax1.set_xlabel("Cumulative iid draws")
    ax1.set_ylabel("Aggregate 2035 market (USD billions)")
    ax1.set_xticks(x, [f"{value:,}" for value in x])
    ax1.legend(fontsize=11, loc="best")
    ax1.grid(axis="y", alpha=0.25)

    batch_x = np.arange(1, diagnostics.batch_count + 1)
    ax2.scatter(batch_x, np.asarray(diagnostics.batch_means) / 1000, color=C_ACCENT, s=90, zorder=3)
    ax2.axhline(diagnostics.mean / 1000, color="#222222", lw=2, label="pooled mean")
    ax2.axhspan(
        diagnostics.interval_low / 1000,
        diagnostics.interval_high / 1000,
        color=C_BASE,
        alpha=0.18,
        label=f"{diagnostics.confidence_level:.0%} MC-error interval",
    )
    ax2.set_title("Split-batch mean check", pad=14)
    ax2.set_xlabel("Diagnostic batch")
    ax2.set_ylabel("Mean (USD billions)")
    ax2.set_xticks(batch_x)
    ax2.grid(axis="y", alpha=0.25)
    ax2.legend(fontsize=10, loc="best")
    ax2.text(
        0.03,
        0.03,
        f"n = {diagnostics.n:,}\n"
        f"quantile method = {diagnostics.quantile_method}\n"
        f"relative MCSE = {diagnostics.relative_mcse:.2%}\n"
        f"max quantile spread = {diagnostics.max_relative_quantile_spread:.2%}\n"
        f"precision gate: {'PASS' if diagnostics.converged else 'REVIEW'}",
        transform=ax2.transAxes,
        fontsize=10,
        va="bottom",
        bbox={"facecolor": "white", "edgecolor": "#999999", "alpha": 0.9},
    )
    fig.suptitle(
        "Monte Carlo Precision Audit — Aggregate 2035 Projection\n"
        "simulation error is separate from model uncertainty",
        fontsize=18,
        fontweight="bold",
    )
    return _save(fig, path)


def fig_evidence_quality(corpus: EntoTechCorpus, path: Path) -> Path:
    """Render the evidence freshness/source-quality diligence audit.

    ``as_of`` is pinned to the reproducible methodology snapshot (``EVIDENCE_AS_OF``)
    rather than ``date.today()`` so the figure's stale-record annotations — and thus
    its pixels — are byte-stable across days, matching the dated manuscript bundle.
    """
    rows = an.evidence_quality_audit(corpus, as_of=EVIDENCE_AS_OF)
    labels = [row.name for row in rows]
    scores = [row.quality_score for row in rows]
    fig, ax = _styled_ax(
        figsize=(15, 10),
        title=(
            "Evidence Quality and Freshness Audit\n"
            "(normalized source strength × confidence; review signal, not truth)"
        ),
        xlabel="Configured evidence-quality score (0–1)",
        margins=(0.2, 0.08),
    )
    bars = ax.barh(labels, scores, color=C_NEUTRAL_GREEN, edgecolor="black")
    for bar, row in zip(bars, rows, strict=True):
        ax.text(
            bar.get_width() + 0.01,
            bar.get_y() + bar.get_height() / 2,
            (
                f"{row.quality_score:.2f}  ·  stale {row.stale_record_count}  · "
                f"gates {row.gate_topic_count}"
            ),
            va="center",
            fontsize=9.5,
            fontweight="bold",
        )
    ax.set_xlim(0, 1.28)
    ax.invert_yaxis()
    ax.text(
        0.01,
        -0.11,
        "Annotations: stale records beyond the configured freshness window · gate topics "
        "cover regulation, safety, vector control, and structural pest control.",
        transform=ax.transAxes,
        fontsize=9.5,
        style="italic",
        color=C_NEUTRAL_DARK,
    )
    return _save(fig, path)


def fig_cagr_vs_logistic(corpus: EntoTechCorpus, sector_id: str, path: Path) -> Path:
    """CAGR (unbounded) vs logistic (saturating) projection for one sector."""
    cmp = an.cagr_vs_logistic(corpus, sector_id)
    s = corpus.sector_by_id(sector_id)
    fig, ax = _styled_ax(
        figsize=(13, 7),
        title=f"Projection Models — {s.name}\nCAGR vs logistic adoption (bracket the range)",
        xlabel="Year",
        ylabel="Market size (USD billions)",
    )
    ax.plot(
        cmp.years,
        [v / 1000 for v in cmp.cagr],
        color=C_ACCENT,
        lw=3,
        marker="o",
        label=f"CAGR {s.cagr * 100:.0f}% (unbounded)",
    )
    ax.plot(
        cmp.years,
        [v / 1000 for v in cmp.logistic],
        color=C_BULL,
        lw=3,
        marker="s",
        label="logistic (saturating)",
    )
    ax.fill_between(
        cmp.years,
        [v / 1000 for v in cmp.logistic],
        [v / 1000 for v in cmp.cagr],
        color="#cccccc",
        alpha=0.4,
        label="model divergence",
    )
    ax.legend(fontsize=12)
    return _save(fig, path)


def fig_sector_risk_heatmap(corpus: EntoTechCorpus, path: Path) -> Path:
    """Heatmap of sector × {return, maturity-risk, confidence-risk, composite risk}."""
    rr = sorted(an.sector_risk_return(corpus), key=lambda x: x.risk)
    labels = [_humanize(x.sector_id) for x in rr]
    n = len(rr)
    return_data = np.array([[x.return_cagr] for x in rr])
    risk_cols = ["maturity risk", "confidence risk", "composite risk"]
    risk_data = np.array([[x.maturity_risk, x.confidence_risk, x.risk] for x in rr])

    # Two heatmaps side-by-side. The return column gets its OWN colormap where
    # green = HIGH = good (RdYlGn), so a high CAGR no longer mis-reads as red/bad
    # under the risk columns' RdYlGn_r (where green = LOW = good).
    fig, (axr, axk) = plt.subplots(
        1, 2, figsize=(15, 10), gridspec_kw={"width_ratios": [1, 3], "wspace": 0.08}
    )
    # Disable autolayout here so the explicit margins (room for the sector labels
    # and the left-hand return colorbar) are honored rather than recompressed.
    fig.set_layout_engine("none")
    fig.subplots_adjust(left=0.22, right=0.9, top=0.9, bottom=0.16)

    # Scale the return column to its OWN data range (CAGRs span ~0.08–0.28). On a
    # fixed 0→1 RdYlGn scale every sector would land in the red/orange third (green
    # unreachable), contradicting the "green = better" legend. Min-max scaling makes
    # the best-CAGR sector green and the worst red, as the legend promises.
    r_lo, r_hi = float(return_data.min()), float(return_data.max())
    im_r = axr.imshow(return_data, cmap="RdYlGn", aspect="auto", vmin=r_lo, vmax=r_hi)
    axr.set_xticks([0], ["return (CAGR)"], fontsize=12, fontweight="bold")
    # Only the LEFT panel carries the sector y-labels (shared row order).
    axr.set_yticks(range(n), labels, fontsize=10)
    for i in range(n):
        axr.text(
            0,
            i,
            f"{return_data[i, 0]:.2f}",
            ha="center",
            va="center",
            fontsize=9,
            fontweight="bold",
            color="black",
        )
    # Return colorbar UNDER its panel (horizontal) so it doesn't crowd the
    # sector y-labels on the left or the gap between panels.
    return_cbar = fig.colorbar(
        im_r,
        ax=axr,
        location="bottom",
        shrink=0.85,
        pad=0.06,
    )
    return_cbar.set_label(
        f"return CAGR {r_lo:.2f}→{r_hi:.2f} (min-max; green = higher = better)",
        fontsize=11,
        fontweight="bold",
    )
    return_cbar.ax.tick_params(labelsize=10)

    im_k = axk.imshow(risk_data, cmap="RdYlGn_r", aspect="auto", vmin=0, vmax=1)
    axk.set_xticks(range(len(risk_cols)), risk_cols, fontsize=12, fontweight="bold")
    axk.set_yticks(range(n), [])  # row labels live on the left panel
    for i in range(n):
        for j in range(len(risk_cols)):
            axk.text(
                j,
                i,
                f"{risk_data[i, j]:.2f}",
                ha="center",
                va="center",
                fontsize=9,
                fontweight="bold",
                color="black",
            )
    risk_cbar = fig.colorbar(im_k, ax=axk, shrink=0.55, pad=0.04)
    risk_cbar.set_label("risk: 0 → 1 (green = lower = better)", fontsize=12, fontweight="bold")
    risk_cbar.ax.tick_params(labelsize=10)

    fig.suptitle(
        "Sector Risk / Return Heatmap (sorted by composite risk)\n"
        "return scaled so green = better in BOTH panels",
        fontsize=18,
        fontweight="bold",
    )
    return _save(fig, path)


def fig_fermi_correlation_bands(corpus: EntoTechCorpus, model_id: str, path: Path) -> Path:
    """Independent vs comonotonic Fermi bands as dependence stress scenarios."""
    model = corpus.fermi_models[model_id]
    ind = model.monte_carlo(seed=SIMULATION_DEFAULT_SEED)
    com = model.monte_carlo_comonotonic(seed=SIMULATION_DEFAULT_SEED)
    fig, ax = _styled_ax(
        figsize=(13, 6.5),
        title=(
            "Fermi Dependence Stress Scenarios — Independence vs Comonotonicity\n"
            "not a universal P10–P90 bound (green ◆ = P50)"
        ),
        xlabel=f"Estimate ({_clean_unit(model.unit)})",
        margins=(0.1, 0.3),
    )
    labels = ["independent\n(factors uncorrelated)", "comonotonic\n(perfectly correlated)"]
    p10s = [ind.p10, com.p10]
    p50s = [ind.p50, com.p50]
    p90s = [ind.p90, com.p90]
    ypos = [0, 1]
    for y, lo, mid, hi in zip(ypos, p10s, p50s, p90s, strict=True):
        ax.plot([lo, hi], [y, y], color="#333333", lw=3)
        ax.scatter([lo, hi], [y, y], color=C_FRONTIER, s=120, zorder=3)
        ax.scatter([mid], [y], color=C_BULL, s=200, zorder=4, marker="D")
        ax.text(hi, y + 0.08, f"P90 {_fmt_m(hi)}", fontsize=10, fontweight="bold")
        ax.text(lo, y + 0.08, f"P10 {_fmt_m(lo)}", fontsize=10, fontweight="bold", ha="right")
    ax.set_yticks(ypos, labels, fontsize=12, fontweight="bold")
    return _save(fig, path)


def fig_provenance(corpus: EntoTechCorpus, path: Path) -> Path:
    """Provenance dashboard: corpus FACT/ESTIMATE/MODEL share + per-sector confidence.

    Makes the scholarship-grounding posture legible: the left panel shows what
    fraction of corpus metrics are sourced FACTs vs ESTIMATE priors vs MODEL
    derivations; the right panel shows each sector's metric-confidence mix
    (high → speculative), so a reader sees instantly where the evidence is firm.
    """
    bd = corpus.provenance_breakdown()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 9), gridspec_kw={"width_ratios": [1, 1.4]})

    # Panel A: tag share.
    tags = ["FACT", "ESTIMATE", "MODEL"]
    shares = [bd.get(t, 0.0) * 100 for t in tags]
    tag_colors = {"FACT": "#1a9850", "ESTIMATE": "#fee08b", "MODEL": "#4393c3"}
    bars = ax1.bar(tags, shares, color=[tag_colors[t] for t in tags], edgecolor="black")
    for bar, pct in zip(bars, shares, strict=True):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1,
            _fmt_pct(pct, 1),
            ha="center",
            fontweight="bold",
            fontsize=15,
        )
    ax1.set_ylabel("Share of corpus metrics (%)")
    ax1.set_ylim(0, max(shares) * 1.2 + 5)
    ax1.set_title("Provenance Breakdown\n(FACT = sourced · ESTIMATE = prior · MODEL = derived)")

    # Panel B: per-sector confidence mix (stacked bar).
    tiers = ["high", "medium", "low", "speculative"]
    sectors = sorted(corpus.sectors, key=lambda s: s.market_size_2024)
    names = [s.name for s in sectors]
    counts: dict[str, list[int]] = {t: [] for t in tiers}
    for sector in sectors:
        per = {t: 0 for t in tiers}
        for m in sector.all_metrics():
            # KeyError (not silent drop) if an unexpected confidence tier appears.
            per[m.provenance.confidence] += 1
        for t in tiers:
            counts[t].append(per[t])
    left = np.zeros(len(sectors))
    for t in tiers:
        vals = np.array(counts[t])
        bars = ax2.barh(
            names, vals, left=left, color=_CONFIDENCE_COLORS[t], edgecolor="white", label=t
        )
        # Count label on each non-trivial segment.
        for bar, v, x0 in zip(bars, vals, left, strict=True):
            if v > 0:
                ax2.text(
                    x0 + v / 2,
                    bar.get_y() + bar.get_height() / 2,
                    str(int(v)),
                    ha="center",
                    va="center",
                    fontsize=8,
                    fontweight="bold",
                    color="#222222",
                )
        left += vals
    ax2.set_xlabel("Number of metrics (by confidence tier)")
    # Subplot titles carry the framing; the old suptitle was a redundant third
    # title layer, so it is dropped.
    ax2.set_title("Per-Sector Confidence Mix")
    ax2.legend(title="confidence", fontsize=13, title_fontsize=13, loc="lower right")
    return _save(fig, path)


def _short_plan_label(name: str) -> str:
    replacements = {
        "Black Soldier Fly feed plant": "BSF feed plant",
        "Edible-insect protein CPG brand": "Edible CPG",
        "Beneficial-insect insectary": "Biocontrol insectary",
        "Robotic-hive hardware + SaaS": "Robotic hive SaaS",
        "IoT smart-trap pest-monitoring SaaS (non-ag)": "Smart-trap SaaS",
        "Managed-pollination logistics network": "Pollination logistics",
        "Technical-silk biomaterial supplier": "Technical silk",
        "Insect chitosan byproduct processor": "Insect chitosan",
        "Insect bioactive option studio": "Bioactive option studio",
        "Vector-control program integrator": "Vector-control integrator",
        "Insect-farming equipment OEM": "Farm equipment OEM",
        "Bioluminescent education kit": "Bioluminescent kit",
    }
    return replacements.get(name, name)


def fig_business_plan_comparison(corpus: EntoTechCorpus, path: Path) -> Path:
    """Three-panel comparison of the archetypal ventures: NPV, IRR, payback period."""
    plans = sorted(corpus.business_plans.values(), key=lambda p: p.npv(), reverse=True)
    names = [_short_plan_label(p.name) for p in plans]
    npvs = [p.npv() for p in plans]
    raw_irrs = [p.irr() for p in plans]
    hurdle_pct = BUSINESS_PLAN_HURDLE_RATE * 100
    irr_spreads = [v * 100 - hurdle_pct if np.isfinite(v) else 0.0 for v in raw_irrs]
    irr_labels = [_fmt_pct(v * 100) if np.isfinite(v) else "n/a" for v in raw_irrs]
    irr_colors = [
        "#777777" if not np.isfinite(v) else (C_POSITIVE if spread >= 0 else C_NEGATIVE)
        for v, spread in zip(raw_irrs, irr_spreads, strict=True)
    ]
    paybacks_raw = [p.payback_period() for p in plans]
    payback_cap = max(len(p.cashflows_musd) - 1 for p in plans)
    paybacks = [v if np.isfinite(v) else payback_cap for v in paybacks_raw]
    payback_labels = [f"{v:.1f}y" if np.isfinite(v) else "not reached" for v in paybacks_raw]
    fig, axes = plt.subplots(1, 3, figsize=(18, 10.5), sharey=True)
    fig.subplots_adjust(wspace=0.16, right=0.98, top=0.86, left=0.16)
    panels = [
        (
            "Value created\nNPV (USD millions)",
            npvs,
            [_fmt_m(v) for v in npvs],
            [C_POSITIVE if v >= 0 else C_NEGATIVE for v in npvs],
        ),
        (
            f"Hurdle spread\nIRR minus {hurdle_pct:.0f}% (pp)",
            irr_spreads,
            irr_labels,
            irr_colors,
        ),
        (
            "Cash recovery\nPayback (years)",
            paybacks,
            payback_labels,
            [C_BASE if np.isfinite(v) else "#777777" for v in paybacks_raw],
        ),
    ]
    for index, (ax, (title, vals, annot, colors)) in enumerate(zip(axes, panels, strict=True)):
        _labelled_barh(
            ax,
            names,
            vals,
            colors=colors,
            annot=annot,
            annot_fontsize=9,
            edgecolor="black",
            pad_from_value=False,
        )
        ax.axvline(0, color="black", lw=1)
        ax.invert_yaxis()
        if index == 1:
            ax.text(
                0,
                -0.75,
                f"{hurdle_pct:.0f}% hurdle",
                ha="center",
                va="top",
                fontsize=9,
                fontweight="bold",
                color="#333333",
            )
        if index == 2:
            ax.axvline(5, color="#555555", ls=":", lw=1.6)
            ax.text(5, -0.75, "5y wait", ha="center", va="top", fontsize=9, color="#333333")
            ax.set_xlim(left=0, right=payback_cap * 1.35)
        if index > 0:
            ax.tick_params(axis="y", left=False, labelleft=False)
        ax.set_title(title, pad=10)
        ax.margins(x=0.22)
    fig.suptitle(
        "Venture Economics Scorecard - value, hurdle spread, and financing wait",
        fontsize=18,
        fontweight="bold",
    )
    return _save(fig, path)


@dataclass
class _PaybackLabel:
    """Typed per-venture label spec for ``fig_payback_curves`` direct labels."""

    target: float
    label: str
    color: str
    x: int


def fig_payback_curves(corpus: EntoTechCorpus, path: Path) -> Path:
    """Cumulative cash-flow trajectories per venture, with the break-even crossing."""
    plans = sorted(
        corpus.business_plans.values(),
        key=lambda p: (p.payback_period() if np.isfinite(p.payback_period()) else 99, -p.npv()),
    )
    fig, ax = _styled_ax(
        figsize=(17, 9.5),
        title="Venture Payback Paths - direct labels replace the legend",
        xlabel="Year from launch",
        ylabel="Cumulative cash flow (USD millions)",
    )
    label_specs: list[_PaybackLabel] = []
    for p in plans:
        cum = bp.cumulative_cashflow(p.cashflows_musd)
        pb = p.payback_period()
        if np.isfinite(pb) and pb <= 4:
            color = C_POSITIVE
            alpha = 0.95
        elif np.isfinite(pb):
            color = C_ACCENT
            alpha = 0.85
        else:
            color = "#777777"
            alpha = 0.55
        ax.plot(range(len(cum)), cum, marker="o", lw=2.5, color=color, alpha=alpha)
        if np.isfinite(pb):
            ax.axvline(pb, color=color, ls=":", lw=1.2, alpha=0.35)
        label = (
            f"{_short_plan_label(p.name)} - {pb:.1f}y"
            if np.isfinite(pb)
            else (f"{_short_plan_label(p.name)} - no payback")
        )
        label_specs.append(
            _PaybackLabel(target=float(cum[-1]), label=label, color=color, x=len(cum) - 1)
        )
    ax.axhline(0, color="black", lw=1.5)
    if label_specs:
        y_values = [spec.target for spec in label_specs]
        span = max(y_values) - min(y_values)
        min_gap = max(span * 0.035, 2.5)
        last_y = float("-inf")
        for spec in sorted(label_specs, key=lambda item: item.target):
            label_y = max(spec.target, last_y + min_gap)
            last_y = label_y
            label_x = float(spec.x) + 0.25
            ax.plot(
                [float(spec.x), label_x - 0.05],
                [spec.target, label_y],
                color=spec.color,
                lw=1,
                alpha=0.35,
            )
            ax.text(
                label_x,
                label_y,
                spec.label,
                color=spec.color,
                fontsize=9,
                fontweight="bold",
                va="center",
            )
        ax.set_xlim(right=max(float(spec.x) for spec in label_specs) + 2.6)
        ax.set_ylim(top=last_y + min_gap)
    ax.text(
        0.01,
        0.03,
        "Dotted verticals mark model payback; gray paths do not recover within the horizon.",
        transform=ax.transAxes,
        fontsize=9,
        color="#333333",
        va="bottom",
    )
    return _save(fig, path)


def _build_sector_attractiveness_spec(corpus: EntoTechCorpus) -> RankedBarSpec:
    """Build the ranked-bar spec for fig 21 (composite attractiveness).

    Plotted values are the per-sector attractiveness scores from
    ``analysis.sector_attractiveness`` (reversed for bottom-up barh). Exposed so a
    test can bind the bars to the engine scores, not to a rendered PNG.
    """
    rows = an.sector_attractiveness(corpus)[::-1]  # ascending for barh bottom-up
    frontier_ids = {s.id for s in corpus.frontier_sectors()}
    annot = [f"{r.score:.2f}  (CAGR {r.return_cagr * 100:.0f}%, risk {r.risk:.2f})" for r in rows]
    return RankedBarSpec(
        title="Sector Attractiveness Ranking\n(balanced return vs risk; tune the weight)",
        labels=[r.name for r in rows],
        values=[r.score for r in rows],
        annot=annot,
        colors=_frontier_colors([r.sector_id for r in rows], frontier_ids),
        xlabel="Composite attractiveness score (0–1)",
        figsize=(13, 9),
        annot_fontsize=10,
        x_margin=0.32,
        title_pad=12,
        legend=[(C_ESTABLISHED, "established"), (C_FRONTIER, "frontier")],
        legend_loc="center right",
    )


def fig_sector_attractiveness(corpus: EntoTechCorpus, path: Path) -> Path:
    """Composite attractiveness ranking (return × inverse-risk), frontier-colored."""
    return _render_ranked_barh(_build_sector_attractiveness_spec(corpus), path)


def _build_growth_waterfall_spec(corpus: EntoTechCorpus) -> WaterfallSpec:
    """Build the waterfall spec for fig 22 (2024→2035 growth by sector).

    The opening bar is ``total_market_2024()`` in billions; each step delta is a
    sector's ``growth_contribution`` growth (billions); the close is the opening
    plus the summed steps. Exposed so a test binds the steps to the engine growth.
    """
    rows = an.growth_contribution(corpus)
    start = corpus.total_market_2024() / 1000
    palette = _colors(len(rows))
    steps = [
        WaterfallStep(label=_humanize(r.sector_id), delta_b=r.growth_musd / 1000, color=palette[i])
        for i, r in enumerate(rows)
    ]
    close_b = start + sum(s.delta_b for s in steps)
    return WaterfallSpec(
        title=(
            "Growth Waterfall — Where the 2024→2035 Expansion Comes From\n(base-CAGR projection)"
        ),
        ylabel="Aggregate market (USD billions)",
        open_label="2024 total",
        open_b=start,
        steps=steps,
        close_label="2035 total",
        close_b=close_b,
        figsize=(17, 9),
        close_color=C_NEUTRAL_GREEN,
        xtick_rotation=0,
        xtick_label_width=14,
        xtick_fontsize=8,
    )


def fig_growth_waterfall(corpus: EntoTechCorpus, path: Path) -> Path:
    """Waterfall of where 2024→2035 aggregate growth comes from, by sector."""
    return _render_waterfall(_build_growth_waterfall_spec(corpus), path)


def _build_aggregate_cagr_sensitivity_spec(corpus: EntoTechCorpus) -> RankedBarSpec:
    """Build the ranked-bar spec for corpus-level +1pp CAGR sensitivity.

    Values are the USD-billions impact on the 2035 aggregate from bumping one
    sector's CAGR by the analysis module's standing one-percentage-point shock.
    """
    rows = an.aggregate_cagr_sensitivity(corpus)[::-1]  # ascending for barh bottom-up
    labels = [_humanize(sector_id) for sector_id, _delta in rows]
    values = [delta / 1000 for _sector_id, delta in rows]
    return RankedBarSpec(
        title=(
            "Aggregate CAGR Sensitivity — +1pp Shock by Sector\n"
            "(impact on total 2035 market; all other CAGRs held constant)"
        ),
        labels=labels,
        values=values,
        annot=[f"+{_fmt_b(delta)}" for _sector_id, delta in rows],
        colors=C_ACCENT,
        xlabel="Increase in 2035 aggregate market from +1pp sector CAGR (USD billions)",
        figsize=(15, 9),
        edgecolor="black",
        annot_fontsize=10,
        x_margin=0.24,
        title_pad=16,
    )


def fig_aggregate_cagr_sensitivity(corpus: EntoTechCorpus, path: Path) -> Path:
    """Corpus-level tornado: impact of a +1pp CAGR surprise by sector."""
    return _render_ranked_barh(_build_aggregate_cagr_sensitivity_spec(corpus), path)


def _build_aggregate_scenario_fan_spec(corpus: EntoTechCorpus) -> ScenarioFanSpec:
    """Build the scenario-fan spec for fig 23 (corpus-level aggregate fan).

    The bear/base/bull series are ``aggregate_scenario_band`` (USD millions)
    converted to billions; the ceiling is the summed per-sector TAM in billions.
    Exposed so a test binds the plotted base path to the engine aggregate band.
    """
    band = an.aggregate_scenario_band(corpus)
    return ScenarioFanSpec(
        title=(
            "Corpus-Level Scenario Fan — Aggregate Market to 2035\n"
            "(deterministic sum of per-sector bear/base/bull bands)"
        ),
        years=list(band.years),
        bear_b=[v / 1000 for v in band.bear],
        base_b=[v / 1000 for v in band.base],
        bull_b=[v / 1000 for v in band.bull],
        ylabel="Aggregate EntoTech market (USD billions)",
        base_lw=3.5,
        label_endpoints=True,
        ceiling=sum(p.funnel.tam for p in corpus.projection_params.values()) / 1000,
        ceiling_label="sum of sector TAMs",
    )


def fig_aggregate_scenario_fan(corpus: EntoTechCorpus, path: Path) -> Path:
    """Corpus-level bear/base/bull scenario fan to the horizon."""
    return _render_scenario_fan(_build_aggregate_scenario_fan_spec(corpus), path)


def fig_npv_discount_sensitivity(corpus: EntoTechCorpus, path: Path) -> Path:
    """NPV-vs-discount-rate profiles for all ventures; zero-crossing = IRR.

    One line per plan from ``BusinessPlan.npv_profile`` (truncated/headline series),
    the NPV=0 hurdle line, and each plan's own discount rate marked with a dot at its
    NPV. The x where a curve crosses zero is that venture's IRR.
    """
    plans = list(corpus.business_plans.values())
    rate_steps = int(
        round((NPV_SENSITIVITY_MAX_RATE - NPV_SENSITIVITY_MIN_RATE) / NPV_SENSITIVITY_STEP)
    )
    rates = [NPV_SENSITIVITY_MIN_RATE + NPV_SENSITIVITY_STEP * i for i in range(rate_steps + 1)]
    rates_pct = [r * 100 for r in rates]
    colors = _colors(len(plans))
    fig, ax = _styled_ax(
        figsize=(13, 8),
        title=(
            "Venture NPV vs Discount Rate — Sensitivity Profiles\n"
            "(dot = plan's own discount rate · zero-crossing = IRR)"
        ),
        xlabel="Discount rate (%)",
        ylabel="NPV (USD millions)",
    )
    ax.axhline(0, color="black", lw=1.5, zorder=1)
    ax.text(
        rates_pct[-1],
        0,
        "  NPV = 0 (hurdle)",
        va="bottom",
        ha="right",
        fontsize=10,
        fontweight="bold",
        color="#333333",
    )
    for plan, c in zip(plans, colors, strict=True):
        profile = plan.npv_profile(rates)
        npvs = [v for _r, v in profile]
        ax.plot(rates_pct, npvs, lw=2.5, color=c, label=plan.name, zorder=2)
        # Mark the plan's own discount rate at its NPV there.
        ax.scatter(
            [plan.discount_rate * 100],
            [plan.npv()],
            color=c,
            s=130,
            zorder=4,
            edgecolors="black",
            linewidths=1.2,
        )
    ax.set_xlim(NPV_SENSITIVITY_MIN_RATE * 100, NPV_SENSITIVITY_MAX_RATE * 100)
    ax.legend(fontsize=8.5, loc="upper right", ncol=2, framealpha=0.92)
    return _save(fig, path)


def fig_terminal_value_bracket(corpus: EntoTechCorpus, path: Path) -> Path:
    """Per-venture NPV range bar from truncated floor to Gordon ceiling.

    Each bar spans ``npv()`` (conservative truncated floor) to
    ``npv_with_terminal()`` (Gordon continuing-value ceiling), against an NPV=0 line.
    Bracket color encodes whether the range straddles zero (accept/reject is
    ambiguous), with a redundant text marker so the cue does not rely on color alone.
    """
    plans = sorted(
        corpus.business_plans.values(), key=lambda p: p.npv_with_terminal(), reverse=True
    )
    names = [_short_plan_label(p.name) for p in plans]
    ypos = list(range(len(plans)))
    fig, ax = _styled_ax(
        figsize=(17, 10.5),
        title=(
            "Venture NPV Bracket — Truncation Floor vs Perpetuity Ceiling\n"
            "(the truth lies between; straddling brackets are decision-dependent)"
        ),
        xlabel="NPV (USD millions): truncated floor → Gordon-terminal ceiling",
        margins=(0.22, 0.12),
    )
    ax.axvline(0, color="black", lw=1.5, zorder=1)
    # Anchor the NPV=0 label below the bottom bar so it never collides with the
    # two-line title at the top of the axes.
    ax.text(
        0,
        -0.62,
        "NPV = 0",
        ha="center",
        va="top",
        fontsize=10,
        fontweight="bold",
        color="#333333",
    )
    straddle_color, clear_color = C_ACCENT, C_BULL
    for y, plan in zip(ypos, plans, strict=True):
        floor = plan.npv()
        ceiling = plan.npv_with_terminal()
        lo, hi = min(floor, ceiling), max(floor, ceiling)
        straddles = lo < 0 < hi
        color = straddle_color if straddles else clear_color
        ax.plot([lo, hi], [y, y], color=color, lw=8, solid_capstyle="round", zorder=2)
        ax.scatter([floor], [y], color="black", s=70, zorder=4, marker="|", linewidths=2)
        ax.scatter([ceiling], [y], color=color, s=120, zorder=4, edgecolors="black", linewidths=1)
        # Redundant (non-color) cue for straddling brackets: an explicit text tag.
        tag = " | straddles 0" if straddles else ""
        ax.text(
            hi,
            y + 0.18,
            f"  {_fmt_m(floor)} to {_fmt_m(ceiling)}{tag}",
            va="bottom",
            ha="left",
            fontsize=9,
            fontweight="bold",
            color=color,
        )
    from matplotlib.lines import Line2D

    ax.legend(
        handles=[
            Line2D([0], [0], color=clear_color, lw=8, label="clears zero (same sign)"),
            Line2D([0], [0], color=straddle_color, lw=8, label="straddles zero (ambiguous)"),
            Line2D(
                [0],
                [0],
                color="black",
                lw=0,
                marker="|",
                markersize=12,
                label="truncated floor",
            ),
        ],
        loc="upper right",
        fontsize=10,
        framealpha=0.95,
    )
    ax.set_yticks(ypos, names, fontsize=10)
    ax.invert_yaxis()
    return _save(fig, path)


def fig_tam_overlap_waterfall(corpus: EntoTechCorpus, path: Path) -> Path:
    """Waterfall from gross 2024 market through configured overlap components to net.

    Starts at gross ``total_market_2024()``, subtracts each pairwise overlap
    deduction, adds the configured higher-order intersection, and lands at the
    clamped base scenario returned by ``net_total_market_2024()``.
    """
    return _render_waterfall(_build_tam_overlap_waterfall_spec(corpus), path)


def _build_tam_overlap_waterfall_spec(corpus: EntoTechCorpus) -> WaterfallSpec:
    """Build the waterfall spec for fig 26 (gross→net de-double-counting).

    The opening bar is ``total_market_2024()`` (billions); each pairwise step
    deducts ``frac · min(mᵢ, mⱼ)``; a final higher-order step adds its configured
    intersection; the close is ``net_total_market_2024()``. Exposed so a test binds
    every component and the net close to the engine.
    """
    names_by_id = {s.id: s.name for s in corpus.sectors}
    by_id = {s.id: s.market_size_2024 for s in corpus.sectors}
    gross_b = corpus.total_market_2024() / 1000
    base = corpus.overlap_scenario_surface().get("base_overlap")
    net_b = (
        base.clamped_net_musd / 1000 if base is not None else corpus.net_total_market_2024() / 1000
    )

    def _short(sector_id: str) -> str:
        return names_by_id[sector_id].split(" (")[0].split(" & ")[0]

    steps = [
        WaterfallStep(
            label=f"{_short(a)}\n↔ {_short(b)}",
            delta_b=-frac * min(by_id[a], by_id[b]) / 1000,
            color=C_FRONTIER,
        )
        for a, b, frac in corpus.sector_overlaps
    ]
    if base is not None and base.higher_order_addback_musd:
        steps.append(
            WaterfallStep(
                label="higher-order\naddback",
                delta_b=base.higher_order_addback_musd / 1000,
                color=C_ESTABLISHED,
            )
        )
    trim_pct = (gross_b - net_b) / gross_b * 100 if gross_b > 0 else 0.0
    return WaterfallSpec(
        title=(
            "Gross vs Net 2024 Market — De-Double-Counting Waterfall\n"
            f"(pairwise deductions + higher-order addback trim ~{trim_pct:.1f}%)"
        ),
        ylabel="Aggregate 2024 market (USD billions)",
        open_label="gross 2024",
        open_b=gross_b,
        steps=steps,
        close_label="net 2024",
        close_b=net_b,
        total_decimals=2,
        step_decimals=3,
        xtick_rotation=0,
        xtick_label_width=13,
        xtick_fontsize=8.5,
        y_margin=0.06,
        ylim_top_frac=1.08,
        step_label_fontsize=10,
    )


def fig_mirr_vs_irr(corpus: EntoTechCorpus, path: Path) -> Path:
    """Grouped horizontal bars: headline IRR vs reinvestment-honest MIRR per venture.

    Restricted to plans with a finite IRR. MIRR reinvests interim cash at the cost of
    capital rather than at the IRR, so it is the honest companion that strips out
    IRR's optimistic reinvestment assumption.
    """
    import math

    plans = [p for p in corpus.business_plans.values() if math.isfinite(p.irr())]
    names = [p.name for p in plans]
    irrs = [p.irr() * 100 for p in plans]
    mirrs = [p.mirr() * 100 for p in plans]
    ypos = np.arange(len(plans))
    h = 0.38
    fig, ax = _styled_ax(
        figsize=(15, 10),
        title=(
            "Reinvestment-Honest Return — IRR vs MIRR\n"
            "(MIRR reinvests at the cost of capital — trims strong IRRs, lifts weak ones)"
        ),
        xlabel="Return (%)",
        margins=0.18,
    )
    bars_irr = ax.barh(ypos + h / 2, irrs, height=h, color=C_ACCENT, edgecolor="black", label="IRR")
    bars_mirr = ax.barh(
        ypos - h / 2,
        mirrs,
        height=h,
        color=C_BULL,
        edgecolor="black",
        label="MIRR (reinvest at cost of capital)",
    )
    for bar, v in list(zip(bars_irr, irrs, strict=True)) + list(zip(bars_mirr, mirrs, strict=True)):
        ax.text(
            bar.get_width(),
            bar.get_y() + bar.get_height() / 2,
            f"  {_fmt_pct(v, 1)}",
            va="center",
            fontweight="bold",
            fontsize=10,
        )
    ax.set_yticks(ypos, names, fontsize=11)
    ax.legend(fontsize=10, loc="lower right", ncol=2, framealpha=0.92)
    return _save(fig, path)


def fig_experience_curve(corpus: EntoTechCorpus, curve_id: str, path: Path) -> Path:
    """Wright's-law cost-down vs the incumbent benchmark, with the parity-year crossing.

    Models the binding price-parity question mechanistically: unit cost falls with
    cumulative production until it undercuts the benchmark (fishmeal). Marks the year
    and draws the benchmark line — the figure's takeaway is *when* parity arrives under
    the stated learning rate, not whether it is assumed.
    """
    curve = corpus.learning_curves[curve_id]
    years = list(range(curve.base_year, HORIZON_YEAR + 1))
    costs = [curve.cost_in_year(y) for y in years]
    py = curve.parity_year()
    fig, ax = _styled_ax(
        figsize=(13, 8),
        title=(
            f"Experience Curve — {curve.name}\n"
            f"({curve.learning_rate * 100:.0f}% learning rate; "
            + (f"reaches parity ~{py}" if py else "no parity in window")
            + ")"
        ),
        xlabel="Year",
        ylabel="Modeled unit cost (USD / tonne)",
        margins=0.08,
    )
    ax.plot(years, costs, color=C_BASE, lw=3, marker="o", label="modeled insect-meal cost")
    ax.axhline(
        curve.benchmark_price_usd_per_t,
        color=C_NEUTRAL_DARK,
        ls=":",
        lw=2,
        label=f"benchmark: fishmeal ${curve.benchmark_price_usd_per_t:.0f}/t",
    )
    if py is not None:
        ax.axvline(py, color=C_BULL, ls="--", lw=1.8)
        ax.annotate(
            f"parity ~{py}",
            xy=(py, curve.benchmark_price_usd_per_t),
            xytext=(py + 0.3, curve.benchmark_price_usd_per_t * 1.25),
            fontweight="bold",
            color=C_BULL,
            fontsize=12,
        )
    ax.text(years[-1], costs[-1], f"  ${costs[-1]:.0f}/t", va="center", fontweight="bold")
    ax.legend(fontsize=11, loc="upper right")
    return _save(fig, path)


def fig_scenario_expected_value(corpus: EntoTechCorpus, path: Path) -> Path:
    """Bear/base/bull 2035 aggregates with probability weights, and the probability-
    weighted expected value vs the modal base case.

    The base case is the *mode*; this shows the *mean*. For a right-skewed scenario set
    the EV can sit above the modal base even with a heavier bear probability — making
    explicit that the headline base case is not the distribution's expected value.
    """
    ev = an.scenario_expected_value(corpus)
    labels = ["bear", "base", "bull"]
    vals_b = [ev.bear_musd / 1000, ev.base_musd / 1000, ev.bull_musd / 1000]
    probs = [ev.probabilities[k] for k in labels]
    colors = [C_BEAR, C_BASE, C_BULL]
    xpos = np.arange(len(labels))
    fig, ax = _styled_ax(
        figsize=(13, 8),
        title=(
            "Scenario Expected Value — 2035 Aggregate\n"
            f"(probability-weighted EV \\${ev.expected_value_musd / 1000:.1f}B "
            f"vs modal base \\${ev.base_musd_modal / 1000:.1f}B)"
        ),
        xlabel="Scenario (probability)",
        ylabel="2035 aggregate market (USD billions)",
        margins=0.12,
    )
    bars = ax.bar(xpos, vals_b, color=colors, edgecolor="black", width=0.6)
    for bar, v, p in zip(bars, vals_b, probs, strict=True):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"${v:.1f}B\np={p:.2f}",
            ha="center",
            va="bottom",
            fontweight="bold",
            fontsize=11,
        )
    ax.axhline(
        ev.expected_value_musd / 1000,
        color=C_ACCENT,
        ls="--",
        lw=2.2,
        label=f"probability-weighted EV ${ev.expected_value_musd / 1000:.1f}B",
    )
    ax.set_xticks(xpos, [f"{label}\n(p={p:.2f})" for label, p in zip(labels, probs, strict=True)])
    ax.legend(fontsize=12, loc="upper left")
    return _save(fig, path)


def fig_time_to_tam_saturation(corpus: EntoTechCorpus, path: Path) -> Path:
    """Horizontal bar chart: year each sector reaches 90% of its TAM via the logistic model."""
    results = an.time_to_tam_saturation(corpus)
    defined = [(r.name, r.saturation_year) for r in results if r.saturation_year is not None]
    undefined = [r.name for r in results if r.saturation_year is None]

    fig, ax = _styled_ax(
        figsize=(13, 8),
        title="Time to 90%-TAM Saturation by Sector (Logistic Model)",
        xlabel="Year (logistic projection reaches 90% of TAM ceiling)",
    )
    if defined:
        names = [n for n, _ in defined]
        years = [y for _, y in defined]
        colors = _colors(len(defined))
        _labelled_barh(
            ax,
            names,
            years,
            colors=colors,
            annot=[str(y) for y in years],
            annot_fontsize=11,
            # Label at the bar tip (not value*1% ≈ 20 years past it, which would fling
            # every year label off-screen on this near-2039 magnitude axis).
            pad_from_value=False,
        )
        # Bars encode a YEAR (a magnitude from 0), so the default autoscale blows the
        # right limit out to ~year+5% (≈2140), crushing the 2035→2039 spread into a
        # sliver. Pin BOTH bounds to a tight window so the differences read, leaving
        # room past the longest bar's tip for its label.
        ax.set_xlim(min(years) - 2, max(years) + 4)
    if undefined:
        ax.text(
            0.01,
            -0.09,
            f"No saturation by {SATURATION_HORIZON_YEAR}: {', '.join(undefined)}",
            transform=ax.transAxes,
            fontsize=9,
            style="italic",
            color="#555555",
        )
    ax.invert_yaxis()
    return _save(fig, path)


def _build_capability_reach_spec(corpus: EntoTechCorpus) -> RankedBarSpec:
    """Build the ranked-bar spec for fig 31 (top-15 capability reach).

    Plotted values are the descendant-reach counts from
    ``analysis.capability_reach_scores`` (top 15). Exposed so a test can bind the
    bars to the engine reach scores.
    """
    top = an.capability_reach_scores(corpus)[:15]
    labels = [_humanize(node) for node, _ in top]
    values = [v for _, v in top]
    return RankedBarSpec(
        title="Capability Downstream Reach — Top 15 Tech-Tree Nodes",
        labels=labels,
        values=values,
        annot=[str(v) for v in values],
        colors=_colors(len(top)),
        xlabel="Number of reachable downstream capabilities/sectors",
        figsize=(13, 8),
        edgecolor=None,
        annot_fontsize=12,
        x_margin=0.18,
        title_pad=16,
    )


def fig_capability_reach(corpus: EntoTechCorpus, path: Path) -> Path:
    """Horizontal bar chart of capability downstream reach (top 15 nodes by descendant count)."""
    return _render_ranked_barh(_build_capability_reach_spec(corpus), path)


_KIND_ORDER_MILESTONES = ("facility", "funding", "regulatory", "distress", "deployment")
_KIND_COLORS = {
    "facility": "#2c7fb8",
    "funding": "#2ca25f",
    "regulatory": "#f6a650",
    "distress": "#d7263d",
    "deployment": "#756bb1",
}


def fig_milestone_timeline(corpus: EntoTechCorpus, path: Path) -> Path:
    """Render a 2025-2026 cohort milestone/distress timeline (diligence map, not a claim).

    One row per dated event, sorted most-recent-first; the event label is the row's
    y-tick so no two labels ever share a lane and collide.
    """
    events = sorted(corpus.milestones, key=lambda m: m.date_fraction, reverse=True)
    fig, ax = plt.subplots(figsize=(13, 9))
    y_positions = list(range(len(events))) if events else [0]
    for y, m in zip(y_positions, events, strict=True):
        color = _KIND_COLORS.get(m.kind, _KIND_COLORS["deployment"])
        ax.scatter(
            [m.date_fraction], [y], s=130, color=color, zorder=3, edgecolors="k", linewidths=0.6
        )
    ax.set_yticks(y_positions)
    ax.set_yticklabels([m.label for m in events], fontsize=9)
    ax.set_xlim(2024.5, 2027.9)
    ax.set_xticks(range(2024, 2028))
    ax.set_ylim(-0.6, max(y_positions) + 0.8 if y_positions else 1)
    ax.set_xlabel("Year", fontsize=11)
    ax.set_title("EntoTech sector milestones and distress events, 2025-2026", fontsize=13)
    ax.grid(axis="x", alpha=0.3)
    handles = [
        plt.Line2D(
            [0], [0], marker="o", linestyle="", markersize=8, color=_KIND_COLORS[k], label=k.title()
        )
        for k in _KIND_ORDER_MILESTONES
    ]
    ax.legend(handles=handles, loc="lower right", fontsize=9, frameon=True)
    fig.tight_layout()
    return _save(fig, path)


# --------------------------------------------------------------------------- #
# Biomimetics register views (figs 36-37). Rows are built WITHOUT matplotlib so
# a test can bind the plotted values to the live register and Tech Tree.
# --------------------------------------------------------------------------- #
_TRANSFER_STATUS_COLORS: dict[str, str] = {
    "research": C_ACCENT,
    "pilot": C_BASE,
    "commercial": C_POSITIVE,
}
_TRANSFER_STATUS_ORDER = ("research", "pilot", "commercial")


def biomimetic_transfer_rows(corpus: EntoTechCorpus) -> list[dict[str, object]]:
    """One diligence row per biomimetic principle, ranked by its earliest capability TRL.

    ``min_trl`` is the lowest TRL among the Tech-Tree capabilities the principle
    links: the transfer is only as mature as its least-ready dependency. A linked
    capability missing from the Tech Tree, or one without a numeric TRL, raises
    because silently skipping it would overstate the transfer's readiness.
    """
    graph = corpus.tech_tree
    rows: list[dict[str, object]] = []
    for principle in corpus.biomimetics.principles:
        if not principle.capability_ids:
            raise ValueError(f"biomimetic principle {principle.id!r} links no Tech-Tree capability")
        capability_trls: list[int | float] = []
        for capability_id in principle.capability_ids:
            if capability_id not in graph:
                raise ValueError(
                    f"biomimetic principle {principle.id!r} links unknown "
                    f"capability {capability_id!r}"
                )
            trl = graph.nodes[capability_id].get("trl")
            if isinstance(trl, bool) or not isinstance(trl, (int, float)):
                raise ValueError(
                    f"capability {capability_id!r} has no numeric trl for "
                    f"principle {principle.id!r}"
                )
            capability_trls.append(trl)
        rows.append(
            {
                "id": principle.id,
                "name": principle.name,
                "morphology_layer": principle.morphology_layer,
                "transfer_status": principle.transfer_status,
                "min_trl": min(capability_trls),
                "evidence_count": len(principle.evidence_keys),
                "sector_count": len(principle.sector_ids),
                "bound_count": len(principle.formal_bound_ids),
                "capability_ids": list(principle.capability_ids),
            }
        )
    rows.sort(key=lambda row: (float(cast(float, row["min_trl"])), str(row["name"])))
    return rows


def physical_scaling_rows(corpus: EntoTechCorpus) -> list[dict[str, object]]:
    """Scaling-exponent bounds only, ascending by exponent then name.

    Angle and cosine bounds answer a different geometric question and would plot
    on an incompatible scale, so they are excluded rather than rescaled.
    """
    rows: list[dict[str, object]] = []
    for bound in corpus.biomimetics.physical_bounds:
        if bound.quantity != "scaling_exponent":
            continue
        rows.append(
            {
                "id": bound.id,
                "name": bound.name,
                "exponent": bound.exponent,
                "theorem": bound.theorem,
                "tag": bound.tag,
                "confidence": bound.confidence,
            }
        )
    rows.sort(key=lambda row: (float(cast(float, row["exponent"])), str(row["name"])))
    return rows


def fig_biomimetic_transfer(corpus: EntoTechCorpus, path: Path) -> Path:
    """Bar chart ranking bio-inspired morphology principles by lowest linked TRL."""
    rows = biomimetic_transfer_rows(corpus)
    values = [float(cast(float, row["min_trl"])) for row in rows]
    statuses = [str(row["transfer_status"]) for row in rows]
    colors = [_TRANSFER_STATUS_COLORS.get(status, C_ESTABLISHED) for status in statuses]
    # ~34 characters per line keeps the two-line labels inside the y-axis gutter.
    labels = [textwrap.fill(str(row["name"]), 34) for row in rows]

    fig, ax = _styled_ax(
        figsize=(14, 7.5),
        title="Bio-Inspired Morphology Principles Attach to Early-Stage Capabilities",
        xlabel="Lowest linked capability TRL (1 = research → 9 = mature)",
        title_pad=14,
    )
    bars = ax.barh(labels, values, color=colors, edgecolor="black")
    for bar, row in zip(bars, rows, strict=True):
        ax.text(
            bar.get_width() + 0.12,
            bar.get_y() + bar.get_height() / 2,
            f"{row['evidence_count']} evidence key"
            f"{'' if row['evidence_count'] == 1 else 's'} · "
            f"{row['sector_count']} sector{'' if row['sector_count'] == 1 else 's'} "
            f"· {row['bound_count']} bound{'' if row['bound_count'] == 1 else 's'}",
            va="center",
            fontsize=10,
        )
    ax.set_xlim(0, 9)
    ax.set_xticks(range(0, 10))
    present = set(statuses)
    _category_legend(
        ax,
        [
            (_TRANSFER_STATUS_COLORS[status], status)
            for status in _TRANSFER_STATUS_ORDER
            if status in present
        ],
        loc="lower right",
    )
    return _save(fig, path)


def fig_physical_scaling_bounds(corpus: EntoTechCorpus, path: Path) -> Path:
    """Bar chart comparing scaling exponents, separating exact identities from estimates."""
    rows = physical_scaling_rows(corpus)
    exponents = [float(cast(float, row["exponent"])) for row in rows]
    # Flight and muscle are the contested Thompson pair; everything else is a
    # geometric identity or an empirical fit rendered in the neutral house color.
    colors = [
        C_ACCENT
        if row["id"] == "flight_power_exponent"
        else C_BASE
        if row["id"] == "muscle_power_exponent"
        else C_ESTABLISHED
        for row in rows
    ]
    labels = [str(row["name"]) for row in rows]

    fig, ax = _styled_ax(
        figsize=(14.5, 8),
        title="Physical Scaling Bounds: Exact Identities vs Empirical Exponents",
        xlabel="Scaling exponent k in L^k",
        title_pad=14,
    )
    bars = ax.barh(labels, exponents, color=colors, edgecolor="black")
    ax.axvline(3, color="#555555", ls="--", lw=1.6)
    # Theorem names sit in one left-aligned column past the longest bar so the
    # identifiers never collide with the per-bar "k = ..." value labels.
    theorem_x = max(exponents) + 0.55
    for bar, row, exponent in zip(bars, rows, exponents, strict=True):
        y = bar.get_y() + bar.get_height() / 2
        ax.text(bar.get_width() + 0.07, y, f"k = {exponent:g}", va="center", fontsize=10)
        ax.text(
            theorem_x,
            y,
            str(row["theorem"]),
            va="center",
            fontsize=9,
            style="italic",
            color="#555555",
        )
    ax.set_xlim(0, theorem_x + 0.95)
    # Explicit integer ticks inside the view window: the auto-locator still emits a
    # tick past the pinned xlim, which would render off the figure and count clipped.
    ax.set_xticks(range(0, int(np.ceil(theorem_x + 0.95))))
    # Reserve a header band inside the axes: the residual note and the muscle
    # reference label live above the bars, never over them or the xlabel.
    ax.set_ylim(-0.6, len(rows) + 0.15)
    ax.text(
        0.01,
        len(rows) - 0.35,
        "flight 3.5 − muscle 3 = 0.5 residual (formal given the model)",
        transform=ax.get_yaxis_transform(),
        va="bottom",
        fontsize=10,
        style="italic",
        color="#333333",
    )
    ax.text(
        3,
        len(rows) - 0.35,
        "muscle-power exponent (3)",
        ha="center",
        va="bottom",
        fontsize=9,
        color="#555555",
        bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5},
    )
    return _save(fig, path)


def render_all(corpus: EntoTechCorpus, out_dir: Path) -> list[Path]:
    """Render every standard figure; returns the list of written paths."""
    os.environ.setdefault("MPLBACKEND", "Agg")
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    paths.append(fig_sector_market_bar(corpus, out_dir / "01_sector_market_bar.png"))
    paths.append(fig_market_cagr_bubble(corpus, out_dir / "02_landscape_bubble.png"))
    paths.append(fig_tech_tree(corpus, out_dir / "03_tech_tree.png"))
    paths.append(
        fig_fermi_tornado(corpus, "feed_protein_displaceable", out_dir / "04_fermi_tornado.png")
    )
    paths.append(
        fig_fermi_distribution(
            corpus, "feed_protein_displaceable", out_dir / "05_fermi_distribution.png"
        )
    )
    paths.append(fig_projection_fan(corpus, "insect_feed", out_dir / "06_projection_fan.png"))
    paths.append(fig_tam_sam_som(corpus, "insect_feed", out_dir / "07_tam_sam_som.png"))
    # Frontier / maturity views (added with the frontier-ideas integration).
    paths.append(fig_frontier_landscape(corpus, out_dir / "08_frontier_landscape.png"))
    paths.append(fig_trl_readiness(corpus, out_dir / "09_trl_readiness.png"))
    paths.append(fig_market_composition(corpus, out_dir / "10_market_composition.png"))
    paths.append(
        fig_fermi_distribution(
            corpus, "acoustic_abatement_addressable", out_dir / "11_frontier_fermi.png"
        )
    )
    # Methods/analysis views (added with the comprehensive methods upgrade).
    paths.append(fig_leverage(corpus, out_dir / "12_capability_leverage.png"))
    paths.append(fig_risk_return(corpus, out_dir / "13_risk_return.png"))
    paths.append(fig_aggregate_mc(corpus, out_dir / "14_aggregate_mc.png"))
    paths.append(fig_cagr_vs_logistic(corpus, "insect_feed", out_dir / "15_cagr_vs_logistic.png"))
    paths.append(fig_sector_risk_heatmap(corpus, out_dir / "16_risk_heatmap.png"))
    paths.append(
        fig_fermi_correlation_bands(
            corpus, "feed_protein_displaceable", out_dir / "17_fermi_correlation_bands.png"
        )
    )
    # Provenance dashboard (added with the scholarship-grounding pass).
    paths.append(fig_provenance(corpus, out_dir / "18_provenance.png"))
    # Methods/visualization-depth pass (business-plan + portfolio analytics).
    paths.append(fig_business_plan_comparison(corpus, out_dir / "19_business_plan_comparison.png"))
    paths.append(fig_payback_curves(corpus, out_dir / "20_payback_curves.png"))
    paths.append(fig_sector_attractiveness(corpus, out_dir / "21_sector_attractiveness.png"))
    paths.append(fig_growth_waterfall(corpus, out_dir / "22_growth_waterfall.png"))
    paths.append(fig_aggregate_scenario_fan(corpus, out_dir / "23_aggregate_scenario_fan.png"))
    # Business-plan analytics added with no prior figure: sensitivity, terminal-value
    # bracket, overlap waterfall, and reinvestment-honest return.
    paths.append(fig_npv_discount_sensitivity(corpus, out_dir / "24_npv_discount_sensitivity.png"))
    paths.append(fig_terminal_value_bracket(corpus, out_dir / "25_terminal_value_bracket.png"))
    paths.append(fig_tam_overlap_waterfall(corpus, out_dir / "26_tam_overlap_waterfall.png"))
    paths.append(fig_mirr_vs_irr(corpus, out_dir / "27_mirr_vs_irr.png"))
    # Intelligent-additions pass: experience-curve parity + scenario expected value.
    paths.append(
        fig_experience_curve(corpus, "insect_feed_meal", out_dir / "28_experience_curve.png")
    )
    paths.append(fig_scenario_expected_value(corpus, out_dir / "29_scenario_expected_value.png"))
    # E5 comprehensive pass: saturation timing + capability reach.
    paths.append(fig_time_to_tam_saturation(corpus, out_dir / "30_time_to_tam_saturation.png"))
    paths.append(fig_capability_reach(corpus, out_dir / "31_capability_reach.png"))
    # Methods closure: the corpus-level CAGR sensitivity described in §11.4.
    paths.append(
        fig_aggregate_cagr_sensitivity(corpus, out_dir / "32_aggregate_cagr_sensitivity.png")
    )
    paths.append(fig_mc_convergence(corpus, out_dir / "33_mc_convergence.png"))
    paths.append(fig_evidence_quality(corpus, out_dir / "34_evidence_quality.png"))
    paths.append(fig_milestone_timeline(corpus, out_dir / "35_milestone_timeline.png"))
    # Biomimetics register views: morphology-to-capability transfer + scaling bounds.
    paths.append(fig_biomimetic_transfer(corpus, out_dir / "36_biomimetic_transfer.png"))
    paths.append(fig_physical_scaling_bounds(corpus, out_dir / "37_physical_scaling_bounds.png"))
    return paths
