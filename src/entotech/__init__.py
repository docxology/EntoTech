"""EntoTech — configurable, tested cross-sector analysis framework for entomology technology.

Public API: load the integrated corpus and reach every sub-model through it.

    >>> from entotech.corpus import EntoTechCorpus
    >>> corpus = EntoTechCorpus.load()
    >>> corpus.total_market_2024()  # USD millions, summed across sectors

All quantitative inputs live in ``data/*.yaml`` with explicit provenance; modules
contain only calculations.
"""

from __future__ import annotations

__version__ = "2026.12.31"

__all__ = [
    "analysis",
    "business_plan",
    "claims",
    "config",
    "corpus",
    "fermi",
    "figures",
    "projections",
    "provenance",
    "recalibration",
    "sectors",
    "tech_tree",
]
