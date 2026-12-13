# phibed/verify_delta.py
# -*- coding: utf-8 -*-
"""phibed/verify_delta.py — MEASURED DIRECTION-OF-CHANGE (LC-09; DoD Stage 5).

DoD Stage 5 (the owner's words, verbatim): "After the nanoids do their
work, the bed MEASURES whether the subject moved in the planned direction
— rung by rung, structure by structure — and shows the measured delta."
THE GOVERNING SENTENCE OF THIS LANE: a claim of healing is verified by
measurement, never asserted.  The before/after map readings are compared
against the plan's target and the field's own ladder law; the measured
delta is what the record shows.  Wrong direction or no movement is
UNVERIFIED — spoken, flagged in the record — never dressed up as progress.

PURE COMPARATOR.  This module performs NO IO and reads NO clock: it takes
two map-body dicts (keys = structure names, values = C readings or the
φ-floor markers ``phibed/session_map.py::normalize_reading`` emits) and a
plan keyed by structure, and returns the verdict table.  It is the sibling
of ``phibed/plan_ledger.py::plan_vs_done`` (T06) — that lane verifies the
DEEDS (dispatch receipts), this lane verifies the MEASUREMENT (the delta);
neither reaches into the other's internals.  The wire face
:func:`verify_from_sessions` is a THIN adapter that lifts the body-C dicts
out of two :class:`~phibed.session_map.SessionMap` objects and calls
:func:`verify` — nothing more.

THE VERDICT LADDER (per structure; five states, evaluated in order):

  UNMEASURED  a MISSING or ABSENT-marker reading in EITHER map — the bed
              never compares a number to a ghost (Law 171: absent is
              spoken) — or an unparseable ``target_state`` grammar, which
              is NAMED, never guessed.  ``delta``/``gap_to_target`` are
              None: there is no measurement to show.
  VERIFIED    the achieved reading sits AT the target within γ
              (|target − after| ≤ γ — the lamp reads the AT-TARGET arrival
              even though the float missed it, the rung-law tie below), OR
              real measured motion TOWARD the target: ``sign(delta) ==
              sign(target − before)`` with |delta| ≥ γ = 0.0118 (Law 206).
              A delta of ±1e-12 is motion-on-PAPER, never counted.
  COASTED     right direction, magnitude below γ: technically moved,
              physically noise.  The HONEST MIDDLE verdict — named in the
              record, never claimed as healing.
  UNVERIFIED  no motion (delta == 0) or sub-floor drift AGAINST the
              planned direction (|delta| < γ, wrong sign).  Flagged,
              spoken, never asserted.
  REGRESSED   a MEASURED RETREAT: |delta| ≥ γ with the sign AGAINST the
              planned direction — moved AWAY from target.  Named harder
              than UNVERIFIED because it is not noise; the bed does not
              dress retreat as progress.  (Leaving an ATTAINED target —
              before exactly on it, real motion away — regresses too.)

THE γ LAW: the coasting threshold γ = 0.0118 is IMPORTED from the phibed
namespace (``phibed.GAMMA``, Law 206, per cycle) — never re-spelled here;
every COASTED/UNVERIFIED/REGRESSED speech names it.  Likewise C_TARGET =
0.95 (the coherence-target law the ladder display carries) and PHI_INV =
0.6180339887498949 (the never-zero φ⁻¹ floor of the absent markers).

THE RUNG-LAW TIE: when the plan step declares a ``rung``, the ladder's
expected floor-position law (C_TARGET = 0.95 at rung 5) contextualizes
``gap_to_target`` — a structure AT 0.949966 is within γ of 0.95 and the
gap is spoken as "at-target within γ": the lamp reads the AT-TARGET
arrival even though the float missed the exact 0.95.

THE AGGREGATE LAMP (top-level ``verdict``, evaluated in order):
  REGRESSED        any structure REGRESSED;
  MEASURE_PARTIAL  else any UNMEASURED (spoken: which structures, why);
  VERIFIED         else ALL structures VERIFIED or COASTED (the per-
                   structure lamps keep their COASTED warnings; the
                   aggregate speech carries the coast count — the coating
                   is visible, never silently absorbed);
  UNVERIFIED       else ALL structures UNVERIFIED;
  PARTIAL          else a VERIFIED/UNVERIFIED mix — the counts are named,
                   the record shows exactly how much of the plan verified.
An EMPTY plan measures NOTHING (verdict UNMEASURED, spoken) — a vacuous
all-good would be a dressing.

 VOCABULARY NOTE: the five verdicts here are NEW lane-owned states beside
``phibed.campaign.VERDICT_CODES`` (the provenance seals [VERIFIED] /
[PREDICTED] / [DECLARED] / [MEASURED]).  Those wear brackets and classify
a RECORD's truth pedigree; these are bare states and classify a MEASURED
DELTA against a plan.  Related honesties; never the same set.
"""
from __future__ import annotations

