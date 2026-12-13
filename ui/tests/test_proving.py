# -*- coding: utf-8 -*-
"""
tests/test_proving.py — the UI-vs-device proving tests (UI_DESIGN §5.4).

  1. the C equality      — the panel C equals session.stats()["C"] to 1e-9
  2. the ear grammar     — LIVE/DROPPED + the spoken reason; DROPPED carries no reading
  3. the refusal         — session --scale cosmic -> the sealed refusal code
  4. the chain           — ledger --verify -> ok / n / genesis_ok
  5. the battery         — battery --full -> the real F1-F8 pass counts
  6. the field view      — the heatmap's D-cap equals VoxelGrid.run()
  7. the no-3D grep      - no forbidden imaging term in the shipped UI
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

UI_DIR = Path(__file__).resolve().parents[1]
if str(UI_DIR) not in sys.path:
    sys.path.insert(0, str(UI_DIR))

import field_view          # noqa: E402
import server as srv       # noqa: E402
from phibed.box.grid import VoxelGrid   # noqa: E402
from phibed.cli import PhibedCLI       # noqa: E402


# 1. the C equality ─────────────────────────────────────────────────────
def test_c_equality(console_env):
    _, console = console_env
    cli = console.cli()
    stats = cli.session.stats()
    report = srv.state_report(console)
    assert report["status"] == "ready"
    assert report["session_id"] == stats["session_id"]
    assert abs(report["C"] - stats["C"]) <= 1e-9
    assert report["gates"] == stats["gates"]


# 2. the ear grammar ────────────────────────────────────────────────────
def test_ear_grammar():
    report = srv.ears_report()
    ears = report["ears"]
    assert {e["ear"] for e in ears} == {"wifi", "telemetry", "xrf", "wave", "mag"}
    for e in ears:
        assert e["status"] in ("LIVE", "DROPPED"), e
        assert e["reason"].strip(), e
        assert e["violations"] == [], e
        if e["status"] == "DROPPED":
            assert e["reading"] is None, f"{e['ear']}: a DROPPED ear carries a reading"
        else:
            assert e["reading"] is not None, f"{e['ear']}: a LIVE ear carries no reading"
    # the default: no injected CSI feed -> the wifi ear is DROPPED
    wifi = next(e for e in ears if e["ear"] == "wifi")
    assert wifi["status"] == "DROPPED"


# 3. the refusal ────────────────────────────────────────────────────────
def test_refusal(temp_chain):
    # a temp chain: the proving suite never appends to the real campaign chain
    cli = PhibedCLI(chain_path=temp_chain["chain_path"],
                    chain_dir=temp_chain["chain_dir"])
    res = cli.command(["session", "--scale", "cosmic"])
    assert res["accepted"] is False
    refusal = res["refusal"]["report"]["refusal"]
    assert refusal["code"] == "R2_COSMIC_TIER_REFUSED"
    assert refusal["reason"].strip()
    # the sealed receipt is a real receipt (the chain's schema + a hash)
    assert res["refusal"]["schema"] == "phibed/receipt-v1"
    assert res["refusal"]["hash"]


def test_refusal_is_surfaced_in_the_session_panel(console_env):
    """The gate's fix 6: the refusal code + reason reach the SESSION panel."""
    bridge, console = console_env
    res = bridge._run_command(console, ["session", "--scale", "cosmic"])
    assert res["accepted"] is False
    report = srv.state_report(console)
    assert report["status"] == "ready"
    assert report["last_refusal"]["code"] == "R2_COSMIC_TIER_REFUSED"
    assert report["last_refusal"]["reason"].strip()
    assert report["last_refusal"]["command"] == "session"


# 4. the chain ──────────────────────────────────────────────────────────
def test_chain(console_env):
    """``ledger --verify`` → the panel shows ok / n / genesis_ok (§5.4.4).

    The console's chain is the fixture's TEMP chain (UI_DESIGN §7.11: the
    campaign chain is a living log; a proving run must not append to it).  Two
    verdicts are reported: the CLI's full verify (which also re-binds every
    receipt to the CURRENT master's PCM hash) and the chain's INTERNAL
    integrity (the hash chain + signatures).
    """
    from phibed.receipts.chain import verify_chain

    _, console = console_env
    cli = console.cli()
    res = cli.command(["ledger", "--verify"])
    assert res["n"] >= 1
    assert res["genesis_ok"] is True
    assert isinstance(res["ok"], bool)
    assert res["errors"] == [] or all("input.binding" in e for e in res["errors"])

    integrity = verify_chain(cli.chain.path, expected_input_sha256=None)
    assert integrity["ok"] is True
    assert integrity["genesis_ok"] is True
    assert integrity["n"] == res["n"]


