"""Validate rendered EntoTech figures and generate visual QA artifacts."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.image as mpimg  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from entotech import analysis as an  # noqa: E402
from entotech import (
    figure_quality,  # noqa: E402
    figures,  # noqa: E402
)
from entotech.corpus import EntoTechCorpus  # noqa: E402
from entotech.project_paths import FIGURES_DIR  # noqa: E402

MIN_WIDTH = 1200
MIN_HEIGHT = 800
MAX_CLIPPED_TEXT = 7
MAX_TEXT_OVERLAPS = 4
CONTACT_ROWS = 3
CONTACT_COLS = 3
RUBRIC_COLUMNS = (
    ("question_clarity", "Question"),
    ("encoding_fit", "Encoding"),
    ("label_caption_clarity", "Labels/caption"),
    ("provenance_visibility", "Provenance"),
    ("pdf_legibility", "PDF"),
    ("html_legibility", "HTML"),
    ("editorial_framing", "Editorial framing"),
    ("layout_readability", "Layout QA"),
    ("redundancy", "Redundancy"),
)
ENCODING_TERMS = (
    "axis",
    "band",
    "bar",
    "bubble",
    "curve",
    "dashboard",
    "diagram",
    "distribution",
    "fan",
    "funnel",
    "heatmap",
    "histogram",
    "line",
    "map",
    "matrix",
    "panel",
    "pareto",
    "rank",
    "scatter",
    "tile",
    "treemap",
    "waterfall",
)
EDITORIAL_BRIEF_FIELDS = (
    "decision_question",
    "insight_title",
    "data_relationship",
    "interpretation_risk",
    "review_focus",
)


def _image_stats(path: Path) -> tuple[int, int, float]:
    """Return width, height, and pixel standard deviation for a PNG."""
    image = mpimg.imread(path)
    height, width = image.shape[:2]
    return int(width), int(height), float(np.nanstd(image))


def _png_fingerprint_matches(path: Path, layout: dict[str, Any]) -> bool:
    """Return whether a layout sidecar's fingerprint matches the current PNG."""
    if not path.exists():
        return False
    expected_size = layout.get("png_size_bytes")
    expected_sha256 = layout.get("png_sha256")
    if (
        isinstance(expected_size, bool)
        or not isinstance(expected_size, int)
        or not isinstance(expected_sha256, str)
    ):
        return False
    png_bytes = path.read_bytes()
    if len(png_bytes) != expected_size:
        return False
    return hashlib.sha256(png_bytes).hexdigest() == expected_sha256


def _layout_readability(path: Path) -> dict[str, Any]:
    """Load a layout sidecar and bind it to the PNG it describes."""
    layout = figure_quality.layout_readability(path)
    if not layout.get("exists"):
        return layout
    return {**layout, "png_fingerprint_valid": _png_fingerprint_matches(path, layout)}


def _contact_sheets(fig_dir: Path, review_dir: Path, rows: list[dict[str, Any]]) -> list[str]:
    """Write paginated contact sheets and return their filenames."""
    review_dir.mkdir(parents=True, exist_ok=True)
    for old in review_dir.glob("contact_sheet_*.png"):
        old.unlink()
    page_size = CONTACT_ROWS * CONTACT_COLS
    written: list[str] = []
    for page_idx in range(0, len(rows), page_size):
        page = rows[page_idx : page_idx + page_size]
        fig, axes = plt.subplots(CONTACT_ROWS, CONTACT_COLS, figsize=(16, 12))
        fig.subplots_adjust(left=0.02, right=0.98, top=0.94, bottom=0.03, hspace=0.18, wspace=0.08)
        fig.suptitle(
            f"EntoTech Figure QA Contact Sheet {len(written) + 1}",
            fontsize=18,
            fontweight="bold",
        )
        flat_axes = list(axes.ravel())
        for ax, row in zip(flat_axes, page, strict=False):
            ax.axis("off")
            path = fig_dir / row["filename"]
            if path.exists():
                ax.imshow(mpimg.imread(path))
            title = (
                f"Figure {row['number']}: {row['slug']}\n"
                f"{row['width']}x{row['height']} px · {row['status']}"
            )
            ax.set_title(title, fontsize=9.5, fontweight="bold", color=row["status_color"])
        for ax in flat_axes[len(page) :]:
            ax.axis("off")
        out = review_dir / f"contact_sheet_{len(written) + 1:02d}.png"
        fig.savefig(out, dpi=150)
        plt.close(fig)
        written.append(str(out.relative_to(fig_dir.parent)))
    return written


def _status(ok: bool) -> str:
    """Return the manifest status token for a boolean check."""
    return "pass" if ok else "fail"


