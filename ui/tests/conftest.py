# -*- coding: utf-8 -*-
"""Shared fixtures for the PHI-BED UI proving tests.

The ``console_env`` fixture runs ONE real ``session --scale micro,macro``
(the 2000-step grid is ~22 s) and shares it across the session, so the suite
does not re-run the solver per test.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

UI_DIR = Path(__file__).resolve().parents[1]
if str(UI_DIR) not in sys.path:
    sys.path.insert(0, str(UI_DIR))

from terminal_bridge import BridgeServer, ConsoleRegistry  # noqa: E402


@pytest.fixture(autouse=True)
def _isolate_field_state(tmp_path, monkeypatch):
    """Isolate the field carry (a temp file) for every ui test, mirroring the campaign root.

    The campaign root's autouse fixture (``17_PHI_BED_CAMPAIGN/conftest.py``)
    now reaches this tree too — ``ui`` hangs directly off the campaign — so
    this mirrors it (harmless, and it keeps the suite honest if the tree is
    moved again); without it, ``phibed/field_state.py`` falls back to the LIVE
    carry (``datasets/live/field_state.json``).
    """
    monkeypatch.setenv("PHIBED_FIELD_STATE", str(tmp_path / "field_state.json"))


@pytest.fixture(scope="session")
def console_env(tmp_path_factory):
    """One console-scoped CLI with a real started session: (bridge, console).

    The chain is a TEMP chain (UI_DESIGN §7.11: the campaign chain is a living
    log).  A proving run must never append receipts to the real campaign chain,
    so the console is built with a temp ``chain_path`` + ``chain_dir`` and the
    suite is reproducible: the same run always starts from an empty chain.
    """
    chain_dir = tmp_path_factory.mktemp("proving-chain")
    registry = ConsoleRegistry()
    console = registry.get(
        "proving-console",
        chain_path=chain_dir / "PHI_BED_CHAIN.jsonl",
        chain_dir=chain_dir / "sessions")
    bridge = BridgeServer(registry, "proving-token", port=0)
    result = bridge._run_command(console, ["session", "--scale", "micro,macro"])
    assert result.get("accepted") is True
    return bridge, console


@pytest.fixture()
def bridge():
    """The bridge server (no session run): the allowlist probe target.

    The same construction as ``console_env`` (a fresh registry + the proving
    token + port 0 — the port is never bound in the tests) minus the ~22 s
    solver run, which the allowlist probe does not need.
    """
    registry = ConsoleRegistry()
    return BridgeServer(registry, "proving-token", port=0)


@pytest.fixture()
def temp_chain(tmp_path):
    """An isolated chain path + sessions dir for a direct ``PhibedCLI``."""
    return {"chain_path": tmp_path / "PHI_BED_CHAIN.jsonl",
            "chain_dir": tmp_path / "sessions"}
