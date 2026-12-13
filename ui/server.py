# -*- coding: utf-8 -*-
"""
server.py — the PHI-BED console's loopback HTTP + REST server.

Serves the single page (index.html) + the static assets, and the REST
endpoints the panels bind to:

    /api/state      the session stats (the panel C equals session.stats()["C"])
    /api/ears       the five ear reports (LIVE/DROPPED + the spoken reason)
    /api/register   the DNA register (the sourced three-stage rows)
    /api/ledger     the receipt chain + the independent verify
    /api/battery    the last F1-F8 run (or the idle summary)
    /api/battery/result?id=<battery>
                    the battery's WRITTEN result JSON (its receipt), read as
                    written — the UI never re-runs/re-derives it (P4b, §4.2)
    /api/ui-battery?battery=<id>
                    the UI MODELING HARNESS's read face: the battery's verdict
                    derived from the UI's readback (the receipts + the rendered
                    calibration + the chain views) — the T13 rule (P4b, §4.2)
    /api/field      the real 2D-TMz voxel D-cap projection (the field view)
    /api/sniffer    the wifi ear's honest 802.11bf readout (or its DROPPED
                    reason; no invented reading)
    /api/map        the Stage-1 joint session map, read from the chain's
                    freshest `session-map` receipt (has_room AND has_body)
    /api/census     the roster census, read from the chain's freshest
                    `nanoid-census` receipt (Law 7, as given)
    /api/delta      the measured direction-of-change the chain holds: the
                    bed's own comparator over the two freshest `session-map`
                    receipts + the chain's one-scan verdict rows + the
                    `regen-watch` beat rows
    /api/field-heal the carried field's OWN measured delta, read from the
                    chain's freshest `field-heal` receipt (C_before ->
                    C_after, delta; Law 195/206)
    /api/manual     the operator manual (the SAME face the CLI's `manual`
                    command renders — `phibed.manual.render()`, assembled
                    from the campaign tree's three sources, hashed over the
                    assembled text; the receipt is the CLI command's seal,
                    the panel's poll adds none)
    /api/anatomy    the layered BodyParts3D render (the plan's P3a)
    /api/anatomy/overlay
                    the nanobot overlay: the air lane's real roster mapped to
                    the anatomy's mm anchors, colored by the roster's verdicts,
                    carrying the session map's readings (the plan's P3b)
    /api/calibration
                    the calibration: every plugin's output bound to the body's
                    own references (the mesh <-> the atlas 43 <-> the rung lanes
                    <-> the DBW seed), the references sealed (a folder hash);
                    [CALIBRATED] or the drift [ABSENT] + the reason (the plan's
                    P4a, §4.1)

    /api/ui-live?live=<id>
                    the LIVE-SESSION MODELING harness's read face: the live
                    session's verdict derived from the UI's read faces (the
                    map + the census + the measured delta + the carried
                    field-heal + the rendered calibration) — the T13 rule
                    (P6, §4.5)

Binds **127.0.0.1 only** (UI_DESIGN §2.1).  The WebSocket command bridge runs
in terminal_bridge.py on ``port + 1`` (a separate stdlib server cannot share a
port with ``websockets.serve``).  The page carries a startup-generated 256-bit
token (HTML injection + the ``X-PHIBED-Token`` header); the bridge checks it in
the upgrade.
"""
from __future__ import annotations

import json
import secrets
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

#: The UI tree + the campaign root (ui -> 17_PHI_BED_CAMPAIGN -> med-bed).
UI_DIR = Path(__file__).resolve().parent
CAMPAIGN_DIR = UI_DIR.parent
MEDBED_DIR = UI_DIR.parents[1]
if str(CAMPAIGN_DIR) not in sys.path:
    sys.path.insert(0, str(CAMPAIGN_DIR))

from phibed.ears.contract import check_contract           # noqa: E402
from phibed.ears.mag_ear import MagEar                    # noqa: E402
from phibed.ears.telemetry_ear import TelemetryEar        # noqa: E402
from phibed.ears.wave_ear import WaveEar                  # noqa: E402
from phibed.ears.wifi_ear import WifiEar                  # noqa: E402
from phibed.ears.xrf_ear import XrfEar                    # noqa: E402
from phibed.register.dna_register import build_sourced_register  # noqa: E402

from field_view import FieldViewCache                     # noqa: E402
from terminal_bridge import ConsoleRegistry, create_bridge  # noqa: E402

#: The loopback bind (never 0.0.0.0 — UI_DESIGN §2.1).
HOST = "127.0.0.1"
DEFAULT_PORT = 8165

#: The static content types.
CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".mjs": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".ico": "image/x-icon",
}

#: The battery's F1-F8 names (the CLI's summary grammar).
F_TESTS = ["f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8"]


class AppState:
    """The shared state: the token, the console registry, the field cache,
    and the optional CSI feed + its empty-room baseline (the honest Wi-Fi
    sniffer lane)."""

    def __init__(self, token: str, csi_source=None, csi_baseline_source=None):
        self.token = token
        self.registry = ConsoleRegistry()
        self.field = FieldViewCache()
        #: the CSI feed source (a path, a document, or a CsiFeed); None -> the
        #: wifi ear stays DROPPED (the honest default; UI_DESIGN §7.12)
        self.csi_source = csi_source
        #: the optional empty-room baseline (PHIBED_CSI_BASELINE); None -> the
        #: sniffer reads the motion components only (no presence differential)
        self.csi_baseline_source = csi_baseline_source


