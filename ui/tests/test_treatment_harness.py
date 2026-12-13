# -*- coding: utf-8 -*-
"""tests/test_treatment_harness.py — THE TREATMENT MODELING HARNESS (P5, §4.3).

The plan (docs/2026-12-05-ANATOMY-UI-PLUGIN-PLAN.md §4.3): *every treatment:
each treatment module runs through the UI modeling system and is asserted
detail-by-detail (the treatment's steps ↔ the plan ↔ the census ↔ the
measured delta).*  The harness runs ONE treatment module through the estate's
OWN lanes — the mission (the treatment's steps) → the sealed plan → the
dispatch (the roster) → the recall (the census, out == in) → the measured
delta (verify_delta over the treatment's before/after) — seals every receipt
on the console's chain, and derives the treatment's verdict from the UI's
READ FACE ALONE (the T13 rule: the UI reads, never re-derives).

Every claim carries its falsified-if:

 (a) the FIRST TREATMENT (decoherence_repair) end-to-end: its UI verdict is
     PASS and equals its direct run;  FALSIFIED IF the UI verdict is not
     PASS, or the readback and the direct run disagree;
 (b) the treatment's STEPS ↔ the PLAN: the sealed plan-of-record carries
     exactly the treatment's steps (structure/rung/digit/technique/target);
     FALSIFIED IF a step is invented, dropped, or drifted;
 (c) the PLAN ↔ the CENSUS: the census balances (out == in) and its counts
     equal the plan's steps (every planned step flew and came home);
     FALSIFIED IF the census is open, or a step flew without a plan;
 (d) the CENSUS ↔ the MEASURED DELTA: the delta face's per-structure delta
     equals the treatment's OWN heal delta, over exactly the plan's
     structures, and the UI's delta face carries the SAME per-structure
     before/after/delta;  FALSIFIED IF the measurement contradicts the
     treatment or the UI face drifts from it;
 (e) the harness READS, never re-derives: a BROKEN read path FAILS the
     treatment even though its direct run passes;  FALSIFIED IF a broken
     read still yields PASS;
 (f) an ABSENT plan / an UNBALANCED census / a DRIFTED calibration each FAIL
     the treatment through the UI;  FALSIFIED IF any passes, is clamped, or
     is dressed as a real reading;
 (g) the ``/api/ui-treatment`` route is READ-ONLY: an idle console derives
     FAIL — it NEVER runs a treatment;  FALSIFIED IF an idle console PASSes;
 (h) a MISSING DATUM is ``[ABSENT]``-spoken: the rows with no lawful
     destination (rung 0 / no declared structure) are skipped and spoken,
     never planned, never flown;  FALSIFIED IF a ghost step enters the plan.

The client is a REAL loopback HTTP client over the UI's own server
(``srv.PhibedHTTPServer`` on port 0) with a temp chain per module (the
campaign chain is never touched, UI_DESIGN §7.11).  Nothing is mocked: every
fixture is the build's own artefact (the seed person, the treatment mission,
the plan ledger, the roster, verify_delta, the calibration lane).
"""
from __future__ import annotations

import json
import secrets
import sys
import threading
import urllib.request
from pathlib import Path

import pytest

