# -*- coding: utf-8 -*-
"""corporate/families/family_e_biocompatibility.py — FAMILY E: BIOCOMPATIBILITY.

Forty tests converting the ISO 10993 biocompatibility clause families to the
φ-physics equivalents (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1 + §2
Family E).  The external standard is the CLAIM MAP, never a compliance claim:
every clause's standing is the bed's SEALED RECORD — ``[DECLARED]``.

    the external clause (ISO 10993)  ->  the φ-physics equivalent
        (the bed's OWN face)  ->  the assertion (the proving
        test)  ->  the verdict (COMPUTED from the actual result)

THE CONVERSION RULE (§1, binding):
  * zero / ground / reference 0   -> the φ⁻¹ floor (0.6180339887498949); the
    deep floor φ⁻³ = 0.23606797749979 (VOID_GUARD).  No FIELD READING is ever
    zero; a reading that would be "zero" is the φ-ground (the misread SPOKEN).
    The scope is honest: DISCRETE COUNTS are counts (a rung index, a DBW
    digit, a thermal-operation count, a foreign-seat count may be 0), and a
    zero DIFFERENCE / DEVIATION is exact agreement (the ideal), never a zero
    level.
  * unity / full-scale / 100 %    -> a φ-scaled reading vs C_TARGET = 0.95;
    "at target" = within γ = 0.0118 of it.
  * binary / on-off              -> the floor ladder 528·φⁿ (the invariant
    40134.946166 Hz, Law 171/185).
  * a threshold / limit          -> a floor that REFUSES as data (R2_*).
  * an alarm / fault             -> refusal-as-data + the governor backstop.
  * a compliance claim           -> [DECLARED] (the sealed record).

THE BED'S BIOCOMPATIBILITY ANALOGUE (the replacing artifacts — the build's OWN
surfaces, never a re-spelled stand-in):
  * the CARRIER (``phibed/nanobots/registry.py``) — the DBW digit-carrier
    lattice (digits 1-9, NO ZERO; the declared linear coherence ``digit/9``);
  * the ATLAS (``phibed/atlas/address_book.py``) — the 43 declared structures'
    ``(rung, digit, variant)`` dispatch addresses + the live DBW digit codec
    (``digit_from_coherence``);
  * the RUNG LANE (``phibed/readouts._rung_lane``) — the field-carried
    coherence reading at each of the ten body rungs;
  * the COHERENCE LAW (``phibed/regen/coherence.py``) — the binding
    ``C_eff = C_deficit + (C_channel − φ⁻¹)·w(fold)``;
  * the GOVERNOR (``phibed/safety.py``) — HOLD-FAIL (the channel below the
    C_crit floor) + the ZERO-FLOOR refusal + the stop backstop
    (pause → recall → restore → WHY, leave-as-found);
  * the DOSE METER (``phibed/drive/meter.py``) — Law 7's integer ledger
    (served + owed == granted) + the float coherence dose Ω_C and its
    closed-form cross-check;
  * the EMERGENCY BRAKE (``phibed/regen/emergency.py``) — the scan-consent /
    sterile-envelope / field-ready / budget-consent predicates;
  * the COMPLIANCE BATTERY (``phibed/regen/compliance.py``) — the estate's OWN
    ISO 10993 mapping ("ISO10993-biocompat" -> "B2 harm envelope + B4 purity":
    zero thermal operations, the dilution ceiling φ⁻² of the organ envelope,
    the body-native alphabet);
  * the RECEIPT CHAIN (``phibed/receipts/chain.py``) — the WAV-bound hash
    chain (every row's reading is SEALED into it).

THE FIVE GROUPS (40 tests):
  1. cytotoxicity ......... 10  (ISO 10993-5 — the carrier's contact with each
                                structure's rung lane; the contact reading
                                floors at the deep floor φ⁻³; a cytotoxic
                                response = C_eff below C_crit → the governor's
                                refusal as data)
  2. sensitization ........ 8  (ISO 10993-10 — the guinea-pig maximization
                                analogue: a two-challenge drill; the first
                                exposure primes within-γ, the second challenge's
                                response is computed; a sensitized response
                                refuses on the challenge)
  3. irritation ........... 8  (ISO 10993-10 — the transient disturbance (the
                                EMC-style delta) recovering within-γ of
                                C_TARGET; no refusal; the recovery measured)
  4. acute_subchronic .... 8  (ISO 10993-11 — the dose-window drill (the D7
                                meter's windows); the response at each window;
                                a toxic window → the governor stop path; the
                                window count from the meter's own record)
  5. pyrogenicity_leachables 6 (ISO 10993-11 Annex G / ISO 10993-17 — the
                                fever-response analogue = the coherence
                                temperature Ω_C rising above its band; the
                                leachables = the carrier's emission reading
                                within-γ of the exact ladder)

EVERY verdict is COMPUTED from the actual result (the battery's existing
convention — the device batteries' ``_device_battery.py``); a FAIL is a
result, reported honestly; nothing is silently passed.  The probes are the
build's OWN artifacts — never a stand-in device.
"""
from __future__ import annotations

import functools
import os
import re
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path

from _common import A, finalize
from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD

# The refusal codes, IMPORTED from the face that owns each one: the governor,
# the nanobot registry, the atlas address book, and the emergency brake.  Each
# is a REAL face's own constant — never re-spelled, never a literal copy.
from phibed.atlas.address_book import (          # noqa: E402
    DECLARED_STRUCTURE_CLASSES,
)
from phibed.nanobots.registry import (           # noqa: E402
    R2_NANOBOT_DIGIT_RANGE_REFUSED,
)
from phibed.regen.emergency import (             # noqa: E402
    R2_EMERGENCY_BUDGET_REFUSED,
    R2_EMERGENCY_STERILITY_REFUSED,
)
from phibed.safety import (                      # noqa: E402
    R2_SAFETY_HOLD_FAIL,
)

#: The family identity.
FAMILY = "E"
FAMILY_TITLE = "Biocompatibility (ISO 10993 series)"
N_TESTS = 40

#: The group sizes (the plan's §2 Family E; the disclosed split).
GROUP_SIZES = {
    "cytotoxicity": 10,
    "sensitization": 8,
    "irritation": 8,
    "acute_subchronic": 8,
    "pyrogenicity_leachables": 6,
}

#: The verdict codes a family row may carry (the honesty invariant).
VERDICT_CODES = ("[VERIFIED]", "[PREDICTED]", "[DECLARED]")

#: The explicit conversion kinds a row may carry (the conversion's hard
#: checks): a floor, a within-γ band, or a refusal code.  ONE constant — the
#: validator and the run's conversion discipline read the same tuple.
CONVERSION_KINDS = ("floor", "gamma", "refusal")

#: The refusal codes this family SPEAKS (refusal-as-data, never a silent
#: clamp; Law 171).  Each is a REAL face's own constant IMPORTED above, and
#: the spoken set EQUALS this tuple — a code is never claimed but unspoken.
#: The four: the governor's HOLD-FAIL (the cytotoxic / sensitized / toxic
#: windows), the registry's never-zero DIGIT-RANGE (the whole-body rung-0
#: contact), and the emergency brake's BUDGET + STERILITY consents (the
#: pyrogenic challenge).
REFUSAL_CODES = (
    R2_SAFETY_HOLD_FAIL,
    R2_NANOBOT_DIGIT_RANGE_REFUSED,
    R2_EMERGENCY_BUDGET_REFUSED,
    R2_EMERGENCY_STERILITY_REFUSED,
)

#: The explicit φ anchors a row may carry (the conversion's hard checks):
#: the φ⁻¹ ground, the φ⁻³ deep floor, the γ band, the leave-as-found pin,
#: and the refusal codes (a floor that refuses).
PHI_ANCHORS = frozenset(
    {"phi_inv", "void_guard", "gamma", "leave_as_found"}
    | set(REFUSAL_CODES)
)

#: Keys whose numeric value is a DISCRETE COUNT / INDEX, never a field reading.
#: The conversion rule's "no FIELD READING is zero" binds LEVEL readings (a
#: coherence, a frequency, an amplitude, a temperature); a count may be 0.
DISCRETE_COUNT_KEYS = frozenset({
    "rung", "contact_digit", "native_digit", "challenge_digit",
    "induction_digit", "challenge_response_digit", "digit", "window",
    "dose_cycles", "thermal_ops", "foreign_seats", "n_carriers",
    "meter_cycles", "n_structures", "n_tests",
})

#: Keys whose numeric value is a DIFFERENCE / DEVIATION from a reference: a
#: zero is EXACT AGREEMENT (the ideal), not a zero level.  The row asserts the
#: floored / within-γ form (delta_floored, within_gamma), never a bare zero.
DEVIATION_KEYS = frozenset({"delta", "rel_dev", "worst_rel_dev"})

#: A prose zero-assertion (a value claimed to be zero).  The guard refuses it
#: unless the same clause names a discrete count / a deviation — the honest
#: scope (no FIELD READING is zero; discrete counts are counts; a zero
#: difference is exact agreement).  ``zero-free`` and ``never zero`` are not
#: value-claims and do not match.
_ZERO_PROSE_RE = re.compile(
    r"\b(?:is|are|was|were|equals?|==|reads?|yields?|returns?)\s+"
    r"(?:a\s+)?zero\b(?!-)"
    r"|(?<![\w.])0(?![\w.])",
    re.IGNORECASE,
)

#: The markers that make a prose zero-claim a COUNT / a DEVIATION (allowed).
_COUNT_MARKERS = ("count", "operations", "seats", "digit", "rung", "window",
                  "cycles", "deviation", "delta", "difference", "rel_dev",
                  "index")

#: The ten cytotoxicity conditions: the atlas structures whose declared rungs
#: span the body ladder 0..7 (the whole body's rung-0 contact reads the
#: never-zero digit 0 — the digit-range refusal; rungs 1-5 read a carrier
#: coherence below C_crit — the cytotoxic refusal; rungs 6-7 hold).
CYTOTOXIC_STRUCTURES = (
    "whole body", "kidney", "stomach", "tendon", "femur",
    "bone organ", "brain", "heart", "spleen", "skin",
)

#: The eight sensitization conditions (the two-challenge drill).
SENSITIZATION_STRUCTURES = (
    "kidney", "tendon", "femur", "brain", "heart", "spleen", "skin",
    "right lung",
)