# ---------------------------------------------------------------------------
# The read-only reports (the panels bind to these)
# ---------------------------------------------------------------------------
def ears_report(csi_source=None, csi_baseline_source=None) -> dict:
    """The five ear reports, each re-checked against the ear contract.

    The default state is the REAL one: no injected CSI/BLE/tissue feed, so the
    wifi/telemetry/xrf/mag ears are DROPPED with a spoken reason and the wave
    ear is LIVE (the manifest exists).  No invented readings (UI_DESIGN §7.12).

    When ``csi_source`` is configured (``--csi <path>`` / ``PHIBED_CSI_FILE``),
    the wifi ear ingests it through ``phibed.sniffer`` and carries the honest
    802.11bf readout (presence / count / coarse position).  A malformed or
    uncertified feed is DROPPED with the reason spoken.  The optional
    ``csi_baseline_source`` (``PHIBED_CSI_BASELINE``) is the empty-room
    baseline the presence differential reads against.
    """
    ears = [WifiEar(csi_source=csi_source,
                    csi_baseline_source=csi_baseline_source), TelemetryEar(),
            XrfEar(), WaveEar(), MagEar()]
    reports = []
    for ear in ears:
        rep = ear.read()
        d = rep.as_dict()
        d["violations"] = check_contract(d)
        reports.append(d)
    return {
        "ears": reports,
        "grammar": ("LIVE/DROPPED + a spoken reason; a DROPPED ear carries no "
                    "reading (phibed/ears/contract.py)"),
    }


def sniffer_report(csi_source=None, csi_baseline_source=None) -> dict:
    """The Wi-Fi-sniffer panel's report: the wifi ear's honest readout.

    LIVE -> the real presence/count/position reading; DROPPED -> the spoken
    reason and nothing else.  The panel binds to this (or to ``/api/ears``).
    The optional ``csi_baseline_source`` (``PHIBED_CSI_BASELINE``) is the
    empty-room baseline the presence differential reads against.
    """
    rep = WifiEar(csi_source=csi_source,
                  csi_baseline_source=csi_baseline_source).read()
    d = rep.as_dict()
    d["violations"] = check_contract(d)
    return d


def register_report() -> dict:
    """The DNA register's three-stage rows (sourced from the corpus tables)."""
    reg = build_sourced_register()
    return {
        "n_rows": len(reg.rows),
        "rows": reg.display(),
        "refusals": reg.refusals,
        "summary": reg.summary(),
    }


def state_report(console) -> dict:
    """The session stats (the panel C equals ``session.stats()["C"]``)."""
    cli = console.cli()
    if cli is None:
        return {"status": "loading", "error": console.error}
    if console.busy and console.last_stats is not None:
        data = dict(console.last_stats)
        data["status"] = "ready"
        data["busy"] = True
        data["last_refusal"] = console.last_refusal
        return data
    stats = cli.session.stats()
    console.last_stats = stats
    stats["status"] = "ready"
    stats["busy"] = bool(console.busy)
    stats["last_refusal"] = console.last_refusal
    return stats


def ledger_report(console) -> dict:
    """The receipt chain + the independent verify (the ``ledger --verify`` mode).

    Two verdicts are reported, because they answer different questions:

    * ``verify``     — the chain's verify (the same hash-chain + signature +
      current-master binding check the CLI's ``ledger --verify`` runs, minus the
      session's quarantine latch, which is an explicit user action);
    * ``integrity``  — the chain's INTERNAL integrity only (the hash chain +
      signatures, independent of the current master's PCM hash).

    The campaign chain's early receipts were sealed against an earlier master,
    so the current-master binding is reported as a spoken count, never hidden.
    """
    cli = console.cli()
    if cli is None:
        return {"status": "loading", "error": console.error}
    ledger = cli.command(["ledger"])
    # The panel's verify is the CHAIN's verify (no side effects).  The terminal's
    # ``ledger --verify`` calls ``session.verify()``, which additionally arms the
    # session's quarantine latch — that must be an explicit user action, not a
    # 4 s poll.
    if cli.chain is not None:
        verify = dict(cli.chain.verify())
    else:
        verify = {"ok": True, "n": 0, "errors": [], "results": [],
                  "genesis_ok": True}
    verify["quarantined"] = bool(cli.session.quarantined)
    chain_path = cli.chain.path if cli.chain is not None else None
    integrity = {"ok": True, "n": 0, "genesis_ok": True, "errors": []}
    if chain_path is not None and chain_path.exists():
        from phibed.receipts.chain import verify_chain
        integrity = verify_chain(chain_path, expected_input_sha256=None)
    # the current-master binding count (a spoken figure, not a silent pass)
    n_bound = 0
    if chain_path is not None and chain_path.exists():
        import json as _json
        for line in chain_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                row = _json.loads(line)
            except _json.JSONDecodeError:
                continue
            if (row.get("input") or {}).get("sha256") == cli.wav_sha:
                n_bound += 1
    return {"status": "ready", "ledger": ledger, "verify": verify,
            "integrity": integrity, "n_bound_to_current_master": n_bound}


def battery_report(console) -> dict:
    """The last F1-F8 run (from the real ``battery.f_tests``), or the idle list."""
    if console.last_battery is not None:
        return {"status": "ready", "source": "last run",
                "result": console.last_battery}
    return {
        "status": "idle",
        "source": "not run",
        "f_tests": F_TESTS,
        "note": ("run `battery --full` in the terminal; the panel binds to the "
                 "real battery.f_tests result"),
    }


# ---------------------------------------------------------------------------
# The session views (T13; Stage 6, LC-01, DoD S6)
# ---------------------------------------------------------------------------
#: The chain receipt kinds the session views read.  The UI INVENTS NOTHING:
#: every route serves the freshest receipt of its kind AS SEALED, and an
#: absent kind is SPOKEN (Law 171), never fabricated.
SESSION_MAP_KIND = "session-map"
CENSUS_KIND = "nanoid-census"
#: The sealed plan-of-record receipts the plan face reads (the plan ledger's
#: own seal kind; the UI reads it AS SEALED — never re-plans).
PLAN_KIND = "plan-of-record"
#: The receipts that carry the ONE-SCAN verdict rows (c_eff / verdict /
#: verdict_rule / binding_law — the T19 row shape; read as given, never
#: re-computed).  The diagnosis suite seals them under ``diagnose``; the
#: cure's one-scan face seals under ``one_scan``.
ONE_SCAN_KINDS = ("diagnosis-suite", "cure-suite")
#: The nanoid watch's beat rows (the WORKING verdicts the pane's dots read).
WATCH_KIND = "regen-watch"
#: The carried-heal receipts the field-heal face reads (the ``heal`` lane's
#: OWN seal: the field's measured C_before -> C_after delta; Law 195/206).
FIELD_HEAL_KIND = "field-heal"

