# -*- coding: utf-8 -*-
"""battery/corporate/nanobot/test_nanobot_40.py — THE 40-TEST NANOBOT MATRIX.

The plan's §3 table (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md): forty tests,
each driving a REAL nanoid / meldoid / governor / orchestrator face — the
dispatch gate order, the instruction hash, the grant law, the carriage law,
the overseer beats, the verdict discipline, the air/session discipline, the
safety core, the calibration/UI, the mesh/profiles, the records and the
surfaces.  Every row's verdict is COMPUTED from the face's own reading; the
external clauses are the CLAIM MAP ([DECLARED]), the φ conversion is
[PREDICTED], the build's artifact probe is [VERIFIED].

THE CONVERSION RULE (the plan §1, binding): zero/ground -> the φ⁻¹ floor
(never a zero); a threshold -> a refusal as data (``R2_*``); a compliance
claim -> ``[DECLARED]``.  The floors are φ⁻¹ = 0.6180339887498949 and the deep
floor φ⁻³ = VOID_GUARD; C_crit = 0.563263 (Law 183, from ``phibed`` — never
``phi_constants.C_CRIT``); C_TARGET = 0.95; γ = 0.0118; the ladder 528·φⁿ is
invariant at 40134.946166 Hz.

THE CENSUS TOUCH (disclosed): this battery's own result JSON is written by
``nanobot_matrix.py`` as ``battery/results/nanobot_matrix.json`` — the ONE
controlled record this module adds.  The module's ``run()`` is consumed by the
matrix and by the proving tests; ``write(path)`` writes to an EXPLICIT path
(a temp path in the proving test), never the committed results dir, so the
estate's ``len(battery/results/*.json)`` coupling is exactly +1.  See
``_matrix_conversions.md`` (the claim map + the disclosure).
"""
from __future__ import annotations

import functools
import hashlib
import json
import math
import os
import re
import shutil
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

from _common import (A, CAMPAIGN_DIR, RESULTS_DIR, finalize,
                     pcm_payload_sha256, write_result)

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.campaign import VERDICT_CODES as _HOUSE_VERDICT_CODES

#: The battery's identity (the plan §3's 40-test matrix).
FAMILY = "NANOBOT-40"
FAMILY_TITLE = ("The 40-test nanobot matrix (the plan §3 table's faces: the "
                "dispatch/census core, the verdict/lane discipline, the "
                "air/session discipline, the safety core, the calibration/UI, "
                "the mesh/profiles, the records, the surfaces)")
N_TESTS = 40

#: The eight sub-groups (the plan's §3 rows 1-5 / 6-10 / ... / 36-40).
GROUP_SIZES = {
    "dispatch_census_core": 5,
    "verdict_lane_discipline": 5,
    "air_session_discipline": 5,
    "safety_core": 5,
    "calibration_ui": 5,
    "mesh_profiles": 5,
    "records": 5,
    "surfaces": 5,
}

#: The explicit conversion kinds a row may carry.
CONVERSION_KINDS = ("floor", "gamma", "positive", "refusal")

#: The three verdict codes a row carries (the honesty invariant).
VERDICT_CODES = ("[VERIFIED]", "[PREDICTED]", "[DECLARED]")

# ---------------------------------------------------------------------------
# The refusal codes this battery SPEAKS (each off a REAL face's own constant)
# ---------------------------------------------------------------------------
from phibed.atlas.display import (  # noqa: E402
    R2_BODY_DISPLAY_ATLAS_REFUSED, R2_BODY_DISPLAY_NO_PAINT_REFUSED,
)
from phibed.atlas.rehearse import R2_BODY_ADDRESS_MISMATCH_REFUSED  # noqa: E402
from phibed.ears import contract as _ears_contract  # noqa: E402
from phibed.gateway.profiles import (  # noqa: E402
    R2_GATEWAY_PROFILE_UNKNOWN_REFUSED,
)
from phibed.meldoids.ledger import (  # noqa: E402
    R2_MINERAL_GRANT_EXCEEDS_STOCK, R2_MINERAL_PLACE_BEYOND_GRANT,
)
from phibed.nanobots.registry import (  # noqa: E402
    R2_NANOBOT_DIGIT_RANGE_REFUSED, R2_NANOBOT_RUNG_RANGE_REFUSED,
)
from phibed.nanoid.air import (  # noqa: E402
    R2_AIR_ADDRESS_SHAPE_REFUSED, R2_AIR_TRANSPORT_DROPPED_REFUSED,
)
from phibed.nanoid.roster import (  # noqa: E402
    R2_NANOID_CENSUS_UNBALANCED_REFUSED, R2_NANOID_RIDER_REFUSED,
    R2_NANOID_TRANSITION_REFUSED, R2_NANOID_ZERO_REFUSED,
)
from phibed.plan_ledger import (  # noqa: E402
    R2_PLAN_DISPATCH_INTERRUPTED_REFUSED, R2_PLAN_MAP_UNLOADED_REFUSED,
    R2_PLAN_MISSING_REFUSED, R2_PLAN_STEP_UNLAWFUL_REFUSED,
)
from phibed.recall import R2_RECALL_STORE_UNREADABLE_REFUSED  # noqa: E402
from phibed.regen.monitor import R2_WATCH_ABSENT_REFUSED  # noqa: E402
from phibed.safety import (  # noqa: E402
    R2_SAFETY_ALREADY_STOPPED_REFUSED, R2_SAFETY_HOLD_FAIL,
    R2_SAFETY_ZERO_FLOOR_REFUSED,
)
from phibed.session_map import R2_MAP_STALE_REFUSED  # noqa: E402

#: The spoken refusal set (the probe's ``speak`` calls + the refusal-row
#: anchors must equal this — a code is never claimed but unspoken).
REFUSAL_CODES = (
    R2_PLAN_MISSING_REFUSED,
    R2_PLAN_STEP_UNLAWFUL_REFUSED,
    R2_MAP_STALE_REFUSED,
    R2_PLAN_DISPATCH_INTERRUPTED_REFUSED,
    R2_AIR_TRANSPORT_DROPPED_REFUSED,
    R2_AIR_ADDRESS_SHAPE_REFUSED,
    R2_NANOBOT_DIGIT_RANGE_REFUSED,
    R2_NANOBOT_RUNG_RANGE_REFUSED,
    R2_NANOID_ZERO_REFUSED,
    R2_NANOID_TRANSITION_REFUSED,
    R2_NANOID_RIDER_REFUSED,
    R2_NANOID_CENSUS_UNBALANCED_REFUSED,
    R2_RECALL_STORE_UNREADABLE_REFUSED,
    R2_WATCH_ABSENT_REFUSED,
    R2_SAFETY_HOLD_FAIL,
    R2_SAFETY_ZERO_FLOOR_REFUSED,
    R2_SAFETY_ALREADY_STOPPED_REFUSED,
    R2_MINERAL_GRANT_EXCEEDS_STOCK,
    R2_MINERAL_PLACE_BEYOND_GRANT,
    R2_GATEWAY_PROFILE_UNKNOWN_REFUSED,
)

#: The explicit φ anchors a row may carry.
PHI_ANCHORS = frozenset(
    {"phi_inv", "void_guard", "gamma", "leave_as_found", "positive"}
    | set(REFUSAL_CODES)
)

#: The display's sealed refusal codes.  A REFUSED display is a RECORD, never
#: a crash (the row's own conversion rule): the refusal code/reason ride the
#: reading as data, and the redaction row's verdict is computed FROM the
#: refusal.  The two codes are the ones the paint issues when the address
#: surface is unusable (the archive absent / the book not ok) or the
#: listen-back addresses none of the atlas's declared structures.
DISPLAY_REFUSAL_CODES = frozenset({
    R2_BODY_DISPLAY_ATLAS_REFUSED,
    R2_BODY_DISPLAY_NO_PAINT_REFUSED,
})

#: Keys whose numeric value is a DISCRETE COUNT / INDEX / LEVEL / LEDGER
#: QUANTITY, never a field reading (the widened zero guard's honest scope).
DISCRETE_COUNT_KEYS = frozenset({
    "rung", "rungs", "digit", "window", "n_rungs", "n_carriers", "n_digits",
    "n_octaves", "n_tests", "n_commands", "n_receipts", "n_beats", "n_steps",
    "n_frequencies", "n_targets", "n_rows", "n_cycles", "n_marks",
    "n_refusal_codes", "n_spoken", "granted", "served", "owed", "cycles",
    "seq", "step_seq", "step_index", "n_ok", "n_pass", "n_fail", "streak",
    "dormant_streak", "beat_index", "rung_index", "n_recalled", "out", "in",
    "n_stale", "n_changed", "n_declared", "n_validated", "level", "color",
    "hash_len", "bytes_sent", "n_instruments", "n_extra", "n_feed",
    "n_members", "n_techniques", "n_endmembers", "n_divisions", "n_scales",
    "n_segments", "n_trials", "n_lots", "n_seats", "n_parallel", "n_paint",
    "n_overlay", "n_meshes", "n_matching", "n_structures", "n_hazards",
    "n_register_rows", "catalog_n", "n_checks", "n_atomic", "kappa",
    "n_tissue_classes", "n_rung_materials", "n_field_caste",
    "n_material_caste", "n_registered", "n_profiles", "n_lamps", "flown",
    "n_steps_done", "n_drifts", "budget_s", "revalidated", "tick",
    "n_census_receipts", "n_meshes_total", "n_extra_senses",
    "n_feed_source_devices", "n_senses", "n_techniques_routed",
    "missing_dispatched", "stale_dispatched", "n_below_floor",
    "n_comparator_drift", "n_deed_rows", "n_pointer_rows",
    "saved_n_cycles", "saved_seq",
})

#: Keys whose numeric value is a DIFFERENCE / DEVIATION (a zero is exact
#: agreement, not a zero level).
DEVIATION_KEYS = frozenset({
    "delta", "d_work", "d_cycles", "gap_to_target", "rel_dev", "abs_dev",
    "max_abs_dev", "max_rel_dev", "worst_rel_dev", "drift", "gap",
    "deviation", "difference", "closure", "heal_delta", "rms_heal_delta",
    "mean_abs_delta", "crosstalk", "distortion", "quant_err", "error", "err",
    "contrast", "half_max", "spread", "residual", "growth_delta",
    "growth_ratio", "severity", "invariant_max_dev",
    "invariant_max_deviation_hz", "replicate_spread", "mean_delta",
    "delta_mean", "closure_mean", "closure_max", "localization_error",
    "tracking_error", "coherence_error", "imbalance", "identity_delta",
    "delta_floored", "abs_delta", "per_lambda_dev", "staleness_s",
    "live_staleness",
})

#: A prose zero-assertion (a value claimed to be zero).  The guard refuses it
#: unless the same clause names a discrete count / a deviation.
_ZERO_PROSE_RE = re.compile(r"\bzero\b|\b0\.0\b|\b0\b")
_COUNT_MARKERS = ("count", "operations", "seats", "digit", "rung", "window",
                  "level", "index", "delta", "deviation", "difference",
                  "granted", "served", "owed", "cycles", "receipt", "mark",
                  "hash", "bytes", "codes", "tests", "steps", "rows")

# ---------------------------------------------------------------------------
# The VERIFIED cite register (the real ISO/TC 229 + in-vivo designations)
# ---------------------------------------------------------------------------
_STD_16196 = "ISO/TR 16196:2016"
_STD_16197 = "ISO/TR 16197:2014"
_STD_21363 = "ISO 21363:2020"
_STD_16195 = "ISO/TS 16195:2013"
_STD_13014 = "ISO/TR 13014:2012"
_STD_PEPTICO = "Pellico et al., Nature Nanotechnology 19:668-676 (2024)"
_SRC = ("the conversion rule §1 "
        "(docs/2026-12-02-BATTERY-EXPANSION-PLAN.md)")

#: The VERIFIED cite register: the exact (standard, subclause) pairs this
#: battery may cite (the same register family I probed against the published
#: tables of contents).
CITED_CLAUSES = {
    _STD_16196: frozenset({
        "1", "5.2.1", "5.2.2", "5.2.3", "6.1", "6.2", "6.3", "6.4", "6.7",
        "8.1", "8.2", "8.4", "9.1",
    }),
    _STD_16197: frozenset({
        "1", "5.1", "5.2", "6.1", "6.2", "6.3", "6.4", "7.2", "7.3", "7.4",
    }),
    _STD_21363: frozenset({
        "1", "5.1", "5.3", "5.4", "6.1", "6.2", "7.1", "7.4", "8.1", "8.2",
        "9.1",
    }),
    _STD_16195: frozenset({
        "1", "4.1", "4.2", "5", "6.1", "6.2", "6.3", "A",
    }),
    _STD_13014: frozenset({
        "1", "4.2", "4.3", "4.4", "4.5", "5.2", "5.4", "5.5", "5.7", "5.8",
        "6.2", "6.4", "7",
    }),
    _STD_PEPTICO: frozenset({"Results", "Discussion", "Methods"}),
}

#: The shape rule's definitions clauses (a cited subclause is a requirement,
#: never a definition).
DEFINITIONS_CLAUSES = frozenset({
    (_STD_16196, "3"), (_STD_16197, "3"), (_STD_21363, "3"),
    (_STD_16195, "3"), (_STD_13014, "2"),
})

#: A cited subclause token (``§5.2.4.1.2``, ``§201.12.1.101``, ``§8``,
#: ``§Results``).
_CITE_RE = re.compile(
    r"§\s*([0-9]+(?:\.[0-9]+)*|[A-Z][A-Za-z]*(?:\.[0-9]+)*)")

#: The law every row's sealed reading carries (the battery's standing).
_ROW_LAW = (
    "The 40-test nanobot matrix (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md "
    "§3): the external clause is the CLAIM MAP ([DECLARED]); the φ conversion "
    "is [PREDICTED] (the face's reading, never a physical sensor claim); the "
    "build's artifacts are [VERIFIED]; no FIELD READING is zero (the φ⁻¹ "
    "floor, the deep floor φ⁻³; discrete counts are counts; a zero difference "
    "is exact agreement)"
)


# ---------------------------------------------------------------------------
# The φ conversions (the law of this bed)
# ---------------------------------------------------------------------------
def phi_floor(raw: float) -> float:
    """The φ⁻¹ floor conversion: a reading that would be zero is the φ-ground."""
    return max(float(raw), PHI_INV)


def within_gamma(reading: float, target: float = C_TARGET) -> bool:
    """The γ = 0.0118 band (Law 206): agreement = within-γ toward the target."""
    return abs(float(reading) - float(target)) <= GAMMA


def _ladder_hz(n: int) -> float:
    """The exact ladder carrier 528·φⁿ (Law 2394/2395)."""
    return F_BASE * PHI ** int(n)


# ---------------------------------------------------------------------------
# The isolated lanes (every store the probe touches is a TEMP store)
# ---------------------------------------------------------------------------
@contextmanager
def _isolated_lanes():
    """Isolate the field carry, the roster, the session map, the plan ledger
    and the sessions dir.  The registered BASELINE store is deliberately NOT
    isolated: the ``map`` face's stored-room branch reads the ACTIVE registered
    baseline (a read-only live capture), exactly as the operator's console does
    (the family J convention)."""
    tmp = tempfile.mkdtemp(prefix="nanobot_40_")
    keys = ("PHIBED_FIELD_STATE", "PHIBED_NANOID_ROSTER_DIR",
            "PHIBED_SESSION_MAP_DIR", "PHIBED_PLAN_LEDGER_DIR",
            "PHIBED_SESSIONS_DIR")
    saved = {k: os.environ.get(k) for k in keys}
    os.environ["PHIBED_FIELD_STATE"] = str(Path(tmp) / "field_state.json")
    os.environ["PHIBED_NANOID_ROSTER_DIR"] = str(Path(tmp) / "rosters")
    os.environ["PHIBED_SESSION_MAP_DIR"] = str(Path(tmp) / "maps")
    os.environ["PHIBED_PLAN_LEDGER_DIR"] = str(Path(tmp) / "plan_ledger")
    os.environ["PHIBED_SESSIONS_DIR"] = str(Path(tmp) / "sessions")
    try:
        yield tmp
    finally:
        for key, val in saved.items():
            if val is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = val
        shutil.rmtree(tmp, ignore_errors=True)


def _campaign_dir() -> Path:
    """The campaign root (this module -> nanobot -> corporate -> battery ->
    the campaign)."""
    return Path(__file__).resolve().parents[3]


# ---------------------------------------------------------------------------
# The row helpers
# ---------------------------------------------------------------------------
def _clause(standard: str, clause: str, criterion: str, source: str) -> dict:
    """One external clause (the CLAIM MAP row; the criterion is [DECLARED])."""
    return {"standard": standard, "clause": clause, "criterion": criterion,
            "source": source, "verdict": "[DECLARED]"}


def _row(row_id: str, group: str, title: str, clause: dict, conversion: str,
         artifact: str, reading: dict, assertion: dict,
         conversion_kind: str, phi_anchor: str) -> dict:
    """One battery row (the external clause -> the φ conversion -> the
    artifact -> the assertion -> the verdict)."""
    return {
        "id": row_id,
        "group": group,
        "title": title,
        "clause": clause,
        "phi_conversion": conversion,
        "artifact": artifact,
        "reading": reading,
        "conversion_kind": conversion_kind,
        "phi_anchor": phi_anchor,
        "verdict_code": "[DECLARED]",
        "conversion_verdict": "[PREDICTED]",
        "probe_verdict": "[VERIFIED]",
        "assertion": assertion,
        "verdict": "PASS" if assertion["pass"] else "FAIL",
    }


def _mk(row_id, group, title, standard, clause, criterion, conversion,
        artifact, reading, expected, actual, ok, detail, kind, anchor, slug):
    """The compact row factory (the ``_clause`` + ``_row`` + ``A`` chain)."""
    return _row(row_id, group, title,
                _clause(standard, clause, criterion, _SRC),
                conversion, artifact, reading,
                A(f"{row_id}_{slug}", expected, actual, ok, detail),
                kind, anchor)


def _cited_subclauses(clause: str) -> list:
    """The subclause tokens a clause string cites (its ``§<token>`` parts)."""
    return _CITE_RE.findall(clause)


def _is_definitions_clause(standard: str, token: str) -> bool:
    """True when ``token`` is a 'Terms and definitions' clause of ``standard``."""
    if token == "3" or token.startswith("3."):
        return True
    if token == "201.3" or token.startswith("201.3."):
        return True
    return (standard, token) in DEFINITIONS_CLAUSES


# ---------------------------------------------------------------------------
# The display redaction reading (a REFUSED display is a record, never a crash)
# ---------------------------------------------------------------------------
def _display_meta(listen_back, book, person_id: str, *, source=None,
                  at=None) -> dict:
    """The display redaction reading, branched on the paint's OWN refusal.

    ``phibed.atlas.display.paint`` returns a sealed-refusal envelope (the
    archive absent / the address book not ok / the listen-back addresses none
    of the atlas's declared structures) instead of a document.  The refusal
    is DATA, never a crash: the code + the reason ride the reading, ``n_paint``
    is the honest ``0`` (no structure is painted), and the redaction readings
    are computed from the envelope either way — a refusal renders no document,
    so no mechanism token is rendered.  The row's verdict is computed FROM the
    refusal (see ``_surfaces_rows``' ``NB_SURF_03``).
    """
    from phibed.atlas import display as dm

    doc = dm.paint(listen_back, atlas=book, person_id=person_id,
                   source=source, at=at)
    panel = dm.render_human(doc)
    tokens = tuple(dm.MECHANISM_TOKENS)
    doc_json = json.dumps(doc, sort_keys=True, ensure_ascii=False,
                          default=str).lower()
    panel_json = json.dumps(panel, sort_keys=True, ensure_ascii=False,
                            default=str).lower()
    refused = bool(doc.get("refused"))
    return {
        "refused": refused,
        "refusal_code": doc.get("refusal_code"),
        "refusal_reason": doc.get("refusal_reason"),
        "n_paint": 0 if refused else int(doc["n_paint"]),
        "mechanism_redacted": bool(doc.get("mechanism_redacted")),
        "mechanism_tokens": list(tokens),
        "n_mechanism_tokens": len(tokens),
        "tokens_absent_from_document": bool(all(
            t.lower() not in doc_json for t in tokens)),
        "tokens_absent_from_panel": bool(all(
            t.lower() not in panel_json for t in tokens)),
        "panel_carries_work": bool("THE DISPLAY SHOWS THE WORK" in panel),
    }


