"""DEI-6: do not pick one CKAN package when dataset titles collide."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cdke.orchestration.source import unambiguous_title_lookup


def test_duplicate_titles_are_not_resolved_arbitrarily() -> None:
    catalog = [{"name": "first", "title": "Balances"},
               {"name": "second", "title": "Balances"},
               {"name": "third", "title": "A Unique Dataset"}]
    assert unambiguous_title_lookup(catalog) == {"a unique dataset": "third"}