#: The session-view faces' REAL failure modes: a parseable-but-malformed
#: receipt raises the lanes' own constructor errors (a half-map body or a
#: missing epoch -> ValueError/KeyError from ``SessionMap.__post_init__``;
#: a junk reading face -> TypeError from the comparator; dict-shape junk ->
#: AttributeError on ``.get``), and the chain read raises OSError
#: (``read_text`` incl. its UnicodeDecodeError, a ValueError).  Each is
#: SPOKEN as the route's error face — never a bare-Exception dressing,
#: never a stderr crash with a silently stale pane (Law 171).
_SESSION_VIEW_ERRORS = (ValueError, TypeError, KeyError, IndexError,
                        AttributeError, OSError)


def _session_view_error(route: str, exc: Exception, **extra) -> dict:
    """The session views' ERROR FACE: the route's real failure mode is
    SPOKEN (the pane renders the spoken line and keeps no stale figure);
    nothing is invented and nothing crashes."""
    return {"status": "error", "error": f"{type(exc).__name__}: {exc}",
            "spoken": (f"the {route} face could not be read from the chain "
                       f"({type(exc).__name__}: {exc}) — the error is "
                       "SPOKEN, the figure is absent, nothing is invented "
                       "(Law 171)"), **extra}


#: The battery's WRITTEN result artefacts (the battery's OWN receipts).
BATTERY_RESULTS_DIR = CAMPAIGN_DIR / "battery" / "results"


def battery_result_report(result_id: str,
                          results_dir: Path | None = None) -> dict:
    """The battery's WRITTEN result JSON (its receipt), read AS WRITTEN.

    The UI reads the battery's OWN result artefact under ``battery/results/``;
    it NEVER re-runs the battery and NEVER re-derives its verdict (the T13
    rule: the UI reads the receipts, never re-derives).  An absent artefact is
    ABSENT-spoken; a corrupt one is the ERROR face (Law 171) — never a crash
    with a silently stale pane, never a fabricated verdict.
    """
    try:
        return _battery_result_face(result_id, results_dir)
    except _SESSION_VIEW_ERRORS as exc:
        return _session_view_error("battery-result", exc)


def _battery_result_face(result_id: str,
                         results_dir: Path | None = None) -> dict:
    """The battery-result route's read body (the wrapper speaks its failures)."""
    base = Path(results_dir) if results_dir is not None else BATTERY_RESULTS_DIR
    path = base / f"{result_id}.json"
    if not path.exists():
        return {"status": "absent", "result_id": result_id, "path": str(path),
                "spoken": (f"no written result {result_id!r} under "
                           f"{base} — the battery's receipt is ABSENT-spoken, "
                           "never a fabricated verdict (Law 171)")}
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"the written result {result_id!r} is not an object")
    return {"status": "ready", "result_id": result_id, "path": str(path),
            "source": "written-result", "result": payload}


def ui_battery_report(console, battery_id: str | None = None) -> dict:
    """The UI MODELING HARNESS's read face (the plan's P4b, §4.2).

    The route READS the UI's rendered/readback state — the console's last
    battery run, the rendered calibration report and the receipt-chain views —
    and derives the battery's verdict from those faces ALONE (the T13 rule:
    the UI reads the receipts, never re-derives).  It NEVER runs a battery.
    A broken read path FAILS the battery (spoken); a drifted calibration
    (``[ABSENT]``) FAILS it; an absent receipt is SPOKEN (Law 171), never a
    fabricated pass.
    """
    from battery.ui_harness import read_verdict   # noqa: PLC0415 — lazy lane
    out = read_verdict(console)
    if battery_id:
        out["battery"] = battery_id
    return out


def ui_treatment_report(console, treatment_id: str | None = None) -> dict:
    """The TREATMENT MODELING harness's read face (the plan's P5, §4.3).

    The route READS the UI's rendered/readback state — the sealed plan, the
    roster census (``out == in``), the measured direction-of-change, and the
    rendered calibration — and derives the treatment's verdict from those
    faces ALONE (the T13 rule: the UI reads the receipts, never re-derives).
    It NEVER runs a treatment.  A broken read path FAILS the treatment
    (spoken); an absent plan, an unbalanced census, an unverified delta, or a
    drifted calibration (``[ABSENT]``) FAILS it; a refusal is sealed data,
    never a silent clamp (Law 171).
    """
    from battery.treatment_harness import read_treatment_verdict  # noqa: PLC0415
    out = read_treatment_verdict(console)
    if treatment_id:
        out["treatment"] = treatment_id
    return out


def ui_live_report(console, live_id: str | None = None) -> dict:
    """The LIVE-SESSION MODELING harness's read face (the plan's P6, §4.5).

    The route READS the UI's rendered/readback state — the Stage-1 joint map,
    the roster census (``out == in``), the measured direction-of-change, the
    carried field-heal, and the rendered calibration — and derives the live
    session's verdict from those faces ALONE (the T13 rule: the UI reads the
    receipts, never re-derives).  It NEVER runs a live lane.  A broken read
    path FAILS the live session (spoken); an absent map/census/delta/field-heal
    (a MISSING LIVE DATUM), an unbalanced census, an unmeasured, unverified,
    regressed or zero-motion delta, an absent or non-rising carried heal, or a
    drifted calibration (``[ABSENT]``) FAILS it; a refusal is sealed data,
    never a silent clamp (Law 171).
    """
    from battery.live_harness import read_live_verdict   # noqa: PLC0415
    out = read_live_verdict(console)
    if live_id:
        out["live"] = live_id
    return out