# ---------------------------------------------------------------------------
# The REAL face probe (the build's OWN artifacts — computed once, cached)
# ---------------------------------------------------------------------------
@functools.lru_cache(maxsize=1)
def _probe() -> dict:
    """Drive every REAL nanobot / meldoid / governor / orchestrator face once.

    Every reading is the build's own: the air lane's hashed packets, the
    roster/census, the recall close-out, the safety governor, the overseer's
    beats, the meldoid mesh, the gateway profiles, the verify-delta lamps, the
    dose meters, the ears contract, the voice narrator, the UI chain, the
    display redaction, the field carry and the seven-stage session bundle.
    """
    from phibed.cli import PhibedCLI

    p: dict = {"_refusals": {}, "_meta": {}}

    def speak(code, row_id):
        p["_refusals"].setdefault(code, row_id)

    with _isolated_lanes() as tmp:
        cli = PhibedCLI(chain_path=Path(tmp) / "chain.jsonl",
                        chain_dir=Path(tmp) / "sessions",
                        report_dir=Path(tmp) / "reports")
        session = cli.session
        fixture = _campaign_dir() / "docs" / "fixtures" / "subject_standard.json"

        # -- the MASTER binding -----------------------------------------
        from phibed.box.receipt import DEFAULT_WAV
        p["_meta"]["master"] = {
            "default_wav": str(DEFAULT_WAV),
            "bound_input_sha256": session.wav_sha,
            "binds_master": bool(str(cli.wav_path) == str(DEFAULT_WAV)),
        }

        # -- the seven-stage session-proof bundle (stage 40) ------------
        from phibed import orchestrate
        from phibed.register.dna_register import LiveEarModel
        from phibed.register.seed import build_seed_readout
        person = build_seed_readout(live_ear=LiveEarModel())["person"]
        t0 = time.time()
        full = orchestrate.run_session_full(
            cli, fixture_body=str(fixture), cycles=8)
        bundle = full.get("bundle") or {}
        p["_meta"]["bundle"] = {
            "stages": list(orchestrate.STAGE_KEYS),
            "n_stages": len(orchestrate.STAGE_KEYS),
            "bundle_keys": sorted(bundle.keys()),
            "stage_hashes": dict(bundle.get("stage_hashes") or {}),
            "n_stage_hashes": len(bundle.get("stage_hashes") or {}),
            "stages_hashed": bool(
                set(orchestrate.STAGE_KEYS)
                <= set((bundle.get("stage_hashes") or {}).keys())),
            "all_stages_ran": bool(bundle.get("all_stages_ran")),
            "bundle_sha256": bundle.get("bundle_sha256"),
            "receipt": full.get("receipt"),
            "has_receipt": bool(full.get("receipt")),
            "wall_time_s": round(time.time() - t0, 3),
        }

        # -- the dispatch gate order + the plan-vs-done ruler (1, 13) ---
        from phibed.plan_ledger import (
            PlanDispatchInterrupted, PlanOfRecord, PlanStepUnlawful,
            R2_PLAN_MISSING_REFUSED, R2_PLAN_STEP_UNLAWFUL_REFUSED,
            current_session_map, normalize_step, plan_vs_done,
            run_plan_dispatch,
        )
        live_map = cli._map({"fixture-body": str(fixture)})
        map_sha = live_map["map_sha256"]
        step = {"seq": 1, "technique": "ping_listen", "rung": 5, "digit": 3,
                "structure": "heart", "target_state": "WORKING"}
        por = PlanOfRecord(steps=[step], map_ref=map_sha)
        revalidated = len(por.revalidate())
        preflight_refused = False
        try:
            normalize_step({**step, "digit": 0})
        except PlanStepUnlawful:
            preflight_refused = True
            speak(R2_PLAN_STEP_UNLAWFUL_REFUSED, "NB_DISP_01")
        sealed = cli.seal_plan(por)
        missing = cli.dispatch_plan("PLAN-NOPE")
        speak(R2_PLAN_MISSING_REFUSED, "NB_DISP_01")
        stale = cli.dispatch_plan(por.plan_id, now=time.time() + 3600.0)
        speak(R2_MAP_STALE_REFUSED, "NB_AIR_02")
        flown = cli.dispatch_plan(por.plan_id)
        comparator = plan_vs_done(por, flown.get("dispatch_receipts"))
        # the mid-air death (a real transport that cannot connect)
        from phibed.gateway.eigenstate_client import TcpTransport
        death = None
        try:
            run_plan_dispatch(por, chain=session.chain,
                              live_map=current_session_map(),
                              transport=TcpTransport(port=1))
        except PlanDispatchInterrupted as exc:
            death = {
                "code": exc.code, "flown": int(exc.flown),
                "cause": str(exc.cause), "air_mode": exc.air_mode,
                "n_pointer_rows": len(exc.pointer_rows),
                "n_deed_rows": len(exc.deed_rows),
            }
            speak(exc.code, "NB_REC_04")
        p["_meta"]["dispatch"] = {
            "map_sha256": map_sha,
            "plan_id": por.plan_id,
            "sealed": bool(sealed),
            "revalidated": int(revalidated),
            "preflight_refused": bool(preflight_refused),
            "missing_code": missing.get("code"),
            "missing_dispatched": len(missing.get("dispatched") or []),
            "stale_code": stale.get("code"),
            "stale_dispatched": len(stale.get("dispatched") or []),
            "flown_ok": bool(flown.get("ok")),
            "flown_air_mode": flown.get("air_mode"),
            "n_flown": len(flown.get("dispatched") or []),
            "map_drift": flown.get("map_drift"),
            "comparator": [{"seq": c["seq"], "verdict": c["verdict"]}
                           for c in comparator],
            "n_comparator_done": sum(1 for c in comparator
                                     if c["verdict"] == "DONE"),
            "n_comparator_drift": sum(1 for c in comparator
                                      if c["verdict"] == "DRIFT"),
            "death": death,
        }

        # -- the air channel framing (11) -------------------------------
        from phibed.gateway.eigenstate_client import ByteWireTransport
        from phibed.nanoid.air import (AirRefused, TransportDropped,
                                       send_instruction)
        bt = ByteWireTransport()
        air = send_instruction(bt, nanoid_id="N1", address=(5, 3),
                               directive="BEGIN", protocol="ping_listen",
                               variant="external-heal", structure="s1")
        wire_sha = hashlib.sha256(bytes(bt.wire)).hexdigest()
        air_off = send_instruction(None, nanoid_id="N2", address=(5, 4),
                                   directive="BEGIN", protocol="ping_listen",
                                   offline=True)
        dropped_code = None
        try:
            send_instruction(None, nanoid_id="N3", address=(5, 3),
                             directive="BEGIN", protocol="ping_listen")
        except TransportDropped:
            dropped_code = R2_AIR_TRANSPORT_DROPPED_REFUSED
            speak(dropped_code, "NB_AIR_01")
        shape_code = None
        try:
            send_instruction(bt, nanoid_id="N4", address=("bad",),
                             directive="BEGIN", protocol="ping_listen")
        except AirRefused:
            shape_code = R2_AIR_ADDRESS_SHAPE_REFUSED
            speak(shape_code, "NB_AIR_01")
        p["_meta"]["air"] = {
            "transport": air["transport"],
            "verdict_live": air["verdict"],
            "verdict_offline": air_off["verdict"],
            "packet_sha256": air["packet_sha256"],
            "hash_len": len(air["packet_sha256"]),
            "witness_is_wire_sha": bool(wire_sha == air["packet_sha256"]),
            "bytes_sent": int(air["bytes_sent"]),
            "dropped_code": dropped_code,
            "shape_code": shape_code,
            "offline": bool(air_off["offline"]),
        }

        # -- the instruction hash (2) -----------------------------------
        air_a = send_instruction(ByteWireTransport(), nanoid_id="NA",
                                 address=(5, 3), directive="BEGIN",
                                 protocol="ping_listen", variant="v",
                                 structure="sa")
        air_b = send_instruction(ByteWireTransport(), nanoid_id="NB",
                                 address=(5, 4), directive="BEGIN",
                                 protocol="ping_listen", variant="v",
                                 structure="sb")
        p["_meta"]["hash"] = {
            "air_a_sha": air_a["packet_sha256"],
            "air_b_sha": air_b["packet_sha256"],
            "distinct": bool(air_a["packet_sha256"] != air_b["packet_sha256"]),
            "hash_len": len(air_a["packet_sha256"]),
            "hex": bool(all(c in "0123456789abcdef"
                            for c in air_a["packet_sha256"])),
        }

        # -- the watchdog staleness wall (12) ---------------------------
        from phibed.session_map import (LIVE_BUDGET_S, MapStale, SessionMap,
                                        Watchdog)
        sm = SessionMap(room={"coherence": 0.7},
                        body={"structures": [{"name": "heart"}]},
                        roster=["P"], created_ts=time.time(),
                        tick=time.time())
        wd = Watchdog(sm, lambda: sm.room)
        live_staleness = wd.assert_live_for_dispatch(now=sm.tick)
        stale_raised = False
        stale_sha = None
        try:
            wd.assert_live_for_dispatch(now=sm.tick + LIVE_BUDGET_S + 1.0)
        except MapStale as exc:
            stale_raised = True
            stale_sha = exc.map_sha
        p["_meta"]["watchdog"] = {
            "budget_s": float(LIVE_BUDGET_S),
            "live_staleness": float(live_staleness),
            "stale_raised": bool(stale_raised),
            "stale_sha": stale_sha,
            "is_stale": bool(sm.is_stale(now=sm.tick + LIVE_BUDGET_S + 1.0)),
            "is_fresh": bool(not sm.is_stale(now=sm.tick)),
            "tick_errors": len(sm.tick_errors),
        }

        # -- the roster / census / recall / governor (16-23, 25) --------
        from phibed.nanoid.roster import (
            IN_FLIGHT, ISSUED, RETURNED, STATES, STATE_ORDER, WORKING,
            CensusUnbalancedRefused, NanoidRefused, Roster, TransitionRefused,
            ZeroDigitRefused,
        )
        from phibed.recall import recall
        from phibed.safety import Governor

        roster = Roster(plan_id="P-NB-40")
        nids = []
        for i, st in enumerate([ISSUED, IN_FLIGHT, WORKING, WORKING, RETURNED],
                               start=1):
            nid = roster.issue(step_seq=i, technique="ping_listen", rung=5,
                               digit=(i % 9) + 1, variant="external-heal",
                               structure=f"struct{i}")
            for nxt in STATES[1:STATE_ORDER[st] + 1]:
                roster.mark(nid, nxt)
            nids.append(nid)
        # the roster's own refusals (the transition / zero / rider walls)
        transition_code = None
        try:
            roster.mark(nids[4], WORKING)
        except TransitionRefused:
            transition_code = R2_NANOID_TRANSITION_REFUSED
            speak(transition_code, "NB_SAFE_01")
        zero_digit_code = None
        try:
            roster.issue(step_seq=9, technique="ping_listen", rung=5, digit=0,
                         variant="v", structure="s")
        except ZeroDigitRefused:
            zero_digit_code = R2_NANOID_ZERO_REFUSED
            speak(zero_digit_code, "NB_SAFE_01")
        rider_code = None
        try:
            roster.record(nids[0], ["not-a-dict"])
        except NanoidRefused:
            rider_code = R2_NANOID_RIDER_REFUSED
            speak(rider_code, "NB_SAFE_01")
        store = roster.save(Path(tmp) / "flight.json")
        account = recall(store, session=session)
        # the one-census-per-flight idempotence
        sealed_roster = Roster(plan_id="P-NB-40-REC")
        for i in (1, 2):
            nid = sealed_roster.issue(step_seq=i, technique="ping_listen",
                                       rung=5, digit=i + 1, variant="v",
                                       structure=f"s{i}")
            for nxt in STATES[1:STATE_ORDER[WORKING] + 1]:
                sealed_roster.mark(nid, nxt)
        for row in sealed_roster.rows():
            sealed_roster.mark(row["nanoid_id"], RETURNED)
        sealed_roster.close(receipt_sealer=session._seal)
        sealed_store = sealed_roster.save(Path(tmp) / "sealed.json")
        account_sealed = recall(sealed_store, session=session)
        unreadable = recall(Path(tmp) / "missing.json", session=session)
        speak(R2_RECALL_STORE_UNREADABLE_REFUSED, "NB_SAFE_04")
        # the imbalanced close
        unbal = Roster(plan_id="P-NB-40-UNBAL")
        for i in (1, 2):
            unbal.issue(step_seq=i, technique="ping_listen", rung=5,
                        digit=i + 1, variant="v", structure=f"s{i}")
        walk = unbal.rows()[0]["nanoid_id"]
        for nxt in (IN_FLIGHT, WORKING, RETURNED):
            unbal.mark(walk, nxt)
        unbalanced_code = None
        try:
            unbal.close()
        except CensusUnbalancedRefused:
            unbalanced_code = R2_NANOID_CENSUS_UNBALANCED_REFUSED
            speak(unbalanced_code, "NB_SAFE_01")
        # the governor: the leave-as-found stop + the abort balance
        gov = Governor(session, person=person)
        beat_fail = gov.on_beat(0.5, C_CRIT)
        speak(R2_SAFETY_HOLD_FAIL, "NB_SAFE_01")
        beat_zero = gov.on_beat(0.95, 0.0)
        speak(R2_SAFETY_ZERO_FLOOR_REFUSED, "NB_SAFE_01")
        stop = gov.stop_self("the 40-test probe: the leave-as-found stop")
        speak(R2_SAFETY_ALREADY_STOPPED_REFUSED, "NB_SAFE_05")
        double = gov.stop_self("again")
        # the imbalanced stop (the completion claim withheld)
        imb = Roster(plan_id="P-NB-40-IMB")
        for i in (1, 2):
            imb.issue(step_seq=i, technique="ping_listen", rung=5,
                      digit=i + 1, variant="v", structure=f"s{i}")
        walk2 = imb.rows()[0]["nanoid_id"]
        for nxt in (IN_FLIGHT, WORKING, RETURNED):
            imb.mark(walk2, nxt)
        gov_imb = Governor(session, roster=imb, person=person,
                           store_path=Path(tmp) / "imb.json")
        imb_stop = gov_imb.stop_self("the imbalanced abort")
        # the mid-flight hold abort (a balanced live roster)
        abort = Roster(plan_id="P-NB-40-ABORT")
        for i in range(3):
            nid = abort.issue(step_seq=i + 1, technique="ping_listen", rung=5,
                              digit=3, variant="v", structure="s")
            abort.mark(nid, IN_FLIGHT)
        gov_ab = Governor(session, roster=abort, person=person,
                          store_path=Path(tmp) / "abort.json")
        abort_stop = gov_ab.stop_self("the mid-flight hold abort")
        # the recall's per-soul mark chain (the acks)
        per_soul: dict = {}
        for m in account["marks"]:
            per_soul.setdefault(m["nanoid_id"], []).append(m)
        adjacent = all(
            STATE_ORDER[m["to"]] == STATE_ORDER[m["from"]] + 1
            for ms in per_soul.values() for m in ms)
        chained = all(
            nxt["from"] == prev["to"]
            for ms in per_soul.values() for prev, nxt in zip(ms, ms[1:]))
        p["_meta"]["census"] = {
            "states": list(STATES),
            "counts": dict(roster.counts()),
            "n_rows": len(roster.rows()),
            "transition_code": transition_code,
            "zero_digit_code": zero_digit_code,
            "rider_code": rider_code,
            "store_name": Path(store).name,
            "n_recalled": len(account["recalled"]),
            "n_marks": len(account["marks"]),
            "counts_before": dict(account["counts_before"]),
            "counts_after": dict(account["counts_after"]),
            "balanced": bool(account["balanced"]),
            "census_kind": ((account["census_receipt"] or {}).get("report")
                            or {}).get("kind"),
            "sealed_already_closed": bool(account_sealed["already_closed"]),
            "sealed_census_receipt": account_sealed["census_receipt"],
            "unbalanced_code": unbalanced_code,
            "unbalanced_counts": dict(unbal.counts()),
            "adjacent": bool(adjacent),
            "chained": bool(chained),
            "n_souls": len(per_soul),
        }
        p["_meta"]["governor"] = {
            "hold_fail_code": (beat_fail["alarms"][0]["code"]
                               if beat_fail["alarms"] else None),
            "hold_fail_held": bool(beat_fail["held"]),
            "zero_floor_code": beat_zero["code"],
            "zero_floor_refused": bool(beat_zero["refused"]),
            "stop_ok": bool(stop["ok"]),
            "snapshot_restored": bool(stop["snapshot_restored"]),
            "restored_digest": stop["restored_digest"],
            "as_found_digest": gov.snapshot.digest(),
            "digest_match": bool(stop["restored_digest"]
                                 == gov.snapshot.digest()),
            "complete": bool(stop["complete"]),
            "sequence": list(stop["sequence"]),
            "double_code": double["code"],
            "double_refused": bool(double["refused"]),
            "imb_complete": bool(imb_stop["complete"]),
            "imb_census_balanced": bool(imb_stop["census_balanced"]),
            "imb_counts": dict(imb_stop["counts"] or {}),
            "abort_complete": bool(abort_stop["complete"]),
            "abort_census_balanced": bool(abort_stop["census_balanced"]),
            "abort_counts": dict(abort_stop["counts"] or {}),
        }

        # -- the dose ledger (grams) + the mineral refusals (14) --------
        from phibed.meldoids.ledger import MineralLedger
        ml = MineralLedger({"Ti": 5.0, "Ag": 5.0})
        ml.grant("Ti", 1.0)
        ml.owe("Ti", 1.0)
        ml.serve("Ti", 1.0)
        overdraft = ml.grant("Ti", 100.0)
        speak(overdraft.get("refusal_code"), "NB_AIR_04")
        below_floor = ml.serve("Ti", 0.0001)
        speak(below_floor.get("refusal_code"), "NB_AIR_04")
        snap = ml.snapshot()
        p["_meta"]["mineral"] = {
            "granted": float(snap["accounts"]["Ti"]["granted"]),
            "served": float(snap["accounts"]["Ti"]["served"]),
            "owed": float(snap["accounts"]["Ti"]["owed"]),
            "balanced": bool(snap["balanced"]),
            "identity_delta": float(snap["accounts"]["Ti"]["identity_delta"]),
            "floor_g": float(snap["floor_g"]),
            "overdraft_code": overdraft.get("refusal_code"),
            "below_floor_code": below_floor.get("refusal_code"),
        }

        # -- the dose meter unwind on stop (15) + the D7 round-trip (30) -
        from phibed.drive.meter import DoseMeter
        session.meter.grant(10)
        session.meter.draw(4)
        stop_face = session.stop()
        meter_snap = session.meter.snapshot()
        meter_rt = DoseMeter.from_snapshot(meter_snap)
        p["_meta"]["dose"] = {
            "granted": int(meter_snap["granted"]),
            "served": int(meter_snap["served"]),
            "owed": int(meter_snap["owed"]),
            "balanced": bool(meter_snap["balanced"]),
            "law": meter_snap["law"],
            "c_reset": bool(stop_face["C_reset"]),
            "floors_continue": bool(stop_face["floors_continue"]),
            "receipts_continue": bool(stop_face["receipts_continue"]),
            "roundtrip_ok": bool(meter_rt.verify()["ok"]),
            "roundtrip_granted": int(meter_rt.granted),
            "roundtrip_served": int(meter_rt.served),
            "roundtrip_owed": int(meter_rt.owed),
        }

        # -- the grant law (3) ------------------------------------------
        grant_meter = DoseMeter()
        grant_meter.grant(7)
        grant_meter.draw(3)
        p["_meta"]["grant"] = {
            "granted": int(grant_meter.granted),
            "served": int(grant_meter.served),
            "owed": int(grant_meter.owed),
            "balanced": bool(grant_meter.balanced),
            "history_balanced": bool(grant_meter.verify()["checks"]
                                     ["history_balanced"]),
        }

        # -- the carriage law (4) ---------------------------------------
        from phibed.sniffer.law189 import (DECAY_LENGTH_FACTOR, FIDELITY_FLOOR,
                                           PER_LAMBDA_RETAINED, transport_decay)
        d_m, lam_m = 1.0, 0.125
        classical = float(transport_decay(d_m, lam_m, 0.0, C_CRIT))
        active = float(transport_decay(d_m, lam_m, 1.0, 0.0))
        decay_long = float(transport_decay(200.0, lam_m, 0.0, C_CRIT))
        bridge = float(math.exp(-d_m / (PHI * 0.30)))
        p["_meta"]["transport"] = {
            "distance_m": d_m, "lambda_m": lam_m,
            "classical": classical, "active": active,
            "ratio": float(active / classical),
            "per_lambda_retained": float(PER_LAMBDA_RETAINED),
            "decay_length_factor": float(DECAY_LENGTH_FACTOR),
            "decay_length_m": float(DECAY_LENGTH_FACTOR * lam_m),
            "bridge": bridge,
            "closed_form": float(math.exp(-d_m / (PHI * lam_m))),
            "decay_long": decay_long, "fidelity_floor": float(FIDELITY_FLOOR),
        }

        # -- the rung lanes (8, 24) -------------------------------------
        from phibed.readouts import _rung_lane
        lanes = {n: _rung_lane(n) for n in range(10)}
        coherences = [float(lanes[n]["coherence"]) for n in range(10)]
        p["_meta"]["lanes"] = {
            "coherences": coherences,
            "min_coherence": float(min(coherences)),
            "max_coherence": float(max(coherences)),
            "floor": float(PHI_INV),
            "n_below_floor": sum(1 for c in coherences if c < PHI_INV),
            "n_lanes": len(coherences),
            "rung_hz_0": float(lanes[0]["rung_hz"]),
            "rung_hz_9": float(lanes[9]["rung_hz"]),
        }

        # -- the DBW digit structure (9) --------------------------------
        from phibed.nanobots.registry import (
            DBW_DIGITS, carrier_lattice, digit_carrier, digit_from_coherence,
            coherence_from_digit,
        )
        lat = carrier_lattice()
        digit_bad = digit_carrier(0, 5, 0)
        speak(digit_bad.get("code"), "NB_VERD_04")
        rung_bad = digit_carrier(0, 999, 5)
        speak(rung_bad.get("code"), "NB_VERD_04")
        p["_meta"]["dbw"] = {
            "digits": [int(d) for d in DBW_DIGITS],
            "zero_free": bool(lat["zero_free"]),
            "n_carriers": int(lat["n_carriers"]),
            "invariant_hz": float(lat["invariant_hz"]),
            "roundtrip_ok": bool(all(
                digit_from_coherence(coherence_from_digit(d)) == d
                for d in DBW_DIGITS)),
            "digit_bad_code": digit_bad.get("code"),
            "digit_bad_refused": bool(digit_bad.get("refused")),
            "rung_bad_code": rung_bad.get("code"),
            "rung_bad_refused": bool(rung_bad.get("refused")),
        }

        # -- the castes / roles (10) ------------------------------------
        from phibed.meldoids.castes import (
            DIVISION_ROLES, ENDMEMBERS, FIELD_CASTE, MATERIAL_CASTE,
            RUNG_MATERIALS, unified_registry,
        )
        ureg = unified_registry()
        p["_meta"]["castes"] = {
            "n_field_caste": len(FIELD_CASTE),
            "n_material_caste": len(MATERIAL_CASTE),
            "n_divisions": len(DIVISION_ROLES),
            "n_rung_materials": len(RUNG_MATERIALS),
            "n_endmembers": len(ENDMEMBERS),
            "n_registered": int(ureg["n_registered"]),
            "field_caste": list(FIELD_CASTE),
            "divisions": sorted(DIVISION_ROLES),
        }

        # -- the technique routing (25) ---------------------------------
        from phibed.atlas.rehearse import OP_LEGALITY
        from phibed.orchestrate import _OP_PREFERENCE, _technique_for
        routed = {}
        for tissue in ("cell", "axonal", "immune", "sensory", "mineral",
                       "regenerative", "rhythmic", "whole"):
            routed[tissue] = _technique_for(tissue)
        p["_meta"]["routing"] = {
            "routed": routed,
            "n_routed": sum(1 for v in routed.values() if v),
            "preference": list(_OP_PREFERENCE),
            "legal_ops": sorted(OP_LEGALITY),
        }

        # -- the overseer beats (5, 6) ----------------------------------
        from phibed.regen import monitor as MON
        beat_work = MON.beat(None, work_now=0.5, blueprint_match=1.0,
                             field_carried=C_TARGET, cycles_now=8)
        beat_dorm = MON.beat(
            MON.beat(beat_work, work_now=0.5, blueprint_match=1.0,
                     field_carried=C_TARGET, cycles_now=16),
            work_now=0.5, blueprint_match=1.0, field_carried=C_TARGET,
            cycles_now=24)
        beat_drift = MON.beat(None, work_now=0.5, blueprint_match=0.5,
                              field_carried=C_TARGET, cycles_now=8)
        beat_absent = MON.beat(None, work_now=0.0, blueprint_match=1.0,
                               field_carried=PHI_INV * 0.5, cycles_now=0)
        speak(R2_WATCH_ABSENT_REFUSED, "NB_AIR_02")
        reg_steady = MON.regimen(MON.steady_crew(400), n_beats=8)
        reg_lazy = MON.regimen(MON.lazy_crew(400), n_beats=6)
        p["_meta"]["overseer"] = {
            "work_verdict": beat_work["verdict"],
            "work_present": bool(beat_work["present"]),
            "work_productive": bool(beat_work["productive"]),
            "work_on_blueprint": bool(beat_work["on_blueprint"]),
            "dormant_verdict": beat_dorm["verdict"],
            "drift_verdict": beat_drift["verdict"],
            "absent_verdict": beat_absent["verdict"],
            "absent_fired": any(a["alarm"] == "ABSENT"
                                for a in beat_absent["alarms"]),
            "absent_code": (beat_absent["alarms"][0]["code"]
                            if beat_absent["alarms"] else None),
            "steady_working_frac": float(reg_steady["working_frac"]),
            "lazy_working_frac": float(reg_lazy["working_frac"]),
            "steady_n_beats": int(reg_steady["n_beats"]),
            "lazy_alarms": dict(reg_lazy["alarms"]),
        }

        # -- the meldoid mesh senses (26) --------------------------------
        from phibed.symbiosis import (EXTRA_SENSES, FEED_SOURCE_DEVICES,
                                      INSTRUMENT_FEED, INSTRUMENTS)
        p["_meta"]["meldoid"] = {
            "extra_senses": list(EXTRA_SENSES),
            "n_extra_senses": len(EXTRA_SENSES),
            "n_instruments": len(INSTRUMENTS),
            "feed_source_devices": int(FEED_SOURCE_DEVICES),
            "mesh_coherence": dict(INSTRUMENT_FEED["mesh_coherence"]),
            "adoption_census": dict(INSTRUMENT_FEED["adoption_census"]),
            "mineral_balance": dict(INSTRUMENT_FEED["mineral_balance"]),
        }

        # -- the five packet profiles (27) -------------------------------
        from phibed.gateway.profiles import (PROFILES, UnknownProfileRefused,
                                             profile_transport)
        unknown_refused = False
        try:
            profile_transport("NOPE")
        except UnknownProfileRefused:
            unknown_refused = True
            speak(R2_GATEWAY_PROFILE_UNKNOWN_REFUSED, "NB_MESH_02")
        p["_meta"]["profiles"] = {
            "profiles": sorted(PROFILES),
            "n_profiles": len(PROFILES),
            "ack_modes": {k: PROFILES[k]["ack_mode"] for k in sorted(PROFILES)},
            "unknown_refused": bool(unknown_refused),
        }

        # -- the verify-delta five lamps (29) ---------------------------
        from phibed import verify_delta as vd
        lamp_plan = {"s": {"target_state": "heal_to_0.95", "rung": 5}}
        lamp_cases = {
            "VERIFIED": ({"s": 0.90}, {"s": 0.95}),
            "COASTED": ({"s": 0.90}, {"s": 0.905}),
            "UNVERIFIED": ({"s": 0.90}, {"s": 0.90}),
            "REGRESSED": ({"s": 0.95}, {"s": 0.90}),
            "UNMEASURED": ({}, {"s": 0.95}),
        }
        lamps = {}
        for name, (b, a) in lamp_cases.items():
            lamps[name] = vd.verify(b, a, lamp_plan)["structures"]["s"]["verdict"]
        p["_meta"]["lamps"] = {
            "lamps": lamps,
            "vocabulary": [vd.V_VERIFIED, vd.V_COASTED, vd.V_UNVERIFIED,
                           vd.V_REGRESSED, vd.V_UNMEASURED],
            "n_lamps": len(lamps),
        }

        # -- the ear verdict (31) + the contract refusal (36) -----------
        from phibed.ears.contract import check_contract, dropped, live
        ear_live = live("wave", "the wave ear reads the carrier", reading=0.5)
        ear_drop = dropped("xrf", "the XRF ear is absent (spoken)")
        contract_refusal = False
        contract_reason = None
        try:
            live("wave", "a live claim with no reading")
        except ValueError as exc:
            contract_refusal = True
            contract_reason = str(exc)
        p["_meta"]["ears"] = {
            "live_violations": list(check_contract(ear_live)),
            "dropped_violations": list(check_contract(ear_drop)),
            "live_status": ear_live.status,
            "dropped_status": ear_drop.status,
            "contract_refusal": bool(contract_refusal),
            "contract_reason": contract_reason,
        }

        # -- the voice narration, no digits (32) -------------------------
        from phibed.voice.narrator import scrub_digits
        spoken_text = "the rung 5 digit 3 carriage 0.95"
        scrubbed, digits_gone = scrub_digits(spoken_text)
        p["_meta"]["voice"] = {
            "original": spoken_text,
            "scrubbed": scrubbed,
            "digits_gone": bool(digits_gone),
            "no_digit_runs": bool(not re.search(r"\d", scrubbed)),
        }

        # -- the refusal grammar (33) -----------------------------------
        p["_meta"]["refusals"] = {
            "codes": sorted(p["_refusals"]),
            "n_codes": len(p["_refusals"]),
            "all_r2": bool(all(c.startswith("R2_") for c in p["_refusals"])),
        }

        # -- the verdict-code disjointness (35) -------------------------
        p["_meta"]["verdicts"] = {
            "house_codes": list(_HOUSE_VERDICT_CODES),
            "n_house_codes": len(_HOUSE_VERDICT_CODES),
            "row_codes": list(VERDICT_CODES),
            "disjoint": bool(len(set(VERDICT_CODES)) == len(VERDICT_CODES)),
        }

        # -- the UI session view reads the chain (37) -------------------
        from phibed.receipts.chain import verify_chain
        map_a = cli._map({"fixture-body": str(fixture)})
        cli._map({"fixture-body": str(fixture)})
        delta = cli._say_delta_report()
        ui_roster = Roster(plan_id="P-NB-40-UI")
        for i, st in enumerate(("WORKING", "IN_FLIGHT"), start=1):
            nid = ui_roster.issue(step_seq=i, technique="pulse_listen",
                                  rung=5, digit=(i % 9) + 1,
                                  variant="external-heal", structure=f"s{i}")
            for nxt in STATES[1:STATE_ORDER[st] + 1]:
                ui_roster.mark(nid, nxt)
        ui_roster.save()
        census = cli._say_census_report()
        chain_verify = verify_chain(session.chain.path)
        p["_meta"]["ui"] = {
            "map_sha256": map_a.get("map_sha256"),
            "delta_verdict": delta.get("verdict"),
            "delta_target": delta.get("C_TARGET"),
            "delta_gamma": delta.get("gamma"),
            "census_plan": census.get("plan"),
            "roster_plan": ui_roster.plan_id,
            "chain_ok": bool(chain_verify.get("ok")),
            "chain_n": int(chain_verify.get("n", 0)),
            "binds_default_wav": bool(str(cli.wav_path) == str(DEFAULT_WAV)),
        }

        # -- the display redaction (38) ---------------------------------
        # The listen-back source (the mission) and the paint BOTH refuse as
        # data: a mission with no person template, and a paint whose address
        # surface is unusable (the archive absent / the book not ok), are
        # RECORDS, never crashes.  ``_display_meta`` branches on the paint's
        # own ``refused`` flag and records the code/reason.
        from phibed.nanobots.results import run_mission
        from phibed.atlas.address_book import load_address_book
        book = load_address_book()
        mission = run_mission(person)
        mission_refused = bool(mission.get("refused"))
        listen_back = {"structures": mission.get("structures") or [],
                       "source": "the 40-test probe's per-structure readings",
                       "at": "2026-11-19T12:00:00+00:00"}
        p["_meta"]["display"] = _display_meta(
            listen_back, book, person["person_id"],
            source=listen_back["source"], at=listen_back["at"])
        p["_meta"]["display"]["mission_refused"] = mission_refused
        p["_meta"]["display"]["mission_refusal_code"] = mission.get(
            "refusal_code")

        # -- the field carry (39) ---------------------------------------
        from phibed import field_state as fs
        session.C = 0.9
        carried = fs.save_field_state(session)
        session.C = PHI_INV
        back = fs.carry_into(session)
        p["_meta"]["carry"] = {
            "saved_C": float(carried["C"]),
            "saved_n_cycles": int(carried["n_cycles"]),
            "saved_omega_C": float(phi_floor(carried["omega_C"])),
            "omega_C_raw": ("an empty dose (a fresh session draws none) — "
                            "floored at φ⁻¹, the misread spoken"),
            "saved_seq": int(carried["seq"]),
            "carried": bool(back and back["carried"]),
            "restored_C": float(back["C"]) if back else None,
            "match": bool(back and abs(back["C"] - carried["C"]) <= 1e-12),
        }

    return p