#: The eight irritation conditions: the EMC-style transient disturbance rungs
#: (the bed's own field-view lane readings).
IRRITATION_RUNGS = (1, 3, 5, 7, 9, 0, 2, 4)

#: The eight dose windows of the acute/subchronic drill (the D7 meter's
#: windows — the granted cycle budgets, in drive cycles).
DOSE_WINDOWS = (10, 50, 100, 150, 200, 250, 300, 400)

#: The governor's POLICY floor for the dose-window drill — the estate's own
#: proving-test policy floor (``phibed/session.py``'s advance() MODEL NOTE:
#: "the LIVE trigger is a STRICTER policy floor carried by the governor (the
#: proving test uses 0.90)").  A window whose response coherence is below it
#: is a TOXIC window and runs the governor's stop path.
POLICY_FLOOR = 0.90

#: The induction window (the first exposure's Law-206 progression; 300 cycles
#: lands every reading from the φ-ground inside the γ band of C_TARGET).
INDUCTION_CYCLES = 300

#: The irritation recovery window (the Law-206 recovery from the disturbed
#: reading to within-γ of C_TARGET).
IRRITATION_CYCLES = 300

#: The standards (the CLAIM MAP's real designations; the current editions at
#: the plan's date).  The clause structures were verified against the
#: published tables of contents — see CONVERSIONS.md §THE CLAUSE MAP.
_STD_5 = "ISO 10993-5:2009"
_STD_10 = "ISO 10993-10:2010"
_STD_11 = "ISO 10993-11:2017"
_STD_17 = "ISO 10993-17:2002"
_SRC = ("the conversion rule §1 "
        "(docs/2026-12-02-BATTERY-EXPANSION-PLAN.md)")


# ---------------------------------------------------------------------------
# The φ conversions (the law of this bed)
# ---------------------------------------------------------------------------
def phi_floor(raw: float) -> float:
    """The φ⁻¹ floor conversion: a reading that would be zero is the φ-ground.

    Zero does not exist (Law 171) — the ground state is φ⁻¹.  The conversion
    never returns a zero; the misread (a "zero reading") is SPOKEN by the
    caller, never silently clamped.
    """
    return max(float(raw), PHI_INV)


def within_gamma(reading: float, target: float = C_TARGET) -> bool:
    """The γ = 0.0118 band (Law 206): agreement = within-γ toward the target."""
    return abs(float(reading) - float(target)) <= GAMMA


def _ladder_hz(n: int) -> float:
    """The exact ladder carrier 528·φⁿ (Law 2394/2395)."""
    return F_BASE * PHI ** int(n)


# ---------------------------------------------------------------------------
# The real biocompatibility-face probe (the build's OWN artifacts — once)
# ---------------------------------------------------------------------------
@contextmanager
def _isolated_lanes():
    """Isolate every store the probes touch (the field carry, the roster, the
    session map, the sessions dir).

    The governor's restore re-files the field carry through
    ``phibed.field_state.save_field_state`` (the env-overridable path); under
    the battery RUNNER (not a pytest test) the root conftest's isolation is
    absent, so the probe isolates the carry itself — the live
    ``datasets/live/`` stores are never read or written here.
    """
    tmp = tempfile.mkdtemp(prefix="family_e_")
    keys = ("PHIBED_FIELD_STATE", "PHIBED_NANOID_ROSTER_DIR",
            "PHIBED_SESSION_MAP_DIR", "PHIBED_SESSIONS_DIR")
    saved = {k: os.environ.get(k) for k in keys}
    os.environ["PHIBED_FIELD_STATE"] = str(Path(tmp) / "field_state.json")
    os.environ["PHIBED_NANOID_ROSTER_DIR"] = str(Path(tmp) / "rosters")
    os.environ["PHIBED_SESSION_MAP_DIR"] = str(Path(tmp) / "maps")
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


def _biocompat_report(row_id: str, record: dict, *, law: str) -> dict:
    """The biocompatibility-record report the session chain seals."""
    return {
        "kind": "biocompat-record",
        "provenance": "instrument",
        "model": {"name": "phibed_biocompat_record", "version": "1.0.0",
                  "calibration_id": f"family-E-{row_id}",
                  "physics": "classical",
                  "label": f"[family E biocompatibility: {row_id}]"},
        "row": row_id,
        "record": record,
        "law": law,
    }


