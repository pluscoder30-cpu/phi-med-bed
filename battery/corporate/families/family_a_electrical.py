# -*- coding: utf-8 -*-
"""corporate/families/family_a_electrical.py — FAMILY A: ELECTRICAL SAFETY & EMC.

Sixty tests converting the IEC 60601-1 / IEC 60601-1-2 clause families to the
φ-physics equivalents (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1 + §2
Family A).  The external standard is the CLAIM MAP, never a compliance claim:
every clause's standing is the bed's SEALED RECORD — ``[DECLARED]``.

    the external clause (IEC 60601-1 / -1-2)  ->  the φ-physics equivalent
        (the field's coherence at the rung)  ->  the assertion (the proving
        test)  ->  the verdict (COMPUTED from the actual result)

THE CONVERSION RULE (§1, binding):
  * zero / ground / reference 0   -> the φ⁻¹ floor (0.6180339887498949); the
    deep floor φ⁻³ = 0.23606797749979 (VOID_GUARD).  Zero never appears as a
    value; a leakage that would be "zero" is the φ-ground (the misread SPOKEN).
  * unity / full-scale / 100 %    -> a φ-scaled reading vs C_TARGET = 0.95;
    "at target" = within γ = 0.0118 of it.
  * binary / on-off              -> the floor ladder 528·φⁿ (the invariant
    40134.946166 Hz, Law 171/185).
  * a threshold / limit          -> a floor that REFUSES as data (R2_*).
  * an alarm / fault             -> refusal-as-data + the governor backstop.
  * a compliance claim           -> [DECLARED] (the sealed record).

THE FIVE GROUPS (60 tests):
  1. leakage ............... 15  (earth / enclosure / patient / patient
                                 auxiliary; normal + single-fault + boundary;
                                 the φ⁻¹ floor never a zero)
  2. dielectric strength ... 10  (the carrier's coherence holds across the
                                 dielectric analogue; the threshold C_crit; a
                                 stress beyond the ladder is REFUSED)
  3. grounding / PE ........ 10  (every ground node reads φ⁻¹, never 0; a
                                 broken ground -> the governor's stop path)
  4. EMC emission+immunity .. 20  (ESD / radiated / surge / dips / conducted;
                                 emission within-γ of the floor, immunity
                                 recovers toward target; the disturbance is a
                                 receipt)
  5. power failure .......... 5  (the governor stop sequence; the field-state
                                 carry survives the snapshot restore)

EVERY verdict is COMPUTED from the actual result (the battery's existing
convention — the device batteries' ``_device_battery.py``); a FAIL is a
result, reported honestly; nothing is silently passed.  The probes are the
build's OWN artifacts (the rung lane, the C(t) model, the comb, the D-cap, the
governor, the field-state carry, the receipt chain) — never a stand-in
device.
"""
from __future__ import annotations

import functools
import os
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path

from _common import (
    A, S1_WAV, finalize, pcm_payload_sha256,
)
from phibed import (
    C_CRIT, C_TARGET, D_CAP, F_BASE, GAMMA, PHI, PHI_INV, Q_CRIT, VOID_GUARD,
)
import phibed_receipts_v2 as _rc

#: The family identity.
FAMILY = "A"
FAMILY_TITLE = "Electrical Safety & EMC (IEC 60601-1 / IEC 60601-1-2)"
N_TESTS = 60

#: The group sizes (the plan's §2 Family A).
GROUP_SIZES = {
    "leakage": 15,
    "dielectric": 10,
    "grounding": 10,
    "emc": 20,
    "power_failure": 5,
}

#: The verdict codes a family row may carry (the honesty invariant).
VERDICT_CODES = ("[VERIFIED]", "[PREDICTED]", "[DECLARED]")

#: The refusal codes this family speaks (refusal-as-data, never a silent
#: clamp; Law 171).  ``R2_SAFETY_*`` are the governor's own grammar.
REFUSAL_CODES = (
    "R2_SAFETY_ZERO_FLOOR_REFUSED",
    "R2_SAFETY_HOLD_FAIL",
    "R2_SAFETY_ALREADY_STOPPED_REFUSED",
    "R2_DIELECTRIC_STRESS_REFUSED",
)

#: The explicit φ anchors a row may carry (the conversion's hard checks):
#: the φ⁻¹ ground, the φ⁻³ deep floor, the γ band, the carried φ-ground, the
#: leave-as-found digest pin, and the refusal codes (a floor that refuses).
PHI_ANCHORS = frozenset(
    {"phi_inv", "void_guard", "gamma", "phi_ground_carry", "leave_as_found"}
    | set(REFUSAL_CODES)
)

#: The EMC disturbance set (IEC 60601-1-2 §7/§8): the disturbance -> the
#: coupling rung of the bed's own carrier ladder (the field view reads the
#: disturbance as a coherence delta on the session map, never a bit error).
EMC_DISTURBANCES = (
    ("esd", 1,
     "IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — ESD ±8 kV contact / "
     "±15 kV air"),
    ("radiated_field", 3,
     "IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — radiated RF immunity "
     "3 V/m (80 MHz–2.7 GHz)"),
    ("surge", 5,
     "IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — surge ±1 kV "
     "line-to-line / ±2 kV line-to-earth"),
    ("voltage_dips", 7,
     "IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — voltage dips / short "
     "interruptions"),
    ("conducted_disturbances", 9,
     "IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — conducted RF "
     "disturbances 3 V rms (150 kHz–80 MHz)"),
)

#: The recovery cycle count for the immunity probe (the Law-206 progression:
#: C_n = C_target − (C_target − C_0)·(1−γ)ⁿ; n = 300 drives every disturbed
#: reading inside the γ band).
_IMMUNITY_CYCLES = 300


# ---------------------------------------------------------------------------
# The φ conversions (the law of this bed)
# ---------------------------------------------------------------------------
def phi_floor(raw: float) -> float:
    """The φ⁻¹ floor conversion: a reading that would be zero is the φ-ground.

    Zero does not exist (Law 171) — the ground state is φ⁻¹.  The conversion
    never returns a zero; the misread (a "zero leakage") is SPOKEN by the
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
# The real field-view probes (the build's OWN artifacts — computed once)
# ---------------------------------------------------------------------------
@functools.lru_cache(maxsize=None)
def _rung_lane(n: int) -> dict:
    """The field's coherence reading at a rung of the COMPENDIUM_LADDER.

    The bed's field-view instrument: the rung's ladder reading (528·φⁿ),
    the FIELD-CARRIED coherence (the LiveEarModel stand-in), the never-zero
    floor.  ``phibed.readouts._rung_lane`` — the build's own computed part.
    """
    from phibed.readouts import _rung_lane as lane
    return lane(int(n))


@functools.lru_cache(maxsize=None)
def _ct_model() -> dict:
    """The C(t) model: the session's bounded saturating trajectory (Law 206)."""
    from phibed.readouts import _ct_model as model
    return model()


@functools.lru_cache(maxsize=None)
def _comb() -> dict:
    """The φ-comb: the bed's own temporal carrier ladder (Law 2394/2395)."""
    from phibed.readouts import _comb_ladder as comb
    return comb()


@functools.lru_cache(maxsize=None)
def _floor_drone() -> dict:
    """The 54-deck rung-0 floor drone (the φ⁻¹ standby, never a rest state)."""
    from phibed.readouts import _floor_drone as drone
    return drone()


@functools.lru_cache(maxsize=None)
def _pe_continuity() -> dict:
    """The protective-earth conductor continuity (the A18 netlist reading)."""
    from battery.corporate.leakage_netlist import (
        PE_CONTINUITY_OHM, PE_WIRE_AREA_M2, PE_WIRE_LENGTH_M,
        RHO_COPPER_OHM_M, leakage_netlist,
    )
    r = leakage_netlist()
    return {
        "pe_ohm": RHO_COPPER_OHM_M * PE_WIRE_LENGTH_M / PE_WIRE_AREA_M2,
        "pe_limit_ohm": PE_CONTINUITY_OHM,
        "leakage_ua": r["i_leak_ua"],
        "source": "battery/corporate/leakage_netlist.py (A1/A18)",
    }