import math
import re

from phibed import C_TARGET, GAMMA, PHI_INV

__all__ = [
    "verify", "verify_from_sessions",
    "V_VERIFIED", "V_COASTED", "V_UNVERIFIED", "V_REGRESSED",
    "V_UNMEASURED", "AGG_MEASURE_PARTIAL", "AGG_PARTIAL",
    "C_TARGET", "GAMMA", "PHI_INV",
]

# -- the lane verdict vocabulary (bare states; see the module docstring) -----
V_VERIFIED = "VERIFIED"
V_COASTED = "COASTED"
V_UNVERIFIED = "UNVERIFIED"
V_REGRESSED = "REGRESSED"
V_UNMEASURED = "UNMEASURED"

# -- the aggregate lamp states -------------------------------------------------
AGG_MEASURE_PARTIAL = "MEASURE_PARTIAL"
AGG_PARTIAL = "PARTIAL"

#: The reading KEYS a per-structure value may carry its coherence under:
#: the map-body slot (``coherence``), the body-half's rung slot
#: (``rung_coherence``), or the raw :func:`~phibed.session_map.normalize_reading`
#: record field (``value``).  Absence is decided by the ``absent_spoken``
#: MARKER — the honest flag — never by the value happening to equal the
#: φ-floor (a genuine 0.618... reading is a READING, not an absence).
_READING_KEYS = ("coherence", "rung_coherence", "value")

#: The target grammars: ``heal_to_<X>`` and the plain number ``<X>``
#: (0 < X ≤ 1 — a C target lives in the coherence domain; the floor is
#: never zero).  Anything else is UNMEASURED with the grammar NAMED.
_HEAL_RE = re.compile(r"^heal_to_(.+)$")


def _fmt(x: float) -> str:
    """Compact, stable number rendering for the spoken faces."""
    return f"{float(x):.6g}"


def _sign(x: float) -> int:
    return (x > 0.0) - (x < 0.0)


def _parse_target(target_state):
    """Parse ``target_state`` into a float target, or return an error face.

    Supported grammar: ``heal_to_<X>`` (the plan-ledger spelling) and the
    plain number ``<X>`` (string or numeric), with 0 < X ≤ 1.  ANY other
    grammar returns an error that NAMES the offender — the comparator
    never guesses what a target meant (LC-09).
    """
    if isinstance(target_state, bool):
        return None, (f"target grammar {target_state!r} is a boolean, not a "
                      f"coherence target (supported: 'heal_to_<X>' or plain "
                      f"'<X>', 0 < X <= 1)")
    if isinstance(target_state, (int, float)):
        num = float(target_state)
        src = repr(target_state)
    elif isinstance(target_state, str):
        src = target_state.strip()
        match = _HEAL_RE.match(src)
        chunk = match.group(1) if match else src
        try:
            num = float(chunk)
        except ValueError:
            return None, (f"target grammar {target_state!r} unrecognized "
                          f"(supported: 'heal_to_<X>' or plain '<X>', "
                          f"0 < X <= 1)")
    else:
        return None, (f"target grammar {target_state!r} unrecognized "
                      f"(supported: 'heal_to_<X>' or plain '<X>', "
                      f"0 < X <= 1)")
    if not math.isfinite(num) or num <= 0.0 or num > 1.0:
        return None, (f"target {src!r} parses as {num!r} but lies outside "
                      f"the coherence domain (0, 1] — the floor is never "
                      f"zero, and a C target above 1 is not a reading")
    return num, None


