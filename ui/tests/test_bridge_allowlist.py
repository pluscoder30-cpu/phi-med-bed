# -*- coding: utf-8 -*-
"""
tests/test_bridge_allowlist.py — the bridge covers EVERY console command.

The campaign's single source of command truth is ``phibed.cli.COMMANDS``
(core + internal/lane + campaign + report/export + the device readouts + the
medical families + the suites + the release gate).  The UI bridge's allowlist
must derive from that tuple: a command the console can run, the browser
console must be able to run.  ``supports()`` answers True exactly when the
bridge can dispatch the command — presentation (panels/chips/redaction, if
any) is display-only and never narrows the allowlist.
"""
from phibed.cli import COMMANDS  # the bridge must cover EVERY console command


def test_bridge_allowlist_covers_every_command(bridge):
    # construction-level seal: the instance's surface is the CLI's tuple
    # (matches the promise supports()/check_allowlist are built on)
    assert bridge.allowed_commands == tuple(COMMANDS)
    missing = [c for c in COMMANDS if not bridge.supports(c)]
    assert missing == [], f"UI bridge cannot dispatch: {missing}"


def test_bridge_supports_answers_exactly_dispatchable(bridge):
    # "exactly when": a non-command is not supported.  A superset (aliases)
    # would be acceptable per the contract, but ``frobnicate`` is on no
    # surface, so supports() must speak False.
    assert bridge.supports("frobnicate") is False
