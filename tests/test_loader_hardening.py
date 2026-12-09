"""Regression tests for fail-closed loader and figure-sidecar hardening."""

from __future__ import annotations

import hashlib
import json
import textwrap
from pathlib import Path
from typing import Any

import pytest

from entotech import evidence as ev
from entotech import figure_validation as fv
from entotech import figures
from entotech import visualization_scholarship as vs
from entotech.corpus import EntoTechCorpus


def _refs(tmp_path: Path, *keys: str) -> Path:
    path = tmp_path / "99_references.md"
    path.write_text(
        "\n".join(f"- **[{key}]** Example source." for key in keys) + "\n",
        encoding="utf-8",
    )
    return path


def _evidence_yaml(value: str = "1") -> str:
    return textwrap.dedent(f"""\
        meta:
          note: "Test register."
        evidence:
          - id: test_record
            topic: test_topic
            sector_ids: [insect_feed]
            capability_ids: [mass_rearing]
            statement: "A sourced statement."
            value: {value}
            source_key: TEST-EVID-2026
            source_url: https://example.test/evidence
            source_type: official
            confidence: high
            tag: FACT
            checked_date: "2026-06-22"
            paper_use: "Exercise the loader."
        """)


def _register(tmp_path: Path, body: str) -> Path:
    path = tmp_path / "evidence_register.yaml"
    path.write_text(body, encoding="utf-8")
    return path


def _load_evidence(tmp_path: Path, value: str = "1") -> ev.EvidenceRecord:
    return ev.load_evidence_register(
        _register(tmp_path, _evidence_yaml(value)),
        references_path=_refs(tmp_path, "TEST-EVID-2026"),
    )[0]


def _scholarship_yaml(key: str = "TEST-VIS-2026") -> str:
    return textwrap.dedent(f"""\
        meta:
          as_of: "2026-06-05"
          note: "Test ledger."
        sources:
          - key: {key}
            title: Test visualization source
            source_url: https://example.test/visualization
            source_type: peer_reviewed
            checked_date: "2026-06-05"
            standards: [perceptual_accuracy]
            channels: [magnitude_context]
            contribution: "Validates a figure-disclosure rule."
            paper_use: "Bind the figure rule to a source."
        """)


def _ledger(tmp_path: Path, body: str) -> Path:
    path = tmp_path / "visualization_scholarship.yaml"
    path.write_text(body, encoding="utf-8")
    return path


# --- 1. Source keys must be reference definition bullets, not prose mentions ---


def test_scholarship_prose_only_reference_mention_does_not_count(tmp_path):
    refs = _refs(tmp_path, "REAL-KEY")
    refs.write_text(
        refs.read_text(encoding="utf-8") + "Prose mentions [PROSEONLY] without defining it.\n",
        encoding="utf-8",
    )
    assert vs._source_keys(refs) == {"REAL-KEY"}
    with pytest.raises(ValueError, match="missing from references"):
        vs.load_visualization_scholarship(
            _ledger(tmp_path, _scholarship_yaml("PROSEONLY")),
            references_path=refs,
        )


def test_scholarship_definition_bullet_is_accepted(tmp_path):
    refs = _refs(tmp_path, "PROSEONLY")
    rows = vs.load_visualization_scholarship(
        _ledger(tmp_path, _scholarship_yaml("PROSEONLY")),
        references_path=refs,
    )
    assert [row.key for row in rows] == ["PROSEONLY"]


# --- 2. Meta and string-tuple validation fail closed ---


def test_evidence_rejects_unknown_meta_key(tmp_path):
    body = _evidence_yaml().replace(
        '  note: "Test register."',
        '  note: "Test register."\n  unexpected: 1',
    )
    with pytest.raises(ValueError, match="meta unknown keys"):
        ev.load_evidence_register(
            _register(tmp_path, body),
            references_path=_refs(tmp_path, "TEST-EVID-2026"),
        )


@pytest.mark.parametrize(
    ("field", "original"),
    [
        ("sector_ids", "[insect_feed]"),
        ("capability_ids", "[mass_rearing]"),
    ],
)
def test_evidence_rejects_whitespace_only_ids(tmp_path, field: str, original: str):
    body = _evidence_yaml().replace(f"{field}: {original}", f'{field}: ["   "]')
    with pytest.raises(ValueError, match="non-empty strings"):
        ev.load_evidence_register(
            _register(tmp_path, body),
            references_path=_refs(tmp_path, "TEST-EVID-2026"),
        )


def test_scholarship_rejects_unknown_meta_key(tmp_path):
    body = _scholarship_yaml().replace(
        '  note: "Test ledger."',
        '  note: "Test ledger."\n  unexpected: 1',
    )
    with pytest.raises(ValueError, match="meta unknown keys"):
        vs.load_visualization_scholarship(
            _ledger(tmp_path, body),
            references_path=_refs(tmp_path, "TEST-VIS-2026"),
        )


@pytest.mark.parametrize(
    ("field", "original"),
    [
        ("standards", "[perceptual_accuracy]"),
        ("channels", "[magnitude_context]"),
    ],
)
def test_scholarship_rejects_whitespace_only_entries(tmp_path, field: str, original: str):
    body = _scholarship_yaml().replace(f"{field}: {original}", f'{field}: ["   "]')
    with pytest.raises(ValueError, match="non-empty strings"):
        vs.load_visualization_scholarship(
            _ledger(tmp_path, body),
            references_path=_refs(tmp_path, "TEST-VIS-2026"),
        )


# --- 3. Fractional evidence values must not be truncated ---