def _resolve_reading(value):
    """Resolve one per-structure map value to ``(reading, absent, reason)``.

    ``reading`` is the float C reading (or None); ``absent`` True means the
    face is MISSING/unmeasurable and ``reason`` names why (the speech feeds
    on these — the ghost is spoken, never silently skipped).  Accepts:

      * a plain finite positive float/int — the reading itself;
      * ``None`` — missing;
      * the φ-floor marker records (absence is the ``absent_spoken`` flag,
        the REAL shape ``normalize_reading`` emits and
        ``_harden_readings`` stores as the map-body sibling form);
      * ``{"coherence": x}`` / ``{"rung_coherence": x}`` / ``{"value": x}``
        nested records (recursing on the inner value, so a nested marker
        stays an absence);
      * NaN/±inf/zero/negative/bools/other junk — unmeasurable faces with
        the reason spoken (floors are never zero, booleans are not
        numeric readings — the ``normalize_reading`` rulings).
    """
    if value is None:
        return None, True, "missing (no entry)"
    if isinstance(value, bool):
        return None, True, "non-numeric reading face (bool)"
    if isinstance(value, (int, float)):
        fv = float(value)
        if not math.isfinite(fv) or fv <= 0.0:
            return None, True, f"non-finite/non-positive reading {_fmt(fv)}"
        return fv, False, ""
    if isinstance(value, dict):
        if value.get("absent_spoken"):
            return None, True, ("absent marker (the φ-floor "
                                f"{_fmt(PHI_INV)}; absent is spoken)")
        for key in _READING_KEYS:
            if key in value:
                return _resolve_reading(value[key])
        return None, True, "unreadable reading record (no coherence face)"
    return None, True, f"unreadable reading face ({type(value).__name__})"


def _judge(name: str, step, before_map: dict, after_map: dict) -> dict:
    """Compare ONE structure's before/after readings against its plan step
    and return the verdict row (see the module docstring for the ladder)."""
    if isinstance(step, dict):
        rung = step.get("rung")
        raw_target = step.get("target_state")
    else:  # a bare scalar step IS its target_state
        rung = None
        raw_target = step

    row = {"before": None, "after": None, "delta": None, "measured": False,
           "target": None, "rung": rung, "verdict": V_UNMEASURED,
           "spoken": "", "gap_to_target": None}

    bval, b_absent, b_why = _resolve_reading(before_map.get(name))
    aval, a_absent, a_why = _resolve_reading(after_map.get(name))
    row["before"], row["after"] = bval, aval
    target, t_err = _parse_target(raw_target)
    row["target"] = target

    # 1. UNMEASURED: a missing/absent face — the bed never compares a
    #    number to a ghost; the missing side(s) are SPOKEN.
    ghosts = []
    if b_absent:
        ghosts.append(f"the BEFORE map carries {b_why}")
    if a_absent:
        ghosts.append(f"the AFTER map carries {a_why}")
    if ghosts:
        row["spoken"] = (
            f"{name}: UNMEASURED — {'; '.join(ghosts)}. The bed never "
            f"compares a number to a ghost (absent is spoken, Law 171); "
            f"a claim of healing is verified by measurement, never "
            f"asserted.")
        return row

    # 2. UNMEASURED: unknown target grammar — named, never guessed.
    if t_err is not None:
        row["spoken"] = f"{name}: UNMEASURED — {t_err} (LC-09)."
        return row

    delta = aval - bval
    want = target - bval          # the signed direction the plan demands
    gap = target - aval           # the signed remaining gap (negative: past)
    row["delta"] = delta
    row["measured"] = delta is not None
    row["gap_to_target"] = gap
    rung_clause = (f"; rung {rung}: C_TARGET = {C_TARGET} is the ladder's "
                   f"expected floor position" if rung is not None else "")

    arrived = abs(gap) <= GAMMA   # within γ of the target: AT-TARGET
    if arrived:
        row["verdict"] = V_VERIFIED
        row["spoken"] = (
            f"{name}: {_fmt(bval)} → {_fmt(aval)}, delta {_fmt(delta)} — "
            f"{V_VERIFIED}: at-target within γ (|target − after| = "
            f"{_fmt(abs(gap))} <= γ = {GAMMA}, Law 206); the lamp reads "
            f"the AT-TARGET arrival even though the float missed it"
            + (f" ({_fmt(C_TARGET)} at rung {rung})" if rung is not None
               else "") + ".")
        return row

    if abs(delta) < GAMMA:
        if delta != 0.0 and _sign(delta) == _sign(want):
            row["verdict"] = V_COASTED
            row["spoken"] = (
                f"{name}: {_fmt(bval)} → {_fmt(aval)}, delta "
                f"{_fmt(delta)} toward target {_fmt(target)} — "
                f"{V_COASTED}: technically moved, physically noise "
                f"(|delta| = {_fmt(abs(delta))} < γ = {GAMMA}, Law 206); "
                f"not claimed as healing.")
        elif delta == 0.0:
            row["verdict"] = V_UNVERIFIED
            row["spoken"] = (
                f"{name}: {_fmt(bval)} → {_fmt(aval)}, delta 0 — "
                f"{V_UNVERIFIED}: no measured motion toward target "
                f"{_fmt(target)} (|delta| < γ = {GAMMA}); flagged, never "
                f"asserted as progress.")
        else:
            row["verdict"] = V_UNVERIFIED
            row["spoken"] = (
                f"{name}: {_fmt(bval)} → {_fmt(aval)}, delta "
                f"{_fmt(delta)} — {V_UNVERIFIED}: sub-floor drift AGAINST "
                f"the planned direction (|delta| = {_fmt(abs(delta))} "
                f"< γ = {GAMMA}); flagged, never asserted as progress.")
        return row

    # |delta| >= γ: real, measurable motion — name its direction.
    if _sign(delta) == _sign(want):
        row["verdict"] = V_VERIFIED
        row["spoken"] = (
            f"{name}: {_fmt(bval)} → {_fmt(aval)}, delta {_fmt(delta)} "
            f"toward target {_fmt(target)} — {V_VERIFIED}: measured "
            f"motion in the planned direction (C_TARGET = {C_TARGET}"
            + (f", rung {rung}" if rung is not None else "")
            + f"); gap to target {_fmt(gap)}. A claim of healing is "
              f"verified by measurement, never asserted.")
    elif want == 0.0:
        row["verdict"] = V_REGRESSED
        row["spoken"] = (
            f"{name}: {_fmt(bval)} → {_fmt(aval)}, delta {_fmt(delta)} — "
            f"{V_REGRESSED}: left the ATTAINED target {_fmt(target)} "
            f"(|delta| = {_fmt(abs(delta))} >= γ = {GAMMA}); the bed does "
            f"not dress departure as progress.")
    else:
        row["verdict"] = V_REGRESSED
        row["spoken"] = (
            f"{name}: {_fmt(bval)} → {_fmt(aval)}, delta {_fmt(delta)} — "
            f"{V_REGRESSED}: measured motion AWAY from target "
            f"{_fmt(target)} (the plan demanded {want:+.6g}; |delta| = "
            f"{_fmt(abs(delta))} >= γ = {GAMMA}); the bed does not dress "
            f"retreat as progress.")
    return row