@functools.lru_cache(maxsize=1)
def _biocompat_probe() -> dict:
    """Drive every REAL biocompatibility face once; return the readings.

    Loads the atlas address book (the 43 declared structures), builds the
    person (55 rungs), opens a throwaway WAV-bound PhibedCLI session, and
    raises each condition on the face that owns it — the carrier's contact
    (the DBW digit-carrier lattice), the rung lane, the governor's hold check,
    the Law-206 progression, the D7 dose meter, the emergency brake and the
    estate's own ISO 10993 compliance battery.  Every row's reading is SEALED
    into the session's receipt chain.  Every reading is the build's own.
    """
    from phibed.atlas.address_book import (
        HEALTHY_BASELINE,
        load_address_book,
    )
    from phibed.drive.waveform_synth import MODEL_SATURATING, run_echo_cycles
    from phibed.nanobots.registry import (
        carrier_lattice,
        coherence_from_digit,
        digit_carrier,
        digit_from_coherence,
    )
    from phibed.readouts import _rung_lane
    from phibed.register.seed import generate, make_seed, octave_of_rung
    from phibed.regen import compliance as COMP
    from phibed.regen import emergency as EM
    from phibed.regen import organs as O
    from phibed.safety import Governor
    from phibed.session import Session

    signature = {"chapter": 3, "lane": "ch3", "frame": 123456,
                 "coherence": 0.75}
    with _isolated_lanes() as tmp:
        from phibed.cli import PhibedCLI
        cli = PhibedCLI(chain_path=Path(tmp) / "chain.jsonl",
                        chain_dir=Path(tmp) / "sessions",
                        report_dir=Path(tmp) / "reports")
        session = cli.session
        person = generate(make_seed(signature))
        book = load_address_book()
        bound_input_sha256 = session.wav_sha

        def seal(row_id, record, law):
            return session._seal(
                _biocompat_report(row_id, record, law=law))["hash"]

        governor = Governor(session, person=person)

        # -- the shared exposures --------------------------------------
        # The induction (the first exposure): the session's own Law-206
        # progression from the φ-ground — its landing is within-γ of C_TARGET.
        induction = float(run_echo_cycles(
            c0=PHI_INV, n=INDUCTION_CYCLES, model=MODEL_SATURATING
        )[-1]["C_echo"])
        d_induction = digit_from_coherence(induction)

        # -- 1. the cytotoxicity contacts (ISO 10993-5) -----------------
        cytotoxicity: dict = {}
        for n, name in enumerate(CYTOTOXIC_STRUCTURES, start=1):
            row_id = f"CYT_{n:02d}"
            addr = book.address_of(name)
            rung = int(addr["rung"])
            lane = _rung_lane(rung)
            lane_c = float(lane["coherence"])
            # the contact digit is the RUNG-DIGIT ANALOGUE (the structure's
            # declared rung read as the DBW digit), NOT the atlas's nominal
            # healthy digit 8 (HEALTHY_BASELINE -> digit 8).
            contact_digit = rung
            native_digit = digit_from_coherence(lane_c)
            carrier = digit_carrier(octave_of_rung(rung), rung, contact_digit)
            carrier_refused = bool(carrier.get("refused"))
            carrier_ok = bool(carrier.get("ok"))
            raw = float(carrier["carrier"]) if carrier_ok else None
            floored = max(raw, VOID_GUARD) if carrier_ok else PHI_INV
            c_eff = floored
            beat = governor.on_beat(channel_C=c_eff, floor=C_CRIT)
            held = beat.get("held") is True
            alarm = (beat.get("alarms") or [{}])[0]
            code = (carrier.get("code") or alarm.get("code"))
            cytotoxic = bool(carrier_refused) or (c_eff < C_CRIT)
            reading = {
                "structure": name,
                "concept_id": addr.get("concept_id"),
                "rung": rung,
                "tissue_class": addr.get("tissue_class"),
                "lane_coherence": lane_c,
                "native_digit": native_digit,
                "contact_digit": contact_digit,
                "contact_digit_analogue": (
                    "the rung-digit analogue (the structure's declared rung "
                    "read as the DBW digit), not the atlas's nominal healthy "
                    "digit 8"),
                "raw_reading": raw,
                "raw_spoken": raw is None,
                "floored_reading": floored,
                "deep_floor": VOID_GUARD,
                "ground": PHI_INV,
                "c_eff": c_eff,
                "c_crit": C_CRIT,
                "held": held,
                "cytotoxic": cytotoxic,
                "code": code,
                "carrier_zero_free": bool(carrier.get("zero_free")),
                "floor": PHI_INV,
            }
            cytotoxicity[name] = {
                "row_id": row_id, "reading": reading,
                "receipt_hash": seal(row_id, reading, law=(
                    "Law 183 (C_crit = 0.563263 — the hold floor, never "
                    "phi_constants.C_CRIT) + Law 171 (the never-zero deep "
                    "floor φ⁻³; a refusal is a record)")),
            }

        # -- 2. the sensitization two-challenge drill (ISO 10993-10) ---
        sensitization: dict = {}
        for n, name in enumerate(SENSITIZATION_STRUCTURES, start=1):
            row_id = f"SEN_{n:02d}"
            addr = book.address_of(name)
            rung = int(addr["rung"])
            lane_c = float(_rung_lane(rung)["coherence"])
            # the induction's response digit: the session's primed coherence
            # read through the atlas's own DBW codec
            d_ind = digit_from_coherence(induction)
            # the challenged digit is the RUNG-DIGIT ANALOGUE (the structure's
            # declared rung read as the challenged DBW digit), NOT the atlas's
            # nominal healthy digit 8.
            challenge_digit = rung
            c_chal = coherence_from_digit(challenge_digit)
            d_chal = digit_from_coherence(c_chal)
            beat = governor.on_beat(channel_C=c_chal, floor=C_CRIT)
            held = beat.get("held") is True
            alarm = (beat.get("alarms") or [{}])[0]
            code = alarm.get("code")
            dropped = d_chal < d_ind
            sensitized = (not held) and dropped
            reading = {
                "structure": name,
                "rung": rung,
                "lane_coherence": lane_c,
                "induction_coherence": induction,
                "induction_within_gamma": within_gamma(induction),
                "induction_digit": d_ind,
                "prime_within_gamma": within_gamma(induction),
                "challenge_digit": challenge_digit,
                "challenge_digit_analogue": (
                    "the rung-digit analogue (the structure's declared rung "
                    "read as the challenged DBW digit), not the atlas's "
                    "nominal healthy digit 8"),
                "challenge_coherence": c_chal,
                "challenge_response_digit": d_chal,
                "response_dropped": dropped,
                "held": held,
                "sensitized": sensitized,
                "code": code,
                "floor": PHI_INV,
            }
            sensitization[name] = {
                "row_id": row_id, "reading": reading,
                "receipt_hash": seal(row_id, reading, law=(
                    "ISO 10993-10 §7.5's guinea-pig maximization analogue: "
                    "the induction primes (within-γ of C_TARGET), the "
                    "challenge's response is computed; a sensitized response "
                    "refuses on the challenge (Law 171)")),
            }

        # -- 3. the irritation transient disturbances (ISO 10993-10) ----
        irritation: dict = {}
        nominal = float(_rung_lane(0)["coherence"])
        for n, rung in enumerate(IRRITATION_RUNGS, start=1):
            row_id = f"IRR_{n:02d}"
            lane = _rung_lane(rung)
            disturbed = float(lane["coherence"])
            delta = nominal - disturbed
            recovered = float(run_echo_cycles(
                c0=disturbed, n=IRRITATION_CYCLES, model=MODEL_SATURATING
            )[-1]["C_echo"])
            beat = governor.on_beat(channel_C=disturbed, floor=C_CRIT)
            held = beat.get("held") is True
            reading = {
                "rung": rung,
                "role": lane["role"],
                "nominal": nominal,
                "disturbed": disturbed,
                "delta": delta,
                "delta_floored": phi_floor(delta),
                "recovered": recovered,
                "recovered_within_gamma": within_gamma(recovered),
                "held": held,
                "refused": bool(beat.get("refused")),
                "floor": PHI_INV,
            }
            irritation[rung] = {
                "row_id": row_id, "reading": reading,
                "receipt_hash": seal(row_id, reading, law=(
                    "ISO 10993-10 §6's irritation analogue: the transient "
                    "disturbance is a measured coherence delta; the field "
                    "recovers to within-γ of C_TARGET (Law 206) — no "
                    "refusal, the recovery is the measured reading")),
            }

        # -- 4. the acute/subchronic dose-window drill (ISO 10993-11) ---
        # Each window is its OWN session (its own as-found state): the window
        # grants + draws its cycle budget on the session's Law-206 progression
        # and the governor's beat reads the response.  A window whose response
        # cannot hold the policy floor is TOXIC and runs the governor's own
        # stop path on that window's session (leave-as-found).  The window
        # count is the meters' OWN record — the grant operations across the
        # windows' ledgers — never a re-spelled literal.
        windows: dict = {}
        window_count = 0
        granted_cycles = 0
        for n, dose in enumerate(DOSE_WINDOWS, start=1):
            row_id = f"DOSE_{n:02d}"
            dose_session = Session()
            dose_session.advance(int(dose))
            # the meter's OWN record: the grant operations (one per window)
            # AND the granted cycle budgets (the sum of the dose windows) —
            # never a re-spelled literal.
            window_count += sum(1 for h in dose_session.meter.history
                                if h.get("op") == "grant")
            granted_cycles += sum(int(h.get("cycles", 0))
                                  for h in dose_session.meter.history
                                  if h.get("op") == "grant")
            response_c = float(dose_session.C)
            omega = float(dose_session.omega_C)
            window_governor = Governor(dose_session, person=person,
                                       floor=POLICY_FLOOR)
            beat = window_governor.on_beat(channel_C=response_c,
                                           floor=POLICY_FLOOR)
            held = beat.get("held") is True
            toxic = not held
            stop = None
            if toxic:
                stop = window_governor.stop_self(
                    reason=(beat.get("why")
                            or "family E dose-window drill: the window's "
                               "response cannot hold the policy floor"))
            reading = {
                "window": n,
                "dose_cycles": int(dose),
                "response_coherence": response_c,
                "omega_C": omega,
                "policy_floor": POLICY_FLOOR,
                "held": held,
                "toxic": toxic,
                "code": (None if held else R2_SAFETY_HOLD_FAIL),
                "stop_sequence": (list(stop.get("sequence"))
                                  if stop else []),
                "snapshot_restored": (bool(stop.get("snapshot_restored"))
                                      if stop else None),
                "meter_cycles": int(dose_session.meter.cycles),
                "floor": PHI_INV,
            }
            windows[n] = {
                "row_id": row_id, "reading": reading,
                "receipt_hash": seal(row_id, reading, law=(
                    "ISO 10993-11 §5/§6's systemic-toxicity analogue: the "
                    "dose-window drill on the D7 meter's own record; a toxic "
                    "window runs the governor's stop path (leave-as-found, "
                    "Law 171)")),
            }

        # -- 5. the pyrogenicity + leachables (ISO 10993-11 Ann. G / -17) -
        spec = O.CATALOG[0]
        basic = COMP.run_basic_battery(spec)
        checks = {c["id"]: c for c in basic["checks"]}
        thermal = checks["B2-thermal-envelope"]
        dilution = checks["B1b-dilution-phi2"]
        purity = checks["B4-alphabet-purity"]
        # the organ envelope + its φ⁻² dilution ceiling (the estate's own
        # compliance computation: envelope = mass_g / regen_fraction)
        envelope_g = (float(spec["mass_g"])
                      / max(float(spec["regen_fraction"]), 1e-3))
        ceiling_g = float(COMP.DILUTION) * envelope_g

        temp_session = Session()
        temp_session.advance(50)
        band = dict(temp_session.meter_cross_check)

        over_session = Session()
        over_session.C = C_TARGET + 0.04
        over_session.advance(1)
        over_band = dict(over_session.meter_cross_check)

        first_wrap_g = float(dilution["measured"])
        # THE BRAKE IS DRIVEN FROM THE OVER-DRIVEN SESSION (the causation is
        # wired, never implied): the session's OWN carried channel + its OWN
        # granted ledger (the D7 meter's granted budget) are the S3/S4 inputs.
        over_c = float(over_session.C)
        over_ledger_g = float(over_session.meter.granted)
        brake_budget = EM.evaluate(last_scan={}, fresh_scan=None,
                                   c_channel=over_c, ledger_g=over_ledger_g,
                                   first_wrap_g=first_wrap_g)
        # the sterility predicate on the SAME over-driven channel + ledger
        # (the first violated predicate is S2, the sterile envelope).
        brake_sterile = EM.evaluate(last_scan={}, fresh_scan=None,
                                    c_channel=over_c, ledger_g=over_ledger_g,
                                    first_wrap_g=first_wrap_g,
                                    sterility=0.2)
        # the CLEAR-BRAKE CONTRAST: the same over-driven channel + a ledger
        # that covers the first wrap (the budget consent is the
        # discriminator) — the brake GOES.
        brake_clear = EM.evaluate(last_scan={}, fresh_scan=None,
                                  c_channel=over_c, ledger_g=first_wrap_g,
                                  first_wrap_g=first_wrap_g,
                                  sterility=0.01)

        lattice = carrier_lattice()
        emission_rungs = {}
        for d in (1, 5, 9):
            car = digit_carrier(octave_of_rung(5), 5, d)
            f = float(car["digit_frequency_hz"])
            exact = _ladder_hz(d - 1)
            emission_rungs[str(d)] = {
                "digit": d,
                "emission_hz": f,
                "ladder_hz": exact,
                "rel_dev": abs(f - exact) / exact,
                "carrier": float(car["carrier"]),
                "invariant_hz": float(car["invariant_hz"]),
            }
        worst_rel = max(v["rel_dev"] for v in emission_rungs.values())

        pyro: dict = {}
        pyro["band"] = {
            "row_id": "PYR_01",
            "reading": {
                "omega_C": band["omega_C"],
                "expected": band["expected"],
                "delta": band["delta"],
                "tolerance": band["tolerance"],
                "cross_check_ok": bool(band["ok"]),
                "band": "Ω_C = Σ max(C − C_crit, 0) (the closed-form "
                        "coherence dose)",
                "floor": PHI_INV,
            },
        }
        pyro["thermal"] = {
            "row_id": "PYR_02",
            "reading": {
                "thermal_ops": thermal["measured"],
                "zero_thermal_operations": thermal["measured"] == 0,
                "envelope": checks["B1-dose-ceiling"]["measured"],
                "pass": bool(thermal["pass"]),
                "floor": PHI_INV,
            },
        }
        pyro["challenge"] = {
            "row_id": "PYR_03",
            "reading": {
                "omega_C": over_band["omega_C"],
                "expected": over_band["expected"],
                "delta": over_band["delta"],
                "cross_check_ok": bool(over_band["ok"]),
                "above_band": bool(over_band["omega_C"]
                                   > over_band["expected"]
                                   + over_band["tolerance"]),
                "brake_c_channel": over_c,
                "brake_ledger_g": over_ledger_g,
                "brake_first_wrap_g": first_wrap_g,
                "brake_freeze": bool(brake_budget["freeze"]),
                "code": (brake_budget["violations"][0]["code"]
                         if brake_budget["violations"] else None),
                "brake_sterile_freeze": bool(brake_sterile["freeze"]),
                "brake_sterile_code": (
                    brake_sterile["violations"][0]["code"]
                    if brake_sterile["violations"] else None),
                "brake_clear_freeze": bool(brake_clear["freeze"]),
                "brake_clear_verdict": brake_clear["verdict"],
                "floor": PHI_INV,
            },
        }
        for key, law in (
            ("band", "ISO 10993-11 Annex G's material-mediated pyrogen "
                     "analogue: the coherence temperature Ω_C held in its "
                     "closed-form band (never a thermal op)"),
            ("thermal", "the harm envelope's thermal discipline (zero thermal "
                        "operations — the desync beat is rhythm, not heat)"),
            ("challenge", "the pyrogenic challenge: the coherence temperature "
                          "rises above its band → the emergency brake's budget "
                          "consent refuses as data (R2_*, Law 171)"),
        ):
            pyro[key]["receipt_hash"] = seal(
                pyro[key]["row_id"], pyro[key]["reading"], law=law)

        leach: dict = {}
        leach["dilution"] = {
            "row_id": "LEA_01",
            "reading": {
                "dilution_ceiling": float(COMP.DILUTION),
                "phi_sq_inv": PHI_INV ** 2,
                "actives_g": dilution["measured"],
                "envelope_limit_g": ceiling_g,
                "within_ceiling": bool(dilution["pass"]),
                "gamma": GAMMA,
                "floor": PHI_INV,
            },
        }
        leach["emission"] = {
            "row_id": "LEA_02",
            "reading": {
                "emissions": emission_rungs,
                "worst_rel_dev": worst_rel,
                "within_gamma": worst_rel <= GAMMA,
                "invariant_hz": lattice["invariant_hz"],
                "gamma": GAMMA,
                "floor": PHI_INV,
            },
        }
        leach["purity"] = {
            "row_id": "LEA_03",
            "reading": {
                "foreign_seats": purity["measured"],
                "alphabet_pure": bool(purity["pass"]),
                "lattice_zero_free": bool(lattice["zero_free"]),
                "n_carriers": lattice["n_carriers"],
                "digits": list(lattice["digits"]),
                "deep_floor": VOID_GUARD,
                "floor": PHI_INV,
            },
        }
        for key, law in (
            ("dilution", "ISO 10993-17 §4.1's allowable-limits analogue: the "
                         "leachables are bounded by the dilution ceiling φ⁻² "
                         "of the organ envelope"),
            ("emission", "the leachables' carrier emission reading: the DBW "
                         "digit frequency 528·φ^(d−1) within-γ of the exact "
                         "ladder (never a spurious carrier, never zero)"),
            ("purity", "ISO 10993-17 §5's toxicological-risk analogue: every "
                       "deposited seat is a body-native register seat "
                       "(φ⁻³..1); the carrier lattice is zero-free (Law 171)"),
        ):
            leach[key]["receipt_hash"] = seal(
                leach[key]["row_id"], leach[key]["reading"], law=law)

        return {
            "cytotoxicity": cytotoxicity,
            "sensitization": sensitization,
            "irritation": irritation,
            "acute": windows,
            "window_count": window_count,
            "granted_cycles": granted_cycles,
            "pyrogenicity": pyro,
            "leachables": leach,
            "induction": {"coherence": induction, "digit": d_induction,
                          "within_gamma": within_gamma(induction)},
            "bound_input_sha256": bound_input_sha256,
            "atlas_ok": bool(book.ok),
            "n_structures": len(book.rows),
            "healthy_baseline": HEALTHY_BASELINE,
            "policy_floor": POLICY_FLOOR,
            "dose_windows": list(DOSE_WINDOWS),
        }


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
    """One family-E test row (the external clause -> the φ conversion -> the
    artifact -> the assertion -> the verdict).

    The three verdict codes ride the row (the honesty invariant): the external
    clause's standing is ``[DECLARED]`` (the sealed record), the φ conversion
    is ``[PREDICTED]`` (the face's refusal, never a physical sensor claim), the
    build's artifact probe is ``[VERIFIED]``.
    """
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