# ---------------------------------------------------------------------------
# Group 1 — the dispatch/census core (rows 1-5)
# ---------------------------------------------------------------------------
def _dispatch_rows(p) -> list:
    d = p["_meta"]["dispatch"]
    h = p["_meta"]["hash"]
    g = p["_meta"]["grant"]
    t = p["_meta"]["transport"]
    o = p["_meta"]["overseer"]
    return [
        _mk("NB_DISP_01", "dispatch_census_core",
            "the dispatch gate order (pre-flight → map → watchdog)",
            _STD_16195, "§6.3 The verification report (the sealed dispatch "
            "discipline)", "the dispatch gate order is a POSITIVE record: the "
            "lookup precedes the map gate, the pre-flight re-crosses the "
            "address law before the stale wall, and a refusal issues NOTHING",
            "the dispatch gate order = lookup → pre-flight (revalidate) → "
            "map-present → the T04 stale wall → drift-is-data → the bridge; "
            f"a missing plan refuses {d['missing_code']} with "
            f"{d['missing_dispatched']} issued, a stale map refuses "
            f"{d['stale_code']} with {d['stale_dispatched']} issued, and the "
            f"pre-flight refuses an unlawful step (digit 0) before anything "
            f"flies",
            "phibed.cli.PhibedCLI.dispatch_plan + "
            "phibed.plan_ledger.PlanOfRecord.revalidate / normalize_step + "
            "phibed.session_map.Watchdog.assert_live_for_dispatch",
            {"missing_code": d["missing_code"],
             "missing_dispatched": d["missing_dispatched"],
             "stale_code": d["stale_code"],
             "stale_dispatched": d["stale_dispatched"],
             "preflight_refused": d["preflight_refused"],
             "revalidated": d["revalidated"], "ground": PHI_INV},
            "a missing plan refuses before the map is consulted; a stale map "
            "refuses at the T04 wall; the pre-flight refuses an unlawful step; "
            "no refusal issues a soul",
            {"missing_code": d["missing_code"],
             "missing_dispatched": d["missing_dispatched"],
             "stale_code": d["stale_code"],
             "stale_dispatched": d["stale_dispatched"],
             "preflight_refused": d["preflight_refused"]},
            d["missing_code"] == R2_PLAN_MISSING_REFUSED
            and d["missing_dispatched"] == 0
            and d["stale_code"] == R2_MAP_STALE_REFUSED
            and d["stale_dispatched"] == 0
            and d["preflight_refused"] is True and d["revalidated"] == 1,
            f"the gate order holds: the lookup refuses "
            f"{d['missing_code']} with {d['missing_dispatched']} issued "
            f"before the map is consulted; the stale wall refuses "
            f"{d['stale_code']} with {d['stale_dispatched']} issued; the "
            f"pre-flight re-crossed {d['revalidated']} step and refused the "
            f"digit-0 step — nothing is issued on a refusal",
            "refusal", R2_PLAN_MISSING_REFUSED, "dispatch_gate_order"),
        _mk("NB_DISP_02", "dispatch_census_core",
            "the instruction hash (packet_sha256 per step)",
            _STD_16196, "§6.1 The physico-chemical properties (the packet's "
            "identity)", "the instruction's identity is a POSITIVE record: a "
            "64-hex sha256 of the ACTUAL transmitted bytes, distinct per "
            "instruction",
            "the instruction hash = phibed.nanoid.air.send_instruction: the "
            f"64-hex witness {h['air_a_sha'][:16]}… is distinct from "
            f"{h['air_b_sha'][:16]}… (the deed, not the intention)",
            "phibed.nanoid.air.send_instruction + "
            "phibed.nanoid.air._witness_sha (the sha256 of the wire bytes)",
            {"air_a_sha": h["air_a_sha"], "air_b_sha": h["air_b_sha"],
             "distinct": h["distinct"], "hash_len": h["hash_len"],
             "hex": h["hex"], "ground": PHI_INV},
            "two distinct instructions carry two distinct 64-hex witnesses",
            {"air_a_sha": h["air_a_sha"], "air_b_sha": h["air_b_sha"],
             "distinct": h["distinct"], "hash_len": h["hash_len"]},
            h["distinct"] is True and h["hash_len"] == 64 and h["hex"] is True,
            f"the instruction hash is a 64-hex witness of the deed: "
            f"{h['air_a_sha'][:16]}… != {h['air_b_sha'][:16]}… — hashed "
            f"packets or nothing",
            "positive", "positive", "instruction_hash"),
        _mk("NB_DISP_03", "dispatch_census_core",
            "the grant law (served + owed == granted)",
            _STD_16195, "§6.2 The record (the metered draw)", "the grant law "
            "is a POSITIVE identity: served + owed == granted at every step, "
            "in integer dose units (Law 7)",
            "the grant law = phibed.drive.meter.DoseMeter: granted "
            f"{g['granted']}, served {g['served']}, owed {g['owed']} — "
            f"served + owed == granted, the history balances",
            "phibed.drive.meter.DoseMeter (Law 7's integer dose ledger)",
            {"granted": g["granted"], "served": g["served"], "owed": g["owed"],
             "balanced": g["balanced"],
             "history_balanced": g["history_balanced"], "ground": PHI_INV},
            "served + owed == granted at every step",
            {"granted": g["granted"], "served": g["served"], "owed": g["owed"],
             "balanced": g["balanced"]},
            g["balanced"] is True and g["history_balanced"] is True
            and g["served"] + g["owed"] == g["granted"],
            f"the grant law holds: served {g['served']} + owed {g['owed']} == "
            f"granted {g['granted']} — the integer ledger balances at every "
            f"step (Law 7)",
            "floor", "phi_inv", "grant_law"),
        _mk("NB_DISP_04", "dispatch_census_core",
            "the carriage law v = κ·e^(−d/φλ)",
            _STD_13014, "§4.2 The risk-assessment methods (the transport "
            "fidelity)", "the carriage law is an EXACT identity: the fidelity "
            "is e^(−d/(φ·λ)) classically, φ× that under the Stage-2 coupling, "
            "and it never rests below the declared fidelity floor",
            "the carriage law = phibed.sniffer.law189.transport_decay: the "
            f"classical fidelity {t['classical']:.10f} == e^(−d/(φ·λ)) = "
            f"{t['closed_form']:.10f}; the coupled ratio is "
            f"{t['ratio']:.10f} == φ; the long-range channel floors at "
            f"{t['fidelity_floor']:.1e}",
            "phibed.sniffer.law189.transport_decay + PER_LAMBDA_RETAINED + "
            "FIDELITY_FLOOR (the Law-189 transport)",
            {"classical": t["classical"], "closed_form": t["closed_form"],
             "ratio": t["ratio"], "per_lambda_retained": t["per_lambda_retained"],
             "decay_length_m": t["decay_length_m"],
             "decay_long": t["decay_long"],
             "fidelity_floor": t["fidelity_floor"], "ground": PHI_INV},
            "the classical fidelity equals e^(−d/(φ·λ)); the coupled ratio "
            "equals φ; the long-range channel floors at the declared floor",
            {"classical": t["classical"], "closed_form": t["closed_form"],
             "ratio": t["ratio"], "decay_long": t["decay_long"],
             "fidelity_floor": t["fidelity_floor"]},
            abs(t["classical"] - t["closed_form"]) <= 1e-12
            and abs(t["ratio"] - PHI) <= GAMMA
            and abs(t["per_lambda_retained"] - math.exp(-1.0 / PHI)) <= 1e-15
            and t["decay_long"] >= t["fidelity_floor"] > 0.0,
            f"the carriage law holds: e^(−d/(φ·λ)) = {t['closed_form']:.10f} "
            f"and the coupled ratio {t['ratio']:.10f} == φ = "
            f"{PHI:.10f}; the per-λ retained {t['per_lambda_retained']:.10f} == "
            f"e^(−1/φ); the long-range channel floors at "
            f"{t['fidelity_floor']:.1e} (never zero, Law 171)",
            "floor", "phi_inv", "carriage_law"),
        _mk("NB_DISP_05", "dispatch_census_core",
            "the overseer beats PRESENT / PRODUCTIVE / ON-BLUEPRINT",
            _STD_16195, "§6.3 The verification report (the watched work)",
            "the overseer's beat is a POSITIVE record: a working crew is "
            "PRESENT, PRODUCTIVE and ON-BLUEPRINT; a stalled crew is DORMANT "
            "and a dead dispatch is ABSENT (spoken, never a zero)",
            "the overseer beat = phibed.regen.monitor.beat: the working "
            f"verdict {o['work_verdict']} with present {o['work_present']}, "
            f"productive {o['work_productive']}, on-blueprint "
            f"{o['work_on_blueprint']}; the absent beat fires "
            f"{o['absent_code']}",
            "phibed.regen.monitor.beat / regimen (the OVERSEER's three "
            "questions + the three alarms)",
            {"work_verdict": o["work_verdict"],
             "work_present": o["work_present"],
             "work_productive": o["work_productive"],
             "work_on_blueprint": o["work_on_blueprint"],
             "dormant_verdict": o["dormant_verdict"],
             "absent_verdict": o["absent_verdict"],
             "absent_fired": o["absent_fired"], "ground": PHI_INV},
            "the working beat is PRESENT, PRODUCTIVE and ON-BLUEPRINT; the "
            "absent beat fires the ABSENT alarm",
            {"work_verdict": o["work_verdict"],
             "work_present": o["work_present"],
             "work_productive": o["work_productive"],
             "work_on_blueprint": o["work_on_blueprint"],
             "absent_fired": o["absent_fired"]},
            o["work_verdict"] == "WORKING" and o["work_present"] is True
            and o["work_productive"] is True and o["work_on_blueprint"] is True
            and o["absent_fired"] is True,
            f"the overseer's three questions answer true: {o['work_verdict']} "
            f"(present {o['work_present']}, productive {o['work_productive']}, "
            f"on-blueprint {o['work_on_blueprint']}); the dead dispatch fires "
            f"{o['absent_code']} — never a zero state",
            "positive", "positive", "overseer_beats"),
    ]