def verify(before: dict, after: dict, plan: dict) -> dict:
    """The PURE direction-of-change comparator (DoD Stage 5; LC-09).

    Args:
        before: map body BEFORE the work — {structure: C reading}; a
            reading is a plain finite positive float, or the nested
            ``{"coherence": x}`` form, or a φ-floor marker record (its
            ``absent_spoken`` flag makes it an ABSENCE, spoken).
        after: the map body AFTER the work — same shapes.
        plan: {structure: {"target_state": "heal_to_<X>", "rung": n}} (a
            bare scalar step is taken AS its target_state).  Only
            ``target_state`` and ``rung`` are read; extra step fields
            (T06's seq/technique/digit/...) ride along unjudged.

    Returns the verdict table::

        {"structures": {name: {"before", "after", "delta", "measured",
                               "target", "rung", "verdict", "spoken",
                               "gap_to_target"}},
         "verdict": aggregate,        # see the module docstring ladder
         "C_TARGET": 0.95,            # imported — carried for the DISPLAY face
         "gamma": 0.0118,             # the Law-206 coasting threshold
         "spoken": the aggregate's honest sentence}

    ``measured`` is True exactly when a delta was computed: an UNMEASURED
    row never computed one, while an UNVERIFIED row is STILL measured —
    the bed measured no motion, which is not the same as measuring
    nothing.

    No IO, no clock, no globals mutated; the inputs are never touched.
    Iteration follows the PLAN's structures — a map entry without a plan
    step is nobody's business here.
    """
    if not isinstance(plan, dict):
        raise TypeError(f"plan must be a dict keyed by structure, got "
                        f"{type(plan).__name__}")
    before = before if isinstance(before, dict) else {}
    after = after if isinstance(after, dict) else {}

    structures = {str(name): _judge(str(name), step, before, after)
                  for name, step in plan.items()}
    total = len(structures)
    counts = {v: sum(1 for row in structures.values()
                     if row["verdict"] == v)
              for v in (V_VERIFIED, V_COASTED, V_UNVERIFIED, V_REGRESSED,
                        V_UNMEASURED)}
    n_ok = counts[V_VERIFIED] + counts[V_COASTED]
    n = total

    if total == 0:
        verdict = V_UNMEASURED
        spoken = ("the plan names no structures — nothing measured "
                  "(a vacuous all-good would be a dressing)")
    elif counts[V_REGRESSED]:
        away = [nm for nm, row in structures.items()
                if row["verdict"] == V_REGRESSED]
        verdict = V_REGRESSED
        spoken = (f"{V_REGRESSED}: {', '.join(away)} measured moving AWAY "
                  f"from target — the bed does not dress retreat as "
                  f"progress ({n_ok}/{n} structures at-or-toward target).")
    elif counts[V_UNMEASURED]:
        ghosts = [nm for nm, row in structures.items()
                  if row["verdict"] == V_UNMEASURED]
        verdict = AGG_MEASURE_PARTIAL
        spoken = (f"{AGG_MEASURE_PARTIAL}: UNMEASURED for "
                  f"{', '.join(ghosts)} (each row speaks its missing "
                  f"face) — {n_ok}/{n} structures measured; "
                  f"a claim of healing is verified by measurement, never "
                  f"asserted.")
    elif n_ok == n:
        verdict = V_VERIFIED
        spoken = (f"{V_VERIFIED}: {n_ok}/{n} structures measured "
                  f"at-or-toward target ({counts[V_VERIFIED]} {V_VERIFIED}, "
                  f"{counts[V_COASTED]} {V_COASTED}) — a claim of healing "
                  f"is verified by measurement, never asserted; the "
                  f"display face carries C_TARGET = {C_TARGET}.")
    elif counts[V_UNVERIFIED] == n:
        verdict = V_UNVERIFIED
        spoken = (f"{V_UNVERIFIED}: 0/{n} structures moved toward target "
                  f"— flagged in the record, never asserted as progress.")
    else:
        verdict = AGG_PARTIAL
        spoken = (f"{AGG_PARTIAL}: {counts[V_VERIFIED]}/{n} structures "
                  f"{V_VERIFIED} (+{counts[V_COASTED]} {V_COASTED}), "
                  f"{counts[V_UNVERIFIED]} {V_UNVERIFIED} — the record "
                  f"shows exactly how much of the plan verified.")

    return {"structures": structures, "verdict": verdict,
            "C_TARGET": C_TARGET, "gamma": GAMMA, "spoken": spoken}