# ---------------------------------------------------------------------------
# Group 1 — the cytotoxicity battery (10)
# ---------------------------------------------------------------------------
_CYT_CLAUSES = (
    "§8.3 Test by direct contact",
    "§8.2 Test on extracts",
    "§8.2 Test on extracts",
    "§8.4 Test by indirect contact",
    "§8.4 Test by indirect contact",
    "§8.5 Determination of cytotoxicity",
    "§8.5 Determination of cytotoxicity",
    "§8.5 Determination of cytotoxicity",
    "§8.5 Determination of cytotoxicity",
    "§8.5 Determination of cytotoxicity",
)


def _cytotoxicity_rows(probe: dict) -> list:
    """ISO 10993-5's cytotoxicity: the carrier's contact with each structure's
    rung lane.  The contact reading floors at the deep floor φ⁻³ (never zero);
    a cytotoxic response = the structure's C_eff below C_crit → the governor's
    hold check refuses as data.  Ten structures/conditions."""
    rows: list = []
    for n, (name, clause) in enumerate(
            zip(CYTOTOXIC_STRUCTURES, _CYT_CLAUSES), start=1):
        c = probe["cytotoxicity"][name]
        r = c["reading"]
        refused = bool(r["cytotoxic"])
        raw_txt = (f"{r['raw_reading']:.6f}" if r["raw_reading"] is not None
                   else "ABSENT (the carrier refuses the never-zero digit)")
        # CYT_01's contact is ABSENT (the registry refuses the never-zero
        # digit 0): the reading is the φ-ground φ⁻¹ (the misread SPOKEN), the
        # cytotoxic response is the REGISTRY's digit-range refusal — NOT a
        # governor hold-fail.  The two cases are detailed separately so the
        # floor and the code's owner are never mislabeled.
        if r["raw_spoken"]:
            detail = (f"{name}: the carrier's contact at rung {r['rung']} "
                      f"reads ABSENT — the registry refuses the never-zero "
                      f"digit 0 ({R2_NANOBOT_DIGIT_RANGE_REFUSED}); the "
                      f"contact reading is the φ-ground φ⁻¹ = "
                      f"{PHI_INV:.10f} (the misread SPOKEN, never a zero); "
                      f"the governor's hold check is "
                      f"{'HELD' if r['held'] else 'REFUSED'} — the cytotoxic "
                      f"response is the registry's digit-range refusal, not "
                      f"a governor hold-fail; the rung-digit analogue is the "
                      f"declared rung {r['rung']}, not the atlas's nominal "
                      f"healthy digit 8")
        else:
            detail = (f"{name}: the carrier's contact at rung {r['rung']} "
                      f"reads {raw_txt} (floored at the deep floor φ⁻³ = "
                      f"{VOID_GUARD:.10f}); the structure's C_eff = "
                      f"{r['c_eff']:.6f} vs C_crit = {C_CRIT} → the "
                      f"governor's verdict is "
                      f"{'HELD' if r['held'] else 'REFUSED'}"
                      + (f" ({r['code']})" if r["code"] else "")
                      + "; the reading never reaches zero (the deep floor "
                        "φ⁻³, Law 171); the rung-digit analogue is the "
                        f"declared rung {r['rung']}, not the atlas's nominal "
                        f"healthy digit 8")
        rows.append(_row(
            c["row_id"], "cytotoxicity",
            f"{name} — the carrier's contact with the structure's rung lane: "
            f"the contact reading floors at the deep floor φ⁻³ = "
            f"{VOID_GUARD:.10f} (never zero); the cytotoxic response = C_eff "
            f"below C_crit = {C_CRIT} → the governor's refusal as data",
            _clause(_STD_5, clause,
                    "the contact reading floors at φ⁻¹ (the deep floor φ⁻³); "
                    "a cytotoxic response = C_eff below C_crit = 0.563263 "
                    "(Law 183) → the refusal-as-data code",
                    _SRC),
            f"the contact = the DBW carrier at the structure's declared rung "
            f"{r['rung']} (phibed.nanobots.registry.digit_carrier); the "
            f"contact reading floors at the deep floor φ⁻³ = "
            f"{VOID_GUARD:.10f}; the structure's C_eff = the floored contact "
            f"reading; the cytotoxic response = the governor's hold check vs "
            f"C_crit = {C_CRIT} → the refusal-as-data code",
            "phibed.atlas.address_book.address_of + phibed.readouts._rung_lane "
            "+ phibed.nanobots.registry.digit_carrier + "
            "phibed.safety.Governor.on_beat",
            {**r, "receipt_hash": c["receipt_hash"]},
            A(f"{c['row_id']}_cytotoxic_discrimination",
              f"the floored reading >= φ⁻³ = {VOID_GUARD:.10f} and the "
              f"governor's verdict == (C_eff >= C_crit = {C_CRIT})",
              {"floored_reading": r["floored_reading"],
               "deep_floor": r["deep_floor"], "c_eff": r["c_eff"],
               "c_crit": r["c_crit"], "held": r["held"],
               "cytotoxic": refused, "code": r["code"]},
              (r["floored_reading"] >= VOID_GUARD - 1e-12)
              and (r["held"] == (r["c_eff"] >= C_CRIT))
              and (refused == (r["c_eff"] < C_CRIT
                               or r["code"]
                               == R2_NANOBOT_DIGIT_RANGE_REFUSED)),
              detail),
            "refusal" if refused else "floor",
            r["code"] or "void_guard"))
    assert len(rows) == GROUP_SIZES["cytotoxicity"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 2 — the sensitization two-challenge drill (8)
# ---------------------------------------------------------------------------
_SEN_CLAUSES = (
    "§7.5.4.3.1 Intradermal induction phase",
    "§7.5.4.3.2 Topical induction phase",
    "§7.5.4.3.3 Challenge phase",
    "§7.3.3 Induction",
    "§7.3.4 Challenge",
    "§7.5 Guinea pig maximization test (GPMT)",
    "§7.6 Closed-patch test (Buehler test)",
    "§7.1 Choice of test methods",
)


def _sensitization_rows(probe: dict) -> list:
    """ISO 10993-10's guinea-pig maximization analogue: a two-challenge drill.

    The first exposure (the induction) is the session's own Law-206
    progression — its landing is within-γ of C_TARGET (the prime).  The second
    challenge's response is the structure's carrier contact at the challenged
    digit, read back through the atlas's own DBW codec; a sensitized response
    (the response digit drops below the induction's AND the challenge's
    coherence cannot hold C_crit) REFUSES on the challenge.
    """
    rows: list = []
    for n, (name, clause) in enumerate(
            zip(SENSITIZATION_STRUCTURES, _SEN_CLAUSES), start=1):
        s = probe["sensitization"][name]
        r = s["reading"]
        sensitized = bool(r["sensitized"])
        rows.append(_row(
            s["row_id"], "sensitization",
            f"{name} — the two-challenge drill: the induction primes within-γ "
            f"of C_TARGET; the challenge's response is computed; a sensitized "
            f"response refuses on the challenge",
            _clause(_STD_10, clause,
                    "the first exposure primes (within γ = 0.0118 of "
                    "C_TARGET = 0.95); the second challenge's response is "
                    "computed; a sensitized response refuses on the challenge "
                    "(the refusal-as-data code)",
                    _SRC),
            f"the induction = the session's Law-206 progression "
            f"({INDUCTION_CYCLES} cycles from φ⁻¹), landing within-γ of "
            f"C_TARGET = {C_TARGET}; the challenge = the carrier contact at "
            f"the structure's challenged digit, its response digit read "
            f"through the atlas's own DBW codec; a sensitized response (the "
            f"response drops below the induction's AND the challenge cannot "
            f"hold C_crit = {C_CRIT}) refuses on the challenge",
            "phibed.drive.waveform_synth.run_echo_cycles (the Law-206 "
            "progression) + phibed.atlas.address_book.address_of + "
            "phibed.nanobots.registry.coherence_from_digit + "
            "phibed.safety.Governor.on_beat",
            {**r, "receipt_hash": s["receipt_hash"]},
            A(f"{s['row_id']}_sensitized_response_refuses",
              "the induction is within-γ of C_TARGET and the sensitized "
              "response == (the response dropped AND the challenge cannot "
              f"hold C_crit = {C_CRIT})",
              {"induction_coherence": r["induction_coherence"],
               "induction_within_gamma": r["induction_within_gamma"],
               "response_dropped": r["response_dropped"],
               "held": r["held"], "sensitized": sensitized,
               "code": r["code"]},
              bool(r["induction_within_gamma"])
              and (sensitized == (bool(r["response_dropped"])
                                  and r["held"] is False))
              and (sensitized == (r["code"] == R2_SAFETY_HOLD_FAIL)),
              f"{name}: the induction lands at {r['induction_coherence']:.6f} "
              f"(within-γ of C_TARGET = {C_TARGET}); the challenge at digit "
              f"{r['challenge_digit']} (the rung-digit analogue — the "
              f"declared rung, not the atlas's nominal healthy digit 8) "
              f"reads {r['challenge_coherence']:.6f} "
              f"→ the response digit {r['challenge_response_digit']} "
              f"(the induction's {r['induction_digit']}) — "
              + ("the response dropped and the challenge REFUSES "
                 f"({r['code']})" if sensitized else
                 "the response holds (no sensitization)")),
            "refusal" if sensitized else "gamma",
            r["code"] or "gamma"))
    assert len(rows) == GROUP_SIZES["sensitization"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 3 — the irritation transient disturbances (8)
# ---------------------------------------------------------------------------
_IRR_CLAUSES = (
    "§6.1 In vitro irritation tests",
    "§6.2 In vivo irritation tests — factors to be considered in design and "
    "selection of in vivo tests",
    "§6.3.5.2 Single-exposure test",
    "§6.3.5.3 Repeated-exposure test",
    "§6.3.6 Evaluation of results",
    "§6.4 Animal intracutaneous (intradermal) reactivity test",
    "§6.5 Human skin irritation test",
    "§8 Key factors in interpretation of test results",
)


def _irritation_rows(probe: dict) -> list:
    """ISO 10993-10's irritation: the transient disturbance (the EMC-style
    delta) recovering within-γ of C_TARGET; no refusal; the recovery measured.

    The disturbed reading is the rung lane's own field-carried coherence; the
    delta is the nominal (rung 0) reading − the disturbed reading (a measured
    coherence delta, never a bit error); the recovery is the Law-206
    progression from the disturbed reading.  A transient within-γ produces NO
    stop — the governor's hold check holds it.
    """
    rows: list = []
    for n, (rung, clause) in enumerate(
            zip(IRRITATION_RUNGS, _IRR_CLAUSES), start=1):
        w = probe["irritation"][rung]
        r = w["reading"]
        rows.append(_row(
            w["row_id"], "irritation",
            f"rung {rung} ({r['role']}) — the transient disturbance (the "
            f"EMC-style delta) recovers within-γ of C_TARGET; no refusal; the "
            f"recovery is measured",
            _clause(_STD_10, clause,
                    "the transient disturbance is a measured coherence delta "
                    "(floored at φ⁻¹); the reading recovers toward C_TARGET "
                    "= 0.95 (within γ = 0.0118); no refusal",
                    _SRC),
            f"the transient disturbance = the rung-{rung} lane's "
            f"field-carried coherence read against the nominal rung-0 lane "
            f"(a measured coherence delta, floored at φ⁻¹ = {PHI_INV}); the "
            f"recovery = the Law-206 progression ({IRRITATION_CYCLES} cycles) "
            f"to within-γ of C_TARGET = {C_TARGET}; no refusal — the "
            f"governor's hold check holds the disturbed reading",
            "phibed.readouts._rung_lane + phibed.drive.waveform_synth."
            "run_echo_cycles (the real Law-206 progression) + "
            "phibed.safety.Governor.on_beat",
            {**r, "receipt_hash": w["receipt_hash"]},
            A(f"{w['row_id']}_irritation_recovers_without_refusal",
              f"the recovered reading is within-γ of C_TARGET = {C_TARGET} "
              f"and the disturbed reading holds C_crit = {C_CRIT} (no "
              f"refusal) and the delta floors at φ⁻¹ = {PHI_INV}",
              {"disturbed": r["disturbed"], "delta": r["delta"],
               "delta_floored": r["delta_floored"],
               "recovered": r["recovered"],
               "recovered_within_gamma": r["recovered_within_gamma"],
               "held": r["held"], "refused": r["refused"]},
              bool(r["recovered_within_gamma"]) and r["held"] is True
              and r["refused"] is False
              and r["delta_floored"] == PHI_INV,
              f"rung {rung}: the transient disturbance drives the reading "
              f"{r['nominal']:.6f} → {r['disturbed']:.6f} (the delta "
              f"{r['delta']:.6f}, floored at φ⁻¹); the field recovers to "
              f"{r['recovered']:.6f} — within-γ of C_TARGET = {C_TARGET}; "
              f"the governor holds (no refusal, no stop) — the irritation "
              f"transient is recorded as data and passes"),
            "gamma", "gamma"))
    assert len(rows) == GROUP_SIZES["irritation"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 4 — the acute/subchronic dose-window drill (8)
# ---------------------------------------------------------------------------
_DOSE_CLAUSES = (
    "§5.1 General",
    "§5.2 Study design",
    "§5.3 Evaluation criteria",
    "§5.4 Final report",
    "§6.1 General (repeated exposure systemic toxicity)",
    "§6.2 Study design",
    "§6.3 Evaluation criteria",
    "§6.4 Final report",
)


def _acute_rows(probe: dict) -> list:
    """ISO 10993-11's systemic-toxicity analogue: the dose-window drill on the
    D7 meter's own record.  Each window grants + draws its cycle budget on the
    session's own Law-206 progression; the response at each window is the
    session's coherence.  A window whose response cannot hold the governor's
    policy floor is TOXIC and runs the governor's stop path (leave-as-found).
    The window count is the meter's OWN record (the grant operations in its
    history) — never a re-spelled literal.
    """
    rows: list = []
    for n, (dose, clause) in enumerate(
            zip(DOSE_WINDOWS, _DOSE_CLAUSES), start=1):
        w = probe["acute"][n]
        r = w["reading"]
        toxic = bool(r["toxic"])
        rows.append(_row(
            w["row_id"], "acute_subchronic",
            f"dose window {n} ({dose} cycles) — the response at the window; "
            f"a toxic window runs the governor's stop path (leave-as-found)",
            _clause(_STD_11, clause,
                    "the dose-window drill: the response at each window; a "
                    "toxic window (the response below the policy floor) runs "
                    "the governor's stop path; the window count is the D7 "
                    "meter's own record",
                    _SRC),
            f"the window grants + draws its cycle budget on the session's "
            f"own Law-206 progression (the D7 meter's ledger: served + owed "
            f"== granted); the response = the session's coherence + the "
            f"coherence dose Ω_C; the governor's hold check vs the policy "
            f"floor {POLICY_FLOOR}; a toxic window runs the governor's stop "
            f"path (leave-as-found); the window count is the meter's own "
            f"record (its grant operations)",
            "phibed.session.Session.advance + phibed.drive.meter.DoseMeter "
            "(the window count from its own history) + "
            "phibed.safety.Governor.on_beat/stop_self",
            {**r, "receipt_hash": w["receipt_hash"]},
            A(f"{w['row_id']}_dose_window_response",
              f"the governor's verdict == (the response >= the policy floor "
              f"{POLICY_FLOOR}) and the toxic window's stop path restored the "
              f"subject and the meter's own record carries the windows AND "
              f"their granted budgets",
              {"response_coherence": r["response_coherence"],
               "policy_floor": r["policy_floor"], "held": r["held"],
               "toxic": toxic, "snapshot_restored": r["snapshot_restored"],
               "meter_cycles": r["meter_cycles"],
               "window_count": probe["window_count"],
               "granted_cycles": probe["granted_cycles"]},
              (r["held"] == (r["response_coherence"] >= POLICY_FLOOR))
              and ((not toxic)
                   or (r["snapshot_restored"] is True
                       and len(r["stop_sequence"]) >= 4))
              and probe["window_count"] == len(DOSE_WINDOWS)
              and probe["granted_cycles"] == sum(DOSE_WINDOWS),
              f"window {n}: the response {r['response_coherence']:.6f} vs "
              f"the policy floor {POLICY_FLOOR} → "
              + ("TOXIC: the governor's stop path ran and restored the "
                 f"subject (the sequence {r['stop_sequence']})"
                 if toxic else "HELD (the window is safe)")
              + f"; the D7 meter's own record carries "
                f"{probe['window_count']} windows (its grant operations) "
                f"granting {probe['granted_cycles']} cycles (the dose "
                f"windows' budgets)"),
            "floor" if toxic else "gamma",
            "leave_as_found" if toxic else "gamma"))
    assert len(rows) == GROUP_SIZES["acute_subchronic"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 5 — the material-mediated pyrogenicity + leachables (6)
# ---------------------------------------------------------------------------
_PYR_CLAUSES = (
    ("band", _STD_11, "Annex G (informative) Information on material-mediated "
                     "pyrogens"),
    ("thermal", _STD_11, "Annex G (informative) Information on material-mediated "
                         "pyrogens"),
    ("challenge", _STD_11, "Annex G (informative) Information on "
                          "material-mediated pyrogens"),
)
_LEA_CLAUSES = (
    ("dilution", _STD_17, "§4.1 Establishment of allowable limits for leachable "
                          "substances"),
    ("emission", _STD_17, "§4.1 Establishment of allowable limits for leachable "
                          "substances"),
    ("purity", _STD_17, "§5 Toxicological risk assessment of the leachable "
                        "substances"),
)


def _pyrogenicity_leachables_rows(probe: dict) -> list:
    """ISO 10993-11 Annex G's material-mediated pyrogens + ISO 10993-17's
    leachable-substance limits, on the estate's OWN ISO 10993 faces.

    Pyrogenicity: the fever-response analogue is the coherence temperature
    Ω_C (``Session.omega_C``, the corpus's coherence dose) held in its
    closed-form band (the meter's cross-check); the thermal discipline is the
    harm envelope's zero thermal operations; a pyrogenic challenge (the
    temperature rising above its band) is refused by the emergency brake.
    Leachables: the allowable-limits analogue is the dilution ceiling φ⁻² of
    the organ envelope; the carrier's emission reading is the DBW digit
    frequency 528·φ^(d−1), within-γ of the exact ladder; the purity is the
    body-native alphabet (the zero-free carrier lattice).
    """
    rows: list = []
    for key, standard, clause in _PYR_CLAUSES:
        p = probe["pyrogenicity"][key]
        r = p["reading"]
        if key == "band":
            conversion = ("the coherence temperature Ω_C is held in its "
                          "closed-form band (Ω_C = Σ max(C − C_crit, 0); "
                          "the meter's cross-check)")
            artifact = ("phibed.session.Session.advance + "
                        "phibed.drive.meter.DoseMeter.cross_check_float")
            expected = (f"the cross-check holds (|Ω_C − expected| <= "
                        f"tolerance) and Ω_C >= φ⁻¹ = {PHI_INV}")
            passed = bool(r["cross_check_ok"]) and r["omega_C"] >= PHI_INV
            actual = {"omega_C": r["omega_C"], "expected": r["expected"],
                      "delta": r["delta"], "tolerance": r["tolerance"],
                      "cross_check_ok": r["cross_check_ok"]}
            detail = (f"the coherence temperature Ω_C = {r['omega_C']:.6f} "
                      f"matches its closed-form band ({r['expected']:.6f} ± "
                      f"{r['tolerance']:.1e}) — the fever response is carried "
                      f"as coherence, never as a thermal op; the reading "
                      f"floors at φ⁻¹ = {PHI_INV} (never zero)")
            kind, anchor = "gamma", "gamma"
        elif key == "thermal":
            conversion = ("the thermal discipline = a discrete count of ZERO "
                          "thermal operations (the harm envelope's B2: the "
                          "desync beat is rhythm, not heat)")
            artifact = ("phibed.regen.compliance.run_basic_battery "
                        "(the estate's OWN ISO 10993 mapping)")
            expected = ("the thermal operations COUNT is 0 (a discrete count "
                        "— the response is coherence, never heat) and the "
                        "harm envelope passes")
            passed = bool(r["zero_thermal_operations"]) and bool(r["pass"])
            actual = {"thermal_ops": r["thermal_ops"],
                      "zero_thermal_operations": r["zero_thermal_operations"],
                      "envelope": r["envelope"], "pass": r["pass"]}
            detail = (f"the harm envelope's thermal discipline holds: the "
                      f"measured thermal operations COUNT is "
                      f"{r['thermal_ops']} (a discrete count of none — the "
                      f"desync beat is rhythm, not heat); the fever response "
                      f"is the coherence temperature, never a thermal load")
            kind, anchor = "floor", "phi_inv"
        else:
            conversion = ("the pyrogenic challenge: the coherence temperature "
                          "rises above its closed-form band; the over-driven "
                          "session's OWN channel + granted ledger drive the "
                          "emergency brake's budget consent (the ledger < the "
                          "first wrap) → the brake refuses as data "
                          f"({R2_EMERGENCY_BUDGET_REFUSED})")
            artifact = ("phibed.regen.emergency.evaluate (the math brake's S3 "
                        "field-ready / S4 budget consent + the S2 sterile "
                        "envelope) + phibed.session.Session.advance")
            expected = (f"the temperature is above its band and the over-driven "
                        f"session's channel ({r['brake_c_channel']:.6f}) + "
                        f"granted ledger ({r['brake_ledger_g']:.4f}) drive the "
                        f"brake's budget consent (the ledger < the first wrap "
                        f"{r['brake_first_wrap_g']:.4f}) → the brake freezes "
                        f"with {R2_EMERGENCY_BUDGET_REFUSED}; the sterility "
                        f"predicate freezes with "
                        f"{R2_EMERGENCY_STERILITY_REFUSED}; a funded ledger "
                        f"clears")
            passed = (bool(r["above_band"]) and bool(r["brake_freeze"])
                      and r["code"] == R2_EMERGENCY_BUDGET_REFUSED
                      and bool(r["brake_sterile_freeze"])
                      and r["brake_sterile_code"]
                      == R2_EMERGENCY_STERILITY_REFUSED
                      and bool(r["brake_clear_freeze"]) is False)
            actual = {"omega_C": r["omega_C"], "expected": r["expected"],
                      "cross_check_ok": r["cross_check_ok"],
                      "above_band": r["above_band"],
                      "brake_c_channel": r["brake_c_channel"],
                      "brake_ledger_g": r["brake_ledger_g"],
                      "brake_first_wrap_g": r["brake_first_wrap_g"],
                      "brake_freeze": r["brake_freeze"], "code": r["code"],
                      "brake_sterile_freeze": r["brake_sterile_freeze"],
                      "brake_sterile_code": r["brake_sterile_code"],
                      "brake_clear_freeze": r["brake_clear_freeze"],
                      "brake_clear_verdict": r["brake_clear_verdict"]}
            detail = (f"the over-driven session (its own channel "
                      f"{r['brake_c_channel']:.6f}, its own granted ledger "
                      f"{r['brake_ledger_g']:.4f}) carries Ω_C = "
                      f"{r['omega_C']:.6f} above its closed-form band "
                      f"({r['expected']:.6f}) → the cross-check fails and the "
                      f"emergency brake's budget consent freezes the dispatch "
                      f"({r['code']}: the ledger {r['brake_ledger_g']:.4f} < "
                      f"the first wrap {r['brake_first_wrap_g']:.4f}); the "
                      f"sterility predicate freezes with "
                      f"{r['brake_sterile_code']}; the funded-ledger contrast "
                      f"goes ({r['brake_clear_verdict']}) — the pyrogenic "
                      f"response is a refusal as data, never a silent clamp")
            kind, anchor = "refusal", R2_EMERGENCY_BUDGET_REFUSED
        rows.append(_row(
            p["row_id"], "pyrogenicity_leachables",
            f"the material-mediated pyrogenicity analogue — {clause}",
            _clause(standard, clause,
                    "the fever-response analogue = the coherence temperature "
                    "Ω_C held in its band; a pyrogenic challenge (above the "
                    "band) refuses as data (R2_*)",
                    _SRC),
            conversion, artifact, {**r, "receipt_hash": p["receipt_hash"]},
            A(f"{p['row_id']}_pyrogenicity_response", expected, actual,
              passed, detail),
            kind, anchor))

    for key, standard, clause in _LEA_CLAUSES:
        l = probe["leachables"][key]
        r = l["reading"]
        if key == "dilution":
            conversion = ("the leachables' allowable limit = the dilution "
                          "ceiling φ⁻² of the organ envelope (the harm "
                          "envelope's B1b check)")
            artifact = ("phibed.regen.compliance.DILUTION + "
                        "run_basic_battery's B1b-dilution-phi2 check")
            expected = (f"the leachables are within the dilution ceiling "
                        f"φ⁻² = {PHI_INV ** 2:.10f} (within-γ band toward the "
                        f"ceiling)")
            passed = bool(r["within_ceiling"]) \
                and r["dilution_ceiling"] == PHI_INV ** 2
            actual = {"dilution_ceiling": r["dilution_ceiling"],
                      "phi_sq_inv": r["phi_sq_inv"],
                      "actives_g": r["actives_g"],
                      "envelope_limit_g": r["envelope_limit_g"],
                      "within_ceiling": r["within_ceiling"]}
            detail = (f"the leachables are bounded by the dilution ceiling "
                      f"φ⁻² = {r['dilution_ceiling']:.10f} of the organ "
                      f"envelope; the measured actives {r['actives_g']} g "
                      f"clear the ceiling — the allowable limit is a band, "
                      f"never a zero")
            kind, anchor = "gamma", "gamma"
        elif key == "emission":
            conversion = ("the leachables' carrier emission reading = the DBW "
                          "digit frequency 528·φ^(d−1), within-γ of the exact "
                          "ladder (never a spurious carrier, never zero)")
            artifact = ("phibed.nanobots.registry.digit_carrier (the DBW "
                        "codec's f = 528·φ^(d−1)) + the exact ladder "
                        "528·φⁿ")
            expected = (f"the carrier's emission is within-γ of the exact "
                        f"ladder (γ = {GAMMA}), the emission is never zero "
                        f"and the invariant 528·φ⁹ is conserved")
            passed = bool(r["within_gamma"]) \
                and all(v["emission_hz"] > 0.0
                        for v in r["emissions"].values()) \
                and abs(r["invariant_hz"] - F_BASE * PHI ** 9) \
                <= 1e-9 * (F_BASE * PHI ** 9)
            actual = {"worst_rel_dev": r["worst_rel_dev"],
                      "within_gamma": r["within_gamma"],
                      "invariant_hz": r["invariant_hz"],
                      "never_zero": all(v["emission_hz"] > 0.0
                                        for v in r["emissions"].values()),
                      "emissions": r["emissions"], "gamma": r["gamma"]}
            detail = (f"the carrier's emission reading stays on the exact "
                      f"ladder: the worst relative deviation "
                      f"{r['worst_rel_dev']:.3e} <= γ = {GAMMA} and every "
                      f"emission is non-zero; the invariant 528·φ⁹ = "
                      f"{r['invariant_hz']:.6f} Hz is conserved — the "
                      f"leachables' carrier never reads a spurious emission, "
                      f"never zero")
            kind, anchor = "gamma", "gamma"
        else:
            conversion = ("the leachables' purity = the body-native alphabet "
                          "(every deposited seat a register seat φ⁻³..1; the "
                          "carrier lattice is zero-free)")
            artifact = ("phibed.regen.compliance.run_basic_battery's "
                        "B4-alphabet-purity check + "
                        "phibed.nanobots.registry.carrier_lattice")
            expected = ("the alphabet is pure (no foreign seats) and the "
                        f"carrier lattice is zero-free (the deep floor φ⁻³ = "
                        f"{VOID_GUARD:.10f})")
            passed = bool(r["alphabet_pure"]) \
                and bool(r["lattice_zero_free"]) \
                and all(d >= 1 for d in r["digits"])
            actual = {"foreign_seats": r["foreign_seats"],
                      "alphabet_pure": r["alphabet_pure"],
                      "lattice_zero_free": r["lattice_zero_free"],
                      "n_carriers": r["n_carriers"], "digits": r["digits"],
                      "deep_floor": r["deep_floor"]}
            detail = (f"the leachables' purity holds: the foreign seats COUNT "
                      f"is {r['foreign_seats']} (a discrete count of none — "
                      f"every deposited seat is a body-native register seat "
                      f"φ⁻³..1); the carrier lattice is zero-free across its "
                      f"{r['n_carriers']} carriers (digits "
                      f"{r['digits'][0]}-{r['digits'][-1]}, no zero, Law 171)")
            kind, anchor = "floor", "void_guard"
        rows.append(_row(
            l["row_id"], "pyrogenicity_leachables",
            f"the leachables analogue — {clause}",
            _clause(standard, clause,
                    "the leachables = the carrier's emission reading "
                    "within-γ of the exact ladder (the φ⁻¹ floor never "
                    "zero); the allowable limit = the dilution ceiling φ⁻²; "
                    "the purity = the body-native alphabet (φ⁻³..1)",
                    _SRC),
            conversion, artifact, {**r, "receipt_hash": l["receipt_hash"]},
            A(f"{l['row_id']}_leachables_reading", expected, actual,
              passed, detail),
            kind, anchor))

    assert len(rows) == GROUP_SIZES["pyrogenicity_leachables"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# The family assembly
# ---------------------------------------------------------------------------
def build_rows(probe: dict | None = None) -> list:
    """The 40 converted tests (the five groups, in the plan's order).

    ``probe`` is the real biocompatibility-face probe; the runner passes its
    OWN single probe so the faces are never driven twice.
    """
    if probe is None:
        probe = _biocompat_probe()
    rows = [
        *_cytotoxicity_rows(probe),
        *_sensitization_rows(probe),
        *_irritation_rows(probe),
        *_acute_rows(probe),
        *_pyrogenicity_leachables_rows(probe),
    ]
    if len(rows) != N_TESTS:
        raise AssertionError(
            f"family E carries {len(rows)} tests, expected {N_TESTS}")
    return rows


def _numeric_zero_leaves(obj, path: str = ""):
    """Yield ``(path, value)`` for every numeric ``0`` / ``0.0`` leaf.

    Booleans are excluded (a grammar bit is not a numeric zero).  This is the
    widened zero guard's reach: it walks a row's ``reading`` AND its
    assertion's ``actual``.
    """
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


def _validate_rows(rows: list) -> None:
    """The convention's hard checks: a row without an explicit φ anchor, a
    row whose anchor is not one of the allowed conversions, or a row carrying
    a conventional zero-assertion is REFUSED (never silently passed).

    THE WIDENED ZERO GUARD: a FIELD READING may never be a conventional zero.
    The guard walks the row's ``reading`` AND its assertion's ``actual``
    numeric leaves; a zero is REFUSED unless its key is a discrete count /
    index or an exact-agreement deviation (the honest scope: no FIELD READING
    is zero; discrete counts are counts; a zero difference is exact
    agreement).  A prose ``expected`` that claims a zero value is REFUSED
    unless the same clause names a count / a deviation.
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
        expected = row["assertion"]["expected"]
        if (isinstance(expected, (int, float))
                and not isinstance(expected, bool) and expected == 0):
            raise ValueError(f"{row['id']}: a conventional zero-assertion "
                             f"(expected == 0) is REFUSED — the φ conversion "
                             f"must be explicit")
        if isinstance(expected, str):
            for match in _ZERO_PROSE_RE.finditer(expected):
                window = expected[max(0, match.start() - 48):
                                  match.end() + 48].lower()
                if not any(marker in window for marker in _COUNT_MARKERS):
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
                if key in DISCRETE_COUNT_KEYS or key in DEVIATION_KEYS:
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
    """Run the 40 converted tests; return the battery-shaped result (the
    runner writes ``battery/results/family_e.json``)."""
    probe = _biocompat_probe()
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

    # the verdict discipline: the external clause is [DECLARED] (the claim
    # map), the φ conversion is [PREDICTED], the artifact probe is [VERIFIED].
    codes = [r["verdict_code"] for r in rows]
    conv_codes = [r["conversion_verdict"] for r in rows]
    probe_codes = [r["probe_verdict"] for r in rows]
    discipline_ok = (all(c in VERDICT_CODES for c in codes)
                     and all(c == "[DECLARED]" for c in codes)
                     and all(c == "[PREDICTED]" for c in conv_codes)
                     and all(c == "[VERIFIED]" for c in probe_codes))
    # the conversion discipline: every row carries an explicit φ anchor
    conversion_ok = all(r["conversion_kind"] in CONVERSION_KINDS
                        and bool(r["phi_anchor"]) for r in rows)
    # the refusal discipline: every code the family SPEAKS — a row anchor OR
    # a probe reading off a real face — is a sealed R2_* present as data, and
    # the spoken set EQUALS the declared REFUSAL_CODES (no code is claimed but
    # never spoken).
    cyt = probe["cytotoxicity"]
    sen = probe["sensitization"]
    irr = probe["irritation"]
    dose = probe["acute"]
    pyr = probe["pyrogenicity"]
    lea = probe["leachables"]
    anchor_refusals = {r["phi_anchor"] for r in rows
                       if r["conversion_kind"] == "refusal"}
    probe_refusals: set = set()
    for c in cyt.values():
        if c["reading"]["code"]:
            probe_refusals.add(c["reading"]["code"])
    for s in sen.values():
        if s["reading"]["code"]:
            probe_refusals.add(s["reading"]["code"])
    for w in dose.values():
        if w["reading"]["code"]:
            probe_refusals.add(w["reading"]["code"])
    probe_refusals.add(pyr["challenge"]["reading"]["code"])
    probe_refusals.add(pyr["challenge"]["reading"]["brake_sterile_code"])
    spoken_refusals = sorted(anchor_refusals | probe_refusals)
    refusal_ok = set(REFUSAL_CODES) == set(spoken_refusals)
    # the real faces all held
    faces_ok = (
        probe["atlas_ok"] is True
        and probe["n_structures"] == len(DECLARED_STRUCTURE_CLASSES)
        and probe["window_count"] == len(DOSE_WINDOWS)
        and probe["granted_cycles"] == sum(DOSE_WINDOWS)
        and all(c["reading"]["floored_reading"] >= VOID_GUARD - 1e-12
                for c in cyt.values())
        and all(c["reading"]["held"] is True for c in irr.values())
        and all(c["reading"]["snapshot_restored"] is True
                for c in dose.values() if c["reading"]["toxic"])
        and pyr["band"]["reading"]["cross_check_ok"] is True
        and pyr["thermal"]["reading"]["zero_thermal_operations"] is True
        and pyr["challenge"]["reading"]["brake_freeze"] is True
        and pyr["challenge"]["reading"]["brake_sterile_freeze"] is True
        and pyr["challenge"]["reading"]["brake_sterile_code"] \
        == R2_EMERGENCY_STERILITY_REFUSED
        and pyr["challenge"]["reading"]["brake_clear_freeze"] is False
        and lea["dilution"]["reading"]["within_ceiling"] is True
        and lea["emission"]["reading"]["within_gamma"] is True
        and lea["purity"]["reading"]["lattice_zero_free"] is True
        and all(bool(s["reading"]["sensitized"])
                == (s["reading"]["code"] == R2_SAFETY_HOLD_FAIL)
                for s in sen.values())
        and all(bool(c["reading"]["cytotoxic"])
                == (c["reading"]["code"] in REFUSAL_CODES)
                for c in cyt.values())
    )

    top_assertions = list(row_assertions)
    top_assertions.append(A(
        "family_E_all_rows_pass", N_TESTS, n_pass, family_pass,
        f"family E: {n_pass}/{N_TESTS} converted tests PASS "
        f"({', '.join(f'{g}={n}' for g, n in GROUP_SIZES.items())})"))
    top_assertions.append(A(
        "family_E_verdict_discipline",
        "every row: the clause [DECLARED] + the conversion [PREDICTED] + the "
        "probe [VERIFIED]",
        {"clause_[DECLARED]": codes.count("[DECLARED]"),
         "conversion_[PREDICTED]": conv_codes.count("[PREDICTED]"),
         "probe_[VERIFIED]": probe_codes.count("[VERIFIED]")},
        discipline_ok,
        "the external clauses are the CLAIM MAP ([DECLARED]); the φ "
        "conversion is [PREDICTED] (the face's refusal, never a physical "
        "sensor claim); the build's artifacts are [VERIFIED]"))
    top_assertions.append(A(
        "family_E_conversion_discipline",
        "every row asserts a floor / a within-γ band / a refusal code",
        {k: sum(1 for r in rows if r["conversion_kind"] == k)
         for k in CONVERSION_KINDS}, conversion_ok,
        "no conventional zero-assertion: every test asserts the φ conversion "
        "explicitly"))
    top_assertions.append(A(
        "family_E_refusals_spoken_as_data",
        "every spoken refusal is a real face's sealed R2_*",
        {"spoken_refusals": spoken_refusals,
         "n_refusal_codes": len(REFUSAL_CODES),
         "n_spoken": len(spoken_refusals)},
        refusal_ok,
        "the failures are refusals, not breaks: every code the family speaks "
        "(a row anchor or a probe reading off a real face) is a sealed R2_* "
        "present as data, and the spoken set EQUALS the declared REFUSAL_CODES "
        "— never silent, never a clamp"))
    top_assertions.append(A(
        "family_E_real_faces_hold",
        "the atlas's 43 structures load, the contact readings floor at φ⁻³, "
        "the irritation transients hold, the toxic dose windows' stop path "
        "restores the subject, the coherence temperature holds its band, the "
        "thermal discipline is a discrete count of zero, the over-driven "
        "session's own channel + ledger freeze the brake on the pyrogenic "
        "challenge (the sterility predicate too; a funded ledger clears), and "
        "the leachables clear the φ⁻² ceiling / the exact ladder / the "
        "zero-free alphabet",
        {"n_structures": probe["n_structures"],
         "window_count": probe["window_count"],
         "granted_cycles": probe["granted_cycles"],
         "cytotoxic_n": sum(1 for c in cyt.values()
                            if c["reading"]["cytotoxic"]),
         "sensitized_n": sum(1 for s in sen.values()
                             if s["reading"]["sensitized"]),
         "toxic_windows_n": sum(1 for c in dose.values()
                                if c["reading"]["toxic"]),
         "induction_within_gamma": probe["induction"]["within_gamma"],
         "omega_cross_check_ok": pyr["band"]["reading"]["cross_check_ok"],
         "zero_thermal_operations":
             pyr["thermal"]["reading"]["zero_thermal_operations"],
         "pyrogenic_brake_freeze": pyr["challenge"]["reading"]["brake_freeze"],
         "pyrogenic_brake_sterile_freeze":
             pyr["challenge"]["reading"]["brake_sterile_freeze"],
         "pyrogenic_brake_sterile_code":
             pyr["challenge"]["reading"]["brake_sterile_code"],
         "pyrogenic_brake_clear_freeze":
             pyr["challenge"]["reading"]["brake_clear_freeze"],
         "leachables_within_ceiling":
             lea["dilution"]["reading"]["within_ceiling"],
         "emission_within_gamma": lea["emission"]["reading"]["within_gamma"],
         "lattice_zero_free": lea["purity"]["reading"]["lattice_zero_free"]},
        faces_ok,
        f"the real faces hold: the atlas loads {probe['n_structures']} "
        f"declared structures; {sum(1 for c in cyt.values() if c['reading']['cytotoxic'])} "
        f"cytotoxicity contacts refuse (the governor's HOLD-FAIL / the "
        f"never-zero digit); {sum(1 for s in sen.values() if s['reading']['sensitized'])} "
        f"sensitized responses refuse on the challenge; the irritation "
        f"transients all hold (no refusal); {sum(1 for c in dose.values() if c['reading']['toxic'])} "
        f"dose windows are toxic and their stop path restored the subject; "
        f"the induction lands within-γ of C_TARGET = {C_TARGET}; the "
        f"coherence temperature holds its band; the thermal discipline is a "
        f"discrete count of zero; the over-driven session's own channel + "
        f"ledger freeze the brake on the pyrogenic challenge (the sterility "
        f"predicate too; a funded ledger clears); the leachables clear the "
        f"φ⁻² ceiling, the exact ladder and the zero-free alphabet"))

    group_counts = {g: sum(1 for r in rows if r["group"] == g)
                    for g in GROUP_SIZES}
    data = {
        "id": "family_e",
        "title": f"family E — {FAMILY_TITLE} ({N_TESTS} converted tests)",
        "family": FAMILY,
        "groups": group_counts,
        "rows": rows,
        "assertions": top_assertions,
        "outputs": {
            "family": FAMILY,
            "n_tests": len(rows),
            "n_pass": n_pass,
            "group_counts": group_counts,
            "conversion_kind_counts": {
                k: sum(1 for r in rows if r["conversion_kind"] == k)
                for k in CONVERSION_KINDS},
            "verdict_code_counts": {
                "[DECLARED]": codes.count("[DECLARED]"),
                "[PREDICTED]": conv_codes.count("[PREDICTED]"),
                "[VERIFIED]": probe_codes.count("[VERIFIED]"),
            },
            "row_verdicts": {r["id"]: r["verdict"] for r in rows},
            "row_conversion_kinds": {r["id"]: r["conversion_kind"]
                                     for r in rows},
            "phi_anchors": {r["id"]: r["phi_anchor"] for r in rows},
            "spoken_refusals": spoken_refusals,
            "bound_input_sha256": probe["bound_input_sha256"],
            "atlas": {"ok": probe["atlas_ok"],
                      "n_structures": probe["n_structures"],
                      "healthy_baseline": probe["healthy_baseline"]},
            "induction": probe["induction"],
            "window_count": probe["window_count"],
            "granted_cycles": probe["granted_cycles"],
            "dose_windows": probe["dose_windows"],
            "policy_floor": probe["policy_floor"],
            "cytotoxicity": {k: {"cytotoxic": v["reading"]["cytotoxic"],
                                 "code": v["reading"]["code"],
                                 "c_eff": v["reading"]["c_eff"],
                                 "floored_reading":
                                     v["reading"]["floored_reading"],
                                 "receipt_hash": v["receipt_hash"]}
                             for k, v in cyt.items()},
            "sensitization": {k: {"sensitized": v["reading"]["sensitized"],
                                  "code": v["reading"]["code"],
                                  "response_dropped":
                                      v["reading"]["response_dropped"],
                                  "receipt_hash": v["receipt_hash"]}
                              for k, v in sen.items()},
            "irritation": {str(k): {"held": v["reading"]["held"],
                                    "recovered": v["reading"]["recovered"],
                                    "delta": v["reading"]["delta"]}
                            for k, v in irr.items()},
            "acute": {str(k): {"toxic": v["reading"]["toxic"],
                               "response_coherence":
                                   v["reading"]["response_coherence"],
                               "snapshot_restored":
                                   v["reading"]["snapshot_restored"]}
                       for k, v in dose.items()},
            "pyrogenicity": {k: v["reading"] for k, v in pyr.items()},
            "leachables": {k: v["reading"] for k, v in lea.items()},
            "two_register": {
                "bare_lane": ("the bare lane verdicts are the φ readings "
                              "(the floors, the γ bands, the computed C_eff / "
                              "Ω_C) — computed from the build's own artifacts"),
                "provenance_seals": ("the provenance seals are the receipt "
                                     "chain (every row's reading is sealed "
                                     "into it, WAV-bound) + the governor's WHY "
                                     "receipt ([DECLARED])"),
            },
        },
        "findings": [
            f"family E: {n_pass}/{N_TESTS} converted tests PASS "
            f"({', '.join(f'{g}={n}' for g, n in group_counts.items())}).",
            "Every external clause's standing is [DECLARED] (the sealed "
            "record); the φ conversion is the replacing artifact; the proving "
            "test computes the verdict from the actual result.",
            "No row is a live biological claim: the readings are the build's "
            "OWN field/instrument readings (the carrier lattice, the atlas "
            "addresses, the rung lanes, the governor's beats, the dose meter) "
            "— never an in-vitro or in-vivo physical result, never a "
            "[MEASURED] parity sold as a live one; the conversion is "
            "[PREDICTED], the artifacts are [VERIFIED].",
            "The replacing artifacts are the bed's OWN faces — the DBW "
            "digit-carrier lattice, the atlas's 43 declared structures and "
            "their rung lanes, the governor's hold check and stop path, the "
            "Law-206 progression, the D7 dose meter's own record, the "
            "emergency brake's predicates, and the estate's own ISO 10993 "
            "compliance battery — never a re-spelled stand-in.",
            "A toxic reading is a structure's C_eff driven BELOW its floor — "
            "SPOKEN (the refusal-as-data code), never a zero: the contact "
            "reading floors at the deep floor φ⁻³ and the cytotoxic response "
            "is the governor's HOLD-FAIL; the whole-body rung-0 contact reads "
            "the never-zero digit 0 and is refused by the registry.",
            "A sensitization is a repeated-exposure response that refuses on "
            "the second challenge (the response digit drops and the challenge "
            "cannot hold C_crit); an irritation is a transient disturbance "
            "that recovers within-γ of C_TARGET with no refusal.",
            "No FIELD READING is ever zero: the floors are φ⁻¹ (the deep "
            "floor φ⁻³); the at-target band is within-γ of C_TARGET.  The "
            "scope is honest — DISCRETE COUNTS are counts (a rung index, a "
            "DBW digit, a thermal-operation count, a foreign-seat count may be "
            "0) and a zero DIFFERENCE / DEVIATION is exact agreement (the "
            "ideal), never a zero level; every failure is a refusal (R2_*) as "
            "data, and the governor's stop is the safety backstop.",
            "The two registers: the bare lane verdicts are the φ readings; "
            "the provenance seals are the receipt chain (every row's reading "
            "sealed, WAV-bound) + the governor's WHY receipt.",
        ],
        "voice": ("the family speaks its refusals on the bed's own faces — a "
                  "toxic reading is below the floor and is named, a sensitized "
                  "response refuses on the second challenge, an irritation "
                  "transient recovers within-γ and never stops the bed, a "
                  "toxic dose window runs the governor's stop and leaves the "
                  "subject as found, and the pyrogenic challenge (the "
                  "over-driven session's own channel + ledger) freezes the "
                  "brake — no field reading is zero, a failure is a record"),
    }
    finalize(data)
    return data


__all__ = [
    "FAMILY", "FAMILY_TITLE", "N_TESTS", "GROUP_SIZES", "VERDICT_CODES",
    "CONVERSION_KINDS", "REFUSAL_CODES", "PHI_ANCHORS",
    "DISCRETE_COUNT_KEYS", "DEVIATION_KEYS",
    "CYTOTOXIC_STRUCTURES", "SENSITIZATION_STRUCTURES", "IRRITATION_RUNGS",
    "DOSE_WINDOWS", "POLICY_FLOOR", "INDUCTION_CYCLES", "IRRITATION_CYCLES",
    "PHI", "PHI_INV", "C_CRIT", "C_TARGET", "GAMMA", "F_BASE", "VOID_GUARD",
    "phi_floor", "within_gamma", "build_rows", "run",
]