def _chain_receipts(cli) -> list:
    """The console chain's receipts, in chain order (read-only: the
    ``ledger_report`` pattern — the chain file is read, nothing appended)."""
    path = getattr(cli.chain, "path", None)
    if path is None or not Path(path).exists():
        return []
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def _latest_receipt(receipts: list, kinds: tuple):
    """The freshest receipt whose report kind is in ``kinds`` (chain order),
    or ``None`` — the caller speaks the absence (Law 171)."""
    for receipt in reversed(receipts):
        rep = receipt.get("report") or {}
        if rep.get("kind") in kinds:
            return receipt
    return None


def _session_map_of(receipt: dict):
    """The SessionMap object behind a ``session-map`` receipt (the delta
    route's verify input — the constructor re-sweeps the readings through
    the Law-171 floor, exactly as the map lane itself does).  A missing or
    corrupt epoch raises (KeyError/TypeError/ValueError) and the caller
    SPEAKS it in the error face — the route never fabricates an epoch-0
    map."""
    from phibed.session_map import SessionMap
    sm = (receipt.get("report") or {}).get("session_map") or {}
    return SessionMap(room=sm.get("room") or {}, body=sm.get("body") or {},
                      roster=list(sm.get("roster") or []),
                      created_ts=float(sm["created_ts"]),
                      tick=float(sm["tick"]))


def map_report(console) -> dict:
    """The Stage-1 joint session map, read from the chain's freshest
    ``session-map`` receipt (LC-01, DoD S6; DoD Stage 1: "a map of the body
    without the room it sits in is not a map").

    ``has_room`` / ``has_body`` are the receipt's OWN halves (the map lane's
    constructor refuses a half-map, so a sealed session-map receipt carries
    both); an absent kind speaks absence (``has_room: false``), never a
    fabricated map; a parseable-but-malformed receipt speaks the ERROR
    face.  The pane renders the boundary polygon from the CIR extents (the
    room half's ``boundaries``), the atlas structures with their rung
    readings, and the roster — the WORK, not the mechanism (no receipt
    hashes / signatures are served to the pane).
    """
    try:
        return _map_face(console)
    except _SESSION_VIEW_ERRORS as exc:
        return _session_view_error("map", exc, has_room=False,
                                   has_body=False)


def _map_face(console) -> dict:
    """The map route's read body (the wrapper speaks its failure modes)."""
    cli = console.cli()
    if cli is None:
        return {"status": "loading", "error": console.error,
                "has_room": False, "has_body": False}
    receipt = _latest_receipt(_chain_receipts(cli), (SESSION_MAP_KIND,))
    if receipt is None:
        return {"status": "absent", "has_room": False, "has_body": False,
                "spoken": (f"no {SESSION_MAP_KIND!r} receipt in the chain — "
                           "the Stage-1 joint map (the room + the body it "
                           "sits in) is ABSENT-spoken, never a fabricated "
                           "map (Law 171)")}
    rep = receipt.get("report") or {}
    sm = rep.get("session_map") or {}
    room = sm.get("room") or {}
    body = sm.get("body") or {}
    transport = room.get("coherence_transport") or {}
    return {
        "status": "ready",
        "has_room": isinstance(room, dict) and bool(room),
        "has_body": isinstance(body, dict) and bool(body),
        "seq": receipt.get("seq"),
        "t_iso": receipt.get("t_iso"),
        "law": (rep.get("model") or {}).get("law", ""),
        "room": {
            "boundaries": room.get("boundaries"),
            "n_reflectors": transport.get("n_reflectors"),
            "declaration": room.get("declaration"),
        },
        "body": {
            "face": body.get("face"),
            "law": body.get("law"),
            "n_structures": body.get("n_structures"),
            "structures": [
                {"name": s.get("name"),
                 "primary_rung": s.get("primary_rung"),
                 "rung_coherence": s.get("rung_coherence"),
                 **({"absent_spoken": True}
                    if s.get("absent_spoken") else {})}
                for s in (body.get("structures") or [])
                if isinstance(s, dict)
            ],
        },
        "roster": [str(r) for r in (sm.get("roster") or [])],
        "grammar": ("the freshest session-map receipt's own halves; an "
                    "absent map is spoken (Law 171); the display shows the "
                    "work, not the mechanism (mechanism_redacted)"),
    }


def census_report(console) -> dict:
    """The roster census face, read from the chain's freshest
    ``nanoid-census`` receipt (Law 7: served + owed == granted).

    ``balanced`` is the receipt's OWN figure — never re-derived; an absent
    census speaks its absence (``balanced: None`` + the spoken reason),
    never a made-up count; a parseable-but-malformed receipt speaks the
    ERROR face.
    """
    try:
        return _census_face(console)
    except _SESSION_VIEW_ERRORS as exc:
        return _session_view_error("census", exc, has_census=False,
                                   balanced=None)


def _census_face(console) -> dict:
    """The census route's read body (the wrapper speaks its failure modes)."""
    cli = console.cli()
    if cli is None:
        return {"status": "loading", "error": console.error,
                "has_census": False, "balanced": None}
    receipt = _latest_receipt(_chain_receipts(cli), (CENSUS_KIND,))
    if receipt is None:
        return {"status": "absent", "has_census": False, "balanced": None,
                "spoken": (f"no {CENSUS_KIND!r} receipt in the chain — the "
                           "census is uncounted; absent is spoken, never a "
                           "made-up count (Law 171)")}
    rep = receipt.get("report") or {}
    return {
        "status": "ready",
        "has_census": True,
        "balanced": rep.get("balanced"),
        "counts": rep.get("counts") or {},
        "n_rows": rep.get("n_rows"),
        "plan_id": rep.get("plan_id"),
        "map_state": rep.get("map_state"),
        "map_stale": list(rep.get("map_stale") or []),
        "law": rep.get("law", ""),
        "seq": receipt.get("seq"),
        "t_iso": receipt.get("t_iso"),
        "grammar": ("the freshest nanoid-census receipt's own balanced "
                    "figure (Law 7); never re-derived"),
    }