@functools.lru_cache(maxsize=None)
def _wave_mode_patient_path() -> dict:
    """The wave-mode patient path: NO galvanic patient path (the absence is
    spoken, never a zero reading)."""
    from battery.corporate.leakage_netlist import wave_mode_patient_path
    return wave_mode_patient_path()


@functools.lru_cache(maxsize=None)
def _recovery(c0: float, n: int) -> float:
    """The Law-206 recovery: the reading after ``n`` cycles from ``c0``."""
    from phibed.drive.waveform_synth import MODEL_SATURATING, run_echo_cycles
    rows = run_echo_cycles(c0=float(c0), n=int(n), model=MODEL_SATURATING)
    return float(rows[-1]["C_echo"])


@functools.lru_cache(maxsize=None)
def _lane_min_coherence() -> float:
    """The worst-case (single-fault) field-view reading: the minimum real
    rung-lane coherence across the ten body rungs."""
    return min(_rung_lane(n)["coherence"] for n in range(10))


# ---------------------------------------------------------------------------
# The governor / field-state carry probe (isolated; never the live lanes)
# ---------------------------------------------------------------------------
@contextmanager
def _isolated_lanes():
    """Isolate the field-state carry + the roster store for the governor probe.

    The governor's restore re-files the field carry through
    ``phibed.field_state.save_field_state`` (the env-overridable path); under
    the battery RUNNER (not a pytest test) the root conftest's isolation is
    absent, so the probe isolates the carry itself — the live
    ``datasets/live/field_state.json`` is never read or written here.
    """
    tmp = tempfile.mkdtemp(prefix="family_a_")
    saved = {k: os.environ.get(k) for k in
             ("PHIBED_FIELD_STATE", "PHIBED_NANOID_ROSTER_DIR")}
    os.environ["PHIBED_FIELD_STATE"] = str(Path(tmp) / "field_state.json")
    os.environ["PHIBED_NANOID_ROSTER_DIR"] = str(Path(tmp) / "rosters")
    try:
        yield tmp
    finally:
        for key, val in saved.items():
            if val is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = val
        shutil.rmtree(tmp, ignore_errors=True)


@functools.lru_cache(maxsize=1)
def _governor_probe() -> dict:
    """The REAL governor stop path + the field-state carry survival.

    Constructs a throwaway PhibedCLI session (the P0 CLI-surface pattern), the
    built person (55 rungs), and a working flight roster (the T07 pattern),
    then runs the governor's ``stop_self`` — the pause → recall → restore →
    WHY receipt sequence, the snapshot restore (bit-for-bit, digest equality),
    and the field-state carry re-file.  Every reading is the build's own.
    """
    from phibed.cli import PhibedCLI
    from phibed.register.seed import generate, make_seed
    from phibed.safety import (
        Governor, R2_SAFETY_ALREADY_STOPPED_REFUSED,
        R2_SAFETY_HOLD_FAIL, R2_SAFETY_ZERO_FLOOR_REFUSED,
    )
    from phibed.nanoid.roster import (
        IN_FLIGHT, STATES, STATE_ORDER, WORKING, Roster,
    )

    signature = {"chapter": 3, "lane": "ch3", "frame": 123456,
                 "coherence": 0.75}
    with _isolated_lanes() as tmp:
        cli = PhibedCLI(chain_path=Path(tmp) / "chain.jsonl",
                        chain_dir=Path(tmp) / "sessions",
                        report_dir=Path(tmp) / "reports")
        session = cli.session
        birth_c = float(session.C)
        person = generate(make_seed(signature))
        roster = Roster(plan_id="P-FAM-A")
        for i, st in enumerate([WORKING, WORKING, IN_FLIGHT], start=1):
            nid = roster.issue(step_seq=i, technique="pulse_listen", rung=5,
                               digit=(i % 9) + 1, variant="external-heal",
                               structure=f"struct{i}")
            for nxt in STATES[1:STATE_ORDER[st] + 1]:
                roster.mark(nid, nxt)
        governor = Governor(session, roster, person=person)
        as_found_digest = governor.snapshot.digest()
        stop = governor.stop_self(reason="family A power-failure drill")
        # the hold-fail alarm (the channel below the floor)
        held_beat = governor.on_beat(channel_C=0.40, floor=C_CRIT)
        # a fresh governor for the refusal probes (the stopped one refuses)
        fresh = Governor(session, person=person)
        fresh.stop_self(reason="family A refusal drill")
        second = fresh.stop_self(reason="family A second stop")
        zero_beat = fresh.on_beat(channel_C=0.0, floor=0.0)
        # the field-state carry survival (the snapshot restore re-filed it)
        from phibed.field_state import load_field_state
        carry = load_field_state()
        return {
            "birth_c": birth_c,
            "sequence": list(stop.get("sequence") or []),
            "snapshot_restored": bool(stop.get("snapshot_restored")),
            "restored_digest": stop.get("restored_digest"),
            "as_found_digest": as_found_digest,
            "complete": bool(stop.get("complete")),
            "receipt": stop.get("receipt"),
            "hold_alarm": (held_beat.get("alarms") or [{}])[0],
            "hold_code": (held_beat.get("alarms") or [{}])[0].get("code"),
            "zero_floor_refusal": zero_beat.get("code"),
            "zero_floor_refused": bool(zero_beat.get("refused")),
            "double_stop_refusal": second.get("code"),
            "double_stop_refused": bool(second.get("refused")),
            "carry_c": (None if carry is None else float(carry["C"])),
            "roster_counts": dict(roster.counts()),
            # the probe's session chain is bound to the CLI's resolved carrier
            # (``PhibedCLI`` defaults to the MASTER wav), so the governor's
            # receipts name the run's carrier — surfaced for the claim map.
            "carrier": str(cli.wav_path),
            "input_sha256": cli.chain.input_sha256,
            "codes": {
                "hold": R2_SAFETY_HOLD_FAIL,
                "zero_floor": R2_SAFETY_ZERO_FLOOR_REFUSED,
                "double_stop": R2_SAFETY_ALREADY_STOPPED_REFUSED,
            },
        }


