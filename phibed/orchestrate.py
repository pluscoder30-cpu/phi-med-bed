# phibed/orchestrate.py
# -*- coding: utf-8 -*-
"""phibed/orchestrate.py — THE SEVEN STAGES, ONE COMMAND (T22; LC-14/15;
DoD Stages 1-7), under Conscious Field Resonance constraints.

LC-14: no single end-to-end session command existed — the stages ran as
separate commands. LC-15: the session-proof bundle (one receipt covering
all seven stages) was absent. THIS module is the ordered composition of
the built machine's REAL faces; it invents no lane and re-shapes no row.

THE STAGE→FACE MAP (each stage calls the REAL face, file:line as banked)
-----------------------------------------------------------------------
| # | Stage        | The REAL face (the estate's own code)                  |
|---|--------------|--------------------------------------------------------|
| 1 | MAP (scan)   | ``PhibedCLI._map`` (phibed/cli.py:995) — the room feed |
|   |              | certify face (``_certified_series_or_refusal``), the   |
|   |              | body face (``_map_body_block`` cli.py:1249; the        |
|   |              | DECLARED fixture body override lands at this seam),    |
|   |              | the ONE construction seam ``_assemble_session_map``    |
|   |              | (cli.py:1181), the store (``session_map.               |
|   |              | default_store_path``/``SessionMap.save``,              |
|   |              | session_map.py:162/375) and the ``session-map``        |
|   |              | receipt (cli.py:1153). The T09 freshness wall applies. |
| 2 | DIAGNOSIS    | the one-scan verdict face ``PhibedCLI._one_scan_face`` |
|   |              | (cli.py:4969) + ``_fold_evidence`` (cli.py:4936); the  |
|   |              | sealed one-scan law stays IMPORT-ONLY (``diagnoses/    |
|   |              | readout.py:542`` ``structure_verdict`` + ``regen/      |
|   |              | coherence.py``) — session-full EXTENDS the face (rows  |
|   |              | assembled from the session's OWN map), never re-shapes |
|   |              | a row; the conventional cross-examination reuses       |
|   |              | ``agreement.check_finding`` (agreement.py:536, LC-12). |
| 3 | PLAN         | ``PlanOfRecord`` (plan_ledger.py:378) sealed through   |
|   |              | ``PhibedCLI.seal_plan`` (cli.py:2493; the registry     |
|   |              | plan_ledger.py:497). Verify-before-consume: the sealed |
|   |              | receipt carries seq/hash; the map_ref resolves against |
|   |              | the maps the bed HOLDS. ψ=0.0 declared default.        |
| 4 | APPLICATION  | the wall + bridge ``PhibedCLI.dispatch_plan``          |
|   |              | (cli.py:2591) — THE DISPATCH GATE ORDER preserved:     |
|   |              | (1) step-lawfulness pre-flight ``revalidate``,         |
|   |              | (2) missing-plan, (3) map-present, (4) the T04 stale   |
|   |              | wall (``Watchdog.assert_live_for_dispatch``,           |
|   |              | session_map.py:601), (5) drift-is-data, (6) the bridge |
|   |              | ``run_plan_dispatch`` (plan_ledger.py:693): per step   |
|   |              | the nanoid ISSUED (``roster.issue``, nanoid/roster.py: |
|   |              | 308) → the air ``send_instruction`` (nanoid/air.py:    |
|   |              | 194) → IN_FLIGHT → a ``plan-dispatch`` receipt;        |
|   |              | census-per-flight (one census per flight — the close   |
|   |              | is the recall's). Then the heal: the Law-206 carried   |
|   |              | heal (``PhibedCLI._heal``, cli.py:3224) + the overseer |
|   |              | watch (``PhibedCLI._regen`` ``--watch``, cli.py:1308;  |
|   |              | ``regen/monitor.py:176`` ``regimen``; D5 beat docs via |
|   |              | ``_next_seq`` cli.py:4263 / ``_emit_docs`` cli.py:     |
|   |              | 4281). Then the close-out: ``phibed.recall.recall``    |
|   |              | (recall.py:173) with the measured delta attached,      |
|   |              | every ``recall()`` PAIRED with ``roster.save(store)``  |
|   |              | (the mirrored-walk re-file, the safety lane's own      |
|   |              | grammar safety.py:555-589).                            |
| 5 | VERIFICATION | ``verify_delta.verify`` / ``verify_from_sessions``     |
|   |              | (verify_delta.py:318/447) over the session's before/   |
|   |              | after scans — the five-lamp vocabulary INTACT (T10/    |
|   |              | T13 — never narrowed); the delta is measured in C_eff  |
|   |              | (the plan §A.2's own words), never asserted.           |
| 6 | DISPLAY      | the display faces the UI session view reads: the map   |
|   |              | view = the sealed ``session-map`` receipt, the delta   |
|   |              | view = ``_say_delta_report``'s face (cli.py:5786 — the |
|   |              | two freshest stored scans), the census view = the      |
|   |              | census receipts; ``atlas/display.py`` (SCHEMA :86)     |
|   |              | carries the work-not-mechanism rule — references only, |
|   |              | the mechanism never rendered.                          |
| 7 | SAFETY       | ``phibed/safety.Governor`` (safety.py:431): the birth  |
|   |              | snapshot (``SubjectSnapshot``, safety.py:265), the     |
|   |              | beat seam wired in ``Session.advance`` (session.py:    |
|   |              | 293-300 via ``attach_governor`` session.py:334 — the   |
|   |              | REAL drive loop; the rebuild's governor=None reset,    |
|   |              | session.py:597; the MODEL NOTE preserved: the C_CRIT   |
|   |              | beat never fires under the pinned saturating law —     |
|   |              | the LIVE trigger is the stricter policy floor). At the |
|   |              | close the governor's ``stop_self`` (safety.py:523)     |
|   |              | restores the subject AS FOUND and seals the WHY        |
|   |              | receipt; census imbalance or digest mismatch →         |
|   |              | ``complete: False``, spoken (the refusal-withheld-     |
|   |              | completion precedent). The tagged-surfaces docstring   |
|   |              | (safety.py:91-116) stays canonical: session-full's     |
|   |              | tag-in is recorded THERE (this session tags the lane   |
|   |              | in through ``attach_governor`` — the session hook's    |
|   |              | own surface, never a second map).                      |

NARRATION (T18b): ``voice/speaker.narrate_beat`` (speaker.py:200) wires
the session's beats — default OFF (the gate at speaker.py:211,
``PHIBED_VOICE_NARRATE=1``), the singing is the SECOND explicit gate
(``PHIBED_VOICE_SPEAK``), and the SING POLICY holds: refusals speak, not
sing (speaker.py:188/226). The narration rides the bundle ADDITIVELY
(the ``narration`` key) only when the gate is on.

D-DOCS (LC-05 grammar REUSED, never reinvented): the D9 session record
(``reports.session.build_session_document``) + the D7 completion record
(``regen/cassette.build_completion_document``, cassette.py:105) emitted
through ``_next_seq`` / ``_emit_docs`` / ``_check_seq`` (cli.py:4263/
4281/4268) with ``document_sha256`` — ONE ``session-full-documents``
receipt carries them; a stale seq refuses ``R2_DOCUMENT_SEQ_STALE_REFUSED``
(the dedicated probe test lives in this task's suite).

DEATH VERDICTS (the plan_ledger lane's death-verdict face): a flight that
ends in death — ``PlanDispatchInterrupted`` (plan_ledger.py:181) —
surfaces its EXTRAS in the bundle/application verbatim and SPOKEN:
``flown``, the partial ``dispatched`` deed rows, ``pointer_rows``, the
``air_mode``, and the named ``cause`` (exactly the conversion
``dispatch_plan`` already returns as data, cli.py:2717-2734).

THE T16 PROFILE ADOPTION OWNERS (pinned by task ID — declarations, the
routes exist either way; session-full rewires no transport):
  BUILD → ``phibed.meldoids.compiler`` (BuildCompiler.compile, T16);
  DRIVE → ``phibed.session`` (the drive rows; the consumer IS the
          session — the T12 session hook is its tag);
  EAR   → ``phibed.nanobots.telemetry`` (the uplink readouts, T16);
  LEARN → ``phibed.internal.cellular`` (the C20 teacher frames, T16);
  FORM  → ``phibed.regen.foundry.publish_cast`` (the not-cast-until-
          echoed gate AT THE LANE, T17).

THE GAP-DECLARED DISCIPLINE (the NOT-DONE clause honored in CODE, not
prose): any stage unable to run writes its gap into the bundle VERBATIM —
``{"gap_declared": True, "reason": ..., "refusal_code": ...}`` — never
hidden, never a fabricated artifact. Downstream stages that cannot run
because an upstream stage declared a gap inherit it (the reason names the
upstream stage and its code). The session-proof receipt STILL SEALS: the
record proves what ran and what could not, and the gap ledger
(``bundle["gaps"]``) names every broken stage in writing. The seal is a
WRAPPED spine: an unexpected crash in ANY stage (1-7 or the D-docs) or in
the bundle's own hashing writes the gap (the exception named, verbatim)
and the proof STILL SEALS — a degraded record is the record; a crash
without the record is the one state the NOT-DONE clause forbids. Stage
7's gap face still ATTEMPTS the governor's stop best-effort (the
leave-as-found guarantee survives the crash); if the governor itself is
the raiser, the gap speaks that the restore could not be attempted.

THE STAGE HASHES' STANDING: ``stage_hashes`` are RUN-INTEGRITY pins, not
replay pins — the clock fields (the map's staleness stamp, the watch
beats, the session's logical t) make each artifact run-unique, so the
hashes pin THIS run's record, never a byte-reproducible replay.

THE FIXTURE FACES (the plan's indicative paths, adapted — disclosed):
  * the plan's ``ui/examples/occupied_1p.json`` does not exist in this
    tree — the REAL room fixture is a ``phibed-csi-v1`` JSON (the
    ``test_session_map._write_v1_fixture`` convention); the tests write
    one per test;
  * the plan's ``examples/fixtures/subject_standard.json`` is declared at
    the plan doc §C location ``docs/fixtures/subject_standard.json``
    (generated from the atlas as the tree stands; the plan sketched 32
    structures, the book now declares 43 — disclosed in the file);
  * ``--module rhythm`` names the atlas's REAL tissue class ``rhythmic``
    (address_book.py:125-127, the heart rhythm's lane); session-full
    accepts the tissue class verbatim;
  * the plan's ``PHIBED_DISABLE_WIFI`` env does not exist in this estate
    — the REAL ear-absence face is the map lane's own room-truth refusal
    (no ``--room-source`` + no registered baseline →
    ``R2_MAP_ROOM_ABSENT_REFUSED``, cli.py:1054); the gap test uses THAT
    kill-switch;
  * the subject is the DECLARED fixture subject: ``seed.generate(``
    ``make_seed(signature))`` — deterministic, no wall clock, no network;
    its DBW digits are the plan's digits (one source).

Honesty: verdict codes only; every refusal sealed ``R2_*``; a stage that
cannot run writes its gap verbatim. The floors are φ⁻¹ = 0.6180339887 /
φ⁻³ = 0.2360679775 (never zero, Law 171); the hold floor is
C_crit = 0.563263 (Law 183, ``phibed.C_CRIT`` — never
``phi_constants.C_CRIT``); the ladder is 528·φⁿ (invariant
40134.946166 Hz); γ = 0.0118, C_TARGET = 0.95 (Law 206).
"""
from __future__ import annotations