def plan_report(console) -> dict:
    """The PLAN face, read from the chain's freshest ``plan-of-record``
    receipt (DoD Stage 3; the plan precedes the deed).

    The face is the receipt's OWN sealed plan — the content-addressed id,
    the map binding, and every step (seq/technique/rung/digit/structure/
    target_state) — served AS SEALED.  An absent plan speaks its absence
    (``status: absent``), never a fabricated step; a parseable-but-malformed
    receipt speaks the ERROR face (Law 171).  The treatment harness (the
    plan's P5) reads this face; the UI INVENTS NOTHING (the T13 rule).
    """
    try:
        return _plan_face(console)
    except _SESSION_VIEW_ERRORS as exc:
        return _session_view_error("plan", exc)


def _plan_face(console) -> dict:
    """The plan route's read body (the wrapper speaks its failure modes)."""
    cli = console.cli()
    if cli is None:
        return {"status": "loading", "error": console.error}
    receipt = _latest_receipt(_chain_receipts(cli), (PLAN_KIND,))
    if receipt is None:
        return {"status": "absent",
                "spoken": (f"no {PLAN_KIND!r} receipt in the chain — the "
                           "sealed plan is ABSENT-spoken, never a fabricated "
                           "step (Law 171)")}
    plan = (receipt.get("report") or {}).get("plan") or {}
    return {
        "status": "ready",
        "plan_id": plan.get("plan_id"),
        "map_ref": plan.get("map_ref"),
        "n_steps": plan.get("n_steps"),
        "steps": [dict(s) for s in (plan.get("steps") or [])
                  if isinstance(s, dict)],
        "law": plan.get("law", ""),
        "seq": receipt.get("seq"),
        "t_iso": receipt.get("t_iso"),
        "grammar": ("the freshest plan-of-record receipt's own sealed steps "
                    "(content-addressed; the roster's address gate crossed at "
                    "birth); never re-planned, never invented"),
    }


def _one_scan_rows(receipts: list) -> list:
    """The chain's ONE-SCAN verdict rows (the T19 row shape), lifted
    VERBATIM from the one-scan-bearing receipts, in chain order.  Each row
    carries its receipt's seq + t_iso (provenance; the hashes stay off the
    pane — the display shows the work, not the mechanism)."""
    rows = []
    for receipt in receipts:
        rep = receipt.get("report") or {}
        kind = rep.get("kind")
        if kind not in ONE_SCAN_KINDS:
            continue
        face = ((rep.get("diagnose") or {}).get("one_scan")
                if kind == "diagnosis-suite" else rep.get("one_scan"))
        if not isinstance(face, dict):
            continue
        for row in face.get("structures") or []:
            if not isinstance(row, dict):
                continue
            rows.append({"seq": receipt.get("seq"),
                         "t_iso": receipt.get("t_iso"),
                         "structure": row.get("structure"),
                         "c_eff": row.get("c_eff"),
                         "verdict": row.get("verdict"),
                         "verdict_rule": row.get("verdict_rule"),
                         "binding_law": row.get("binding_law")})
    return rows


def _watch_face(receipts: list) -> dict:
    """The freshest ``regen-watch`` receipt's beat rows (the pane's nanoid
    dots read the WORKING verdicts), or the spoken absence."""
    receipt = _latest_receipt(receipts, (WATCH_KIND,))
    if receipt is None:
        return {"status": "absent",
                "spoken": (f"no {WATCH_KIND!r} receipt in the chain — the "
                           "nanoid watch has witnessed no beats; absent is "
                           "spoken, never a made-up beat (Law 171)")}
    watch = (receipt.get("report") or {}).get("watch") or {}
    return {
        "status": "ready",
        "organ": watch.get("organ"),
        "n_beats": watch.get("n_beats"),
        "working_frac": watch.get("working_frac"),
        "beats": [{"t": b.get("t"), "verdict": b.get("verdict"),
                   "work": b.get("work")}
                  for b in (watch.get("beats") or []) if isinstance(b, dict)],
    }


def delta_report(console) -> dict:
    """The delta route (LC-09, DoD Stage 5): the measured
    direction-of-change the CHAIN holds, in three faces served AS SEALED:

    * ``verdict`` — the bed's OWN comparator (``phibed.verify_delta``, the
      ``say delta`` lane's verify face) over the TWO freshest
      ``session-map`` receipts, with the say-lane's plan grammar
      (``heal_to_C_TARGET`` per structure).  Fewer than two maps -> the
      honest empty account (``UNMEASURED``), spoken — never a fabricated
      before/after.
    * ``effects`` — the chain's one-scan verdict rows (``c_eff`` /
      ``verdict`` / ``verdict_rule`` / ``binding_law``, the T19 row shape,
      rendered as given); the pane animates these per structure.
    * ``watch``   — the freshest ``regen-watch`` receipt's beat rows (the
      WORKING verdicts the pane's nanoid dots read).

    A parseable-but-malformed receipt (a half-map body, a missing epoch, a
    junk reading face) speaks the route's ERROR face — never a crash with
    a silently stale pane, never a fabricated figure.
    """
    try:
        return _delta_face(console)
    except _SESSION_VIEW_ERRORS as exc:
        return _session_view_error("delta", exc)