def _body_readings(body) -> dict:
    """Lift the body-C dict {structure: reading-record} out of a SessionMap
    body half (the adapter's ONE job).

    The T03 body shape is ``{"structures": [{"name", ..., "rung_coherence",
    [absent_spoken, given]}, ...]}`` — rows are keyed by ``name`` and the
    rung slot (then the plain ``coherence`` slot) becomes the reading; the
    Law-171 ``absent_spoken``/``given`` siblings ride along so an absence
    stays an ABSENCE through the adapter.  Rows without a ``name`` cannot
    be addressed by a structure-keyed plan and are skipped; a body without
    a ``structures`` list is treated as an already-flat {name: reading}
    mapping (malformed rows surface as UNMEASURED — honest, visible).
    Duplicate names: the LAST row wins (a map speaks one reading per
    structure; the duplication is the emitter's contradiction).
    """
    if not isinstance(body, dict):
        raise TypeError(f"the map body must be a dict, got "
                        f"{type(body).__name__}")
    rows = body.get("structures")
    if not isinstance(rows, list):
        return dict(body)
    readings: dict = {}
    for row in rows:
        if not isinstance(row, dict) or not row.get("name"):
            continue
        if "rung_coherence" in row:
            rec = {"coherence": row["rung_coherence"]}
        elif "coherence" in row:
            rec = {"coherence": row["coherence"]}
        else:
            rec = {}  # no reading slot at all → an absence downstream
        for flag in ("absent_spoken", "given"):
            if flag in row:
                rec[flag] = row[flag]
        readings[str(row["name"])] = rec
    return readings


def verify_from_sessions(session_map_before, session_map_after,
                         plan: dict) -> dict:
    """The WIRE FACE: verify the delta between TWO SESSION MAPS.

    Extracts the body-C dicts from two
    :class:`~phibed.session_map.SessionMap` objects (whose constructor has
    already swept every reading through the Law-171 φ-floor — absent
    markers included) and calls :func:`verify`.  A THIN adapter: no
    planning, no dispatch, no store access of its own — it reads ``body``
    and stops.
    """
    for obj, side in ((session_map_before, "before"),
                      (session_map_after, "after")):
        if not hasattr(obj, "body") or not isinstance(obj.body, dict):
            raise TypeError(
                f"the {side} argument must be a SessionMap (or carry a "
                f"body dict), got {type(obj).__name__}")
    return verify(_body_readings(session_map_before.body),
                  _body_readings(session_map_after.body), plan)