import hashlib
import time
from pathlib import Path

from phibed import C_CRIT, C_TARGET, PHI_INV

__all__ = ["run_session_full", "FIXTURE_SUBJECT_SIGNATURE",
           "FIXTURE_SUBJECT_PATH", "SESSION_FULL_LAW"]

#: The DECLARED fixture subject's seed signature (the test_carrier
#: convention: deterministic, no wall clock, no network — the session's
#: DBW digits are the plan's digits, one source).
FIXTURE_SUBJECT_SIGNATURE = {"chapter": 3, "lane": "ch3", "frame": 123456,
                             "coherence": 0.75}

#: The DECLARED fixture body (the plan doc §C location; the plan's
#: ``examples/fixtures/`` path does not exist in this tree — disclosed).
FIXTURE_SUBJECT_PATH = (Path(__file__).resolve().parents[1] / "docs"
                        / "fixtures" / "subject_standard.json")

#: The seven stage keys, in DoD order (the bundle's minimum shape).
STAGE_KEYS = ("map", "diagnosis", "plan", "application", "verification",
              "display_ref", "safety")

#: The declared op legality (woven from ``atlas/rehearse.OP_LEGALITY`` at
#: call time — never re-declared here).
_OP_PREFERENCE = ("internal-heal", "external-heal")

#: The session-proof receipt's law (LC-14/15 + the stage faces).
SESSION_FULL_LAW = (
    "LC-14 (one end-to-end session command) + LC-15 (the session-proof "
    "bundle: one receipt covering all seven stages, every stage artifact "
    "hashed) + DoD Stages 1-7 + the NOT-DONE clause honored in code (a "
    "stage that cannot run writes its gap, verbatim) + Law 171 (the "
    "never-zero phi-ground floor; absent is spoken) + Law 183 (the hold "
    "floor C_crit = 0.563263, never phi_constants.C_CRIT) + Law 195/206 "
    "(the carried coherence, gamma = 0.0118, C_target = 0.95) + Law 7 "
    "(served + owed == granted — the census balances at the close)")


# -- the small honest helpers -------------------------------------------------
def _stage_sha(artifact: dict) -> str:
    """The house hash discipline over ONE stage artifact's canonical body
    (``session_map.canonical_json`` — sorted keys + tight separators)."""
    from phibed.session_map import canonical_json
    return hashlib.sha256(
        canonical_json(artifact).encode("utf-8")).hexdigest()


def _gap(stage: str, reason: str, code=None, receipt=None,
         extra: dict | None = None) -> dict:
    """The gap artifact: the NOT-DONE clause as data — the stage could not
    run, the reason and the refusal code (if any) spoken, in writing."""
    out = {"stage": stage, "gap_declared": True, "reason": str(reason),
           "refusal_code": code, "receipt": receipt}
    if extra:
        out.update(extra)
    return out


def _artifact(stage: str, body: dict) -> dict:
    """A ran-stage artifact: the stage's own body + its identity."""
    out = {"stage": stage, "gap_declared": False}
    out.update(body)
    return out


def _declared_subject() -> dict:
    """The DECLARED fixture subject (deterministic; the plan's digits)."""
    from phibed.register.seed import generate, make_seed
    return generate(make_seed(FIXTURE_SUBJECT_SIGNATURE))


def _digit_at(subject: dict, rung) -> int | None:
    """The subject's DBW digit at a rung (1..9, no zero — Law 171); a
    rung outside the DBW (or absent) is None — the plan skips it, spoken."""
    if not isinstance(rung, int) or not (0 <= rung < len(subject["dbw"])):
        return None
    return int(subject["dbw"][rung]["digit"])


def _technique_for(tissue_class) -> str | None:
    """The declared op legal on the tissue class (woven from
    ``atlas.rehearse.OP_LEGALITY`` — the house legality table, never a
    second one). None = no declared op reaches this tissue (skipped,
    spoken)."""
    from phibed.atlas.rehearse import OP_LEGALITY
    if not tissue_class:
        return None
    for op in _OP_PREFERENCE:
        if tissue_class in OP_LEGALITY.get(op, frozenset()):
            return op
    return None