def _delta_face(console) -> dict:
    """The delta route's read body (the wrapper speaks its failure modes)."""
    cli = console.cli()
    if cli is None:
        return {"status": "loading", "error": console.error}
    receipts = _chain_receipts(cli)
    maps = [r for r in receipts
            if (r.get("report") or {}).get("kind") == SESSION_MAP_KIND]
    if len(maps) >= 2:
        from phibed import C_TARGET                    # noqa: PLC0415
        from phibed.verify_delta import verify_from_sessions  # noqa: PLC0415
        before = _session_map_of(maps[-2])
        after = _session_map_of(maps[-1])
        names = [row.get("name") for row in (after.body.get("structures") or [])
                 if isinstance(row, dict) and row.get("name")]
        plan = {name: {"target_state": f"heal_to_{C_TARGET}"}
                for name in names}
        out = {"status": "ready", **verify_from_sessions(before, after, plan)}
        out["map_seq"] = [maps[-2].get("seq"), maps[-1].get("seq")]
    else:
        from phibed.verify_delta import verify     # noqa: PLC0415
        out = {"status": "absent", **verify({}, {}, {})}
        out["note"] = (f"fewer than two {SESSION_MAP_KIND!r} receipts in the "
                       f"chain ({len(maps)}) — the delta is UNMEASURED, "
                       "spoken, never a fabricated before/after (Law 171)")
    out["effects"] = _one_scan_rows(receipts)
    if not out["effects"]:
        out["effects_note"] = ("no one-scan verdict rows in the chain — the "
                               "C_eff timeline is ABSENT-spoken, never a "
                               "made-up reading (Law 171)")
    out["watch"] = _watch_face(receipts)
    return out


def field_heal_report(console) -> dict:
    """The CARRIED-HEAL face, read from the chain's freshest ``field-heal``
    receipt (Law 195/206): the field's OWN measured delta.

    ``delta`` / ``C_before`` / ``C_after`` are the receipt's OWN sealed figures
    (the ``heal`` lane's constructive progression ``C += γ·(C_target − C)``),
    served AS SEALED — never re-derived.  An absent kind speaks its absence
    (``status: absent``), never a fabricated heal; a parseable-but-malformed
    receipt speaks the ERROR face (Law 171).  The live-session harness reads
    this face and requires ``delta > 0`` / ``C_after > C_before`` — the carried
    field must measurably rise.
    """
    try:
        return _field_heal_face(console)
    except _SESSION_VIEW_ERRORS as exc:
        return _session_view_error("field-heal", exc)


def _field_heal_face(console) -> dict:
    """The field-heal route's read body (the wrapper speaks its failure modes)."""
    cli = console.cli()
    if cli is None:
        return {"status": "loading", "error": console.error}
    receipt = _latest_receipt(_chain_receipts(cli), (FIELD_HEAL_KIND,))
    if receipt is None:
        return {"status": "absent",
                "spoken": (f"no {FIELD_HEAL_KIND!r} receipt in the chain — the "
                           "carried field's measured delta is ABSENT-spoken, "
                           "never a fabricated heal (Law 171)")}
    rep = receipt.get("report") or {}
    heal = rep.get("heal") or {}
    return {
        "status": "ready",
        "cycles": heal.get("cycles"),
        "C_before": heal.get("C_before"),
        "C_after": heal.get("C_after"),
        "delta": heal.get("delta"),
        "C_target": heal.get("C_target"),
        "gamma": heal.get("gamma"),
        "floor": heal.get("floor"),
        "person_id": heal.get("person_id"),
        "law": (rep.get("model") or {}).get("law", ""),
        "seq": receipt.get("seq"),
        "t_iso": receipt.get("t_iso"),
        "grammar": ("the freshest field-heal receipt's own carried delta "
                    "(Law 195/206); never re-derived"),
    }


def manual_report() -> dict:
    """The Manual panel's face (T21, LC-13b): the SAME rendered manual the
    CLI's ``manual`` command serves — ``phibed.manual.render()``, assembled
    from the campaign tree's three sources (the operator quickstart, the
    public overview, the patient letter), sha256 over the assembled text.

    The provenance is SPOKEN: this route is a VIEW of the operator manual
    freshly rendered from its sources — it seals NO receipt (the receipt
    is the CLI command's seal through the chain discipline; a panel poll
    never appends — the read-only reports' own rule) and it invents
    nothing (the face carries the sources' roles + shas).  An unreadable
    source speaks the route's ERROR face (Law 171) — never a crash with a
    silently stale pane.
    """
    try:
        return _manual_face()
    except _SESSION_VIEW_ERRORS as exc:
        return _session_view_error("manual", exc)


def _manual_face() -> dict:
    """The manual route's read body (the wrapper speaks its failure modes)."""
    from phibed import manual as manual_mod  # noqa: PLC0415 — lazy lane
    face = manual_mod.render()
    return {
        "status": "ready",
        "text": face["text"],
        "sha256": face["sha256"],
        "receipt_kind": face["receipt_kind"],
        "n_sources": face["n_sources"],
        "sources": face["sources"],
        "provenance": ("a VIEW of the operator manual, freshly rendered "
                       "from the campaign tree's three sources by the "
                       "same phibed.manual.render() call the CLI's "
                       "manual command serves; this route seals no "
                       "receipt — the receipt is the CLI command's "
                       "manual-view seal (nothing is invented)"),
    }


#: The anatomy render's process cache (the render is deterministic + ~15 s;
#: the first call builds it, every later call serves the cache).
_ANATOMY_CACHE: dict = {"payload": None}