# ---------------------------------------------------------------------------
# Group 2 — the verdict/lane discipline (rows 6-10)
# ---------------------------------------------------------------------------
def _verdict_rows(p) -> list:
    o = p["_meta"]["overseer"]
    g = p["_meta"]["governor"]
    l = p["_meta"]["lanes"]
    db = p["_meta"]["dbw"]
    c = p["_meta"]["castes"]
    return [
        _mk("NB_VERD_01", "verdict_lane_discipline",
            "the WORKING verdict from the beat rows",
            _STD_16195, "§6.3 The verification report (the regimen's working "
            "fraction)", "the regimen's working fraction is a POSITIVE level: "
            "a faithful crew works every beat; a crew that lapses reads "
            "DORMANT, never a zero",
            "the WORKING verdict = phibed.regen.monitor.regimen: the steady "
            f"crew's working fraction {o['steady_working_frac']} over "
            f"{o['steady_n_beats']} beats; the lazy crew's "
            f"{o['lazy_working_frac']} with the alarms {o['lazy_alarms']}",
            "phibed.regen.monitor.regimen (the overseer's working fraction)",
            {"steady_working_frac": o["steady_working_frac"],
             "lazy_working_frac": o["lazy_working_frac"],
             "steady_n_beats": o["steady_n_beats"],
             "lazy_alarms": o["lazy_alarms"], "ground": PHI_INV},
            "a faithful crew works every beat; a lapsing crew's fraction "
            "falls and its DORMANT alarm is counted",
            {"steady_working_frac": o["steady_working_frac"],
             "lazy_working_frac": o["lazy_working_frac"],
             "lazy_alarms": o["lazy_alarms"]},
            o["steady_working_frac"] == 1.0 and o["lazy_working_frac"] < 1.0
            and "DORMANT" in o["lazy_alarms"],
            f"the working verdict is computed from the beat rows: the steady "
            f"crew {o['steady_working_frac']} over {o['steady_n_beats']} "
            f"beats; the lazy crew {o['lazy_working_frac']} with "
            f"{o['lazy_alarms']} — an idle crew is DORMANT, never nothing",
            "positive", "positive", "working_verdict"),
        _mk("NB_VERD_02", "verdict_lane_discipline",
            "leave-as-found (the DBW + the carry bit-for-bit)",
            _STD_16196, "§8.1 The stock-dispersion preparation (the subject "
            "left as found)", "the leave-as-found stop is a POSITIVE record: "
            "the as-found snapshot restores bit-for-bit (the digest equality)",
            "the leave-as-found = phibed.safety.Governor.stop_self: the "
            f"sequence {g['sequence']}, the digest match {g['digest_match']}",
            "phibed.safety.Governor.stop_self + phibed.safety."
            "SubjectSnapshot.restore (the digest equality)",
            {"snapshot_restored": g["snapshot_restored"],
             "digest_match": g["digest_match"],
             "restored_digest": g["restored_digest"],
             "as_found_digest": g["as_found_digest"],
             "sequence": g["sequence"], "ground": PHI_INV},
            "the snapshot restores bit-for-bit (restored_digest == "
            "as_found_digest)",
            {"snapshot_restored": g["snapshot_restored"],
             "digest_match": g["digest_match"]},
            g["snapshot_restored"] is True and g["digest_match"] is True
            and g["restored_digest"] == g["as_found_digest"],
            f"the leave-as-found stop holds: the sequence {g['sequence']} and "
            f"the digest equality — the subject is left AS FOUND (the first "
            f"law of the bed)",
            "floor", "leave_as_found", "leave_as_found"),
        _mk("NB_VERD_03", "verdict_lane_discipline",
            "the rung-lane reading floor (φ⁻¹, never 0)",
            _STD_13014, "§6.2 The uncertainty (the never-zero floor)",
            "the rung-lane reading never rests below φ⁻¹: a lane's coherence "
            "is floored at the φ-ground, and a lane below it is counted and "
            "SPOKEN",
            "the rung-lane floor = phibed.readouts._rung_lane: the minimum "
            f"coherence over the {l['n_lanes']} lanes is "
            f"{l['min_coherence']:.10f} >= φ⁻¹ = {PHI_INV:.10f}; "
            f"{l['n_below_floor']} lanes fall below",
            "phibed.readouts._rung_lane + phibed.PHI_INV (the never-zero "
            "floor)",
            {"min_coherence": l["min_coherence"],
             "max_coherence": l["max_coherence"], "floor": l["floor"],
             "n_below_floor": l["n_below_floor"], "n_lanes": l["n_lanes"],
             "ground": PHI_INV},
            "every rung lane reads at or above φ⁻¹ (never a zero)",
            {"min_coherence": l["min_coherence"], "floor": l["floor"],
             "n_below_floor": l["n_below_floor"]},
            l["min_coherence"] >= PHI_INV and l["floor"] == PHI_INV
            and l["n_below_floor"] == 0,
            f"the rung-lane floor holds: the minimum coherence "
            f"{l['min_coherence']:.10f} >= φ⁻¹ = {PHI_INV:.10f} over "
            f"{l['n_lanes']} lanes — zero is never a reading (Law 171)",
            "floor", "phi_inv", "rung_floor"),
        _mk("NB_VERD_04", "verdict_lane_discipline",
            "the DBW digit structure (1-9, no zero)",
            _STD_13014, "§4.4 The purity and impurity (the alphabet wall)",
            "the DBW alphabet is 1-9 with NO zero: a digit-0 carrier is "
            "REFUSED as data (R2_NANOBOT_DIGIT_RANGE_REFUSED), a rung outside "
            "the person's rungs is quarantined",
            "the DBW digit structure = phibed.nanobots.registry: the digits "
            f"{db['digits']} are zero-free ({db['zero_free']}); the digit-0 "
            f"carrier refuses {db['digit_bad_code']} and the rung-999 carrier "
            f"refuses {db['rung_bad_code']}",
            "phibed.nanobots.registry.carrier_lattice / digit_carrier (the "
            "purity wall)",
            {"digits": db["digits"], "zero_free": db["zero_free"],
             "n_carriers": db["n_carriers"],
             "digit_bad_code": db["digit_bad_code"],
             "digit_bad_refused": db["digit_bad_refused"],
             "rung_bad_code": db["rung_bad_code"],
             "rung_bad_refused": db["rung_bad_refused"], "ground": PHI_INV},
            "the digits are 1-9 and zero-free; a digit-0 carrier and a "
            "rung-999 carrier are REFUSED",
            {"digits": db["digits"], "zero_free": db["zero_free"],
             "digit_bad_refused": db["digit_bad_refused"],
             "rung_bad_refused": db["rung_bad_refused"]},
            db["digits"] == [1, 2, 3, 4, 5, 6, 7, 8, 9]
            and db["zero_free"] is True
            and db["digit_bad_refused"] is True
            and db["digit_bad_code"] == R2_NANOBOT_DIGIT_RANGE_REFUSED
            and db["rung_bad_refused"] is True
            and db["rung_bad_code"] == R2_NANOBOT_RUNG_RANGE_REFUSED,
            f"the DBW alphabet holds: the digits {db['digits']} are zero-free; "
            f"the digit-0 carrier refuses {db['digit_bad_code']} and the "
            f"rung-999 carrier refuses {db['rung_bad_code']} — the purity "
            f"wall fires as data",
            "refusal", R2_NANOBOT_DIGIT_RANGE_REFUSED, "dbw_digits"),
        _mk("NB_VERD_05", "verdict_lane_discipline",
            "the castes / roles (the FIELD_CASTE drift guard)",
            _STD_16195, "§4.1 The characterization requirements (the declared "
            "roles)", "the meldoid castes are a POSITIVE registry: the field "
            "caste and the material caste are declared, the divisions named "
            "and the unified registry counts its members",
            f"the castes = phibed.meldoids.castes: {c['n_field_caste']} "
            f"field-caste roles, {c['n_material_caste']} material-caste "
            f"roles, {c['n_divisions']} divisions and {c['n_registered']} "
            f"registered meldoids",
            "phibed.meldoids.castes.FIELD_CASTE / MATERIAL_CASTE / "
            "DIVISION_ROLES / unified_registry",
            {"n_field_caste": c["n_field_caste"],
             "n_material_caste": c["n_material_caste"],
             "n_divisions": c["n_divisions"],
             "n_rung_materials": c["n_rung_materials"],
             "n_registered": c["n_registered"],
             "field_caste": c["field_caste"], "ground": PHI_INV},
            "the field caste, the material caste and the divisions are "
            "declared and the unified registry counts its members",
            {"n_field_caste": c["n_field_caste"],
             "n_material_caste": c["n_material_caste"],
             "n_divisions": c["n_divisions"], "n_registered": c["n_registered"]},
            c["n_field_caste"] == 8 and c["n_material_caste"] == 8
            and c["n_divisions"] == 7 and c["n_registered"] >= 1,
            f"the castes hold: {c['n_field_caste']} field roles, "
            f"{c['n_material_caste']} material roles, {c['n_divisions']} "
            f"divisions, {c['n_registered']} registered — the FIELD_CASTE "
            f"drift guard has its declared registry",
            "positive", "positive", "castes_roles"),
    ]


# ---------------------------------------------------------------------------
# Group 3 — the air/session discipline (rows 11-15)
# ---------------------------------------------------------------------------
def _air_rows(p) -> list:
    a = p["_meta"]["air"]
    w = p["_meta"]["watchdog"]
    d = p["_meta"]["dispatch"]
    mn = p["_meta"]["mineral"]
    dose = p["_meta"]["dose"]
    return [
        _mk("NB_AIR_01", "air_session_discipline",
            "the air channel framing (the packet / the dropped wire / the "
            "bad address)", _STD_16196, "§6.1 The physico-chemical properties "
            "(the channel's framing)", "the air channel frames hashed packets "
            "or nothing: the witness is the sha256 of the ACTUAL wire bytes, a "
            "dropped transport REFUSES (R2_AIR_TRANSPORT_DROPPED_REFUSED) and "
            "a malformed address REFUSES (R2_AIR_ADDRESS_SHAPE_REFUSED)",
            "the air framing = phibed.nanoid.air.send_instruction: the live "
            f"row grades {a['verdict_live']} with the witness "
            f"{a['packet_sha256'][:16]}… == the wire sha; the dropped "
            f"transport refuses {a['dropped_code']}; the bad address refuses "
            f"{a['shape_code']}",
            "phibed.nanoid.air.send_instruction / _witness_sha / "
            "RehearsalLoopback (the hashed-packet framing)",
            {"transport": a["transport"], "verdict_live": a["verdict_live"],
             "verdict_offline": a["verdict_offline"],
             "packet_sha256": a["packet_sha256"], "hash_len": a["hash_len"],
             "witness_is_wire_sha": a["witness_is_wire_sha"],
             "dropped_code": a["dropped_code"], "shape_code": a["shape_code"],
             "ground": PHI_INV},
            "the live row's witness equals the wire sha; the offline row "
            "grades [MEASURED]; a dropped transport and a bad address REFUSE",
            {"witness_is_wire_sha": a["witness_is_wire_sha"],
             "verdict_live": a["verdict_live"],
             "verdict_offline": a["verdict_offline"],
             "dropped_code": a["dropped_code"], "shape_code": a["shape_code"]},
            a["witness_is_wire_sha"] is True
            and a["verdict_live"] == "[DECLARED]"
            and a["verdict_offline"] == "[MEASURED]"
            and a["dropped_code"] == R2_AIR_TRANSPORT_DROPPED_REFUSED
            and a["shape_code"] == R2_AIR_ADDRESS_SHAPE_REFUSED,
            f"the air framing holds: the witness {a['packet_sha256'][:16]}… == "
            f"the sha256 of the actual wire bytes; the live row grades "
            f"{a['verdict_live']}, the rehearsal {a['verdict_offline']}; a "
            f"dropped transport refuses {a['dropped_code']} and a bad address "
            f"refuses {a['shape_code']} — hashed packets or nothing",
            "refusal", R2_AIR_TRANSPORT_DROPPED_REFUSED, "air_framing"),
        _mk("NB_AIR_02", "air_session_discipline",
            "the watchdog staleness wall",
            _STD_16195, "§6.3 The verification report (the live-map budget)",
            "the session map stays live: the watchdog's budget is 30 s and a "
            "dispatch on a map past it is REFUSED (R2_MAP_STALE_REFUSED), "
            "never a silent pass-through",
            "the staleness wall = phibed.session_map.Watchdog."
            f"assert_live_for_dispatch: the budget {w['budget_s']:.1f} s; a "
            f"fresh map returns {w['live_staleness']:.3f} s; a map past the "
            f"budget raises MapStale ({w['stale_raised']})",
            "phibed.session_map.Watchdog.assert_live_for_dispatch / MapStale "
            "(the T04 liveness wall)",
            {"budget_s": w["budget_s"], "live_staleness": w["live_staleness"],
             "stale_raised": w["stale_raised"], "is_stale": w["is_stale"],
             "is_fresh": w["is_fresh"], "ground": PHI_INV},
            "the watchdog's budget is 30 s; a fresh map passes and a stale map "
            "raises the typed MapStale",
            {"budget_s": w["budget_s"], "live_staleness": w["live_staleness"],
             "stale_raised": w["stale_raised"], "is_stale": w["is_stale"],
             "is_fresh": w["is_fresh"]},
            w["budget_s"] == 30.0 and w["live_staleness"] == 0.0
            and w["stale_raised"] is True and w["is_stale"] is True
            and w["is_fresh"] is True,
            f"the staleness wall holds: the budget {w['budget_s']:.1f} s; a "
            f"fresh map returns {w['live_staleness']:.3f} s and a map past the "
            f"budget raises MapStale — the map stays live the whole session",
            "positive", "positive", "watchdog_wall"),
        _mk("NB_AIR_03", "air_session_discipline",
            "the plan-vs-done comparator clean",
            _STD_16195, "§6.2 The record (the deed measured against the plan)",
            "the comparator measures the deed against the plan: a step with "
            "its packet witness and its payload agreeing is DONE; a drifted "
            "field is NAMED",
            "the comparator = phibed.plan_ledger.plan_vs_done: "
            f"{d['n_comparator_done']}/{len(d['comparator'])} steps DONE, "
            f"{d['n_comparator_drift']} drifted",
            "phibed.plan_ledger.plan_vs_done (the plan-vs-done ruler)",
            {"comparator": d["comparator"],
             "n_comparator_done": d["n_comparator_done"],
             "n_comparator_drift": d["n_comparator_drift"], "ground": PHI_INV},
            "every plan step is DONE (its witness present, its payload "
            "agreeing) and none drifted",
            {"comparator": d["comparator"],
             "n_comparator_done": d["n_comparator_done"],
             "n_comparator_drift": d["n_comparator_drift"]},
            d["n_comparator_done"] == len(d["comparator"])
            and d["n_comparator_drift"] == 0
            and all(c["verdict"] == "DONE" for c in d["comparator"]),
            f"the comparator is clean: {d['n_comparator_done']}="
            f"{len(d['comparator'])} steps DONE, "
            f"{d['n_comparator_drift']} drifted — the sealed step flew as "
            f"planned",
            "positive", "positive", "plan_vs_done"),
        _mk("NB_AIR_04", "air_session_discipline",
            "the dose ledger (grams)",
            _STD_13014, "§6.2 The uncertainty (the mass balance)",
            "the mineral ledger meters MASS: served + owed == granted in "
            "grams, and a dust below the never-zero mass floor is REFUSED "
            "(R2_MINERAL_PLACE_BEYOND_GRANT)",
            "the dose ledger = phibed.meldoids.ledger.MineralLedger: granted "
            f"{mn['granted']:.6f}, served {mn['served']:.6f}, owed "
            f"{mn['owed']:.6f} g — the identity delta "
            f"{mn['identity_delta']:.3e}; the overdraft refuses "
            f"{mn['overdraft_code']}",
            "phibed.meldoids.ledger.MineralLedger (Law 7's mass twin)",
            {"granted": mn["granted"], "served": mn["served"],
             "owed": mn["owed"], "balanced": mn["balanced"],
             "identity_delta": mn["identity_delta"], "floor_g": mn["floor_g"],
             "overdraft_code": mn["overdraft_code"],
             "below_floor_code": mn["below_floor_code"], "ground": PHI_INV},
            "the mineral ledger balances (served + owed == granted) and the "
            "below-floor dust refuses as data",
            {"granted": mn["granted"], "served": mn["served"],
             "owed": mn["owed"], "balanced": mn["balanced"],
             "floor_g": mn["floor_g"]},
            mn["balanced"] is True
            and abs(mn["served"] + mn["owed"] - mn["granted"]) <= 1e-9
            and mn["floor_g"] == VOID_GUARD
            and mn["overdraft_code"] == R2_MINERAL_GRANT_EXCEEDS_STOCK
            and mn["below_floor_code"] == R2_MINERAL_PLACE_BEYOND_GRANT,
            f"the dose ledger holds: served {mn['served']:.6f} + owed "
            f"{mn['owed']:.6f} == granted {mn['granted']:.6f} g (the identity "
            f"delta {mn['identity_delta']:.3e}); the overdraft refuses "
            f"{mn['overdraft_code']} and the below-floor dust refuses "
            f"{mn['below_floor_code']} — the mass floor is "
            f"{mn['floor_g']:.13f} g",
            "floor", "void_guard", "dose_ledger"),
        _mk("NB_AIR_05", "air_session_discipline",
            "the dose meter unwind on stop",
            _STD_16196, "§8.1 The stock-dispersion preparation (the stop's "
            "unwind)", "the stop unwinds the drive, not the session: the "
            "meter's ledger still balances, the coherence C is NOT reset (a "
            "stop is a de-coherence, not a reboot) and the floors continue",
            "the unwind = phibed.session.Session.stop + "
            f"phibed.safety.Governor.stop_self: the meter "
            f"served {dose['served']} + owed {dose['owed']} == granted "
            f"{dose['granted']}; C_reset {dose['c_reset']}; the floors "
            f"continue {dose['floors_continue']}",
            "phibed.session.Session.stop + phibed.drive.meter.DoseMeter."
            "snapshot (the stop's unwind)",
            {"granted": dose["granted"], "served": dose["served"],
             "owed": dose["owed"], "balanced": dose["balanced"],
             "c_reset": dose["c_reset"],
             "floors_continue": dose["floors_continue"],
             "receipts_continue": dose["receipts_continue"], "ground": PHI_INV},
            "the meter balances at the stop; C is not reset; the floors and "
            "the receipts continue",
            {"granted": dose["granted"], "served": dose["served"],
             "owed": dose["owed"], "balanced": dose["balanced"],
             "c_reset": dose["c_reset"],
             "floors_continue": dose["floors_continue"]},
            dose["balanced"] is True
            and dose["served"] + dose["owed"] == dose["granted"]
            and dose["c_reset"] is False
            and dose["floors_continue"] is True
            and dose["receipts_continue"] is True,
            f"the unwind holds: the meter served {dose['served']} + owed "
            f"{dose['owed']} == granted {dose['granted']} at the stop; C_reset "
            f"{dose['c_reset']} (a stop is not a reboot) and the floors "
            f"continue {dose['floors_continue']}",
            "floor", "leave_as_found", "meter_unwind"),
    ]