def _scan_structures_and_readouts(sm):
    """The diagnosis scan's INPUT faces over the session's OWN map: the
    structures (name + primary_rung + tissue_class) with their Law-190
    matches, and the ICD readouts for the matched codes (the SAME
    assembly ``_cure_one_scan`` runs over the atlas — here over the
    session map, DoD Stage 2: the findings are read from the body map)."""
    from phibed.diagnoses import links
    from phibed.diagnoses import readout as RO
    structures = []
    codes: dict = {}
    for row in (sm.body.get("structures") or []):
        if not isinstance(row, dict) or not row.get("name"):
            continue
        m = links.match_diagnosis(row["name"])
        for c in m:
            codes.setdefault(c["code"], c)
        structures.append({"name": row["name"],
                           "primary_rung": row.get("primary_rung"),
                           "tissue_class": row.get("tissue_class"),
                           "match": m})
    readouts = [RO.diagnosis_readout(c) for c in sorted(codes)]
    return structures, readouts


def _scan_body(rows: list, *, face: str) -> dict:
    """The scan's body half: the one-scan rows' C_eff in the map's
    reading slot (the delta is measured in C_eff, the plan §A.2's own
    words) — the rows' verdict/channel/fold faces ride along verbatim."""
    structures = []
    for r in rows:
        structures.append({
            "name": r["structure"], "rung_coherence": r["c_eff"],
            "c_channel": r["c_channel"], "w_fold": r["w_fold"],
            "one_scan_verdict": r["verdict"],
        })
    return {"schema": "phibed/session-map-body-v1", "face": face,
            "law": ("the one-scan verdict face's effective coherence in "
                    "the map's reading slot (C_eff = C_deficit + "
                    "(C_channel − φ⁻¹)·w(fold); the sealed one-scan law, "
                    "phibed/regen/coherence.py) — the delta is measured "
                    "in C_eff, never asserted"),
            "n_structures": len(structures), "structures": structures}


def _scan_map(sm, rows: list, *, face: str, now: float):
    """A scan SessionMap born at the SAME construction seam (room +
    roster from the session's own map; the one-scan body) — born live."""
    from phibed.session_map import SessionMap
    return SessionMap(room=sm.room, body=_scan_body(rows, face=face),
                      roster=list(sm.roster), created_ts=now, tick=now)


# -- the narration beat (T18b; default OFF — the gate lives in speaker) --
def _narration_beat(kind: str, facts: dict) -> dict:
    from phibed.voice.speaker import narrate_beat
    return narrate_beat(kind, facts)


# -- the stage runners --------------------------------------------------------
def _stage_map(cli: "PhibedCLI", opts: dict) -> tuple[dict, object]:
    """STAGE 1 — the joint map (the ``_map`` face; the T09 freshness wall
    applies). Returns (artifact, session_map_or_None)."""
    map_opts: dict = {}
    if opts.get("room_source"):
        map_opts["source"] = str(opts["room_source"])
    if opts.get("fixture_body"):
        map_opts["fixture-body"] = str(opts["fixture_body"])
    if opts.get("kappa") is not None:
        map_opts["kappa"] = opts["kappa"]
    r = cli._map(map_opts)
    if r.get("session_map") is None:
        sealed = r.get("refusal") or {}
        code = ((sealed.get("report") or {}).get("refusal") or {}).get("code")
        gap = _gap("map", r.get("note") or "the joint map refused",
                   code=code,
                   receipt=r.get("receipt"))
        return _artifact("map", {
            "gap": gap, "refusal_code": code, "reason": r.get("note"),
            "gap_declared": True, "receipt": r.get("receipt"),
        }), None
    sm_path = r.get("map_file")
    from phibed.session_map import SessionMap
    sm = SessionMap.load(Path(sm_path)) if sm_path else None
    return _artifact("map", {
        "session_map": r["session_map"],
        "map_sha256": r["map_sha256"],
        "map_file": sm_path,
        "room_source": r["room_source"],
        "body_source": r["body_source"],
        "roster": r["roster"], "roster_source": r["roster_source"],
        "staleness_s": r["staleness_s"],
        "receipt": r["receipt"],
    }), sm


def _stage_diagnosis(cli: "PhibedCLI", sm, module: str | None):
    """STAGE 2 — the one-scan verdict face over the session's OWN map +
    the conventional cross-examination (LC-12). The rows are the cure
    lane's contract, never re-shaped. Returns ``(artifact, one_scan,
    structures, readouts)``."""
    from phibed import agreement as agreement_mod
    from phibed.readouts import _rung_lane
    structures, readouts = _scan_structures_and_readouts(sm)
    one_scan = cli._one_scan_face(structures, readouts)
    rung_c: dict = {}
    agreements = []
    for s in structures:
        binding = agreement_mod.BINDINGS.get(s["name"])
        if binding is None:
            continue
        bsrc, bmet = binding
        rung = s.get("primary_rung")
        if rung not in rung_c:
            lane_row = None
            if rung is not None:
                try:
                    lane_row = _rung_lane(int(rung))
                except (KeyError, ValueError, IndexError):
                    lane_row = None
            rung_c[rung] = (float(lane_row["coherence"])
                            if lane_row is not None else None)
        agreements.append(agreement_mod.check_finding({
            "structure": s["name"], "rung": rung, "C": rung_c[rung],
            "conventional": {"source": bsrc, "metric": bmet}}))
    basis = agreement_mod.basis()
    basis["consulted"] = sorted({a["source"] for a in agreements
                                 if a.get("source")})
    module_rows = ([s for s in structures
                    if s.get("tissue_class") == module]
                   if module else list(structures))
    return _artifact("diagnosis", {
        "one_scan": one_scan, "agreements": agreements,
        "agreements_basis": basis,
        "n_structures": len(structures),
        "module": module,
        "module_structures": [s["name"] for s in module_rows],
        "law": one_scan.get("law"),
    }), one_scan, structures, readouts


def _stage_plan(cli: "PhibedCLI", subject: dict, structures: list,
                module: str | None, map_ref: str) -> tuple[dict, object]:
    """STAGE 3 — the sealed plan (verify-before-consume: the plan is
    sealed BEFORE anything flies; the map_ref resolves against the maps
    the bed HOLDS; ψ=0.0 declared default)."""
    from phibed.diagnoses.readout import STRUCTURE_ORGAN
    skipped: list = []
    steps: list = []
    for s in structures:
        if module and s.get("tissue_class") != module:
            continue
        name = s["name"]
        rung = s.get("primary_rung")
        organ = STRUCTURE_ORGAN.get(name)
        if organ is None:
            skipped.append({"structure": name, "reason": (
                "unmapped to a regen organ — the fold cannot witness its "
                "work, so the bed does not plan it blind (the gap is "
                "declared here, in writing; Law 171)")})
            continue
        if not isinstance(rung, int) or rung < 1:
            skipped.append({"structure": name, "reason": (
                f"primary_rung {rung!r} is not an address (rung 0 is the "
                "standby coast, not a destination — the roster gate's own "
                "law); the structure is SPOKEN, never planned")})
            continue
        technique = _technique_for(s.get("tissue_class"))
        if technique is None:
            skipped.append({"structure": name, "reason": (
                f"no declared op reaches tissue class "
                f"{s.get('tissue_class')!r} (atlas.rehearse.OP_LEGALITY "
                "names the legal ops); the structure is SPOKEN, never "
                "planned")})
            continue
        digit = _digit_at(subject, rung)
        if digit is None:
            skipped.append({"structure": name, "reason": (
                f"the subject's DBW carries no digit at rung {rung!r} — "
                "the address cannot be issued (spoken, Law 171)")})
            continue
        steps.append({"seq": len(steps) + 1, "technique": technique,
                      "rung": int(rung), "digit": int(digit),
                      "structure": name,
                      "target_state": f"heal_to_{C_TARGET}"})
    spoken: list = []
    if not steps:
        spoken.append("the plan has no steps — the module names no "
                      "plannable structure (every candidate is spoken "
                      "above); a plan of no steps is no plan")
    por = None
    sealed = None
    refusal = None
    if steps:
        from phibed.plan_ledger import PlanOfRecord, PlanUnlawful
        try:
            por = PlanOfRecord(steps=steps, map_ref=map_ref)
        except PlanUnlawful as exc:
            refusal = _gap("plan", str(exc),
                           code="R2_PLAN_STEP_UNLAWFUL_REFUSED")
        else:
            receipt = cli.seal_plan(por)
            if receipt.get("ok") is False:
                refusal = _gap("plan", receipt.get("note") or
                               "the plan seal refused",
                               code=receipt.get("code"),
                               receipt=receipt.get("receipt"))
                sealed = None
            else:
                sealed = receipt
    body = {
        "module": module, "steps": steps, "n_steps": len(steps),
        "skipped": skipped,
        "plan_id": (por.plan_id if por is not None else None),
        "map_ref": map_ref, "target_state": f"heal_to_{C_TARGET}",
        "psi0_declared": 0.0,
        "spoken": spoken,
        "sealed_receipt": ({"seq": sealed["seq"], "hash": sealed["hash"],
                            "kind": sealed["report"]["kind"]}
                           if sealed is not None else None),
    }
    if refusal is not None:
        body["gap"] = refusal
        body["gap_declared"] = True
        body["refusal_code"] = refusal["refusal_code"]
        body["reason"] = refusal["reason"]
    artifact = _artifact("plan", body)
    return artifact, (por if refusal is None and sealed is not None else None)


