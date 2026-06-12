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

The PUBLIC API is stable: ``FIGURE_CAPTIONS`` (registry), ``list_of_figures_markdown``,
``render_all`` (registry-driven numbers/filenames), and every individually-named
``fig_*`` function remain importable with unchanged signatures.
"""

from __future__ import annotations

import os
import textwrap
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless
import matplotlib.patheffects as pe  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch  # noqa: E402

from . import analysis as an  # noqa: E402
from . import business_plan as bp  # noqa: E402
from . import learning_curve as lc  # noqa: E402
from . import tech_tree as tt  # noqa: E402
from . import visualization_scholarship as vs  # noqa: E402
from .corpus import EntoTechCorpus  # noqa: E402
from .evidence import EvidenceRecord  # noqa: E402
from .methodology import BASE_YEAR  # noqa: E402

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
    "qa": "QA",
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


def _category_legend(
    ax: plt.Axes,
    entries: Sequence[tuple[str, str]],
    *,
    loc: str = "lower right",
    fontsize: int = 12,
    framealpha: float = 0.95,
):
    """Add a swatch legend from ``(color, label)`` pairs (replaces inline Patch lists)."""
    from matplotlib.patches import Patch

    handles = [Patch(color=color, label=label) for color, label in entries]
    return ax.legend(handles=handles, loc=loc, fontsize=fontsize, framealpha=framealpha)


def _text_halo(linewidth: float = 3.0) -> list[pe.AbstractPathEffect]:
    """White stroke for labels drawn over colored marks."""
    return [pe.withStroke(linewidth=linewidth, foreground="white")]


def _annotate_point_label(
    ax: plt.Axes,
    label: str,
    xy: tuple[float, float],
    *,
    xytext: tuple[float, float],
    fontsize: float = 9.5,
    ha: str = "center",
    va: str = "center",
    leader: bool = False,
) -> None:
    """Place a readable scatter/bubble label with optional leader line."""
    ax.annotate(
        label,
        xy,
        textcoords="offset points",
        xytext=xytext,
        ha=ha,
        va=va,
        fontsize=fontsize,
        fontweight="bold",
        path_effects=_text_halo(3.2),
        arrowprops=({"arrowstyle": "-", "color": "#777777", "lw": 0.85} if leader else None),
        clip_on=False,
        zorder=6,
    )


def _wrap_label(label: str, width: int | None) -> str:
    """Wrap long tick labels while preserving explicit newlines."""
    if width is None:
        return label
    lines: list[str] = []
    for part in label.splitlines():
        lines.extend(textwrap.wrap(part, width=width, break_long_words=False) or [""])
    return "\n".join(lines)


# Provenance watermark stamped on EVERY figure so the provenance posture survives
# into the rendered artifacts people circulate (not just the source YAML).
PROVENANCE_FOOTER = (
    "Mixed-provenance corpus: load-bearing anchors sourced (FACT), nascent-niche "
    "figures triangulated (ESTIMATE); tags in data/*.yaml, cites in 99_references.md. "
    "Figure manifest records source keys/type mix. Not investment advice."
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
    fig.savefig(
        path,
        bbox_inches="tight",
        metadata={
            "Software": "EntoTech figure registry",
            "Description": PROVENANCE_FOOTER,
        },
    )
    plt.close(fig)
    return path


def _add_bubble_size_legend(
    ax: plt.Axes,
    max_musd: float,
    area_fn: Callable[[float], float],
    *,
    loc: str = "lower right",
    title: str = "2024 market",
) -> None:
    """Add a reference-bubble size key so the bubble-area channel is quantitative.

    ``area_fn`` maps a market value (USD millions) to scatter marker area ``s``;
    the same function the figure used to size its bubbles. Reference bubbles are
    placed at a small/medium/large fraction of the largest market in the figure.
    """
    from matplotlib.lines import Line2D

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
            markersize=(area_fn(v) ** 0.5) / 2.2,
            label=_fmt_b(v),
        )
        for v in ref_musd
    ]
    legend = ax.legend(
        handles=handles,
        loc=loc,
        title=title,
        fontsize=10,
        labelspacing=1.6,
        borderpad=1.0,
        handletextpad=1.4,
        framealpha=0.92,
    )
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
    legend_loc: str = "lower right"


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
    legend_loc: str = "upper left"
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
        # (matching the aggregate fan / Fig 17). Without the /1000 inside _fmt_b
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
    xtick_fontsize: int = 10
    tick_label_wrap: int | None = None
    y_margin: float = 0.08
    ylim_top_frac: float | None = None  # set explicit ylim (0, open_b * frac) when given
    step_label_fontsize: int = 9


@dataclass(frozen=True)
class FigureEntry:
    """Canonical manuscript/rendering metadata for one generated figure."""

    number: int
    slug: str
    caption: str
    alt_text: str
    section: str
    role: str
    renderer_key: str

    @property
    def filename(self) -> str:
        """Registry-controlled PNG filename."""
        return f"{self.number:02d}_{self.slug}.png"


@dataclass(frozen=True)
class GraphicalAbstractSpec:
    """Engine-bound values drawn in the cover graphical abstract."""

    sectors_count: int
    frontier_sector_count: int
    frontier_subsector_count: int
    evidence_records_count: int
    official_source_count: int
    peer_reviewed_source_count: int
    filing_source_count: int
    program_report_source_count: int
    trade_report_source_count: int
    fact_record_count: int
    estimate_record_count: int
    evidence_topic_count: int
    newest_checked_label: str
    tech_tree_nodes: int
    tech_tree_edges: int
    market_2024_b: float
    market_2035_base_b: float
    market_2035_tam_capped_b: float
    revised_recalibration_count: int
    held_recalibration_count: int
    body_figure_count: int


@dataclass(frozen=True)
class MethodFigureMapSpec:
    """Rows drawn in the method-validation map."""

    rows: tuple[an.MethodValidationRow, ...]


@dataclass(frozen=True)
class VisualCoverageMatrixSpec:
    """Cells drawn in the visual QA matrix."""

    sections: tuple[str, ...]
    method_rows: tuple[an.MethodValidationRow, ...]
    coverage_rows: tuple[an.MethodLaneCoverageRow, ...]
    cell_numbers: tuple[tuple[tuple[int, ...], ...], ...]


@dataclass(frozen=True)
class StatisticalVisualizationAuditSpec:
    """Rows and boolean disclosure matrix drawn in the statistical visual audit."""

    rows: tuple[an.StatisticalVisualizationAuditRow, ...]
    columns: tuple[str, ...]
    values: tuple[tuple[bool, ...], ...]


@dataclass(frozen=True)
class VisualizationScholarshipMatrixSpec:
    """Source ledger rows and disclosure-channel matrix drawn in Figure 42."""

    rows: tuple[vs.VisualizationScholarshipRecord, ...]
    channels: tuple[str, ...]
    columns: tuple[str, ...]
    values: tuple[tuple[bool, ...], ...]
    source_type_counts: tuple[tuple[str, int], ...]
    newest_checked_date: str


@dataclass(frozen=True)
class VisualizationScholarshipStandardCoverageSpec:
    """Standard-coverage rows drawn in Figure 43."""

    rows: tuple[an.VisualizationScholarshipStandardRow, ...]
    standards: tuple[str, ...]
    source_counts: tuple[int, ...]
    channel_counts: tuple[int, ...]
    source_keys: tuple[tuple[str, ...], ...]
    newest_checked_date: str


@dataclass(frozen=True)
class StatisticalVisualizationLaneStrengthSpec:
    """Lane-level scholarship strength rows drawn in Figure 44."""

    rows: tuple[an.StatisticalVisualizationLaneStrengthRow, ...]
    lanes: tuple[str, ...]
    source_counts: tuple[int, ...]
    standard_counts: tuple[int, ...]
    weakest_channel_counts: tuple[int, ...]


@dataclass(frozen=True)
class VisualizationDisclosureChannelDepthSpec:
    """Disclosure-channel source/standard/lane depth drawn in Figure 45."""

    rows: tuple[an.VisualizationDisclosureChannelSummaryRow, ...]
    channels: tuple[str, ...]
    source_counts: tuple[int, ...]
    standard_counts: tuple[int, ...]
    lane_counts: tuple[int, ...]
    lanes: tuple[tuple[str, ...], ...]


@dataclass(frozen=True)
class VisualizationScholarshipGapPrioritySpec:
    """Residual visualization-scholarship gap priorities drawn in Figure 46."""

    rows: tuple[an.VisualizationScholarshipGapPriorityRow, ...]
    live_rows: tuple[an.VisualizationScholarshipGapPriorityRow, ...]
    min_sources: int
    min_channels: int
    source_count: int
    standard_count: int
    three_source_standard_count: int
    two_source_floor_standard_count: int
    four_source_standard_count: int
    three_source_floor_standard_count: int
    five_source_standard_count: int
    four_source_floor_standard_count: int
    source_type_counts: tuple[tuple[str, int], ...]
    newest_checked_date: str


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
    tick_labels = [_wrap_label(label, spec.tick_label_wrap) for label in labels]
    ax.set_xticklabels(
        tick_labels,
        rotation=spec.xtick_rotation,
        ha="right",
        fontsize=spec.xtick_fontsize,
    )
    if spec.ylim_top_frac is not None:
        ax.set_ylim(0, spec.open_b * spec.ylim_top_frac)
    return _save(fig, path)


# Canonical figure registry. FigureEntry is now the source of truth;
# FIGURE_CAPTIONS is retained below only as a compatibility view.
def _caption_to_alt(caption: str) -> str:
    """Derive a compact, nonempty alt text fallback from a registry caption."""
    first_sentence = caption.split(". ", 1)[0].strip()
    return first_sentence.rstrip(".") + "."


def _entry(
    number: int,
    slug: str,
    caption: str,
    section: str,
    role: str,
    renderer_key: str,
) -> FigureEntry:
    """Construct one figure registry row with the compatibility filename convention."""
    return FigureEntry(
        number=number,
        slug=slug,
        caption=caption,
        alt_text=_caption_to_alt(caption),
        section=section,
        role=role,
        renderer_key=renderer_key,
    )


COVER_FIGURE_ENTRY = FigureEntry(
    number=0,
    slug="graphical_abstract",
    caption=(
        "Cover graphical abstract: an evidence-to-engine-to-decision flow diagram "
        "composes source governance, the configurable corpus, tested analytical engines, "
        "and decision outputs in one cover view. It signals before the body begins that "
        "EntoTech is a diligence framework, not a single market-size assertion."
    ),
    alt_text=(
        "Graphical abstract showing evidence anchors flowing through the EntoTech corpus "
        "and analytical engines into decision outputs."
    ),
    section="cover",
    role="graphical_abstract",
    renderer_key="graphical_abstract",
)


# Public canonical registry. FIGURE_CAPTIONS below is a compatibility view for
# build_manuscript.py and older tests; new code should prefer FIGURE_ENTRIES.
FIGURE_ENTRIES: tuple[FigureEntry, ...] = (
    _entry(
        1,
        "executive_visual_summary",
        "Executive synthesis dashboard: metric tiles, growth contributors, and risk/return "
        "positioning show the reader the core decision before the details. The visual answer "
        "is that EntoTech is not one market: current size, growth contribution, and diligence "
        "risk point to different sectors.",
        "00_executive_summary",
        "executive_synthesis",
        "executive_visual_summary",
    ),
    _entry(
        2,
        "provenance",
        "Provenance dashboard: corpus metric tags and per-sector confidence mixes expose how "
        "much of the analysis is externally anchored, estimated, or model-derived. The reader "
        "can see the evidence posture before trusting the downstream figures.",
        "02_methodology",
        "provenance",
        "provenance",
    ),
    _entry(
        3,
        "evidence_maturity_matrix",
        "Evidence maturity matrix: sector TRL, evidence uncertainty, and market size are shown "
        "in one view. The strongest diligence candidates combine large markets, higher TRL, "
        "and lower evidence uncertainty; frontier opportunities visibly move in the opposite "
        "corner.",
        "02_methodology",
        "provenance",
        "evidence_maturity_matrix",
    ),
    _entry(
        4,
        "methods_figure_map",
        "Validated methods-to-figure map: manuscript decision lanes are mapped to engine "
        "methods, tested data inputs, figure ranges, and regression-test families. This "
        "makes the figure suite a traceable computational argument rather than a loose "
        "gallery.",
        "02_methodology",
        "method_map",
        "methods_figure_map",
    ),
    _entry(
        5,
        "tam_overlap_bridge",
        "Gross-to-net bridge: headline 2024 market size is shown beside the de-duplicated "
        "market and the pairwise overlap deductions. The net adjustment is auditable without "
        "letting small deductions disappear on a large aggregate axis.",
        "03_sector_landscape",
        "landscape",
        "tam_overlap_bridge",
    ),
    _entry(
        6,
        "sector_market_bar",
        "Horizontal bars rank sectors by 2024 market size. The chart answers which markets are "
        "large today, while later growth views show why today's ranking is not the same as "
        "tomorrow's expansion priority.",
        "03_sector_landscape",
        "landscape",
        "sector_market_bar",
    ),
    _entry(
        7,
        "frontier_landscape",
        "Readiness-colored market bars separate established sectors from frontier sectors while "
        "retaining 2024 market size. The encoding prevents large but mature markets and tiny "
        "speculative markets from being interpreted on size alone.",
        "03_sector_landscape",
        "landscape",
        "frontier_landscape",
    ),
    _entry(
        8,
        "market_composition_pareto",
        "Market-composition Pareto view: sorted market-share bars and a cumulative-share curve "
        "replace the old treemap. The portfolio is visibly concentrated, with the frontier "
        "mostly outside today's dominant revenue base.",
        "03_sector_landscape",
        "landscape",
        "market_composition",
    ),
    _entry(
        9,
        "landscape_bubble",
        "Bubble plot of CAGR versus technology-readiness level, with bubble area showing 2024 "
        "market size. The plot separates mature cash bases, scalable near-term growers, and "
        "low-readiness frontier bets.",
        "03_sector_landscape",
        "landscape",
        "landscape_bubble",
    ),
    _entry(
        10,
        "capability_dependency_map",
        "Capability dependency map: tech-tree depth, TRL, and downstream reach are combined "
        "with a companion reach ranking. The redesign answers which upstream capabilities gate "
        "the most downstream optionality without forcing the reader through a crowded DAG.",
        "05_tech_tree",
        "capability",
        "tech_tree",
    ),
    _entry(
        11,
        "capability_leverage",
        "Capability leverage bars rank tech-tree nodes by sectors unlocked and annotate "
        "betweenness. Foundational nodes are portfolio bottlenecks because one delay propagates "
        "through many downstream opportunities.",
        "05_tech_tree",
        "capability",
        "capability_leverage",
    ),
    _entry(
        12,
        "capability_reach",
        "Capability reach bars rank the top tech-tree nodes by transitive descendant count. "
        "This is the simpler reach-only view that makes the platform leverage claim directly "
        "auditable.",
        "05_tech_tree",
        "capability",
        "capability_reach",
    ),
    _entry(
        13,
        "fermi_tornado",
        "Fermi tornado chart ranks factor swings for the insect-feed revenue estimate. The "
        "binding uncertainty is adoption and substitution behavior, so diligence effort should "
        "move there before polishing point estimates.",
        "06_fermi_estimation",
        "uncertainty",
        "fermi_tornado",
    ),
    _entry(
        14,
        "fermi_distribution",
        "Seeded Monte-Carlo distribution of the insect-feed Fermi estimate shows percentile "
        "markers and the long upper tail created by multiplying uncertain factors. The point "
        "estimate is a summary of a distribution, not the claim itself.",
        "06_fermi_estimation",
        "uncertainty",
        "fermi_distribution",
    ),
    _entry(
        15,
        "fermi_correlation_bands",
        "Independent and perfectly correlated Fermi bands bracket the same estimate. Showing "
        "both makes factor-correlation risk explicit instead of hiding it inside one invented "
        "uncertainty width.",
        "06_fermi_estimation",
        "uncertainty",
        "fermi_correlation_bands",
    ),
    _entry(
        16,
        "experience_curve",
        "Experience curve for insect-meal cost-down plots modeled unit cost against the fishmeal "
        "benchmark. The figure answers when price parity arrives under the stated learning "
        "rate, not whether parity is assumed.",
        "06_fermi_estimation",
        "uncertainty",
        "experience_curve",
    ),
    _entry(
        17,
        "aggregate_scenario_fan",
        "Aggregate scenario fan sums sector bear, base, and bull paths to 2035 with no "
        "diversification credit. It is the correlated-scenario bracket for the total corpus, "
        "useful as the honest wide case.",
        "07_market_projections",
        "projection",
        "aggregate_scenario_fan",
    ),
    _entry(
        18,
        "projection_fan",
        "Insect-feed projection fan shows bear, base, and bull paths against the sector's TAM "
        "ceiling. The band is growth-rate scenario risk, and the ceiling exposes where simple "
        "compounding stops being plausible.",
        "07_market_projections",
        "projection",
        "projection_fan",
    ),
    _entry(
        19,
        "tam_sam_som",
        "TAM/SAM/SOM funnel for insect feed sizes the addressable tiers in one proportional "
        "view. A narrow SOM against a large SAM marks a penetration problem, not a small "
        "market.",
        "07_market_projections",
        "projection",
        "tam_sam_som",
    ),
    _entry(
        20,
        "aggregate_mc",
        "Aggregate Monte-Carlo distribution samples every sector's CAGR and overlays the "
        "deterministic base point. The resulting band is the diversified uncertainty view, "
        "narrower than the fully correlated scenario fan.",
        "07_market_projections",
        "projection",
        "aggregate_mc",
    ),
    _entry(
        21,
        "cagr_vs_logistic",
        "CAGR versus logistic adoption curves for insect feed reveal model-choice risk. The "
        "gap between unconstrained compounding and saturating adoption is the part a single "
        "headline forecast hides.",
        "07_market_projections",
        "projection",
        "cagr_vs_logistic",
    ),
    _entry(
        22,
        "scenario_expected_value",
        "Scenario expected-value bars place bear, base, and bull aggregates beside their "
        "probability-weighted mean. The modal base case and the distribution mean are separate "
        "quantities and should not be conflated.",
        "07_market_projections",
        "projection",
        "scenario_expected_value",
    ),
    _entry(
        23,
        "time_to_tam_saturation",
        "Time-to-saturation bars show when each sector's logistic path first nears its TAM "
        "ceiling. Early saturation flags markets whose upside is bounded even when CAGR inputs "
        "look attractive.",
        "07_market_projections",
        "projection",
        "time_to_tam_saturation",
    ),
    _entry(
        24,
        "business_plan_comparison",
        "Business-plan comparison uses shared venture rows across NPV, IRR, and payback panels. "
        "The redesign keeps labels readable and shows that capital-light mature plans can beat "
        "higher-growth but slower, heavier ramps.",
        "08_business_plans",
        "venture",
        "business_plan_comparison",
    ),
    _entry(
        25,
        "payback_curves",
        "Cumulative cash-flow curves show how long each venture stays underwater and when it "
        "crosses breakeven. Payback timing is visible as a liquidity-risk shape, not only a "
        "table cell.",
        "08_business_plans",
        "venture",
        "payback_curves",
    ),
    _entry(
        26,
        "terminal_value_bracket",
        "Terminal-value bracket bars span each venture's truncated NPV floor to its continuing-"
        "value ceiling. Ventures that straddle zero are decisions about terminal-value belief, "
        "not clear accepts or rejects.",
        "08_business_plans",
        "venture",
        "terminal_value_bracket",
    ),
    _entry(
        27,
        "mirr_vs_irr",
        "IRR and MIRR bars compare headline return with reinvestment-honest return. MIRR is the "
        "necessary companion when interim cash cannot realistically be reinvested at the IRR.",
        "08_business_plans",
        "venture",
        "mirr_vs_irr",
    ),
    _entry(
        28,
        "npv_discount_sensitivity",
        "NPV sensitivity curves show each venture's value across discount rates with the zero "
        "hurdle visible. Steeper curves mark plans whose decision flips under modest cost-of-"
        "capital changes.",
        "08_business_plans",
        "venture",
        "npv_discount_sensitivity",
    ),
    _entry(
        29,
        "trl_readiness",
        "Capability-readiness histogram counts tech-tree nodes by TRL and highlights the "
        "frontier band. It shows whether the portfolio is constrained by a few low-readiness "
        "gates or broadly mature foundations.",
        "10_frontier_technologies",
        "frontier",
        "trl_readiness",
    ),
    _entry(
        30,
        "frontier_fermi",
        "Frontier Fermi distribution for acoustic/EMF abatement displays the uncertainty width "
        "of a speculative market hypothesis. The width is the point: adoption is unvalidated, "
        "so the output is a diligence agenda.",
        "10_frontier_technologies",
        "frontier",
        "frontier_fermi",
    ),
    _entry(
        31,
        "risk_return",
        "Risk/return scatter plots composite risk against CAGR with market-size bubbles. The "
        "view separates attractive near-term sectors from frontier bets whose upside rides on "
        "high uncertainty.",
        "11_portfolio_and_capital_allocation",
        "portfolio",
        "risk_return",
    ),
    _entry(
        32,
        "risk_heatmap",
        "Risk heatmap aligns return, maturity risk, confidence risk, and composite risk by "
        "sector. Separate return and risk scales keep green meaning better in both panels.",
        "11_portfolio_and_capital_allocation",
        "portfolio",
        "risk_heatmap",
    ),
    _entry(
        33,
        "sector_attractiveness",
        "Sector-attractiveness bars rank the tunable return-versus-risk score and annotate "
        "CAGR and risk. The chart is a triage ordering that makes the weighting visible rather "
        "than an absolute investment verdict.",
        "11_portfolio_and_capital_allocation",
        "portfolio",
        "sector_attractiveness",
    ),
    _entry(
        34,
        "growth_waterfall",
        "Growth waterfall steps from the 2024 aggregate market through each sector's modeled "
        "2035 contribution. The visual shows whether the portfolio's expansion is broad-based "
        "or concentrated in a few assumptions.",
        "11_portfolio_and_capital_allocation",
        "portfolio",
        "growth_waterfall",
    ),
    _entry(
        35,
        "aggregate_cagr_sensitivity",
        "Aggregate CAGR sensitivity ranks sectors by the 2035 market impact of a one-point "
        "CAGR surprise. The largest sensitivity drivers are the assumptions the total forecast "
        "rides on most.",
        "11_portfolio_and_capital_allocation",
        "portfolio",
        "aggregate_cagr_sensitivity",
    ),
    _entry(
        36,
        "source_freshness_heatmap",
        "Source-freshness heatmap crosses sectors with evidence topics and encodes "
        "whether each cell has no support, weak support, moderate current support, or "
        "strong current official, filing, or peer-reviewed support. The figure turns source "
        "governance into a diligence surface instead of leaving it in footnotes.",
        "09_risk_and_diligence",
        "source_governance",
        "source_freshness_heatmap",
    ),
    _entry(
        37,
        "source_mix_audit",
        "Source-mix audit uses stacked bars by source type, topic-depth bars colored by "
        "the strongest source available, and a sector residual-gap worklist with "
        "strong-source counts. It shows where the register relies on official, filing, "
        "peer-reviewed, program, or trade evidence and where the next source pass should focus.",
        "09_risk_and_diligence",
        "source_governance",
        "evidence_source_mix",
    ),
    _entry(
        38,
        "recalibration_delta",
        "Horizontal bar chart ranks source-refreshed recalibration deltas from prior "
        "seed values to the live corpus. It makes optimism reductions and held "
        "speculative values visible, so value changes are not hidden inside YAML diffs.",
        "09_risk_and_diligence",
        "source_governance",
        "recalibration_delta",
    ),
    _entry(
        39,
        "frontier_diligence_ladder",
        "Frontier-diligence ladder ranks frontier sectors, subsectors, and low-readiness "
        "capabilities by gates cleared across source records, market confidence, TRL, "
        "field/regulatory evidence, and revenue artifact definition. The next missing "
        "gate is visible, so speculative upside becomes a concrete worklist.",
        "10_frontier_technologies",
        "frontier",
        "frontier_diligence_ladder",
    ),
    _entry(
        40,
        "visual_coverage_matrix",
        "Visual method-coverage matrix maps every figure number to its manuscript section "
        "and validated method lane. Row labels quantify the figure, engine-method, and "
        "regression-test coverage behind each lane, so the figure answers whether the "
        "visual argument is balanced across the tested engines for provenance, landscape, "
        "uncertainty, venture economics, frontier science, source governance, and "
        "portfolio decisions.",
        "12_conclusion",
        "visual_qa",
        "visual_coverage_matrix",
    ),
    _entry(
        41,
        "statistical_visualization_audit",
        "Statistical visualization audit heatmap scores each validated method lane against "
        "magnitude context, range or distribution disclosure, sensitivity/comparator context, "
        "source provenance, and method/test binding. The figure makes the visualization "
        "scholarship operational: uncertainty-bearing lanes are expected to show ranges, "
        "decision lanes are expected to show comparisons, and every lane remains tied to "
        "validated engine methods.",
        "12_conclusion",
        "visual_qa",
        "statistical_visualization_audit",
    ),
    _entry(
        42,
        "visualization_scholarship_matrix",
        "Visualization scholarship provenance matrix maps each statistical-graphics source "
        "to the disclosure channels it governs: magnitude context, range or distribution "
        "disclosure, sensitivity/comparator context, source provenance, and method/test "
        "binding. The matrix shows that the final visual-audit figure is backed by a "
        "validated source ledger rather than a hand-maintained citation list.",
        "12_conclusion",
        "visual_qa",
        "visualization_scholarship_matrix",
    ),
    _entry(
        43,
        "visualization_standard_coverage",
        "Visualization standard-coverage bars rank each statistical-graphics "
        "standard by the number of validated sources supporting it, while compact "
        "labels show disclosure-channel breadth and representative source keys "
        "(full source-key lists remain in the figure manifest). "
        "The chart turns the visualization-scholarship ledger into an auditable "
        "standards worklist, showing where perception, uncertainty, distribution, "
        "estimation, inference, grammar, validation, and color-accessibility "
        "principles are broadly or narrowly supported.",
        "12_conclusion",
        "visual_qa",
        "visualization_standard_coverage",
    ),
    _entry(
        44,
        "statistical_visualization_lane_strength",
        "Statistical visualization lane-strength bars quantify how many validated "
        "visualization-scholarship sources and standards support each method lane's "
        "active disclosure channels. Labels expose the weakest source-backed channel "
        "per lane, making it clear where a figure lane is broad, narrow, or dependent "
        "on a comparatively thin statistical-graphics obligation.",
        "12_conclusion",
        "visual_qa",
        "statistical_visualization_lane_strength",
    ),
    _entry(
        45,
        "visualization_disclosure_channel_depth",
        "Visualization disclosure-channel depth chart compares each statistical "
        "disclosure channel by validated source count, visualization-standard count, "
        "and active method-lane count. The grouped bars make clear which channels "
        "are citation-rich, which channels are broadly used across the manuscript, "
        "and where future scholarship should strengthen the visual argument.",
        "12_conclusion",
        "visual_qa",
        "visualization_disclosure_channel_depth",
    ),
    _entry(
        46,
        "visualization_scholarship_gap_priority",
        "Visualization scholarship gap-priority audit ranks any statistical-graphics "
        "standards whose source or disclosure-channel support falls below the tested "
        "thresholds. When all configured thresholds are cleared, it renders a "
        "no-live-gap monitor with source-depth counters instead of inventing a queue. "
        "The score and state are generated from the visualization-scholarship ledger "
        "without changing market values.",
        "12_conclusion",
        "visual_qa",
        "visualization_scholarship_gap_priority",
    ),
)

RENDERED_FIGURE_ENTRIES: tuple[FigureEntry, ...] = (COVER_FIGURE_ENTRY, *FIGURE_ENTRIES)

FIGURE_CAPTIONS: dict[int, tuple[str, str]] = {
    entry.number: (f"{entry.number:02d}_{entry.slug}", entry.caption) for entry in FIGURE_ENTRIES
}


def figure_entry_by_slug(slug: str) -> FigureEntry:
    """Return a registry row by bare slug or numbered slug."""
    normalized = slug.removesuffix(".png")
    if len(normalized) > 3 and normalized[:2].isdigit() and normalized[2] == "_":
        normalized = normalized[3:]
    for entry in FIGURE_ENTRIES:
        if entry.slug == normalized:
            return entry
    raise KeyError(slug)


def expected_figure_filenames() -> list[str]:
    """Return the exact PNG set expected after a complete render."""
    return [entry.filename for entry in RENDERED_FIGURE_ENTRIES]


def list_of_figures_markdown() -> str:
    """Render the manuscript List of Figures from the canonical registry."""
    lines = [
        "# List of Figures",
        "",
        "| # | Section | Role | Figure |",
        "| --- | --- | --- | --- |",
    ]
    for entry in FIGURE_ENTRIES:
        lines.append(
            f"| Figure {entry.number} | `{entry.section}` | `{entry.role}` | {entry.caption} |"
        )
    return "\n".join(lines) + "\n"


def corpus_source_keys(corpus: EntoTechCorpus) -> tuple[str, ...]:
    """Return stable source keys attached to the evidence register."""
    return tuple(sorted({record.source_key for record in corpus.evidence_records}))


def figure_provenance_payload(entry: FigureEntry, corpus: EntoTechCorpus) -> dict[str, object]:
    """Return artifact-level source metadata for one rendered figure.

    Every generated figure is derived from the same corpus and evidence register.
    The manifest stores this payload per row so a circulated PNG can be audited
    back to the exact source-key set, source-type mix, and source-check horizon
    that were current at render time.
    """
    source_type_counts = Counter(record.source_type for record in corpus.evidence_records)
    tag_counts = Counter(record.tag for record in corpus.evidence_records)
    checked_dates = [record.checked_date for record in corpus.evidence_records]
    source_keys = corpus_source_keys(corpus)
    recalibration_rows = an.recalibration_decision_table(corpus)
    visualization_scholarship_rows = an.visualization_scholarship_rows()
    visualization_scholarship_keys = tuple(row.key for row in visualization_scholarship_rows)
    visualization_checked_dates = [row.checked_date for row in visualization_scholarship_rows]
    visualization_source_type_counts = Counter(
        row.source_type for row in visualization_scholarship_rows
    )
    return {
        "source_basis": "evidence_register",
        "source_scope": "cover_and_full_corpus" if entry.number == 0 else "full_corpus",
        "source_keys": source_keys,
        "source_key_count": len(source_keys),
        "source_type_counts": dict(sorted(source_type_counts.items())),
        "tag_counts": dict(sorted(tag_counts.items())),
        "evidence_topic_count": len({record.topic for record in corpus.evidence_records}),
        "recalibration_decision_count": len(recalibration_rows),
        "recalibrated_metric_count": sum(
            1 for row in recalibration_rows if row.decision == "revised"
        ),
        "held_recalibration_count": sum(1 for row in recalibration_rows if row.decision == "held"),
        "newest_checked_date": max(checked_dates).isoformat() if checked_dates else None,
        "oldest_checked_date": min(checked_dates).isoformat() if checked_dates else None,
        "visualization_scholarship_keys": visualization_scholarship_keys,
        "visualization_scholarship_count": len(visualization_scholarship_keys),
        "visualization_scholarship_source_type_counts": dict(
            sorted(visualization_source_type_counts.items())
        ),
        "visualization_scholarship_newest_checked_date": (
            max(visualization_checked_dates).isoformat() if visualization_checked_dates else None
        ),
    }


# --------------------------------------------------------------------------- #
# Public figure functions.
# --------------------------------------------------------------------------- #
def _build_graphical_abstract_spec(corpus: EntoTechCorpus) -> GraphicalAbstractSpec:
    """Build the cover graphical abstract spec from corpus and registry values."""
    avt = an.aggregate_vs_tam(corpus)
    source_counts = Counter(record.source_type for record in corpus.evidence_records)
    tag_counts = Counter(record.tag for record in corpus.evidence_records)
    checked_dates = [record.checked_date for record in corpus.evidence_records]
    recalibration_rows = an.recalibration_decision_table(corpus)
    frontier_subsectors = [
        sub
        for sector in corpus.sectors
        for sub in sector.subsectors
        if sector.frontier or sub.market_size_2024_metric.provenance.confidence == "speculative"
    ]
    return GraphicalAbstractSpec(
        sectors_count=len(corpus.sectors),
        frontier_sector_count=len(corpus.frontier_sectors()),
        frontier_subsector_count=len(frontier_subsectors),
        evidence_records_count=len(corpus.evidence_records),
        official_source_count=sum(
            1 for record in corpus.evidence_records if record.source_type == "official"
        ),
        peer_reviewed_source_count=sum(
            1 for record in corpus.evidence_records if record.source_type == "peer_reviewed"
        ),
        filing_source_count=sum(
            1 for record in corpus.evidence_records if record.source_type == "filing"
        ),
        program_report_source_count=source_counts["program_report"],
        trade_report_source_count=source_counts["trade_report"],
        fact_record_count=tag_counts["FACT"],
        estimate_record_count=tag_counts["ESTIMATE"],
        evidence_topic_count=len({record.topic for record in corpus.evidence_records}),
        newest_checked_label=max(checked_dates).strftime("%Y-%m-%d") if checked_dates else "n/a",
        tech_tree_nodes=corpus.tech_tree.number_of_nodes(),
        tech_tree_edges=corpus.tech_tree.number_of_edges(),
        market_2024_b=corpus.net_total_market_2024() / 1000,
        market_2035_base_b=corpus.total_market_2035_base() / 1000,
        market_2035_tam_capped_b=avt.tam_capped_total_musd / 1000,
        revised_recalibration_count=sum(
            1 for row in recalibration_rows if row.decision == "revised"
        ),
        held_recalibration_count=sum(1 for row in recalibration_rows if row.decision == "held"),
        body_figure_count=len(FIGURE_ENTRIES),
    )


def fig_graphical_abstract(corpus: EntoTechCorpus, path: Path) -> Path:
    """Cover graphical abstract: evidence anchors -> corpus engines -> decisions."""
    spec = _build_graphical_abstract_spec(corpus)
    df = corpus.summary_table().sort_values("market_2024_musd", ascending=False)
    sector_rows = list(df[["id", "sector", "market_2024_musd"]].itertuples(index=False, name=None))
    sector_short_labels = {
        "sericulture_biomaterials": "Sericulture & silk",
        "biocontrol": "Biocontrol",
        "managed_pollination": "Pollination services",
        "structural_pest_control": "Structural pest control",
        "insect_biomaterials": "Insect biomaterials",
        "insect_feed": "Insect feed",
        "vector_control_tech": "Vector control tech",
    }
    display_sector_rows = sector_rows[:7]
    tail_market = sum(row[2] for row in sector_rows[7:])
    if tail_market:
        display_sector_rows.append(("other", "Other sectors", tail_market))
    frontier_ids = {sector.id for sector in corpus.frontier_sectors()}

    fig = plt.figure(figsize=(17, 10))
    fig.set_layout_engine("none")
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_axis_off()
    fig.patch.set_facecolor("#fbfaf7")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)

    def rounded_box(
        xy: tuple[float, float],
        width: float,
        height: float,
        *,
        color: str,
        edge: str = "#222222",
        alpha: float = 1.0,
        radius: float = 0.025,
        lw: float = 1.5,
    ) -> FancyBboxPatch:
        box = FancyBboxPatch(
            xy,
            width,
            height,
            boxstyle=f"round,pad=0.012,rounding_size={radius}",
            facecolor=color,
            edgecolor=edge,
            linewidth=lw,
            alpha=alpha,
            transform=ax.transAxes,
        )
        ax.add_patch(box)
        return box

    def label(
        x: float,
        y: float,
        text: str,
        *,
        size: float = 12,
        weight: str = "normal",
        color: str = "#111111",
        ha: str = "center",
        va: str = "center",
        width: int | None = None,
    ) -> None:
        ax.text(
            x,
            y,
            _wrap_label(text, width),
            transform=ax.transAxes,
            fontsize=size,
            fontweight=weight,
            color=color,
            ha=ha,
            va=va,
            path_effects=(
                _text_halo(1.5) if color not in {"#111111", "#222222", "#333333"} else None
            ),
        )

    def arrow(
        start: tuple[float, float],
        end: tuple[float, float],
        color: str,
        rad: float = 0.0,
    ) -> None:
        ax.add_patch(
            FancyArrowPatch(
                start,
                end,
                transform=ax.transAxes,
                arrowstyle="-|>",
                mutation_scale=22,
                linewidth=2.2,
                color=color,
                connectionstyle=f"arc3,rad={rad}",
            )
        )

    label(
        0.5,
        0.942,
        "EntoTech Graphical Abstract",
        size=26,
        weight="bold",
        color="#111111",
    )
    label(
        0.5,
        0.902,
        "Evidence anchors flow through a configurable, tested corpus into diligence decisions",
        size=13,
        color="#444444",
    )

    # Left: source governance.
    rounded_box((0.045, 0.49), 0.255, 0.355, color="#eef6ee", edge="#4f8a57", lw=2.0)
    label(0.172, 0.808, "REAL-WORLD ANCHORS", size=13, weight="bold", color="#1b5e20")
    source_tiles = [
        ("records", f"{spec.evidence_records_count}", "#1b9e77"),
        ("topics", f"{spec.evidence_topic_count}", "#4f8a57"),
        ("official", f"{spec.official_source_count}", "#2c7fb8"),
        ("peer-reviewed", f"{spec.peer_reviewed_source_count}", "#7b3294"),
        (
            "filing+program",
            f"{spec.filing_source_count + spec.program_report_source_count}",
            "#d95f02",
        ),
        ("trade", f"{spec.trade_report_source_count}", "#666666"),
    ]
    for idx, (name, value, color) in enumerate(source_tiles):
        x = 0.066 + (idx % 2) * 0.122
        y = 0.715 - (idx // 2) * 0.075
        rounded_box((x, y), 0.105, 0.058, color="#ffffff", edge=color, radius=0.014, lw=1.6)
        label(x + 0.052, y + 0.036, value, size=15, weight="bold", color=color)
        label(x + 0.052, y + 0.013, name.upper(), size=7.0, weight="bold", color="#333333")
    label(
        0.172,
        0.535,
        (
            f"FACT {spec.fact_record_count} / ESTIMATE {spec.estimate_record_count}\n"
            f"latest check {spec.newest_checked_label}"
        ),
        size=8.9,
        weight="bold",
        color="#1b5e20",
        width=30,
    )
    label(
        0.172,
        0.500,
        "Source types, dates, and keys are retained in figure_manifest.json.",
        size=7.8,
        color="#333333",
        width=38,
    )

    # Center: corpus and analytical engines.
    rounded_box((0.355, 0.43), 0.29, 0.34, color="#fff7df", edge="#c27d00", lw=2.2)
    ax.add_patch(
        Circle(
            (0.5, 0.595),
            0.094,
            transform=ax.transAxes,
            facecolor="#ffffff",
            edgecolor="#c27d00",
            linewidth=2.2,
        )
    )
    label(0.5, 0.632, "CONFIGURABLE\nCORPUS", size=13.5, weight="bold", color="#5f3b00")
    label(
        0.5,
        0.578,
        (
            f"{spec.sectors_count} sectors\n"
            f"{spec.tech_tree_nodes} nodes / {spec.tech_tree_edges} links"
        ),
        size=11,
        weight="bold",
        color="#222222",
    )
    engines = [
        ("Fermi\nMonte Carlo", 0.425, 0.72, "#7570b3"),
        ("Projection\nbands", 0.575, 0.72, "#1f78b4"),
        ("Venture\neconomics", 0.425, 0.47, "#d95f02"),
        ("Risk + source\ngovernance", 0.575, 0.47, "#1b9e77"),
    ]
    for text, x, y, color in engines:
        rounded_box((x - 0.058, y - 0.028), 0.116, 0.056, color="#ffffff", edge=color, radius=0.014)
        label(x, y, text, size=8.7, weight="bold", color=color)

    # Right: decision outputs.
    rounded_box((0.70, 0.54), 0.255, 0.305, color="#eef2fb", edge="#2166ac", lw=2.0)
    label(0.827, 0.808, "DECISION SURFACES", size=13, weight="bold", color="#173b73")
    output_tiles = [
        ("2024 net", f"${spec.market_2024_b:.1f}B", "#444444"),
        ("2035 base", f"${spec.market_2035_base_b:.1f}B", "#2166ac"),
        ("2035 TAM cap", f"${spec.market_2035_tam_capped_b:.1f}B", "#1b9e77"),
        ("body figures", f"{spec.body_figure_count}", "#7b3294"),
    ]
    for idx, (name, value, color) in enumerate(output_tiles):
        x = 0.721 + (idx % 2) * 0.122
        y = 0.71 - (idx // 2) * 0.085
        rounded_box((x, y), 0.105, 0.062, color="#ffffff", edge=color, radius=0.014, lw=1.6)
        label(x + 0.052, y + 0.039, value, size=14, weight="bold", color=color)
        label(x + 0.052, y + 0.014, name.upper(), size=7.8, weight="bold", color="#333333")
    label(
        0.827,
        0.575,
        (
            f"{spec.frontier_sector_count} frontier sector, "
            f"{spec.frontier_subsector_count} frontier/speculative subsectors, "
            "and explicit gates before upside claims.\n"
            f"{spec.revised_recalibration_count} revised / "
            f"{spec.held_recalibration_count} held recalibration decisions."
        ),
        size=9.7,
        color="#333333",
        width=36,
    )

    arrow((0.302, 0.665), (0.354, 0.63), "#4f8a57", rad=-0.08)
    arrow((0.302, 0.585), (0.354, 0.57), "#4f8a57", rad=0.08)
    arrow((0.646, 0.63), (0.698, 0.665), "#2166ac", rad=0.08)
    arrow((0.646, 0.57), (0.698, 0.585), "#2166ac", rad=-0.08)
    label(0.329, 0.692, "source\nchecks", size=8.5, weight="bold", color="#4f8a57")
    label(0.671, 0.692, "ranked\ndecisions", size=8.5, weight="bold", color="#2166ac")

    # Bottom: sector spine as the landscape the framework spans.
    rounded_box((0.047, 0.125), 0.908, 0.21, color="#ffffff", edge="#bbbbbb", lw=1.2)
    label(0.5, 0.303, "CROSS-SECTOR LANDSCAPE", size=12.5, weight="bold", color="#333333")
    total = sum(row[2] for row in sector_rows)
    x = 0.068
    width_total = 0.864
    for sector_id, sector_name, market_musd in display_sector_rows:
        sector_label = sector_short_labels.get(str(sector_id), str(sector_name))
        frac = market_musd / total
        w = max(0.036, width_total * frac)
        color = (
            C_FRONTIER if sector_id in frontier_ids else PALETTE[len(sector_label) % len(PALETTE)]
        )
        rounded_box((x, 0.18), w, 0.078, color=color, edge="#ffffff", radius=0.008, lw=1.0)
        label(
            x + w / 2,
            0.219,
            _wrap_label(sector_label, 16),
            size=8.4,
            weight="bold",
            color="white",
            width=16,
        )
        x += w + 0.004
        if x > 0.93:
            break
    label(
        0.5,
        0.153,
        "Colored blocks are 2024 market-share weighted; frontier sectors use the red "
        "diligence color.",
        size=9.2,
        color="#555555",
    )

    label(
        0.5,
        0.067,
        "Cover figure generated from data/*.yaml and the same registry-tested renderer "
        "as the manuscript figures.",
        size=9.4,
        color="#555555",
    )
    return _save(fig, path)


def fig_executive_visual_summary(corpus: EntoTechCorpus, path: Path) -> Path:
    """One-page executive visual: scale, growth concentration, and diligence risk."""
    df = corpus.summary_table()
    growth_rows = an.growth_contribution(corpus)[:6]
    rr = an.sector_risk_return(corpus)
    frontier_ids = {s.id for s in corpus.frontier_sectors()}

    gross_b = corpus.total_market_2024() / 1000
    net_b = corpus.net_total_market_2024() / 1000
    base_2035_b = corpus.total_market_2035_base() / 1000
    largest = df.sort_values("market_2024_musd", ascending=False).iloc[0]
    fastest = df.sort_values("cagr", ascending=False).iloc[0]
    top_growth_share = (
        sum(r.growth_musd for r in growth_rows[:3]) / sum(r.growth_musd for r in growth_rows)
        if growth_rows
        else 0.0
    )

    fig = plt.figure(figsize=(16, 10))
    fig.set_layout_engine("none")
    gs = fig.add_gridspec(2, 2, height_ratios=[0.55, 1.0], width_ratios=[1.05, 0.95])
    ax0 = fig.add_subplot(gs[0, :])
    ax1 = fig.add_subplot(gs[1, 0])
    ax2 = fig.add_subplot(gs[1, 1])
    fig.subplots_adjust(left=0.08, right=0.97, top=0.88, bottom=0.13, hspace=0.36, wspace=0.28)
    fig.suptitle(
        "EntoTech Executive Visual Summary — Scale, Growth, and Diligence Risk",
        fontsize=18,
        fontweight="bold",
    )

    ax0.axis("off")
    tiles = [
        ("2024 gross", f"${gross_b:.1f}B", "sum before pairwise overlap deductions"),
        ("2024 net", f"${net_b:.1f}B", "de-duplicated sector overlap view"),
        ("2035 base", f"${base_2035_b:.1f}B", "engine-bound base-CAGR aggregate"),
        ("largest today", str(largest["sector"]), "current dollars are not the growth thesis"),
        (
            "fastest CAGR",
            str(fastest["sector"]),
            f"{fastest['cagr'] * 100:.0f}% modeled CAGR",
        ),
        (
            "top-3 growth share",
            f"{top_growth_share * 100:.0f}%",
            "concentration of modeled expansion",
        ),
    ]
    tile_h = 0.38
    for idx, (label, value, note) in enumerate(tiles):
        col = idx % 3
        tile_row = idx // 3
        x = 0.02 + col * 0.325
        y = 0.56 - tile_row * 0.45
        ax0.add_patch(
            plt.Rectangle((x, y), 0.295, tile_h, facecolor="#f7f7f7", edgecolor="#bbbbbb", lw=1.2)
        )
        ax0.text(
            x + 0.016,
            y + tile_h - 0.075,
            label.upper(),
            fontsize=10,
            fontweight="bold",
            color="#666",
        )
        ax0.text(
            x + 0.016,
            y + 0.205,
            _wrap_label(value, 22),
            fontsize=14,
            fontweight="bold",
            color="#111",
            va="center",
        )
        ax0.text(x + 0.016, y + 0.038, _wrap_label(note, 34), fontsize=9.2, color="#444")
    ax0.set_xlim(0, 1)
    ax0.set_ylim(0, 1)

    growth_labels = [_wrap_label(_humanize(r.sector_id), 18) for r in growth_rows[::-1]]
    growth_vals = [r.growth_musd / 1000 for r in growth_rows[::-1]]
    growth_ids = [r.sector_id for r in growth_rows[::-1]]
    bars = ax1.barh(
        growth_labels,
        growth_vals,
        color=_frontier_colors(growth_ids, frontier_ids, frontier=C_FRONTIER, established=C_BASE),
        edgecolor="black",
    )
    for bar, growth_value in zip(bars, growth_vals, strict=True):
        ax1.text(
            growth_value + max(growth_vals) * 0.025,
            bar.get_y() + bar.get_height() / 2,
            f"+${growth_value:.1f}B",
            va="center",
            fontsize=10.5,
            fontweight="bold",
        )
    ax1.set_title("Where the 2024→2035 Growth Comes From", fontsize=15, fontweight="bold")
    ax1.set_xlabel("Modeled growth contribution (USD billions)")
    ax1.margins(x=0.18)

    max_market = max(r.market_2024_musd for r in rr)

    def _area(musd: float) -> float:
        return musd / max_market * 1800 + 120

    for risk_row in rr:
        color = C_FRONTIER if risk_row.sector_id in frontier_ids else C_ESTABLISHED
        ax2.scatter(
            risk_row.risk,
            risk_row.return_cagr * 100,
            s=_area(risk_row.market_2024_musd),
            color=color,
            edgecolors="black",
            linewidths=1.1,
            alpha=0.72,
        )
    leaders = sorted(rr, key=lambda r: r.return_cagr / max(r.risk, 0.08), reverse=True)[:4]
    for risk_row in leaders:
        _annotate_point_label(
            ax2,
            _humanize(risk_row.sector_id),
            (risk_row.risk, risk_row.return_cagr * 100),
            xytext=(0, 24),
            fontsize=9,
            leader=True,
        )
    ax2.set_title("Return vs Diligence Risk", fontsize=15, fontweight="bold")
    ax2.set_xlabel("Composite risk (0 = lower)")
    ax2.set_ylabel("Return (CAGR %)")
    ax2.set_xlim(0, 1.02)
    ax2.margins(y=0.20)
    _category_legend(
        ax2,
        [(C_ESTABLISHED, "established"), (C_FRONTIER, "frontier")],
        loc="lower right",
        fontsize=10,
    )
    return _save(fig, path)


def fig_evidence_maturity_matrix(corpus: EntoTechCorpus, path: Path) -> Path:
    """Sector maturity × evidence uncertainty matrix with market-size bubbles."""
    tier_score = {"high": 0.0, "medium": 0.33, "low": 0.66, "speculative": 1.0}
    rows = []
    for sector in corpus.sectors:
        metrics = sector.all_metrics()
        uncertainty = float(np.mean([tier_score[m.provenance.confidence] for m in metrics]))
        rows.append((sector, uncertainty))
    max_market = max(sector.market_size_2024 for sector, _uncertainty in rows)
    frontier_ids = {s.id for s in corpus.frontier_sectors()}

    def _area(musd: float) -> float:
        return musd / max_market * 2600 + 220

    fig, ax = _styled_ax(
        figsize=(13.5, 8.5),
        title="Evidence Maturity Matrix\n(x = evidence uncertainty; y = TRL; bubble = market size)",
        xlabel="Average evidence uncertainty (0 = high confidence, 1 = speculative)",
        ylabel="Sector TRL",
        margins=(0.10, 0.18),
    )
    ax.axvspan(0.66, 1.02, color="#fde0dd", zorder=0, alpha=0.65)
    ax.axhspan(0, 4.0, color="#f7f7f7", zorder=0, alpha=0.85)
    ax.text(0.98, 3.7, "frontier diligence zone", ha="right", fontsize=10, color=C_FRONTIER)
    label_offsets = [(-38, 18), (38, 18), (0, 30), (-42, -22), (42, -22)]
    for idx, (sector, uncertainty) in enumerate(sorted(rows, key=lambda x: x[1])):
        color = C_FRONTIER if sector.id in frontier_ids else C_ESTABLISHED
        ax.scatter(
            uncertainty,
            sector.trl,
            s=_area(sector.market_size_2024),
            color=color,
            edgecolors="black",
            linewidths=1.4,
            alpha=0.70,
            zorder=2,
        )
        xytext = label_offsets[idx % len(label_offsets)]
        _annotate_point_label(
            ax,
            _humanize(sector.id),
            (uncertainty, sector.trl),
            xytext=xytext,
            fontsize=8.8,
            leader=True,
            ha="right" if xytext[0] < 0 else ("left" if xytext[0] > 0 else "center"),
        )
    ax.set_xlim(-0.03, 1.03)
    ax.set_ylim(0, 10)
    _category_legend(
        ax,
        [(C_ESTABLISHED, "established"), (C_FRONTIER, "frontier")],
        loc="lower left",
        fontsize=11,
    )
    _add_bubble_size_legend(ax, max_market, _area, loc="upper right")
    return _save(fig, path)


def fig_methods_figure_map(corpus: EntoTechCorpus, path: Path) -> Path:
    """Visualize the tested method-to-figure contract."""
    spec = _build_methods_figure_map_spec(corpus)
    rows = spec.rows
    fig, ax = plt.subplots(figsize=(8.8, 11.0))
    fig.set_layout_engine("none")
    fig.subplots_adjust(left=0.015, right=0.985, top=0.96, bottom=0.055)
    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_title(
        "Validated Methods-to-Figure Map\n(each visual lane routes through tested engine methods)",
        fontsize=14,
        fontweight="bold",
        pad=10,
    )

    def _join(items: Sequence[str], *, limit: int = 4) -> str:
        shown = list(items[:limit])
        suffix = "" if len(items) <= limit else f" +{len(items) - limit}"
        return ", ".join(shown) + suffix

    def _fig_range(numbers: Sequence[int]) -> str:
        if len(numbers) == 1:
            return str(numbers[0])
        runs: list[str] = []
        start = prev = numbers[0]
        for n in numbers[1:]:
            if n == prev + 1:
                prev = n
                continue
            runs.append(f"{start}-{prev}" if start != prev else str(start))
            start = prev = n
        runs.append(f"{start}-{prev}" if start != prev else str(start))
        return ", ".join(runs)

    def _tests(items: Sequence[str]) -> str:
        stems = tuple(Path(item).stem for item in items)
        return _join(stems, limit=3)

    columns = [
        (0.020, 0.245, "Decision lane"),
        (0.255, 0.320, "Engine methods"),
        (0.585, 0.080, "Figures"),
        (0.675, 0.300, "Validation binding"),
    ]
    header_y = 0.855
    row_top = 0.815
    row_bottom = 0.065
    row_h = (row_top - row_bottom) / len(rows)

    ax.add_patch(
        FancyBboxPatch(
            (0.015, header_y),
            0.970,
            0.035,
            boxstyle="round,pad=0.003,rounding_size=0.006",
            facecolor="#333333",
            edgecolor="#333333",
        )
    )
    for x, _w, label in columns:
        ax.text(
            x + 0.006,
            header_y + 0.018,
            label,
            color="white",
            weight="bold",
            fontsize=7.6,
            va="center",
        )

    for i, row in enumerate(rows):
        y = row_top - (i + 1) * row_h
        face = "#f7f7f7" if i % 2 else "white"
        ax.add_patch(
            FancyBboxPatch(
                (0.015, y + 0.003),
                0.970,
                row_h - 0.006,
                boxstyle="round,pad=0.002,rounding_size=0.004",
                facecolor=face,
                edgecolor="#c6c6c6",
                linewidth=0.8,
            )
        )
        for x, w, _label in columns:
            ax.plot(
                [x + w, x + w],
                [y + 0.005, y + row_h - 0.005],
                color="#d0d0d0",
                linewidth=0.8,
            )

        lane_text = f"{row.lane}\n{_wrap_label(row.decision_question, 24)}"
        engine_text = _wrap_label(_join(row.engine_methods, limit=4), 32)
        fig_text = _fig_range(row.figure_numbers)
        binding_text = _wrap_label(
            f"{row.validation_contract.split('.')[0]}. Tests: {_tests(row.test_modules)}",
            32,
        )
        ax.text(0.026, y + row_h / 2, lane_text, fontsize=6.8, va="center", linespacing=1.0)
        ax.text(0.261, y + row_h / 2, engine_text, fontsize=6.8, va="center", linespacing=1.0)
        ax.text(
            0.625,
            y + row_h / 2,
            fig_text,
            fontsize=8.6,
            va="center",
            ha="center",
            weight="bold",
            color="#0f4f6f",
        )
        ax.text(0.681, y + row_h / 2, binding_text, fontsize=6.6, va="center", linespacing=1.0)

    ax.text(
        0.5,
        0.905,
        (
            "Source of truth: analysis.method_validation_matrix() covers "
            f"figures 1-{len(FIGURE_ENTRIES)} exactly once."
        ),
        ha="center",
        va="center",
        fontsize=7.4,
        color="#555555",
        style="italic",
    )
    return _save(fig, path)


def _build_methods_figure_map_spec(corpus: EntoTechCorpus) -> MethodFigureMapSpec:
    """Build Figure 4 from the analysis-level method-validation matrix."""
    return MethodFigureMapSpec(rows=tuple(an.method_validation_matrix(corpus)))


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
    fan = [(-1, 1), (1, 1), (0, 1), (-1, -1), (1, -1)]
    for (_idx, r), k in zip(rows, range(len(rows)), strict=True):
        area = _area(r["market_2024_musd"])
        radius_pt = (area**0.5) / 2.0  # scatter marker radius in points
        members = groups[(int(round(r["trl"])), int(round(r["cagr"] * 100 / 4)))]
        crowded = len(members) > 1
        if crowded:
            dx, dy = fan[members.index(k) % len(fan)]
        else:
            dx, dy = 0, 1
        pad = radius_pt + 8
        xoff, yoff = dx * pad, dy * pad
        _annotate_point_label(
            ax,
            _humanize(r["id"]),
            (r["cagr"] * 100, r["trl"]),
            xytext=(xoff, yoff),
            fontsize=9.8,
            ha="left" if dx > 0 else ("right" if dx < 0 else "center"),
            va="bottom" if dy >= 0 else "top",
            leader=crowded,
        )
    mean_cagr = df["cagr"].mean() * 100
    mean_trl = df["trl"].mean()
    ax.axvline(mean_cagr, color="grey", ls="--", lw=1)
    ax.axhline(mean_trl, color="grey", ls="--", lw=1)
    _halo = {"facecolor": "white", "edgecolor": "none", "alpha": 0.75, "pad": 0.5}
    ax.text(
        mean_cagr,
        9.8,
        "mean CAGR",
        color="#666666",
        fontsize=10,
        ha="center",
        va="top",
        bbox=_halo,
        path_effects=_text_halo(2.2),
    )
    ax.text(
        df["cagr"].min() * 100,
        mean_trl,
        "mean TRL",
        color="#666666",
        fontsize=10,
        ha="left",
        va="bottom",
        bbox=_halo,
        path_effects=_text_halo(2.2),
    )
    ax.set_ylim(0, 10)
    _add_bubble_size_legend(ax, mx, _area, loc="lower right")
    return _save(fig, path)


def fig_tech_tree(corpus: EntoTechCorpus, path: Path) -> Path:
    """Decision-scale tech-tree map: depth × TRL, sized by downstream reach."""
    from matplotlib.lines import Line2D

    g = corpus.tech_tree
    depth = tt.node_depth(g)
    reach = dict(an.capability_reach_scores(corpus))
    max_reach = max(reach.values()) if reach else 1
    nodes = sorted(g.nodes, key=lambda n: (depth[n], -g.nodes[n]["trl"], n))
    top_reach_list = [
        node
        for node, _score in an.capability_reach_scores(corpus)
        if node not in {"climate_control", "genetics_breeding"}
    ]
    top_reach_nodes = set(top_reach_list[:6])
    frontier_nodes = {n for n in nodes if g.nodes[n]["trl"] <= 3}

    grouped: dict[tuple[int, int], int] = {}
    xs: list[float] = []
    ys: list[float] = []
    sizes: list[float] = []
    colors: list[str] = []
    edges: list[str] = []
    linewidths: list[float] = []
    for node in nodes:
        key = (depth[node], int(round(g.nodes[node]["trl"])))
        ordinal = grouped.get(key, 0)
        grouped[key] = ordinal + 1
        jitter = (ordinal - 1.5) * 0.07
        xs.append(depth[node] + jitter)
        ys.append(float(g.nodes[node]["trl"]))
        sizes.append(reach.get(node, 0) / max_reach * 2400 + 240)
        colors.append(C_FRONTIER if node in frontier_nodes else C_ESTABLISHED)
        edges.append(C_FRONTIER if node in frontier_nodes else "black")
        linewidths.append(2.8 if node in frontier_nodes else 1.1)

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(17, 9), gridspec_kw={"width_ratios": [1.25, 0.95]}
    )
    fig.subplots_adjust(left=0.07, right=0.98, top=0.84, bottom=0.13, wspace=0.32)
    fig.suptitle(
        "Capability Dependency Map — Depth, Readiness, and Downstream Reach",
        fontsize=18,
        fontweight="bold",
    )

    max_depth = max(depth.values())
    for d in range(max_depth + 1):
        if d % 2 == 0:
            ax1.axvspan(d - 0.5, d + 0.5, color="#f7f7f7", zorder=0)
    ax1.axhspan(0, 3.5, color="#fde0dd", alpha=0.55, zorder=0)
    sc = ax1.scatter(
        xs,
        ys,
        s=sizes,
        c=ys,
        cmap="viridis",
        vmin=1,
        vmax=9,
        edgecolors=edges,
        linewidths=linewidths,
        alpha=0.82,
        zorder=2,
    )
    label_offsets = {
        "feedstock_substrate": (12, -40),
        "mass_rearing": (34, -34),
        "sterile_insect_tech": (-20, 34),
        "automation_robotics": (-50, -34),
        "bioprocessing": (54, -34),
        "cv_monitoring": (52, -30),
        "gene_editing": (0, -34),
        "electro_pollination": (-46, 30),
        "phototactic_guidance": (-54, 36),
        "acoustic_emf_control": (54, 36),
        "bioluminescence_lure": (-62, -22),
        "bioluminescent_product": (56, -22),
        "automated_flight": (0, 36),
    }
    for x, y, node in zip(xs, ys, nodes, strict=True):
        if node in top_reach_nodes or node in frontier_nodes:
            xytext = label_offsets.get(node, (0, 24 if y < 7 else -28))
            _annotate_point_label(
                ax1,
                _wrap_label(_humanize(node), 18),
                (x, y),
                xytext=xytext,
                fontsize=8.0,
                ha="right" if xytext[0] < 0 else ("left" if xytext[0] > 0 else "center"),
                va="bottom" if xytext[1] >= 0 else "top",
                leader=True,
            )
    ax1.set_xlabel("Tech-tree depth (foundational → product)")
    ax1.set_ylabel("Technology Readiness Level (TRL)")
    ax1.set_xticks(range(max_depth + 1))
    ax1.set_ylim(0.5, 9.5)
    ax1.set_xlim(-0.5, max_depth + 0.55)
    ax1.grid(axis="y", color="#dddddd", lw=0.8)
    cbar = fig.colorbar(sc, ax=ax1, shrink=0.74, pad=0.02)
    cbar.set_label("TRL", fontweight="bold")
    ax1.legend(
        handles=[
            Line2D(
                [0],
                [0],
                marker="o",
                color="w",
                markerfacecolor=C_ESTABLISHED,
                markeredgecolor="black",
                markersize=11,
                label="established",
            ),
            Line2D(
                [0],
                [0],
                marker="o",
                color="w",
                markerfacecolor=C_FRONTIER,
                markeredgecolor=C_FRONTIER,
                markeredgewidth=2.5,
                markersize=11,
                label="frontier / TRL ≤ 3",
            ),
        ],
        loc="upper left",
        fontsize=10,
        framealpha=0.95,
    )

    top = an.capability_reach_scores(corpus)[:12][::-1]
    labels = [_wrap_label(_humanize(node), 20) for node, _score in top]
    values = [score for _node, score in top]
    bar_colors = [C_FRONTIER if node in frontier_nodes else C_BASE for node, _score in top]
    bars = ax2.barh(labels, values, color=bar_colors, edgecolor="black")
    for bar, value in zip(bars, values, strict=True):
        ax2.text(
            value + max(values) * 0.025,
            bar.get_y() + bar.get_height() / 2,
            str(value),
            va="center",
            fontsize=10,
            fontweight="bold",
        )
    ax2.set_title("Downstream Reach Ranking", fontsize=15, fontweight="bold")
    ax2.set_xlabel("Reachable downstream nodes")
    ax2.margins(x=0.18)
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
    """Pareto composition view: sorted share bars plus cumulative-share curve."""
    df = corpus.summary_table().sort_values("market_2024_musd", ascending=False)
    frontier_ids = {s.id for s in corpus.frontier_sectors()}
    total = float(df["market_2024_musd"].sum())
    shares = (df["market_2024_musd"] / total * 100).to_numpy()
    cumulative = np.cumsum(shares)
    labels = [_wrap_label(str(x), 24) for x in df["sector"].tolist()]
    ids = df["id"].tolist()
    colors = _frontier_colors(ids, frontier_ids, frontier=C_FRONTIER, established=C_ESTABLISHED)

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(16, 8.5), gridspec_kw={"width_ratios": [1.25, 0.85]}
    )
    fig.subplots_adjust(left=0.10, right=0.97, top=0.82, bottom=0.14, wspace=0.32)
    fig.suptitle(
        "Market Composition Pareto — Today's Dollars Are Concentrated",
        fontsize=18,
        fontweight="bold",
    )

    ypos = np.arange(len(labels))
    bars = ax1.barh(ypos, shares, color=colors, edgecolor="black")
    ax1.set_yticks(ypos, labels, fontsize=10)
    ax1.invert_yaxis()
    ax1.set_xlabel("Share of 2024 gross market (%)")
    ax1.set_title("Sector Share", fontsize=15, fontweight="bold")
    ax1.margins(x=0.18)
    for bar, share, value in zip(bars, shares, df["market_2024_musd"], strict=True):
        ax1.text(
            share + max(shares) * 0.025,
            bar.get_y() + bar.get_height() / 2,
            f"{share:.1f}% · {_fmt_b(float(value), 1)}",
            va="center",
            fontsize=9.5,
            fontweight="bold",
        )

    ranks = np.arange(1, len(shares) + 1)
    ax2.plot(ranks, cumulative, color=C_ACCENT, marker="o", lw=3)
    ax2.fill_between(ranks, cumulative, color=C_ACCENT, alpha=0.16)
    ax2.axhline(80, color="#666666", ls="--", lw=1.5)
    ax2.text(ranks[-1], 80, "  80% reference", va="bottom", fontsize=10, color="#555")
    ax2.set_ylim(0, 105)
    ax2.set_xlim(1, len(shares))
    ax2.set_xlabel("Ranked sectors included")
    ax2.set_ylabel("Cumulative market share (%)")
    ax2.set_title("Cumulative Concentration", fontsize=15, fontweight="bold")
    for rank, cum in zip(ranks, cumulative, strict=True):
        if rank in {1, 3, 5, len(shares)}:
            ax2.text(rank, cum + 2.0, f"{cum:.0f}%", ha="center", fontsize=9.5, fontweight="bold")
    _category_legend(
        ax1,
        [(C_ESTABLISHED, "established"), (C_FRONTIER, "frontier")],
        loc="lower right",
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

    Plotted samples and P10/P50/P90 markers are the seeded ``monte_carlo(seed=2024,
    n=40000)`` output converted to billions. Exposed so a test can bind the markers
    to the engine percentiles, catching a unit slip or a swapped percentile.
    """
    model = corpus.fermi_models[model_id]
    res = model.monte_carlo(seed=2024, n=40000)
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
            x_edge = 0.5 + w / 2
            ax.annotate(
                text,
                xy=(x_edge, cy),
                xytext=(min(x_edge + 0.20, 0.98), cy),
                ha="left",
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
        return musd / mx * 3000 + 200

    fig, ax = _styled_ax(
        figsize=(13, 9),
        title="EntoTech Risk / Return\n(bubble = 2024 market; red = frontier)",
        xlabel="Composite risk (0 = mature/sourced → 1 = frontier/speculative)",
        ylabel="Return (CAGR %)",
        margins=0.12,
    )
    label_layout = {
        # Offsets are in screen points. They clear each label beyond the bubble
        # radius and fan the mid-risk cluster into readable, leader-lined callouts.
        "insect_feed": ((0, 38), "center", "bottom"),
        "insect_food": ((0, 34), "center", "bottom"),
        "farming_infrastructure": ((0, 32), "center", "bottom"),
        "bioluminescent_novelty": ((0, 20), "center", "bottom"),
        "biocontrol": ((0, 40), "center", "bottom"),
        "managed_pollination": ((0, 40), "center", "bottom"),
        "sericulture_biomaterials": ((0, 52), "center", "bottom"),
        "insect_pharma": ((0, -26), "center", "top"),
        "apiculture_tech": ((-42, 24), "right", "bottom"),
        "insect_biomaterials": ((48, -34), "left", "top"),
        "structural_pest_control": ((0, 34), "center", "bottom"),
        "vector_control_tech": ((-36, 18), "right", "bottom"),
    }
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
        xytext, ha, va = label_layout.get(x.sector_id, ((0, 18), "center", "bottom"))
        _annotate_point_label(
            ax,
            _humanize(x.sector_id),
            (x.risk, x.return_cagr * 100),
            xytext=xytext,
            fontsize=9.4,
            ha=ha,
            va=va,
            leader=True,
        )
    returns = [x.return_cagr * 100 for x in rr]
    risks = [x.risk for x in rr]
    ax.set_xlim(max(0.0, min(risks) - 0.08), min(1.0, max(risks) + 0.08))
    ax.set_ylim(max(0.0, min(returns) - 1.4), max(returns) + 3.0)
    # Category legend lower-right (high-risk/low-return corner is sparse) so it
    # does not occlude the insect_feed point in the high-CAGR upper-left region.
    cat_legend = _category_legend(
        ax, [(C_ESTABLISHED, "established"), (C_FRONTIER, "frontier")], loc="lower right"
    )
    ax.add_artist(cat_legend)
    # Size key in the empty high-risk/high-return upper-center band (no points
    # there) so it occludes none of the sector bubbles.
    _add_bubble_size_legend(ax, mx, _area, loc="upper center")
    return _save(fig, path)


def _build_aggregate_mc_spec(corpus: EntoTechCorpus) -> MCDistributionSpec:
    """Build the MC-distribution spec for fig 14 (corpus-level 2035 aggregate).

    Plotted samples/percentiles are ``aggregate_projection_mc(seed=2024, n=40000)``
    in billions; the overlaid point is ``total_market_2035_base()`` in billions.
    Exposed so a test binds both the band and the deterministic point to the engine.
    """
    res = an.aggregate_projection_mc(corpus, seed=2024, n=40000)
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
        1, 2, figsize=(16.5, 10.5), gridspec_kw={"width_ratios": [1, 3.1], "wspace": 0.08}
    )
    # Disable autolayout here so the explicit margins (room for the sector labels
    # and the left-hand return colorbar) are honored rather than recompressed.
    fig.set_layout_engine("none")
    fig.subplots_adjust(left=0.24, right=0.91, top=0.9, bottom=0.16)

    # Scale the return column to its OWN data range (CAGRs span ~0.08–0.28). On a
    # fixed 0→1 RdYlGn scale every sector would land in the red/orange third (green
    # unreachable), contradicting the "green = better" legend. Min-max scaling makes
    # the best-CAGR sector green and the worst red, as the legend promises.
    r_lo, r_hi = float(return_data.min()), float(return_data.max())
    im_r = axr.imshow(return_data, cmap="RdYlGn", aspect="auto", vmin=r_lo, vmax=r_hi)
    axr.set_xticks([0], ["return (CAGR)"], fontsize=12, fontweight="bold")
    # Only the LEFT panel carries the sector y-labels (shared row order).
    axr.set_yticks(range(n), labels, fontsize=10.5)
    for i in range(n):
        axr.text(
            0,
            i,
            f"{return_data[i, 0]:.2f}",
            ha="center",
            va="center",
            fontsize=9.5,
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
                fontsize=9.5,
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
    """Independent vs comonotonic Fermi bands — honestly bracketing the uncertainty."""
    model = corpus.fermi_models[model_id]
    ind = model.monte_carlo(seed=2024, n=40000)
    com = model.monte_carlo_comonotonic(seed=2024, n=40000)
    fig, ax = _styled_ax(
        figsize=(13, 6.5),
        title=(
            "Fermi Uncertainty Bracketing — Independence vs Comonotonicity\n"
            "the true band lies between these extremes (green ◆ = P50)"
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
    (high → speculative); the third panel shows the separate evidence-register
    source-type mix so non-market FACT anchors are visible too.
    """
    bd = corpus.provenance_breakdown()
    fig, (ax1, ax2, ax3) = plt.subplots(
        1,
        3,
        figsize=(24, 9),
        gridspec_kw={"width_ratios": [0.65, 1.5, 0.95]},
    )
    fig.subplots_adjust(wspace=0.48, bottom=0.18, top=0.84, left=0.06, right=0.985)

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
    ax1.set_title(
        "Corpus Metric Provenance\nFACT sourced | ESTIMATE prior | MODEL derived",
        fontsize=16,
    )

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
    ax2.set_title("Per-Sector Confidence Mix", fontsize=16)
    ax2.tick_params(axis="y", labelsize=11)
    ax2.legend(
        title="confidence",
        fontsize=12,
        title_fontsize=12,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.12),
        ncol=4,
        framealpha=0.95,
    )

    # Panel C: evidence-register source types (non-market diligence layer).
    source_counts = Counter(record.source_type for record in corpus.evidence_records)
    source_order = ["official", "peer_reviewed", "filing", "program_report", "trade_report"]
    source_labels = [
        _humanize(source_type) for source_type in source_order if source_counts[source_type]
    ]
    source_values = [
        source_counts[source_type] for source_type in source_order if source_counts[source_type]
    ]
    source_colors = [
        {
            "official": "#2c7fb8",
            "peer_reviewed": "#7b3294",
            "filing": "#d95f02",
            "program_report": "#1b9e77",
            "trade_report": "#666666",
        }[source_type]
        for source_type in source_order
        if source_counts[source_type]
    ]
    y = np.arange(len(source_labels))
    ax3.barh(y, source_values, color=source_colors, edgecolor="white")
    ax3.set_yticks(y, source_labels, fontsize=12, fontweight="bold")
    ax3.set_xlabel("Evidence records")
    ax3.set_title(
        "Evidence Register Source Mix\n"
        f"{len(corpus.evidence_records)} records · "
        f"{len({record.topic for record in corpus.evidence_records})} topics",
        fontsize=16,
    )
    ax3.margins(x=0.18)
    for yi, value in zip(y, source_values, strict=True):
        ax3.text(
            value + 0.08,
            yi,
            str(value),
            va="center",
            fontsize=13,
            fontweight="bold",
        )
    fact_count = sum(1 for record in corpus.evidence_records if record.tag == "FACT")
    estimate_count = sum(1 for record in corpus.evidence_records if record.tag == "ESTIMATE")
    ax3.text(
        0.02,
        -0.16,
        f"Evidence tags: FACT {fact_count} · ESTIMATE {estimate_count}",
        transform=ax3.transAxes,
        fontsize=11,
        fontweight="bold",
        color="#333333",
    )
    return _save(fig, path)


def fig_business_plan_comparison(corpus: EntoTechCorpus, path: Path) -> Path:
    """Three-panel comparison of the archetypal ventures: NPV, IRR, payback period."""
    plans = list(bp.load_business_plans().values())
    names = [p.name for p in plans]
    npvs = [p.npv() for p in plans]
    irrs = [p.irr() * 100 for p in plans]
    paybacks = [p.payback_period() for p in plans]
    # Illustrative cost-of-capital reference for the IRR panel — a 10% IRR should
    # be read against a hurdle rate, not against zero.
    hurdle_pct = 10.0
    fig, axes = plt.subplots(1, 3, figsize=(22, 8.5), sharey=True)
    fig.subplots_adjust(left=0.21, wspace=0.16, right=0.98, top=0.84, bottom=0.13)
    panels = [
        ("NPV (USD millions)", npvs, [_fmt_m(v) for v in npvs], C_POSITIVE),
        ("IRR (%)", irrs, [_fmt_pct(v) for v in irrs], C_ACCENT),
        ("Payback (years)", paybacks, [f"{v:.1f}y" for v in paybacks], C_BASE),
    ]
    for idx, (ax, (title, vals, annot, color)) in enumerate(zip(axes, panels, strict=True)):
        colors = [color if v >= 0 else C_NEGATIVE for v in vals]
        _labelled_barh(
            ax,
            names,
            vals,
            colors=colors,
            annot=annot,
            edgecolor="black",
            pad_from_value=False,
            annot_fontsize=10,
        )
        if idx > 0:
            ax.tick_params(axis="y", labelleft=False)
        ax.axvline(0, color="black", lw=1)
        if title.startswith("IRR"):
            ax.axvline(
                hurdle_pct, color=C_FRONTIER, ls="--", lw=2, label=f"hurdle {hurdle_pct:.0f}%"
            )
            ax.legend(fontsize=11, loc="lower right")
        ax.set_title(title, pad=10)
        ax.margins(x=0.22)
    fig.suptitle(
        "Archetypal Venture Economics — NPV · IRR · Payback (illustrative MODEL)",
        fontsize=18,
        fontweight="bold",
    )
    return _save(fig, path)


def fig_payback_curves(corpus: EntoTechCorpus, path: Path) -> Path:
    """Cumulative cash-flow trajectories per venture, with the break-even crossing."""
    plans = list(bp.load_business_plans().values())
    fig, ax = _styled_ax(
        figsize=(13, 8),
        title="Venture Cumulative Cash Flow & Payback\n(dotted = payback crossing)",
        xlabel="Year from launch",
        ylabel="Cumulative cash flow (USD millions)",
    )
    for p, c in zip(plans, _colors(len(plans)), strict=True):
        cum = bp.cumulative_cashflow(p.cashflows_musd)
        ax.plot(range(len(cum)), cum, marker="o", lw=2.5, color=c, label=p.name)
        pb = p.payback_period()
        if pb != float("inf"):
            ax.axvline(pb, color=c, ls=":", lw=1.5, alpha=0.7)
    ax.axhline(0, color="black", lw=1.5)
    ax.legend(fontsize=10, loc="upper left")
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
        figsize=(18, 9),
        close_color=C_NEUTRAL_GREEN,
        xtick_rotation=28,
        xtick_fontsize=9,
        tick_label_wrap=15,
        step_label_fontsize=10,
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
        figsize=(13, 8),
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
    plans = list(bp.load_business_plans().values())
    rates = [round(0.01 * i, 2) for i in range(0, 41)]  # 0.00 -> 0.40 step 0.01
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
    ax.set_xlim(0, 40)
    ax.legend(fontsize=10, loc="upper right")
    return _save(fig, path)


def fig_terminal_value_bracket(corpus: EntoTechCorpus, path: Path) -> Path:
    """Per-venture NPV range bar from truncated floor to Gordon ceiling.

    Each bar spans ``npv()`` (conservative truncated floor) to
    ``npv_with_terminal()`` (Gordon continuing-value ceiling), against an NPV=0 line.
    Bracket color encodes whether the range straddles zero (accept/reject is
    ambiguous), with a redundant text marker so the cue does not rely on color alone.
    """
    plans = list(bp.load_business_plans().values())
    names = [p.name for p in plans]
    ypos = list(range(len(plans)))
    fig, ax = _styled_ax(
        figsize=(13, 8),
        title=(
            "Venture NPV Bracket — Truncation Floor vs Perpetuity Ceiling\n"
            "(the truth lies between; two ventures straddle the cost-of-capital line)"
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
        tag = "\nSTRADDLES 0" if straddles else ""
        ax.text(
            hi,
            y + 0.18,
            f"  floor {_fmt_m(floor)}\n  ceiling {_fmt_m(ceiling)}{tag}",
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
        fontsize=11,
        framealpha=0.95,
    )
    ax.set_yticks(ypos, names, fontsize=11)
    return _save(fig, path)


def fig_tam_overlap_waterfall(corpus: EntoTechCorpus, path: Path) -> Path:
    """Gross-to-net bridge plus magnified overlap-deduction bars.

    The arithmetic is the same spec used by the original waterfall, but the
    rendered form avoids hiding sub-$0.2B deductions on a $22B y-axis.
    """
    spec = _build_tam_overlap_waterfall_spec(corpus)
    deductions_b = [abs(step.delta_b) for step in spec.steps]
    deductions_m = [v * 1000 for v in deductions_b]
    total_deduction_b = sum(deductions_b)
    trim_pct = total_deduction_b / spec.open_b * 100

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(15.5, 8), gridspec_kw={"width_ratios": [0.75, 1.55]}
    )
    fig.subplots_adjust(wspace=0.48, top=0.78, bottom=0.16, left=0.08, right=0.98)
    fig.suptitle(
        spec.title,
        fontsize=18,
        fontweight="bold",
    )

    bars = ax1.bar(
        [0, 1],
        [spec.open_b, spec.close_b],
        color=[spec.open_color, spec.close_color],
        edgecolor="black",
        width=0.58,
    )
    ax1.set_title("Headline Bridge", fontsize=15, fontweight="bold")
    ax1.set_ylabel(spec.ylabel)
    ax1.set_xticks([0, 1], [spec.open_label, spec.close_label], fontsize=11)
    ax1.set_ylim(0, spec.open_b * 1.14)
    for bar, value in zip(bars, [spec.open_b, spec.close_b], strict=True):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            value + spec.open_b * 0.015,
            f"${value:.{spec.total_decimals}f}B",
            ha="center",
            va="bottom",
            fontweight="bold",
            fontsize=12,
        )
    ax1.plot([0.34, 0.66], [spec.open_b, spec.open_b], color=C_FRONTIER, lw=2.0)
    ax1.plot([0.34, 0.66], [spec.close_b, spec.close_b], color=C_FRONTIER, lw=2.0)
    ax1.plot([0.5, 0.5], [spec.close_b, spec.open_b], color=C_FRONTIER, lw=2.0)
    ax1.text(
        0.5,
        spec.open_b * 1.06,
        f"dedupe: −${total_deduction_b:.2f}B ({trim_pct:.1f}%)",
        color=C_FRONTIER,
        fontsize=11,
        fontweight="bold",
        ha="center",
        va="bottom",
        path_effects=_text_halo(2.8),
    )

    order = sorted(range(len(spec.steps)), key=lambda i: deductions_m[i])
    labels = [_wrap_label(spec.steps[i].label.replace("\n↔ ", " ↔ "), 34) for i in order]
    values = [deductions_m[i] for i in order]
    bars2 = ax2.barh(labels, values, color=C_FRONTIER, edgecolor="black", alpha=0.88)
    ax2.set_title("Magnified Pairwise Overlap Deductions", fontsize=15, fontweight="bold")
    ax2.set_xlabel("Deduction from gross 2024 market (USD millions)")
    ax2.set_xlim(0, max(values) * 1.30)
    for bar, value in zip(bars2, values, strict=True):
        ax2.text(
            value + max(values) * 0.025,
            bar.get_y() + bar.get_height() / 2,
            f"−${value:.0f}M",
            va="center",
            fontweight="bold",
            fontsize=11,
            color=C_FRONTIER,
            path_effects=_text_halo(2.6),
        )
    ax2.text(
        0.98,
        0.04,
        f"total deduction: −${total_deduction_b:.2f}B",
        transform=ax2.transAxes,
        ha="right",
        va="bottom",
        fontsize=11,
        fontweight="bold",
        color=C_FRONTIER,
        bbox={"facecolor": "white", "edgecolor": C_FRONTIER, "boxstyle": "round,pad=0.25"},
    )
    return _save(fig, path)


def _build_tam_overlap_waterfall_spec(corpus: EntoTechCorpus) -> WaterfallSpec:
    """Build the waterfall spec for fig 26 (gross→net de-double-counting).

    The opening bar is ``total_market_2024()`` (billions); each step deducts a
    pairwise overlap ``frac · min(mᵢ, mⱼ)`` (billions); the close is
    ``net_total_market_2024()`` (billions). Exposed so a test binds the gross
    opening, the per-overlap deductions, and the net close to the engine.
    """
    names_by_id = {s.id: s.name for s in corpus.sectors}
    by_id = {s.id: s.market_size_2024 for s in corpus.sectors}
    gross_b = corpus.total_market_2024() / 1000
    net_b = corpus.net_total_market_2024() / 1000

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
    trim_pct = (gross_b - net_b) / gross_b * 100
    return WaterfallSpec(
        title=(
            "Gross vs Net 2024 Market — De-Double-Counting Bridge\n"
            f"(pairwise sector-overlap deductions trim the headline ~{trim_pct:.1f}%)"
        ),
        ylabel="Aggregate 2024 market (USD billions)",
        open_label="gross 2024",
        open_b=gross_b,
        steps=steps,
        close_label="net 2024",
        close_b=net_b,
        total_decimals=2,
        step_decimals=3,
        xtick_rotation=30,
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

    plans = [p for p in bp.load_business_plans().values() if math.isfinite(p.irr())]
    names = [p.name for p in plans]
    irrs = [p.irr() * 100 for p in plans]
    mirrs = [p.mirr() * 100 for p in plans]
    ypos = np.arange(len(plans))
    h = 0.38
    fig, ax = _styled_ax(
        figsize=(13, 8),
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
    ax.legend(fontsize=11, loc="lower right")
    return _save(fig, path)


def fig_experience_curve(corpus: EntoTechCorpus, curve_id: str, path: Path) -> Path:
    """Wright's-law cost-down vs the incumbent benchmark, with the parity-year crossing.

    Models the binding price-parity question mechanistically: unit cost falls with
    cumulative production until it undercuts the benchmark (fishmeal). Marks the year
    and draws the benchmark line — the figure's takeaway is *when* parity arrives under
    the stated learning rate, not whether it is assumed.
    """
    curve = lc.load_learning_curves()[curve_id]
    years = list(range(curve.base_year, 2036))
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
            f"No saturation by 2100: {', '.join(undefined)}",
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


@dataclass(frozen=True)
class SourceFreshnessHeatmapSpec:
    """Spec for the sector × evidence-topic source-governance heatmap."""

    title: str
    sectors: Sequence[str]
    topics: Sequence[str]
    scores: np.ndarray
    annotations: Sequence[Sequence[str]]


_SOURCE_COVERAGE_SCORE = {"none": 0, "weak": 1, "moderate": 2, "strong": 3}
_SOURCE_TYPE_VIS_RANK = {
    "official": 5,
    "peer_reviewed": 4,
    "filing": 4,
    "program_report": 3,
    "trade_report": 2,
}
_SOURCE_TYPE_COLORS = {
    "official": "#1a9850",
    "peer_reviewed": "#2166ac",
    "filing": "#4d9221",
    "program_report": "#7570b3",
    "trade_report": "#d95f02",
}
_TAG_STACK_COLORS = {"FACT": "#1a9850", "ESTIMATE": "#e6ab02", "MODEL": "#666666"}
_SOURCE_TOPIC_LABELS = {
    "apiculture_scale": "Apiary scale",
    "biocontrol_regulation": "Biocontrol permits",
    "biocontrol_release_readiness": "Release readiness",
    "bioluminescence_biotech": "Bioluminescence tools",
    "biopesticide_registration": "Biopesticide registration",
    "biosafety_regulation": "Biosafety permits",
    "capital_formation": "Capital formation",
    "chitin_bioplastics": "Chitin bioplastics",
    "clinical_evidence": "Clinical evidence",
    "colony_health": "Colony health",
    "colony_loss_pathogens": "Colony-loss pathogens",
    "consumer_acceptance": "Consumer acceptance",
    "feed_demand": "Feed demand",
    "feed_price_parity": "Feed price parity",
    "feed_regulation": "Feed regulation",
    "feed_scale": "Feed scale",
    "food_adoption": "Food adoption",
    "incumbent_scale": "Incumbent scale",
    "live_insect_permits": "Live-insect permits",
    "pharmaceutical_discovery": "Pharma discovery",
    "pollination_dependence": "Pollination dependence",
    "pollination_economics": "Pollination economics",
    "pollination_value": "Pollination value",
    "sericulture_geography": "Sericulture footprint",
    "sericulture_scale": "Sericulture scale",
    "silk_biomaterials": "Silk biomaterials",
    "sit_infrastructure": "SIT infrastructure",
    "structural_pest_control": "Structural pest control",
    "vector_control": "Vector control",
    "vector_disease_burden": "Vector burden",
}


def _source_topic_label(topic: str) -> str:
    """Return compact labels for dense source-governance topic axes."""
    return _SOURCE_TOPIC_LABELS.get(topic, _humanize(topic))


def _build_source_freshness_heatmap_spec(corpus: EntoTechCorpus) -> SourceFreshnessHeatmapSpec:
    """Build the source-governance heatmap spec from ``analysis.evidence_coverage_matrix``."""
    rows = an.evidence_coverage_matrix(corpus)
    sectors = [sector.name for sector in corpus.sectors]
    sector_ids = [sector.id for sector in corpus.sectors]
    topics = sorted({row.topic for row in rows})
    by_cell = {(row.sector_id, row.topic): row for row in rows}
    scores = np.zeros((len(sectors), len(topics)), dtype=float)
    annotations: list[list[str]] = []
    for i, sector_id in enumerate(sector_ids):
        ann_row: list[str] = []
        for j, topic in enumerate(topics):
            row = by_cell[(sector_id, topic)]
            score = _SOURCE_COVERAGE_SCORE[row.gap_level]
            scores[i, j] = score
            if row.evidence_count == 0:
                ann_row.append("—")
            else:
                source = (row.best_source_type or "").replace("_", "\n")
                checked = (
                    row.newest_checked_date.strftime("%Y-%m") if row.newest_checked_date else ""
                )
                ann_row.append(f"{row.evidence_count}\n{source}\n{checked}")
        annotations.append(ann_row)
    return SourceFreshnessHeatmapSpec(
        title="Source Freshness & Coverage — Evidence Topics by Sector",
        sectors=sectors,
        topics=topics,
        scores=scores,
        annotations=annotations,
    )


def fig_source_freshness_heatmap(corpus: EntoTechCorpus, path: Path) -> Path:
    """Render the sector-topic evidence coverage and freshness heatmap."""
    from matplotlib.colors import ListedColormap

    spec = _build_source_freshness_heatmap_spec(corpus)
    cmap = ListedColormap(["#f4f4f4", "#fee08b", "#91cf60", "#1a9850"])
    width = max(16.0, 7.0 + 0.72 * len(spec.topics))
    height = max(9.5, 3.2 + 0.54 * len(spec.sectors))
    fig, ax = plt.subplots(figsize=(width, height))
    image = ax.imshow(spec.scores, cmap=cmap, vmin=0, vmax=3)
    ax.set_title(spec.title, pad=18)
    ax.set_xticks(range(len(spec.topics)))
    ax.set_xticklabels(
        [_wrap_label(_source_topic_label(topic), 11) for topic in spec.topics],
        rotation=40,
        ha="right",
        fontsize=7.8 if len(spec.topics) > 30 else 8.8 if len(spec.topics) > 20 else 10,
    )
    ax.set_yticks(range(len(spec.sectors)))
    ax.set_yticklabels([_wrap_label(name, 26) for name in spec.sectors], fontsize=10)
    ax.set_xlabel("Evidence topic")
    ax.set_ylabel("Sector")
    ax.set_xticks(np.arange(-0.5, len(spec.topics), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(spec.sectors), 1), minor=True)
    ax.grid(which="minor", color="white", linestyle="-", linewidth=2)
    ax.tick_params(which="minor", bottom=False, left=False)

    for i in range(len(spec.sectors)):
        for j in range(len(spec.topics)):
            score = spec.scores[i, j]
            color = "white" if score >= 3 else "#111111"
            ax.text(
                j,
                i,
                spec.annotations[i][j],
                ha="center",
                va="center",
                fontsize=7.5,
                fontweight="bold" if score else "normal",
                color=color,
                path_effects=_text_halo(1.8) if color != "white" and score else None,
            )

    cbar = fig.colorbar(image, ax=ax, shrink=0.84, pad=0.02, ticks=[0, 1, 2, 3])
    cbar.ax.set_yticklabels(["none", "weak", "moderate", "strong"])
    cbar.ax.set_ylabel("Coverage strength", rotation=90, labelpad=10, fontsize=11)
    return _save(fig, path)


@dataclass(frozen=True)
class EvidenceSourceMixSpec:
    """Spec for the source-type and topic-depth audit figure."""

    title: str
    source_types: Sequence[str]
    fact_counts: Sequence[int]
    estimate_counts: Sequence[int]
    model_counts: Sequence[int]
    high_confidence_counts: Sequence[int]
    newest_checked_labels: Sequence[str]
    topics: Sequence[str]
    topic_counts: Sequence[int]
    topic_best_source_types: Sequence[str]
    sector_names: Sequence[str]
    sector_priority_scores: Sequence[int]
    sector_record_counts: Sequence[int]
    sector_topic_counts: Sequence[int]
    sector_source_type_counts: Sequence[int]
    sector_strong_source_counts: Sequence[int]
    sector_next_lanes: Sequence[str]


@dataclass(frozen=True)
class RecalibrationDeltaSpec:
    """Spec for the prior-to-current recalibration delta figure."""

    title: str
    labels: Sequence[str]
    pct_changes: Sequence[float]
    annotations: Sequence[str]
    colors: Sequence[str]
    revised_count: int
    held_count: int


def _build_evidence_source_mix_spec(corpus: EntoTechCorpus) -> EvidenceSourceMixSpec:
    """Build plotted values for the evidence-source mix audit figure."""
    rows = an.evidence_source_mix(corpus)
    topic_records: dict[str, list[EvidenceRecord]] = {}
    for record in corpus.evidence_records:
        topic_records.setdefault(record.topic, []).append(record)
    topic_rows = sorted(
        topic_records.items(),
        key=lambda item: (len(item[1]), item[0]),
    )
    topic_best_source_types = [
        max(
            records,
            key=lambda record: _SOURCE_TYPE_VIS_RANK[record.source_type],
        ).source_type
        for _topic, records in topic_rows
    ]
    gap_rows = an.evidence_gap_priorities(corpus)[::-1]
    return EvidenceSourceMixSpec(
        title="Evidence Source Mix & Gap Audit — Type, Topic, and Sector Worklist",
        source_types=[row.source_type for row in rows],
        fact_counts=[row.fact_count for row in rows],
        estimate_counts=[row.estimate_count for row in rows],
        model_counts=[row.model_count for row in rows],
        high_confidence_counts=[row.high_confidence_count for row in rows],
        newest_checked_labels=[row.newest_checked_date.strftime("%Y-%m") for row in rows],
        topics=[topic for topic, _records in topic_rows],
        topic_counts=[len(records) for _topic, records in topic_rows],
        topic_best_source_types=topic_best_source_types,
        sector_names=[row.sector_name for row in gap_rows],
        sector_priority_scores=[row.priority_score for row in gap_rows],
        sector_record_counts=[row.record_count for row in gap_rows],
        sector_topic_counts=[row.topic_count for row in gap_rows],
        sector_source_type_counts=[row.source_type_count for row in gap_rows],
        sector_strong_source_counts=[row.strong_source_count for row in gap_rows],
        sector_next_lanes=[row.next_source_lane for row in gap_rows],
    )


def fig_evidence_source_mix(corpus: EntoTechCorpus, path: Path) -> Path:
    """Render source-type mix and topic-depth bars for the evidence register."""
    spec = _build_evidence_source_mix_spec(corpus)
    fig = plt.figure(figsize=(19, 15))
    gs = fig.add_gridspec(
        2,
        2,
        height_ratios=[1.22, 1.18],
        width_ratios=[1.03, 1.0],
        hspace=0.34,
        wspace=0.34,
    )
    ax_left = fig.add_subplot(gs[0, 0])
    ax_right = fig.add_subplot(gs[0, 1])
    ax_bottom = fig.add_subplot(gs[1, :])
    fig.suptitle(spec.title, fontsize=18, fontweight="bold", y=0.985)

    y = np.arange(len(spec.source_types))
    facts = np.array(spec.fact_counts)
    estimates = np.array(spec.estimate_counts)
    models = np.array(spec.model_counts)
    totals = facts + estimates + models
    ax_left.barh(y, facts, color=_TAG_STACK_COLORS["FACT"], label="FACT")
    ax_left.barh(y, estimates, left=facts, color=_TAG_STACK_COLORS["ESTIMATE"], label="ESTIMATE")
    ax_left.barh(
        y,
        models,
        left=facts + estimates,
        color=_TAG_STACK_COLORS["MODEL"],
        label="MODEL",
    )
    ax_left.set_yticks(y)
    ax_left.set_yticklabels([_humanize(source_type) for source_type in spec.source_types])
    ax_left.set_xlabel("Evidence records")
    ax_left.set_title("Source types by provenance tag", fontsize=15, pad=10)
    ax_left.grid(axis="x", alpha=0.24)
    ax_left.set_xlim(0, max(totals) + 2.2)
    for i, (fact_count, estimate_count, model_count) in enumerate(
        zip(facts, estimates, models, strict=True)
    ):
        segments = (
            ("FACT", fact_count, 0),
            ("EST", estimate_count, fact_count),
            ("MODEL", model_count, fact_count + estimate_count),
        )
        for label, width, left in segments:
            if width <= 0:
                continue
            ax_left.text(
                left + width / 2,
                i,
                label,
                ha="center",
                va="center",
                fontsize=8.5,
                fontweight="bold",
                color="white" if label != "EST" else "#111111",
                path_effects=_text_halo(1.3) if label != "EST" else None,
            )
    for i, total in enumerate(totals):
        ax_left.text(
            total + 0.1,
            i,
            (
                f"{total} rec\n{spec.high_confidence_counts[i]} high\n"
                f"new {spec.newest_checked_labels[i]}"
            ),
            va="center",
            ha="left",
            fontsize=9.2,
            fontweight="bold",
            clip_on=False,
        )

    topic_y = np.arange(len(spec.topics))
    topic_colors = [
        _SOURCE_TYPE_COLORS[source_type] for source_type in spec.topic_best_source_types
    ]
    ax_right.barh(topic_y, spec.topic_counts, color=topic_colors, edgecolor="white", linewidth=0.8)
    ax_right.set_yticks(topic_y)
    topic_label_size = 6.9 if len(spec.topics) > 20 else 9.0
    ax_right.set_yticklabels(
        [_humanize(topic) for topic in spec.topics],
        fontsize=topic_label_size,
    )
    ax_right.set_xlabel("Evidence records")
    ax_right.set_title("Topic depth by strongest source type", fontsize=15, pad=10)
    ax_right.grid(axis="x", alpha=0.24)
    ax_right.set_xlim(0, max(spec.topic_counts) + 1.1)
    for i, count in enumerate(spec.topic_counts):
        ax_right.text(
            count + 0.08,
            i,
            str(count),
            va="center",
            ha="left",
            fontsize=8.5,
            fontweight="bold",
            clip_on=False,
        )
    _category_legend(
        ax_right,
        [
            (_SOURCE_TYPE_COLORS["official"], "official"),
            (_SOURCE_TYPE_COLORS["peer_reviewed"], "peer-reviewed"),
            (_SOURCE_TYPE_COLORS["filing"], "filing"),
            (_SOURCE_TYPE_COLORS["program_report"], "program report"),
            (_SOURCE_TYPE_COLORS["trade_report"], "trade report"),
        ],
        loc="lower right",
        fontsize=10,
    )

    sector_y = np.arange(len(spec.sector_names))
    gap_scores = np.array(spec.sector_priority_scores)
    gap_colors = [
        C_POSITIVE
        if score == 0
        else "#91cf60"
        if score <= 2
        else C_ACCENT
        if score <= 4
        else C_FRONTIER
        for score in gap_scores
    ]
    ax_bottom.barh(
        sector_y,
        gap_scores,
        color=gap_colors,
        edgecolor="white",
        linewidth=0.8,
    )
    ax_bottom.set_yticks(sector_y)
    ax_bottom.set_yticklabels([_wrap_label(name, 30) for name in spec.sector_names], fontsize=9)
    ax_bottom.set_xlabel("Residual evidence-gap priority score")
    ax_bottom.set_title(
        "Sector source-gap worklist (higher score = next-pass priority)",
        fontsize=15,
        pad=10,
    )
    ax_bottom.grid(axis="x", alpha=0.24)
    ax_bottom.set_xlim(0, max(max(gap_scores, default=0) + 2.0, 3.0))
    for i, score in enumerate(gap_scores):
        ax_bottom.text(
            score + 0.08,
            i,
            (
                f"{score} | {spec.sector_record_counts[i]} rec / "
                f"{spec.sector_topic_counts[i]} topics / "
                f"{spec.sector_source_type_counts[i]} source types / "
                f"{spec.sector_strong_source_counts[i]} strong | "
                f"{spec.sector_next_lanes[i]}"
            ),
            va="center",
            ha="left",
            fontsize=8.7,
            fontweight="bold" if score else "normal",
            clip_on=False,
        )
    ax_bottom.text(
        0.99,
        -0.18,
        (
            "Score derives from evidence_gap_priorities(): record count, topic breadth, "
            "source-type diversity, confidence, and frontier burden."
        ),
        transform=ax_bottom.transAxes,
        ha="right",
        va="top",
        fontsize=9.5,
        color="#444444",
    )
    return _save(fig, path)


def _format_recalibration_value(row: an.RecalibrationDecisionRow, value: float) -> str:
    """Display a recalibration value in the unit native to the target metric."""
    if row.metric == "cagr":
        return f"{value * 100:.0f}%"
    if row.metric == "market_size_2024":
        return _fmt_b(value)
    if row.metric == "trl":
        return f"TRL {value:.0f}"
    return f"{value:g}"


def _build_recalibration_delta_spec(corpus: EntoTechCorpus) -> RecalibrationDeltaSpec:
    """Build plotted prior-to-current deltas from the recalibration decision table."""
    rows = an.recalibration_decision_table(corpus)
    revised = [row for row in rows if row.decision == "revised"][::-1]
    labels = [
        _wrap_label(f"{_humanize(row.sector_id)}\n{_humanize(row.metric)}", 30) for row in revised
    ]
    pct_changes = [row.pct_change * 100 for row in revised]
    annotations = [
        (
            f"{_format_recalibration_value(row, row.prior_value)} -> "
            f"{_format_recalibration_value(row, row.current_value)}"
        )
        for row in revised
    ]
    return RecalibrationDeltaSpec(
        title="Recalibration Deltas — Prior Seeds vs Source-Refreshed Corpus",
        labels=labels,
        pct_changes=pct_changes,
        annotations=annotations,
        colors=[C_POSITIVE if value >= 0 else C_NEGATIVE for value in pct_changes],
        revised_count=len(revised),
        held_count=sum(1 for row in rows if row.decision == "held"),
    )


def fig_recalibration_delta(corpus: EntoTechCorpus, path: Path) -> Path:
    """Render prior-to-current quantitative recalibration deltas."""
    spec = _build_recalibration_delta_spec(corpus)
    fig, ax = _styled_ax(
        figsize=(15, 8.2),
        title=spec.title,
        xlabel="Percent change from prior seed (%)",
        margins=(0.12, 0.10),
    )
    y = np.arange(len(spec.labels))
    ax.barh(y, spec.pct_changes, color=spec.colors, edgecolor="black", linewidth=0.8)
    ax.axvline(0, color="#222222", lw=1.4)
    ax.set_yticks(y)
    ax.set_yticklabels(spec.labels)
    ax.grid(axis="x", alpha=0.25)
    pct_changes = list(spec.pct_changes)
    xmin = min([*pct_changes, 0])
    xmax = max([*pct_changes, 0])
    span = max(xmax - xmin, 1.0)
    ax.set_xlim(xmin - 0.14 * span, xmax + 0.32 * span)
    for i, (value, annotation) in enumerate(zip(spec.pct_changes, spec.annotations, strict=True)):
        ax.text(
            value / 2,
            i,
            f"{value:+.0f}%\n{annotation}",
            ha="center",
            va="center",
            fontsize=10,
            fontweight="bold",
            color="white",
            path_effects=_text_halo(1.2),
        )
    ax.text(
        0.01,
        0.02,
        f"{spec.revised_count} revised metrics; {spec.held_count} reviewed and held. "
        "All rows are source-keyed in data/recalibration_decisions.yaml.",
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=10,
        fontweight="bold",
        color="#444444",
    )
    return _save(fig, path)


def _build_frontier_diligence_ladder_spec(corpus: EntoTechCorpus) -> RankedBarSpec:
    """Build the ranked-bar spec for the frontier diligence ladder."""
    rows = an.frontier_diligence_ladder(corpus)[::-1]
    colors_by_type = {"sector": C_FRONTIER, "subsector": C_ACCENT, "capability": C_BASE}
    labels = [
        _wrap_label(
            f"{row.name} ({row.item_type})\nnext: {row.next_gate}",
            34,
        )
        for row in rows
    ]
    values = [row.gate_fraction * 100 for row in rows]
    return RankedBarSpec(
        title="Frontier Diligence Ladder — Gates Cleared Before Upside Claims",
        labels=labels,
        values=values,
        annot=[f"{row.gates_cleared}/{row.gates_total}" for row in rows],
        colors=[colors_by_type[row.item_type] for row in rows],
        xlabel="Diligence gates cleared (%)",
        figsize=(15, 9),
        annot_fontsize=11,
        x_margin=0.16,
        legend=[
            (C_FRONTIER, "frontier sector"),
            (C_ACCENT, "frontier/speculative subsector"),
            (C_BASE, "low-TRL capability"),
        ],
        legend_loc="lower right",
    )


def fig_frontier_diligence_ladder(corpus: EntoTechCorpus, path: Path) -> Path:
    """Render frontier items by diligence gates cleared."""
    return _render_ranked_barh(_build_frontier_diligence_ladder_spec(corpus), path)


def _section_display(section: str) -> str:
    """Convert a manuscript section id into a compact axis label."""
    if "_" not in section:
        return _humanize(section)
    prefix, rest = section.split("_", 1)
    return f"{prefix}\n{_wrap_label(_humanize(rest), 18)}"


def _build_visual_coverage_matrix_spec(corpus: EntoTechCorpus) -> VisualCoverageMatrixSpec:
    """Build the section-by-method-lane figure-number matrix for Figure 40."""
    sections = tuple(dict.fromkeys(entry.section for entry in FIGURE_ENTRIES))
    section_idx = {section: i for i, section in enumerate(sections)}
    entries_by_number = {entry.number: entry for entry in FIGURE_ENTRIES}
    method_rows = tuple(an.method_validation_matrix(corpus))
    coverage_rows = tuple(an.method_lane_coverage_summary(corpus))
    if [row.lane for row in coverage_rows] != [row.lane for row in method_rows]:
        raise ValueError("method coverage summary drifted from method validation matrix")
    cell_lists: list[list[list[int]]] = [[[] for _ in sections] for _ in method_rows]
    for row_idx, row in enumerate(method_rows):
        for figure_number in row.figure_numbers:
            entry = entries_by_number[figure_number]
            cell_lists[row_idx][section_idx[entry.section]].append(figure_number)
    cell_numbers = tuple(tuple(tuple(numbers) for numbers in row_cells) for row_cells in cell_lists)
    return VisualCoverageMatrixSpec(
        sections=sections,
        method_rows=method_rows,
        coverage_rows=coverage_rows,
        cell_numbers=cell_numbers,
    )


def fig_visual_coverage_matrix(corpus: EntoTechCorpus, path: Path) -> Path:
    """Matrix of figure numbers by manuscript section and validated method lane."""
    spec = _build_visual_coverage_matrix_spec(corpus)
    matrix = np.array(
        [[len(cell) for cell in row_cells] for row_cells in spec.cell_numbers],
        dtype=float,
    )
    fig, ax = plt.subplots(figsize=(17, 10.5))
    image = ax.imshow(matrix, cmap="Blues", vmin=0, vmax=max(1.0, float(matrix.max())))
    ax.set_title("Visual QA Matrix — Body Figures by Section and Validated Method Lane", pad=18)
    ax.set_xticks(range(len(spec.sections)))
    ax.set_xticklabels(
        [_section_display(section) for section in spec.sections],
        rotation=35,
        ha="right",
        fontsize=9.5,
    )
    ax.set_yticks(range(len(spec.method_rows)))
    ax.set_yticklabels(
        [
            f"{_wrap_label(row.lane, 22)}\n"
            f"{row.figure_count} figs · {row.engine_method_count} methods · "
            f"{row.data_input_count} inputs · {row.test_module_count} tests"
            for row in spec.coverage_rows
        ],
        fontsize=8.4,
    )
    ax.set_xlabel("Manuscript section")
    ax.set_ylabel("Validated method lane")
    ax.set_xticks(np.arange(-0.5, len(spec.sections), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(spec.method_rows), 1), minor=True)
    ax.grid(which="minor", color="white", linestyle="-", linewidth=2)
    ax.tick_params(which="minor", bottom=False, left=False)

    for i, row_cells in enumerate(spec.cell_numbers):
        for j, numbers in enumerate(row_cells):
            if not numbers:
                ax.text(j, i, "—", ha="center", va="center", color="#777777", fontsize=10)
                continue
            text = "\n".join(textwrap.wrap(", ".join(str(n) for n in numbers), width=10))
            color = "white" if matrix[i, j] >= 3 else "#111111"
            ax.text(
                j,
                i,
                text,
                ha="center",
                va="center",
                fontsize=9,
                fontweight="bold",
                color=color,
                path_effects=_text_halo(2.0) if color != "white" else None,
            )

    cbar = fig.colorbar(image, ax=ax, shrink=0.84, pad=0.02)
    cbar.ax.set_ylabel("Figures in cell", rotation=90, labelpad=10, fontsize=11)
    ax.text(
        0,
        -0.18,
        "Rows are generated from analysis.method_lane_coverage_summary(); cells show body "
        "figure numbers, while labels quantify figure, engine-method, data-input, "
        "and test coverage.",
        transform=ax.transAxes,
        fontsize=10.5,
        color="#333333",
    )
    return _save(fig, path)


def _build_statistical_visualization_audit_spec(
    corpus: EntoTechCorpus,
) -> StatisticalVisualizationAuditSpec:
    """Build Figure 41 from the analysis-level statistical visualization audit."""
    rows = tuple(an.statistical_visualization_audit(corpus))
    columns = (
        "Magnitude\ncontext",
        "Range\nshown",
        "Comparison\nshown",
        "Source\nshown",
        "Method\ntested",
    )
    values = tuple(
        (
            row.magnitude_context,
            row.range_or_distribution_disclosure,
            row.sensitivity_or_comparator_disclosure,
            row.source_or_provenance_disclosure,
            row.method_traceability,
        )
        for row in rows
    )
    return StatisticalVisualizationAuditSpec(rows=rows, columns=columns, values=values)


def fig_statistical_visualization_audit(corpus: EntoTechCorpus, path: Path) -> Path:
    """Heatmap of statistical disclosure channels by validated visual method lane."""
    spec = _build_statistical_visualization_audit_spec(corpus)
    matrix = np.array(spec.values, dtype=float)
    fig, ax = plt.subplots(figsize=(14.5, 10.2))
    fig.set_layout_engine("none")
    fig.subplots_adjust(left=0.285, right=0.985, top=0.86, bottom=0.19)
    ax.imshow(matrix, cmap=ListedColormap(["#fff7bc", "#006837"]), vmin=0, vmax=1)
    ax.set_title(
        "Statistical Visualization Audit - Disclosure Before Decision Claims",
        pad=16,
    )
    ax.set_xticks(range(len(spec.columns)))
    ax.set_xticklabels(spec.columns, fontsize=10.5)
    ax.set_yticks(range(len(spec.rows)))
    ax.set_yticklabels(
        [
            f"{_wrap_label(row.lane, 24)}\n"
            f"{row.disclosure_score}/{row.max_score} channels - figs "
            f"{', '.join(str(n) for n in row.figure_numbers)}"
            for row in spec.rows
        ],
        fontsize=8.2,
    )
    ax.set_xlabel("Statistical disclosure channel")
    ax.set_ylabel("Validated method lane")
    ax.set_xticks(np.arange(-0.5, len(spec.columns), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(spec.rows), 1), minor=True)
    ax.grid(which="minor", color="white", linestyle="-", linewidth=2)
    ax.tick_params(which="minor", bottom=False, left=False)

    for i, row_values in enumerate(spec.values):
        for j, present in enumerate(row_values):
            ax.text(
                j,
                i,
                "yes" if present else "scoped",
                ha="center",
                va="center",
                fontsize=9.4,
                fontweight="bold",
                color="#ffffff" if present else "#6b2500",
                path_effects=_text_halo(1.8) if not present else None,
            )

    fig.text(
        0.30,
        0.905,
        "Dark cells: channel present. Pale cells: scoped to the lane's decision question.",
        fontsize=10.5,
        color="#333333",
    )
    scholarship_note = (
        "Rows come from analysis.statistical_visualization_audit(); scholarship keys: "
        + ", ".join(an.visualization_scholarship_keys())
        + ". This is a disclosure audit, not an aesthetic score."
    )
    ax.text(
        0,
        -0.17,
        _wrap_label(scholarship_note, 122),
        transform=ax.transAxes,
        fontsize=9.6,
        color="#333333",
    )
    return _save(fig, path)


def _build_visualization_scholarship_matrix_spec(
    corpus: EntoTechCorpus,
) -> VisualizationScholarshipMatrixSpec:
    """Build Figure 42 from the validated visualization-scholarship source ledger."""
    if not corpus.sectors:
        raise ValueError("visualization scholarship matrix requires a non-empty corpus")
    rows = tuple(an.visualization_scholarship_rows())
    channels = (
        "magnitude_context",
        "range_or_distribution",
        "sensitivity_or_comparator",
        "source_or_provenance",
        "method_traceability",
    )
    columns = (
        "Magnitude\ncontext",
        "Range\nshown",
        "Comparison\nshown",
        "Source\nshown",
        "Method\ntested",
    )
    values = tuple(tuple(channel in row.channels for channel in channels) for row in rows)
    source_type_counts = tuple(sorted(Counter(row.source_type for row in rows).items()))
    newest_checked_date = max(row.checked_date for row in rows).isoformat()
    return VisualizationScholarshipMatrixSpec(
        rows=rows,
        channels=channels,
        columns=columns,
        values=values,
        source_type_counts=source_type_counts,
        newest_checked_date=newest_checked_date,
    )


def fig_visualization_scholarship_matrix(corpus: EntoTechCorpus, path: Path) -> Path:
    """Heatmap of statistical-graphics sources by governed disclosure channel."""
    spec = _build_visualization_scholarship_matrix_spec(corpus)
    matrix = np.array(spec.values, dtype=float)
    fig_h = max(11.2, 0.29 * len(spec.rows) + 4.0)
    fig, ax = plt.subplots(figsize=(15.6, fig_h))
    fig.set_layout_engine("none")
    fig.subplots_adjust(left=0.34, right=0.985, top=0.84, bottom=0.16)
    ax.imshow(matrix, cmap=ListedColormap(["#f3f4f6", "#238443"]), vmin=0, vmax=1)
    ax.set_aspect("auto")
    fig.suptitle(
        "Visualization Scholarship Provenance Matrix - Source to Disclosure Channel",
        y=0.965,
        fontsize=21,
        fontweight="bold",
    )
    ax.set_xticks(range(len(spec.columns)))
    ax.set_xticklabels(spec.columns, fontsize=10.8)
    ax.set_yticks(range(len(spec.rows)))
    ax.set_yticklabels(
        [
            f"{row.key}\n{row.source_type.replace('_', ' ')}"
            + (f" - {row.year}" if row.year is not None else "")
            for row in spec.rows
        ],
        fontsize=7.3,
    )
    ax.set_xlabel("Disclosure channel governed")
    ax.set_ylabel("Validated visualization-scholarship source")
    ax.set_xticks(np.arange(-0.5, len(spec.columns), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(spec.rows), 1), minor=True)
    ax.grid(which="minor", color="white", linestyle="-", linewidth=2)
    ax.tick_params(which="minor", bottom=False, left=False)

    for i, row_values in enumerate(spec.values):
        for j, present in enumerate(row_values):
            ax.text(
                j,
                i,
                "yes" if present else "",
                ha="center",
                va="center",
                fontsize=8.8,
                fontweight="bold",
                color="#ffffff",
            )

    source_mix = ", ".join(f"{k.replace('_', ' ')}={v}" for k, v in spec.source_type_counts)
    fig.text(
        0.35,
        0.895,
        f"Rows load from data/visualization_scholarship.yaml; checked through "
        f"{spec.newest_checked_date}; source mix: {source_mix}.",
        fontsize=10.5,
        color="#333333",
    )
    ax.text(
        0,
        -0.13,
        _wrap_label(
            "This matrix is the provenance companion to Figure 41. It separates "
            "statistical visualization standards from sector evidence and market "
            "inputs, so method sources can improve without silently changing corpus values.",
            118,
        ),
        transform=ax.transAxes,
        fontsize=9.8,
        color="#333333",
    )
    return _save(fig, path)


def _build_visualization_scholarship_standard_coverage_spec(
    corpus: EntoTechCorpus,
) -> VisualizationScholarshipStandardCoverageSpec:
    """Build Figure 43 from standard-level visualization-scholarship coverage."""
    if not corpus.sectors:
        raise ValueError("visualization standard coverage requires a non-empty corpus")
    rows = tuple(an.visualization_scholarship_standard_summary())
    source_rows = tuple(an.visualization_scholarship_rows())
    newest_checked_date = max(row.checked_date for row in source_rows).isoformat()
    return VisualizationScholarshipStandardCoverageSpec(
        rows=rows,
        standards=tuple(row.standard for row in rows),
        source_counts=tuple(row.source_count for row in rows),
        channel_counts=tuple(row.channel_count for row in rows),
        source_keys=tuple(row.source_keys for row in rows),
        newest_checked_date=newest_checked_date,
    )


def fig_visualization_standard_coverage(corpus: EntoTechCorpus, path: Path) -> Path:
    """Horizontal bars showing source breadth behind each visualization standard."""
    spec = _build_visualization_scholarship_standard_coverage_spec(corpus)
    display_rows = spec.rows[::-1]
    y = np.arange(len(display_rows))
    counts = np.array([row.source_count for row in display_rows])
    channel_counts = np.array([row.channel_count for row in display_rows])
    colors = plt.get_cmap("YlGnBu")(
        (channel_counts - channel_counts.min() + 1) / (np.ptp(channel_counts) + 1)
    )

    fig_h = max(14.5, 0.42 * len(display_rows) + 4.8)
    fig, ax = plt.subplots(figsize=(17.3, fig_h))
    fig.set_layout_engine("none")
    fig.subplots_adjust(left=0.32, right=0.985, top=0.84, bottom=0.13)
    ax.barh(y, counts, color=colors, edgecolor="#1f2937", linewidth=0.9)
    fig.suptitle(
        "Visualization Standard Coverage - Statistical Scholarship Breadth",
        y=0.965,
        fontsize=21,
        fontweight="bold",
    )
    ax.set_xlabel("Validated visualization-scholarship sources")
    ax.set_ylabel("Statistical visualization standard")
    ax.set_yticks(y)
    ax.set_yticklabels(
        [_wrap_label(row.standard.replace("_", " "), 30) for row in display_rows],
        fontsize=8.0,
    )
    ax.set_xlim(0, max(counts) + 3.7)
    ax.xaxis.grid(True, color="#d1d5db", linewidth=0.8)
    ax.set_axisbelow(True)

    for yi, row in zip(y, display_rows, strict=True):
        key_label = ", ".join(row.source_keys[:2])
        if len(row.source_keys) > 2:
            key_label = f"{key_label} +{len(row.source_keys) - 2}"
        ax.text(
            row.source_count + 0.08,
            float(yi),
            f"{row.source_count} src / {row.channel_count} ch | {key_label}",
            va="center",
            fontsize=7.3,
            color="#111827",
            clip_on=False,
        )

    fig.text(
        0.35,
        0.895,
        f"Rows are generated by analysis.visualization_scholarship_standard_summary(); "
        f"source ledger checked through {spec.newest_checked_date}. Darker bars clear "
        f"more disclosure channels.",
        fontsize=10.2,
        color="#333333",
    )
    ax.text(
        0,
        -0.11,
        _wrap_label(
            "Bars expose the source breadth behind the standards used by the two "
            "preceding visual-QA figures. "
            "If any standards fall to the four-source floor under the five-source "
            "monitoring bar, this chart keeps them visible so future visualization "
            "passes can target comparatively thin disclosure norms without changing "
            "market data. "
            "Row labels sample source keys; the manifest stores complete key lists.",
            126,
        ),
        transform=ax.transAxes,
        fontsize=9.5,
        color="#333333",
    )
    return _save(fig, path)


def _build_statistical_visualization_lane_strength_spec(
    corpus: EntoTechCorpus,
) -> StatisticalVisualizationLaneStrengthSpec:
    """Build Figure 44 from lane-level statistical visualization source depth."""
    rows = tuple(an.statistical_visualization_lane_strength(corpus))
    return StatisticalVisualizationLaneStrengthSpec(
        rows=rows,
        lanes=tuple(row.lane for row in rows),
        source_counts=tuple(row.source_count for row in rows),
        standard_counts=tuple(row.standard_count for row in rows),
        weakest_channel_counts=tuple(row.weakest_channel_source_count for row in rows),
    )


def fig_statistical_visualization_lane_strength(corpus: EntoTechCorpus, path: Path) -> Path:
    """Horizontal bars showing source depth behind each statistical visual lane."""
    spec = _build_statistical_visualization_lane_strength_spec(corpus)
    display_rows = tuple(
        sorted(
            spec.rows,
            key=lambda row: (row.source_count, row.standard_count, row.lane),
        )
    )
    y = np.arange(len(display_rows))
    source_counts = np.array([row.source_count for row in display_rows])
    weakest_palette = {
        "source_or_provenance": "#2c7fb8",
        "method_traceability": "#7fcdbb",
        "range_or_distribution": "#fdae61",
        "magnitude_context": "#1a9850",
        "sensitivity_or_comparator": "#756bb1",
    }
    colors = [weakest_palette.get(row.weakest_channels[0], "#737373") for row in display_rows]

    fig, ax = plt.subplots(figsize=(15.6, 9.7))
    fig.set_layout_engine("none")
    fig.subplots_adjust(left=0.30, right=0.985, top=0.82, bottom=0.18)
    ax.barh(y, source_counts, color=colors, edgecolor="#1f2937", linewidth=0.9)
    fig.suptitle(
        "Statistical Visualization Lane Strength - Source Depth by Method Lane",
        y=0.965,
        fontsize=21,
        fontweight="bold",
    )
    ax.set_xlabel("Scholarship sources governing active disclosure channels")
    ax.set_ylabel("Validated method lane")
    ax.set_yticks(y)
    ax.set_yticklabels([_wrap_label(row.lane, 24) for row in display_rows], fontsize=8.6)
    ax.set_xlim(0, max(source_counts) + 3.8)
    ax.xaxis.grid(True, color="#d1d5db", linewidth=0.8)
    ax.set_axisbelow(True)

    for yi, row in zip(y, display_rows, strict=True):
        weak = ", ".join(channel.replace("_", " ") for channel in row.weakest_channels)
        ax.text(
            row.source_count + 0.15,
            float(yi),
            _wrap_label(
                f"{row.source_count} sources / {row.standard_count} standards; "
                f"weakest channel: {weak} ({row.weakest_channel_source_count})",
                76,
            ),
            va="center",
            fontsize=8.0,
            color="#111827",
        )

    fig.text(
        0.31,
        0.895,
        "Rows are generated by analysis.statistical_visualization_lane_strength(); "
        "bar color marks the weakest source-backed disclosure channel family.",
        fontsize=10.2,
        color="#333333",
    )
    ax.text(
        0,
        -0.16,
        _wrap_label(
            "Lane strength counts source keys and standards from the disclosure channels "
            "each lane actually clears in Figure 41. It is not a quality score; it is a "
            "provenance-depth check that makes narrow statistical-graphics obligations visible.",
            126,
        ),
        transform=ax.transAxes,
        fontsize=9.5,
        color="#333333",
    )
    return _save(fig, path)


def _build_visualization_disclosure_channel_depth_spec(
    corpus: EntoTechCorpus,
) -> VisualizationDisclosureChannelDepthSpec:
    """Build Figure 45 from disclosure-channel source, standard, and lane depth."""
    rows = tuple(an.visualization_disclosure_channel_summary(corpus))
    return VisualizationDisclosureChannelDepthSpec(
        rows=rows,
        channels=tuple(row.channel for row in rows),
        source_counts=tuple(row.source_count for row in rows),
        standard_counts=tuple(row.standard_count for row in rows),
        lane_counts=tuple(row.lane_count for row in rows),
        lanes=tuple(row.lanes for row in rows),
    )


def fig_visualization_disclosure_channel_depth(corpus: EntoTechCorpus, path: Path) -> Path:
    """Grouped bars comparing scholarship and usage depth by disclosure channel."""
    spec = _build_visualization_disclosure_channel_depth_spec(corpus)
    display_rows = spec.rows[::-1]
    y = np.arange(len(display_rows))
    bar_h = 0.22
    source_counts = np.array([row.source_count for row in display_rows])
    standard_counts = np.array([row.standard_count for row in display_rows])
    lane_counts = np.array([row.lane_count for row in display_rows])

    fig, ax = plt.subplots(figsize=(14.8, 8.2))
    fig.set_layout_engine("none")
    fig.subplots_adjust(left=0.29, right=0.965, top=0.82, bottom=0.20)
    ax.barh(y + bar_h, source_counts, height=bar_h, color="#2166ac", label="Sources")
    ax.barh(y, standard_counts, height=bar_h, color="#1b9e77", label="Standards")
    ax.barh(y - bar_h, lane_counts, height=bar_h, color="#fdae61", label="Method lanes")
    fig.suptitle(
        "Visualization Disclosure Channel Depth",
        y=0.965,
        fontsize=19,
        fontweight="bold",
    )
    ax.set_xlabel("Count")
    ax.set_ylabel("Statistical disclosure channel")
    ax.xaxis.label.set_fontsize(13)
    ax.yaxis.label.set_fontsize(13)
    ax.set_yticks(y)
    ax.set_yticklabels(
        [_wrap_label(row.channel.replace("_", " "), 28) for row in display_rows],
        fontsize=10.5,
    )
    max_count = max(max(source_counts), max(standard_counts), max(lane_counts))
    ax.set_xlim(0, max_count + 2.8)
    ax.xaxis.grid(True, color="#d1d5db", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.legend(loc="lower right", frameon=True, fontsize=10)

    for yi, source, standard, lane in zip(
        y,
        source_counts,
        standard_counts,
        lane_counts,
        strict=True,
    ):
        y_pos = float(yi)
        ax.text(source + 0.2, y_pos + bar_h, f"{source} src", va="center", fontsize=8.8)
        ax.text(standard + 0.2, y_pos, f"{standard} std", va="center", fontsize=8.8)
        ax.text(lane + 0.2, y_pos - bar_h, f"{lane} lanes", va="center", fontsize=8.8)

    fig.text(
        0.30,
        0.895,
        "Rows are generated by analysis.visualization_disclosure_channel_summary(); "
        "source and standard counts come from data/visualization_scholarship.yaml.",
        fontsize=10.1,
        color="#333333",
    )
    ax.text(
        0,
        -0.16,
        _wrap_label(
            "This channel-depth view separates citation breadth from manuscript use. "
            "A channel can be heavily used by method lanes yet still need additional "
            "scholarship, or citation-rich but applied to fewer decision surfaces.",
            124,
        ),
        transform=ax.transAxes,
        fontsize=9.5,
        color="#333333",
    )
    ax.text(
        0,
        -0.27,
        _wrap_label(
            f"Ledger: {len(an.visualization_scholarship_rows())} validated visualization "
            f"sources, {len({standard for row in spec.rows for standard in row.standards})} "
            f"standards, {len(spec.rows)} disclosure channels. Orange bars count active "
            "validated method lanes rather than citation volume.",
            120,
        ),
        transform=ax.transAxes,
        fontsize=8.8,
        color="#4b5563",
    )
    return _save(fig, path)


def _build_visualization_scholarship_gap_priority_spec(
    corpus: EntoTechCorpus,
) -> VisualizationScholarshipGapPrioritySpec:
    """Build Figure 46 from residual visualization-scholarship gap priorities."""
    if not corpus.sectors:
        raise ValueError("visualization scholarship gap priorities require a non-empty corpus")
    min_sources = 5
    min_channels = 2
    rows = tuple(
        an.visualization_scholarship_gap_priorities(
            min_sources=min_sources,
            min_channels=min_channels,
        )
    )
    live_rows = tuple(row for row in rows if row.priority_score > 0)
    source_rows = an.visualization_scholarship_rows()
    three_source_standard_count = sum(1 for row in rows if row.source_count >= 3)
    two_source_floor_standard_count = sum(1 for row in rows if row.source_count == 2)
    four_source_standard_count = sum(1 for row in rows if row.source_count >= 4)
    three_source_floor_standard_count = sum(1 for row in rows if row.source_count == 3)
    five_source_standard_count = sum(1 for row in rows if row.source_count >= 5)
    four_source_floor_standard_count = sum(1 for row in rows if row.source_count == 4)
    return VisualizationScholarshipGapPrioritySpec(
        rows=rows,
        live_rows=live_rows,
        min_sources=min_sources,
        min_channels=min_channels,
        source_count=len(source_rows),
        standard_count=len(rows),
        three_source_standard_count=three_source_standard_count,
        two_source_floor_standard_count=two_source_floor_standard_count,
        four_source_standard_count=four_source_standard_count,
        three_source_floor_standard_count=three_source_floor_standard_count,
        five_source_standard_count=five_source_standard_count,
        four_source_floor_standard_count=four_source_floor_standard_count,
        source_type_counts=tuple(sorted(Counter(row.source_type for row in source_rows).items())),
        newest_checked_date=max(row.checked_date for row in source_rows).isoformat(),
    )


def fig_visualization_scholarship_gap_priority(
    corpus: EntoTechCorpus,
    path: Path,
) -> Path:
    """Horizontal bars ranking residual visualization-scholarship source gaps."""
    spec = _build_visualization_scholarship_gap_priority_spec(corpus)
    display_rows = spec.live_rows[:18][::-1]
    fig_h = 6.4 if not display_rows else max(8.0, 0.45 * len(display_rows) + 4.2)
    fig, ax = plt.subplots(figsize=(15.2, fig_h))
    fig.set_layout_engine("none")
    fig.subplots_adjust(left=0.31, right=0.985, top=0.82, bottom=0.20)
    fig.suptitle(
        "Visualization Scholarship Gap Priorities",
        y=0.965,
        fontsize=19,
        fontweight="bold",
    )

    if not display_rows:
        ax.axis("off")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.text(
            0.5,
            0.72,
            "No live visualization-scholarship gaps under the current thresholds.",
            ha="center",
            va="center",
            fontsize=15,
            fontweight="bold",
            transform=ax.transAxes,
        )
        cards = (
            ("Sources", f"{spec.source_count}", "validated ledger rows"),
            ("Standards", f"{spec.standard_count}", "named visual standards"),
            (
                "5+ source",
                f"{spec.five_source_standard_count}",
                "standards deepened",
            ),
            ("Live gaps", f"{len(spec.live_rows)}", "priority score > 0"),
            (
                "4-source floor",
                f"{spec.four_source_floor_standard_count}",
                "watchlist standards",
            ),
            (
                "Threshold",
                f"{spec.min_sources}+ src\n{spec.min_channels}+ ch",
                "per standard",
            ),
        )
        card_colors = ("#e0f2fe", "#dcfce7", "#fef3c7", "#ede9fe", "#fee2e2", "#f5f5f4")
        for i, (label, value, detail) in enumerate(cards):
            x = 0.035 + i * 0.158
            rect = FancyBboxPatch(
                (x, 0.36),
                0.135,
                0.22,
                boxstyle="round,pad=0.012,rounding_size=0.018",
                transform=ax.transAxes,
                linewidth=1.0,
                edgecolor="#334155",
                facecolor=card_colors[i],
            )
            ax.add_patch(rect)
            ax.text(
                x + 0.0675,
                0.525,
                value,
                transform=ax.transAxes,
                ha="center",
                va="center",
                fontsize=13.5 if label == "Threshold" else 17,
                fontweight="bold",
                color="#111827",
                linespacing=0.9,
            )
            ax.text(
                x + 0.0675,
                0.455,
                label,
                transform=ax.transAxes,
                ha="center",
                va="center",
                fontsize=10.5,
                fontweight="bold",
                color="#334155",
            )
            ax.text(
                x + 0.0675,
                0.405,
                detail,
                transform=ax.transAxes,
                ha="center",
                va="center",
                fontsize=8.6,
                color="#475569",
            )
        source_mix = ", ".join(
            f"{source_type.replace('_', ' ')}={count}"
            for source_type, count in spec.source_type_counts
        )
        ax.text(
            0.5,
            0.25,
            f"Checked through {spec.newest_checked_date}; source mix: {source_mix}.",
            transform=ax.transAxes,
            ha="center",
            va="center",
            fontsize=10.1,
            color="#374151",
        )
    else:
        y = np.arange(len(display_rows))
        scores = np.array([row.priority_score for row in display_rows])
        colors = [
            "#d73027"
            if row.missing_source_count and row.missing_channel_count
            else "#fc8d59"
            if row.missing_source_count
            else "#91bfdb"
            for row in display_rows
        ]
        ax.barh(y, scores, color=colors, edgecolor="#1f2937", linewidth=0.9)
        ax.set_xlabel("Priority score")
        ax.set_ylabel("Visualization standard")
        ax.set_yticks(y)
        ax.set_yticklabels(
            [_wrap_label(row.standard.replace("_", " "), 30) for row in display_rows],
            fontsize=8.5,
        )
        ax.set_xlim(0, max(scores) + 4.8)
        ax.xaxis.grid(True, color="#d1d5db", linewidth=0.8)
        ax.set_axisbelow(True)
        for yi, row in zip(y, display_rows, strict=True):
            ax.text(
                row.priority_score + 0.12,
                float(yi),
                _wrap_label(
                    f"{row.source_count} src / {row.channel_count} ch; "
                    f"{row.next_action}; keys: {', '.join(row.source_keys)}",
                    82,
                ),
                va="center",
                fontsize=7.8,
                color="#111827",
            )

    fig.text(
        0.32,
        0.895,
        "Rows are generated by analysis.visualization_scholarship_gap_priorities(); "
        f"thresholds are >= {spec.min_sources} sources and >= {spec.min_channels} "
        "disclosure channels per standard.",
        fontsize=10.1,
        color="#333333",
    )
    if display_rows:
        footer_text = (
            f"Ledger: {spec.source_count} visualization-scholarship sources and "
            f"{spec.standard_count} standards. Scores add 3 points for each "
            "missing source and 2 points for each missing disclosure channel, "
            "so the chart prioritizes source acquisition before wider application."
        )
    else:
        footer_text = (
            f"Ledger: {spec.source_count} visualization-scholarship sources and "
            f"{spec.standard_count} standards; {spec.five_source_standard_count} "
            "standards now clear five-source depth. The gap-score rule remains "
            "registered: 3 points per missing source and 2 per missing disclosure "
            "channel if a future source pass reopens the queue."
        )
    ax.text(
        0,
        -0.17,
        _wrap_label(footer_text, 124),
        transform=ax.transAxes,
        fontsize=9.2,
        color="#333333",
    )
    return _save(fig, path)


def render_all(corpus: EntoTechCorpus, out_dir: Path) -> list[Path]:
    """Render every standard figure; returns the list of written paths."""
    os.environ.setdefault("MPLBACKEND", "Agg")
    out_dir.mkdir(parents=True, exist_ok=True)
    expected = set(expected_figure_filenames())
    for stale in out_dir.glob("*.png"):
        if stale.name not in expected:
            stale.unlink()
    renderers: dict[str, Callable[[Path], Path]] = {
        "graphical_abstract": lambda p: fig_graphical_abstract(corpus, p),
        "executive_visual_summary": lambda p: fig_executive_visual_summary(corpus, p),
        "provenance": lambda p: fig_provenance(corpus, p),
        "evidence_maturity_matrix": lambda p: fig_evidence_maturity_matrix(corpus, p),
        "methods_figure_map": lambda p: fig_methods_figure_map(corpus, p),
        "tam_overlap_bridge": lambda p: fig_tam_overlap_waterfall(corpus, p),
        "sector_market_bar": lambda p: fig_sector_market_bar(corpus, p),
        "frontier_landscape": lambda p: fig_frontier_landscape(corpus, p),
        "market_composition": lambda p: fig_market_composition(corpus, p),
        "landscape_bubble": lambda p: fig_market_cagr_bubble(corpus, p),
        "tech_tree": lambda p: fig_tech_tree(corpus, p),
        "capability_leverage": lambda p: fig_leverage(corpus, p),
        "capability_reach": lambda p: fig_capability_reach(corpus, p),
        "fermi_tornado": lambda p: fig_fermi_tornado(corpus, "feed_protein_displaceable", p),
        "fermi_distribution": lambda p: fig_fermi_distribution(
            corpus, "feed_protein_displaceable", p
        ),
        "fermi_correlation_bands": lambda p: fig_fermi_correlation_bands(
            corpus, "feed_protein_displaceable", p
        ),
        "experience_curve": lambda p: fig_experience_curve(corpus, "insect_feed_meal", p),
        "aggregate_scenario_fan": lambda p: fig_aggregate_scenario_fan(corpus, p),
        "projection_fan": lambda p: fig_projection_fan(corpus, "insect_feed", p),
        "tam_sam_som": lambda p: fig_tam_sam_som(corpus, "insect_feed", p),
        "aggregate_mc": lambda p: fig_aggregate_mc(corpus, p),
        "cagr_vs_logistic": lambda p: fig_cagr_vs_logistic(corpus, "insect_feed", p),
        "scenario_expected_value": lambda p: fig_scenario_expected_value(corpus, p),
        "time_to_tam_saturation": lambda p: fig_time_to_tam_saturation(corpus, p),
        "business_plan_comparison": lambda p: fig_business_plan_comparison(corpus, p),
        "payback_curves": lambda p: fig_payback_curves(corpus, p),
        "terminal_value_bracket": lambda p: fig_terminal_value_bracket(corpus, p),
        "mirr_vs_irr": lambda p: fig_mirr_vs_irr(corpus, p),
        "npv_discount_sensitivity": lambda p: fig_npv_discount_sensitivity(corpus, p),
        "trl_readiness": lambda p: fig_trl_readiness(corpus, p),
        "frontier_fermi": lambda p: fig_fermi_distribution(
            corpus, "acoustic_abatement_addressable", p
        ),
        "risk_return": lambda p: fig_risk_return(corpus, p),
        "risk_heatmap": lambda p: fig_sector_risk_heatmap(corpus, p),
        "sector_attractiveness": lambda p: fig_sector_attractiveness(corpus, p),
        "growth_waterfall": lambda p: fig_growth_waterfall(corpus, p),
        "aggregate_cagr_sensitivity": lambda p: fig_aggregate_cagr_sensitivity(corpus, p),
        "visual_coverage_matrix": lambda p: fig_visual_coverage_matrix(corpus, p),
        "source_freshness_heatmap": lambda p: fig_source_freshness_heatmap(corpus, p),
        "evidence_source_mix": lambda p: fig_evidence_source_mix(corpus, p),
        "recalibration_delta": lambda p: fig_recalibration_delta(corpus, p),
        "frontier_diligence_ladder": lambda p: fig_frontier_diligence_ladder(corpus, p),
        "statistical_visualization_audit": lambda p: fig_statistical_visualization_audit(corpus, p),
        "visualization_scholarship_matrix": lambda p: fig_visualization_scholarship_matrix(
            corpus, p
        ),
        "visualization_standard_coverage": lambda p: fig_visualization_standard_coverage(corpus, p),
        "statistical_visualization_lane_strength": (
            lambda p: fig_statistical_visualization_lane_strength(corpus, p)
        ),
        "visualization_disclosure_channel_depth": (
            lambda p: fig_visualization_disclosure_channel_depth(corpus, p)
        ),
        "visualization_scholarship_gap_priority": (
            lambda p: fig_visualization_scholarship_gap_priority(corpus, p)
        ),
    }
    paths: list[Path] = []
    for entry in RENDERED_FIGURE_ENTRIES:
        paths.append(renderers[entry.renderer_key](out_dir / entry.filename))
    return paths
