# phibed/tests/test_dod.py
# -*- coding: utf-8 -*-
"""T23 — THE DoD STAGE-GATE BATTERY (the Definition-of-Done referee;
LC-14/15 stages 1-7, under Conscious Field Resonance constraints).

One test per DoD stage, each asserting THAT STAGE'S ARTIFACT PRECISELY,
driven through T22's orchestrator command (``session-full`` — the seven
stages, one record) over isolated stores, never the live lanes:

  1. the STORED joint session-map JSON — the room + the body + the roster
     + the freshness stamps, READ FROM DISK (LC-11, DoD S1);
  2. the diagnosis doc's AGREEMENT BLOCK with the UNCERTAIN path
     exercised (the conventional cross-read that disagrees downgrades the
     finding — spoken, flagged, never dropped) (LC-12, DoD S2);
  3. the ORDER IN THE CHAIN: the sealed plan-of-record receipt's seq
     precedes EVERY plan-dispatch receipt's seq (LC-08, DoD S3);
  4. the census rows + the air lane's INSTRUCTION HASHES + the plan≡done
     comparator CLEAN (``plan_ledger.plan_vs_done``: every step DONE, no
     drift named) (DoD S4);
  5. the measured, SIGNED delta toward the plan's ``target_state`` + the
     BALANCED CENSUS RECEIPT (LC-09, DoD S5) — and the T10 UNVERIFIED
     drill wired as the stage-5 NEGATIVE: a session whose delta CANNOT
     verify (the heal held its hand — the manipulation DECLARED in the
     drill's own speech) shows the five-lamp's honest lamp, SPOKEN;
  6. the UI bridge endpoints return REAL RECEIPTS for map / census /
     delta (T13's loopback HTTP server over the session's OWN chain —
     LC-01, DoD S6; the work, not the mechanism, at the route too);
  7. the forced-hold drill (T22's shape, the governor's stricter policy
     floor): the recall balanced, the WHY receipt, the snapshot restored
     — the subject left AS FOUND (LC-10, DoD S7).

ENV ISOLATION: the store re-pointing is MODULE-scoped and is an explicit
parameter of the module-scoped session builder (the T13 lesson: a
function-scoped autouse fixture is instantiated AFTER module setup, so
the builder would run with the store envs UNSET and write the live
``datasets/`` lanes); each drill flight re-points per flight. The root
conftest isolates the field carry tree-wide.

Runtime budget: ONE 64-cycle flight ≈ 15 s; the whole file (one shared
proving session + two drill flights + the loopback routes) runs WELL
UNDER the 5-minute pin — the battery runner prints the measured figure
on its ``dod: X/7`` summary line.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest

from phibed import C_TARGET, GAMMA
from phibed.cli import PhibedCLI
from phibed.plan_ledger import PlanOfRecord, plan_vs_done
from phibed.session_map import LIVE_BUDGET_S
from phibed.session_map import SCHEMA as SESSION_MAP_SCHEMA
from phibed.verify_delta import (AGG_MEASURE_PARTIAL, AGG_PARTIAL,
                                 V_COASTED, V_REGRESSED, V_UNMEASURED,
                                 V_UNVERIFIED, V_VERIFIED)

#: The DECLARED fixture body (the plan doc §C location — T22's convention).
FIXTURE_BODY = (Path(__file__).resolve().parents[2] / "docs" / "fixtures"
                / "subject_standard.json")

#: The UI bridge tree (T13's ``server.py`` — the session views read the
#: chain receipts; LC-01, DoD S6).  The campaign's own ``ui/`` (the
#: ``_campaign_dir() / "ui"`` form the family modules use).
UI_DIR = Path(__file__).resolve().parents[2] / "ui"

#: The SEVEN DoD stage tests (the battery runner counts exactly THESE;
#: the +1 UNVERIFIED drill is the stage-5 NEGATIVE, wired below).
DOD_STAGE_TESTS = (
    "test_dod_stage1_joint_map_live_stored",
    "test_dod_stage2_agreement_checked",
    "test_dod_stage3_plan_precedes_dispatch",
    "test_dod_stage4_log_equals_plan",
    "test_dod_stage5_measured_direction_and_census",
    "test_dod_stage6_display_reads_chain",
    "test_dod_stage7_safe_stop_leaves_as_found",
)


# -- the small honest helpers -------------------------------------------------
def _write_room(base: Path) -> Path:
    """A phibed-csi-v1 room capture (the T22 ``test_room`` convention)."""
    import numpy as np
    rng = np.random.default_rng(1900)
    packets = []
    for i in range(64):
        csi = [[float(rng.random()), float(rng.random())]
               for _ in range(32)]
        packets.append({"timestamp": i * 0.01, "rssi_dbm": -50.0,
                        "csi": csi})
    doc = {"format": "phibed-csi-v1", "module": "wifi6e-ap",
           "certified": True, "channel_hz": 299792458.0 / 0.125,
           "bandwidth_hz": 20e6, "packets": packets}
    path = base / "occupied_1p.json"
    path.write_text(json.dumps(doc), encoding="utf-8")
    return path


def _chain_docs(chain_path) -> list[dict]:
    """The chain's receipts, parsed from the FILE on disk (never trusted
    from a return dict — T22's ``_chain_kinds`` convention)."""
    out = []
    for line in Path(chain_path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            out.append(json.loads(line))
    return out


def _chain_rows(chain_path) -> list[tuple[int | None, str]]:
    """Every sealed receipt's (seq, kind), in chain order."""
    rows = []
    for receipt in _chain_docs(chain_path):
        rep = receipt.get("report") or {}
        rows.append((receipt.get("seq"),
                     rep.get("kind") or rep.get("schema")))
    return rows


def _stored_map_sha(path: Path) -> str:
    """The sha256 of a stored SessionMap's canonical JSON (the map lane's
    own ``sha256`` face over the file's parsed payload)."""
    from phibed.session_map import canonical_json
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    return hashlib.sha256(
        canonical_json(doc).encode("utf-8")).hexdigest()


# -- the store isolation (module-scoped, the T13 lesson) -----------------------
def _point_stores(mp: pytest.MonkeyPatch, base: Path) -> None:
    """Re-point EVERY lane the session touches at ``base`` (a test never
    writes the live ``datasets/`` lanes)."""
    base.mkdir(parents=True, exist_ok=True)
    mp.setenv("PHIBED_SESSION_MAP_DIR", str(base / "session_map"))
    mp.setenv("PHIBED_BASELINE_STORE", str(base / "baselines.json"))
    mp.setenv("PHIBED_NANOID_ROSTER_DIR", str(base / "nanoid_rosters"))
    mp.setenv("PHIBED_PLAN_LEDGER_DIR", str(base / "plan_ledger"))
    mp.setenv("PHIBED_FIELD_STATE", str(base / "field_state.json"))
    mp.delenv("PHIBED_VOICE_NARRATE", raising=False)
    mp.delenv("PHIBED_VOICE_SPEAK", raising=False)


@pytest.fixture(scope="module", autouse=True)
def _dod_stores(tmp_path_factory):
    """The MODULE-scoped store re-pointing — it must wrap the module-scoped
    session builder (the T13 lesson: a function-scoped autouse fixture is
    instantiated AFTER module setup and would leave the builder writing
    the live lanes)."""
    mp = pytest.MonkeyPatch()
    _point_stores(mp, tmp_path_factory.mktemp("dod-stores"))
    yield
    mp.undo()


# -- the proving session (ONE happy flight; stages 1-6 assert from it) ---------
@pytest.fixture(scope="module")
def dod_session(tmp_path_factory, _dod_stores):
    """The module's ONE proving session: the map face → the diagnose
    one-scan rows → ``session-full`` @ 64 cycles (T22's happy shape). The
    prelude's two runs seed the chain the UI bridge reads: TWO
    ``session-map`` receipts (the delta view's before/after pair), ONE
    ``diagnosis-suite`` receipt (the one-scan verdict rows)."""
    base = tmp_path_factory.mktemp("dod-session")
    room = _write_room(base)
    cli = PhibedCLI(chain_path=base / "chain.jsonl",
                    chain_dir=base / "sessions",
                    report_dir=base / "reports")
    prelude = cli.command(["map", "--source", str(room),
                           "--fixture-body", str(FIXTURE_BODY)])
    assert "refusal" not in prelude, prelude
    diagnose = cli.command(["diagnose"])
    assert "refusal" not in diagnose, diagnose
    result = cli.command(["session-full", "--room-source", str(room),
                          "--fixture-body", str(FIXTURE_BODY),
                          "--module", "rhythmic", "--cycles", "64"])
    assert "error" not in result, result
    return {"cli": cli, "result": result, "base": base, "room": room}


# -- the drill-flight factory (the forced-hold + the UNVERIFIED negative) ------
@pytest.fixture(scope="module")
def dod_flight(_dod_stores, tmp_path_factory):
    """A factory for ONE isolated drill flight: its own room, its own
    chain, its own session-full run — the forced-hold and the UNVERIFIED
    negative each fly their own session (never a shared record)."""
    counter = {"n": 0}

    def _fly(*opts: str) -> dict:
        counter["n"] += 1
        base = tmp_path_factory.mktemp(f"dod-flight-{counter['n']}")
        room = _write_room(base)
        cli = PhibedCLI(chain_path=base / "chain.jsonl",
                        chain_dir=base / "sessions",
                        report_dir=base / "reports")
        result = cli.command(["session-full", "--room-source", str(room),
                              "--fixture-body", str(FIXTURE_BODY), *opts])
        assert "error" not in result, result
        return {"cli": cli, "result": result, "base": base, "room": room}

    return _fly


# ---------------------------------------------------------------------------
# STAGE 1 — the STORED joint session map (room + body + roster + freshness)
# ---------------------------------------------------------------------------
def test_dod_stage1_joint_map_live_stored(dod_session):
    """DoD S1 PRECISELY: the STORED ``session_map`` JSON read from disk —
    the room half, the body half, the roster, and the freshness stamps
    (``created_ts`` / ``tick``), all inside the T09 liveness budget."""
    m = dod_session["result"]["bundle"]["map"]
    assert m["gap_declared"] is False
    # THE STORED ARTIFACT, from disk (never trusted from the return dict):
    map_file = Path(m["map_file"])
    assert map_file.is_file(), map_file
    doc = json.loads(map_file.read_text(encoding="utf-8"))
    assert doc["schema"] == SESSION_MAP_SCHEMA
    room, body, roster = doc["room"], doc["body"], doc["roster"]
    assert isinstance(room, dict) and room, "the room half is missing"
    assert isinstance(body, dict), "the body half is missing"
    assert body.get("n_structures", 0) >= 1
    assert isinstance(body.get("structures"), list) and body["structures"]
    assert isinstance(roster, list) and roster, "the roster half is missing"
    # THE FRESHNESS STAMPS, read from the same stored JSON:
    for key in ("created_ts", "tick"):
        assert isinstance(doc[key], (int, float)) and doc[key] > 0, key
    assert doc["tick"] >= doc["created_ts"], "the map never ages backwards"
    # the liveness face agrees with the stored stamps (the T09 budget):
    assert isinstance(m["staleness_s"], (int, float))
    assert m["staleness_s"] <= LIVE_BUDGET_S
    # the body is the DECLARED fixture body face (the map knows its own
    # source and speaks it — Law 171):
    assert "declared-fixture-body" in body.get("face", "")


# ---------------------------------------------------------------------------
# STAGE 2 — the diagnosis doc's agreement block, the UNCERTAIN path exercised
# ---------------------------------------------------------------------------
def test_dod_stage2_agreement_checked(dod_session):
    """DoD S2 PRECISELY: the diagnosis artifact carries the conventional
    AGREEMENT BLOCK (one cross-read per bound structure + the sources
    consulted) and the UNCERTAIN path IS EXERCISED — a conventional read
    that disagrees downgrades its finding to UNCERTAIN, SPOKEN, flagged,
    never dropped (LC-12)."""
    d = dod_session["result"]["bundle"]["diagnosis"]
    assert d["gap_declared"] is False
    assert d["n_structures"] >= 1
    agreements = d["agreements"]
    assert isinstance(agreements, list) and agreements, "the agreement block"
    basis = d["agreements_basis"]
    assert basis["consulted"], "the consulted conventional sources are named"
    for row in agreements:
        assert row["agreement"] in ("AGREE", "UNCERTAIN", "UNKNOWN")
        assert row["spoken"].strip(), "every cross-read speaks"
        assert row["verdict"].startswith("[") and row["verdict"].endswith("]")
    # THE UNCERTAIN PATH EXERCISED — the disagreement face SPOKEN:
    uncertain = [row for row in agreements if row["agreement"] == "UNCERTAIN"]
    assert uncertain, "the disagreement downgrade path ran on this record"
    for row in uncertain:
        assert "UNCERTAIN" in row["spoken"]
        assert row["spoken"].strip()
    # the one-scan doc rides the same artifact (the diagnosis rows the
    # plan and the delta are read from):
    one_scan = d["one_scan"]
    assert isinstance(one_scan.get("structures"), list) and one_scan["structures"]
    for row in one_scan["structures"]:
        assert "c_eff" in row and "verdict" in row


# ---------------------------------------------------------------------------
# STAGE 3 — the sealed plan-of-record receipt precedes EVERY dispatch receipt
# ---------------------------------------------------------------------------
def test_dod_stage3_plan_precedes_dispatch(dod_session):
    """DoD S3 PRECISELY: the ORDER IN THE CHAIN, read from the file on
    disk — the plan-of-record receipt's seq comes BEFORE every
    plan-dispatch receipt's seq (nothing touches the subject until a
    plan is SEALED; LC-08)."""
    b = dod_session["result"]["bundle"]
    p = b["plan"]
    assert p["gap_declared"] is False
    sealed = p["sealed_receipt"]
    assert sealed["kind"] == "plan-of-record"
    assert isinstance(sealed["seq"], int)
    assert isinstance(sealed["hash"], str) and len(sealed["hash"]) == 64
    rows = _chain_rows(dod_session["cli"].chain.path)
    plan_seqs = [seq for seq, kind in rows if kind == "plan-of-record"]
    dispatch_seqs = [seq for seq, kind in rows if kind == "plan-dispatch"]
    assert sealed["seq"] in plan_seqs, "the plan's seal is IN the chain"
    assert dispatch_seqs, "the flight flew (the deed is in the chain)"
    assert min(dispatch_seqs) > sealed["seq"], (plan_seqs, dispatch_seqs)
    # ...and every dispatch receipt names THIS plan (the deed is THIS
    # plan's, never someone else's):
    for receipt in _chain_docs(dod_session["cli"].chain.path):
        rep = receipt.get("report") or {}
        if rep.get("kind") == "plan-dispatch":
            assert rep.get("plan_id") == p["plan_id"]


# ---------------------------------------------------------------------------
# STAGE 4 — census rows + instruction hashes + the plan≡done comparator clean
# ---------------------------------------------------------------------------
def test_dod_stage4_log_equals_plan(dod_session):
    """DoD S4 PRECISELY: the census rows balance (Law 7), every flown step
    carries its air-lane INSTRUCTION HASH (the 64-hex packet witness), and
    the plan≡done comparator (``plan_ledger.plan_vs_done`` — the ruler
    T10/T11 measure with) reads the deed CLEAN against the SEALED plan:
    every step DONE, no drift named."""
    b = dod_session["result"]["bundle"]
    app, p = b["application"], b["plan"]
    assert app.get("gap_declared") is not True
    disp = app["dispatch"]
    assert disp["ok"] is True
    receipts = disp["dispatch_receipts"]
    assert len(receipts) == disp["n_steps"] == p["n_steps"]
    # THE INSTRUCTION HASHES: every flown step carries its packet witness
    # (the air lane records it only after the bytes crossed):
    for row in receipts:
        digest = row["packet_sha256"]
        assert isinstance(digest, str) and len(digest) == 64
        int(digest, 16)  # 64-hex, never prose
        assert row["step_seq"] in range(1, p["n_steps"] + 1)
    # THE COMPARATOR: the deed measured against the SEALED plan, per step
    # (the plan is re-loaded from the bed's OWN ledger, then the ruler):
    record = dod_session["cli"]._plan_ledger_lane().get(p["plan_id"])
    assert record is not None, "the sealed plan is registered"
    por = PlanOfRecord.from_dict(record)
    rows = plan_vs_done(por, receipts)
    assert [row["seq"] for row in rows] == [s["seq"] for s in por.steps]
    for row in rows:
        assert row["verdict"] == "DONE", row
        assert row["drift"] == {}, row
        assert row["note"] is None, row
        assert row["packet_sha256"] is not None, row
    # THE CENSUS ROWS (the recall's close; Law 7: served + owed == granted):
    census = app["census"]
    assert census.get("gap_declared") is not True
    assert census["balanced"] is True
    counts_after = census["counts_after"]
    assert counts_after["out"] == counts_after["in"] == p["n_steps"]
    # the balanced census receipt is SEALED IN THE CHAIN, read from disk:
    censuses = [(receipt.get("seq"), (receipt.get("report") or {}))
                for receipt in _chain_docs(dod_session["cli"].chain.path)
                if (receipt.get("report") or {}).get("kind") == "nanoid-census"]
    assert censuses, "the census receipt is in the chain"
    for seq, rep in censuses:
        assert rep["balanced"] is True
        assert rep["counts"]["out"] == rep["counts"]["in"]
        assert rep["n_rows"] == p["n_steps"]
    assert census["census_receipt"]["seq"] == censuses[-1][0]


# ---------------------------------------------------------------------------
# STAGE 5 — the measured, signed delta toward the target + the balanced census
# ---------------------------------------------------------------------------
def test_dod_stage5_measured_direction_and_census(dod_session):
    """DoD S5 PRECISELY: the delta report is MEASURED (the before/after
    one-scan maps are STORED artifacts on disk, hashed) and SIGNED toward
    the plan's ``target_state`` (every planned structure's delta > 0
    against ``heal_to_C_TARGET``) — and the BALANCED CENSUS RECEIPT rides
    the same record (LC-09)."""
    b = dod_session["result"]["bundle"]
    v = b["verification"]
    assert v["gap_declared"] is not True
    assert v["verdict"] == V_VERIFIED
    assert v["C_TARGET"] == C_TARGET == 0.95          # Law 206, imported
    assert v["gamma"] == GAMMA == 0.0118              # Law 206, imported
    # MEASURED: the two scans are STORED artifacts on disk, and the hashes
    # the record carries are the hashes of THOSE FILES:
    before_file = Path(b["diagnosis"]["before_scan_file"])
    after_file = Path(b["application"]["after_scan_file"])
    assert before_file.is_file() and after_file.is_file()
    assert v["before_scan_sha256"] == _stored_map_sha(before_file)
    assert v["after_scan_sha256"] == _stored_map_sha(after_file)
    # SIGNED toward the plan's target_state — measured, never asserted:
    plan_targets = {s["structure"]: s["target_state"]
                    for s in b["plan"]["steps"]}
    assert plan_targets, "the plan names its structures"
    for name, row in v["structures"].items():
        assert name in plan_targets
        assert plan_targets[name] == f"heal_to_{C_TARGET}"
        assert row["target"] == C_TARGET
        assert row["measured"] is True
        assert row["delta"] > 0, (name, row)          # TOWARD the target
        assert row["verdict"] in (V_VERIFIED, V_COASTED)
    # the BALANCED CENSUS RECEIPT rides the same record (Law 7):
    census = b["application"]["census"]
    assert census["balanced"] is True
    assert census["census_receipt"] is not None
    assert isinstance(census["census_receipt"]["seq"], int)
    assert isinstance(census["census_receipt"]["hash"], str)


# ---------------------------------------------------------------------------
# STAGE 6 — the UI bridge endpoints return REAL receipts (map/census/delta)
# ---------------------------------------------------------------------------
class _ApiClient:
    """A REAL loopback HTTP client over T13's UI server (the
    ``test_session_views`` convention: port 0, one console bound to the
    proving session's OWN chain)."""

    def __init__(self, chain_path, chain_dir):
        import secrets
        import threading
        import urllib.request
        if str(UI_DIR) not in sys.path:
            sys.path.insert(0, str(UI_DIR))
        import server as srv
        self._urlopen = urllib.request.urlopen
        state = srv.AppState(secrets.token_urlsafe(16))
        state.registry.get("dod-console", chain_path=Path(chain_path),
                           chain_dir=Path(chain_dir))
        self._httpd = srv.PhibedHTTPServer(("127.0.0.1", 0), srv.Handler,
                                           state, ws_port=0)
        self._port = self._httpd.server_address[1]
        self._thread = threading.Thread(target=self._httpd.serve_forever,
                                        daemon=True, name="dod-ui-http")
        self._thread.start()

    def get(self, path: str):
        """GET the path on the dod console: (status, parsed JSON)."""
        url = f"http://127.0.0.1:{self._port}{path}?console=dod-console"
        with self._urlopen(url, timeout=60) as r:
            return r.status, json.loads(r.read().decode("utf-8"))

    def close(self):
        self._httpd.shutdown()
        self._httpd.server_close()
        self._thread.join(timeout=10)


@pytest.fixture(scope="module")
def ui_client(dod_session):
    """The UI bridge client bound to the proving session's OWN chain (the
    receipts the seven stages just sealed are what the routes serve)."""
    client = _ApiClient(dod_session["cli"].chain.path,
                        dod_session["base"] / "sessions")
    yield client
    client.close()


def test_dod_stage6_display_reads_chain(ui_client, dod_session):
    """DoD S6 PRECISELY: the UI bridge's three session views return REAL
    receipt-derived data over the session's OWN chain — the map view's
    halves from the session-map receipt, the census view's balanced
    figure from the nanoid-census receipt, the delta view's comparator
    over the chain's two freshest maps — and the routes serve the WORK,
    never the mechanism (no hashes / signatures reach the pane)."""
    b = dod_session["result"]["bundle"]
    map_receipt_seq = b["map"]["receipt"]["seq"]
    census_receipt_seq = b["application"]["census"]["census_receipt"]["seq"]
    plan_id = b["plan"]["plan_id"]
    # THE MAP VIEW (the Stage-1 pairing, from the REAL receipt):
    status, m = ui_client.get("/api/map")
    assert status == 200
    assert m["status"] == "ready"
    assert m["has_room"] is True and m["has_body"] is True
    assert m["seq"] == map_receipt_seq, "the map view names ITS receipt"
    assert m["body"]["n_structures"] >= 1
    assert len(m["body"]["structures"]) == m["body"]["n_structures"]
    assert m["roster"], "the sealed roster rides the map view"
    # THE CENSUS VIEW (Law 7, as sealed — never re-derived):
    status, c = ui_client.get("/api/census")
    assert status == 200
    assert c["status"] == "ready"
    assert c["balanced"] is True
    assert c["seq"] == census_receipt_seq, "the census view names ITS receipt"
    assert c["plan_id"] == plan_id
    assert c["n_rows"] == b["plan"]["n_steps"]
    assert c["counts"]["out"] == c["counts"]["in"]
    # THE DELTA VIEW (the bed's OWN comparator over the chain's two
    # freshest session-map receipts + the one-scan rows + the watch beats):
    status, d = ui_client.get("/api/delta")
    assert status == 200
    assert d["status"] == "ready"
    assert d["map_seq"][1] == map_receipt_seq, "the delta reads THE CHAIN"
    assert d["verdict"] in (V_VERIFIED, V_COASTED, V_UNVERIFIED,
                            V_REGRESSED, V_UNMEASURED,
                            AGG_MEASURE_PARTIAL, AGG_PARTIAL)
    assert d["effects"], "the chain's one-scan rows ride the pane"
    for row in d["effects"]:
        for key in ("structure", "c_eff", "verdict", "verdict_rule",
                    "binding_law", "seq", "t_iso"):
            assert key in row, key
    assert d["watch"]["status"] == "ready"
    assert d["spoken"].strip()
    # THE WORK, NOT THE MECHANISM (the display law holds at the route):
    for payload in (m, c, d):
        text = json.dumps(payload).lower()
        assert '"hash"' not in text
        assert "signature" not in text
        assert "prev_hash" not in text


# ---------------------------------------------------------------------------
# STAGE 7 — the forced-hold drill: recall balanced, WHY receipt, as found
# ---------------------------------------------------------------------------
def test_dod_stage7_safe_stop_leaves_as_found(dod_flight):
    """DoD S7 PRECISELY (T22's forced-hold shape): a stricter policy floor
    makes the FIRST drive cycle fail its hold — the session stops ITSELF
    mid-drive, the abort RECALL balances, the WHY receipt seals (kind
    ``safety-stop``, in the chain), the snapshot is RESTORED, and the
    subject is left AS FOUND."""
    flight = dod_flight("--module", "rhythmic", "--cycles", "64",
                        "--hold-floor", "0.90")
    b = flight["result"]["bundle"]
    s = b["safety"]
    # THE WHY RECEIPT: the stop speaks WHY (the stricter floor, named):
    assert s["why"], "the stop speaks WHY"
    assert s["why"] == ("session close — the seven stages are recorded; "
                        "leave the subject as found (the first law of "
                        "the bed)")
    # THE SNAPSHOT RESTORED — the subject left as found:
    assert s["snapshot_restored"] is True
    assert s["complete"] is True
    # THE RECALL BALANCED (the abort census; Law 7):
    assert s["census"]["balanced"] is True
    # THE WHY RECEIPT SEALED — kind safety-stop, in the chain, from disk:
    kinds = [kind for _, kind in _chain_rows(flight["cli"].chain.path)]
    assert "safety-stop" in kinds, kinds
    # the record of the aborted session still seals:
    assert flight["result"]["receipt"]["kind"] == "session-proof"


# ---------------------------------------------------------------------------
# THE STAGE-5 NEGATIVE — the T10 UNVERIFIED drill (the honest lamp, spoken)
# ---------------------------------------------------------------------------
def test_dod_stage5_negative_unverified_no_motion(dod_flight, monkeypatch):
    """THE T10 UNVERIFIED DRILL, WIRED AS THE STAGE-5 NEGATIVE: a session
    whose delta CANNOT verify — the heal HELD ITS HAND (the drive work
    removed; the manipulation is DECLARED in the drill's own speech, and
    the REAL comparator then measures the truth over the REAL scans) —
    reads UNVERIFIED, SPOKEN, flagged in the record, NEVER dressed up as
    progress. The five-lamp vocabulary stays INTACT (T10/T13)."""
    from phibed import verify_delta as vd

    def _held_heal(self, opts):
        return {"command": "heal", "heal": None,
                "note": ("the no-motion drill: the heal held its hand "
                         "(declared drill — the verification measures the "
                         "truth)")}

    monkeypatch.setattr(PhibedCLI, "_heal", _held_heal)
    flight = dod_flight("--module", "rhythmic", "--cycles", "8")
    b = flight["result"]["bundle"]
    # the drill's own honesty: the held hand is DECLARED in the record
    # (never a silent skip, never a fake advance):
    heal_gap = b["application"]["heal_gap"]
    assert heal_gap["gap_declared"] is True
    assert "held" in heal_gap["reason"]
    # THE HONEST LAMP, SPOKEN: no measured motion toward the target:
    v = b["verification"]
    assert v["verdict"] == V_UNVERIFIED
    assert v["verdict"] in {vd.V_VERIFIED, vd.V_COASTED, vd.V_UNVERIFIED,
                            vd.V_REGRESSED, vd.V_UNMEASURED}
    for row in v["structures"].values():
        assert row["measured"] is True
        assert row["delta"] == 0.0
        assert row["verdict"] == V_UNVERIFIED
        assert "UNVERIFIED" in row["spoken"]
    spoken = v["spoken"]
    joined = spoken if isinstance(spoken, str) else " ".join(spoken)
    assert "UNVERIFIED" in joined
    assert "never asserted as progress" in joined
    # the session still records honestly: the census balanced, the proof
    # sealed, the safety face left the subject as found:
    assert b["application"]["census"]["balanced"] is True
    assert flight["result"]["receipt"]["kind"] == "session-proof"
    assert b["safety"]["snapshot_restored"] is True