def _rubric_for_row(row: dict[str, Any], *, min_width: int, min_height: int) -> dict[str, str]:
    """Score a rendered figure against the reader-facing visual audit rubric."""
    caption = row["caption"].strip()
    caption_lower = caption.lower()
    alt_text = row["alt_text"].strip()
    checks = row["checks"]
    brief = row["editorial_brief"]
    complete_brief = all(
        isinstance(brief.get(field), str) and len(brief[field].strip()) >= 40
        for field in EDITORIAL_BRIEF_FIELDS
    )
    return {
        "question_clarity": _status(bool(row["section"] and row["role"] and len(caption) >= 100)),
        "encoding_fit": _status(any(term in caption_lower for term in ENCODING_TERMS)),
        "label_caption_clarity": _status(len(caption) >= 120 and len(alt_text) >= 40),
        "provenance_visibility": _status(
            bool(
                figures.PROVENANCE_FOOTER
                and checks["exists"]
                and row["source_key_count"]
                and row.get("source_key_scope")
                and row.get("data_files")
                and row["layout_readability"].get("provenance_footer_rendered", False)
            )
        ),
        "pdf_legibility": _status(row["width"] >= min_width and row["height"] >= min_height),
        "html_legibility": _status(checks["nonblank"] and row["file_size_bytes"] > 1000),
        "editorial_framing": _status(
            row["decision_question"].endswith("?")
            and len(row["insight_title"]) >= 40
            and complete_brief
            and row["data_relationship"] == brief["data_relationship"]
            and row["interpretation_risk"] == brief["interpretation_risk"]
            and row["review_focus"] == brief["review_focus"]
        ),
        "layout_readability": _status(
            row["layout_readability"].get("png_fingerprint_valid") is True
            and row["layout_readability"]["exists"]
            and row["layout_readability"]["text_count"] > 0
            and row["layout_readability"]["min_body_font_size"] >= 8.0
            and row["layout_readability"]["clipped_text_count"] <= MAX_CLIPPED_TEXT
            and row["layout_readability"]["text_overlap_count"] <= MAX_TEXT_OVERLAPS
        ),
        "redundancy": _status(bool(row["renderer_key"]) and row["slug"] in row["filename"]),
    }


def _rel(path: Path, base: Path) -> str:
    """Return a stable relative path when possible."""
    try:
        return str(path.relative_to(base))
    except ValueError:
        return str(path)


def _write_audit_report(report_path: Path, manifest: dict[str, Any]) -> None:
    """Write a Markdown rubric report for manual PDF/HTML figure review."""
    report_path.parent.mkdir(parents=True, exist_ok=True)
    figures_rows = manifest["figures"]
    lines = [
        "# EntoTech Figure Audit",
        "",
        "Generated from the FigureEntry registry, rendered PNG checks, and the visual "
        "hardening rubric used for PDF/HTML acceptance.",
        "",
        f"- Figure count: {manifest['figure_count']}",
        f"- All valid: {manifest['all_valid']}",
        f"- Missing files: {len(manifest['missing_filenames'])}",
        f"- Stale files: {len(manifest['stale_filenames'])}",
        f"- Stale layout sidecars: {len(manifest['stale_layout_filenames'])}",
        f"- Contact sheets: {len(manifest['contact_sheets'])}",
        "",
        "## Rubric Pass Counts",
        "",
    ]
    total = len(figures_rows)
    for key, label in RUBRIC_COLUMNS:
        passed = sum(1 for row in figures_rows if row["rubric"][key] == "pass")
        lines.append(f"- {label}: {passed}/{total}")
    lines.extend(
        [
            "",
            "## Figure-Level Review",
            "",
            "| # | Figure | Section | Role | Decision brief | Method lane | "
            "Sources | Dimensions | Status | Rubric |",
            "| --- | --- | --- | --- | --- | --- | ---: | --- | --- | --- |",
        ]
    )
    for row in figures_rows:
        rubric = ", ".join(f"{label}: {row['rubric'][key]}" for key, label in RUBRIC_COLUMNS)
        lane = ", ".join(row["method_validation_lanes"])
        brief = (
            f"{row['decision_question']} Data: {row['data_relationship']} "
            f"Risk: {row['interpretation_risk']}"
        )
        lines.append(
            f"| {row['number']} | {row['filename']} | {row['section']} | {row['role']} | "
            f"{brief} | {lane} | {row['source_key_count']} | {row['width']}x{row['height']} | "
            f"{row['status']} | {rubric} |"
        )
    lines.append("")
    report_path.write_text("\n".join(lines), encoding="utf-8")