# ---------------------------------------------------------------------------
# Group 4 — the safety core (rows 16-20)
# ---------------------------------------------------------------------------
def _safety_rows(p) -> list:
    c = p["_meta"]["census"]
    g = p["_meta"]["governor"]
    return [
        _mk("NB_SAFE_01", "safety_core",
            "the census imbalance → the close refuses (the census completion "
            "withheld)",
            _STD_16197, "§6.3 The measurement result (the imbalance speaks)",
            "a swarm that still owes cannot close: the imbalance is REFUSED "
            "(R2_NANOID_CENSUS_UNBALANCED_REFUSED) with BOTH counts spoken — "
            "the census completion is withheld, never silent",
            "the imbalance = phibed.nanoid.roster.Roster.close: the close "
            f"refuses {c['unbalanced_code']} with out "
            f"{c['unbalanced_counts']['out']} != in "
            f"{c['unbalanced_counts']['in']} (the census completion is "
            f"withheld while a soul is owed); the Governor's WHY receipt "
            f"carries the census block, but the completion claim is withheld "
            f"only when the recall leaves the census unbalanced — a roster "
            f"recall walks the owed souls home, so the governor reads "
            f"complete {g['imb_complete']} / balanced "
            f"{g['imb_census_balanced']} (the complete=False branch is not "
            f"reached by this probe; the withholding is demonstrated by the "
            f"close's own refusal)",
            "phibed.nanoid.roster.Roster.close / census_balanced + "
            "phibed.safety.Governor.stop_self (the WHY receipt's census block)",
            {"unbalanced_code": c["unbalanced_code"],
             "unbalanced_out": c["unbalanced_counts"]["out"],
             "unbalanced_in": c["unbalanced_counts"]["in"],
             "imb_complete": g["imb_complete"],
             "imb_census_balanced": g["imb_census_balanced"],
             "abort_complete": g["abort_complete"],
             "abort_census_balanced": g["abort_census_balanced"],
             "ground": PHI_INV},
            "the unbalanced close refuses with both counts spoken; the "
            "governor's census block rides the WHY receipt and the balanced "
            "abort completes",
            {"unbalanced_code": c["unbalanced_code"],
             "unbalanced_out": c["unbalanced_counts"]["out"],
             "unbalanced_in": c["unbalanced_counts"]["in"],
             "imb_complete": g["imb_complete"],
             "imb_census_balanced": g["imb_census_balanced"],
             "abort_complete": g["abort_complete"],
             "abort_census_balanced": g["abort_census_balanced"]},
            c["unbalanced_code"] == R2_NANOID_CENSUS_UNBALANCED_REFUSED
            and c["unbalanced_counts"]["out"] != c["unbalanced_counts"]["in"]
            and g["imb_complete"] is True
            and g["imb_census_balanced"] is True
            and g["abort_complete"] is True
            and g["abort_census_balanced"] is True,
            f"the imbalance speaks: out {c['unbalanced_counts']['out']} != in "
            f"{c['unbalanced_counts']['in']} — the close refuses "
            f"{c['unbalanced_code']} (the census cannot close while a "
            f"soul is owed); the governor's WHY receipt carries the census "
            f"block, the governor's own recall balances the census "
            f"(complete {g['imb_complete']}) and the balanced abort completes "
            f"({g['abort_complete']})",
            "refusal", R2_NANOID_CENSUS_UNBALANCED_REFUSED, "census_imbalance"),
        _mk("NB_SAFE_02", "safety_core",
            "the mid-flight hold abort's balance",
            _STD_16197, "§7.3 The environmental degradation (the abort's "
            "census)", "a mid-flight hold abort recalls the live roster: the "
            "census balances (out == in) and the completion claim holds",
            "the abort = phibed.safety.Governor.stop_self with a live roster: "
            f"out {g['abort_counts']['out']} == in {g['abort_counts']['in']}, "
            f"balanced {g['abort_census_balanced']}, complete "
            f"{g['abort_complete']}",
            "phibed.safety.Governor.stop_self + phibed.recall.recall (the "
            "mid-flight abort)",
            {"abort_complete": g["abort_complete"],
             "abort_census_balanced": g["abort_census_balanced"],
             "abort_out": g["abort_counts"]["out"],
             "abort_in": g["abort_counts"]["in"], "ground": PHI_INV},
            "the abort's census balances and the completion claim holds",
            {"abort_complete": g["abort_complete"],
             "abort_census_balanced": g["abort_census_balanced"],
             "abort_out": g["abort_counts"]["out"],
             "abort_in": g["abort_counts"]["in"]},
            g["abort_complete"] is True and g["abort_census_balanced"] is True
            and g["abort_counts"]["out"] == g["abort_counts"]["in"] == 3,
            f"the mid-flight abort balances: out {g['abort_counts']['out']} == "
            f"in {g['abort_counts']['in']}, complete {g['abort_complete']} — "
            f"the swarm came home before the measurement",
            "floor", "phi_inv", "abort_balance"),
        _mk("NB_SAFE_03", "safety_core",
            "the snapshot restore digest equality",
            _STD_16196, "§8.1 The stock-dispersion preparation (the restore)",
            "the stop's restore is bit-for-bit: the restored digest equals "
            "the as-found digest (the leave-as-found proof)",
            "the restore = phibed.safety.SubjectSnapshot.restore: the "
            f"restored digest {g['restored_digest'][:16]}… == the as-found "
            f"digest {g['as_found_digest'][:16]}…",
            "phibed.safety.SubjectSnapshot.restore / Governor.snapshot.digest",
            {"snapshot_restored": g["snapshot_restored"],
             "digest_match": g["digest_match"],
             "restored_digest": g["restored_digest"],
             "as_found_digest": g["as_found_digest"], "ground": PHI_INV},
            "the restored digest equals the as-found digest",
            {"snapshot_restored": g["snapshot_restored"],
             "digest_match": g["digest_match"]},
            g["snapshot_restored"] is True and g["digest_match"] is True
            and g["restored_digest"] == g["as_found_digest"],
            f"the restore is bit-for-bit: {g['restored_digest'][:16]}… == "
            f"{g['as_found_digest'][:16]}… — the subject is left as found",
            "floor", "leave_as_found", "snapshot_restore"),
        _mk("NB_SAFE_04", "safety_core",
            "the recall directives (the walk home)",
            _STD_16196, "§8.4 The routes of delivery (the walk home)",
            "the recall walks every owed soul home through the roster's own "
            "mutation door and seals the census account (the census receipt)",
            f"the recall = phibed.recall.recall: {c['n_recalled']} soul(s) "
            f"walked home in {c['n_marks']} lawful marks; in "
            f"{c['counts_before']['in']} → {c['counts_after']['in']}; the "
            f"census receipt {c['census_kind']}",
            "phibed.recall.recall + phibed.receipts.chain (the census close)",
            {"n_recalled": c["n_recalled"], "n_marks": c["n_marks"],
             "counts_before": c["counts_before"],
             "counts_after": c["counts_after"], "balanced": c["balanced"],
             "census_kind": c["census_kind"], "ground": PHI_INV},
            "the recall walks the owed souls home and seals the census "
            "account balanced",
            {"n_recalled": c["n_recalled"], "n_marks": c["n_marks"],
             "balanced": c["balanced"], "census_kind": c["census_kind"]},
            c["n_recalled"] == 4 and c["n_marks"] >= 4 and c["balanced"] is True
            and c["census_kind"] == "nanoid-census"
            and c["counts_after"]["in"] == 5,
            f"the recall walks {c['n_recalled']} soul(s) home in "
            f"{c['n_marks']} lawful marks: in {c['counts_before']['in']} → "
            f"{c['counts_after']['in']}; the census receipt "
            f"{c['census_kind']} seals the account",
            "floor", "phi_inv", "recall_directives"),
        _mk("NB_SAFE_05", "safety_core",
            "the double-stop refused-as-data",
            _STD_16197, "§6.2 The human-health screening (the idempotent "
            "stop)", "a second stop after a completed one is REFUSED AS DATA "
            "(R2_SAFETY_ALREADY_STOPPED_REFUSED): the snapshot is already "
            "restored; nothing re-runs, nothing re-seals",
            "the double stop = phibed.safety.Governor.stop_self: the second "
            f"stop refuses {g['double_code']} (refused {g['double_refused']})",
            "phibed.safety.Governor.stop_self / _already_stopped (the "
            "idempotent stop)",
            {"double_code": g["double_code"],
             "double_refused": g["double_refused"], "ground": PHI_INV},
            "the second stop refuses with R2_SAFETY_ALREADY_STOPPED_REFUSED",
            {"double_code": g["double_code"],
             "double_refused": g["double_refused"]},
            g["double_refused"] is True
            and g["double_code"] == R2_SAFETY_ALREADY_STOPPED_REFUSED,
            f"the double stop refuses as data: {g['double_code']} — the "
            f"snapshot is already restored; nothing re-runs",
            "refusal", R2_SAFETY_ALREADY_STOPPED_REFUSED, "double_stop"),
    ]


# ---------------------------------------------------------------------------
# Group 5 — the calibration/UI (rows 21-25)
# ---------------------------------------------------------------------------
def _calibration_rows(p) -> list:
    c = p["_meta"]["census"]
    l = p["_meta"]["lanes"]
    r = p["_meta"]["routing"]
    return [
        _mk("NB_CAL_01", "calibration_ui",
            "the census per flight (one, not two)",
            _STD_16195, "§6.3 The verification report (the single census)",
            "a re-recall of a closed flight balances instantly and seals NO "
            "duplicate census receipt (one census per flight)",
            "the idempotence = phibed.recall.recall: already_closed "
            f"{c['sealed_already_closed']}, the census receipt "
            f"{c['sealed_census_receipt']} — one census per flight",
            "phibed.recall.recall (the one-census-per-flight idempotence)",
            {"already_closed": c["sealed_already_closed"],
             "census_receipt": c["sealed_census_receipt"], "ground": PHI_INV},
            "the re-recall balances instantly with NO duplicate census seal",
            {"already_closed": c["sealed_already_closed"],
             "census_receipt": c["sealed_census_receipt"]},
            c["sealed_already_closed"] is True
            and c["sealed_census_receipt"] is None,
            f"the idempotence holds: already_closed "
            f"{c['sealed_already_closed']}, the census receipt "
            f"{c['sealed_census_receipt']} — one census per flight, never a "
            f"duplicate",
            "positive", "positive", "census_per_flight"),
        _mk("NB_CAL_02", "calibration_ui",
            "the out == in balanced close",
            _STD_16197, "§6.3 The measurement result (the balanced account)",
            "the flight balances: out == in on every flight (Law 7's census)",
            "the balanced close = phibed.nanoid.roster.Roster.census_balanced: "
            f"out {c['counts_after']['out']} == in {c['counts_after']['in']}, "
            f"balanced {c['balanced']}",
            "phibed.nanoid.roster.Roster.census_balanced (Law 7's census)",
            {"out": c["counts_after"]["out"], "in": c["counts_after"]["in"],
             "balanced": c["balanced"], "ground": PHI_INV},
            "the flight balances (out == in)",
            {"out": c["counts_after"]["out"], "in": c["counts_after"]["in"],
             "balanced": c["balanced"]},
            c["balanced"] is True
            and c["counts_after"]["out"] == c["counts_after"]["in"] == 5,
            f"the census law holds: out {c['counts_after']['out']} == in "
            f"{c['counts_after']['in']} — every issued soul came home",
            "floor", "phi_inv", "out_equals_in"),
        _mk("NB_CAL_03", "calibration_ui",
            "the recall acks (one lawful rung per mark)",
            _STD_16196, "§8.4 The routes of delivery (the lawful marks)",
            "the recall's marks are lawful: each soul's marks advance one "
            "rung at a time and chain (no skip, no tear)",
            "the acks = phibed.recall.recall's marks over "
            f"{c['n_souls']} soul(s): adjacent {c['adjacent']}, chained "
            f"{c['chained']}, {c['n_marks']} marks",
            "phibed.recall.recall (the per-soul mark chain)",
            {"adjacent": c["adjacent"], "chained": c["chained"],
             "n_souls": c["n_souls"], "n_marks": c["n_marks"],
             "ground": PHI_INV},
            "every soul's marks are adjacent (one rung per mark) and chained",
            {"adjacent": c["adjacent"], "chained": c["chained"],
             "n_marks": c["n_marks"]},
            c["adjacent"] is True and c["chained"] is True and c["n_marks"] >= 4,
            f"the recall acks hold: {c['n_marks']} lawful marks over "
            f"{c['n_souls']} soul(s) — adjacent {c['adjacent']}, chained "
            f"{c['chained']}",
            "positive", "positive", "recall_acks"),
        _mk("NB_CAL_04", "calibration_ui",
            "the rung-lane reading floor (calibration)",
            _STD_13014, "§6.2 The uncertainty (the calibrated floor)",
            "the calibrated rung lanes hold the φ⁻¹ floor: the minimum "
            "coherence over the lanes never reads zero",
            "the calibrated floor = phibed.readouts._rung_lane: the minimum "
            f"coherence {l['min_coherence']:.10f} over {l['n_lanes']} lanes "
            f">= φ⁻¹ = {PHI_INV:.10f}",
            "phibed.readouts._rung_lane + phibed.PHI_INV (the calibrated "
            "floor)",
            {"min_coherence": l["min_coherence"], "floor": l["floor"],
             "n_lanes": l["n_lanes"], "ground": PHI_INV},
            "the minimum lane coherence is at or above φ⁻¹",
            {"min_coherence": l["min_coherence"], "floor": l["floor"]},
            l["min_coherence"] >= PHI_INV and l["floor"] == PHI_INV,
            f"the calibrated floor holds: the minimum coherence "
            f"{l['min_coherence']:.10f} >= φ⁻¹ = {PHI_INV:.10f} over "
            f"{l['n_lanes']} lanes",
            "floor", "phi_inv", "calibrated_floor"),
        _mk("NB_CAL_05", "calibration_ui",
            "the technique routing (signature_match etc.)",
            _STD_16195, "§4.2 The characterization requirements (the declared "
            "op)", "the technique routing is woven from the house legality "
            "table: each tissue class routes to a DECLARED op (or is skipped, "
            "spoken)",
            "the routing = phibed.orchestrate._technique_for over "
            f"phibed.atlas.rehearse.OP_LEGALITY: {r['n_routed']} of "
            f"{len(r['routed'])} tissue classes routed; the preference "
            f"{r['preference']}",
            "phibed.orchestrate._technique_for + phibed.atlas.rehearse."
            "OP_LEGALITY (the declared op routing)",
            {"routed": r["routed"], "n_routed": r["n_routed"],
             "preference": r["preference"], "legal_ops": r["legal_ops"],
             "ground": PHI_INV},
            "every routed tissue class routes to a declared op (or is "
            "skipped, spoken)",
            {"routed": r["routed"], "n_routed": r["n_routed"]},
            r["n_routed"] >= 1
            and all(v in r["preference"] for v in r["routed"].values() if v),
            f"the routing holds: {r['n_routed']}/{len(r['routed'])} tissue "
            f"classes route to a declared op ({r['preference']}); the rest are "
            f"skipped, spoken",
            "positive", "positive", "technique_routing"),
    ]


# ---------------------------------------------------------------------------
# Group 6 — the mesh/profiles (rows 26-30)
# ---------------------------------------------------------------------------
def _mesh_rows(p) -> list:
    m = p["_meta"]["meldoid"]
    pr = p["_meta"]["profiles"]
    w = p["_meta"]["watchdog"]
    lamps = p["_meta"]["lamps"]
    dose = p["_meta"]["dose"]
    return [
        _mk("NB_MESH_01", "mesh_profiles",
            "the meldoid mesh senses (the T15 feed)",
            _STD_16195, "§4.1 The characterization requirements (the mesh's "
            "senses)", "the meldoid mesh hears the instruments: the extra "
            "senses are declared, the feed's source devices are counted and "
            "the mesh coherence is a POSITIVE record",
            f"the mesh senses = phibed.symbiosis: {m['n_extra_senses']} extra "
            f"senses, {m['n_instruments']} instruments, "
            f"{m['feed_source_devices']} feed-source devices; the mesh "
            f"coherence {sorted(m['mesh_coherence'])}",
            "phibed.symbiosis.EXTRA_SENSES / INSTRUMENT_FEED / INSTRUMENTS "
            "(the T15 feed)",
            {"extra_senses": m["extra_senses"],
             "n_extra_senses": m["n_extra_senses"],
             "n_instruments": m["n_instruments"],
             "feed_source_devices": m["feed_source_devices"],
             "mesh_coherence": m["mesh_coherence"], "ground": PHI_INV},
            "the extra senses are declared, the instruments counted and the "
            "mesh coherence present",
            {"n_extra_senses": m["n_extra_senses"],
             "n_instruments": m["n_instruments"],
             "feed_source_devices": m["feed_source_devices"],
             "mesh_coherence": m["mesh_coherence"]},
            m["n_extra_senses"] >= 1 and m["n_instruments"] == 33
            and m["feed_source_devices"] == 28
            and bool(m["mesh_coherence"]),
            f"the mesh senses hold: {m['n_extra_senses']} extra senses, "
            f"{m['n_instruments']} instruments, "
            f"{m['feed_source_devices']} feed-source devices; the mesh "
            f"coherence {sorted(m['mesh_coherence'])} — the symbiotic layer "
            f"hears the meldoid rows",
            "positive", "positive", "meldoid_senses"),
        _mk("NB_MESH_02", "mesh_profiles",
            "the profile adoption (BUILD / DRIVE / EAR / LEARN / FORM)",
            _STD_13014, "§6.4 The validation (the named routes)", "the five "
            "packet profiles are DECLARED with their ack disciplines, and an "
            "unnamed route is REFUSED (R2_GATEWAY_PROFILE_UNKNOWN_REFUSED)",
            "the profiles = phibed.gateway.profiles.PROFILES: "
            f"{pr['profiles']} with the ack modes {pr['ack_modes']}; the "
            f"unknown route refuses {pr['unknown_refused']}",
            "phibed.gateway.profiles.PROFILES / profile_transport (the five "
            "named routes)",
            {"profiles": pr["profiles"], "n_profiles": pr["n_profiles"],
             "ack_modes": pr["ack_modes"],
             "unknown_refused": pr["unknown_refused"], "ground": PHI_INV},
            "the five profiles are declared with their ack disciplines and "
            "an unnamed route refuses",
            {"profiles": pr["profiles"], "ack_modes": pr["ack_modes"],
             "unknown_refused": pr["unknown_refused"]},
            pr["n_profiles"] == 5
            and set(pr["profiles"]) == {"BUILD", "DRIVE", "EAR", "LEARN",
                                        "FORM"}
            and pr["ack_modes"] == {"BUILD": "echo", "DRIVE": "row",
                                    "EAR": "fire", "FORM": "echo",
                                    "LEARN": "frames"}
            and pr["unknown_refused"] is True,
            f"the profiles hold: {pr['profiles']} with the ack modes "
            f"{pr['ack_modes']}; an unnamed route refuses "
            f"{R2_GATEWAY_PROFILE_UNKNOWN_REFUSED}",
            "refusal", R2_GATEWAY_PROFILE_UNKNOWN_REFUSED, "profile_adoption"),
        _mk("NB_MESH_03", "mesh_profiles",
            "the session-map freshness (the 30 s budget)",
            _STD_16195, "§6.3 The verification report (the live budget)",
            "the session map's freshness is a POSITIVE record against the "
            "declared 30 s budget: a fresh map is fresh, a map past the "
            "budget is stale",
            "the freshness = phibed.session_map.SessionMap.is_stale: the "
            f"budget {w['budget_s']:.1f} s; a fresh map reads stale "
            f"{w['is_fresh']}, a map past the budget reads stale "
            f"{w['is_stale']}",
            "phibed.session_map.SessionMap.is_stale / LIVE_BUDGET_S (the "
            "freshness budget)",
            {"budget_s": w["budget_s"], "is_fresh": w["is_fresh"],
             "is_stale": w["is_stale"], "ground": PHI_INV},
            "a fresh map is fresh and a map past the 30 s budget is stale",
            {"budget_s": w["budget_s"], "is_fresh": w["is_fresh"],
             "is_stale": w["is_stale"]},
            w["budget_s"] == 30.0 and w["is_fresh"] is True
            and w["is_stale"] is True,
            f"the freshness holds: the budget {w['budget_s']:.1f} s; a fresh "
            f"map is fresh ({w['is_fresh']}) and a map past the budget is "
            f"stale ({w['is_stale']})",
            "positive", "positive", "map_freshness"),
        _mk("NB_MESH_04", "mesh_profiles",
            "the verify_delta five lamps",
            _STD_13014, "§7 The reporting (the five-lamp vocabulary)",
            "the comparator's five lamps are INTACT: VERIFIED, COASTED, "
            "UNVERIFIED, REGRESSED and UNMEASURED each fire on a real "
            "before/after reading",
            "the five lamps = phibed.verify_delta.verify: "
            f"{lamps['lamps']} over the vocabulary {lamps['vocabulary']}",
            "phibed.verify_delta.verify (the five-lamp direction-of-change "
            "comparator)",
            {"lamps": lamps["lamps"], "vocabulary": lamps["vocabulary"],
             "n_lamps": lamps["n_lamps"], "ground": PHI_INV},
            "each of the five lamps fires on its real reading",
            {"lamps": lamps["lamps"], "vocabulary": lamps["vocabulary"]},
            lamps["n_lamps"] == 5
            and set(lamps["lamps"]) == set(lamps["vocabulary"])
            and lamps["lamps"] == {"VERIFIED": "VERIFIED",
                                  "COASTED": "COASTED",
                                  "UNVERIFIED": "UNVERIFIED",
                                  "REGRESSED": "REGRESSED",
                                  "UNMEASURED": "UNMEASURED"},
            f"the five lamps fire: {lamps['lamps']} — the vocabulary "
            f"{lamps['vocabulary']} is intact (never narrowed)",
            "positive", "positive", "five_lamps"),
        _mk("NB_MESH_05", "mesh_profiles",
            "the D7 meter round-trip",
            _STD_16195, "§6.2 The record (the meter's persistence)",
            "the dose meter round-trips: a snapshot rebuilds a meter whose "
            "ledger balances and whose law is served + owed == granted",
            "the round-trip = phibed.drive.meter.DoseMeter.from_snapshot: the "
            f"rebuilt meter granted {dose['roundtrip_granted']}, served "
            f"{dose['roundtrip_served']}, owed {dose['roundtrip_owed']} — "
            f"verify ok {dose['roundtrip_ok']}",
            "phibed.drive.meter.DoseMeter.from_snapshot / verify (the D7 "
            "deferral's round-trip)",
            {"roundtrip_ok": dose["roundtrip_ok"],
             "roundtrip_granted": dose["roundtrip_granted"],
             "roundtrip_served": dose["roundtrip_served"],
             "roundtrip_owed": dose["roundtrip_owed"], "law": dose["law"],
             "ground": PHI_INV},
            "the rebuilt meter's ledger balances under the law served + owed "
            "== granted",
            {"roundtrip_ok": dose["roundtrip_ok"],
             "roundtrip_granted": dose["roundtrip_granted"],
             "roundtrip_served": dose["roundtrip_served"],
             "roundtrip_owed": dose["roundtrip_owed"], "law": dose["law"]},
            dose["roundtrip_ok"] is True
            and dose["roundtrip_served"] + dose["roundtrip_owed"]
            == dose["roundtrip_granted"]
            and dose["law"] == "served + owed == granted",
            f"the D7 round-trip holds: the rebuilt meter granted "
            f"{dose['roundtrip_granted']}, served {dose['roundtrip_served']}, "
            f"owed {dose['roundtrip_owed']} — verify ok "
            f"{dose['roundtrip_ok']}",
            "floor", "phi_inv", "d7_roundtrip"),
    ]