def _run_application(cli: "PhibedCLI", por, por_artifact: dict,
                     module: str | None, cycles: int,
                     governor) -> dict:
    """STAGE 4's flight + work (the close-out runs post-scan in
    ``_stage_recall``): the dispatch (the wall + the bridge, the gate
    order preserved; census-per-flight) → the heal (Law 206 carried +
    the overseer's witnessed fold work)."""
    from phibed.diagnoses.readout import STRUCTURE_ORGAN
    spoken: list = []
    body: dict = {"module": module, "cycles": int(cycles)}
    gap = None

    # -- 4a. the flight (the wall + the bridge; the DISPATCH GATE ORDER
    #        preserved inside dispatch_plan — never re-ordered here) ------
    dispatch = None
    roster_store = None
    death = None
    if por is None:
        gap = _gap("application",
                   "the flight cannot fly: the plan stage declared a gap "
                   f"({(por_artifact.get('refusal_code') or 'no plan')}) "
                   "— nothing is issued without a sealed plan (DoD Stage "
                   "3; the bed does not improvise on a body)",
                   code=por_artifact.get("refusal_code"))
    else:
        dispatch = cli.dispatch_plan(por.plan_id)
        if dispatch.get("ok") is not True:
            # THE DEATH VERDICTS: the interruption's extras surface
            # VERBATIM (flown / deed rows / pointer rows / air_mode /
            # the named cause) — spoken, never swallowed.
            death = {
                "code": dispatch.get("code"),
                "cause": dispatch.get("cause"),
                "flown": dispatch.get("flown"),
                "dispatched_partial": dispatch.get("dispatched"),
                "air_mode": dispatch.get("air_mode"),
                "spoken": dispatch.get("spoken"),
                "receipt": dispatch.get("receipt"),
            }
            spoken.append("the flight ENDED IN DEATH — the dispatch "
                          f"refused ({death['code']}): the extras "
                          "(flown / the partial deed / the air posture / "
                          "the cause) surface in this bundle verbatim")
            gap = _gap("application",
                       f"the flight refused ({death['code']}); the "
                       "deed's partial record rides this artifact",
                       code=death["code"],
                       receipt=death["receipt"],
                       extra={"death": death})
        else:
            roster_store = (dispatch.get("roster_summary") or {}).get("store")
            # the governor's abort machinery owns the flight's ledger from
            # this instant (the beat seam's stop recalls THIS roster)
            if governor is not None:
                from phibed.nanoid.roster import Roster
                try:
                    governor.roster = Roster.load(roster_store)
                except Exception as exc:  # noqa: BLE001 — the load face
                    # refused: the ledger stays unowned, SPOKEN (the
                    # stop's recall is ABSENT-spoken then, Law 171)
                    spoken.append(f"the flight's ledger could not be "
                                  f"loaded for the safety lane ({exc}) — "
                                  "the governor's stop recall is "
                                  "ABSENT-spoken (Law 171)")
    body["dispatch"] = (None if dispatch is None else {
        "ok": dispatch.get("ok"), "plan_id": dispatch.get("plan_id"),
        "air_mode": dispatch.get("air_mode"),
        "n_steps": len(dispatch.get("dispatched") or []),
        "dispatched": dispatch.get("dispatched"),
        "dispatch_receipts": dispatch.get("dispatch_receipts"),
        "roster_summary": dispatch.get("roster_summary"),
        "map_drift": dispatch.get("map_drift"),
        "spoken": dispatch.get("spoken"),
    })
    body["death"] = death

    # -- 4b. the heal: the Law-206 carried progression + the overseer's
    #        witnessed fold work (the watch receipts feed w(fold)) --------
    heal = None
    watches: dict = {}
    aborted = bool(getattr(governor, "stopped", False)) \
        if governor is not None else False
    if gap is None and not aborted:
        heal_r = cli._heal({"cycles": str(int(cycles))})
        if heal_r.get("heal") is None:
            body["heal_gap"] = _gap("heal", heal_r.get("note") or
                                    "the heal refused",
                                    receipt=heal_r.get("receipt"))
            spoken.append("the heal refused — the channel coherence was "
                          "not advanced; the gap is declared (the "
                          "verification will measure the truth)")
        else:
            heal = heal_r["heal"]
        # the overseer's watch: the fold's witnessed work per planned organ
        n_beats = max(1, min(64, int(cycles) // 8))
        organs = sorted({STRUCTURE_ORGAN.get(s["structure"])
                         for s in (por.steps if por is not None else [])
                         if STRUCTURE_ORGAN.get(s["structure"])})
        for organ in organs:
            watch_r = cli._regen({"watch": str(n_beats), "organ": organ})
            w = watch_r.get("watch")
            if w is None:
                watches[organ] = {"gap_declared": True,
                                  "reason": watch_r.get("note") or
                                  "the overseer watch refused",
                                  "receipt": watch_r.get("receipt")}
                spoken.append(f"the overseer watch for {organ} refused — "
                              "the fold's work is unwitnessed (w stays "
                              "0.0, SPOKEN); the gap is declared")
            else:
                watches[organ] = w
    body["heal"] = heal
    body["watches"] = watches

    # -- 4c. the close-out: the recall (the census close + the measured
    #        delta attached), PAIRED with the store re-file — RUNS AFTER
    #        the after-scan (the measurement hands the two scans over);
    #        see ``_stage_recall`` (the orchestrator calls it post-scan).
    body["spoken"] = spoken
    if gap is not None:
        body["gap"] = gap
        body["gap_declared"] = True
        body["refusal_code"] = gap.get("refusal_code")
        body["reason"] = gap["reason"]
    return _artifact("application", body)


def _stage_recall(cli: "PhibedCLI", roster_store, before_scan, after_scan,
                  plan_dict: dict, aborted: bool) -> dict:
    """The APPLICATION stage's close-out: the recall (the census close +
    the measured delta attached via the recall's own handover), PAIRED
    with the store re-file — every ``recall()`` is paired with
    ``roster.save(store_path)`` (the mirrored-walk re-file, the safety
    lane's own grammar safety.py:555-589; the one-census-per-flight latch
    rides the re-file so a re-recall never seals a duplicate census)."""
    from phibed.nanoid.roster import Roster
    from phibed.recall import recall
    spoken: list = []
    if aborted:
        return _gap("census",
                    "the drive ABORTED mid-cycle (the safety hold "
                    "failed): the governor's stop recalled the flight and "
                    "closed the census itself — the account lives in the "
                    "safety face below (one census per flight)",
                    code="R2_SAFETY_HOLD_FAIL")
    if roster_store is None:
        return _gap("census",
                    "the census cannot close: the flight left no roster "
                    "store (nothing was issued, or the flight refused) — "
                    "the account stays open, spoken",
                    code="R2_PLAN_DISPATCH_INTERRUPTED_REFUSED")
    account = recall(roster_store, session=cli.session,
                     before_map=before_scan, after_map=after_scan,
                     plan=plan_dict)
    census = {
        "balanced": account.get("balanced"),
        "already_closed": account.get("already_closed"),
        "counts_after": account.get("counts_after"),
        "census_receipt": account.get("census_receipt"),
        "store": account.get("store"),
        "refusal": account.get("refusal"),
        "measurement": account.get("measurement"),
        "measurement_verdict": ((account.get("measurement") or {})
                                .get("verdict")),
        "spoken": account.get("spoken"),
    }
    spoken.extend(account.get("spoken") or [])
    # THE PAIR: every recall() is paired with roster.save(store_path)
    if account.get("ok"):
        try:
            walked = Roster.load(roster_store)
            for m in account.get("marks", []):
                try:
                    walked.mark(m["nanoid_id"], m["to"])
                except Exception as exc:  # noqa: BLE001 — the transition
                    # law polices every mark; a refused mark keeps the
                    # ledger's truth (spoken, Law 171)
                    spoken.append(f"the witnessed mark "
                                  f"{m['nanoid_id']} -> {m['to']} could "
                                  f"not be adopted ({exc}) — the ledger "
                                  "keeps its truth")
            walked.save(roster_store)
            spoken.append("the walked ledger re-filed "
                          f"({roster_store}) — the one-census-per-flight "
                          "latch rides the store")
            census["walked_store"] = str(roster_store)
        except Exception as exc:  # noqa: BLE001 — the re-file's failure
            # is SPOKEN (the latch stays DOWN on disk: a further recall
            # would re-close; the chain's census receipt stands either way)
            spoken.append(f"the walked ledger's re-file FAILED ({exc}) — "
                          "spoken, Law 171")
    else:
        spoken.append("the recall refused as data — the census account "
                      "stays OPEN, spoken (the debt is named in the "
                      "artifact)")
    census["gap_declared"] = account.get("ok") is not True
    if census["gap_declared"]:
        census["reason"] = ((account.get("refusal") or {}).get("reason")
                            or "the recall refused as data")
        census["refusal_code"] = ((account.get("refusal") or {})
                                  .get("code"))
        census["stage"] = "census"
    census["spoken_extra"] = spoken
    return census


def _stage_verification(before_scan, after_scan, plan_dict: dict) -> dict:
    """STAGE 5 — the five-lamp verdict over the session's two scans (the
    delta measured in C_eff; the vocabulary INTACT, never narrowed)."""
    from phibed.verify_delta import verify_from_sessions
    verdict = verify_from_sessions(before_scan, after_scan, plan_dict)
    return _artifact("verification", {
        "verdict": verdict["verdict"],
        "structures": verdict["structures"],
        "C_TARGET": verdict["C_TARGET"], "gamma": verdict["gamma"],
        "spoken": verdict["spoken"],
        "before_scan_sha256": before_scan.sha256,
        "after_scan_sha256": after_scan.sha256,
        "method": ("verify_from_sessions over the session's before/after "
                   "one-scan maps (the delta in C_eff); the five-lamp "
                   "vocabulary intact (T10/T13)"),
    })


def _stage_display(map_artifact: dict, application_artifact: dict,
                   verification_artifact: dict) -> dict:
    """STAGE 6 — the display face references (the UI session view reads
    the chain receipts; the mechanism never rendered)."""
    from phibed.atlas import display as display_mod
    refs: list = []
    if map_artifact.get("receipt"):
        refs.append({"view": "map",
                     "receipt": {"seq": map_artifact["receipt"].get("seq"),
                                 "hash": map_artifact["receipt"].get("hash")},
                     "face": "the joint session map (the session-map "
                             "receipt; the room + the body + the roster)"})
    census = application_artifact.get("census") or {}
    if census.get("census_receipt"):
        refs.append({"view": "census",
                     "receipt": {"seq": census["census_receipt"].get("seq"),
                                 "hash": census["census_receipt"].get("hash")},
                     "face": "the nanoid census (out == in — the swarm is "
                             "home, Law 7)"})
    if verification_artifact.get("after_scan_sha256"):
        refs.append({"view": "delta",
                     "receipt": {"face": ("the two freshest stored scans "
                                          "(the before/after one-scan "
                                          "maps); the ``say delta`` face "
                                          "(cli.py:5786) reads them"),
                                 "after_scan_sha256":
                                     verification_artifact["after_scan_sha256"]},
                     "face": "the measured delta (the five-lamp verdict, "
                             "measured in C_eff)"})
    return _artifact("display_ref", {
        "view_refs": refs,
        "display_schema": display_mod.SCHEMA,
        "display_law": ("the LIVE BODY DISPLAY (the listen-back's paint) "
                        "is the UI's face over these receipts; THE "
                        "WORK-NOT-MECHANISM RULE: the display shows the "
                        "work, the mechanism stays under wraps"),
        "mechanism_rendered": False,
    })


def _safety_gap_best_effort(governor, application_artifact: dict,
                            exc: BaseException) -> dict:
    """Stage 7's CRASH gap face: the safety stage itself raised — the gap
    is declared AND the leave-as-found guarantee still gets its
    best-effort attempt. If the governor exists and has not stopped, the
    stop runs (its outcome — restored/complete — rides the gap face
    whatever it is); if the governor is the raiser (or absent), the gap
    speaks that the restore could not be attempted. The receipt's
    grammar is untouched: the record proves what ran and what could
    not."""
    spoken = [f"the safety stage raised {type(exc).__name__}: {exc} — "
              "the gap is declared in writing (the exception named, "
              "verbatim); the receipt still seals"]
    best_effort = None
    if governor is not None and not getattr(governor, "stopped", False):
        # the ONE-CENSUS-PER-FLIGHT law applies at the best-effort stop
        # exactly as the happy path applies it (a re-recall would
        # re-close; the application census's receipt stands)
        census = application_artifact.get("census") or {}
        census_closed = (census.get("gap_declared") is not True
                         and census.get("balanced") is True)
        if census_closed:
            governor.roster = None
        try:
            log = governor.stop_self(
                "best-effort stop after the safety stage raised — leave "
                "the subject as found (the first law of the bed)")
            best_effort = {
                "snapshot_restored": bool(log.get("snapshot_restored")),
                "complete": bool(log.get("complete")),
                "why": log.get("why"),
                "restored_digest": log.get("restored_digest"),
                "receipt": log.get("receipt"),
            }
            spoken.append(
                "the best-effort stop RAN: the subject's restore "
                f"reported snapshot_restored="
                f"{best_effort['snapshot_restored']}, complete="
                f"{best_effort['complete']} — the outcome rides this "
                "gap face whatever it is")
        except Exception as stop_exc:  # noqa: BLE001 — the governor is
            # the raiser (or the stop died): the restore could not be
            # attempted — SPOKEN, never silent
            spoken.append(
                f"the best-effort stop could not run either "
                f"({type(stop_exc).__name__}: {stop_exc}) — the restore "
                "could not be ATTEMPTED; the subject's state stands as "
                "last written and the absence is spoken (Law 171)")
    elif governor is None:
        spoken.append("no governor rides the session — the restore could "
                      "not be attempted (spoken, Law 171)")
    else:
        spoken.append("the governor had already stopped (its receipt "
                      "stands in the chain; a second stop is refused as "
                      "data) — the restore's record is that receipt")
    return _artifact("safety", {
        "gap_declared": True,
        "reason": (f"the safety stage raised {type(exc).__name__}: {exc}"),
        "best_effort_stop": best_effort,
        "snapshot_restored": bool(
            (best_effort or {}).get("snapshot_restored")),
        "spoken": spoken,
    })


def _stage_safety(governor, application_artifact: dict) -> dict:
    """STAGE 7 — the safe stop: pause → recall (the abort census) →
    restore → the WHY receipt. The subject is left AS FOUND."""
    if governor is None:
        return _artifact("safety", {
            "snapshot_restored": False, "complete": False,
            "spoken": ["the safety governor could not be constructed — "
                       "the gap is declared (Law 171: absent is spoken)"],
        })
    from phibed.safety import R2_SAFETY_ALREADY_STOPPED_REFUSED
    if governor.stopped:
        # the drive aborted mid-cycle: the stop ALREADY ran (the beat
        # seam's own trigger) — its receipt stands; the second stop is
        # REFUSED AS DATA (the built grammar) and its speech is carried.
        log = governor.stop_log or {}
        census_face = None
        if log.get("census_balanced") is not None or log.get("counts"):
            census_face = {"balanced": log.get("census_balanced"),
                           "counts_after": log.get("counts")}
        return _artifact("safety", {
            "snapshot_restored": bool(log.get("snapshot_restored")),
            "complete": bool(log.get("complete")),
            "why": log.get("why"),
            "as_found_digest": log.get("as_found_digest") or (
                governor.snapshot.digest()),
            "restored_digest": log.get("restored_digest"),
            "census": census_face,
            "sequence": log.get("sequence"),
            "spoken": list(log.get("spoken") or []),
            "receipt": log.get("receipt"),
            "already_stopped": True,
            "note": ("the drive aborted mid-cycle: the beat seam's own "
                     "trigger ran the stop — the receipt stands in the "
                     "chain; a second stop is refused as data "
                     f"({R2_SAFETY_ALREADY_STOPPED_REFUSED})"),
        })
    census = application_artifact.get("census") or {}
    census_closed = (census.get("gap_declared") is False
                     and census.get("balanced") is True)
    if census_closed:
        # ONE CENSUS PER FLIGHT (T06/T11): the flight's census already
        # closed at the application stage — the stop's own recall face
        # is ABSENT by that law (a re-recall would re-close); the
        # account rides the stop's WHY receipt as SPOKEN context.
        governor.roster = None
        spoken_note = (
            "the flight's census closed at the application stage (the "
            "census receipt stands in the chain) — the stop's own recall "
            "face is ABSENT by the one-census-per-flight law (a re-recall "
            "would re-close; the account below is that census's)")
    else:
        spoken_note = ("the flight's census did not close at the "
                       "application stage — the stop's recall face owns "
                       "the ledger (the abort account, spoken)")
    log = governor.stop_self(
        "session close — the seven stages are recorded; leave the "
        "subject as found (the first law of the bed)")
    # the stop_log's own census grammar: census_balanced + counts (the
    # WHY receipt's census block lives in the report; the log carries
    # the verdict + the counts — mapped here verbatim, never re-shaped)
    census_face = None
    if log.get("census_balanced") is not None or log.get("counts"):
        census_face = {"balanced": log.get("census_balanced"),
                       "counts_after": log.get("counts")}
    out = _artifact("safety", {
        "snapshot_restored": bool(log.get("snapshot_restored")),
        "complete": bool(log.get("complete")),
        "why": log.get("why"),
        "as_found_digest": log.get("as_found_digest"),
        "restored_digest": log.get("restored_digest"),
        "census": census_face,
        "sequence": log.get("sequence"),
        "spoken": list(log.get("spoken") or []),
        "receipt": log.get("receipt"),
    })
    if census_face is not None and census_face["balanced"] is False:
        out["spoken"].append(
            "CENSUS IMBALANCE at the stop — the completion claim is "
            "WITHHELD (complete: False, spoken; the refusal-withheld-"
            "completion precedent, safety.py)")
        out["complete"] = False
    out["spoken"].append(spoken_note)
    if census_closed:
        out["census_context"] = {
            "balanced": census.get("balanced"),
            "counts_after": census.get("counts_after"),
            "census_receipt": census.get("census_receipt"),
            "already_closed": census.get("already_closed"),
        }
    return out


# -- the orchestrator ---------------------------------------------------------
def run_session_full(cli: "PhibedCLI", *, room_source=None,
                     fixture_body=None, module: str | None = None,
                     cycles: int = 64, kappa=None,
                     hold_floor=None) -> dict:
    """THE SEVEN STAGES, ONE COMMAND — returns the session-full verdict
    dict ``{"command", "bundle", "receipt", "panel"}``; the bundle's keys
    ≥ the seven stages, each artifact hashed; ONE ``session-proof``
    receipt seals the whole record (LC-14/15)."""
    spoken: list = []
    subject = _declared_subject()

    # -- the safety lane tags in FIRST (the snapshot is captured at the
    #    governor's BIRTH — before any drive work; leave-as-found means
    #    from the START, safety.py:265/451) --------------------------------
    governor = None
    try:
        from phibed.safety import Governor
        governor = Governor(cli.session, person=subject,
                            floor=(float(hold_floor)
                                   if hold_floor is not None else None))
        cli.session.attach_governor(governor)
        spoken.append("the safety governor is tagged in at the session's "
                      "birth (the as-found snapshot captured before any "
                      "drive work; the beat seam fires per drive cycle "
                      "in Session.advance — the REAL drive loop)")
    except Exception as exc:  # noqa: BLE001 — the gap-declared discipline
        spoken.append(f"the safety governor could not be constructed "
                      f"({type(exc).__name__}: {exc}) — the safety stage "
                      "will declare its gap")
        governor = None

    # -- STAGE 1: the map -----------------------------------------------------
    try:
        map_artifact, sm = _stage_map(cli, {
            "room_source": room_source, "fixture_body": fixture_body,
            "kappa": kappa})
    except Exception as exc:  # noqa: BLE001 — the gap face, typed: the
        # map face itself exploded — the gap is DECLARED (the exception
        # named, verbatim), never a crash without the record
        map_artifact = _gap(
            "map", f"the joint map face could not run: "
            f"{type(exc).__name__}: {exc}")
        sm = None
        spoken.append(f"STAGE 1 CRASH: the map face raised "
                      f"{type(exc).__name__}: {exc} — the gap is declared "
                      "in writing; every downstream stage inherits it "
                      "(the receipt still seals)")
    if map_artifact.get("gap_declared"):
        spoken.append("STAGE 1 GAP: the joint map refused ("
                      f"{map_artifact.get('refusal_code')}) — no map, no "
                      "session; every downstream stage inherits the gap")
    narr_map = _narration_beat("map", map_artifact)
    now1 = time.time()

    # -- STAGE 2: the diagnosis (only over a real map) ------------------------
    if sm is not None:
        try:
            diagnosis_artifact, one_scan, structures, readouts = \
                _stage_diagnosis(cli, sm, module)
        except Exception as exc:  # noqa: BLE001 — the gap face, typed
            diagnosis_artifact = _gap("diagnosis",
                                      f"the one-scan diagnosis face could "
                                      f"not run: {type(exc).__name__}: "
                                      f"{exc}")
            one_scan = structures = readouts = None
    else:
        diagnosis_artifact = _gap(
            "diagnosis", "the diagnosis cannot run: the upstream MAP "
            "stage declared a gap (no map, no scan — the findings are "
            "read FROM the body map)",
            code=map_artifact.get("refusal_code"))
        one_scan = structures = readouts = None
    before_scan = None
    if one_scan is not None:
        try:
            now1 = time.time()
            before_scan = _scan_map(sm, one_scan["structures"],
                                    face="the BEFORE one-scan (the "
                                         "session map's structures through "
                                         "the sealed one-scan law, pre-work)",
                                    now=now1)
            from phibed.session_map import default_store_path
            before_path = before_scan.save(default_store_path(now1))
            diagnosis_artifact["before_scan_sha256"] = before_scan.sha256
            diagnosis_artifact["before_scan_file"] = str(before_path)
        except Exception as exc:  # noqa: BLE001 — the scan map's failure
            # is SPOKEN; the diagnosis rows still stand (the map face is
            # additive bookkeeping over the same sealed rows)
            diagnosis_artifact["before_scan_note"] = (
                f"the before-scan map could not be born/stored: "
                f"{type(exc).__name__}: {exc} (spoken, Law 171)")
            before_scan = None

    # -- STAGE 3: the plan -----------------------------------------------------
    if sm is not None and diagnosis_artifact.get("gap_declared") is not True:
        try:
            plan_artifact, por = _stage_plan(
                cli, subject, structures, module,
                map_ref=(before_scan.sha256 if before_scan is not None
                         else sm.sha256))
        except Exception as exc:  # noqa: BLE001 — the gap face
            plan_artifact = _gap("plan",
                                 f"the plan stage could not run: "
                                 f"{type(exc).__name__}: {exc}")
            por = None
    else:
        plan_artifact = _gap(
            "plan", "the plan cannot run: the upstream "
            f"{'MAP' if sm is None else 'DIAGNOSIS'} stage declared a "
            "gap — nothing is planned without the scan it treats",
            code=(map_artifact.get("refusal_code") if sm is None
                  else diagnosis_artifact.get("refusal_code")))
        por = None

    # -- STAGE 4: the application (dispatch → heal → the close-out) ------------
    try:
        application_artifact = _run_application(
            cli, por, plan_artifact, module, cycles, governor)
    except Exception as exc:  # noqa: BLE001 — the gap face
        application_artifact = _gap(
            "application", f"the application stage could not run: "
            f"{type(exc).__name__}: {exc}")

    # -- the AFTER scan (the subject re-scanned through the SAME face) ----------
    after_scan = None
    if sm is not None and diagnosis_artifact.get("gap_declared") is not True:
        try:
            structures2, readouts2 = _scan_structures_and_readouts(sm)
            one_scan_after = cli._one_scan_face(structures2, readouts2)
            now2 = time.time()
            after_scan = _scan_map(sm, one_scan_after["structures"],
                                   face="the AFTER one-scan (the session "
                                        "map's structures through the "
                                        "sealed one-scan law, post-work)",
                                   now=now2)
            from phibed.session_map import default_store_path
            after_path = after_scan.save(default_store_path(now2))
            application_artifact["after_scan_sha256"] = after_scan.sha256
            application_artifact["after_scan_file"] = str(after_path)
            application_artifact["one_scan_after"] = one_scan_after
        except Exception as exc:  # noqa: BLE001 — spoken
            application_artifact["after_scan_note"] = (
                f"the after-scan could not run: {type(exc).__name__}: "
                f"{exc} (spoken, Law 171)")
            after_scan = None

    # -- STAGE 4's close-out: the recall (the census close + the measured
    #    delta attached) — after the after-scan, per the DoD order --------
    plan_dict: dict = {}
    if por is not None:
        plan_dict = {s["structure"]: {"target_state": s["target_state"],
                                      "rung": s["rung"]}
                     for s in por.steps}
    roster_store = ((application_artifact.get("dispatch") or {})
                    .get("roster_summary") or {}).get("store") \
        if isinstance(application_artifact.get("dispatch"), dict) else None
    aborted = bool(getattr(governor, "stopped", False)) \
        if governor is not None else False
    try:
        application_artifact["census"] = _stage_recall(
            cli, roster_store, before_scan, after_scan, plan_dict, aborted)
    except Exception as exc:  # noqa: BLE001 — the gap face
        application_artifact["census"] = _gap(
            "census", f"the recall could not run: "
            f"{type(exc).__name__}: {exc}")
    if application_artifact["census"].get("gap_declared"):
        application_artifact["gap_declared"] = True
        application_artifact["refusal_code"] = \
            application_artifact["census"].get("refusal_code")
        application_artifact["reason"] = \
            application_artifact["census"].get("reason")

    # -- STAGE 5: the verification ------------------------------------------------
    if before_scan is not None and after_scan is not None and plan_dict:
        try:
            verification_artifact = _stage_verification(
                before_scan, after_scan, plan_dict)
        except Exception as exc:  # noqa: BLE001 — the gap face
            verification_artifact = _gap(
                "verification", f"the verification could not run: "
                f"{type(exc).__name__}: {exc}")
    else:
        why = ("the verification cannot run: "
               + ("the upstream stages declared gaps"
                  if sm is None or plan_artifact.get("gap_declared")
                  else "no measured faces (the before/after scans or the "
                       "plan's steps are absent — nothing was planned to "
                       "measure)"))
        verification_artifact = _gap(
            "verification", why,
            code=(map_artifact.get("refusal_code") if sm is None
                  else plan_artifact.get("refusal_code")))
    narr_delta = _narration_beat("delta", verification_artifact)

    # -- STAGE 6: the display references -----------------------------------------
    try:
        display_artifact = _stage_display(map_artifact,
                                          application_artifact,
                                          verification_artifact)
    except Exception as exc:  # noqa: BLE001 — the gap face
        display_artifact = _gap("display_ref",
                                f"the display references could not be "
                                f"built: {type(exc).__name__}: {exc}")

    # -- STAGE 7: the safe stop ----------------------------------------------------
    try:
        safety_artifact = _stage_safety(governor, application_artifact)
    except Exception as exc:  # noqa: BLE001 — the gap face, typed: the
        # stop's own crash forfeits nothing — the gap face attempts the
        # stop BEST-EFFORT (the leave-as-found guarantee survives the
        # crash) and the receipt still seals
        safety_artifact = _safety_gap_best_effort(governor,
                                                  application_artifact,
                                                  exc)
        spoken.append("STAGE 7 CRASH: the safety stage raised "
                      f"{type(exc).__name__}: {exc} — the gap face ran "
                      "the best-effort stop; the outcome rides the "
                      "safety artifact")
    narr_recall = _narration_beat(
        "recall", (application_artifact.get("census")
                   if isinstance(application_artifact.get("census"), dict)
                   else {"spoken": "the census face is in the application "
                                    "stage; the recall account narrates "
                                    "when it exists"}))

    # -- the D-DOCS: the D9 session record + the D7 completion --------------------
    try:
        d_docs_artifact = _stage_d_docs(cli, {
            "map": map_artifact, "diagnosis": diagnosis_artifact,
            "plan": plan_artifact, "application": application_artifact,
            "verification": verification_artifact,
            "display_ref": display_artifact, "safety": safety_artifact,
        }, subject, module)
    except Exception as exc:  # noqa: BLE001 — the gap face, typed: the
        # emission's own crash writes the gap; the receipt still seals
        d_docs_artifact = _gap(
            "d_docs", f"the D-doc emission could not run: "
            f"{type(exc).__name__}: {exc}")
        spoken.append("D-DOC CRASH: the emission raised "
                      f"{type(exc).__name__}: {exc} — the gap is declared "
                      "in writing (the facts that were written stand on "
                      "the store; the receipts that were sealed stand in "
                      "the chain)")

    # -- the BUNDLE + the ONE session-proof receipt --------------------------------
    # The hash spine is WRAPPED: a hashing failure produces the receipt
    # with the hashes that SUCCEEDED + the spoken hash-failure note —
    # even a degraded proof is the record; never a crash without it.
    bundle = {"map": map_artifact, "diagnosis": diagnosis_artifact,
              "plan": plan_artifact, "application": application_artifact,
              "verification": verification_artifact,
              "display_ref": display_artifact, "safety": safety_artifact,
              "d_docs": d_docs_artifact}
    hash_notes: list = []
    for key, art in list(bundle.items()):
        if isinstance(art, dict):
            try:
                art["sha256"] = _stage_sha(
                    {k: v for k, v in art.items() if k != "sha256"})
            except Exception as exc:  # noqa: BLE001 — the artifact rides
                # UNHASHED + the failure is SPOKEN (Law 171)
                hash_notes.append(
                    f"the {key} artifact's hash FAILED: "
                    f"{type(exc).__name__}: {exc} — the artifact rides "
                    "UNHASHED in this receipt (spoken, Law 171)")
    bundle["gaps"] = [key for key, art in bundle.items()
                      if isinstance(art, dict)
                      and art.get("gap_declared") is True]
    bundle["all_stages_ran"] = not bundle["gaps"]
    bundle["spoken"] = spoken
    if hash_notes:
        bundle["hash_notes"] = hash_notes
    bundle["subject"] = {"person_id": subject["person_id"],
                         "n_rungs": subject["n_rungs"],
                         "seed_sha_note": "the DECLARED fixture subject "
                                          "(deterministic; no wall clock, "
                                          "no network)"}
    narration = {"beats": [b for b in (narr_map, narr_delta, narr_recall)
                           if b.get("narrated")]}
    if narration["beats"]:
        bundle["narration"] = narration  # ADDITIVE, gated (default OFF)
    stage_hashes = {key: art["sha256"] for key, art in bundle.items()
                    if isinstance(art, dict) and "sha256" in art}
    bundle["stage_hashes"] = stage_hashes
    try:
        bundle["bundle_sha256"] = _stage_sha(
            {k: v for k, v in bundle.items() if k != "bundle_sha256"})
    except Exception as exc:  # noqa: BLE001 — the bundle-level hash
        # fails: the receipt seals WITHOUT it + the failure is spoken
        bundle["bundle_sha256"] = None
        hash_notes.append(
            f"the bundle-level hash FAILED: {type(exc).__name__}: {exc} "
            "— the receipt seals with the stage hashes that succeeded "
            "(spoken, Law 171)")
    receipt = cli.session.chain.append({
        "kind": "session-proof", "provenance": "instrument",
        "model": {"name": "phibed_session_full", "version": "1.0.0",
                  "calibration_id": "LC-14/15-session-proof",
                  "physics": "classical", "label": "[DECLARED]",
                  "law": SESSION_FULL_LAW},
        "bundle": bundle,
        "session_id": cli.session.session_id,
        "person_id": cli.session.person_id,
    })
    try:
        panel = _panel(bundle, receipt)
    except Exception as exc:  # noqa: BLE001 — the panel is cosmetic;
        # the receipt is sealed by now — its absence is SPOKEN
        panel = (f"the panel could not be rendered: {type(exc).__name__}: "
                 f"{exc} (the receipt above is the record; spoken, Law "
                 "171)")
    return {"command": "session-full",
            "bundle": bundle,
            "receipt": {"kind": "session-proof", "seq": receipt["seq"],
                        "hash": receipt["hash"],
                        "input_sha256": (receipt.get("input") or {})
                        .get("sha256"),
                        "stage_hashes": stage_hashes,
                        "bundle_sha256": bundle["bundle_sha256"]},
            "panel": panel}


def _stage_d_docs(cli: "PhibedCLI", stages: dict, subject: dict,
                  module: str | None) -> dict:
    """The D-DOC emission (the LC-05 grammar REUSED): the D9 session
    record + the D7 completion record, bound to the predicted seq,
    sealed by ONE ``session-full-documents`` receipt — a stale seq
    refuses (``R2_DOCUMENT_SEQ_STALE_REFUSED``, never a stale date)."""
    from phibed.reports import document_sha256
    from phibed.reports.session import build_session_document
    from phibed.regen.cassette import build_completion_document
    _s = cli.session
    spoken: list = []
    _seq = cli._next_seq()
    state = {"state": getattr(_s, "state", None),
             "gates": getattr(_s, "gates", None) or {},
             "drive_table": getattr(_s, "drive_table", None) or [],
             "drive_table_sha256": _s._drive_table_hash(),
             "dose_ledger": _s.meter.snapshot(),
             "omega_C_cross_check": dict(_s.meter_cross_check),
             "quarantined": getattr(_s, "quarantined", None),
             "clock": "session-logical"}
    docs = [build_session_document(
        state, session_id=str(getattr(_s, "session_id", None)),
        seq=_seq, path_key="session", person_id=cli.person_id)]
    stage_names = [f"{i + 1} {name}"
                   for i, name in enumerate(STAGE_KEYS)]
    gaps = [k for k, a in stages.items()
            if isinstance(a, dict) and a.get("gap_declared") is True]
    summary = {
        "organ": (module or "session"),
        "sex": None,
        "n_stages": len(STAGE_KEYS),
        "stage_names": stage_names,
        "counts": {"stages_ran": len(STAGE_KEYS) - len(gaps),
                   "gaps_declared": len(gaps)},
        "documents": [],  # the D9's record rides the receipt's documents
        # block after emission (never self-referential — the cassette
        # builder's own contract)
        "final_coherence": {
            "c_carried": round(float(_s.C), 9),
            "c_target": C_TARGET, "c_crit": C_CRIT,
            "c_floor": PHI_INV,
            "verdict": ("the session closed leaving the subject AS FOUND "
                        "(the safety stop restored the as-found state; "
                        "the carried value here is the restored one, "
                        "spoken)"),
        },
        "refused": bool(gaps),
        "refusal_code": ("R2_SESSION_FULL_GAP_DECLARED" if gaps else None),
        "spoken": ("the D7 completion: " + (
            "the stages that could not run declared their gaps: "
            + ", ".join(gaps)) if gaps else
            "every stage ran; the seven artifacts are hashed in the "
            "session-proof receipt"),
    }
    docs.append(build_completion_document(
        summary, seq=_seq, person_id=cli.person_id,
        session_id=str(getattr(_s, "session_id", None))))
    try:
        records = cli._emit_docs(docs)
    except OSError as exc:
        # the store is unwritable: the run CONTINUES, the facts live in
        # the receipt body (the house's spoken posture, Law 171)
        spoken.append(f"the report store is unwritable: {exc} — the D-docs "
                      "could not be written; the facts live in the "
                      "receipt body (spoken, Law 171)")
        records = []
    receipt = cli.session.chain.append({
        "kind": "session-full-documents", "provenance": "instrument",
        "model": {"name": "phibed_session_full_docs", "version": "1.0.0",
                  "calibration_id": "LC-05-d-docs", "physics": "classical",
                  "label": "[DECLARED]",
                  "law": ("LC-05 (the D-document grammar reused: the D9 "
                          "session record + the D7 completion; the "
                          "emission through _next_seq/_emit_docs/"
                          "document_sha256, never reinvented)")},
        "documents": records,
    })
    bad = cli._check_seq(receipt, _seq, "session-full")
    if bad is not None:
        return _gap("d_docs", bad.get("note") or "the documents' seq "
                    "binding is stale",
                    code="R2_DOCUMENT_SEQ_STALE_REFUSED",
                    receipt=bad.get("receipt"))
    return _artifact("d_docs", {
        "documents": records,
        "n_docs": len(records),
        "receipt": {"seq": receipt["seq"], "hash": receipt["hash"]},
        "body_sha256": document_sha256(summary),
        "spoken": spoken,
    })


def _panel(bundle: dict, receipt: dict) -> str:
    """The human panel (the bed's document; the floors never zero)."""
    bar = "=" * 78
    lines = [bar, "PHI-BED SESSION-FULL · the seven stages, one record",
             f"the session-proof receipt seq {receipt['seq']} · hash "
             f"{str(receipt['hash'])[:16]}... · the floor "
             f"φ⁻¹ = {PHI_INV:.10f} (never zero, Law 171)"]
    gaps = bundle.get("gaps") or []
    lines.append(f"stages: {len(STAGE_KEYS)} · gaps declared: "
                 f"{len(gaps)}" + (f" ({', '.join(gaps)})" if gaps else ""))
    lines.append("-" * 78)
    for key in STAGE_KEYS:
        art = bundle.get(key) or {}
        gapped = art.get("gap_declared") is True
        mark = "GAP" if gapped else "ran"
        detail = (art.get("refusal_code") if gapped
                  else (art.get("verdict") if key == "verification"
                        else (art.get("plan_id") if key == "plan"
                              else (str(art.get("census", {})
                                        .get("balanced"))
                                    if key == "application"
                                    else (str(art.get(
                                        "snapshot_restored"))
                                          if key == "safety"
                                          else "sealed")))))
        lines.append(f"  {key:<14} [{mark}] {detail} · sha "
                     f"{str(art.get('sha256'))[:16]}...")
    lines.append("-" * 78)
    lines.append("THE NOT-DONE CLAUSE (honored in code): a stage that "
                 "cannot run writes its gap into this record verbatim — "
                 "never hidden, never a fabricated artifact.")
    lines.append(bar)
    return "\n".join(lines)