def test_ledger_report(console_env):
    _, console = console_env
    report = srv.ledger_report(console)
    assert report["status"] == "ready"
    assert report["integrity"]["ok"] is True
    assert report["verify"]["genesis_ok"] is True
    assert report["n_bound_to_current_master"] >= 0
    # the 4 s poll must NOT arm the session's quarantine latch — only the
    # terminal's explicit ``ledger --verify`` does that.
    assert console.cli().session.quarantined is False


# 5. the battery ────────────────────────────────────────────────────────
def test_battery(temp_chain, monkeypatch):
    # The battery's F5/F8 sub-tests are real disk falsifiers: they persist
    # session anchors.  Point their scratch dir at a temp path so the proving
    # run never writes into the campaign tree (UI_DESIGN §7.11).
    monkeypatch.setenv("PHIBED_SESSIONS_DIR", str(temp_chain["chain_dir"]))
    cli = PhibedCLI(chain_path=temp_chain["chain_path"],
                    chain_dir=temp_chain["chain_dir"])
    res = cli.command(["battery", "--full"])
    assert res["mode"] == "full"
    assert set(res["results"]) == {"f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8"}
    for name, r in res["results"].items():
        assert r["pass"] is True, f"{name} failed"
        assert r["n_pass"] == r["n_assertions"], name


# 6. the field view ─────────────────────────────────────────────────────
def test_field_view_matches_grid():
    """The heatmap's D-cap equals ``VoxelGrid.run()`` (UI_DESIGN §5.4 P4).

    A short run (200 steps) keeps the suite fast; the invariant is the same
    solver path (``_solve()``) at any step count.
    """
    grid = VoxelGrid(steps=200)
    payload = field_view.compute_field(grid)
    direct = grid.run()
    assert abs(payload["D_mean"] - direct["D_mean"]) <= 1e-9
    assert payload["pass"] == direct["pass"]
    assert payload["heatmap"]["w"] == field_view.HEATMAP_W
    assert payload["heatmap"]["h"] == field_view.HEATMAP_H
    assert payload["solver"] == "phi_fdtd-2D-TMz"
    assert "not a room scan" in payload["caption"]


# 7. the no-3D grep ─────────────────────────────────────────────────────
def test_no_3d_grep():
    """No forbidden imaging term in the shipped UI (UI_DESIGN §5.4.6).

    The honest-register README is explicitly excluded (it is the one place the
    absence is spoken).  The vendored xterm.js is a third-party asset, not the
    UI's claim, so it is excluded too.  The pattern is assembled from fragments
    so this test file does not trip its own grep.
    """
    forbidden = [("x-" + "ray"), ("mr" + "i"), ("3d " + "model")]
    pattern = "|".join(re.escape(t) for t in forbidden)
    hits = []
    for path in sorted(UI_DIR.rglob("*")):
        if not path.is_file():
            continue
        if path.name.lower() == "readme.md":
            continue
        if "vendor" in path.parts:
            continue
        if "__pycache__" in path.parts or path.suffix == ".pyc":
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(pattern, text, re.IGNORECASE):
            hits.append(f"{path.relative_to(UI_DIR)}: {m.group(0)!r}")
    assert hits == [], hits


# 8. the AA contrast regression ──────────────────────────────────────────
def _rel_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def _contrast(a: str, b: str) -> float:
    la, lb = _rel_luminance(a), _rel_luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def test_dim_tokens_clear_wcag_aa():
    """The dim tokens must clear 4.5:1 on every surface their text touches.

    The base.css values (``#6b5a1e`` / ``#8a7e6a``) are 2.90:1 / 4.48:1 on the
    card and elevated surfaces; the UI overrides them (UI_DESIGN §2.6).
    """
    css = (UI_DIR / "styles.css").read_text(encoding="utf-8")
    tokens = dict(re.findall(r"(--phi-[\w-]+):\s*(#[0-9a-fA-F]{6});", css))
    surfaces = {"header": "#0a0a1a", "card": "#0f0f24", "elevated": "#141432"}
    for token in ("--phi-gold-dim", "--phi-text-dim"):
        assert token in tokens, token
        for name, bg in surfaces.items():
            ratio = _contrast(tokens[token], bg)
            assert ratio >= 4.5, f"{token} on {name}: {ratio:.2f}:1"