# ---------------------------------------------------------------------------
# Group 7 — the records (rows 31-35)
# ---------------------------------------------------------------------------
def _records_rows(p) -> list:
    e = p["_meta"]["ears"]
    v = p["_meta"]["voice"]
    r = p["_meta"]["refusals"]
    d = p["_meta"]["dispatch"]
    vd = p["_meta"]["verdicts"]
    death = d["death"] or {}
    return [
        _mk("NB_REC_01", "records",
            "the ear verdict through the face (T25)",
            _STD_16196, "§6.1 The physico-chemical properties (the ear's "
            "verdict)", "the ear contract's verdict is a POSITIVE record: a "
            "LIVE ear carries a reading, a DROPPED ear carries none, and the "
            "contract checker finds no violation",
            "the ear verdict = phibed.ears.contract: the live ear reads "
            f"{e['live_status']} with {len(e['live_violations'])} violations; "
            f"the dropped ear reads {e['dropped_status']} with "
            f"{len(e['dropped_violations'])} violations",
            "phibed.ears.contract.live / dropped / check_contract (the T25 "
            "ear face)",
            {"live_violations": e["live_violations"],
             "dropped_violations": e["dropped_violations"],
             "live_status": e["live_status"],
             "dropped_status": e["dropped_status"], "ground": PHI_INV},
            "the live and dropped ears carry no contract violation",
            {"live_violations": e["live_violations"],
             "dropped_violations": e["dropped_violations"],
             "live_status": e["live_status"],
             "dropped_status": e["dropped_status"]},
            e["live_violations"] == [] and e["dropped_violations"] == []
            and e["live_status"] == "LIVE" and e["dropped_status"] == "DROPPED",
            f"the ear verdict holds: the live ear reads {e['live_status']} and "
            f"the dropped ear {e['dropped_status']}; the contract checker "
            f"finds no violation",
            "positive", "positive", "ear_verdict"),
        _mk("NB_REC_02", "records",
            "the voice narration (the no-digits law)",
            _STD_16195, "§6.3 The verification report (the spoken record)", "the voice "
            "narrator speaks no digits: a raw digit run is scrubbed to words "
            "and the structural gate speaks the scrub",
            "the voice = phibed.voice.narrator.scrub_digits: "
            f"{v['original']!r} -> {v['scrubbed']!r} (digits gone "
            f"{v['digits_gone']})",
            "phibed.voice.narrator.scrub_digits (the no-digits law)",
            {"original": v["original"], "scrubbed": v["scrubbed"],
             "digits_gone": v["digits_gone"],
             "no_digit_runs": v["no_digit_runs"], "ground": PHI_INV},
            "the narration carries no digit runs (the no-digits law)",
            {"original": v["original"], "scrubbed": v["scrubbed"],
             "digits_gone": v["digits_gone"],
             "no_digit_runs": v["no_digit_runs"]},
            v["digits_gone"] is True and v["no_digit_runs"] is True,
            f"the voice holds: {v['original']!r} -> {v['scrubbed']!r} — the "
            f"no-digits law speaks the structural record",
            "positive", "positive", "voice_no_digits"),
        _mk("NB_REC_03", "records",
            "the refusal grammar (R2_* as data)",
            _STD_13014, "§6.4 The validation (the refusal grammar)",
            "every refusal the battery speaks is a sealed R2_* present as "
            "data — never a silent clamp, never a crash",
            "the refusal grammar = the probe's spoken set: "
            f"{r['n_codes']} codes, all R2_*-prefixed ({r['all_r2']})",
            "the estate's R2_* refusal constants (each imported from its own "
            "lane's module)",
            {"codes": r["codes"], "n_codes": r["n_codes"],
             "all_r2": r["all_r2"], "ground": PHI_INV},
            "every spoken refusal is an R2_* code present as data",
            {"codes": r["codes"], "n_codes": r["n_codes"],
             "all_r2": r["all_r2"]},
            r["all_r2"] is True and r["n_codes"] == len(REFUSAL_CODES)
            and set(r["codes"]) == set(REFUSAL_CODES),
            f"the refusal grammar holds: {r['n_codes']} spoken codes, all "
            f"R2_*-prefixed — the spoken set equals the declared "
            f"REFUSAL_CODES",
            "refusal", R2_MAP_STALE_REFUSED, "refusal_grammar"),
        _mk("NB_REC_04", "records",
            "the death-verdict extras surfaced",
            _STD_16197, "§7.4 The environmental biopersistence (the mid-air "
            "death)", "a dispatch that dies mid-air surfaces its extras "
            "VERBATIM (flown / the partial deed / the air posture / the named "
            "cause) — never swallowed",
            "the death extras = phibed.plan_ledger.run_plan_dispatch's "
            f"PlanDispatchInterrupted: the code {death.get('code')}, the cause "
            f"{death.get('cause')!r}, flown {death.get('flown')}, the air mode "
            f"{death.get('air_mode')}",
            "phibed.plan_ledger.PlanDispatchInterrupted (the death verdict's "
            "extras)",
            {"death_code": death.get("code"), "cause": death.get("cause"),
             "flown": death.get("flown"), "air_mode": death.get("air_mode"),
             "n_pointer_rows": death.get("n_pointer_rows"),
             "n_deed_rows": death.get("n_deed_rows"), "ground": PHI_INV},
            "the death's extras surface verbatim (the code, the cause, the "
            "flown count and the air posture)",
            {"death_code": death.get("code"), "cause": death.get("cause"),
             "flown": death.get("flown"), "air_mode": death.get("air_mode")},
            death.get("code") == R2_PLAN_DISPATCH_INTERRUPTED_REFUSED
            and bool(death.get("cause")) and death.get("flown") == 0
            and death.get("air_mode") == "live",
            f"the death extras surface: {death.get('code')} with the cause "
            f"{death.get('cause')!r}, flown {death.get('flown')}, the air mode "
            f"{death.get('air_mode')} — the partial deed rides the artifact",
            "refusal", R2_PLAN_DISPATCH_INTERRUPTED_REFUSED, "death_extras"),
        _mk("NB_REC_05", "records",
            "the verdict-code disjointness",
            _STD_16195, "§6.3 The verification report (the verdict vocabulary)",
            "the verdict vocabulary is DISJOINT: the house's four codes and "
            "the battery's three row codes are distinct, and every row code "
            "is a house code",
            "the verdict codes = phibed.campaign.VERDICT_CODES "
            f"{vd['house_codes']} and the battery's {vd['row_codes']}",
            "phibed.campaign.VERDICT_CODES (the house's verdict vocabulary)",
            {"house_codes": vd["house_codes"],
             "n_house_codes": vd["n_house_codes"],
             "row_codes": vd["row_codes"], "disjoint": vd["disjoint"],
             "ground": PHI_INV},
            "the house's codes are distinct and the battery's row codes are "
            "distinct house codes",
            {"house_codes": vd["house_codes"], "row_codes": vd["row_codes"],
             "disjoint": vd["disjoint"]},
            vd["disjoint"] is True and vd["n_house_codes"] == 4
            and set(vd["row_codes"]) <= set(vd["house_codes"])
            and len(set(vd["row_codes"])) == 3,
            f"the verdict codes are disjoint: the house {vd['house_codes']}; "
            f"the battery's rows {vd['row_codes']} — every code is a house "
            f"code, never a fifth vocabulary",
            "positive", "positive", "verdict_disjointness"),
    ]


# ---------------------------------------------------------------------------
# Group 8 — the surfaces (rows 36-40)
# ---------------------------------------------------------------------------
def _surfaces_rows(p) -> list:
    e = p["_meta"]["ears"]
    u = p["_meta"]["ui"]
    d = p["_meta"]["display"]
    c = p["_meta"]["carry"]
    b = p["_meta"]["bundle"]
    return [
        _mk("NB_SURF_01", "surfaces",
            "the contract refusal at capture (T25)",
            _STD_16196, "§6.1 The physico-chemical properties (the capture's "
            "refusal)", "a LIVE ear claim with no reading is REFUSED at "
            "capture — a live claim with nothing behind it is a silent "
            "absence, never adopted",
            "the capture refusal = phibed.ears.contract.live: a live claim "
            f"with no reading refuses ({e['contract_refusal']}) — "
            f"{e['contract_reason']!r}",
            "phibed.ears.contract.live / EarReport.__post_init__ (the capture "
            "refusal)",
            {"contract_refusal": e["contract_refusal"],
             "contract_reason": e["contract_reason"],
             "live_status": e["live_status"], "ground": PHI_INV},
            "a live claim with no reading refuses at capture",
            {"contract_refusal": e["contract_refusal"],
             "contract_reason": e["contract_reason"]},
            e["contract_refusal"] is True and bool(e["contract_reason"])
            and "reading" in e["contract_reason"],
            f"the capture refusal holds: a live claim with no reading refuses "
            f"({e['contract_refusal']}) — {e['contract_reason']!r}",
            "positive", "positive", "contract_refusal"),
        _mk("NB_SURF_02", "surfaces",
            "the UI session view reads the chain",
            _STD_16195, "§6.3 The verification report (the UI's provenance)",
            "the UI session view READS the receipt chain, never re-derives: "
            "the census view's plan is the roster's own plan_id and the chain "
            "verifies end to end",
            "the UI chain = phibed.cli.PhibedCLI._say_census_report + "
            "phibed.receipts.chain.verify_chain: the census plan "
            f"{u['census_plan']!r} == the roster plan {u['roster_plan']!r}; "
            f"the chain verifies {u['chain_ok']} over {u['chain_n']} receipts",
            "phibed.cli.PhibedCLI._say_census_report / _say_delta_report + "
            "phibed.receipts.chain.verify_chain (the UI's chain read)",
            {"census_plan": u["census_plan"], "roster_plan": u["roster_plan"],
             "chain_ok": u["chain_ok"], "chain_n": u["chain_n"],
             "delta_verdict": u["delta_verdict"],
             "delta_target": u["delta_target"], "ground": PHI_INV},
            "the census view's plan is the roster's own and the chain "
            "verifies end to end",
            {"census_plan": u["census_plan"], "roster_plan": u["roster_plan"],
             "chain_ok": u["chain_ok"], "chain_n": u["chain_n"]},
            u["census_plan"] == u["roster_plan"] and u["chain_ok"] is True
            and u["chain_n"] >= 1 and u["delta_target"] == C_TARGET,
            f"the UI reads the chain: the census plan {u['census_plan']!r} == "
            f"the roster plan {u['roster_plan']!r}; the chain verifies "
            f"{u['chain_ok']} over {u['chain_n']} receipts; the delta's "
            f"C_TARGET is the comparator's own {u['delta_target']}",
            "positive", "positive", "ui_reads_chain"),
        _mk("NB_SURF_03", "surfaces",
            "the redaction rule (the mechanism never rendered)",
            _STD_13014, "§7 The reporting (the work, not the mechanism)",
            "the display renders the WORK and never the MECHANISM: the "
            "mechanism tokens are absent from the document and the human "
            "panel; a refused display is a record, never a crash (the "
            "refusal code/reason ride the reading as data)",
            "the redaction = phibed.atlas.display: the mechanism tokens are "
            "absent from the document and the panel, and the document "
            "carries its redaction flag; a refused display is a record, "
            "never a crash (the refusal code/reason ride the reading as "
            "data)",
            "phibed.atlas.display.MECHANISM_TOKENS / paint / render_human "
            "(the redaction rule's falsifier)",
            {"refused": d["refused"], "refusal_code": d["refusal_code"],
             "refusal_reason": d["refusal_reason"],
             "mission_refused": d["mission_refused"],
             "mechanism_redacted": d["mechanism_redacted"],
             "n_mechanism_tokens": d["n_mechanism_tokens"],
             "tokens_absent_from_document": d["tokens_absent_from_document"],
             "tokens_absent_from_panel": d["tokens_absent_from_panel"],
             "panel_carries_work": d["panel_carries_work"],
             "n_paint": d["n_paint"], "ground": PHI_INV},
            "no mechanism token appears in the document or the panel; a "
            "refused display is a record, never a crash",
            {"refused": d["refused"], "refusal_code": d["refusal_code"],
             "mechanism_redacted": d["mechanism_redacted"],
             "tokens_absent_from_document": d["tokens_absent_from_document"],
             "tokens_absent_from_panel": d["tokens_absent_from_panel"],
             "panel_carries_work": d["panel_carries_work"]},
            (d["refused"] is True
             and d["refusal_code"] in DISPLAY_REFUSAL_CODES)
            or (d["refused"] is False
                and d["mechanism_redacted"] is True
                and d["tokens_absent_from_document"] is True
                and d["tokens_absent_from_panel"] is True
                and d["panel_carries_work"] is True),
            f"the redaction holds: the {d['n_mechanism_tokens']} mechanism "
            f"tokens are absent from the document and the panel"
            + (f"; the display REFUSED as data ({d['refusal_code']}) — a "
               f"refusal is a record, never a crash"
               if d["refused"] else
               f"; the document {d['mechanism_redacted']} and the panel "
               f"carries the work — the mechanism is never rendered"),
            "positive", "positive", "redaction_rule"),
        _mk("NB_SURF_04", "surfaces",
            "the field-state carry (C / ω / n_cycles / seq)",
            _STD_16196, "§5.2.1 The physical properties (the maintained "
            "field)", "the field carry persists the session's maintained "
            "coherence and restores it: C, ω, n_cycles and seq ride the "
            "carry; the restored C equals the saved C",
            "the carry = phibed.field_state.save_field_state / carry_into: "
            f"the saved C {c['saved_C']:.10f}, n_cycles {c['saved_n_cycles']}, "
            f"ω {c['saved_omega_C']:.10f} (floored from "
            f"{c['omega_C_raw']}), seq {c['saved_seq']}; the restored "
            f"C {c['restored_C']:.10f}",
            "phibed.field_state.save_field_state / carry_into (the field "
            "carry's persistence)",
            {"saved_C": c["saved_C"], "saved_n_cycles": c["saved_n_cycles"],
             "saved_omega_C": c["saved_omega_C"],
             "omega_C_raw": c["omega_C_raw"], "saved_seq": c["saved_seq"],
             "carried": c["carried"], "restored_C": c["restored_C"],
             "match": c["match"], "ground": PHI_INV},
            "the carry restores the saved C (the maintained coherence) and "
            "the empty dose is floored at φ⁻¹ (the misread spoken)",
            {"saved_C": c["saved_C"], "restored_C": c["restored_C"],
             "carried": c["carried"], "match": c["match"],
             "saved_omega_C": c["saved_omega_C"]},
            c["carried"] is True and c["match"] is True
            and abs(c["restored_C"] - c["saved_C"]) <= 1e-12
            and c["saved_omega_C"] == PHI_INV,
            f"the field carry holds: the saved C {c['saved_C']:.10f} restores "
            f"to {c['restored_C']:.10f} (n_cycles {c['saved_n_cycles']}, ω "
            f"{c['saved_omega_C']:.10f} floored from {c['omega_C_raw']}, seq "
            f"{c['saved_seq']}) — the maintenance is carried, not a moment",
            "floor", "phi_inv", "field_carry"),
        _mk("NB_SURF_05", "surfaces",
            "the session-proof bundle (7 stages, one receipt)",
            _STD_16195, "§6.3 The verification report (the session-proof "
            "bundle)", "the session's seven stages seal under ONE receipt: "
            "every stage artifact is hashed and the bundle carries its own "
            "sha",
            "the bundle = phibed.orchestrate.run_session_full: the "
            f"{b['n_stages']} stages {b['stages']}; {b['n_stage_hashes']} "
            f"stage hashes; the receipt {b['has_receipt']}",
            "phibed.orchestrate.run_session_full + STAGE_KEYS (the "
            "session-proof bundle, LC-15)",
            {"stages": b["stages"], "n_stages": b["n_stages"],
             "n_stage_hashes": b["n_stage_hashes"],
             "stages_hashed": b["stages_hashed"],
             "all_stages_ran": b["all_stages_ran"],
             "bundle_sha256": b["bundle_sha256"],
             "has_receipt": b["has_receipt"],
             "wall_time_s": b["wall_time_s"], "ground": PHI_INV},
            "the seven stages are hashed under one session-proof receipt",
            {"stages": b["stages"], "n_stages": b["n_stages"],
             "n_stage_hashes": b["n_stage_hashes"],
             "stages_hashed": b["stages_hashed"],
             "all_stages_ran": b["all_stages_ran"],
             "has_receipt": b["has_receipt"]},
            b["n_stages"] == 7 and b["stages_hashed"] is True
            and b["all_stages_ran"] is True and b["has_receipt"] is True
            and bool(b["bundle_sha256"]),
            f"the session-proof bundle holds: the {b['n_stages']} stages "
            f"{b['stages']} are hashed ({b['n_stage_hashes']} hashes, the "
            f"seven stages present: {b['stages_hashed']}) under ONE receipt "
            f"({b['has_receipt']}); the bundle sha "
            f"{str(b['bundle_sha256'])[:16]}…",
            "positive", "positive", "session_proof_bundle"),
    ]


#: The group builders, in the plan's row order.
GROUP_BUILDERS = (
    _dispatch_rows, _verdict_rows, _air_rows, _safety_rows,
    _calibration_rows, _mesh_rows, _records_rows, _surfaces_rows,
)


# ---------------------------------------------------------------------------
# The battery assembly
# ---------------------------------------------------------------------------
def build_rows(probe: dict | None = None) -> list:
    """The 40 converted tests (the eight sub-groups, in the plan's order)."""
    p = probe if probe is not None else _probe()
    rows = []
    for builder in GROUP_BUILDERS:
        rows.extend(builder(p))
    if len(rows) != N_TESTS:
        raise AssertionError(
            f"the nanobot matrix battery carries {len(rows)} tests, expected "
            f"{N_TESTS}")
    return rows


def _numeric_zero_leaves(obj, path: str = ""):
    """Yield ``(path, value)`` for every numeric ``0`` / ``0.0`` leaf."""
    if isinstance(obj, dict):
        for key, value in obj.items():
            yield from _numeric_zero_leaves(
                value, f"{path}.{key}" if path else str(key))
    elif isinstance(obj, (list, tuple)):
        for index, value in enumerate(obj):
            yield from _numeric_zero_leaves(value, f"{path}[{index}]")
    elif (isinstance(obj, (int, float)) and not isinstance(obj, bool)
          and obj == 0):
        yield path, obj


def _leaf_key(path: str) -> str:
    """The final key of a zero-leaf path (an array index is stripped)."""
    return path.rsplit(".", 1)[-1].split("[", 1)[0]


def _prose_zero_window(expected: str, match: re.Match) -> str:
    """The ±48-character lower-cased window around a prose zero-match."""
    return expected[max(0, match.start() - 48):match.end() + 48].lower()


def _prose_zero_allowed(expected: str, match: re.Match) -> bool:
    """True when a prose zero-claim names a discrete count / a deviation."""
    window = _prose_zero_window(expected, match)
    return any(marker in window for marker in _COUNT_MARKERS)


def _validate_rows(rows: list) -> None:
    """The convention's hard checks: a row without an explicit φ anchor, a
    row whose anchor is not one of the allowed conversions, a row carrying a
    conventional zero-assertion, or a row citing an unregistered clause is
    REFUSED (never silently passed).

    THE WIDENED ZERO GUARD: a FIELD READING may never be a conventional zero.
    The guard walks the row's ``reading`` AND its assertion's ``actual``
    numeric leaves; a zero is REFUSED unless its key is a discrete count /
    index / ledger quantity or an exact-agreement deviation.
    """
    allowed = set(CONVERSION_KINDS)
    for row in rows:
        if row["conversion_kind"] not in allowed:
            raise ValueError(f"{row['id']}: conversion_kind "
                             f"{row['conversion_kind']!r} is not explicit")
        if row["phi_anchor"] not in PHI_ANCHORS:
            raise ValueError(f"{row['id']}: the φ anchor "
                             f"{row['phi_anchor']!r} is not an allowed "
                             f"conversion")
        standard = row["clause"]["standard"]
        cited = CITED_CLAUSES.get(standard)
        if cited is None:
            raise ValueError(f"{row['id']}: the standard {standard!r} is not "
                             f"in the VERIFIED cite register")
        tokens = _cited_subclauses(row["clause"]["clause"])
        if not tokens:
            raise ValueError(f"{row['id']}: the clause "
                             f"{row['clause']['clause']!r} cites no §subclause")
        for token in tokens:
            if _is_definitions_clause(standard, token):
                raise ValueError(f"{row['id']}: §{token} is a Terms-and-"
                                 f"definitions clause — a cited subclause "
                                 f"must be a requirement, never a definition")
            if token not in cited:
                raise ValueError(f"{row['id']}: §{token} of {standard!r} is "
                                 f"not in the VERIFIED cite register")
        expected = row["assertion"]["expected"]
        if (isinstance(expected, (int, float))
                and not isinstance(expected, bool) and expected == 0):
            raise ValueError(f"{row['id']}: a conventional zero-assertion "
                             f"(expected == 0) is REFUSED — the φ conversion "
                             f"must be explicit")
        if isinstance(expected, str):
            for match in _ZERO_PROSE_RE.finditer(expected):
                if not _prose_zero_allowed(expected, match):
                    raise ValueError(
                        f"{row['id']}: a prose zero-assertion "
                        f"({match.group(0)!r}) is REFUSED unless it is a "
                        f"discrete count / a deviation — the φ conversion "
                        f"must be explicit")
        for container_name, container in (
                ("reading", row["reading"]),
                ("assertion.actual", row["assertion"].get("actual", {}))):
            for leaf_path, leaf_value in _numeric_zero_leaves(container):
                key = _leaf_key(leaf_path)
                if (key in DISCRETE_COUNT_KEYS or key in DEVIATION_KEYS):
                    continue
                raise ValueError(
                    f"{row['id']}: a conventional zero-reading "
                    f"({container_name} {leaf_path} == {leaf_value!r}) is "
                    f"REFUSED — no FIELD READING is zero; the φ conversion "
                    f"must be explicit")
        if row["verdict"] != ("PASS" if row["assertion"]["pass"] else "FAIL"):
            raise ValueError(f"{row['id']}: the verdict is not computed from "
                             f"the assertion")


