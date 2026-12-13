# -*- coding: utf-8 -*-
"""battery/treatment_harness.py — THE TREATMENT MODELING HARNESS (the plan's P5, §4.3).

THE SEAM (probed 2026-12-07).  The estate's treatment lane
(``phibed/nanobots/treatments.py``) computes the five treatment modes over a
person's DBW structures, driven by a diagnosis; the estate's plan ledger
(``phibed/plan_ledger.py``) seals the steps that command a treatment; the
roster (``phibed/nanoid/roster.py``) accounts for the nanoids that fly them
(``out == in``); and the measured delta (``phibed/verify_delta.py``) compares
the before/after readings against the plan.  The UI reads those receipts
(``ui/server.py``: the ``plan`` / ``census`` / ``delta`` faces) and INVENTS
NOTHING (the T13 rule: the UI reads the receipts, never re-derives).

This harness makes the seam explicit: it runs ONE treatment module through
the estate's OWN lanes — the mission (the treatment's steps) → the sealed
plan (the steps, content-addressed) → the dispatch (the roster) → the recall
(the census, ``out == in``) → the measured delta (verify_delta over the
treatment's before/after) — seals every receipt on the console's chain, and
derives the treatment's verdict from the UI's READ FACE ALONE.

THE DETAIL-BY-DETAIL CORRESPONDENCE (the plan's §4.3).  A treatment is
asserted across FOUR estate artefacts, each the other's witness:

  * the treatment's STEPS  — the mission's per-rung rows (rung, digit,
    healed digit, heal delta), lifted into the plan-step grammar;
  * the PLAN              — the sealed ``plan-of-record`` (the SAME steps,
    content-addressed, the roster's address gate crossed at birth);
  * the CENSUS            — the ``nanoid-census`` receipt (``out == in``:
    every planned step flew; every issued soul came home);
  * the MEASURED DELTA    — ``verify_delta`` over the treatment's OWN
    before/after readings against the plan's ``heal_to_C_TARGET``.

THE STRUCTURE GRANULARITY (declared, never silent).  The treatment's plan
carries ONE primary structure per rung — a PROXY for the rung (the atlas
address book declares multiple primary structures per rung, up to 16), while
the holographic regrowth render addresses all 42 anatomy structures.  The
measured delta therefore covers one structure per targeted rung; the
regrowth covers 42.  The session payload declares this as ``structure_naming``.

THE GUARD.  ``ReadPathGuard`` (the P4b guard, imported — never re-implemented)
records every UI read.  A read that raises or returns a non-dict is BROKEN;
a broken read FAILS the treatment (the harness never re-derives a verdict to
recover a pass).  ``derive_treatment_verdict`` receives ONLY the read faces.

THE VERDICT.  ``PASS`` iff the UI's plan face is ``ready``, the census face
is ``ready`` and balanced AND counting ``out == in == the plan's n_steps``
(every planned step flew and came home), the delta face is ``ready`` and
VERIFIED (the treatment moved the structures in the planned direction), and
the calibration face is ``[CALIBRATED]``.  A broken read path, an absent
plan, a census that does not balance against the plan's step count, an
unverified delta, or a drifted calibration (``[ABSENT]``) FAILS the
treatment through the UI — a refusal is sealed data, never a silent clamp.
A treatment whose work is a NO-OP on the seed person (``template_restore`` —
the DBW is already the template: 0/7 structures moved) honestly FAILs the
measured-motion bar.  The ``protect`` mode is PARTIAL, not a no-op: its
carrier is already held on two structures (femur/skin sit AT target, delta
0) while five move (5/7 VERIFIED, 2 UNVERIFIED).  Either way the treatment's
own ``ok`` is True, but the measurement does not verify body-wide motion, and
a claim of healing is verified by measurement, never asserted.  The floor is
the φ-ground φ⁻¹ = 0.6180339887498949 (``PHI_INV``), never zero; C_crit
0.563263 / C_TARGET 0.95 / γ 0.0118 are imported, never re-spelled.

THE FIVE TREATMENT MODES (the scaling registry).  ``TREATMENTS`` maps the
five modes of the treatment registry to their mission result; ``python -m
battery.treatment_harness --treatment <key>`` is the runner;
``/api/ui-treatment`` is the read face (the T13 rule: the route READS, it
never runs a treatment).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path

#: The campaign + UI trees (the battery package's own bootstrap adds the
#: battery directory; the harness adds the campaign + UI roots so the UI's
#: ``server`` module and the ``phibed`` package both resolve).
CAMPAIGN_DIR = Path(__file__).resolve().parents[1]
UI_DIR = CAMPAIGN_DIR / "ui"
for _p in (str(CAMPAIGN_DIR), str(UI_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from phibed import C_CRIT, C_TARGET, GAMMA, PHI_INV       # noqa: E402
from phibed.atlas.calibration import CALIBRATED            # noqa: E402

#: The exact constants (asserted; the module never binds a rounded copy — the
#: identity's rule: the floors never zero, never ``phi_constants.C_CRIT``).
assert PHI_INV == 0.6180339887498949
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert GAMMA == 0.0118

#: The UI read faces the harness reads (the UI's OWN report functions).
TREATMENT_FACES = ("plan", "census", "delta", "calibration")

#: The verdict codes (the harness's own; the treatment's ok/refused is its own).
PASS = "PASS"
FAIL = "FAIL"

#: The delta lane's aggregate lamp (imported from verify_delta's vocabulary —
#: the same bare state the UI's delta face serves, never re-spelled).
from phibed.verify_delta import V_VERIFIED                     # noqa: E402

#: The never-zero floor (the phi-ground, Law 171).
FLOOR = PHI_INV

#: The delta's structure granularity, DECLARED (never silent): the treatment's
#: plan carries ONE primary structure per rung — a proxy for the rung (the
#: atlas address book declares multiple primary structures per rung, up to 16),
#: while the holographic regrowth render addresses all 42 anatomy structures.
STRUCTURE_NAMING = ("one primary structure per rung (a proxy); the regrowth "
                    "render covers all 42")

#: The room face the treatment's maps carry when the CALLER declares none:
#: the harness's OWN declared room box (P5's default, byte-identical).  A
#: caller that hands the session a room READ BY ANOTHER LANE (the live
#: session's Stage-1 scan) must declare that provenance beside it — the
#: receipt says whose room it is, never a declared box it is not.
DECLARED_ROOM_SOURCE = "the treatment harness's declared room face"


# ---------------------------------------------------------------------------
# The treatment specs (the five modes; the scaling registry)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class TreatmentSpec:
    """One treatment module: its mission result + its declared grammar."""

    key: str
    title: str
    mode: str
    rungs: object
    guard: str
    law: str
    op: str
    direct: object                       # (person, diagnosis) -> the result dict


def _mission_result(person, diagnosis, key):
    """Run the diagnosis-driven mission and lift one mode's result.

    A refused mission (a refused diagnosis / a person with no DBW) is carried
    as a refused result — never an invented treatment (Law 171).
    """
    from phibed.nanobots.treatments import run_treatment_mission
    mission = run_treatment_mission(person, diagnosis)
    if mission.get("refused"):
        return {"treatment": key, "ok": False, "refused": True,
                "code": mission.get("refusal_code"),
                "reason": mission.get("refusal_reason"),
                "rows": [], "healed_digits": [], "heal_delta": 0.0,
                "floor": FLOOR}
    return mission["treatments"][key]


def _spec(key: str, title: str) -> TreatmentSpec:
    from phibed.nanobots import treatments as tx
    spec = tx.TREATMENTS[key]
    return TreatmentSpec(
        key=key, title=title, mode=spec["mode"], rungs=spec["rungs"],
        guard=spec["guard"], law=spec["law"], op=key,
        direct=lambda person, diagnosis, _k=key: _mission_result(
            person, diagnosis, _k))


#: The estate's five treatment modes (the treatment registry's own keys, in
#: the declared order; the grammar is IMPORTED from ``treatments.TREATMENTS``
#: — never re-declared).
TREATMENTS: dict[str, TreatmentSpec] = {}


def _build_registry() -> None:
    from phibed.nanobots import treatments as tx
    for key in tx.TREATMENT_KEYS:
        TREATMENTS[key] = _spec(key, f"the {tx.TREATMENTS[key]['description']}")


_build_registry()


# ---------------------------------------------------------------------------
# The treatment's steps (the mission's rows -> the plan-step grammar)
# ---------------------------------------------------------------------------
def default_person() -> dict:
    """The deterministic seed person (the treatment lane's OWN person)."""
    from phibed.register.dna_register import LiveEarModel
    from phibed.register.seed import build_seed_readout
    return build_seed_readout(live_ear=LiveEarModel())["person"]


def default_diagnosis() -> dict:
    """The harness's default diagnosis (the ICD-10-CM chapter I00 — a single
    targeted rung; the treatment registry's OWN resolver)."""
    from phibed.nanobots.treatments import resolve_diagnosis
    return resolve_diagnosis("icd10cm", "I00")


def _row_after(row: dict):
    """The treatment row's AFTER coherence (the mode's own field name).

    Every mode carries its before coherence; the after is ``coherence_after``
    (the splice/protect/restore rows) or ``c_restored`` (the re-cohere rows).
    A mode that carries neither is ``[ABSENT]`` — spoken, never invented.
    """
    for key in ("coherence_after", "c_restored"):
        value = row.get(key)
        if value is not None:
            return float(value)
    return None


def build_treatment_steps(spec: TreatmentSpec, result: dict, address_book):
    """Lift the treatment's rows into the plan-step grammar (the treatment's
    STEPS).  Returns ``(steps, skipped)``.

    A row is a step when it carries a lawful destination (a rung >= 1 — rung 0
    is the standby coast, not an address; the roster gate's own law) AND the
    atlas address book declares a structure at that rung AND the row carries
    its before digit/coherence.  EVERYTHING else is SKIPPED AND SPOKEN
    (``[ABSENT]`` — never an invented step, Law 171).

    THE RUNG PROXY: the atlas address book declares MULTIPLE primary
    structures per rung; the plan carries ONE (``structures[0]``) as the
    rung's proxy — the granularity difference from the regrowth render (all
    42 anatomy structures) is declared in ``STRUCTURE_NAMING``, never silent.
    """
    steps: list[dict] = []
    skipped: list[dict] = []
    for row in result.get("rows") or []:
        rung = row.get("rung")
        if not isinstance(rung, int) or rung < 1:
            skipped.append({
                "rung": rung, "structure": None,
                "reason": (f"rung {rung!r} is not a destination — rungs are "
                           f"integers >= 1 (rung 0 is the standby coast, not "
                           f"an address; the roster gate's own law) — the "
                           f"step is [ABSENT]-spoken, never planned")})
            continue
        entry = address_book.structures_at_rung(int(rung))
        structures = entry.get("structures") or []
        if not structures:
            skipped.append({
                "rung": int(rung), "structure": None,
                "reason": (f"the atlas address book declares no structure at "
                           f"rung {int(rung)} — the step is [ABSENT]-spoken, "
                           f"never an invented address (Law 171)")})
            continue
        # THE RUNG PROXY: the address book declares multiple primary
        # structures per rung; the plan carries the FIRST as the rung's proxy
        # (the granularity is declared in STRUCTURE_NAMING, never silent).
        structure = structures[0]
        digit = row.get("digit_before")
        before = row.get("coherence_before")
        if digit is None or before is None:
            skipped.append({
                "rung": int(rung), "structure": structure["name"],
                "reason": (f"the treatment row for rung {int(rung)} carries "
                           f"no before digit/coherence — the step is "
                           f"[ABSENT]-spoken, never invented (Law 171)")})
            continue
        steps.append({
            "seq": len(steps) + 1,
            "technique": spec.op,
            "rung": int(rung),
            "digit": int(digit),
            "structure": structure["name"],
            "target_state": f"heal_to_{C_TARGET}",
        })
    return steps, skipped


def _step_readings(result: dict, steps: list[dict]) -> dict:
    """The before/after coherence per plan step, read off the treatment's OWN
    rows (the rung is the correspondence key; the plan step's structure is the
    address book's declared structure at that rung).

    A step whose row carries no after coherence is ``[ABSENT]`` — the
    measured delta will speak it (verify_delta never compares a number to a
    ghost), never a fabricated after.
    """
    by_rung = {int(r["rung"]): r for r in (result.get("rows") or [])}
    readings: dict = {}
    for step in steps:
        row = by_rung.get(int(step["rung"])) or {}
        before = row.get("coherence_before")
        after = _row_after(row)
        readings[int(step["seq"])] = {
            "rung": int(step["rung"]),
            "structure": step["structure"],
            "before": (None if before is None else float(before)),
            "after": after,
            "heal_delta": (None if (before is None or after is None)
                           else float(after) - float(before)),
            "floor": FLOOR,
        }
    return readings


# ---------------------------------------------------------------------------
# The treatment session (the mission -> the plan -> the census -> the delta)
# ---------------------------------------------------------------------------
class _ChainSeal:
    """The recall lane's session duck: EXACTLY the ``_seal`` door the recall
    lane reads (the census + the recall receipts seal through the chain).  A
    seam adapter, not a mock — it appends to the console's REAL chain."""

    __slots__ = ("_chain",)

    def __init__(self, chain):
        self._chain = chain

    def _seal(self, report: dict) -> dict:
        return self._chain.append(report)


def _session_map(room: dict, structures: list, now: float):
    """A REAL joint SessionMap (the room + the body half; the estate's own
    constructor sweeps every reading through the Law-171 φ-floor)."""
    from phibed.session_map import SessionMap
    body = {"structures": structures,
            "n_structures": len(structures)}
    return SessionMap(room=room, body=body, roster=[], created_ts=now, tick=now)


def _seal_map(chain, sm, room_source: str = DECLARED_ROOM_SOURCE) -> dict:
    """Seal a ``session-map`` receipt (the estate's OWN report shape — the
    ``map_report`` / ``delta_report`` read face).

    ``room_source`` is the TRUTHFUL provenance of the room half the map
    carries: the default names this harness's declared room face (P5's own
    room); a caller that supplies a room read by another lane declares that
    lane beside it — the receipt never claims a room it does not carry.
    """
    return chain.append({
        "kind": "session-map", "provenance": "instrument",
        "model": {"version": "phibed-session-map-v1",
                  "calibration_id": "phi-bed-2026-11",
                  "physics": "classical", "label": "[DECLARED]",
                  "law": ("DoD Stage 1 (the joint room+body+roster map) + "
                          "Law 171 (the never-zero phi-ground floor; absent "
                          "is spoken)")},
        "session_map": sm.to_dict(),
        "room_source": room_source,
        "body_source": "the treatment's OWN before/after readings",
        "roster_source": "the treatment flight's roster",
    })


def run_treatment_session(spec: TreatmentSpec, *, console, person=None,
                          diagnosis=None, address_book=None, now=None,
                          room=None, room_source=None) -> dict:
    """Run ONE treatment module through the estate's OWN lanes and seal every
    receipt on the console's chain.

    The pipeline (each stage the estate's own, imported — never reimplemented):

      1. the MISSION   — ``treatments.run_treatment_mission`` (the treatment's
         steps: the per-rung rows);
      2. the STEPS     — the rows lifted into the plan-step grammar (the
         unlawful/absent rows are SKIPPED AND SPOKEN, ``[ABSENT]``);
      3. the PLAN      — ``plan_ledger.PlanOfRecord`` (content-addressed,
         the roster's address gate crossed at birth) + the sealed
         ``plan-of-record`` receipt + the registry record;
      4. the DISPATCH  — ``plan_ledger.run_plan_dispatch`` (the real roster
         + air lane; a ``plan-dispatch`` receipt per step);
      5. the RECALL    — ``recall.recall`` (the census close: ``out == in``;
         the measured delta rides as the recall's ``measurement``);
      6. the MAPS      — the treatment's OWN before/after readings sealed as
         two ``session-map`` receipts (the UI's delta face reads them).

    ``room`` / ``room_source`` are the maps' ROOM half and its truthful
    provenance: with neither, the maps carry this harness's declared room
    box (``DECLARED_ROOM_SOURCE``); a caller that passes a room READ BY
    ANOTHER LANE (the live session's Stage-1 scan) passes that lane's own
    ``room_source`` beside it, so the receipt names the room it actually
    carries — never a declared box it does not.

    Returns the session record (the steps + the plan + the census + the
    measured delta + the receipts' provenance).  Every refusal is DATA,
    spoken — never a fabricated step, census, or delta (Law 171).
    """
    from phibed.atlas.address_book import load_address_book
    from phibed.plan_ledger import PlanOfRecord, run_plan_dispatch
    from phibed.recall import recall

    person = person if person is not None else default_person()
    diagnosis = diagnosis if diagnosis is not None else default_diagnosis()
    book = address_book if address_book is not None else load_address_book()
    now = float(time.time() if now is None else now)
    room = room if room is not None else {"boundaries": [[0.0, 0.0],
                                                       [100.0, 100.0]]}
    room_source = room_source or DECLARED_ROOM_SOURCE

    result = spec.direct(person, diagnosis)
    steps, skipped = build_treatment_steps(spec, result, book)
    readings = _step_readings(result, steps)

    cli = console.cli()
    if cli is None:
        return {"treatment": spec.key, "ok": False, "refused": True,
                "reason": f"the console is unavailable: {console.error}",
                "steps": steps, "skipped": skipped, "floor": FLOOR}
    chain = cli.chain
    spoken: list[str] = []

    # the treatment's OWN before/after readings, lifted per plan step
    before_structs = [{"name": r["structure"], "rung_coherence": r["before"]}
                      for r in readings.values()]
    after_structs = [{"name": r["structure"], "rung_coherence": r["after"]}
                     for r in readings.values()]
    before_sm = _session_map(room, before_structs, now)
    after_sm = _session_map(room, after_structs, now)
    # the plan binds to the BEFORE map: the bed's Stage-1 map is STORED (the
    # seal wall resolves the plan's map_ref against the store — the estate's
    # own ``seal_plan`` path, never a manual seal)
    try:
        from phibed.session_map import default_store_path
        before_sm.save(default_store_path(now))
    except OSError as exc:                       # noqa: BLE001 - spoken
        spoken.append(f"the treatment's before-map could not be stored "
                      f"({exc}) — the plan's map binding is spoken, never "
                      f"silently dropped (Law 171)")

    # -- the PLAN (the steps, content-addressed; the seal wall) --------------
    plan = {"plan_id": None, "map_ref": before_sm.sha256, "steps": [],
            "n_steps": 0}
    plan_receipt = None
    dispatch = None
    account = None
    if not steps:
        spoken.append(
            "the treatment names no lawful step (every row is [ABSENT]-"
            "spoken above) — a plan of no steps is no plan; the census and "
            "the delta are ABSENT-spoken, never fabricated (Law 171)")
    else:
        try:
            por = PlanOfRecord(steps=steps, map_ref=before_sm.sha256)
        except Exception as exc:                     # noqa: BLE001 - data
            spoken.append(f"the plan is REFUSED ({exc}) — the treatment's "
                          f"steps are unlawful; nothing flew (Law 171)")
        else:
            plan = {"plan_id": por.plan_id, "map_ref": por.map_ref,
                    "steps": [dict(s) for s in por.steps],
                    "n_steps": len(por.steps)}
            # THE SEAL WALL (the CLI's own): the record re-crosses the roster
            # address gate, the map_ref resolves against the stored maps, the
            # ``plan-of-record`` receipt seals, the registry records it.
            sealed = cli.seal_plan(por)
            if sealed.get("ok") is False:
                spoken.append(f"the plan seal REFUSED ({sealed.get('code')}: "
                              f"{sealed.get('note')}) — nothing flew; the "
                              f"refusal is sealed data (Law 171)")
            else:
                plan_receipt = sealed
                # -- the DISPATCH (the real roster + air lane) --------------
                try:
                    dispatch = run_plan_dispatch(
                        por, chain=chain, live_map=before_sm, offline=True)
                except Exception as exc:             # noqa: BLE001 - data
                    spoken.append(f"the dispatch was INTERRUPTED ({exc}) — the "
                                  f"census stays OPEN, spoken (Law 171)")
                    dispatch = None
                # -- the RECALL (the census close + the measured delta) -----
                if dispatch is not None:
                    store = (dispatch.get("roster_summary") or {}).get("store")
                    plan_dict = {s["structure"]: {
                        "target_state": s["target_state"], "rung": s["rung"]}
                        for s in steps}
                    before_map = {r["structure"]: r["before"]
                                  for r in readings.values()}
                    after_map = {r["structure"]: r["after"]
                                 for r in readings.values()}
                    try:
                        account = recall(
                            store, session=_ChainSeal(chain),
                            before_map=before_map, after_map=after_map,
                            plan=plan_dict, now=now)
                    except Exception as exc:         # noqa: BLE001 - data
                        spoken.append(f"the recall refused as data ({exc}) — "
                                      f"the census account stays OPEN, spoken")
                        account = None

    # -- the MAPS (the treatment's OWN before/after, sealed for the UI) ----
    map_receipts = [_seal_map(chain, before_sm, room_source),
                    _seal_map(chain, after_sm, room_source)]

    census = None
    if account is not None:
        census = {"balanced": account.get("balanced"),
                  "counts_after": account.get("counts_after"),
                  "measurement_verdict": (account.get("measurement") or {}).get(
                      "verdict"),
                  "census_receipt": account.get("census_receipt")}
    measured = (account or {}).get("measurement")

    return {
        "treatment": spec.key,
        "ok": bool(result.get("ok")),
        "refused": bool(result.get("refused")),
        "result": result,
        "diagnosis": {"source": diagnosis.get("source"),
                      "key": diagnosis.get("key"),
                      "rungs": list(diagnosis.get("rungs") or [])},
        "steps": steps,
        "skipped": skipped,
        "readings": readings,
        "plan": plan,
        "plan_receipt": ({"seq": plan_receipt["seq"],
                          "hash": plan_receipt["hash"]}
                         if plan_receipt is not None else None),
        "dispatch": dispatch,
        "account": account,
        "census": census,
        "delta": measured,
        "before_map": before_sm.to_dict(),
        "after_map": after_sm.to_dict(),
        "map_receipts": [{"seq": r["seq"], "hash": r["hash"]}
                         for r in map_receipts],
        "room_source": room_source,
        "spoken": spoken,
        "structure_naming": STRUCTURE_NAMING,
        "floor": FLOOR,
    }


# ---------------------------------------------------------------------------
# The UI read face (the treatment faces; the UI's OWN report functions)
# ---------------------------------------------------------------------------
def treatment_routes(console) -> dict:
    """The UI's OWN report functions, bound to a console (the read face)."""
    import server as srv                            # noqa: PLC0415 - lazy lane
    return {
        "plan": lambda: srv.plan_report(console),
        "census": lambda: srv.census_report(console),
        "delta": lambda: srv.delta_report(console),
        "calibration": srv.calibration_report_route,
    }


# ---------------------------------------------------------------------------
# The verdict (derived from the read faces ALONE — the T13 rule)
# ---------------------------------------------------------------------------
def derive_treatment_verdict(faces: dict, guard) -> tuple[str, list, str]:
    """Derive a treatment's verdict from the UI's read faces ALONE.

    The function receives the faces + the guard — NEVER the treatment's
    direct result — so it cannot re-derive.  The verdict:
      * a BROKEN read path (a raised/non-dict read) -> FAIL (spoken);
      * the plan face not ``ready`` -> FAIL (an absent plan is ABSENT-spoken,
        never a fabricated pass);
      * the census face not ``ready``, not balanced, or not counting
        ``out == in == the plan's n_steps`` -> FAIL (every planned step flew
        and came home; Law 7);
      * the delta face not ``ready`` or not VERIFIED -> FAIL (the treatment
        must move the structures in the planned direction; no motion is
        UNVERIFIED, spoken — never dressed as progress);
      * the calibration face not ``[CALIBRATED]`` -> FAIL (a drift FAILS the
        treatment through the UI, never a silent clamp);
      * otherwise -> PASS.
    """
    provenance = [c["face"] for c in guard.calls]
    if not guard.ok:
        return (FAIL, provenance,
                "the UI read path is BROKEN "
                f"({guard.broken_reason()}) — the treatment FAILS through "
                "the UI; a broken read path is never re-derived (Law 171)")

    plan = faces.get("plan")
    if not isinstance(plan, dict) or plan.get("status") != "ready":
        status = (plan or {}).get("status") if isinstance(plan, dict) else None
        return (FAIL, provenance,
                f"the UI's plan face is {status!r} (not ready) — the "
                "treatment's plan is ABSENT-spoken, never a fabricated pass "
                "(Law 171)")

    census = faces.get("census")
    if (not isinstance(census, dict) or census.get("status") != "ready"
            or census.get("balanced") is not True):
        status = (census or {}).get("status") if isinstance(census, dict) else None
        balanced = (census or {}).get("balanced") if isinstance(census, dict) else None
        return (FAIL, provenance,
                f"the UI's census face is {status!r} (balanced={balanced!r}) "
                "— the swarm does not balance (out == in is Law 7); an open "
                "account FAILS the treatment through the UI, spoken")

    counts = census.get("counts") or {}
    n_steps = plan.get("n_steps")
    if counts.get("out") != counts.get("in") or counts.get("out") != n_steps:
        return (FAIL, provenance,
                f"the UI's census face counts out={counts.get('out')} "
                f"in={counts.get('in')} against the plan's n_steps={n_steps!r} "
                "— the census must balance out == in == the plan's step count "
                "(every planned step flew and came home, Law 7); a census "
                "that does not match the plan FAILS the treatment via the UI")

    delta = faces.get("delta")
    if (not isinstance(delta, dict) or delta.get("status") != "ready"
            or delta.get("verdict") != V_VERIFIED):
        status = (delta or {}).get("status") if isinstance(delta, dict) else None
        verdict = (delta or {}).get("verdict") if isinstance(delta, dict) else None
        return (FAIL, provenance,
                f"the UI's delta face is {status!r} (verdict={verdict!r}, "
                f"not {V_VERIFIED!r}) — the treatment did not measure motion "
                "in the planned direction; UNVERIFIED is spoken, never "
                "dressed as progress (Law 171)")

    cal = faces.get("calibration")
    if not isinstance(cal, dict) or cal.get("refused") or cal.get("verdict") != CALIBRATED:
        verdict = (cal or {}).get("verdict") if isinstance(cal, dict) else None
        return (FAIL, provenance,
                f"the UI's calibration face is {verdict!r} (not "
                f"{CALIBRATED!r}) — a drifted calibration FAILS the treatment "
                "through the UI, never a silent clamp (Law 171)")

    return (PASS, provenance,
            f"the UI readback is PASS (the plan {plan.get('plan_id')!r} "
            f"carries {plan.get('n_steps')} step(s); the census balances "
            f"out={counts.get('out')} in={counts.get('in')} (Law 7); the "
            f"measured delta is {V_VERIFIED}; the calibration is "
            f"{CALIBRATED}); the verdict is computed from the UI's read face")


# ---------------------------------------------------------------------------
# The harness
# ---------------------------------------------------------------------------
@dataclass
class TreatmentVerdict:
    """The harness's verdict: the treatment's verdict from the UI's read face."""

    treatment: str
    verdict: str
    direct_pass: bool | None
    match: bool | None
    provenance: list
    guard_ok: bool
    spoken: str
    reads: dict
    record: dict | None = None

    def as_dict(self) -> dict:
        return {"treatment": self.treatment, "verdict": self.verdict,
                "direct_pass": self.direct_pass, "match": self.match,
                "provenance": self.provenance, "guard_ok": self.guard_ok,
                "spoken": self.spoken,
                "reads": {k: _face_status(v) for k, v in self.reads.items()}}


def _face_status(face) -> dict:
    """The face's OWN status fields (the harness's provenance record)."""
    if not isinstance(face, dict):
        return {"status": None}
    out = {"status": face.get("status")}
    for key in ("verdict", "pass", "balanced", "source", "error", "spoken",
                "plan_id", "n_steps"):
        if face.get(key) is not None:
            out[key] = face.get(key)
    return out


def run_treatment_through_ui(spec: TreatmentSpec, *, console, direct: dict | None = None,
                             run_direct: bool = True,
                             faces: tuple = TREATMENT_FACES,
                             routes: dict | None = None, person=None,
                             diagnosis=None, address_book=None,
                             now=None) -> TreatmentVerdict:
    """Run one treatment module and derive its verdict from the UI's read face.

    The treatment runs ONCE (its own mission → the estate's plan/census/delta
    lanes; or a precomputed session record).  The verdict is then derived from
    the UI's read faces ALONE (the plan + the census + the delta + the
    calibration) — the T13 rule: the UI reads, never re-derives.  The guard
    fails the treatment when a read is broken.
    """
    from battery.ui_harness import UIReadFace

    direct_pass: bool | None = None
    record: dict | None = None
    if direct is not None:
        record = direct
        direct_pass = bool((direct or {}).get("ok"))
    elif run_direct and spec.direct is not None:
        record = run_treatment_session(
            spec, console=console, person=person, diagnosis=diagnosis,
            address_book=address_book, now=now)
        direct_pass = bool((record.get("result") or {}).get("ok"))

    base_routes = treatment_routes(console)
    if routes:
        base_routes.update(routes)
    face = UIReadFace(console, routes=base_routes, faces=faces)
    reads = face.read()
    verdict, provenance, spoken = derive_treatment_verdict(reads, face.guard)
    ui_pass = verdict == PASS
    match = None if direct_pass is None else (ui_pass == direct_pass)
    return TreatmentVerdict(treatment=spec.key, verdict=verdict,
                            direct_pass=direct_pass, match=match,
                            provenance=provenance, guard_ok=face.guard.ok,
                            spoken=spoken, reads=reads, record=record)


def read_treatment_verdict(console, faces: tuple = TREATMENT_FACES) -> dict:
    """The READ-ONLY harness face: read the UI's faces and derive the verdict.

    This is the ``/api/ui-treatment`` route's body — it NEVER runs a treatment
    (the T13 rule: the UI reads, never re-derives).  It reads the console's
    plan + census + delta + the rendered calibration, and derives the verdict
    from them.
    """
    from battery.ui_harness import UIReadFace
    routes = treatment_routes(console)
    face = UIReadFace(console, routes=routes, faces=faces)
    reads = face.read()
    verdict, provenance, spoken = derive_treatment_verdict(reads, face.guard)
    return {"status": "ready", "verdict": verdict, "spoken": spoken,
            "provenance": provenance, "guard": {
                "ok": face.guard.ok, "broken": face.guard.broken,
                "calls": face.guard.calls},
            "reads": {k: _face_status(v) for k, v in reads.items()}}


# ---------------------------------------------------------------------------
# The runner
# ---------------------------------------------------------------------------
def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(
        description="run a treatment module through the UI modeling harness")
    parser.add_argument("--treatment", required=True,
                        help=f"one of: {', '.join(sorted(TREATMENTS))}")
    parser.add_argument("--no-direct", action="store_true",
                        help="do not run the treatment's mission (read the "
                             "UI's last run only)")
    args = parser.parse_args(argv)

    spec = TREATMENTS.get(args.treatment)
    if spec is None:
        parser.error(f"unknown treatment {args.treatment!r}; known: "
                     f"{', '.join(sorted(TREATMENTS))}")

    from terminal_bridge import ConsoleRegistry  # noqa: PLC0415
    import tempfile
    tmp = Path(tempfile.mkdtemp(prefix=f"ui-treatment-{spec.key}-"))
    # THE LANES WRITE ONLY TEMP (the same P6 isolation the live harness
    # applies): a proving run never writes into the campaign's live
    # ``datasets/`` stores — the session-map store, the roster store, the
    # plan ledger, the baseline registry and the field carry are all
    # re-pointed at this run's OWN temp dir.
    stores = tmp / "stores"
    os.environ["PHIBED_SESSION_MAP_DIR"] = str(stores / "session_map")
    os.environ["PHIBED_NANOID_ROSTER_DIR"] = str(stores / "roster")
    os.environ["PHIBED_BASELINE_STORE"] = str(stores / "baselines.json")
    os.environ["PHIBED_FIELD_STATE"] = str(stores / "field_state.json")
    os.environ["PHIBED_PLAN_LEDGER_DIR"] = str(stores / "plan_ledger")
    registry = ConsoleRegistry()
    console = registry.get(f"ui-treatment-{spec.key}",
                           chain_path=tmp / "chain.jsonl",
                           chain_dir=tmp / "sessions")

    out = run_treatment_through_ui(spec, console=console,
                                   run_direct=not args.no_direct)
    print(json.dumps(out.as_dict(), indent=2, ensure_ascii=False, default=str))
    return 0 if out.verdict == PASS else 1


if __name__ == "__main__":                           # pragma: no cover
    raise SystemExit(main())
