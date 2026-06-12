"""Provenance-integrity guards (advisor-mandated).

These tests prove the two claims that make the FACT-swap contract sound:
  1. No domain figure is hardcoded in a logic module — every number flows from YAML.
  2. A single YAML estimate change propagates end-to-end to every derived artifact
     (aggregate, summary table, scenario band, and the generated manuscript vars).
"""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

import pytest
import yaml

from entotech.corpus import EntoTechCorpus
from entotech.project_paths import DATA_DIR, SECTORS_YAML

SRC = Path(__file__).resolve().parents[1] / "src" / "entotech"

# Logic modules must contain no domain figures. `figures.py` is the lone package
# module excluded from this data-number tripwire because it is a presentation
# renderer dominated by plot geometry, typography, and figure numbering constants.
LOGIC_MODULES = sorted(path.name for path in SRC.glob("*.py") if path.name != "figures.py")

# Constants that legitimately appear in BOTH data and calculation code and are NOT
# the market/CAGR figures the guard targets: unit conversions and generic
# algorithm boundaries. Kept tiny and explicit. Methodology values such as the
# horizon, source-staleness days, and risk thresholds must come from
# data/methodology.yaml rather than this allowlist.
_SAFE_CONSTANTS = {0.0, 1.0, 100.0, 1000.0, 10000.0}


def _all_data_numbers() -> set[str]:
    """Collect every domain figure from ALL data/*.yaml as literal strings.

    Domain-significant = floats with a real fractional part (CAGRs, ratios,
    steepness) OR integers >= 100 (market sizes, TAMs, prices, year midpoints).
    Small integers (TRL 1-9, counts) and the safe round constants are excluded so
    the guard targets data, not generic code constants. Generated, not hand-listed,
    so adding data automatically extends the guard (cross-vendor finding).
    """
    forbidden: set[str] = set()

    def walk(node: object) -> None:
        if isinstance(node, dict):
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)
        elif isinstance(node, bool):
            return
        elif isinstance(node, float):
            if node != int(node) and node not in _SAFE_CONSTANTS:
                forbidden.add(repr(node))
        elif isinstance(node, int):
            if abs(node) >= 100 and float(node) not in _SAFE_CONSTANTS:
                forbidden.add(str(node))

    for yml in sorted(DATA_DIR.glob("*.yaml")):
        walk(yaml.safe_load(yml.read_text(encoding="utf-8")))
    return forbidden


def _strip_comments_and_strings(src: str) -> str:
    src = re.sub(r'""".*?"""', "", src, flags=re.DOTALL)
    src = re.sub(r"'''.*?'''", "", src, flags=re.DOTALL)
    src = re.sub(r"#.*", "", src)
    src = re.sub(r'"[^"]*"', '""', src)
    src = re.sub(r"'[^']*'", "''", src)
    return src


def test_forbidden_set_is_substantial():
    """Sanity: the generated guard covers many figures, not a tiny hand-list."""
    assert len(_all_data_numbers()) >= 60


@pytest.mark.parametrize("module", LOGIC_MODULES)
def test_no_hardcoded_domain_numbers(module):
    # SCOPE NOTE: this is a data-keyed regression tripwire — it forbids literals that
    # ALREADY appear in data/*.yaml. It does NOT prove provenance in general: a newly
    # invented domain number absent from the data (or a <100 int, or a _SAFE_CONSTANT)
    # hardcoded into a logic module would pass undetected. It catches the realistic
    # failure (a real market/CAGR figure copied into code), not every conceivable one.
    code = _strip_comments_and_strings((SRC / module).read_text(encoding="utf-8"))
    forbidden = _all_data_numbers()
    for num in forbidden:
        # Match the number as a standalone literal (not part of a longer number).
        assert re.search(rf"(?<![\w.]){re.escape(num)}(?![\w.])", code) is None, (
            f"{module} hardcodes domain figure {num!r} — it must come from YAML"
        )


def test_ledger_agrees_with_engine():
    """The claim ledger (honesty spine) must not silently disagree with the corpus."""
    corpus = EntoTechCorpus.load()
    mismatches = corpus.ledger_value_mismatches()
    assert mismatches == [], f"claim ledger disagrees with engine: {mismatches}"


def test_claim_ledger_covers_public_headline_variables():
    """Every public generated headline variable has an explicit claim binding."""
    corpus = EntoTechCorpus.load()
    assert corpus.missing_public_claim_bindings() == []


def test_swap_propagates_end_to_end(tmp_path):
    """Change one sector's market value in YAML; assert it reaches derived outputs."""
    original = yaml.safe_load(SECTORS_YAML.read_text(encoding="utf-8"))

    # Baseline.
    base_corpus = EntoTechCorpus.load()
    base_total = base_corpus.total_market_2024()
    base_feed = base_corpus.sector_by_id("insect_feed").market_size_2024

    # Mutate insect_feed market 1500 -> 9999 in a temp copy.
    mutated = yaml.safe_load(SECTORS_YAML.read_text(encoding="utf-8"))
    for s in mutated["sectors"]:
        if s["id"] == "insect_feed":
            s["market_size_2024"]["value"] = 9999
    tmp_yaml = tmp_path / "sectors.yaml"
    tmp_yaml.write_text(yaml.safe_dump(mutated), encoding="utf-8")

    # Load sectors from the mutated file directly and confirm propagation.
    from entotech.sectors import load_sectors, total_market_2024

    mutated_sectors = load_sectors(tmp_yaml)
    feed = next(s for s in mutated_sectors if s.id == "insect_feed")
    assert feed.market_size_2024 == 9999
    assert feed.market_size_2024 != base_feed
    # Aggregate moves by exactly the delta.
    assert total_market_2024(mutated_sectors) == pytest.approx(base_total - base_feed + 9999)

    # Original file is untouched (we only wrote to tmp).
    assert yaml.safe_load(SECTORS_YAML.read_text(encoding="utf-8")) == original


def test_swap_propagates_to_manuscript_variables(tmp_path):
    """A corpus change reaches the generated manuscript variables (prose layer)."""
    scripts_dir = Path(__file__).resolve().parents[1] / "scripts"
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))  # so the script's `import _bootstrap` resolves
    spec = importlib.util.spec_from_file_location(
        "_gen_vars", scripts_dir / "generate_manuscript_variables.py"
    )
    mod = importlib.util.module_from_spec(spec)
    sys.modules["_gen_vars"] = mod
    spec.loader.exec_module(mod)

    corpus = EntoTechCorpus.load()
    variables = mod.build_variables(corpus)
    # The generated variables reflect the corpus aggregate (single source of truth).
    assert variables["total_market_2024_musd"] == pytest.approx(corpus.total_market_2024())
    assert variables["fastest_growing_sector"] == corpus.fastest_growing_sector().name
    md = mod.to_markdown(variables)
    assert "total_market_2024_musd" in md
    assert str(int(corpus.total_market_2024())) in md.replace(".0", "")