def test_value_as_int_rejects_fractional_float(tmp_path):
    record = _load_evidence(tmp_path, "1999.7")
    assert record.value == 1999.7
    with pytest.raises(ValueError, match="numeric integer"):
        record.value_as_int()


def test_value_as_int_accepts_integer_valued_float(tmp_path):
    record = _load_evidence(tmp_path, "2024.0")
    assert isinstance(record.value, float)
    assert record.value_as_int() == 2024


# --- 4. Layout sidecars must fingerprint the PNG they describe ---


def _fingerprinted_png(tmp_path: Path) -> tuple[Path, dict[str, Any]]:
    png = tmp_path / "figure.png"
    payload = b"\x89PNG\r\n\x1a\nopaque-test-payload"
    png.write_bytes(payload)
    layout: dict[str, Any] = {
        "text_count": 5,
        "min_font_size": 9.0,
        "min_body_font_size": 8.5,
        "clipped_text_count": 0,
        "text_overlap_count": 0,
        "provenance_footer_rendered": True,
        "png_sha256": hashlib.sha256(payload).hexdigest(),
        "png_size_bytes": len(payload),
    }
    png.with_suffix(".layout.json").write_text(json.dumps(layout), encoding="utf-8")
    return png, layout


def _rubric_row(layout: dict[str, Any]) -> dict[str, Any]:
    brief = {
        "decision_question": "Can the figure be read without label collisions?",
        "insight_title": "A layout sidecar must bind to the PNG it describes",
        "data_relationship": "Sidecar fingerprint regression row for readability validation",
        "interpretation_risk": "A stale sidecar can describe a different render than the PNG",
        "review_focus": "Reject layout reports that do not fingerprint the current PNG",
    }
    return {
        "caption": "Bar chart " + "with a clear claim and enough detail. " * 5,
        "alt_text": "Readable alternate text for the figure under review.",
        "checks": {"exists": True, "nonblank": True},
        "section": "figure qa",
        "role": "landscape",
        "source_key_count": 1,
        "width": fv.MIN_WIDTH,
        "height": fv.MIN_HEIGHT,
        "file_size_bytes": 2000,
        **brief,
        "editorial_brief": brief,
        "layout_readability": layout,
        "renderer_key": "fig_sector_market_bar",
        "slug": "01_sector_market_bar",
        "filename": "01_sector_market_bar.png",
    }


def _layout_rubric(layout: dict[str, Any]) -> str:
    return fv._rubric_for_row(
        _rubric_row(layout),
        min_width=fv.MIN_WIDTH,
        min_height=fv.MIN_HEIGHT,
    )["layout_readability"]


def test_layout_rubric_passes_with_matching_fingerprint(tmp_path):
    png, _ = _fingerprinted_png(tmp_path)
    layout = fv._layout_readability(png)
    assert layout["png_fingerprint_valid"] is True
    assert _layout_rubric(layout) == "pass"


@pytest.mark.parametrize(
    "mutation",
    ["missing_sha256", "missing_size", "wrong_sha256", "wrong_size"],
)
def test_layout_rubric_fails_with_missing_or_mismatched_fingerprint(tmp_path: Path, mutation: str):
    png, layout = _fingerprinted_png(tmp_path)
    if mutation == "missing_sha256":
        del layout["png_sha256"]
    elif mutation == "missing_size":
        del layout["png_size_bytes"]
    elif mutation == "wrong_sha256":
        layout["png_sha256"] = "0" * 64
    else:
        layout["png_size_bytes"] = layout["png_size_bytes"] + 1
    png.with_suffix(".layout.json").write_text(json.dumps(layout), encoding="utf-8")

    verified = fv._layout_readability(png)
    assert verified["png_fingerprint_valid"] is False
    assert _layout_rubric(verified) == "fail"


def test_save_writes_png_fingerprint_into_layout_sidecar(tmp_path):
    png = figures.fig_sector_market_bar(EntoTechCorpus.load(), tmp_path / "bar.png")
    sidecar = png.with_suffix(".layout.json")
    data = json.loads(sidecar.read_text(encoding="utf-8"))
    png_bytes = png.read_bytes()
    assert data["png_size_bytes"] == len(png_bytes)
    assert data["png_sha256"] == hashlib.sha256(png_bytes).hexdigest()
    assert fv._layout_readability(png)["png_fingerprint_valid"] is True


def test_manifest_marks_png_fingerprint_mismatch_invalid(tmp_path, monkeypatch):
    png = figures.fig_sector_market_bar(
        EntoTechCorpus.load(), tmp_path / "01_sector_market_bar.png"
    )
    entry = next(e for e in figures.RENDERED_FIGURE_ENTRIES if e.filename == png.name)
    monkeypatch.setattr(figures, "RENDERED_FIGURE_ENTRIES", (entry,))

    manifest = fv.build_figure_manifest(tmp_path, min_width=1, min_height=1)
    assert manifest["missing_filenames"] == []
    assert manifest["stale_filenames"] == []
    assert manifest["stale_layout_filenames"] == []
    assert manifest["all_valid"] is True

    sidecar = png.with_suffix(".layout.json")
    data = json.loads(sidecar.read_text(encoding="utf-8"))
    data["png_sha256"] = "0" * 64
    sidecar.write_text(json.dumps(data), encoding="utf-8")

    manifest = fv.build_figure_manifest(tmp_path, min_width=1, min_height=1)
    assert manifest["figures"][0]["rubric"]["layout_readability"] == "fail"
    assert manifest["all_valid"] is False
