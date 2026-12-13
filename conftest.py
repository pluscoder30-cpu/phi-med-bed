# conftest.py  (the campaign root)
# -*- coding: utf-8 -*-
"""TREE-WIDE test isolation: every test's field carry is a TEMP file.

The carry (``datasets/live/field_state.json``) is the user's LIVE maintained
state; a test must never read or write it.  This fixture sits at the campaign
ROOT so it applies to EVERY test under the tree — ``phibed/`` (the unit suite),
``battery/`` and ``SIMS/`` alike — not only to ``phibed/`` (the reviewer's
scope finding).  It points ``PHIBED_FIELD_STATE`` at a per-test temp path, so
the whole tree is deterministic against the live file.
"""
from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def _isolate_field_state(tmp_path, monkeypatch):
    """Isolate the field carry (a temp file) for every test, tree-wide."""
    monkeypatch.setenv("PHIBED_FIELD_STATE", str(tmp_path / "field_state.json"))


# ---------------------------------------------------------------------------
# THE ACQUIRED LANE'S SPOKEN ABSENCE (Law 171 — absent is spoken, never silent)
# ---------------------------------------------------------------------------
#: The registry keys the repo FETCHES (the big public corpora). The repo
#: carries the medbed; these land via ``phibed/datasets/fetch.py``.
_FETCHED_KEYS = ("brugada_huca", "mitdb", "genome_grch38", "clinvar",
                 "viral_genomes", "fracatlas")

#: The test files that bind to the fetched datasets. Everything else (the
#: owner-authored sources, the engine, the atlas) runs on a bare clone.
_DATA_DEPENDENT_FILES = (
    "test_internal_datasets.py", "test_internal_lanes.py",
    "test_internal_read.py", "test_datasets.py",
    "test_features_coupling_healing.py",
)


def _missing_fetched() -> list:
    from pathlib import Path
    from phibed.datasets.registry import DATASETS
    return [k for k in _FETCHED_KEYS
            if not Path(DATASETS[k]["path"]).exists()]


def pytest_collection_modifyitems(config, items):
    missing = _missing_fetched()
    if not missing:
        return
    reason = ("the acquired lane is absent: " + ", ".join(missing)
              + " — run `python -m phibed.datasets.fetch --all` "
              "(Law 171: the absence is spoken, never silent)")
    skip = pytest.mark.skip(reason=reason)
    for item in items:
        if Path(item.fspath).name in _DATA_DEPENDENT_FILES:
            item.add_marker(skip)