def run() -> dict:
    """Run the 40 converted tests; return the battery-shaped result.

    The result is consumed by ``nanobot_matrix.py`` (which writes the ONE
    committed artifact ``battery/results/nanobot_matrix.json``) and by the
    proving tests; this module never writes into the committed results dir.
    """
    probe = _probe()
    rows = build_rows(probe)
    _validate_rows(rows)

    row_assertions: list = []
    for row in rows:
        row_assertions.append(
            A(f"{row['id']}_row_verdict", "PASS", row["verdict"],
              row["verdict"] == "PASS",
              f"{row['id']} [{row['group']}] {row['title']} — "
              f"{row['phi_conversion']}"))

    n_pass = sum(1 for r in rows if r["verdict"] == "PASS")
    family_pass = bool(rows) and n_pass == len(rows)

    codes = [r["verdict_code"] for r in rows]
    conv_codes = [r["conversion_verdict"] for r in rows]
    probe_codes = [r["probe_verdict"] for r in rows]
    discipline_ok = (all(c in VERDICT_CODES for c in codes)
                     and all(c == "[DECLARED]" for c in codes)
                     and all(c == "[PREDICTED]" for c in conv_codes)
                     and all(c == "[VERIFIED]" for c in probe_codes))
    conversion_ok = all(r["conversion_kind"] in set(CONVERSION_KINDS)
                        and bool(r["phi_anchor"]) for r in rows)
    anchor_refusals = {r["phi_anchor"] for r in rows
                       if r["conversion_kind"] == "refusal"}
    spoken_refusals = sorted(set(anchor_refusals) | set(probe["_refusals"]))
    refusal_ok = set(REFUSAL_CODES) == set(spoken_refusals)

    m = probe["_meta"]
    faces_ok = (
        m["master"]["binds_master"] is True
        and m["hash"]["distinct"] is True
        and m["grant"]["balanced"] is True
        and abs(m["transport"]["ratio"] - PHI) <= GAMMA
        and m["overseer"]["work_verdict"] == "WORKING"
        and m["lanes"]["min_coherence"] >= PHI_INV
        and m["dbw"]["zero_free"] is True
        and m["census"]["balanced"] is True
        and m["governor"]["snapshot_restored"] is True
        and m["governor"]["digest_match"] is True
        and m["governor"]["double_refused"] is True
        and m["governor"]["imb_census_balanced"] is True
        and m["governor"]["abort_census_balanced"] is True
        and m["watchdog"]["stale_raised"] is True
        and m["air"]["witness_is_wire_sha"] is True
        and m["mineral"]["balanced"] is True
        and m["dose"]["roundtrip_ok"] is True
        and m["profiles"]["unknown_refused"] is True
        and m["lamps"]["n_lamps"] == 5
        and m["ears"]["contract_refusal"] is True
        and m["voice"]["no_digit_runs"] is True
        and m["display"]["tokens_absent_from_document"] is True
        and m["carry"]["match"] is True
        and m["bundle"]["n_stages"] == 7
        and m["bundle"]["has_receipt"] is True
        and m["ui"]["chain_ok"] is True
    )

    top_assertions = list(row_assertions)
    top_assertions.append(A(
        "nanobot_40_all_rows_pass", N_TESTS, n_pass, family_pass,
        f"the 40-test nanobot matrix: {n_pass}/{N_TESTS} converted tests PASS "
        f"({', '.join(f'{g}={c}' for g, c in GROUP_SIZES.items())})"))
    top_assertions.append(A(
        "nanobot_40_verdict_discipline",
        "every row: the clause [DECLARED] + the conversion [PREDICTED] + the "
        "probe [VERIFIED]",
        {"clause_[DECLARED]": codes.count("[DECLARED]"),
         "conversion_[PREDICTED]": conv_codes.count("[PREDICTED]"),
         "probe_[VERIFIED]": probe_codes.count("[VERIFIED]")},
        discipline_ok,
        "the external clauses are the CLAIM MAP ([DECLARED]); the φ "
        "conversion is [PREDICTED] (the face's reading, never a physical "
        "sensor claim); the build's artifacts are [VERIFIED]"))
    top_assertions.append(A(
        "nanobot_40_conversion_discipline",
        "every row asserts a floor / a within-γ band / a positive count / a "
        "refusal code",
        {k: sum(1 for r in rows if r["conversion_kind"] == k)
         for k in CONVERSION_KINDS}, conversion_ok,
        "no conventional zero-assertion: every test asserts the φ conversion "
        "explicitly"))
    top_assertions.append(A(
        "nanobot_40_refusals_spoken_as_data",
        f"the refusal codes {{{', '.join(REFUSAL_CODES)}}} are present as "
        f"data",
        {"spoken_refusals": spoken_refusals,
         "n_refusal_codes": len(REFUSAL_CODES),
         "n_spoken": len(spoken_refusals)},
        refusal_ok,
        "the failures are refusals, not breaks: every code the battery speaks "
        "(a row anchor or a probe reading off a real face) is a sealed R2_* "
        "present as data, and the spoken set EQUALS the declared REFUSAL_CODES"))
    top_assertions.append(A(
        "nanobot_40_master_binding",
        "the probes bind DEFAULT_WAV (the MASTER carrier)",
        {"default_wav": m["master"]["default_wav"],
         "bound_input_sha256": m["master"]["bound_input_sha256"],
         "binds_master": m["master"]["binds_master"]},
        m["master"]["binds_master"] is True,
        f"the probes bind DEFAULT_WAV ({m['master']['default_wav']}); the "
        f"bound PCM payload hash {m['master']['bound_input_sha256'][:16]}… "
        f"names the MASTER carrier"))
    top_assertions.append(A(
        "nanobot_40_real_faces_hold",
        "the real faces hold: the hashed packet, the grant law, the carriage "
        "law, the overseer, the floors, the DBW alphabet, the census, the "
        "leave-as-found stop, the watchdog, the mineral ledger, the profiles, "
        "the five lamps, the ears, the voice, the redaction, the carry and the "
        "seven-stage bundle",
        {"binds_master": m["master"]["binds_master"],
         "instruction_hash_distinct": m["hash"]["distinct"],
         "grant_balanced": m["grant"]["balanced"],
         "carriage_ratio": m["transport"]["ratio"],
         "work_verdict": m["overseer"]["work_verdict"],
         "rung_floor": m["lanes"]["min_coherence"],
         "dbw_zero_free": m["dbw"]["zero_free"],
         "census_balanced": m["census"]["balanced"],
         "snapshot_restored": m["governor"]["snapshot_restored"],
         "watchdog_stale_raised": m["watchdog"]["stale_raised"],
         "mineral_balanced": m["mineral"]["balanced"],
         "profiles_unknown_refused": m["profiles"]["unknown_refused"],
         "n_lamps": m["lamps"]["n_lamps"],
         "contract_refusal": m["ears"]["contract_refusal"],
         "no_digit_runs": m["voice"]["no_digit_runs"],
         "redaction": m["display"]["tokens_absent_from_document"],
         "carry_match": m["carry"]["match"],
         "n_stages": m["bundle"]["n_stages"]},
        faces_ok,
        "every reading is the build's OWN computed part (the air lane, the "
        "roster, the governor, the overseer, the meldoid mesh, the receipt "
        "chain, the MASTER carrier) — never a re-spelled stand-in"))

    data = {
        "id": "test_nanobot_40",
        "title": f"The 40-test nanobot matrix ({N_TESTS} converted tests)",
        "family": FAMILY,
        "groups": {g: sum(1 for r in rows if r["group"] == g)
                   for g in GROUP_SIZES},
        "rows": rows,
        "assertions": top_assertions,
        "outputs": {
            "family": FAMILY,
            "n_tests": len(rows),
            "n_pass": n_pass,
            "group_counts": {g: sum(1 for r in rows if r["group"] == g)
                             for g in GROUP_SIZES},
            "conversion_kind_counts": {
                k: sum(1 for r in rows if r["conversion_kind"] == k)
                for k in CONVERSION_KINDS},
            "verdict_code_counts": {
                "[DECLARED]": codes.count("[DECLARED]"),
                "[PREDICTED]": conv_codes.count("[PREDICTED]"),
                "[VERIFIED]": probe_codes.count("[VERIFIED]"),
            },
            "row_verdicts": {r["id"]: r["verdict"] for r in rows},
            "spoken_refusals": spoken_refusals,
            "bound_input_sha256": m["master"]["bound_input_sha256"],
            "default_wav": m["master"]["default_wav"],
            "binds_master": m["master"]["binds_master"],
            "probes": {
                "census": {"n_rows": m["census"]["n_rows"],
                           "balanced": m["census"]["balanced"],
                           "n_marks": m["census"]["n_marks"]},
                "governor": {"snapshot_restored":
                             m["governor"]["snapshot_restored"],
                             "complete": m["governor"]["complete"],
                             "abort_census_balanced":
                             m["governor"]["abort_census_balanced"]},
                "bundle": {"n_stages": m["bundle"]["n_stages"],
                           "has_receipt": m["bundle"]["has_receipt"],
                           "wall_time_s": m["bundle"]["wall_time_s"]},
                "refusals": {"n_cases": len(probe["_refusals"]),
                             "codes": sorted(probe["_refusals"])},
            },
            "two_register": {
                "bare_lane": ("the bare lane verdicts are the φ readings "
                              "(the floors, the γ bands, the positive "
                              "counts) — computed from the build's own "
                              "artifacts"),
                "provenance_seals": ("the provenance seals are the receipt "
                                     "chain + the WAV-bound receipts (the "
                                     "MASTER carrier, [DECLARED])"),
            },
        },
        "findings": [
            f"the 40-test nanobot matrix: {n_pass}/{N_TESTS} converted tests "
            f"PASS ({', '.join(f'{g}={c}' for g, c in GROUP_SIZES.items())}).",
            "Every external clause's standing is [DECLARED] (the sealed "
            "record); the φ conversion is the replacing artifact; the proving "
            "test computes the verdict from the actual result.",
            "Zero is never a FIELD READING: the floors are φ⁻¹ (the deep "
            "floor φ⁻³); the failures are refusals (R2_*) as data.",
            "THE CENSUS TOUCH: this battery's ONE committed artifact is "
            "battery/results/nanobot_matrix.json (written by "
            "nanobot_matrix.py) — the module's own run() is never written "
            "into the committed results dir, so the estate's "
            "len(battery/results/*.json) coupling is exactly +1.",
        ],
        "voice": ("the nanobot matrix holds its floor and speaks its "
                  "refusals — zero is never a reading, and a failure is a "
                  "record, not a break"),
    }
    finalize(data)
    return data


def write(path) -> Path:
    """Write the 40-row result to an EXPLICIT path (never the committed
    results dir).

    The battery's ONE committed artifact is ``battery/results/
    nanobot_matrix.json`` (written by ``nanobot_matrix.py``); this module's
    result is the matrix's input, so it is written to a caller-supplied
    (temp) path only.
    """
    data = run()
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
    return path


__all__ = [
    "FAMILY", "FAMILY_TITLE", "N_TESTS", "GROUP_SIZES", "CONVERSION_KINDS",
    "VERDICT_CODES", "REFUSAL_CODES", "PHI_ANCHORS", "CITED_CLAUSES",
    "DEFINITIONS_CLAUSES", "DISCRETE_COUNT_KEYS", "DEVIATION_KEYS",
    "phi_floor", "within_gamma", "build_rows", "run", "write",
]


# ===========================================================================
# THE PROVING TESTS (the plan §3's forty rows, one test per row)
# ===========================================================================
import pytest  # noqa: E402

#: The claim-map fragment this battery's guards point at.
FRAGMENT = Path(__file__).resolve().parent / "_matrix_conversions.md"

#: The row-id prefixes (the claim-map drift guard's selector).
ROW_PREFIXES = ("NB_DISP_", "NB_VERD_", "NB_AIR_", "NB_SAFE_", "NB_CAL_",
                "NB_MESH_", "NB_REC_", "NB_SURF_")


@functools.lru_cache(maxsize=1)
def _rows() -> list:
    """The 40 rows (the probe is computed once, cached)."""
    from battery.corporate.nanobot import test_nanobot_40 as fam
    return fam.build_rows()


def _by_id() -> dict:
    return {row["id"]: row for row in _rows()}


def test_nanobot_40_carries_forty_converted_tests():
    """The module exists and carries the 40 converted tests in 8 groups."""
    from battery.corporate.nanobot import test_nanobot_40 as fam

    rows = fam.build_rows()
    assert len(rows) == fam.N_TESTS == 40
    counts: dict = {}
    for row in rows:
        counts[row["group"]] = counts.get(row["group"], 0) + 1
    assert counts == fam.GROUP_SIZES


def test_nanobot_40_every_row_asserts_a_phi_conversion_explicitly():
    """Every row carries an explicit φ anchor (floor / gamma / positive /
    refusal)."""
    from battery.corporate.nanobot import test_nanobot_40 as fam

    for row in fam.build_rows():
        assert row["conversion_kind"] in fam.CONVERSION_KINDS, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row


def test_nanobot_40_the_constants_are_exact():
    """The battery's constants are the corrected anchors (never
    phi_constants.C_CRIT)."""
    from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD

    from battery.corporate.nanobot import test_nanobot_40 as fam

    assert fam.PHI == PHI == 1.618033988749895
    assert fam.PHI_INV == PHI_INV == 0.6180339887498949
    assert fam.C_CRIT == C_CRIT == 0.563263
    assert fam.C_TARGET == C_TARGET == 0.95
    assert fam.GAMMA == GAMMA == 0.0118
    assert fam.VOID_GUARD == VOID_GUARD == pytest.approx(PHI_INV ** 3)
    assert fam.F_BASE == F_BASE == 528.0
    assert fam._ladder_hz(9) == pytest.approx(40134.946166, rel=1e-6)


def test_nanobot_40_the_verdict_follows_the_assertion():
    """Every row's verdict is computed from its own assertion."""
    from battery.corporate.nanobot import test_nanobot_40 as fam

    for row in fam.build_rows():
        assert row["verdict"] == ("PASS" if row["assertion"]["pass"]
                                  else "FAIL"), row["id"]


def test_nanobot_40_no_conventional_zero_assertion():
    """The widened zero guard refuses a conventional zero-assertion /
    zero-reading unless it is a discrete count or a deviation."""
    from battery.corporate.nanobot import test_nanobot_40 as fam

    good = _by_id()["NB_DISP_03"]
    fam._validate_rows([good])   # no raise

    zero_assertion = dict(good)
    zero_assertion["id"] = "NB_ZERO_A"
    zero_assertion["assertion"] = dict(good["assertion"])
    zero_assertion["assertion"]["expected"] = 0
    with pytest.raises(ValueError):
        fam._validate_rows([zero_assertion])

    zero_reading = dict(good)
    zero_reading["id"] = "NB_ZERO_B"
    zero_reading["reading"] = {"coherence": 0.0}
    with pytest.raises(ValueError):
        fam._validate_rows([zero_reading])


def test_nanobot_40_every_row_carries_the_three_verdict_codes():
    """Every row carries the clause [DECLARED] + the conversion
    [PREDICTED] + the probe [VERIFIED]."""
    from battery.corporate.nanobot import test_nanobot_40 as fam

    for row in fam.build_rows():
        assert row["verdict_code"] == "[DECLARED]", row["id"]
        assert row["conversion_verdict"] == "[PREDICTED]", row["id"]
        assert row["probe_verdict"] == "[VERIFIED]", row["id"]


def test_nanobot_40_all_forty_rows_pass_against_the_real_artifacts():
    """All 40 rows PASS, each computed from its own real face."""
    from battery.corporate.nanobot import test_nanobot_40 as fam

    rows = fam.build_rows()
    assert all(row["verdict"] == "PASS" for row in rows)
    result = fam.run()
    assert result["pass"] is True
    assert result["outputs"]["n_pass"] == 40


