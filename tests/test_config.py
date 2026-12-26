"""Tests for the validated YAML loader (real temp files)."""

import pytest

from entotech.config import load_json, load_yaml, validate_meta


def test_loads_mapping(tmp_path):
    p = tmp_path / "ok.yaml"
    p.write_text("a: 1\nb: 2\n", encoding="utf-8")
    assert load_yaml(p) == {"a": 1, "b": 2}


def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_yaml(tmp_path / "nope.yaml")


def test_non_mapping_top_raises(tmp_path):
    p = tmp_path / "list.yaml"
    p.write_text("- 1\n- 2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="must be a mapping"):
        load_yaml(p)


def test_unknown_top_key_raises(tmp_path):
    p = tmp_path / "x.yaml"
    p.write_text("meta: {}\nbogus: 1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="unknown top-level keys"):
        load_yaml(p, allowed_top_keys={"meta", "sectors"})


def test_allowed_keys_pass(tmp_path):
    p = tmp_path / "x.yaml"
    p.write_text("meta: {}\nsectors: []\n", encoding="utf-8")
    assert load_yaml(p, allowed_top_keys={"meta", "sectors"}) == {"meta": {}, "sectors": []}


def test_duplicate_top_level_key_raises(tmp_path):
    p = tmp_path / "duplicate.yaml"
    p.write_text("meta: {}\nmeta: {note: overwritten}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate key"):
        load_yaml(p)


def test_duplicate_nested_key_raises(tmp_path):
    p = tmp_path / "duplicate_nested.yaml"
    p.write_text("meta:\n  note: first\n  note: second\n", encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate key"):
        load_yaml(p)


def test_unhashable_key_raises_clean_error(tmp_path):
    p = tmp_path / "unhashable.yaml"
    p.write_text("? [a, b]\n: 1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="unhashable key"):
        load_yaml(p)


def test_load_json_parses_mapping(tmp_path):
    p = tmp_path / "ok.json"
    p.write_text('{"a": 1, "b": [2, 3]}', encoding="utf-8")
    assert load_json(p) == {"a": 1, "b": [2, 3]}


def test_load_json_rejects_duplicate_keys(tmp_path):
    p = tmp_path / "duplicate.json"
    p.write_text('{"notes": "first", "notes": "second"}', encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate JSON key 'notes'"):
        load_json(p)


def test_load_json_rejects_non_mapping_top_level(tmp_path):
    p = tmp_path / "list.json"
    p.write_text("[1, 2]", encoding="utf-8")
    with pytest.raises(ValueError, match="must be a mapping"):
        load_json(p)


def test_load_json_rejects_unknown_top_keys(tmp_path):
    p = tmp_path / "unknown.json"
    p.write_text('{"ok": 1, "stray": 2}', encoding="utf-8")
    with pytest.raises(ValueError, match="unknown top-level keys"):
        load_json(p, allowed_top_keys={"ok"})


def test_unknown_top_keys_with_mixed_types_raise_value_error(tmp_path):
    p = tmp_path / "mixed.yaml"
    p.write_text("meta: {}\n1: stray\nbogus: 1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="unknown top-level keys"):
        load_yaml(p, allowed_top_keys={"meta"})


def test_validate_meta_default_skips_int_keys_for_string_check(tmp_path):
    validate_meta(
        {"note": "ok", "base_year": 2024},
        {"note", "base_year"},
        tmp_path / "meta.yaml",
        int_keys={"base_year"},
    )


def test_validate_meta_default_still_type_checks_int_keys(tmp_path):
    with pytest.raises(ValueError, match="base_year must be an integer"):
        validate_meta(
            {"base_year": "2024"},
            {"base_year"},
            tmp_path / "meta.yaml",
            int_keys={"base_year"},
        )


def test_validate_meta_explicit_string_keys_still_checks_those_keys(tmp_path):
    with pytest.raises(ValueError, match="year must be a non-empty string"):
        validate_meta(
            {"year": 2024},
            {"year"},
            tmp_path / "meta.yaml",
            string_keys={"year"},
        )


def test_manuscript_config_accepts_publication_block(tmp_path):
    from entotech.config import load_manuscript_config

    p = tmp_path / "config.yaml"
    p.write_text(
        "paper: {}\nauthors: []\npublication:\n  repository_url: https://example.org/repo\n",
        encoding="utf-8",
    )
    data = load_manuscript_config(p)
    assert data["publication"]["repository_url"] == "https://example.org/repo"