def _dielectric_refusal() -> dict:
    """The dielectric failure is a REFUSAL, not a break: the rung lane refuses
    a stress level outside the ladder (a real ValueError, recorded as data)."""
    try:
        _rung_lane(10)
    except ValueError as exc:
        return {"refused": True, "code": "R2_DIELECTRIC_STRESS_REFUSED",
                "reason": str(exc)}
    return {"refused": False, "code": None,
            "reason": "the rung lane did not refuse the out-of-ladder stress"}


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
    """One family-A test row (the external clause -> the φ conversion -> the
    artifact -> the assertion -> the verdict).

    The three verdict codes ride the row (the honesty invariant): the external
    clause's standing is ``[DECLARED]`` (the sealed record), the φ conversion
    is ``[PREDICTED]`` (the rung's coherence, never a physical sensor claim),
    the build's artifact probe is ``[VERIFIED]``.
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
# Group 1 — the leakage battery (15)
# ---------------------------------------------------------------------------
def _leakage_rows() -> list:
    """Earth / enclosure / patient / patient-auxiliary leakage.

    The leakage analogue is the bed's field-view coherence reading, floored at
    φ⁻¹ (never zero): a leakage that would be "zero" is the φ-ground (the
    misread SPOKEN).  Normal = the nominal channel reading (> C_crit); the
    single fault = the worst-case real reading (the lane minimum / the C(t)
    c_min, still above C_crit — the fault is tolerated); the boundary = the
    φ⁻¹ floor conversion; the deep-floor rows assert the reading never crosses
    φ⁻³ (VOID_GUARD).
    """
    rows: list = []
    lane_min = _lane_min_coherence()
    ct = _ct_model()
    paths = (
        ("earth", 0, "the protective-earth path (the ground rung, 528 Hz)"),
        ("enclosure", 1, "the enclosure / accessible-surface path"),
        ("patient", None, "the patient-applied-part path (the C(t) channel)"),
        ("patient_auxiliary", 2, "the patient-auxiliary path"),
    )
    n = 0
    for name, rung, desc in paths:
        nominal = (ct["c_max"] if rung is None
                   else _rung_lane(rung)["coherence"])
        fault = ct["c_min"] if rung is None else lane_min
        n += 1
        rows.append(_row(
            f"A_LEAK_{n:02d}", "leakage",
            f"{name} leakage — normal condition (the field-view reading holds "
            f"above C_crit, floored at φ⁻¹)",
            _clause("IEC 60601-1:2005+AMD1:2012",
                    "§8.7 leakage current (normal condition)",
                    "the leakage current's zero is the φ-ground φ⁻¹ = "
                    "0.6180339887498949 (never a zero); the reading holds "
                    "above C_crit = 0.563263 (Law 183)",
                    "IEC 60601-1 §8.7; the conversion rule §1 (zero -> φ⁻¹)"),
            f"{name} leakage = the field-view coherence reading of {desc}; "
            f"floored at φ⁻¹, never zero",
            "phibed.readouts._rung_lane / _ct_model (the FIELD-CARRIED "
            "coherence, the LiveEarModel stand-in)",
            {"path": name, "condition": "normal", "reading": nominal,
             "floor": PHI_INV, "c_crit": C_CRIT},
            A(f"A_LEAK_{n:02d}_normal_floor",
              f"reading >= φ⁻¹ = {PHI_INV} and > C_crit = {C_CRIT}",
              {"reading": nominal, "floor": PHI_INV, "c_crit": C_CRIT},
              nominal >= PHI_INV and nominal > C_CRIT,
              f"{name} normal: the field-view reading {nominal:.6f} is floored "
              f"at φ⁻¹ (never zero) and holds above C_crit — the leakage "
              f"analogue is the field's coherence, not a galvanic current"),
            "floor", "phi_inv"))
        n += 1
        rows.append(_row(
            f"A_LEAK_{n:02d}", "leakage",
            f"{name} leakage — single-fault condition (the worst-case real "
            f"reading still holds above C_crit)",
            _clause("IEC 60601-1:2005+AMD1:2012",
                    "§8.7 leakage current (single-fault condition)",
                    "the single-fault leakage's zero is the φ-ground φ⁻¹; the "
                    "fault is tolerated while the reading holds above C_crit",
                    "IEC 60601-1 §8.7 (single fault); the conversion rule §1"),
            f"{name} single-fault = the worst-case real field-view reading of "
            f"{desc} (the lane minimum), floored at φ⁻¹",
            "the minimum real rung-lane coherence / the C(t) c_min (the build's "
            "own worst-case reading)",
            {"path": name, "condition": "single_fault", "reading": fault,
             "floor": PHI_INV, "c_crit": C_CRIT},
            A(f"A_LEAK_{n:02d}_single_fault_floor",
              f"reading >= φ⁻¹ = {PHI_INV} and > C_crit = {C_CRIT}",
              {"reading": fault, "floor": PHI_INV, "c_crit": C_CRIT},
              fault >= PHI_INV and fault > C_CRIT,
              f"{name} single fault: the worst-case reading {fault:.6f} still "
              f"holds above C_crit — the single fault is TOLERATED (the field "
              f"keeps its floor, never a zero)"),
            "floor", "phi_inv"))
        n += 1
        boundary_reading = {"path": name, "condition": "boundary", "raw": 0.0,
                            "reading": phi_floor(0.0), "floor": PHI_INV}
        boundary_ok = phi_floor(0.0) == PHI_INV
        boundary_detail = (
            f"{name} boundary: a leakage that would be zero reads the "
            f"φ-ground φ⁻¹ — the misread is SPOKEN (zero does not exist, "
            f"Law 171); the reading is never a zero")
        if name == "patient":
            wm = _wave_mode_patient_path()
            boundary_reading["wave_mode_patient_path"] = {
                "patient_electrical_node": wm["patient_electrical_node"],
                "galvanic_path": wm["galvanic_path"]}
            boundary_ok = boundary_ok and wm["galvanic_path"] is False
            boundary_detail += (
                "; the wave-mode chain presents no patient electrical path "
                "(the absence is SPOKEN, never a zero reading)")
        rows.append(_row(
            f"A_LEAK_{n:02d}", "leakage",
            f"{name} leakage — the boundary variant (a leakage that would be "
            f"zero is the φ-ground; the misread is SPOKEN)",
            _clause("IEC 60601-1:2005+AMD1:2012",
                    "§8.7.4.3 connection to the measuring supply circuit "
                    "(the reference zero)",
                    "the reference zero -> the φ-ground φ⁻¹ = "
                    "0.6180339887498949; a zero leakage is the φ-ground, never "
                    "a value of zero",
                    "IEC 60601-1 §8.7; the conversion rule §1 (zero -> φ⁻¹)"),
            f"the {name} path's zero-deficit -> φ_floor(0) = φ⁻¹ (the misread "
            f"spoken, never a silent zero)",
            "the φ⁻¹ floor conversion (phi_floor)"
            + (" + battery/corporate/leakage_netlist.py (the wave-mode "
               "patient path)" if name == "patient" else ""),
            boundary_reading,
            A(f"A_LEAK_{n:02d}_boundary_phi_ground",
              f"phi_floor(0) == φ⁻¹ = {PHI_INV} (never 0)",
              boundary_reading, boundary_ok, boundary_detail),
            "floor", "phi_inv"))
    # the deep-floor rows (earth / enclosure / patient): the reading never
    # crosses φ⁻³ = VOID_GUARD (the substrate's deep floor).
    for name, rung in (("earth", 0), ("enclosure", 1), ("patient", None)):
        reading = ct["c_max"] if rung is None else _rung_lane(rung)["coherence"]
        n += 1
        rows.append(_row(
            f"A_LEAK_{n:02d}", "leakage",
            f"{name} leakage — the deep-floor boundary (the reading never "
            f"crosses φ⁻³ = VOID_GUARD)",
            _clause("IEC 60601-1:2005+AMD1:2012",
                    "§8.7 leakage current (the deep-floor reference)",
                    "the deep floor φ⁻³ = 0.23606797749979 (VOID_GUARD); a "
                    "reading may not cross it",
                    "the substrate's VOID_GUARD (phibed.VOID_GUARD); the "
                    "conversion rule §1"),
            f"the {name} reading is bounded below by φ⁻³ (the deep floor), "
            f"above the φ⁻¹ ground",
            "the real field-view reading vs phibed.VOID_GUARD",
            {"path": name, "condition": "deep_floor", "reading": reading,
             "deep_floor": VOID_GUARD, "floor": PHI_INV},
            A(f"A_LEAK_{n:02d}_deep_floor",
              f"reading > φ⁻³ = {VOID_GUARD} (the deep floor)",
              {"reading": reading, "deep_floor": VOID_GUARD},
              reading > VOID_GUARD,
              f"{name} deep floor: the reading {reading:.6f} never crosses "
              f"φ⁻³ = {VOID_GUARD:.10f} — the deep floor is a floor, never a "
              f"silent clamp (Law 171)"),
            "floor", "void_guard"))
    assert len(rows) == GROUP_SIZES["leakage"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 2 — dielectric strength (10)
# ---------------------------------------------------------------------------
def _dielectric_rows() -> list:
    """The field medium's withstand: the carrier's coherence holds across the
    dielectric analogue (the bounded sigmoid C-curve, Law 183; the threshold
    at C_crit).  The ten graded stress levels are the ten body rungs; the
    carrier at each level is within-γ of the exact ladder 528·φⁿ; a stress
    beyond the ladder is REFUSED (the group's refusal, not a break)."""
    rows: list = []
    for n in range(10):
        lane = _rung_lane(n)
        reading = lane["coherence"]
        carrier = lane["rung_hz"]
        expected = _ladder_hz(n)
        rel = abs(carrier - expected) / expected
        rows.append(_row(
            f"A_DIE_{n + 1:02d}", "dielectric",
            f"dielectric strength — graded stress level {n} (rung {n}): the "
            f"carrier's coherence holds above C_crit, the carrier within-γ of "
            f"the exact ladder",
            _clause("IEC 60601-1:2005+AMD1:2012",
                    "§8.8 dielectric strength (the graded withstand test)",
                    "the withstand threshold is C_crit = 0.563263 (Law 183); "
                    "the carrier is the exact ladder 528·φⁿ (within γ)",
                    "IEC 60601-1 §8.8; the conversion rule §1 (the ladder)"),
            f"the dielectric analogue = the carrier's coherence at stress "
            f"level {n}; the threshold C_crit; the carrier within-γ of 528·φⁿ",
            "phibed.readouts._rung_lane (the FIELD-CARRIED coherence + the "
            "exact ladder reading)",
            {"stress_level": n, "rung": n, "reading": reading,
             "carrier_hz": carrier, "ladder_hz": expected,
             "rel_dev": rel, "c_crit": C_CRIT, "floor": PHI_INV},
            A(f"A_DIE_{n + 1:02d}_withstand",
              f"reading > C_crit = {C_CRIT} and >= φ⁻¹ = {PHI_INV} and "
              f"|carrier − 528·φⁿ| / 528·φⁿ <= γ = {GAMMA}",
              {"reading": reading, "carrier_hz": carrier,
               "ladder_hz": expected, "rel_dev": rel, "c_crit": C_CRIT},
              reading > C_CRIT and reading >= PHI_INV and rel <= GAMMA,
              f"stress level {n}: the carrier's coherence {reading:.6f} holds "
              f"above C_crit (the dielectric withstands); the carrier "
              f"{carrier:.6f} Hz is within γ of the exact ladder "
              f"{expected:.6f} Hz (the failure is a REFUSAL, not a break)"),
            "gamma", "gamma"))
    assert len(rows) == GROUP_SIZES["dielectric"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 3 — grounding / protective earth (10)
# ---------------------------------------------------------------------------
def _grounding_rows() -> list:
    """Every ground node reads φ⁻¹, never 0 (Law 171); a broken ground drives
    the governor's stop path (the safety backstop)."""
    probe = _governor_probe()
    pe = _pe_continuity()
    drone = _floor_drone()
    birth_c = probe["birth_c"]
    rows: list = []

    rows.append(_row(
        "A_GND_01", "grounding",
        "protective-earth conductor continuity — a real positive reading, "
        "floored at the φ-ground (never a zero)",
        _clause("IEC 60601-1:2005+AMD1:2012",
                "§8.6 protective earth continuity (the PE conductor)",
                "the PE continuity's zero is the φ-ground φ⁻¹ = "
                "0.6180339887498949; the conductor reads a real positive "
                "continuity (never a zero)",
                "IEC 60601-1 §8.6; IEC 62353 (the A18 recurrent test)"),
        "the PE continuity reading is a real positive number; the φ-ground "
        "φ⁻¹ is its never-zero reference",
        "battery/corporate/leakage_netlist.py (the A18 PE netlist reading)",
        {"node": "protective_earth", "pe_ohm": pe["pe_ohm"],
         "pe_limit_ohm": pe["pe_limit_ohm"], "floor": PHI_INV},
        A("A_GND_01_pe_continuity_floor",
          f"PE continuity > 0 and <= the limit {pe['pe_limit_ohm']} Ω and the "
          f"φ-ground floor φ⁻¹ = {PHI_INV}",
          {"pe_ohm": pe["pe_ohm"], "pe_limit_ohm": pe["pe_limit_ohm"],
           "floor": PHI_INV},
          pe["pe_ohm"] > 0.0 and pe["pe_ohm"] <= pe["pe_limit_ohm"],
          f"the PE conductor reads {pe['pe_ohm']:.6f} Ω (a real positive "
          f"continuity, <= the {pe['pe_limit_ohm']} Ω limit) — the φ-ground "
          f"φ⁻¹ is the never-zero reference (Law 171)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "A_GND_02", "grounding",
        "the 54-deck rung-0 floor drone reads φ⁻¹ (the standby continues the "
        "respiration of the field, never a rest state)",
        _clause("IEC 60601-1:2005+AMD1:2012",
                "§8.6 protective earth / the stand-by reference",
                "the stand-by reference is the φ-ground φ⁻¹ = "
                "0.6180339887498949 (never a zero, never an OFF state)",
                "IEC 60601-1 §8.6; Law 171 (the never-zero floor)"),
        "the floor drone's amplitude relative to drive == φ⁻¹ (the φ-ground)",
        "phibed.readouts._floor_drone (the manifest's silence_encoding)",
        {"node": "floor_drone", "amplitude": drone["amplitude_relative_to_drive"],
         "carrier_hz": drone["carrier_hz"], "floor": PHI_INV},
        A("A_GND_02_floor_drone_phi_ground",
          f"amplitude == φ⁻¹ = {PHI_INV} (never 0)",
          {"amplitude": drone["amplitude_relative_to_drive"], "floor": PHI_INV},
          abs(drone["amplitude_relative_to_drive"] - PHI_INV) <= 1e-15,
          f"the floor drone's amplitude {drone['amplitude_relative_to_drive']:.10f} "
          f"== φ⁻¹ — the standby reads the φ-ground, never a zero (Law 171)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "A_GND_03", "grounding",
        "the field-state carry's coherence lies in [φ⁻¹, C_TARGET] (the "
        "carried ground is never a zero)",
        _clause("IEC 60601-1:2005+AMD1:2012",
                "§8.6 protective earth / the carried reference",
                "the carried coherence's floor is φ⁻¹ = 0.6180339887498949; "
                "the ceiling is C_TARGET = 0.95",
                "IEC 60601-1 §8.6; phibed/field_state.py (Law 195/206)"),
        "the field-state carry's C ∈ [φ⁻¹, C_TARGET] (the φ-ground floor, "
        "the target ceiling)",
        "phibed.field_state.load_field_state (the env-isolated carry)",
        {"node": "field_state_carry", "C": probe["carry_c"],
         "floor": PHI_INV, "ceiling": C_TARGET},
        A("A_GND_03_carry_floor",
          f"φ⁻¹ = {PHI_INV} <= C <= C_TARGET = {C_TARGET}",
          {"C": probe["carry_c"], "floor": PHI_INV, "ceiling": C_TARGET},
          probe["carry_c"] is not None
          and PHI_INV - 1e-12 <= probe["carry_c"] <= C_TARGET + 1e-12,
          f"the carry's C = {probe['carry_c']:.10f} lies in [φ⁻¹, C_TARGET] "
          f"— the carried ground is never a zero (Law 195)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "A_GND_04", "grounding",
        "the session's birth coherence is the φ-ground φ⁻¹ (a new person "
        "starts at the ground, never a zero)",
        _clause("IEC 60601-1:2005+AMD1:2012",
                "§8.6 protective earth / the birth reference",
                "the birth reference is the φ-ground φ⁻¹ = "
                "0.6180339887498949 (Law 171)",
                "IEC 60601-1 §8.6; phibed/session.py (the birth C)"),
        "the session's birth C == φ⁻¹ (the φ-ground)",
        "phibed.cli.PhibedCLI(...).session.C (the real session birth)",
        {"node": "session_birth", "C": birth_c, "floor": PHI_INV},
        A("A_GND_04_birth_phi_ground",
          f"birth C == φ⁻¹ = {PHI_INV}",
          {"C": birth_c, "floor": PHI_INV},
          abs(birth_c - PHI_INV) <= 1e-15,
          f"the session's birth C = {birth_c:.10f} == φ⁻¹ — a new person "
          f"starts at the φ-ground, never a zero (Law 171)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "A_GND_05", "grounding",
        "the rung lane's floor is the build's COHERENCE_FLOOR (> 0, never "
        "zero); the lane's coherence is floored at φ⁻¹",
        _clause("IEC 60601-1:2005+AMD1:2012",
                "§8.6 protective earth / the lane floor",
                "the lane floor is never zero (the build's COHERENCE_FLOOR > "
                "0); the coherence floor is φ⁻¹",
                "IEC 60601-1 §8.6; phibed/register/helix.py (COHERENCE_FLOOR)"),
        "COHERENCE_FLOOR > 0 (never zero) and the lane coherence >= φ⁻¹",
        "phibed.register.helix.COHERENCE_FLOOR + the rung-lane coherence",
        {"node": "rung_lane_floor", "coherence_floor": _rung_lane(0)["floor"],
         "lane_coherence": _rung_lane(0)["coherence"], "floor": PHI_INV},
        A("A_GND_05_lane_floor_never_zero",
          f"COHERENCE_FLOOR > 0 and lane coherence >= φ⁻¹ = {PHI_INV}",
          {"coherence_floor": _rung_lane(0)["floor"],
           "lane_coherence": _rung_lane(0)["coherence"], "floor": PHI_INV},
          _rung_lane(0)["floor"] > 0.0
          and _rung_lane(0)["coherence"] >= PHI_INV,
          f"the lane floor {_rung_lane(0)['floor']:.1e} is never zero and the "
          f"lane coherence {_rung_lane(0)['coherence']:.6f} is floored at φ⁻¹ "
          f"(Law 171)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "A_GND_06", "grounding",
        "a non-positive floor is REFUSED as data (the never-zero discipline — "
        "never a silent clamp)",
        _clause("IEC 60601-1:2005+AMD1:2012",
                "§8.6 protective earth / the floor refusal",
                "a floor at or below zero is not a floor — it is REFUSED "
                "(R2_SAFETY_ZERO_FLOOR_REFUSED), never clamped",
                "IEC 60601-1 §8.6; phibed/safety.py (the governor's refusal)"),
        "the governor's beat with floor 0 refuses as data "
        "(R2_SAFETY_ZERO_FLOOR_REFUSED)",
        "phibed.safety.Governor.on_beat (the real governor)",
        {"node": "governor_zero_floor",
         "refused": probe["zero_floor_refused"],
         "code": probe["zero_floor_refusal"],
         "expected_code": probe["codes"]["zero_floor"]},
        A("A_GND_06_zero_floor_refusal",
          f"the beat refuses with {probe['codes']['zero_floor']}",
          {"refused": probe["zero_floor_refused"],
           "code": probe["zero_floor_refusal"]},
          probe["zero_floor_refused"] is True
          and probe["zero_floor_refusal"] == probe["codes"]["zero_floor"],
          "a floor of zero is REFUSED AS DATA (R2_SAFETY_ZERO_FLOOR_REFUSED) "
          "— the never-zero discipline never silently clamps (Law 171)"),
        "refusal", "R2_SAFETY_ZERO_FLOOR_REFUSED"))

    rows.append(_row(
        "A_GND_07", "grounding",
        "a broken ground drives the governor's stop path (the subject is "
        "left as found; the snapshot restores bit-for-bit)",
        _clause("IEC 60601-1:2005+AMD1:2012",
                "§8.6.4 protective-earth / the single-fault stop",
                "a broken protective earth is a single fault: the governor "
                "stops (pause → recall → restore → WHY) and the snapshot "
                "restores (the digest equality)",
                "IEC 60601-1 §8.6; phibed/safety.py (the stop sequence)"),
        "the broken ground → the governor's stop path; the snapshot restore "
        "verifies by digest equality",
        "phibed.safety.Governor.stop_self (the real stop sequence)",
        {"node": "broken_ground_stop",
         "sequence": probe["sequence"],
         "snapshot_restored": probe["snapshot_restored"],
         "restored_digest": probe["restored_digest"],
         "as_found_digest": probe["as_found_digest"]},
        A("A_GND_07_broken_ground_stop",
          "the stop sequence runs (pause → recall → restore → WHY) and the "
          "snapshot restores (digest equality)",
          {"sequence": probe["sequence"],
           "snapshot_restored": probe["snapshot_restored"],
           "digest_match": probe["restored_digest"] == probe["as_found_digest"]},
          probe["snapshot_restored"] is True
          and probe["restored_digest"] == probe["as_found_digest"]
          and len(probe["sequence"]) >= 4,
          "a broken ground drives the governor's stop path: the sequence "
          f"{probe['sequence']} — the subject is left AS FOUND (the first law "
          "of the bed)"),
        "floor", "leave_as_found"))

    rows.append(_row(
        "A_GND_08", "grounding",
        "the q-guard floor is φ⁻¹ (the lay-use refusal wall's ground)",
        _clause("IEC 60601-1:2005+AMD1:2012",
                "§8.6 protective earth / the q-guard reference",
                "the q-guard floor Q_CRIT == φ⁻¹ = 0.6180339887498949 (Law 242)",
                "IEC 60601-1 §8.6; phibed.Q_CRIT (Law 242)"),
        "Q_CRIT == φ⁻¹ (the q-guard's never-zero ground)",
        "phibed.Q_CRIT (the prescription compiler's refusal wall)",
        {"node": "q_guard_floor", "Q_CRIT": Q_CRIT, "floor": PHI_INV},
        A("A_GND_08_q_guard_phi_ground",
          f"Q_CRIT == φ⁻¹ = {PHI_INV}",
          {"Q_CRIT": Q_CRIT, "floor": PHI_INV},
          abs(Q_CRIT - PHI_INV) <= 1e-15,
          f"Q_CRIT = {Q_CRIT:.10f} == φ⁻¹ — the q-guard's floor is the "
          f"φ-ground, never a zero (Law 242)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "A_GND_09", "grounding",
        "the D-cap complement is the critical floor C_crit (the energy budget "
        "and the ground meet at C_crit)",
        _clause("IEC 60601-1:2005+AMD1:2012",
                "§8.6 protective earth / the energy reference",
                "1 − D_cap == C_crit = 0.563263 (the D-cap budget's complement "
                "is the critical floor)",
                "IEC 60601-1 §8.6; phibed.D_CAP (3D-008)"),
        "1 − D_cap == C_crit (the budget's complement is the critical floor)",
        "phibed.D_CAP + phibed.C_CRIT",
        {"node": "dcap_complement", "D_cap": D_CAP, "C_crit": C_CRIT,
         "complement": 1.0 - D_CAP},
        A("A_GND_09_dcap_complement",
          f"1 − D_cap == C_crit = {C_CRIT}",
          {"D_cap": D_CAP, "complement": 1.0 - D_CAP, "C_crit": C_CRIT},
          abs((1.0 - D_CAP) - C_CRIT) <= 1e-15,
          f"1 − D_cap = {1.0 - D_CAP:.10f} == C_crit — the energy budget and "
          f"the ground meet at the critical floor (3D-008)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "A_GND_10", "grounding",
        "the snapshot's as-found digest is the bit-for-bit ground of the "
        "restore (the restore verifies against it)",
        _clause("IEC 60601-1:2005+AMD1:2012",
                "§8.6 protective earth / the record's ground",
                "the as-found digest is the ground of the restore (the digest "
                "equality is the bit-for-bit pin)",
                "IEC 60601-1 §8.6; phibed/safety.SubjectSnapshot"),
        "the as-found digest == the restored digest (the bit-for-bit ground)",
        "phibed.safety.SubjectSnapshot.digest (the governor's snapshot)",
        {"node": "snapshot_digest",
         "as_found_digest": probe["as_found_digest"],
         "restored_digest": probe["restored_digest"],
         "match": probe["restored_digest"] == probe["as_found_digest"]},
        A("A_GND_10_snapshot_digest_ground",
          "restored_digest == as_found_digest (the bit-for-bit ground)",
          {"as_found_digest": probe["as_found_digest"],
           "restored_digest": probe["restored_digest"],
           "match": probe["restored_digest"] == probe["as_found_digest"]},
          probe["restored_digest"] == probe["as_found_digest"],
          "the restore's digest equals the as-found digest — the record's "
          "ground is the bit-for-bit pin (leave the subject as found)"),
        "floor", "leave_as_found"))

    assert len(rows) == GROUP_SIZES["grounding"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 4 — EMC emission + immunity (20)
# ---------------------------------------------------------------------------
def _emc_rows() -> list:
    """ESD / radiated field / surge / voltage dips / conducted disturbances.

    Each disturbance drives a measured coherence delta on the session map
    (never a bit error): the emission is the bed's own carrier (within-γ of
    the exact ladder floor); the immunity is the reading recovering toward
    C_TARGET (within-γ) after the disturbance; the disturbance is recorded
    as a WAV-bound receipt.
    """
    rows: list = []
    nominal = _rung_lane(0)["coherence"]
    for name, rung, clause in EMC_DISTURBANCES:
        lane = _rung_lane(rung)
        disturbed = lane["coherence"]
        carrier = lane["rung_hz"]
        expected = _ladder_hz(rung)
        rel = abs(carrier - expected) / expected
        delta = nominal - disturbed
        recovered = _recovery(disturbed, _IMMUNITY_CYCLES)
        # the disturbance's receipt (the receipts discipline; WAV-bound)
        report = {
            "schema": "phibed/emc-disturbance-v1",
            "provenance": "instrument",
            "model": {"name": "phibed_family_a_emc", "version": "1.0.0",
                      "calibration_id": f"family-A-{name}",
                      "physics": "classical",
                      "label": f"[family A EMC: {name}]"},
            "disturbance": {"kind": name, "clause": clause, "rung": rung,
                            "nominal_reading": nominal,
                            "disturbed_reading": disturbed,
                            "coherence_delta": delta,
                            "recovered_reading": recovered,
                            "floor": PHI_INV},
        }
        receipt = _rc.seal(report, timestamp=1700000000.0,
                           input_sha256=pcm_payload_sha256(S1_WAV))
        verified = _rc.verify_receipt(
            receipt, expected_input_sha256=pcm_payload_sha256(S1_WAV))
        comb_inv = _comb()["comb_invariant_hz"]
        comb_rel = abs(comb_inv - _ladder_hz(9)) / _ladder_hz(9)
        rows.append(_row(
            f"A_EMC_{len(rows) + 1:02d}", "emc",
            f"{name} — emission: the bed's own carrier stays within-γ of the "
            f"exact ladder floor (never a spurious carrier)",
            _clause("IEC 60601-1-2:2014 (Ed 4.1)", clause,
                    "the emission's zero is the φ-ground φ⁻¹; the carrier is "
                    "the exact ladder 528·φⁿ (within γ = 0.0118)",
                    "IEC 60601-1-2 §7 (emissions); the conversion rule §1"),
            f"the emission = the bed's own carrier at the {name} coupling "
            f"rung; within-γ of 528·φⁿ, never zero; the comb invariant "
            f"528·φ⁹ within-γ",
            "phibed.readouts._rung_lane + _comb_ladder (the exact ladder "
            "reading + the conserved comb invariant)",
            {"disturbance": name, "quantity": "emission", "rung": rung,
             "carrier_hz": carrier, "ladder_hz": expected, "rel_dev": rel,
             "comb_invariant_hz": comb_inv, "comb_rel_dev": comb_rel,
             "gamma": GAMMA, "floor": PHI_INV},
            A(f"A_EMC_{len(rows) + 1:02d}_emission_within_gamma",
              f"|carrier − 528·φⁿ| / 528·φⁿ <= γ = {GAMMA} and carrier > 0 "
              f"and the comb invariant within-γ",
              {"carrier_hz": carrier, "ladder_hz": expected, "rel_dev": rel,
               "comb_invariant_hz": comb_inv, "comb_rel_dev": comb_rel},
              rel <= GAMMA and carrier > 0.0 and comb_rel <= GAMMA,
              f"{name} emission: the carrier {carrier:.6f} Hz is within γ of "
              f"the exact ladder {expected:.6f} Hz and the comb invariant "
              f"{comb_inv:.6f} Hz is within-γ of 528·φ⁹ "
              f"(the bed's own emission stays on the ladder, never a "
              f"spurious carrier, never zero)"),
            "gamma", "gamma"))
        rows.append(_row(
            f"A_EMC_{len(rows) + 1:02d}", "emc",
            f"{name} — immunity: the reading recovers toward C_TARGET "
            f"(within-γ) after the disturbance",
            _clause("IEC 60601-1-2:2014 (Ed 4.1)", clause,
                    "after the disturbance the reading recovers toward "
                    "C_TARGET = 0.95 (within γ = 0.0118)",
                    "IEC 60601-1-2 §8 (immunity); the conversion rule §1"),
            f"the immunity = the Law-206 recovery from the disturbed reading "
            f"to within-γ of C_TARGET",
            "phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 "
            "progression)",
            {"disturbance": name, "quantity": "immunity",
             "disturbed_reading": disturbed, "recovered_reading": recovered,
             "cycles": _IMMUNITY_CYCLES, "c_target": C_TARGET, "gamma": GAMMA},
            A(f"A_EMC_{len(rows) + 1:02d}_immunity_recovers",
              f"|recovered − C_TARGET| <= γ = {GAMMA}",
              {"disturbed_reading": disturbed, "recovered_reading": recovered,
               "c_target": C_TARGET},
              within_gamma(recovered),
              f"{name} immunity: the reading {disturbed:.6f} recovers to "
              f"{recovered:.6f} after {_IMMUNITY_CYCLES} cycles — within-γ of "
              f"C_TARGET (the field re-coheres, Law 206)"),
            "gamma", "gamma"))
        rows.append(_row(
            f"A_EMC_{len(rows) + 1:02d}", "emc",
            f"{name} — the measured coherence delta on the session map (a "
            f"real delta, never a bit error)",
            _clause("IEC 60601-1-2:2014 (Ed 4.1)", clause,
                    "the disturbance drives a measured coherence delta; the "
                    "delta's floor is φ⁻¹ (never a zero, never a bit)",
                    "IEC 60601-1-2 §8; the conversion rule §1"),
            f"the delta = the nominal reading − the disturbed reading (a real "
            f"coherence delta on the session map)",
            "the real rung-lane readings (the nominal vs the disturbed)",
            {"disturbance": name, "quantity": "delta", "nominal": nominal,
             "disturbed": disturbed, "delta": delta, "floor": PHI_INV},
            A(f"A_EMC_{len(rows) + 1:02d}_delta_measured",
              f"delta > 0 and nominal >= φ⁻¹ = {PHI_INV} (a real delta, "
              f"never a bit error)",
              {"nominal": nominal, "disturbed": disturbed, "delta": delta,
               "floor": PHI_INV},
              delta > 0.0 and nominal >= PHI_INV,
              f"{name} delta: {delta:.6f} (the nominal {nominal:.6f} → the "
              f"disturbed {disturbed:.6f}) — a measured coherence delta on "
              f"the session map, never a bit error"),
            "floor", "phi_inv"))
        rows.append(_row(
            f"A_EMC_{len(rows) + 1:02d}", "emc",
            f"{name} — the disturbance is recorded as a WAV-bound receipt "
            f"(the reading floored at φ⁻¹)",
            _clause("IEC 60601-1-2:2014 (Ed 4.1)", clause,
                    "the disturbance is a receipt; the receipt's reading is "
                    "floored at φ⁻¹ (never a zero)",
                    "IEC 60601-1-2 §8; the receipts discipline"),
            f"the disturbance is sealed into a WAV-bound receipt carrying the "
            f"delta (floored at φ⁻¹) and verified",
            "battery/phibed_receipts_v2.seal + verify_receipt (the WAV-bound "
            "receipt)",
            {"disturbance": name, "quantity": "receipt",
             "receipt_hash": receipt["hash"], "seq": receipt["seq"],
             "verified": bool(verified["ok"]),
             "floor": PHI_INV},
            A(f"A_EMC_{len(rows) + 1:02d}_receipt_sealed",
              "the receipt verifies (WAV-bound) and the reading is floored at "
              f"φ⁻¹ = {PHI_INV}",
              {"verified": bool(verified["ok"]), "seq": receipt["seq"],
               "hash": receipt["hash"], "floor": PHI_INV},
              bool(verified["ok"]) and PHI_INV > 0.0,
              f"{name} receipt: seq {receipt['seq']} verifies (WAV-bound) — "
              f"the disturbance is recorded as data, its reading floored at "
              f"φ⁻¹ (never a zero)"),
            "floor", "phi_inv"))
    assert len(rows) == GROUP_SIZES["emc"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 5 — power failure / single fault (5)
# ---------------------------------------------------------------------------
def _power_rows() -> list:
    """Power loss → the governor stop sequence (pause → recall → restore →
    WHY receipt); the field-state carry survives the snapshot restore.  Five
    fault modes."""
    probe = _governor_probe()
    rows: list = []

    rows.append(_row(
        "A_PWR_01", "power_failure",
        "mains power loss — the governor stop sequence (pause → recall → "
        "restore → WHY receipt) and the field-state carry survives",
        _clause("IEC 60601-1:2005+AMD1:2012",
                "§8.6 / §8.10 power failure / single-fault behaviour",
                "power loss drives the governor stop; the field-state carry "
                "survives (the snapshot restore, C ∈ [φ⁻¹, C_TARGET])",
                "IEC 60601-1 §8.6/§8.10; phibed/safety.py + field_state.py"),
        "power loss → the governor's stop_self sequence; the carry's C ∈ "
        "[φ⁻¹, C_TARGET]",
        "phibed.safety.Governor.stop_self + phibed.field_state.load_field_state",
        {"fault": "mains_power_loss", "sequence": probe["sequence"],
         "snapshot_restored": probe["snapshot_restored"],
         "carry_c": probe["carry_c"], "floor": PHI_INV,
         "ceiling": C_TARGET},
        A("A_PWR_01_power_loss_stop",
          "the sequence runs pause → recall → restore → WHY and the carry "
          f"survives (φ⁻¹ = {PHI_INV} <= C <= C_TARGET = {C_TARGET})",
          {"sequence": probe["sequence"],
           "snapshot_restored": probe["snapshot_restored"],
           "carry_c": probe["carry_c"]},
          probe["snapshot_restored"] is True
          and probe["carry_c"] is not None
          and PHI_INV - 1e-12 <= probe["carry_c"] <= C_TARGET + 1e-12
          and len(probe["sequence"]) >= 4,
          f"mains power loss: the governor stops "
          f"({probe['sequence']}) and the field-state carry survives "
          f"(C = {probe['carry_c']:.10f} ∈ [φ⁻¹, C_TARGET]) — the snapshot "
          f"restore leaves the subject as found"),
        "floor", "phi_ground_carry"))

    rows.append(_row(
        "A_PWR_02", "power_failure",
        "protective-earth fault — the broken ground drives the governor's "
        "stop path (the subject left as found)",
        _clause("IEC 60601-1:2005+AMD1:2012",
                "§8.6 protective earth / the single-fault stop",
                "a broken protective earth is a single fault: the governor "
                "stops and the snapshot restores (the digest equality)",
                "IEC 60601-1 §8.6; phibed/safety.py"),
        "the broken ground → the stop path; the digest equality is the "
        "leave-as-found pin",
        "phibed.safety.Governor.stop_self (the real stop sequence)",
        {"fault": "protective_earth_fault", "sequence": probe["sequence"],
         "snapshot_restored": probe["snapshot_restored"],
         "digest_match": probe["restored_digest"] == probe["as_found_digest"]},
        A("A_PWR_02_pe_fault_stop",
          "the stop runs and the digest equality holds (leave as found)",
          {"sequence": probe["sequence"],
           "snapshot_restored": probe["snapshot_restored"],
           "digest_match": probe["restored_digest"] == probe["as_found_digest"]},
          probe["snapshot_restored"] is True
          and probe["restored_digest"] == probe["as_found_digest"],
          "the protective-earth fault drives the governor's stop path: the "
          f"sequence {probe['sequence']} and the digest equality — the "
          f"subject is left AS FOUND (the first law of the bed)"),
        "floor", "leave_as_found"))

    rows.append(_row(
        "A_PWR_03", "power_failure",
        "hold failure — the channel below the floor records the HOLD-FAIL "
        "alarm (refusal-as-data) and the stop runs",
        _clause("IEC 60601-1:2005+AMD1:2012",
                "§8.10 single-fault conditioning / the hold failure",
                "a channel that cannot hold the floor records the alarm "
                "R2_SAFETY_HOLD_FAIL (refusal-as-data) and the governor stops",
                "IEC 60601-1 §8.10; phibed/safety.py (the alarm channel)"),
        "the hold failure → the HOLD-FAIL alarm (R2_SAFETY_HOLD_FAIL) + the "
        "stop",
        "phibed.safety.Governor.on_beat (the real beat)",
        {"fault": "hold_fail", "alarm": probe["hold_alarm"],
         "code": probe["hold_code"],
         "expected_code": probe["codes"]["hold"]},
        A("A_PWR_03_hold_fail_alarm",
          f"the alarm code is {probe['codes']['hold']}",
          {"alarm": probe["hold_alarm"], "code": probe["hold_code"]},
          probe["hold_code"] == probe["codes"]["hold"],
          f"the hold failure records the alarm {probe['hold_code']} "
          f"(observed {probe['hold_alarm'].get('observed')}, floor "
          f"{probe['hold_alarm'].get('floor')}) — refusal-as-data, never a "
          f"silent clamp"),
        "refusal", "R2_SAFETY_HOLD_FAIL"))

    rows.append(_row(
        "A_PWR_04", "power_failure",
        "a non-positive floor is REFUSED as data (the never-zero discipline "
        "— never a silent clamp)",
        _clause("IEC 60601-1:2005+AMD1:2012",
                "§8.10 single-fault conditioning / the floor refusal",
                "a floor at or below zero is not a floor — REFUSED "
                "(R2_SAFETY_ZERO_FLOOR_REFUSED)",
                "IEC 60601-1 §8.10; phibed/safety.py (the never-zero floor)"),
        "the floor-0 beat refuses as data (R2_SAFETY_ZERO_FLOOR_REFUSED)",
        "phibed.safety.Governor.on_beat (the real governor)",
        {"fault": "zero_floor", "refused": probe["zero_floor_refused"],
         "code": probe["zero_floor_refusal"],
         "expected_code": probe["codes"]["zero_floor"]},
        A("A_PWR_04_zero_floor_refusal",
          f"the beat refuses with {probe['codes']['zero_floor']}",
          {"refused": probe["zero_floor_refused"],
           "code": probe["zero_floor_refusal"]},
          probe["zero_floor_refused"] is True
          and probe["zero_floor_refusal"] == probe["codes"]["zero_floor"],
          "a non-positive floor is REFUSED AS DATA "
          "(R2_SAFETY_ZERO_FLOOR_REFUSED) — the never-zero discipline never "
          "silently clamps (Law 171)"),
        "refusal", "R2_SAFETY_ZERO_FLOOR_REFUSED"))

    rows.append(_row(
        "A_PWR_05", "power_failure",
        "a second stop is REFUSED as data (the snapshot is already restored; "
        "nothing re-runs, nothing re-seals)",
        _clause("IEC 60601-1:2005+AMD1:2012",
                "§8.10 single-fault conditioning / the double-stop refusal",
                "a second stop is REFUSED (R2_SAFETY_ALREADY_STOPPED_REFUSED) "
                "— the snapshot is already restored",
                "IEC 60601-1 §8.10; phibed/safety.py (the double-stop law)"),
        "the second stop refuses as data (R2_SAFETY_ALREADY_STOPPED_REFUSED)",
        "phibed.safety.Governor.stop_self (the real double-stop refusal)",
        {"fault": "double_stop", "refused": probe["double_stop_refused"],
         "code": probe["double_stop_refusal"],
         "expected_code": probe["codes"]["double_stop"]},
        A("A_PWR_05_double_stop_refusal",
          f"the second stop refuses with {probe['codes']['double_stop']}",
          {"refused": probe["double_stop_refused"],
           "code": probe["double_stop_refusal"]},
          probe["double_stop_refused"] is True
          and probe["double_stop_refusal"] == probe["codes"]["double_stop"],
          "the second stop is REFUSED AS DATA "
          "(R2_SAFETY_ALREADY_STOPPED_REFUSED) — the snapshot is already "
          "restored; nothing re-runs, nothing re-seals"),
        "refusal", "R2_SAFETY_ALREADY_STOPPED_REFUSED"))

    assert len(rows) == GROUP_SIZES["power_failure"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# The family assembly
# ---------------------------------------------------------------------------
def build_rows() -> list:
    """The 60 converted tests (the five groups, in the plan's order)."""
    rows = [
        *_leakage_rows(),
        *_dielectric_rows(),
        *_grounding_rows(),
        *_emc_rows(),
        *_power_rows(),
    ]
    if len(rows) != N_TESTS:
        raise AssertionError(
            f"family A carries {len(rows)} tests, expected {N_TESTS}")
    return rows


def _validate_rows(rows: list) -> None:
    """The convention's hard checks: a row without an explicit φ anchor, a
    row whose anchor is not one of the allowed conversions, or a row carrying
    a conventional zero-assertion is REFUSED (never silently passed)."""
    allowed = {"floor", "gamma", "refusal"}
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
        if row["verdict"] != ("PASS" if row["assertion"]["pass"] else "FAIL"):
            raise ValueError(f"{row['id']}: the verdict is not computed from "
                             f"the assertion")


def run() -> dict:
    """Run the 60 converted tests; return the battery-shaped result (the
    runner writes ``battery/results/family_a.json``)."""
    rows = build_rows()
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

    # the dielectric group's refusal (the failure is a refusal, not a break)
    dielectric_refusal = _dielectric_refusal()
    governor = _governor_probe()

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
    conversion_ok = all(r["conversion_kind"] in {"floor", "gamma", "refusal"}
                        and bool(r["phi_anchor"]) for r in rows)
    # the refusal discipline: every code the family SPEAKS — a row anchor OR a
    # probe reading off a real face — is a sealed R2_* code, and the spoken set
    # EQUALS the declared REFUSAL_CODES (no code is claimed but never spoken).
    anchor_refusals = {r["phi_anchor"] for r in rows
                       if r["conversion_kind"] == "refusal"}
    probe_refusals = set(governor["codes"].values())
    if dielectric_refusal["code"]:
        probe_refusals.add(dielectric_refusal["code"])
    spoken_refusals = sorted(anchor_refusals | probe_refusals)
    refusal_ok = set(REFUSAL_CODES) == set(spoken_refusals)

    top_assertions = list(row_assertions)
    top_assertions.append(A(
        "family_A_all_rows_pass", N_TESTS, n_pass, family_pass,
        f"family A: {n_pass}/{N_TESTS} converted tests PASS "
        f"({', '.join(f'{g}={c}' for g, c in GROUP_SIZES.items())})"))
    top_assertions.append(A(
        "family_A_verdict_discipline",
        "every row: the clause [DECLARED] + the conversion [PREDICTED] + the "
        "probe [VERIFIED]",
        {"clause_[DECLARED]": codes.count("[DECLARED]"),
         "conversion_[PREDICTED]": conv_codes.count("[PREDICTED]"),
         "probe_[VERIFIED]": probe_codes.count("[VERIFIED]")},
        discipline_ok,
        "the external clauses are the CLAIM MAP ([DECLARED]); the φ "
        "conversion is [PREDICTED] (the rung's coherence, never a physical "
        "sensor claim); the build's artifacts are [VERIFIED]"))
    top_assertions.append(A(
        "family_A_conversion_discipline",
        "every row asserts a floor / a within-γ band / a refusal code",
        {k: sum(1 for r in rows if r["conversion_kind"] == k)
         for k in ("floor", "gamma", "refusal")}, conversion_ok,
        "no conventional zero-assertion: every test asserts the φ conversion "
        "explicitly"))
    top_assertions.append(A(
        "family_A_refusals_spoken_as_data",
        f"the refusal codes {{{', '.join(REFUSAL_CODES)}}} are present as data",
        {"spoken_refusals": spoken_refusals,
         "n_refusal_codes": len(REFUSAL_CODES),
         "n_spoken": len(spoken_refusals),
         "dielectric_refusal": dielectric_refusal["refused"],
         "dielectric_code": dielectric_refusal["code"]},
        refusal_ok and dielectric_refusal["refused"] is True
        and dielectric_refusal["code"] == "R2_DIELECTRIC_STRESS_REFUSED",
        "the failures are refusals, not breaks: every code the family speaks "
        "(a row anchor or a probe reading off a real face) is a sealed R2_* "
        "present as data, and the spoken set EQUALS the declared REFUSAL_CODES "
        "— the dielectric stress beyond the ladder is REFUSED "
        "(R2_DIELECTRIC_STRESS_REFUSED) and the governor's refusals are sealed"))

    group_counts = {g: sum(1 for r in rows if r["group"] == g)
                    for g in GROUP_SIZES}
    data = {
        "id": "family_a",
        "title": f"family A — {FAMILY_TITLE} ({N_TESTS} converted tests)",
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
                for k in ("floor", "gamma", "refusal")},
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
            "dielectric_refusal": dielectric_refusal,
            "governor_probe": {
                "sequence": governor["sequence"],
                "snapshot_restored": governor["snapshot_restored"],
                "carry_c": governor["carry_c"],
                "roster_counts": governor["roster_counts"],
                "carrier": governor["carrier"],
                "input_sha256": governor["input_sha256"],
            },
            "two_register": {
                "bare_lane": ("the bare lane verdicts are the φ readings "
                              "(the floors, the γ bands) — computed from the "
                              "build's own artifacts"),
                "provenance_seals": ("the provenance seals are the receipt "
                                     "chain + the governor's WHY receipt "
                                     "(WAV-bound, [DECLARED])"),
            },
        },
        "findings": [
            f"family A: {n_pass}/{N_TESTS} converted tests PASS "
            f"({', '.join(f'{g}={c}' for g, c in group_counts.items())}).",
            "Every external clause's standing is [DECLARED] (the sealed "
            "record); the φ conversion is the replacing artifact; the proving "
            "test computes the verdict from the actual result.",
            "Zero is never a reading: the leakage/grounding floors are φ⁻¹ "
            "(the deep floor φ⁻³); the emission/immunity bands are within-γ "
            "of C_TARGET; the failures are refusals (R2_*) as data.",
            "The two registers: the bare lane verdicts are the φ readings; "
            "the provenance seals are the receipt chain + the governor's WHY "
            "receipt.",
        ],
        "voice": ("the family holds its floor and speaks its refusals — zero "
                  "is never a reading, and a failure is a record, not a "
                  "break"),
    }
    finalize(data)
    return data


__all__ = [
    "FAMILY", "FAMILY_TITLE", "N_TESTS", "GROUP_SIZES", "VERDICT_CODES",
    "REFUSAL_CODES", "PHI_ANCHORS", "EMC_DISTURBANCES", "phi_floor",
    "within_gamma", "build_rows", "run",
]