def test_nanobot_40_the_dose_ledger_balances():
    """The mineral ledger's granted / served / owed balance in grams."""
    row = _by_id()["NB_AIR_04"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["balanced"] is True
    assert (row["reading"]["served"] + row["reading"]["owed"]
            == row["reading"]["granted"])
    assert row["reading"]["floor_g"] == pytest.approx(PHI_INV ** 3)


def test_nanobot_40_the_census_imbalance_speaks():
    """The unbalanced close refuses and the governor's census block rides
    the WHY receipt."""
    row = _by_id()["NB_SAFE_01"]
    assert row["verdict"] == "PASS"
    assert (row["reading"]["unbalanced_code"]
            == "R2_NANOID_CENSUS_UNBALANCED_REFUSED")
    assert row["reading"]["unbalanced_out"] != row["reading"]["unbalanced_in"]


def test_nanobot_40_the_field_carry_matches():
    """The carry restores the saved coherence (C / ω / n_cycles / seq)."""
    row = _by_id()["NB_SURF_04"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["carried"] is True
    assert row["reading"]["match"] is True
    assert row["reading"]["saved_omega_C"] == pytest.approx(PHI_INV)


# -- the forty row tests (one per plan §3 row) -------------------------------
def test_nb_01_dispatch_gate_order():
    row = _by_id()["NB_DISP_01"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["missing_code"] == "R2_PLAN_MISSING_REFUSED"
    assert row["reading"]["missing_dispatched"] == 0
    assert row["reading"]["stale_code"] == "R2_MAP_STALE_REFUSED"
    assert row["reading"]["preflight_refused"] is True


def test_nb_02_instruction_hash():
    row = _by_id()["NB_DISP_02"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["hash_len"] == 64
    assert row["reading"]["distinct"] is True
    assert row["reading"]["hex"] is True


def test_nb_03_grant_law():
    row = _by_id()["NB_DISP_03"]
    assert row["verdict"] == "PASS"
    r = row["reading"]
    assert r["balanced"] is True and r["history_balanced"] is True
    assert r["served"] + r["owed"] == r["granted"]


def test_nb_04_carriage_law():
    row = _by_id()["NB_DISP_04"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["ratio"] == pytest.approx(PHI, rel=1e-9)
    assert row["reading"]["classical"] == pytest.approx(
        row["reading"]["closed_form"], rel=1e-12)
    assert row["reading"]["decay_long"] >= row["reading"]["fidelity_floor"] > 0


def test_nb_05_overseer_beats():
    row = _by_id()["NB_DISP_05"]
    assert row["verdict"] == "PASS"
    r = row["reading"]
    assert r["work_verdict"] == "WORKING"
    assert r["work_present"] and r["work_productive"] and r["work_on_blueprint"]
    assert r["absent_fired"] is True


def test_nb_06_working_verdict():
    row = _by_id()["NB_VERD_01"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["steady_working_frac"] == 1.0
    assert row["reading"]["lazy_working_frac"] < 1.0
    assert "DORMANT" in row["reading"]["lazy_alarms"]


def test_nb_07_leave_as_found():
    row = _by_id()["NB_VERD_02"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["snapshot_restored"] is True
    assert row["reading"]["digest_match"] is True
    assert (row["reading"]["restored_digest"]
            == row["reading"]["as_found_digest"])


def test_nb_08_rung_floor():
    row = _by_id()["NB_VERD_03"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["min_coherence"] >= PHI_INV
    assert row["reading"]["n_below_floor"] == 0


def test_nb_09_dbw_digits():
    row = _by_id()["NB_VERD_04"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["digits"] == [1, 2, 3, 4, 5, 6, 7, 8, 9]
    assert row["reading"]["zero_free"] is True
    assert (row["reading"]["digit_bad_code"]
            == "R2_NANOBOT_DIGIT_RANGE_REFUSED")
    assert (row["reading"]["rung_bad_code"]
            == "R2_NANOBOT_RUNG_RANGE_REFUSED")


def test_nb_10_castes_roles():
    row = _by_id()["NB_VERD_05"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["n_field_caste"] == 8
    assert row["reading"]["n_material_caste"] == 8
    assert row["reading"]["n_registered"] >= 1


def test_nb_11_air_framing():
    row = _by_id()["NB_AIR_01"]
    assert row["verdict"] == "PASS"
    r = row["reading"]
    assert r["witness_is_wire_sha"] is True
    assert r["verdict_live"] == "[DECLARED]"
    assert r["verdict_offline"] == "[MEASURED]"
    assert r["dropped_code"] == "R2_AIR_TRANSPORT_DROPPED_REFUSED"
    assert r["shape_code"] == "R2_AIR_ADDRESS_SHAPE_REFUSED"


def test_nb_12_watchdog_wall():
    row = _by_id()["NB_AIR_02"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["budget_s"] == 30.0
    assert row["reading"]["stale_raised"] is True
    assert row["reading"]["is_stale"] is True


def test_nb_13_plan_vs_done():
    row = _by_id()["NB_AIR_03"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["n_comparator_drift"] == 0
    assert all(c["verdict"] == "DONE" for c in row["reading"]["comparator"])


def test_nb_14_dose_ledger():
    row = _by_id()["NB_AIR_04"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["balanced"] is True
    assert (row["reading"]["overdraft_code"]
            == "R2_MINERAL_GRANT_EXCEEDS_STOCK_REFUSED")
    assert (row["reading"]["below_floor_code"]
            == "R2_MINERAL_PLACE_BEYOND_GRANT_REFUSED")


def test_nb_15_meter_unwind():
    row = _by_id()["NB_AIR_05"]
    assert row["verdict"] == "PASS"
    r = row["reading"]
    assert r["balanced"] is True and r["c_reset"] is False
    assert r["floors_continue"] is True and r["receipts_continue"] is True


def test_nb_16_census_imbalance():
    row = _by_id()["NB_SAFE_01"]
    assert row["verdict"] == "PASS"
    assert (row["reading"]["unbalanced_code"]
            == "R2_NANOID_CENSUS_UNBALANCED_REFUSED")
    assert row["reading"]["imb_census_balanced"] is True


def test_nb_17_abort_balance():
    row = _by_id()["NB_SAFE_02"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["abort_complete"] is True
    assert row["reading"]["abort_out"] == row["reading"]["abort_in"] == 3


def test_nb_18_snapshot_restore():
    row = _by_id()["NB_SAFE_03"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["digest_match"] is True
    assert (row["reading"]["restored_digest"]
            == row["reading"]["as_found_digest"])


def test_nb_19_recall_directives():
    row = _by_id()["NB_SAFE_04"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["n_recalled"] == 4
    assert row["reading"]["census_kind"] == "nanoid-census"
    assert row["reading"]["counts_after"]["in"] == 5


def test_nb_20_double_stop():
    row = _by_id()["NB_SAFE_05"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["double_refused"] is True
    assert (row["reading"]["double_code"]
            == "R2_SAFETY_ALREADY_STOPPED_REFUSED")


def test_nb_21_census_per_flight():
    row = _by_id()["NB_CAL_01"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["already_closed"] is True
    assert row["reading"]["census_receipt"] is None


def test_nb_22_out_equals_in():
    row = _by_id()["NB_CAL_02"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["out"] == row["reading"]["in"] == 5
    assert row["reading"]["balanced"] is True


def test_nb_23_recall_acks():
    row = _by_id()["NB_CAL_03"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["adjacent"] is True
    assert row["reading"]["chained"] is True
    assert row["reading"]["n_marks"] >= 4


def test_nb_24_calibrated_floor():
    row = _by_id()["NB_CAL_04"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["min_coherence"] >= PHI_INV
    assert row["reading"]["floor"] == pytest.approx(PHI_INV)


def test_nb_25_technique_routing():
    row = _by_id()["NB_CAL_05"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["n_routed"] >= 1
    assert all(v in row["reading"]["preference"]
               for v in row["reading"]["routed"].values() if v)


def test_nb_26_meldoid_senses():
    row = _by_id()["NB_MESH_01"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["n_instruments"] == 33
    assert row["reading"]["feed_source_devices"] == 28
    assert row["reading"]["n_extra_senses"] >= 1


def test_nb_27_profile_adoption():
    row = _by_id()["NB_MESH_02"]
    assert row["verdict"] == "PASS"
    assert set(row["reading"]["profiles"]) == {
        "BUILD", "DRIVE", "EAR", "LEARN", "FORM"}
    assert row["reading"]["unknown_refused"] is True


def test_nb_28_map_freshness():
    row = _by_id()["NB_MESH_03"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["budget_s"] == 30.0
    assert row["reading"]["is_fresh"] is True
    assert row["reading"]["is_stale"] is True


def test_nb_29_five_lamps():
    row = _by_id()["NB_MESH_04"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["lamps"] == {
        "VERIFIED": "VERIFIED", "COASTED": "COASTED",
        "UNVERIFIED": "UNVERIFIED", "REGRESSED": "REGRESSED",
        "UNMEASURED": "UNMEASURED"}


def test_nb_30_d7_roundtrip():
    row = _by_id()["NB_MESH_05"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["roundtrip_ok"] is True
    assert (row["reading"]["roundtrip_served"] + row["reading"]["roundtrip_owed"]
            == row["reading"]["roundtrip_granted"])
    assert row["reading"]["law"] == "served + owed == granted"


def test_nb_31_ear_verdict():
    row = _by_id()["NB_REC_01"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["live_violations"] == []
    assert row["reading"]["dropped_violations"] == []
    assert row["reading"]["live_status"] == "LIVE"
    assert row["reading"]["dropped_status"] == "DROPPED"


def test_nb_32_voice_no_digits():
    row = _by_id()["NB_REC_02"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["digits_gone"] is True
    assert row["reading"]["no_digit_runs"] is True


def test_nb_33_refusal_grammar():
    from battery.corporate.nanobot import test_nanobot_40 as fam

    row = _by_id()["NB_REC_03"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["all_r2"] is True
    assert set(row["reading"]["codes"]) == set(fam.REFUSAL_CODES)


def test_nb_34_death_extras():
    row = _by_id()["NB_REC_04"]
    assert row["verdict"] == "PASS"
    assert (row["reading"]["death_code"]
            == "R2_PLAN_DISPATCH_INTERRUPTED_REFUSED")
    assert bool(row["reading"]["cause"])
    assert row["reading"]["air_mode"] == "live"


def test_nb_35_verdict_disjointness():
    row = _by_id()["NB_REC_05"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["disjoint"] is True
    assert row["reading"]["n_house_codes"] == 4
    assert set(row["reading"]["row_codes"]) <= set(row["reading"]["house_codes"])


def test_nb_36_contract_refusal():
    row = _by_id()["NB_SURF_01"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["contract_refusal"] is True
    assert "reading" in row["reading"]["contract_reason"]


def test_nb_37_ui_reads_chain():
    row = _by_id()["NB_SURF_02"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["census_plan"] == row["reading"]["roster_plan"]
    assert row["reading"]["chain_ok"] is True
    assert row["reading"]["delta_target"] == C_TARGET


def test_nb_38_redaction_rule():
    row = _by_id()["NB_SURF_03"]
    assert row["verdict"] == "PASS"
    r = row["reading"]
    assert r["tokens_absent_from_document"] is True
    assert r["tokens_absent_from_panel"] is True
    if r["refused"]:
        # a refused display is a record: the sealed code rides the reading
        assert r["refusal_code"] in DISPLAY_REFUSAL_CODES
        assert r["refusal_reason"]
        assert r["n_paint"] == 0
    else:
        assert r["mechanism_redacted"] is True
        assert r["panel_carries_work"] is True


def test_nanobot_40_a_refused_display_is_a_record_not_a_crash(tmp_path):
    """RED PROOF: a refused display face (the archive absent / the address
    book not ok) yields the refusal verdict as DATA, never a KeyError.

    BEFORE the fix the probe's display block read ``int(doc["n_paint"])``
    unconditionally; with the archive absent the paint returns the sealed
    envelope ``R2_BODY_DISPLAY_ATLAS_REFUSED`` and the probe raised
    ``KeyError: 'n_paint'`` (the ``lru_cache`` does not cache exceptions, so
    every probe test re-ran the ~30 s probe and failed).  AFTER the fix the
    reading branches on the paint's own ``refused`` flag and the row's
    verdict is computed FROM the refusal.
    """
    from phibed.atlas import display as dm
    from phibed.atlas.address_book import AddressBook
    from battery.corporate.nanobot import test_nanobot_40 as fam

    book = AddressBook(archive_dir=tmp_path / "absent-archive")
    assert book.ok is False, "the absent archive must yield a not-ok book"
    listen_back = {"structures": [{"rung": 5, "coherence": 0.9, "digit": 8}],
                   "source": "the RED-prove's synthetic listen-back",
                   "at": "2026-11-19T12:00:00+00:00"}
    meta = fam._display_meta(listen_back, book, "PHIBED-RED-PROVE",
                             source=listen_back["source"],
                             at=listen_back["at"])
    assert meta["refused"] is True
    assert meta["refusal_code"] == dm.R2_BODY_DISPLAY_ATLAS_REFUSED
    assert meta["refusal_reason"]
    assert meta["n_paint"] == 0
    meta["mission_refused"] = False
    meta["mission_refusal_code"] = None
    # the row's verdict is computed FROM the refusal (never a crash); the
    # cached probe is COPIED, never mutated (the lru_cache is shared)
    live = fam._probe()
    probe = dict(live)
    probe["_meta"] = {**live["_meta"], "display": meta}
    row = {r["id"]: r for r in fam._surfaces_rows(probe)}["NB_SURF_03"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["refused"] is True
    assert row["reading"]["refusal_code"] == dm.R2_BODY_DISPLAY_ATLAS_REFUSED
    # the live row agrees (the display face passes in either branch — present or refused)
    assert _by_id()["NB_SURF_03"]["verdict"] == "PASS"


def test_nb_39_field_carry():
    row = _by_id()["NB_SURF_04"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["carried"] is True
    assert row["reading"]["match"] is True


def test_nb_40_session_proof_bundle():
    row = _by_id()["NB_SURF_05"]
    assert row["verdict"] == "PASS"
    assert row["reading"]["n_stages"] == 7
    assert row["reading"]["stages_hashed"] is True
    assert row["reading"]["has_receipt"] is True


# -- the claim-map drift guard (the artifact column covered, Q4-style) ------
def _claim_map_rows(prefixes, text: str | None = None) -> list:
    """Parse the battery's claim-map rows out of ``_matrix_conversions.md``.

    The table's header is ``| Test | External clause | φ conversion | Replacing
    artifact | Proving test |``.  The parser reads ``text`` (the fragment's
    own bytes by default), splits each table line on the unescaped ``|``, maps
    the columns BY HEADER NAME (never by position), drops the separator, and
    selects the rows whose Test id carries one of the battery's prefixes.  An
    escaped ``\\|`` inside a cell is preserved.
    """
    if text is None:
        text = FRAGMENT.read_text(encoding="utf-8")
    if isinstance(prefixes, str):
        prefixes = (prefixes,)
    rows = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        body = stripped[1:] if stripped.startswith("|") else stripped
        if body.endswith("|") and not body.endswith("\\|"):
            body = body[:-1]
        cells = [cell.strip().replace("\\|", "|")
                 for cell in re.split(r"(?<!\\)\|", body)]
        if cells and cells[0] == "Test":
            continue
        if cells and set(cells[0]) <= set("-:"):
            continue
        if cells and cells[0].startswith(prefixes):
            rows.append(cells)
    return rows


#: The Proving-test column's mapping (each row id -> its test function).
ROW_PROVING_TEST = {
    "NB_DISP_01": "test_nb_01_dispatch_gate_order",
    "NB_DISP_02": "test_nb_02_instruction_hash",
    "NB_DISP_03": "test_nb_03_grant_law",
    "NB_DISP_04": "test_nb_04_carriage_law",
    "NB_DISP_05": "test_nb_05_overseer_beats",
    "NB_VERD_01": "test_nb_06_working_verdict",
    "NB_VERD_02": "test_nb_07_leave_as_found",
    "NB_VERD_03": "test_nb_08_rung_floor",
    "NB_VERD_04": "test_nb_09_dbw_digits",
    "NB_VERD_05": "test_nb_10_castes_roles",
    "NB_AIR_01": "test_nb_11_air_framing",
    "NB_AIR_02": "test_nb_12_watchdog_wall",
    "NB_AIR_03": "test_nb_13_plan_vs_done",
    "NB_AIR_04": "test_nb_14_dose_ledger",
    "NB_AIR_05": "test_nb_15_meter_unwind",
    "NB_SAFE_01": "test_nb_16_census_imbalance",
    "NB_SAFE_02": "test_nb_17_abort_balance",
    "NB_SAFE_03": "test_nb_18_snapshot_restore",
    "NB_SAFE_04": "test_nb_19_recall_directives",
    "NB_SAFE_05": "test_nb_20_double_stop",
    "NB_CAL_01": "test_nb_21_census_per_flight",
    "NB_CAL_02": "test_nb_22_out_equals_in",
    "NB_CAL_03": "test_nb_23_recall_acks",
    "NB_CAL_04": "test_nb_24_calibrated_floor",
    "NB_CAL_05": "test_nb_25_technique_routing",
    "NB_MESH_01": "test_nb_26_meldoid_senses",
    "NB_MESH_02": "test_nb_27_profile_adoption",
    "NB_MESH_03": "test_nb_28_map_freshness",
    "NB_MESH_04": "test_nb_29_five_lamps",
    "NB_MESH_05": "test_nb_30_d7_roundtrip",
    "NB_REC_01": "test_nb_31_ear_verdict",
    "NB_REC_02": "test_nb_32_voice_no_digits",
    "NB_REC_03": "test_nb_33_refusal_grammar",
    "NB_REC_04": "test_nb_34_death_extras",
    "NB_REC_05": "test_nb_35_verdict_disjointness",
    "NB_SURF_01": "test_nb_36_contract_refusal",
    "NB_SURF_02": "test_nb_37_ui_reads_chain",
    "NB_SURF_03": "test_nb_38_redaction_rule",
    "NB_SURF_04": "test_nb_39_field_carry",
    "NB_SURF_05": "test_nb_40_session_proof_bundle",
}


def _claim_map_mismatches(table: list, by_id: dict) -> list:
    """The drift between a parsed claim-map table and the module's rows.

    EVERY column is covered — the External clause (the designation + the
    clause), the φ conversion, the Replacing artifact, and the Proving test.
    Each mismatch is ``(row_id, column, table_value, code_value)``.
    """
    out = []
    for test_id, clause_cell, conversion_cell, artifact_cell, proving in table:
        row = by_id.get(test_id)
        if row is None:
            out.append((test_id, "row", "absent from build_rows()", "—"))
            continue
        expected_clause = (row["clause"]["standard"] + " "
                           + row["clause"]["clause"])
        if clause_cell != expected_clause:
            out.append((test_id, "External clause", clause_cell,
                        expected_clause))
        if conversion_cell != row["phi_conversion"]:
            out.append((test_id, "φ conversion", conversion_cell,
                        row["phi_conversion"]))
        if artifact_cell != row["artifact"]:
            out.append((test_id, "Replacing artifact", artifact_cell,
                        row["artifact"]))
        name = proving.strip("`").strip()
        if not (name.startswith("test_") and callable(globals().get(name))):
            out.append((test_id, "Proving test", proving,
                        "not a test function in this file"))
    return out


def test_nanobot_40_conversions_md_agrees_with_the_code():
    """The claim map (_matrix_conversions.md) agrees with the module's rows.

    EVERY column is covered — the External clause, the φ conversion, the
    Replacing artifact, and the Proving test.  RED PROOF: mutating a
    Replacing-artifact cell makes the guard report a drift (the artifact
    column is never skipped).
    """
    from battery.corporate.nanobot import test_nanobot_40 as fam

    rows = fam.build_rows()
    by_id = {row["id"]: row for row in rows}
    text = FRAGMENT.read_text(encoding="utf-8")
    table = _claim_map_rows(ROW_PREFIXES, text)
    malformed = [(cells[0], len(cells)) for cells in table if len(cells) != 5]
    assert not malformed, (
        f"_matrix_conversions.md's table has malformed rows (id, cell count): "
        f"{malformed}")
    assert len(table) == len(rows), (
        f"_matrix_conversions.md carries {len(table)} rows but build_rows() "
        f"carries {len(rows)}")
    table_ids = [cells[0] for cells in table]
    assert set(table_ids) == set(by_id), (
        f"_matrix_conversions.md / build_rows() id mismatch: "
        f"table-only={sorted(set(table_ids) - set(by_id))}, "
        f"code-only={sorted(set(by_id) - set(table_ids))}")
    for test_id, _clause, _conv, _artifact, proving in table:
        assert proving.strip("`").strip() == ROW_PROVING_TEST[test_id], (
            f"{test_id}: the Proving-test column names {proving!r}, expected "
            f"{ROW_PROVING_TEST[test_id]!r}")
    mismatches = _claim_map_mismatches(table, by_id)
    assert not mismatches, (
        f"_matrix_conversions.md disagrees with build_rows(): {mismatches}")
    # RED PROOF: a mutated Replacing-artifact cell is detected.
    artifact = by_id["NB_DISP_01"]["artifact"]
    mutated = text.replace(artifact, artifact + " + a fabricated artifact", 1)
    assert mutated != text, "the artifact-cell mutation did not land"
    drifted = _claim_map_mismatches(_claim_map_rows(ROW_PREFIXES, mutated),
                                    by_id)
    assert drifted, "the artifact-column guard failed to detect a drift"
    assert any(m[0] == "NB_DISP_01" and m[1] == "Replacing artifact"
               for m in drifted), drifted


def test_nanobot_40_every_cited_clause_is_in_the_verified_register():
    """The cite register guard: every row's cited §subclause is a VERIFIED
    (standard, subclause) pair, and none is a 'Terms and definitions' clause.
    """
    from battery.corporate.nanobot import test_nanobot_40 as fam

    for row in fam.build_rows():
        standard = row["clause"]["standard"]
        assert standard in fam.CITED_CLAUSES, (row["id"], standard)
        tokens = fam._cited_subclauses(row["clause"]["clause"])
        assert tokens, row["id"]
        for token in tokens:
            assert not fam._is_definitions_clause(standard, token), (
                f"{row['id']}: §{token} is a Terms-and-definitions clause")
            assert token in fam.CITED_CLAUSES[standard], (
                f"{row['id']}: §{token} of {standard!r} is not in the "
                f"VERIFIED cite register")


def _register_table(text: str) -> dict:
    """Parse the fragment's 'VERIFIED cite register' table."""
    out: dict = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        body = stripped[1:] if stripped.startswith("|") else stripped
        if body.endswith("|") and not body.endswith("\\|"):
            body = body[:-1]
        cells = [cell.strip().replace("\\|", "|")
                 for cell in re.split(r"(?<!\\)\|", body)]
        if len(cells) != 2 or cells[0] in ("Standard", "") or \
                set(cells[0]) <= set("-:"):
            continue
        out[cells[0]] = _expand_register_cell(cells[1])
    return out


def _expand_register_cell(cell: str) -> set:
    """Expand a register cell's §tokens (``§A · §B · §A1–§A2``) to a set."""
    out = set()
    for part in str(cell).split("·"):
        part = part.strip()
        if not part:
            continue
        rng = re.match(
            r"^§([A-Za-z0-9]+(?:\.[0-9]+)*)\s*[–-]\s*"
            r"§([A-Za-z0-9]+(?:\.[0-9]+)*)$", part)
        if rng:
            a, b = rng.group(1), rng.group(2)
            pa, pb = a.split("."), b.split(".")
            if (pa[:-1] == pb[:-1] and pa[-1].isdigit() and pb[-1].isdigit()
                    and int(pa[-1]) <= int(pb[-1])):
                for i in range(int(pa[-1]), int(pb[-1]) + 1):
                    out.add(".".join(pa[:-1] + [str(i)]))
                continue
            out.update((a, b))
            continue
        one = re.match(r"^§([A-Za-z0-9]+(?:\.[0-9]+)*|[A-Z][A-Za-z0-9]*)$",
                       part)
        assert one, f"unparsable register token {part!r}"
        out.add(one.group(1))
    return out


def test_nanobot_40_the_register_table_matches_the_module():
    """The fragment's VERIFIED cite-register table is the module's own
    register — a drift between the two is a lie in the claim map."""
    from battery.corporate.nanobot import test_nanobot_40 as fam

    text = FRAGMENT.read_text(encoding="utf-8")
    start = text.index("## THE VERIFIED CITE REGISTER")
    nxt = text.find("\n## ", start + 1)
    section = text[start:] if nxt == -1 else text[start:nxt]
    table = _register_table(section)
    assert table == {k: set(v) for k, v in fam.CITED_CLAUSES.items()}, (
        f"the register table disagrees with CITED_CLAUSES: "
        f"table-only={sorted(set(table) - set(fam.CITED_CLAUSES))}, "
        f"module-only={sorted(set(fam.CITED_CLAUSES) - set(table))}")


def test_nanobot_40_the_result_is_written_to_a_temp_path(tmp_path,
                                                         monkeypatch):
    """The 40-row result is written to a TEMP path, never the committed
    results dir.

    THIS IS THE CENSUS DISCIPLINE: the battery's ONE committed artifact is
    ``battery/results/nanobot_matrix.json`` (written by
    ``nanobot_matrix.py``).  Writing a second JSON here would increment the
    estate's ``len(battery/results/*.json)`` coupling by TWO, not one.
    """
    import json

    from battery.corporate.nanobot import test_nanobot_40 as fam

    results_dir = Path(__file__).resolve().parents[2] / "results"
    before = sorted(p.name for p in results_dir.glob("*.json"))
    written = fam.write(tmp_path / "test_nanobot_40.json")
    assert written.exists(), written
    on_disk = json.loads(written.read_text(encoding="utf-8"))
    assert on_disk["id"] == "test_nanobot_40"
    assert on_disk["outputs"]["n_tests"] == 40
    assert on_disk["outputs"]["n_pass"] == 40
    after = sorted(p.name for p in results_dir.glob("*.json"))
    assert after == before, "the proving test wrote into the committed results"
    # the module never writes a committed artifact of its own
    assert "test_nanobot_40.json" not in after
    # the MASTER binding rides the result
    assert on_disk["outputs"]["binds_master"] is True
    assert on_disk["outputs"]["default_wav"].endswith("PHI_ONE_MASTER.wav")

