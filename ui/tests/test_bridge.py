# -*- coding: utf-8 -*-
"""
tests/test_bridge.py — the terminal-bridge proving tests (UI_DESIGN §5.4 P2).

  1. the command allowlist IS the CLI's surface (phibed.cli.COMMANDS verbatim —
     core, campaign surfaces, report/export, the device readouts, the medical
     families, the suites, the release gate);  2. an unknown command is refused (a sealed refusal, never a shell);
  3. ``--scale cosmic`` is refused by the CLI (R2_COSMIC_TIER_REFUSED);
  4. unbalanced quotes are caught by the ValueError path (R2_SHLEX_REFUSED);
  5. the message cap is enforced;
  6. the Origin allowlist is the loopback pair;
  7. the token rides the subprotocol (or the query param);
  8. no shell / pty / subprocess anywhere in the bridge;
  9. ``session`` then ``stats`` shows the SAME session id + C (the registry).
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

UI_DIR = Path(__file__).resolve().parents[1]
if str(UI_DIR) not in sys.path:
    sys.path.insert(0, str(UI_DIR))

from terminal_bridge import (  # noqa: E402
    ALLOWED_COMMANDS, BridgeServer, CommandRefusal, ConsoleRegistry,
    check_allowlist, check_message_size, check_origin, check_token,
    parse_frame, parse_line, parse_message, MAX_MESSAGE_BYTES,
)
from phibed.cli import PhibedCLI, COMMANDS  # noqa: E402
from phibed.readouts import READOUTS  # noqa: E402


def test_allowlist_is_the_command_surface():
    # the allowlist IS the CLI's surface: the CLI's COMMANDS tuple verbatim —
    # the core commands + the manifest-derived campaign surfaces + report/export
    # + the FULL device readouts (phibed/readouts.py; the readout names are
    # taken from the registry, not written as literals, so this file does not
    # trip its own no-3D grep, test_no_3d_grep) + the family/lane/internal
    # commands + the suites + the release gate.  Membership, not a frozen
    # shape: phibed grew commands after this UI shipped, and the bridge
    # follows the tuple (T01 — the allowlist derives from phibed.cli.COMMANDS).
    assert ALLOWED_COMMANDS == tuple(COMMANDS)
    for cmd in (("session", "play", "couple", "register", "room", "people",
                 "helix", "seed", "unknown", "stats", "ledger", "battery",
                 "stop") + tuple(READOUTS)):
        assert cmd in ALLOWED_COMMANDS


def test_unknown_command_refused():
    with pytest.raises(CommandRefusal) as excinfo:
        check_allowlist(["frobnicate"])
    assert excinfo.value.code == "R2_UNKNOWN_COMMAND_REFUSED"
    # the refusal is a sealed receipt, not a shell error
    assert excinfo.value.as_dict()["schema"] == "phibed/refusal-v1"


def test_empty_command_refused():
    with pytest.raises(CommandRefusal):
        check_allowlist([])


def test_cosmic_scale_refused_by_the_cli(temp_chain):
    # a temp chain: the proving suite never appends to the real campaign chain
    cli = PhibedCLI(chain_path=temp_chain["chain_path"],
                    chain_dir=temp_chain["chain_dir"])
    res = cli.command(["session", "--scale", "cosmic"])
    assert res["accepted"] is False
    code = res["refusal"]["report"]["refusal"]["code"]
    assert code == "R2_COSMIC_TIER_REFUSED"
    assert temp_chain["chain_path"].exists()


def test_shlex_unbalanced_quotes_refused():
    with pytest.raises(CommandRefusal) as excinfo:
        parse_line('session --scale "micro')
    assert excinfo.value.code == "R2_SHLEX_REFUSED"


def test_message_size_cap():
    check_message_size("x" * MAX_MESSAGE_BYTES)
    with pytest.raises(CommandRefusal) as excinfo:
        check_message_size("x" * (MAX_MESSAGE_BYTES + 1))
    assert excinfo.value.code == "R2_MESSAGE_TOO_LARGE_REFUSED"


def test_bad_json_frame_refused():
    with pytest.raises(CommandRefusal):
        parse_frame("{not json")
    with pytest.raises(CommandRefusal):
        parse_frame('{"nope": 1}')


def test_cancel_frame_parsed():
    """Ctrl+C rides a cancel frame (UI_DESIGN §3.4)."""
    assert parse_message('{"cancel": true}') == {"cancel": True}
    # a cancel frame is not a line frame
    with pytest.raises(CommandRefusal):
        parse_frame('{"cancel": true}')


def test_line_frame_parsed():
    assert parse_message('{"line": "stats"}') == {"line": "stats"}
    assert parse_frame('{"line": "stats"}') == "stats"


def test_origin_allowlist():
    check_origin("http://127.0.0.1:8165")
    check_origin("http://localhost:8165")
    check_origin("http://127.0.0.1:9999")
    with pytest.raises(CommandRefusal):
        check_origin("http://evil.example.com")
    with pytest.raises(CommandRefusal):
        check_origin(None)


def test_token_check():
    tok = "the-console-token"
    check_token(f"phibed.{tok}", None, tok)
    check_token(f"other, phibed.{tok}", None, tok)
    check_token(None, tok, tok)
    with pytest.raises(CommandRefusal):
        check_token(None, None, tok)
    with pytest.raises(CommandRefusal):
        check_token("phibed.wrong", None, tok)


def test_no_shell_in_the_bridge():
    src = (UI_DIR / "terminal_bridge.py").read_text(encoding="utf-8")
    for needle in ("shell=True", "subprocess", "os.system", "os.popen",
                   "pty.fork", "pty.spawn", "pty.openpty"):
        assert needle not in src, f"the bridge must not use {needle!r}"


def test_session_then_stats_same_session(console_env):
    """The registry keeps one CLI per console (UI_DESIGN §7.2).

    A fresh ``PhibedCLI`` per command would create a new ``Session``, so
    ``stats`` after ``session`` would read a different, default session.
    """
    bridge, console = console_env
    cli = console.cli()
    assert cli is not None
    sid = cli.session.session_id
    c_after_session = cli.session.stats()["C"]

    # the SAME console (keyed by id) returns the SAME session
    r = bridge._run_command(console, ["stats"])
    assert r["session_id"] == sid
    assert r["C"] == c_after_session


def test_a_fresh_cli_mints_the_declared_deterministic_id():
    """The contract (LC-17 ruling): the minted session id is DETERMINISTIC.

    The id names the wav-bound session-grammar -- a pure function of the WAV
    hash + a frozen salt (``phibed/session.py::_new_session_id`` and the
    ``SESSION_ID_SALT`` contract) -- so two fresh CLIs over the same master
    mint the SAME id.  In-process collisions are the point: a rebuilt
    session (F5) must re-mint the id its persisted anchor was stored under,
    and the campaign records (``reports/2026-11-21-PHI-BED-FINAL-ARTIFACT.md``:
    ``PHIBED-DF312D2C2265``) repeat that exact id.  Wall-clock in the mint
    would orphan every anchor and desync the records -- never allowed.
    """
    a = PhibedCLI()
    b = PhibedCLI()
    assert a.session.session_id == b.session.session_id
    assert a.session.session_id.startswith("PHIBED-")