def anatomy_report() -> dict:
    """The ANATOMY panel's face: the layered BodyParts3D render payload.

    The render is the atlas's own ``phibed.atlas.anatomy_render.render()`` —
    the deterministic, cacheable orthographic-anterior projection of the
    BodyParts3D meshes, layered skin -> muscle -> bone -> organ (the plan's
    P3a).  The route serves the payload AS RENDERED: it invents nothing and
    seals no receipt (a panel poll never appends — the read-only reports' own
    rule).  The first call builds the payload (and writes the results
    artefact); a later call serves the cache.  An absent/corrupt artefact is
    rebuilt; an unreadable archive speaks the render's sealed refusal
    (Law 171) — never a crash with a silently empty pane.
    """
    if _ANATOMY_CACHE["payload"] is not None:
        return _ANATOMY_CACHE["payload"]
    from phibed.atlas import anatomy_render as ar      # noqa: PLC0415 — lazy lane
    doc = None
    artifact = ar.DEFAULT_ARTIFACT
    if artifact.exists():
        try:
            cached = json.loads(artifact.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            cached = None
        if (isinstance(cached, dict)
                and cached.get("schema") == ar.SCHEMA
                and cached.get("render_sha256") == ar.payload_sha256(cached)):
            doc = cached
    if doc is None:
        doc = ar.render()
        if doc.get("refused"):
            return doc
        ar.write_payload(doc)
    _ANATOMY_CACHE["payload"] = doc
    return doc


def anatomy_overlay_report() -> dict:
    """The ANATOMY OVERLAY panel's face: the nanobot overlay payload.

    The overlay is the atlas's own
    ``phibed.atlas.nanobot_overlay.build_overlay()`` — the air lane's real
    roster mapped onto the anatomy's OWN mm plate (a structure -> its mesh-
    bounds centre), colored by the roster's OWN verdicts, carrying the
    freshest session map's OWN ``rung_coherence`` readings (the plan's P3b).
    The route serves the payload AS BUILT: it invents nothing and seals no
    receipt (a panel poll never appends — the read-only reports' own rule).
    The artefact is served while it is CURRENT (its sha re-derives and it is
    not older than its live sources — ``nanobot_overlay.load_or_build``); a
    stale/absent/corrupt artefact is rebuilt.  An unreadable roster store
    speaks the overlay's sealed refusal (Law 171) — never a crash with a
    silently empty pane, never a stale swarm served as current.
    """
    from phibed.atlas import nanobot_overlay as no     # noqa: PLC0415 — lazy lane
    return no.load_or_build()


def anatomy_regrowth_report() -> dict:
    """The HOLOGRAPHIC REGROWTH panel's face: the growth payload.

    The regrowth is the atlas's own
    ``phibed.atlas.regrowth_render.load_or_build()`` — family H's OWN growth
    render (the display's per-structure closure + heal_delta) bound onto the
    anatomy render's OWN geometry by the atlas rung correspondence (the plan's
    P3c).  The route serves the payload AS BUILT: it invents nothing and seals
    no receipt (a panel poll never appends — the read-only reports' own rule).
    The artefact is served while it is CURRENT (its sha re-derives and it is
    not older than the anatomy render it rides); a stale/absent/corrupt
    artefact is rebuilt.  A refused render speaks the regrowth's sealed
    refusal (Law 171) — never a crash with a silently empty pane.  The growth
    is visible; the mechanism is never rendered.
    """
    from phibed.atlas import regrowth_render as rr     # noqa: PLC0415 — lazy lane
    return rr.load_or_build()


#: The calibration report's process cache (the report binds the renders + the
#: four faces; the first call builds/loads them, every later call serves it).
_CALIBRATION_CACHE: dict = {"report": None}


def calibration_report_route() -> dict:
    """The CALIBRATION panel's face: the calibration report payload.

    The report is the atlas's own ``phibed.atlas.calibration.calibration_report``
    — every plugin's output bound to the body's OWN references (the BodyParts3D
    mesh <-> the atlas 43 <-> the rung lanes <-> the DBW seed), the references
    SEALED in ``calibration/plugin_reference`` (a folder hash + a per-fixture
    sha256).  The route serves the report AS COMPUTED: the UI READS it (the T13
    rule — the UI never re-derives a reading) and invents nothing.  The verdict
    is ``[CALIBRATED]`` or the drift ``[ABSENT]`` + the spoken reason; a drift is
    never silently clamped (Law 171).
    """
    if _CALIBRATION_CACHE["report"] is not None:
        return _CALIBRATION_CACHE["report"]
    from phibed.atlas import calibration as cal   # noqa: PLC0415 — lazy lane
    rep = cal.calibration_report("femur")
    _CALIBRATION_CACHE["report"] = rep
    return rep


# ---------------------------------------------------------------------------
# The HTTP handler
# ---------------------------------------------------------------------------
class Handler(BaseHTTPRequestHandler):
    server_version = "PHIBED/1.0"
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):   # noqa: D401 - quiet by default
        pass

    # -- helpers ------------------------------------------------------------
    @property
    def state(self) -> AppState:
        return self.server.state

    def _console(self, query: dict) -> str:
        return (query.get("console") or ["default"])[0]

    def _send(self, status: int, body: bytes, content_type: str,
              extra_headers: dict | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj: dict, status: int = 200) -> None:
        body = json.dumps(obj, ensure_ascii=False, default=str).encode("utf-8")
        self._send(status, body, "application/json; charset=utf-8")

    # -- routes -------------------------------------------------------------
    def do_GET(self) -> None:   # noqa: N802 - the stdlib hook
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)
        if path in ("/", "/index.html"):
            return self._index()
        if path.startswith("/api/"):
            return self._api(path, query)
        return self._static(path)

    def _index(self) -> None:
        console_id = secrets.token_urlsafe(12)
        console = self.state.registry.get(console_id)
        # Pre-warm the CLI in the background (the WAV hash is ~3 s).
        threading.Thread(target=console.warm, daemon=True,
                         name=f"warm-{console_id[:8]}").start()
        html = (UI_DIR / "index.html").read_text(encoding="utf-8")
        html = (html
                .replace("__PHIBED_TOKEN__", self.state.token)
                .replace("__PHIBED_CONSOLE_ID__", console_id)
                .replace("__PHIBED_WS_PORT__",
                         str(getattr(self.server, "ws_port", DEFAULT_PORT + 1))))
        self._send(200, html.encode("utf-8"),
                   "text/html; charset=utf-8",
                   {"X-PHIBED-Token": self.state.token})

    def _api(self, path: str, query: dict) -> None:
        console = self.state.registry.get(self._console(query))
        if path == "/api/health":
            # the token is NOT exposed here (it rides the page + the WS upgrade)
            return self._json({"status": "ok", "host": HOST})
        if path == "/api/state":
            return self._json(state_report(console))
        if path == "/api/ears":
            return self._json(ears_report(self.state.csi_source,
                                          self.state.csi_baseline_source))
        if path == "/api/sniffer":
            return self._json(sniffer_report(self.state.csi_source,
                                             self.state.csi_baseline_source))
        if path == "/api/register":
            return self._json(register_report())
        if path == "/api/ledger":
            return self._json(ledger_report(console))
        if path == "/api/battery":
            return self._json(battery_report(console))
        if path == "/api/battery/result":
            return self._json(battery_result_report(
                (query.get("id") or [""])[0]))
        if path == "/api/ui-battery":
            return self._json(ui_battery_report(
                console, (query.get("battery") or [None])[0]))
        if path == "/api/map":
            return self._json(map_report(console))
        if path == "/api/plan":
            return self._json(plan_report(console))
        if path == "/api/census":
            return self._json(census_report(console))
        if path == "/api/delta":
            return self._json(delta_report(console))
        if path == "/api/field-heal":
            return self._json(field_heal_report(console))
        if path == "/api/ui-treatment":
            return self._json(ui_treatment_report(
                console, (query.get("treatment") or [None])[0]))
        if path == "/api/ui-live":
            return self._json(ui_live_report(
                console, (query.get("live") or [None])[0]))
        if path == "/api/manual":
            return self._json(manual_report())
        if path == "/api/anatomy":
            return self._json(anatomy_report())
        if path == "/api/anatomy/overlay":
            return self._json(anatomy_overlay_report())
        if path == "/api/anatomy/regrowth":
            return self._json(anatomy_regrowth_report())
        if path == "/api/calibration":
            return self._json(calibration_report_route())
        if path == "/api/field":
            return self._json(self.state.field.get())
        return self._json({"error": f"unknown endpoint {path!r}"}, 404)

    def _static(self, path: str) -> None:
        rel = path.lstrip("/")
        target = (UI_DIR / rel).resolve()
        # Path-traversal guard: the target must stay inside the UI tree.
        if UI_DIR.resolve() not in target.parents and target != UI_DIR.resolve():
            return self._json({"error": "forbidden"}, 403)
        if not target.is_file():
            return self._json({"error": "not found"}, 404)
        ctype = CONTENT_TYPES.get(target.suffix.lower(),
                                 "application/octet-stream")
        body = target.read_bytes()
        self._send(200, body, ctype)