UI_DIR = Path(__file__).resolve().parents[1]
CAMPAIGN_DIR = UI_DIR.parent
for _p in (str(UI_DIR), str(CAMPAIGN_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import server as srv                                     # noqa: E402
from terminal_bridge import ConsoleRegistry  # noqa: E402
from phibed.atlas.address_book import load_address_book  # noqa: E402
from battery.treatment_harness import (                  # noqa: E402
    STRUCTURE_NAMING, TREATMENTS, TREATMENT_FACES, TreatmentSpec,
    build_treatment_steps, derive_treatment_verdict,
    read_treatment_verdict, run_treatment_through_ui,
)
from battery.ui_harness import ReadPathGuard            # noqa: E402

#: The plan's §4.3 verdict codes (the calibration's OWN marks, imported).
CALIBRATED = "[CALIBRATED]"
ABSENT = "[ABSENT]"

#: The five treatment modes (the treatment registry's declared order).
MODES = ("decoherence_repair", "digit_splice", "protect", "scale_cascade",
         "template_restore")


# ---------------------------------------------------------------------------
# The fixtures (the build's own artefacts; a temp chain + stores per module)
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def treatment_env(tmp_path_factory):
    """A console on a temp chain, with the estate's store lanes isolated to a
    temp tree (a test never writes the live datasets).  The env is restored on
    teardown so the other proving modules see their own lanes."""
    import os
    tmp = tmp_path_factory.mktemp("treatment-harness")
    keys = ("PHIBED_SESSION_MAP_DIR", "PHIBED_PLAN_LEDGER_DIR",
            "PHIBED_NANOID_ROSTER_DIR")
    saved = {key: os.environ.get(key) for key in keys}
    os.environ["PHIBED_SESSION_MAP_DIR"] = str(tmp / "session_map")
    os.environ["PHIBED_PLAN_LEDGER_DIR"] = str(tmp / "plan_ledger")
    os.environ["PHIBED_NANOID_ROSTER_DIR"] = str(tmp / "nanoid_rosters")
    registry = ConsoleRegistry()
    console = registry.get("treatment-console",
                           chain_path=tmp / "chain.jsonl",
                           chain_dir=tmp / "sessions")
    try:
        yield {"console": console, "tmp": tmp}
    finally:
        for key, value in saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


@pytest.fixture(scope="module")
def first_run(treatment_env):
    """The FIRST treatment's end-to-end run (shared: the mission is ~seconds)."""
    return run_treatment_through_ui(
        TREATMENTS["decoherence_repair"], console=treatment_env["console"])


@pytest.fixture()
def idle_console(tmp_path):
    """A FRESH console on a fresh chain (nothing has sealed) — the read-only
    / absent-plan probes."""
    registry = ConsoleRegistry()
    return registry.get("treatment-idle",
                        chain_path=tmp_path / "idle-chain.jsonl",
                        chain_dir=tmp_path / "idle-sessions")


@pytest.fixture(scope="module")
def drifted_calibration():
    """A REAL drifted calibration face: the calibration lane's OWN
    ``calibrate_structure`` over a PERTURBED reference tree (the atlas
    calibration test's ``_perturb`` technique)."""
    from phibed.atlas import calibration as cal

    refs = cal._reference_tree_impl()
    bad = json.loads(json.dumps(refs))
    bad["mesh_reference.json"]["structures"]["FMA9611"]["bounds_mm"][1][2] += 1.0
    rep = cal.calibrate_structure("femur", refs=bad, check_seal=False)
    assert rep["verdict"] == cal.ABSENT, rep
    assert rep["refused"] is True
    return rep


class _ApiClient:
    """A REAL loopback HTTP client over the UI's own HTTP server (port 0)."""

    def __init__(self, chain_path, chain_dir):
        state = srv.AppState(secrets.token_urlsafe(16))
        state.registry.get("treatment-route", chain_path=Path(chain_path),
                           chain_dir=Path(chain_dir))
        self._httpd = srv.PhibedHTTPServer(("127.0.0.1", 0), srv.Handler,
                                           state, ws_port=0)
        self._port = self._httpd.server_address[1]
        self._thread = threading.Thread(target=self._httpd.serve_forever,
                                        daemon=True, name="treatment-http")
        self._thread.start()

    def get(self, path: str):
        sep = "&" if "?" in path else "?"
        url = (f"http://127.0.0.1:{self._port}{path}{sep}"
               "console=treatment-route")
        with urllib.request.urlopen(url, timeout=180) as r:
            return r.status, json.loads(r.read().decode("utf-8"))

    def close(self):
        self._httpd.shutdown()
        self._httpd.server_close()
        self._thread.join(timeout=10)


@pytest.fixture()
def route_client(tmp_path):
    client = _ApiClient(tmp_path / "chain.jsonl", tmp_path / "sessions")
    yield client
    client.close()


# ---------------------------------------------------------------------------
# (a) the first treatment end-to-end through the UI
# ---------------------------------------------------------------------------
def test_the_first_treatment_is_proven_end_to_end_through_the_ui(first_run):
    """decoherence_repair: the UI verdict is PASS and equals its direct run;
    the provenance is exactly the UI's read faces."""
    out = first_run
    assert out.verdict == "PASS", out.spoken
    assert out.direct_pass is True
    assert out.match is True                     # the UI readback == the direct run
    assert out.guard_ok is True
    assert set(out.provenance) == set(TREATMENT_FACES)
    # the faces the verdict was computed from are the UI's OWN read faces
    assert out.reads["plan"]["status"] == "ready"
    assert out.reads["plan"]["plan_id"]
    assert out.reads["census"]["status"] == "ready"
    assert out.reads["census"]["balanced"] is True
    assert out.reads["delta"]["status"] == "ready"
    assert out.reads["delta"]["verdict"] == "VERIFIED"
    assert out.reads["calibration"]["verdict"] == CALIBRATED


# ---------------------------------------------------------------------------
# (b) the treatment's steps ↔ the plan
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("mode", MODES)
def test_the_treatments_steps_match_the_sealed_plan(treatment_env, mode):
    """The sealed plan-of-record carries EXACTLY the treatment's steps —
    every structure/rung/digit/technique/target, never invented, never
    dropped."""
    out = run_treatment_through_ui(TREATMENTS[mode],
                                   console=treatment_env["console"])
    record = out.record
    steps = record["steps"]
    plan = record["plan"]
    assert plan["n_steps"] == len(steps) > 0
    assert plan["steps"] == [dict(s) for s in steps]
    # the UI's plan face serves the SAME sealed steps
    face = out.reads["plan"]
    assert face["n_steps"] == len(steps)
    assert face["steps"] == [dict(s) for s in steps]
    # the plan's id is content-addressed over its own steps (the ledger's law)
    from phibed.plan_ledger import PlanOfRecord
    assert plan["plan_id"] == PlanOfRecord(
        steps=steps, map_ref=plan["map_ref"]).plan_id
    # the treatment's rows are the plan's source: every step's rung/digit is
    # the treatment row's OWN
    rows = {int(r["rung"]): r for r in (record["result"].get("rows") or [])}
    for step in steps:
        row = rows[int(step["rung"])]
        assert step["digit"] == int(row["digit_before"])
        assert step["technique"] == TREATMENTS[mode].op
        assert step["target_state"] == "heal_to_0.95"


# ---------------------------------------------------------------------------
# (c) the plan ↔ the census (out == in)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("mode", MODES)
def test_the_census_balances_out_equals_in(treatment_env, mode):
    """The census balances: every planned step flew (out == n_steps) and came
    home (out == in) — Law 7."""
    out = run_treatment_through_ui(TREATMENTS[mode],
                                   console=treatment_env["console"])
    record = out.record
    census = record["census"]
    assert census is not None
    assert census["balanced"] is True
    counts = census["counts_after"]
    assert counts["out"] == counts["in"] == record["plan"]["n_steps"]
    # the UI's census face serves the SAME balanced figure
    face = out.reads["census"]
    assert face["balanced"] is True
    assert face["counts"]["out"] == face["counts"]["in"]
    # the census receipt names the plan it accounts
    assert census["census_receipt"] is not None
    assert census["census_receipt"]["report"]["plan_id"] == record["plan"]["plan_id"]


# ---------------------------------------------------------------------------
# (d) the census ↔ the measured delta
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("mode", MODES)
def test_the_measured_delta_matches_the_treatments_heal(treatment_env, mode):
    """The delta face's per-structure delta equals the treatment's OWN heal
    delta, over exactly the plan's structures — the measurement witnesses the
    treatment, never contradicts it.  The UI's delta face carries the SAME
    per-structure before/after/delta (the pane's rows are the read face, never
    a second derivation), and the payload declares the rung-proxy granularity.
    """
    out = run_treatment_through_ui(TREATMENTS[mode],
                                   console=treatment_env["console"])
    record = out.record
    delta = record["delta"]
    assert delta is not None and delta.get("structures")
    structures = delta["structures"]
    # the delta covers exactly the plan's structures
    assert set(structures) == {s["structure"] for s in record["steps"]}
    readings = {r["structure"]: r for r in record["readings"].values()}
    for name, row in structures.items():
        reading = readings[name]
        if reading["heal_delta"] is None:
            # a missing after-datum is UNMEASURED (absent is spoken), never
            # a fabricated motion
            assert row["verdict"] == "UNMEASURED"
            continue
        assert row["delta"] == pytest.approx(reading["heal_delta"], abs=1e-9)
        assert row["before"] == pytest.approx(reading["before"], abs=1e-9)
        assert row["after"] == pytest.approx(reading["after"], abs=1e-9)
    # the UI's delta face carries the SAME per-structure before/after/delta
    # (the pane's rows are the read face, never a second derivation)
    ui_rows = out.reads["delta"]["structures"]
    assert set(ui_rows) == set(structures)
    for name, row in structures.items():
        ui_row = ui_rows[name]
        for field in ("before", "after", "delta"):
            if row[field] is None:
                assert ui_row[field] is None
            else:
                assert ui_row[field] == pytest.approx(row[field], abs=1e-9)
        assert ui_row["verdict"] == row["verdict"]
    # the UI's delta face carries the SAME measured verdict
    assert out.reads["delta"]["verdict"] == delta["verdict"]
    # the delta's granularity is DECLARED: one primary structure per rung (a
    # proxy), while the regrowth render addresses all 42 anatomy structures
    assert record["structure_naming"] == STRUCTURE_NAMING


def test_the_first_treatments_measured_delta_is_verified(first_run):
    """The first treatment's measured delta is VERIFIED (the treatment moved
    the structure in the planned direction)."""
    delta = first_run.record["delta"]
    assert delta["verdict"] == "VERIFIED"
    row = next(iter(delta["structures"].values()))
    assert row["verdict"] == "VERIFIED"
    assert row["delta"] > 0.0


def test_unverified_body_wide_motion_is_not_dressed_as_progress(treatment_env):
    """template_restore is a true no-op (the DBW is already the template: 0/7
    structures moved -> UNVERIFIED); protect is PARTIAL, not a no-op (its
    carrier is already held on two structures — femur/skin sit AT target,
    delta 0 — while five move: 5/7 VERIFIED, 2 UNVERIFIED).  Either way the
    harness's verdict FAILs — the treatment's own ``ok`` is True, but a claim
    of healing is verified by MEASUREMENT, never asserted (the harness never
    dresses unverified body-wide motion as progress)."""
    for key, lamp in (("protect", "PARTIAL"),
                      ("template_restore", "UNVERIFIED")):
        out = run_treatment_through_ui(TREATMENTS[key],
                                       console=treatment_env["console"])
        assert out.direct_pass is True          # the treatment itself did not refuse
        assert out.reads["delta"]["verdict"] == lamp
        assert out.verdict == "FAIL"            # the measurement does not verify motion
        assert out.match is False               # the UI's read face governs, not the claim


# ---------------------------------------------------------------------------
# (e) the harness READS, never re-derives
# ---------------------------------------------------------------------------
def test_the_verdict_is_derived_from_the_read_faces_alone():
    """The verdict function receives the faces + the guard — never the
    treatment's direct result; a broken guard FAILS a treatment whose faces
    all pass."""
    guard = ReadPathGuard()
    payloads = {
        "plan": {"status": "ready", "plan_id": "PLAN-X", "n_steps": 1,
                 "steps": []},
        "census": {"status": "ready", "balanced": True,
                   "counts": {"out": 1, "in": 1}},
        "delta": {"status": "ready", "verdict": "VERIFIED", "structures": {}},
        "calibration": {"verdict": CALIBRATED, "refused": False},
    }
    faces = {name: guard.read(name, lambda p=p: p)
             for name, p in payloads.items()}
    verdict, provenance, spoken = derive_treatment_verdict(faces, guard)
    assert verdict == "PASS"
    assert provenance == list(payloads)

    # the falsifier: a broken read path FAILS even though every face passes
    guard.broken.append({"face": "census",
                         "error": "ValueError: the read path is broken"})
    verdict2, _, spoken2 = derive_treatment_verdict(faces, guard)
    assert verdict2 == "FAIL"
    assert "BROKEN" in spoken2


def test_a_broken_read_fails_the_treatment_even_though_the_direct_run_passes(
        treatment_env):
    """A UI read that RAISES is recorded by the guard as BROKEN and FAILS the
    treatment — never re-derived to a pass."""
    def _boom():
        raise ValueError("the read path is broken")

    out = run_treatment_through_ui(
        TREATMENTS["decoherence_repair"], console=treatment_env["console"],
        routes={"census": _boom})
    assert out.direct_pass is True
    assert out.guard_ok is False
    assert out.verdict == "FAIL"
    assert "BROKEN" in out.spoken
    assert out.reads["census"] is None


# ---------------------------------------------------------------------------
# (f) an absent plan / an unbalanced census / a drifted calibration FAIL
# ---------------------------------------------------------------------------
def test_an_absent_plan_fails_the_treatment(idle_console):
    """An idle console (no plan has sealed) -> the plan face is ABSENT-spoken
    and the treatment FAILS — never a fabricated pass."""
    out = run_treatment_through_ui(
        TREATMENTS["decoherence_repair"], console=idle_console,
        run_direct=False)
    assert out.verdict == "FAIL"
    assert out.reads["plan"]["status"] == "absent"
    assert "not ready" in out.spoken


def test_an_unbalanced_census_fails_the_treatment(treatment_env):
    """An open census (out != in) FAILS the treatment through the UI — Law 7
    is never dressed as a balanced account."""
    unbalanced = {"status": "ready", "balanced": False,
                  "counts": {"out": 2, "in": 1}, "plan_id": "PLAN-X"}
    out = run_treatment_through_ui(
        TREATMENTS["decoherence_repair"], console=treatment_env["console"],
        routes={"census": lambda: unbalanced})
    assert out.direct_pass is True
    assert out.verdict == "FAIL"
    assert "out == in" in out.spoken


def test_a_drifted_calibration_fails_the_treatment_through_the_ui(
        treatment_env, drifted_calibration):
    """The calibration face is a REAL drift (``[ABSENT]``): the treatment
    FAILS through the UI even though its direct run PASSES — a drift is never
    silently clamped, never dressed as a real calibration."""
    out = run_treatment_through_ui(
        TREATMENTS["decoherence_repair"], console=treatment_env["console"],
        routes={"calibration": lambda: drifted_calibration})
    assert out.direct_pass is True
    assert out.verdict == "FAIL"
    assert ABSENT in out.spoken
    assert out.reads["calibration"]["verdict"] == ABSENT


def test_the_green_calibration_does_not_fail_the_treatment(treatment_env):
    """The control for the drift falsifier: the UI's OWN green calibration
    face leaves the passing treatment PASS."""
    out = run_treatment_through_ui(
        TREATMENTS["decoherence_repair"], console=treatment_env["console"])
    assert out.verdict == "PASS"
    assert out.reads["calibration"]["verdict"] == CALIBRATED


# ---------------------------------------------------------------------------
# (g) the route is READ-ONLY
# ---------------------------------------------------------------------------
def test_the_ui_treatment_route_is_read_only(route_client):
    """An idle console (no treatment has run) -> the route derives FAIL from
    the idle read face — it NEVER runs a treatment to manufacture a pass."""
    status, body = route_client.get("/api/ui-treatment?treatment=decoherence_repair")
    assert status == 200
    assert body["verdict"] == "FAIL"
    assert body["guard"]["ok"] is True
    assert body["reads"]["plan"]["status"] == "absent"
    assert "not ready" in body["spoken"]


def test_read_treatment_verdict_matches_the_route_body(route_client):
    """The harness's read-only ``read_treatment_verdict`` and the route serve
    the same derived verdict (the route is the harness's read face)."""
    _, route_body = route_client.get(
        "/api/ui-treatment?treatment=decoherence_repair")
    console = route_client._httpd.state.registry.get("treatment-route")
    direct = read_treatment_verdict(console)
    assert route_body["verdict"] == direct["verdict"]
    assert route_body["provenance"] == direct["provenance"]
    assert route_body["guard"] == direct["guard"]


# ---------------------------------------------------------------------------
# (h) a missing datum is [ABSENT]-spoken
# ---------------------------------------------------------------------------
def test_a_missing_datum_is_absent_spoken_never_invented(treatment_env):
    """The rows with no lawful destination (rung 0 — the standby coast; a rung
    the atlas declares no structure for) are SKIPPED AND SPOKEN ``[ABSENT]``;
    they never enter the plan and never fly.  The census counts only the
    lawful steps."""
    out = run_treatment_through_ui(
        TREATMENTS["protect"], console=treatment_env["console"])
    record = out.record
    skipped = record["skipped"]
    assert skipped, "the protect mode's rung-0 / undeclared rows must be spoken"
    assert all("[ABSENT]" in row["reason"] for row in skipped)
    # no skipped rung entered the plan
    planned_rungs = {int(s["rung"]) for s in record["steps"]}
    for row in skipped:
        if isinstance(row["rung"], int):
            assert row["rung"] not in planned_rungs
    # the census accounts exactly the lawful steps (the ghosts never flew)
    assert record["census"]["counts_after"]["out"] == len(record["steps"])
    assert record["census"]["counts_after"]["out"] == record["census"]["counts_after"]["in"]


def test_a_row_without_an_after_coherence_is_absent_not_invented():
    """A treatment row that carries no after coherence is ``[ABSENT]`` — the
    harness never invents the after reading (verify_delta would then speak the
    UNMEASURED row, never compare a number to a ghost)."""
    from battery.treatment_harness import _row_after, _step_readings

    assert _row_after({"coherence_before": 0.5}) is None
    assert _row_after({"coherence_before": 0.5, "coherence_after": 0.8}) == 0.8
    assert _row_after({"coherence_before": 0.5, "c_restored": 0.95}) == 0.95
    result = {"rows": [{"rung": 5, "digit_before": 2, "coherence_before": 0.5}]}
    steps = [{"seq": 1, "rung": 5, "structure": "heart",
              "target_state": "heal_to_0.95"}]
    readings = _step_readings(result, steps)
    assert readings[1]["after"] is None
    assert readings[1]["heal_delta"] is None


# ---------------------------------------------------------------------------
# The registry
# ---------------------------------------------------------------------------
def test_the_registry_spans_the_five_treatment_modes():
    """The scaling registry names the treatment registry's five modes, each
    with a direct mission runner and its OWN declared grammar."""
    from phibed.nanobots import treatments as tx
    assert set(TREATMENTS) == set(tx.TREATMENT_KEYS)
    for key in MODES:
        spec = TREATMENTS[key]
        assert isinstance(spec, TreatmentSpec)
        assert spec.direct is not None
        assert spec.op == key
        assert spec.mode == tx.TREATMENTS[key]["mode"]
        assert spec.guard == tx.TREATMENTS[key]["guard"] == "C_crit"
    assert set(TREATMENT_FACES) == {"plan", "census", "delta", "calibration"}


def test_the_steps_lifter_never_invents_a_structure():
    """The steps lifter speaks an absent structure instead of inventing an
    address (a rung the atlas declares no structure for)."""
    spec = TREATMENTS["protect"]
    book = load_address_book()
    # a rung the atlas declares no structure for (rung 9)
    result = {"rows": [{"rung": 9, "digit_before": 5, "coherence_before": 0.5,
                        "coherence_after": 0.9}],
              "ok": True, "refused": False}
    steps, skipped = build_treatment_steps(spec, result, book)
    assert steps == []
    assert len(skipped) == 1
    assert "[ABSENT]" in skipped[0]["reason"]