def build_figure_manifest(
    fig_dir: Path = FIGURES_DIR,
    *,
    manifest_path: Path | None = None,
    review_dir: Path | None = None,
    audit_path: Path | None = None,
    min_width: int = MIN_WIDTH,
    min_height: int = MIN_HEIGHT,
) -> dict[str, Any]:
    """Validate PNGs against the registry and write manifest/contact-sheet artifacts."""
    manifest_path = manifest_path or (fig_dir / "figure_manifest.json")
    review_dir = review_dir or (fig_dir / "review")
    audit_path = audit_path or (fig_dir / "figure_audit.md")
    expected = {entry.filename for entry in figures.RENDERED_FIGURE_ENTRIES}
    present_pngs = {p.name for p in fig_dir.glob("*.png")}
    stale = sorted(present_pngs - expected)
    missing = sorted(expected - present_pngs)
    expected_layouts = {
        Path(name).with_suffix(".layout.json").name for name in figures.expected_figure_filenames()
    }
    present_layouts = {p.name for p in fig_dir.glob("*.layout.json")}
    stale_layouts = sorted(present_layouts - expected_layouts)
    corpus = EntoTechCorpus.load()
    corpus_source_keys = figures.corpus_source_keys(corpus)
    method_rows = an.method_validation_matrix(corpus)
    method_by_figure = {
        figure_number: row for row in method_rows for figure_number in row.figure_numbers
    }
    method_test_modules = sorted({test for row in method_rows for test in row.test_modules})

    def _method_payload(entry: figures.FigureEntry) -> dict[str, Any]:
        if entry.number == 0:
            return {
                "method_validation_lanes": ["Cover graphical abstract"],
                "method_engine_methods": ["figures.fig_graphical_abstract"],
                "method_data_inputs": ["data/*.yaml", "data/evidence_register.yaml"],
                "method_test_modules": ["tests/test_figures.py"],
                "method_validation_contracts": [
                    "Cover spec values are asserted against the live corpus.",
                ],
            }
        row = method_by_figure[entry.number]
        return {
            "method_validation_lanes": [row.lane],
            "method_engine_methods": list(row.engine_methods),
            "method_data_inputs": list(row.data_inputs),
            "method_test_modules": list(row.test_modules),
            "method_validation_contracts": [row.validation_contract],
        }

    rows: list[dict[str, Any]] = []
    for entry in figures.RENDERED_FIGURE_ENTRIES:
        path = fig_dir / entry.filename
        provenance = figures.figure_provenance_payload(entry, corpus)
        method_payload = _method_payload(entry)
        width = height = 0
        std = 0.0
        # Directory-level staleness (stray PNGs / orphaned sidecars) is a manifest
        # gate, not a per-figure property: one unrelated orphan must not mark every
        # correctly-rendered figure as failed.
        checks = {
            "exists": path.exists(),
            "min_dimensions": False,
            "nonblank": False,
        }
        if path.exists():
            width, height, std = _image_stats(path)
            checks["min_dimensions"] = width >= min_width and height >= min_height
            checks["nonblank"] = std > 0.001
        row: dict[str, Any] = {
            "number": entry.number,
            "slug": entry.slug,
            "filename": entry.filename,
            "caption": entry.caption,
            "alt_text": entry.alt_text,
            "decision_question": entry.decision_question,
            "insight_title": entry.insight_title,
            "data_relationship": entry.data_relationship,
            "interpretation_risk": entry.interpretation_risk,
            "review_focus": entry.review_focus,
            "editorial_brief": entry.editorial_brief,
            "section": entry.section,
            "role": entry.role,
            "renderer_key": entry.renderer_key,
            "width": width,
            "height": height,
            "file_size_bytes": path.stat().st_size if path.exists() else 0,
            "pixel_stddev": round(std, 6),
            "layout_readability": _layout_readability(path),
            **provenance,
            **method_payload,
            "checks": checks,
        }
        rubric = _rubric_for_row(row, min_width=min_width, min_height=min_height)
        row["rubric"] = rubric
        valid = all(checks.values()) and all(value == "pass" for value in rubric.values())
        row["status"] = "pass" if valid else "fail"
        row["status_color"] = "#1a9850" if valid else "#b2182b"
        rows.append(row)

    contact_sheets = _contact_sheets(fig_dir, review_dir, rows)
    manifest = {
        "figure_count": len(figures.RENDERED_FIGURE_ENTRIES),
        "body_figure_count": len(figures.FIGURE_ENTRIES),
        "cover_figure_count": 1,
        "expected_filenames": figures.expected_figure_filenames(),
        "missing_filenames": missing,
        "stale_filenames": stale,
        "stale_layout_filenames": stale_layouts,
        "minimum_dimensions": {"width": min_width, "height": min_height},
        "all_valid": (
            not missing
            and not stale
            and not stale_layouts
            and all(row["status"] == "pass" for row in rows)
        ),
        "provenance_footer": figures.PROVENANCE_FOOTER,
        "corpus_source_keys": corpus_source_keys,
        "corpus_source_key_count": len(corpus_source_keys),
        "method_validation_lane_count": len(method_rows),
        "method_validation_figure_count": len(method_by_figure),
        "method_validation_test_modules": method_test_modules,
        "method_validation_test_module_count": len(method_test_modules),
        "contact_sheets": contact_sheets,
        "audit_report": _rel(audit_path, fig_dir.parent),
        "figures": [{k: v for k, v in row.items() if k != "status_color"} for row in rows],
    }
    _write_audit_report(audit_path, manifest)
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest
