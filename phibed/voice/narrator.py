# phibed/voice/narrator.py
# -*- coding: utf-8 -*-
"""phibed/voice/narrator.py — THE MAPPING: a report becomes SPEAKABLE.

THE OWNER'S DIRECTIVE (2026-12-01, verbatim intent): the bed talks about
what it's doing AS it's doing it, in HUMAN-READABLE language, and it MUST
NOT read back raw numbers/digits — that would be word salad.  If there is
a number, it explains it in English words first, WITH CONTEXT, so it isn't
salad.  This module is that translation: it renders a lane report (the
``map`` / ``census`` / ``delta`` / ``agreements`` / ``cassette`` /
``recall`` faces) into narration lines the voice can carry.

THE NO-DIGITS LAW (the sharpest pin in this lane): the narration text fed
to the voice contains ZERO bare digits.  Every number becomes English
words wrapped in meaning:

  * coherence readings round to at-most two decimals, spoken as natural
    decimals IN WORDS ("point nine five"), and ALWAYS carry their meaning:
    C >= C_TARGET - gamma → "at target"; near phi^-1 → "the ground ratio";
    gamma-scale → "within the noise floor".  A raw 0.949966 NEVER appears.
  * deltas speak sign + magnitude in words ("rose by about a fifth"),
    direction-tied to the plan's target.
  * counts speak as full words ("forty-eight records").
  * small gaps speak scaled ("about twelve parts per thousand" for the
    0.0118-class noise floor).
  * the physics numbers have NAMES and the names come first: phi is "the
    golden ratio"; phi^-1 is "the ground ratio"; phi^-3 is "the deep
    floor"; gamma is "the noise floor".
  * dates/timestamps are OMITTED from speech — provenance lives in the
    record; the voice does not read clocks.
  * refusal codes are SPOKEN in words ("R two map room absent refused") —
    a code's digits ride as words, never raw.

THE HONESTY GRAMMAR (reused, never re-derived): the verdict vocabulary is
IMPORTED from :mod:`phibed.verify_delta` (T10) — "unverified — the bed
does not dress a no-motion as progress", "regressed — the bed does not
dress retreat as progress" — and the at-target-within-gamma law is the
SAME threshold arithmetic verify_delta judges (|target - after| <= gamma),
only spoken.  ABSENT faces are spoken ("the liver has no reading yet —
absent is spoken"), never skipped silently (Law 171).

PURE MAPPING.  This module performs NO IO, reads NO clock, and imports NO
onnx/numpy/audio machinery — it turns dicts into dicts and strings; the
VOICE face lives in :mod:`phibed.voice.speaker`.  (The ``re`` import is
the code-to-words tokenizer's; ``phibed`` imports the constants — the
same pure-namespace precedent as ``phibed/verify_delta.py``.)

THE CROSS-TREE DEPENDENCY (declared in the package marker, bound in the
speaker): the voice itself is the law-baked Kokoro build at
``17_PHI_BED_CAMPAIGN/kokoro`` (``model_laws.onnx`` + the ``voice_laws``
injector) — inside the campaign (self-contained), bootstrapped there,
never here.
"""
from __future__ import annotations

import math
import re

from phibed import C_TARGET, GAMMA, PHI, PHI_INV, VOID_GUARD
# the verify_delta verdict vocabulary (imported, never re-spelled — T10)
from phibed.verify_delta import (
    AGG_MEASURE_PARTIAL, AGG_PARTIAL, V_COASTED, V_REGRESSED,
    V_UNMEASURED, V_UNVERIFIED, V_VERIFIED)

__all__ = [
    "narrate", "SUPPORTED_KINDS", "R2_VOICE_KIND_UNKNOWN_REFUSED",
    "words_int", "words_decimal", "speak_code", "speak_name",
    "speak_coherence", "scrub_digits", "SCRUB_NOTE",
]

#: The sealed refusal this lane OWNS: an UNKNOWN report kind is refused as
#: DATA (never a crash, never a guess about what a report meant).
R2_VOICE_KIND_UNKNOWN_REFUSED = "R2_VOICE_KIND_UNKNOWN_REFUSED"

# ---------------------------------------------------------------------------
# numbers → words (the no-digits machinery)
# ---------------------------------------------------------------------------
_ONES = ("zero", "one", "two", "three", "four", "five", "six", "seven",
         "eight", "nine", "ten", "eleven", "twelve", "thirteen",
         "fourteen", "fifteen", "sixteen", "seventeen", "eighteen",
         "nineteen")
_TENS = ("", "", "twenty", "thirty", "forty", "fifty", "sixty",
         "seventy", "eighty", "ninety")

#: The delta-magnitude fractions the voice names (value, words, and the
#: two-percent neighbourhood in which "about a fifth" is honest).
_FRACTIONS = ((0.5, "a half"), (1.0 / 3.0, "a third"), (0.25, "a quarter"),
              (0.2, "a fifth"), (0.1, "a tenth"))


def words_int(n) -> str:
    """An integer as full words ("forty-eight").  Negative counts speak
    "minus"; beyond a million the voice declines honestly (the census and
    every count this lane reads sits far under the guard)."""
    n = int(n)
    if n < 0:
        return "minus " + words_int(-n)
    if n < 20:
        return _ONES[n]
    if n < 100:
        tens, rest = divmod(n, 10)
        return _TENS[tens] if rest == 0 else f"{_TENS[tens]}-{_ONES[rest]}"
    if n < 1000:
        hundreds, rest = divmod(n, 100)
        base = f"{_ONES[hundreds]} hundred"
        return base if rest == 0 else f"{base} and {words_int(rest)}"
    if n < 1_000_000:
        thousands, rest = divmod(n, 1000)
        base = f"{words_int(thousands)} thousand"
        return base if rest == 0 else f"{base} {words_int(rest)}"
    return "a number too large for the voice to count"


def words_decimal(x, places: int = 2) -> str:
    """A float as a natural decimal IN WORDS ("point nine five").

    Rounded to ``places`` decimals first (the voice never reads float
    dust), negatives speak "minus", and a value that rounds to a whole
    number speaks as that whole word.
    """
    x = float(x)
    if not math.isfinite(x):
        return "an unreadable number — absent is spoken"
    sign = ""
    if x < 0.0:
        sign, x = "minus ", -x
    s = f"{round(x, places):.{places}f}"
    whole, _, frac = s.partition(".")
    frac = frac.rstrip("0")
    if not frac:
        return sign + words_int(int(whole))
    digits = " ".join(_ONES[int(d)] for d in frac)
    return f"{sign}{words_int(int(whole))} point {digits}"


def _speak_token(token: str) -> str:
    """One code token: its digits ride as WORDS ("R2" → "r two")."""
    out = []
    for piece in re.findall(r"\d+|\D+", token):
        if piece.isdigit():
            out.extend(_ONES[int(d)] for d in piece)
        else:
            out.append(piece)
    return " ".join(out)


def speak_code(code) -> str:
    """A verdict/refusal code SPOKEN in words — the verdict discipline:
    codes are data on the record, words on the voice, never raw digits."""
    return " ".join(_speak_token(t)
                    for t in str(code).split("_") if t)


def speak_name(name) -> str:
    """An IDENTIFIER spoken as its structured words ("stage_2" → "stage
    two", "PLAN-ABC123" → "PLAN-ABC one two three") — the no-digits law
    holds on names too: an id rides the SAME token machinery a refusal
    code rides (letters keep their case, digit-runs become number words),
    never raw digits on the voice."""
    return speak_code(name)


#: The STRUCTURAL GATE's spoken note (the absence of a cleaner name is
#: SPOKEN — the record carries the exact identifier).
SCRUB_NOTE = ("a name rode raw digits — the structural gate spoke it as "
              "words; the record carries the exact identifier")

_DIGIT_RUN = re.compile(r"\d+")


def scrub_digits(text: str) -> tuple:
    """The STRUCTURAL GATE (belt two): any digit-run that survived the
    mapping is spoken the way the words machinery would speak it, so the
    shipped text holds ZERO bare digits BY CONSTRUCTION, not fixture
    luck.  Returns ``(text, scrubbed)`` — ``scrubbed`` True means an
    identifier reached the gate raw and its absence of a cleaner name is
    SPOKEN (the caller appends :data:`SCRUB_NOTE`)."""
    if not _DIGIT_RUN.search(text):
        return text, False
    return _DIGIT_RUN.sub(lambda m: f" {words_int(int(m.group(0)))} ",
                          text), True


def speak_small_gap(g) -> str:
    """A small gap in SCALED words: gamma-class values speak "about twelve
    parts per thousand"; whispers speak their smallness without digits."""
    g = abs(float(g))
    if abs(g - GAMMA) <= 1e-12:
        return "the noise floor — gamma, about twelve parts per thousand"
    if g < 0.05:
        per_thousand = int(round(g * 1000.0))
        if per_thousand == 0:
            return "a whisper — far beneath the noise floor"
        return f"about {words_int(per_thousand)} parts per thousand"
    return words_decimal(g, 2)


def speak_coherence(x, *, label: str = "coherence") -> str:
    """A coherence reading as words WITH MEANING (the at-target law —
    |target - after| <= gamma — is verify_delta's own judgement, spoken;
    a genuine phi^-1 reading is a READING, named the ground; NaN/absent
    markers speak their absence, never a zero)."""
    absent = f"no {label} reading yet — absent is spoken"
    if x is None or isinstance(x, bool):
        return absent
    try:
        v = float(x)
    except (TypeError, ValueError):
        return absent
    if not math.isfinite(v) or v <= 0.0:
        return absent
    named = f"{label} at {words_decimal(v, 2)}"
    if v >= C_TARGET - GAMMA:
        return f"{named} — at target"
    if abs(v - PHI) <= GAMMA:
        return f"{named} — the golden ratio itself"
    if abs(v - PHI_INV) <= GAMMA:
        return f"{named} — the ground ratio, the never-zero floor"
    if abs(v - VOID_GUARD) <= GAMMA:
        return f"{named} — the deep floor"
    if v <= GAMMA:
        return "within the noise floor — a whisper above nothing"
    if v < PHI_INV:
        return f"{named} — below the ground ratio"
    return f"{named} — shy of the target"


def _speak_motion(delta, target=None, before=None) -> str:
    """One measured delta as sign + magnitude + plan-tied direction."""
    d = float(delta)
    if d == 0.0:
        return "held still — no measured motion"
    verb = "rose" if d > 0.0 else "slipped"
    if target is not None and before is not None:
        want = float(target) - float(before)
        if want == 0.0:
            direction = "away from the attained target"
        else:
            direction = ("toward the plan's target"
                         if (d > 0.0) == (want > 0.0)
                         else "against the plan's target")
    else:
        direction = ""
    ad = abs(d)
    if ad < GAMMA:
        magnitude = "within the noise floor"
    elif abs(ad - GAMMA) <= 1e-12:
        magnitude = "by " + speak_small_gap(ad)
    else:
        named = next((f"about {words}" for value, words in _FRACTIONS
                      if abs(ad - value) <= 0.02 * value), None)
        magnitude = named or f"by {words_decimal(ad, 2)}"
    step = f"the reading {verb} {magnitude}"
    return f"{step}, {direction}" if direction else step


# ---------------------------------------------------------------------------
# the verdict speeches (verify_delta's vocabulary, spoken — T10 reuse)
# ---------------------------------------------------------------------------
_VERDICT_WORDS = {
    V_VERIFIED: "verified — measured motion in the planned direction, or "
                "the lamp reads the at-target arrival",
    V_COASTED: "coasted — technically moved, physically noise; not "
               "claimed as healing",
    V_UNVERIFIED: "unverified — the bed does not dress a no-motion as "
                  "progress",
    V_REGRESSED: "regressed — the bed does not dress retreat as progress",
    V_UNMEASURED: "unmeasured — the bed never compares a number to a "
                  "ghost; absent is spoken",
}

_AGGREGATE_WORDS = {
    V_VERIFIED: "verified — the plan measured true",
    V_COASTED: "coasted — motion rode the noise floor",
    V_UNVERIFIED: "unverified — the bed does not dress a no-motion as "
                  "progress",
    V_REGRESSED: "regressed — the bed does not dress retreat as progress",
    "MEASURE_PARTIAL": "measure partial — some faces absent, and absent "
                       "is spoken",
    "PARTIAL": "partial — the record shows exactly how much of the plan "
               "verified",
}

_AGGREGATE_WORDS[AGG_MEASURE_PARTIAL] = _AGGREGATE_WORDS["MEASURE_PARTIAL"]
_AGGREGATE_WORDS[AGG_PARTIAL] = _AGGREGATE_WORDS["PARTIAL"]


# ---------------------------------------------------------------------------
# the kind readers
# ---------------------------------------------------------------------------
def _refusal_face(report: dict, kind: str, lines: list) -> str | None:
    """A sealed refusal rides the report → speak its verdict in words and
    stop (the full reason is provenance; the voice speaks the verdict).

    BOTH shapes are read: the raw refusal report (``refusal.code``) and
    the SEALED receipt (``refusal.report.refusal.code`` — the
    ``session._refusal`` seal wraps its report in a receipt)."""
    refusal = report.get("refusal")
    code = None
    if isinstance(refusal, dict):
        if refusal.get("code"):
            code = refusal["code"]          # the raw refusal report
        else:
            wrapped = refusal.get("report")  # the SEALED receipt wrap
            if isinstance(wrapped, dict):
                inner = wrapped.get("refusal")
                if isinstance(inner, dict) and inner.get("code"):
                    code = inner["code"]
    if not code:
        return None
    lines.append(f"the {kind} refused as data: {speak_code(code)}")
    lines.append("the refusal's full reason rides the record — the voice "
                 "speaks the verdict, never the float")
    return str(code)


def _absent_face(report: dict, kind: str, lines: list) -> str | None:
    """A spoken-absent report (the lane did not run) → speak the absence."""
    absent = report.get("absent")
    if not absent:
        return None
    lines.append(f"the {kind} account is not live in this call — {absent}")
    lines.append("absent is spoken, never silent (Law one seventy-one)")
    return "ABSENT"


def _structure_rows(body) -> list:
    """The map-body rows (the T03 shape ``{"structures": [rows]}`` or an
    already-flat {name: reading} mapping — the verify_delta adapter's
    tolerance, spoken the same way)."""
    if not isinstance(body, dict):
        return []
    rows = body.get("structures")
    if isinstance(rows, list):
        return [r for r in rows if isinstance(r, dict) and r.get("name")]
    return [{"name": str(k), "coherence": v}
            for k, v in body.items()]


def _row_reading(row: dict):
    """One structure row's reading: the rung slot, then the coherence slot;
    an ``absent_spoken`` marker is an ABSENCE whatever value it carries
    (the Law-171 marker is the flag, never the float)."""
    if row.get("absent_spoken"):
        return None
    for key in ("rung_coherence", "coherence", "value"):
        if key in row:
            return row[key]
    return None


def _narrate_map(report: dict, lines: list) -> str:
    sm = report.get("session_map") if isinstance(
        report.get("session_map"), dict) else report
    room = sm.get("room") if isinstance(sm.get("room"), dict) else {}
    boundaries = room.get("boundaries") if isinstance(
        room.get("boundaries"), dict) else {}
    if boundaries.get("bounded") is True:
        spread = boundaries.get("delay_spread_m")
        line = "the room is bounded"
        if isinstance(spread, (int, float)) and math.isfinite(float(spread)):
            line += (f", and the delay spread runs "
                     f"{words_decimal(spread, 2)} metres")
        lines.append(line)
    else:
        lines.append("the room's boundary face is unreadable — spoken")
    transport = room.get("coherence_transport") if isinstance(
        room.get("coherence_transport"), dict) else {}
    n_reflectors = transport.get("n_reflectors")
    if isinstance(n_reflectors, int):
        lines.append(f"{words_int(n_reflectors)} reflectors carry the "
                     f"echo off the walls")
    if room.get("kappa") == 0.0:
        lines.append("the coupling sits at the classical limit — the "
                     "zero-kappa control, spoken as a control")
    body = sm.get("body") or {}
    rows = _structure_rows(body)
    for row in rows:
        name = speak_name(row.get("name"))
        reading = _row_reading(row)
        if reading is None:
            lines.append(f"the {name} has no reading yet — absent is spoken")
        else:
            lines.append(f"the {name} reads "
                         f"{speak_coherence(reading)}")
    roster = (report.get("roster") if isinstance(report.get("roster"), list)
              else sm.get("roster") if isinstance(sm.get("roster"), list)
              else [])
    lines.append(f"the roster carries {words_int(len(roster))} carriers")
    source = str(report.get("roster_source") or "")
    if "live" in source:
        lines.append("the roster is named from the live people lane")
    elif "downgrade" in source:
        lines.append("the roster downgraded to the operator default — "
                     "spoken, Law one seventy-one")
    else:
        lines.append("the roster's source rides the record")
    total = len(rows)
    return (f"the map is spoken: the room is read, the body carries "
            f"{words_int(total)} structures, the roster carries "
            f"{words_int(len(roster))} carriers")


def _narrate_census(report: dict, lines: list) -> str:
    out = report.get("out")
    ins = report.get("in")
    if not isinstance(out, int) or not isinstance(ins, int):
        lines.append("the census's columns are unreadable — spoken")
        return "the census could not be read — spoken"
    owed = out - ins
    plan = report.get("plan")
    if plan:
        lines.append(f"the census reads for plan {speak_name(plan)}")
    lines.append(f"the census reads: {words_int(out)} souls granted, "
                 f"{words_int(ins)} served, {words_int(owed)} owed")
    lines.append("served plus owed equals granted — the census law's "
                 "arithmetic, spoken in words")
    stale = report.get("stale") if isinstance(report.get("stale"), list) \
        else []
    if stale:
        lines.append(f"{words_int(len(stale))} rows ride a stale witness — "
                     f"flags are data, spoken, halting nothing")
    state = str(report.get("map_state") or "")
    if state == "live":
        lines.append("the liveness map is live at read time")
    elif state == "stale":
        lines.append("the liveness map reads past its budget — spoken")
    elif state == "unbound":
        lines.append("no liveness map is bound — freshness unjudged, "
                     "spoken")
    verdict = "BALANCED" if owed == 0 else "UNBALANCED"
    lines.append("the census balances — the swarm is home"
                 if owed == 0 else
                 f"the census stands open — {words_int(owed)} souls owed, "
                 f"spoken, never silent")
    return verdict


def _narrate_delta(report: dict, lines: list) -> str:
    structures = report.get("structures") if isinstance(
        report.get("structures"), dict) else {}
    counts: dict = {}
    for name, row in structures.items():
        if not isinstance(row, dict):
            continue
        name = speak_name(name)
        verdict = str(row.get("verdict") or V_UNMEASURED)
        counts[verdict] = counts.get(verdict, 0) + 1
        if row.get("before") is None or row.get("after") is None:
            lines.append(f"the {name} has no reading yet — absent is "
                         f"spoken (the bed never compares a number to a "
                         f"ghost)")
            continue
        lines.append(f"the {name}: "
                     f"{_VERDICT_WORDS.get(verdict, speak_code(verdict))}.")
        motion = _speak_motion(row.get("delta"), row.get("target"),
                               row.get("before"))
        lines.append(f"it reads {speak_coherence(row['after'])} now, "
                     f"and {motion}")
    total = sum(counts.values())
    n_ok = counts.get(V_VERIFIED, 0) + counts.get(V_COASTED, 0)
    if total:
        lines.append(f"{words_int(n_ok)} of {words_int(total)} structures "
                     f"measured at-or-toward target")
    aggregate = str(report.get("verdict") or V_UNMEASURED)
    lines.append("the account: "
                 + _AGGREGATE_WORDS.get(aggregate, speak_code(aggregate)))
    return aggregate


def _narrate_agreements(report: dict, lines: list) -> str:
    rows = report.get("agreements") if isinstance(
        report.get("agreements"), list) else []
    n_agree = 0
    for row in rows:
        if not isinstance(row, dict):
            continue
        structure = speak_name(row.get("structure") or "a structure")
        witness = speak_name(row.get("source") or "the record")
        agreement = str(row.get("agreement") or "UNKNOWN")
        if agreement == "AGREE":
            n_agree += 1
            lines.append(f"the {structure} and the {witness} witness "
                         f"agree — the same physiology, read twice")
        elif agreement == "UNCERTAIN":
            lines.append(f"the {structure} and the {witness} witness "
                         f"diverge — uncertain, named, never hidden")
        else:
            lines.append(f"the {structure}'s witness face is missing — "
                         f"unknown, spoken; the bed never guesses a side")
    n_total = len([r for r in rows if isinstance(r, dict)])
    if n_total:
        lines.append(f"{words_int(n_agree)} of {words_int(n_total)} "
                     f"witnesses agree")
    else:
        lines.append("no witness rows rode this report — spoken")
        return "UNKNOWN"
    if n_agree == n_total:
        verdict = "AGREE"
    elif n_agree == 0 and not any(
            str(r.get("agreement")) == "UNCERTAIN"
            for r in rows if isinstance(r, dict)):
        verdict = "UNKNOWN"
    else:
        verdict = "UNCERTAIN"
    lines.append(f"the cross-examination speaks: {words_int(n_agree)} "
                 f"agreements of {words_int(n_total)} witnesses — "
                 f"divergence is named, never dropped")
    return verdict


def _narrate_cassette(report: dict, lines: list) -> str:
    doc = report.get("cassette") if isinstance(report.get("cassette"),
                                               dict) else report
    organ = doc.get("organ")
    if organ:
        lines.append(f"the {speak_name(organ)}'s cassette has closed")
    counts = doc.get("counts") if isinstance(doc.get("counts"), dict) else {}
    stage_names = doc.get("stage_names") if isinstance(
        doc.get("stage_names"), list) else []
    if stage_names:
        lines.append(f"{words_int(len(stage_names))} stages ran — "
                     f"{', '.join(speak_name(s) for s in stage_names)}")
    n_lots = counts.get("n_lots")
    if not isinstance(n_lots, int):
        n_lots = doc.get("n_lots")
    if not isinstance(n_lots, int):
        lots = doc.get("lots")
        n_lots = len(lots) if isinstance(lots, list) else None
    if isinstance(n_lots, int):
        lines.append(f"{words_int(n_lots)} gram lots were laid")
    for key, unit in (("lots_sum_g", "grams"), ("void_mass_g", "grams"),
                      ("ledger", "grams of balance")):
        value = counts.get(key, doc.get(key))
        if isinstance(value, (int, float)) and not isinstance(value, bool) \
                and math.isfinite(float(value)):
            lines.append(f"the {key.rsplit('_g', 1)[0].replace('_', ' ')} "
                         f"reads {words_decimal(value, 2)} {unit}")
    hours = counts.get("cascade_hours", doc.get("cascade_hours"))
    if isinstance(hours, (int, float)) and not isinstance(hours, bool) \
            and math.isfinite(float(hours)):
        lines.append(f"the cascade runs {words_decimal(hours, 2)} hours")
    viability = counts.get("viability", doc.get("viability"))
    if viability is not None:
        lines.append(speak_coherence(viability, label="viability"))
    final = doc.get("final_coherence") if isinstance(
        doc.get("final_coherence"), dict) else None
    if final and final.get("c_carried") is not None:
        lines.append(f"the carried coherence reads "
                     f"{speak_coherence(final['c_carried'])}")
        if final.get("verdict"):
            lines.append(f"its verdict: {speak_code(final['verdict'])}")
    refused = bool(doc.get("refused", report.get("refused")))
    code = doc.get("refusal_code") or report.get("refusal_code")
    if refused:
        lines.append(f"the dispatch refused as data: {speak_code(code)}")
        verdict = str(code or "REFUSED")
    else:
        lines.append("the dispatch declared the work laid — the lots are "
                     "the ledger's")
        verdict = "DECLARED"
    lines.append("a growth without a record is unauditable — the "
                 "cassette's documents ride the receipt chain")
    return verdict


def _narrate_recall(report: dict, lines: list) -> str:
    recalled = report.get("recalled") if isinstance(
        report.get("recalled"), list) else []
    lines.append(f"{words_int(len(recalled))} souls walked home this "
                 f"close")
    for side, counts in (("before the recall", report.get("counts_before")),
                         ("after it", report.get("counts_after"))):
        if isinstance(counts, dict) and isinstance(counts.get("out"), int) \
                and isinstance(counts.get("in"), int):
            lines.append(f"{side}: {words_int(counts['out'])} granted, "
                         f"{words_int(counts['in'])} served")
    balanced = report.get("balanced")
    if balanced is True:
        lines.append("the census balances — served plus owed equals "
                     "granted")
        verdict = "BALANCED"
    elif balanced is False:
        lines.append("the census stands open — the debt is named, "
                     "spoken, never healed into a story")
        verdict = "UNBALANCED"
    else:
        lines.append("the balance was not judged — spoken")
        verdict = "UNMEASURED"
    if report.get("already_closed"):
        lines.append("this flight was already closed — no duplicate "
                     "census receipt stands")
    if isinstance(report.get("refusal"), dict) and \
            report["refusal"].get("code"):
        lines.append(f"the close refused as data: "
                     f"{speak_code(report['refusal']['code'])}")
    measurement = report.get("measurement")
    if isinstance(measurement, dict) and measurement.get("verdict"):
        lines.append("the measured delta speaks its part:")
        sub = _narrate_delta(measurement, lines)
        lines.append(f"the measurement's verdict: "
                     f"{_AGGREGATE_WORDS.get(sub, speak_code(sub))}")
    else:
        lines.append("no measurement was provided — the recall happened "
                     "all the same; absent is spoken")
    return verdict


_READERS = {"map": _narrate_map, "census": _narrate_census,
            "delta": _narrate_delta, "agreements": _narrate_agreements,
            "cassette": _narrate_cassette, "recall": _narrate_recall}

#: The kinds the narrator reads — DERIVED from the readers table (the ONE
#: update-site for kind additions; each backed by a REAL lane report shape).
SUPPORTED_KINDS = tuple(sorted(_READERS))


# ---------------------------------------------------------------------------
# the one public face
# ---------------------------------------------------------------------------
def narrate(report: dict, kind: str) -> dict:
    """Render a lane report into SPEAKABLE narration (no digits, ever).

    Args:
        report: the lane's own result dict (its REAL shape — a refusal
            receipt, a spoken-absent face, or the map/census/delta/
            agreements/cassette/recall body).
        kind: one of :data:`SUPPORTED_KINDS`; anything else is a sealed
            refusal-as-data ``R2_VOICE_KIND_UNKNOWN_REFUSED``.

    Returns ``{"kind", "lines", "text", "spoken", "verdict", "scrubbed"}``
    where ``text`` (the string the voice would read) contains ZERO bare
    digits — the mapping tokenizes every identifier site, and the
    STRUCTURAL GATE (``scrub_digits``) speaks anything that still rides
    raw digits, marking it on ``scrubbed`` with :data:`SCRUB_NOTE` in the
    text (the record carries the exact identifier) — ``spoken`` is the
    closing sentence, and ``verdict`` is the data-face verdict code (the
    words ride ``text``/``lines``).
    """
    kind = str(kind)
    if kind not in _READERS:
        return {
            "kind": kind, "lines": [],
            "text": ("the bed does not know that kind of report — "
                     "refused as data, the voice speaks no salad"),
            "spoken": ("the bed does not know that kind of report — "
                       "refused as data: "
                       + speak_code(R2_VOICE_KIND_UNKNOWN_REFUSED)),
            "verdict": R2_VOICE_KIND_UNKNOWN_REFUSED,
            "scrubbed": False,
        }
    report = report if isinstance(report, dict) else {}
    lines: list = []
    verdict = _refusal_face(report, kind, lines)
    if verdict is None:
        verdict = _absent_face(report, kind, lines)
    if verdict is None:
        verdict = _READERS[kind](report, lines)
    spoken = lines[-1] if lines else ""
    # THE STRUCTURAL GATE (belt two): the mapping tokenizes every site it
    # knows; anything that still rides raw digits (a fixture-independent
    # guarantee, not luck) is scrubbed to words and its absence of a
    # cleaner name is SPOKEN.
    text = "\n".join(lines)
    text, scrubbed = scrub_digits(text)
    if scrubbed:
        lines.append(SCRUB_NOTE)
        text = f"{text}\n{SCRUB_NOTE}"
    return {"kind": kind, "lines": lines, "text": text,
            "spoken": spoken,
            "verdict": verdict, "scrubbed": scrubbed}