class PhibedHTTPServer(ThreadingHTTPServer):
    """The loopback static + REST server."""

    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, addr, handler, state: AppState, ws_port: int):
        super().__init__(addr, handler)
        self.state = state
        self.ws_port = ws_port

    def handle_error(self, request, client_address):
        """Suppress the keep-alive reset noise (a closed browser tab)."""
        import sys
        exc = sys.exc_info()[1]
        if isinstance(exc, (ConnectionResetError, BrokenPipeError)):
            return
        super().handle_error(request, client_address)


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def _env_csi_sources(env=None) -> tuple:
    """The CSI feed sources from the environment.

    ``PHIBED_CSI_FILE`` is the live feed; ``PHIBED_CSI_BASELINE`` is the
    optional empty-room baseline the sniffer's presence differential reads
    against.  Either may be absent (the honest default: no live feed -> the
    wifi ear is DROPPED, spoken).
    """
    import os
    env = os.environ if env is None else env
    return (env.get("PHIBED_CSI_FILE") or None,
            env.get("PHIBED_CSI_BASELINE") or None)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    port = DEFAULT_PORT
    # the CSI feed: --csi <path> or the PHIBED_CSI_FILE env var (the honest
    # Wi-Fi sniffer lane; absent -> the wifi ear stays DROPPED); the optional
    # PHIBED_CSI_BASELINE empty-room baseline rides the same lane
    csi_source, csi_baseline_source = _env_csi_sources()
    i = 0
    while i < len(argv):
        if argv[i] == "--port" and i + 1 < len(argv):
            port = int(argv[i + 1])
            i += 2
        elif argv[i].startswith("--port="):
            port = int(argv[i].split("=", 1)[1])
            i += 1
        elif argv[i] == "--csi" and i + 1 < len(argv):
            csi_source = argv[i + 1]
            i += 2
        elif argv[i].startswith("--csi="):
            csi_source = argv[i].split("=", 1)[1]
            i += 1
        else:
            i += 1
    ws_port = port + 1

    token = secrets.token_urlsafe(32)   # the 256-bit console token
    state = AppState(token, csi_source=csi_source,
                     csi_baseline_source=csi_baseline_source)
    state.field.start()                 # the 2000-step FDTD, background thread

    httpd = PhibedHTTPServer((HOST, port), Handler, state, ws_port)
    bridge = create_bridge(state.registry, token, port=ws_port)
    bridge.start()

    print(f"PHI-BED console:  http://{HOST}:{port}/")
    print(f"  WebSocket:      ws://{HOST}:{ws_port}/ws/<console-id>")
    print(f"  token (256-bit): {token}")
    if csi_source:
        print(f"  CSI feed:       {csi_source}")
    else:
        print("  CSI feed:       none (the wifi ear is DROPPED, spoken)")
    if csi_baseline_source:
        print(f"  CSI baseline:   {csi_baseline_source}")
    else:
        print("  CSI baseline:   none (the motion-only reading)")
    print("  loopback only \u00b7 the volumetric room model is NOT built \u00b7 the field view "
          "is the real 2D-TMz D-cap projection")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nPHI-BED console: stopping")
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":   # pragma: no cover
    raise SystemExit(main())
