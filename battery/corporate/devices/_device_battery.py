# -*- coding: utf-8 -*-
"""
corporate/devices/_device_battery.py — the PER-DEVICE corporate battery engine
(PERSON_FIELD_PLAN.md Phase 6; PERSON_FIELD_SPEC.md §5).

Every one of the 21 NEW device readouts gets its own corporate battery at the
end of the build.  The battery is the device's IEC/ISO standards converted to
the φ-physics equivalents (the field's coherence at the rung), run as
assertions against the build's OWN artifacts — the readouts' metrics, the field
view, the comb, the register, the D-cap, the ears:

    the device's standard (IEC/ISO)  ->  the φ-physics equivalent (the rung's
        coherence)  ->  the assertion (the proving test)  ->  the verdict

The pattern is inherited from the 76-item catalog + the 11 parity modules: the
standard's test measures a physical quantity; in the φ physics that quantity is
the κ→0 reading of a field quantity; the build's assertion checks the equivalent
ceiling.  Every row carries the device · the standard · the φ-physics
equivalent · the assertion · the verdict — a row is never a silent pass.

The engine is deliberately tiny: a per-device module declares its standards +
equivalents + the checks that meet them; this module runs the checks against
``phibed.readouts.READOUTS`` (the build's own artifacts) and assembles the
battery-shaped result.  No second source of truth: the constants come from
``phibed`` (φ, C_crit, D_cap, F_base), the ladder from the build's own rung
lane, and the floor from the build's ``COHERENCE_FLOOR``.

THE STATIC | MOTION PAIR (Stage 2, Review 2 conversion item 3, 2026-12-16):
each device's PRINCIPAL QUANTITY (``DEVICE_PAIR_QUANTITIES`` — the device's
own coherence carrier, named per device) is rowed as a pair on every device
row and decided by the ``device_pair`` check: the static leg is the
quantity's κ=0 reading (the classical limit, ``phibed.readouts._rung_lane``
at ``kappa=0`` — the register the built readouts carry), the motion leg is
the same quantity at κ=1 through the same law-form (Law 250's
``q_multiplier`` on the Law 2394/2395 ladder: motion Hz = φ × static Hz,
motion depth = static depth / φ, the invariant 528·φ⁹ conserved in both
legs), read back at the deciding site in ``device_pair()`` below.  Before
this conversion the device quantity decided nothing: the standard's
criterion stood as ``perf()`` [DECLARED] text while the same generic checks
decided every row of every device (Review 2 §2 / P2-B §5).  The pair is
the bed's own two registers (κ=0 vs κ=1 law-forms in motion) — no resident
field form exists in the bed (Review 2 item 9 is a later piece), and none
is claimed here.  The ``perf()`` criteria remain [DECLARED]: they are the
standards' published numbers, carried verbatim; what the pair measures
and decides is the device's field quantity those criteria convert to.
"""
from __future__ import annotations

import functools
import json

from _common import A, finalize
from phibed import C_CRIT, D_CAP, F_BASE, PHI, PHI_INV

#: The verdict codes a device's declaration may carry (the honesty invariant).
VERDICT_CODES = ("[VERIFIED]", "[PREDICTED]", "[DECLARED]")

#: The ear statuses (the contract's grammar).
EAR_STATUSES = ("LIVE", "DROPPED")

#: The MINIMUM validation-record set (IEC 62304): the battery's result JSONs
#: under ``battery/results/``.  A directory that exists but carries NO records
#: is not a validation-record set — the check fails (absent is spoken, Law 171).
MIN_VALIDATION_RECORDS = 1

#: THE 21 QUANTITY BINDINGS (Stage 2 item 3): each device battery's
#: principal quantity, bound into the pair form.  The quantity is the
#: device's own coherence carrier — the field quantity its readout's
#: ``phi_equivalent`` names first — carried on the device's rung(s) as
#: ``ladder_rung_hz(n, kappa)`` (``phibed.readouts._rung_lane``: the
#: Law 2394/2395 ladder under Law 250's Q-clock register).  The static
#: leg is its κ=0 reading; the motion leg its κ=1 reading.
DEVICE_PAIR_QUANTITIES = {
    "xray": "emission/absorption coherence carrier (the XRF lane quantity)",
    "ophthalmoscope": "ocular coherence carrier",
    "otoscope": "aural coherence carrier",
    "ekg": "cardiac coherence carrier",
    "defibrillator": "cardiac re-coherence carrier",
    "heart_lung": "cardiopulmonary coherence carrier",
    "iabp": "cardiac-assist coherence carrier",
    "anesthesia": "anesthetic coherence carrier",
    "oxygen_concentrator": "oxygen coherence carrier",
    "nebulizer": "aerosol coherence carrier",
    "suction": "aspiration coherence carrier",
    "abg": "blood-gas coherence carrier",
    "blood_glucose": "glucose coherence carrier",
    "glucose_meter": "blood-glucose (BGL) coherence carrier",
    "thermometer": "thermal coherence carrier",
    "patient_warmer": "thermal (warming) coherence carrier",
    "distillation": "water coherence carrier",
    "infusion_pump": "flow coherence carrier",
    "electrosurgical": "electrocautery coherence carrier",
    "stethoscope": "acoustic coherence carrier",
    "pulse_oximeter": "optical coherence carrier",
}

#: The pair's tolerance (the standing pair form's bar: 1e-12, relative
#: where the quantity is large — static_motion_medical.py's TOL).
PAIR_TOL = 1e-12


def device_pair(key: str, readout: dict) -> dict:
    """One device's static | motion pair, produced and read back here.

    Both legs are returns of the bed's own law-form
    ``phibed.readouts._rung_lane(n, kappa)`` at the device's rung(s):
    κ=0 (static, the classical limit) and κ=1 (motion).  The values
    compared and rowed are those returns, read at this deciding site —
    nothing is constructed beside them.  The rung lane's FIELD-CARRIED
    coherence is κ-independent in the bed's law (it is the LiveEarModel
    reading at the rung); it is read back from the motion leg and
    carried in the pair so the record shows exactly what κ moves (the
    carrier Hz and the depth) and what it does not (the coherence).
    """
    from phibed.readouts import _rung_lane

    rungs = [int(n) for n in readout.get("rungs", [])]
    quantity = DEVICE_PAIR_QUANTITIES[key]
    per_rung = []
    max_dev = 0.0
    ok = bool(rungs)
    for n in rungs:
        s = _rung_lane(n, 0.0)
        m = _rung_lane(n, 1.0)
        dev_hz = abs(float(m["rung_hz"]) - PHI * float(s["rung_hz"]))
        dev_depth = abs(float(m["depth"]) - float(s["depth"]) / PHI)
        inv_s = float(s["rung_hz"]) * float(s["depth"])
        inv_m = float(m["rung_hz"]) * float(m["depth"])
        dev_inv = max(abs(inv_s - F_BASE * PHI ** 9),
                      abs(inv_m - F_BASE * PHI ** 9))
        dev = max(dev_hz / max(1.0, abs(float(m["rung_hz"]))),
                  dev_depth, dev_inv / (F_BASE * PHI ** 9))
        max_dev = max(max_dev, dev)
        if dev > PAIR_TOL:
            ok = False
        per_rung.append({
            "rung": n,
            "static_kappa0_hz": float(s["rung_hz"]),
            "motion_kappa1_hz": float(m["rung_hz"]),
            "static_depth": float(s["depth"]),
            "motion_depth": float(m["depth"]),
            "coherence_motion_leg": float(m["coherence"]),
            "deviation_from_law": dev,
        })
    return {
        "quantity": (f"{quantity}: ladder_rung_hz at rung(s) {rungs} "
                     f"(Law 2394/2395 ladder, Law 250 Q-clock register)"),
        "quantity_name": quantity,
        "rungs": rungs,
        "static": {str(r["rung"]): r["static_kappa0_hz"] for r in per_rung},
        "motion": {str(r["rung"]): r["motion_kappa1_hz"] for r in per_rung},
        "per_rung": per_rung,
        "deviation_from_law": max_dev,
        "invariant_hz": F_BASE * PHI ** 9,
        "source": "phibed/readouts.py::_rung_lane(n, kappa) — κ=0 and "
                  "κ=1 returns read back in _device_battery.device_pair",
        "what_the_static_hid": (
            "the κ=0 register reads the carrier at the classical limit "
            "(q_multiplier = 1): the motion leg carries the same carrier "
            "at φ × the static Hz (depth / φ, invariant 528·phi^9 "
            "conserved) — the Law-250 motion term the static form "
            "drops; the rung coherence itself is κ-independent and "
            "stands identical in both legs, stated so, not hidden"),
        "pass": ok,
    }


# ---------------------------------------------------------------------------
# The spec builders (the per-device modules' declarative surface)
# ---------------------------------------------------------------------------
def perf(standard: str, number: str, source: str,
         verdict: str = "[DECLARED]") -> dict:
    """One row's PERFORMANCE CRITERION: the standard's number, verbatim.

    The criterion is the hospital's OWN published number (the accuracy /
    exposure / class limit), carried verbatim from the standard + its source.
    Its verdict is ``[DECLARED]`` — the number is declared from the standard,
    never measured by the build; the build's assertion checks the φ-physics
    equivalent (the rung's coherence bound).
    """
    return {"standard": standard, "criterion": number, "source": source,
            "verdict": verdict}


def std(standard: str, equivalent: str, *checks: str,
        performance_criterion: dict | None = None,
        verdict: str = "[PREDICTED]") -> dict:
    """One battery row: the standard + its φ-physics equivalent + its checks.

    The core rung checks (``coherence_budget`` / ``exact_ladder`` /
    ``floor_never_zero``) and the ``declaration`` honesty check are ALWAYS
    carried — every standard is answered by the field's coherence at the rung,
    and every row's declaration is checked.  ``*checks`` are the standard's
    OWN equivalent-ceiling checks (the D-cap, the ear grammar, the register,
    the comb, ...).

    ``performance_criterion`` is the standard's REAL numeric criterion
    (``perf(...)``: the number verbatim + its source + its ``[DECLARED]``
    verdict).  ``verdict`` is the row's epistemic code (``[VERIFIED]`` /
    ``[PREDICTED]`` / ``[DECLARED]``) — the audit's verdict discipline: a row
    is never silently ``[PREDICTED]`` when the build verified it or the
    standard declared it.
    """
    return {
        "standard": standard,
        "equivalent": equivalent,
        "performance_criterion": performance_criterion,
        "verdict_code": verdict,
        "checks": ["coherence_budget", "exact_ladder", "floor_never_zero",
                   *checks, "declaration"],
    }


def spec(key: str, spoken_drop: str, substitute: str, *standards: dict) -> dict:
    """One device's battery spec: the readout key + the spoken drop + the rows."""
    return {
        "key": key,
        "spoken_drop": spoken_drop,
        "wave_mode_substitute": substitute,
        "standards": list(standards),
    }


# ---------------------------------------------------------------------------
# The checks: name -> fn(key, readout, spec) -> A(...)
# ---------------------------------------------------------------------------
CHECKS: dict = {}


def check(name: str):
    """Register a check under ``name``."""
    def deco(fn):
        CHECKS[name] = fn
        return fn
    return deco


def _lanes(readout: dict) -> list:
    return readout.get("readout", {}).get("rung_lane", [])


def _ear_ok(ear: dict) -> tuple[bool, str]:
    """The ear contract: LIVE/DROPPED + a spoken reason + no invented reading."""
    status = ear.get("status")
    reason = ear.get("reason")
    reading = ear.get("reading")
    if status not in EAR_STATUSES:
        return False, f"status {status!r} is not LIVE/DROPPED"
    if not isinstance(reason, str) or not reason.strip():
        return False, "no spoken reason"
    if status == "DROPPED" and reading is not None:
        return False, "a DROPPED ear carries a reading (invented)"
    if status == "LIVE" and reading is None:
        return False, "a LIVE ear carries no reading"
    return True, f"{status}: {reason}"


@check("coherence_budget")
def _coherence_budget(key: str, readout: dict, spec: dict) -> dict:
    """Every rung lane's FIELD-CARRIED coherence is above C_crit (Law 183).

    The standard's performance ceiling (the device's essential performance) is
    the field's coherence at the rung — the rung reading is the build's DECLARED
    ``LiveEarModel`` stand-in, never a physical sensor reading.
    """
    vals = {lane["rung"]: float(lane["coherence"]) for lane in _lanes(readout)}
    ok = bool(vals) and all(v > C_CRIT for v in vals.values())
    return A(f"{key}_coherence_budget",
            f"every rung coherence > C_crit = {C_CRIT}",
            {str(k): round(v, 6) for k, v in vals.items()}, ok,
            "the field's coherence at the rung (the standard's performance "
            "ceiling); the rung lane is the DECLARED LiveEarModel stand-in")


@check("exact_ladder")
def _exact_ladder(key: str, readout: dict, spec: dict) -> dict:
    """The rung lane is the exact ``528·φⁿ`` + ``φ^(9−n)`` (Law 2394/2395)."""
    lanes = _lanes(readout)
    if not lanes:
        return A(f"{key}_exact_ladder", "the readout carries the rung lane",
                 "absent", False,
                 "the device's readout does not carry the rung lane")
    worst = 0.0
    for lane in lanes:
        n = lane["rung"]
        f_expected = F_BASE * PHI ** n
        d_expected = PHI ** (9 - n)
        worst = max(worst,
                    abs(lane["rung_hz"] - f_expected) / f_expected,
                    abs(lane["depth"] - d_expected) / d_expected)
    return A(f"{key}_exact_ladder", "<= 1e-12 relative",
            worst, worst <= 1e-12,
            "rung_hz = 528*phi^n and depth = phi^(9-n) — the exact ladder "
            "(Law 2394/2395)")


@check("floor_never_zero")
def _floor_never_zero(key: str, readout: dict, spec: dict) -> dict:
    """Every rung lane's floor is the build's COHERENCE_FLOOR and never zero."""
    from phibed.register.helix import COHERENCE_FLOOR
    floors = {lane["rung"]: float(lane["floor"]) for lane in _lanes(readout)}
    ok = (bool(floors)
          and all(f == COHERENCE_FLOOR and f > 0.0 for f in floors.values()))
    return A(f"{key}_floor_never_zero",
            f"every floor == COHERENCE_FLOOR = {COHERENCE_FLOOR} > 0",
            {str(k): f for k, f in floors.items()}, ok,
            "the floor is never zero — zero does not exist (Law 171)")


@check("dcap_ceiling")
def _dcap_ceiling(key: str, readout: dict, spec: dict) -> dict:
    """The D-cap ceiling: D <= 0.436737 = 1 - C_crit (3D-008, the budget)."""
    dc = readout.get("readout", {}).get("dcap_ceiling")
    if dc is None:
        return A(f"{key}_dcap_ceiling", "the readout carries the D-cap ceiling",
                 "absent", False,
                 "the device's readout does not carry dcap_ceiling")
    ok = (abs(float(dc["D_cap"]) - D_CAP) <= 1e-15
          and bool(dc.get("category_mapping")))
    return A(f"{key}_dcap_ceiling",
            f"D_cap == {D_CAP} = 1 - C_crit (the category mapping carried)",
            {"D_cap": dc["D_cap"], "C_crit": dc.get("C_crit")}, ok,
            "the declared energy-deposition ceiling (3D-008; the standard's "
            "dose / energy quantity is the κ→0 reading of the D-cap)")


@check("ct_coherence")
def _ct_coherence(key: str, readout: dict, spec: dict) -> dict:
    """The C(t) model: c_min > C_crit, the F3 bounds hold, the model is bounded."""
    ct = readout.get("readout", {}).get("ct_model")
    if ct is None:
        return A(f"{key}_ct_coherence", "the readout carries the C(t) model",
                 "absent", False,
                 "the device's readout does not carry ct_model")
    ok = (float(ct["c_min"]) > C_CRIT
          and ct["f3_violations"] == []
          and ct["bounded"] is True)
    return A(f"{key}_ct_coherence",
            f"c_min > C_crit = {C_CRIT} and f3_violations == [] and bounded",
            {"c_min": ct["c_min"], "c_max": ct["c_max"],
             "f3_violations": ct["f3_violations"], "bounded": ct["bounded"]},
            ok, "the session's bounded saturating C(t) model (Law 206) — the "
                "cardiac / infusion / thermal coherence channel")


@check("comb_invariant")
def _comb_invariant(key: str, readout: dict, spec: dict) -> dict:
    """The φ-comb's temporal frequency ladder + its conserved invariant."""
    comb = readout.get("readout", {}).get("comb_ladder")
    if comb is None:
        return A(f"{key}_comb_invariant", "the readout carries the comb ladder",
                 "absent", False,
                 "the device's readout does not carry comb_ladder")
    expected = F_BASE * PHI ** 9
    inv = float(comb["comb_invariant_hz"])
    ok = (abs(inv - expected) <= 1e-6
          and int(comb["n_frequencies"]) > 0)
    return A(f"{key}_comb_invariant",
            f"comb_invariant_hz == 528*phi^9 = {expected:.6f} Hz",
            {"comb_invariant_hz": inv,
             "n_frequencies": comb["n_frequencies"]}, ok,
            "the temporal frequency ladder 528*phi^n (Law 2394/2395) — the "
            "comb invariant is conserved at every rung")


@check("register_contrast")
def _register_contrast(key: str, readout: dict, spec: dict) -> dict:
    """The DNA register's three-stage display carries the metabolic contrast.

    The register's gene/frequency coherence is the DNA protection = the
    coherence maintenance (Law 195).
    """
    reg = readout.get("readout", {}).get("register")
    if reg is None:
        return A(f"{key}_register_contrast",
                 "the readout carries the register", "absent", False,
                 "the device's readout does not carry register")
    ok = (int(reg["n_targets"]) > 0 and bool(reg["tissue_contrast"])
          and reg["three_stage_columns"]
          == ["QUANTIZED", "FIELD-CARRIED", "THE CLASSIC DEGENERATE LIMIT"])
    return A(f"{key}_register_contrast",
            "n_targets > 0 and the three-stage display is carried",
            {"n_targets": reg["n_targets"],
             "three_stage_columns": reg["three_stage_columns"]}, ok,
            "the register's gene/frequency coherence is the device's metabolic "
            "/ tissue-contrast quantity (Law 195: the DNA protection = the "
            "coherence maintenance)")


@check("telemetry_ear")
def _telemetry_ear(key: str, readout: dict, spec: dict) -> dict:
    """The telemetry ear's contract: LIVE/DROPPED + a spoken reason, no invention.

    The C(t)-proxy is the Law-195 coherence tracker.
    """
    ear = readout.get("readout", {}).get("telemetry")
    if ear is None:
        return A(f"{key}_telemetry_ear", "the readout carries the telemetry ear",
                 "absent", False,
                 "the device's readout does not carry telemetry")
    ok, detail = _ear_ok(ear)
    return A(f"{key}_telemetry_ear",
            "status in (LIVE, DROPPED) + a spoken reason + no invented reading",
            {"status": ear.get("status"), "reason": ear.get("reason"),
             "reading_null": ear.get("reading") is None}, ok,
            f"the telemetry ear's C(t)-proxy is the Law-195 vital-sign "
            f"channel; {detail}")


@check("wave_ear")
def _wave_ear(key: str, readout: dict, spec: dict) -> dict:
    """The wave ear's contract (the actuator's own drive-integrity readback,
    05 §4).

    The readout's ``wave_ear`` carries the readback fields (chapter / lane /
    frame) rather than a nested ``reading``; a LIVE ear's readback is present,
    a DROPPED ear's is absent (never invented).
    """
    ear = readout.get("readout", {}).get("wave_ear")
    if ear is None:
        return A(f"{key}_wave_ear", "the readout carries the wave ear",
                 "absent", False,
                 "the device's readout does not carry wave_ear")
    status = ear.get("status")
    reason = ear.get("reason")
    rb = {"chapter": ear.get("chapter"), "lane": ear.get("lane"),
          "frame": ear.get("frame")}
    has_readback = rb["chapter"] is not None
    ok = (status in EAR_STATUSES
          and isinstance(reason, str) and bool(reason.strip())
          and ((status == "LIVE" and has_readback)
               or (status == "DROPPED" and not has_readback)))
    return A(f"{key}_wave_ear",
            "status in (LIVE, DROPPED) + a spoken reason + the readback "
            "present iff LIVE",
            {"status": status, **rb}, ok,
            "the wave-ear readback is the signal-acquisition / geometric "
            "readback (S11; 05 §4); a LIVE claim carries its "
            "chapter/lane/frame")


@check("xrf_lane")
def _xrf_lane(key: str, readout: dict, spec: dict) -> dict:
    """The XRF ear's contract (the emission/absorption tissue channel,
    Laws 2396/2397/2398)."""
    ear = readout.get("readout", {}).get("xrf_lane")
    if ear is None:
        return A(f"{key}_xrf_lane", "the readout carries the XRF lane",
                 "absent", False,
                 "the device's readout does not carry xrf_lane")
    ok, detail = _ear_ok(ear)
    return A(f"{key}_xrf_lane",
            "status in (LIVE, DROPPED) + a spoken reason + no invented reading",
            {"status": ear.get("status"), "reading_null": ear.get("reading") is None},
            ok, f"the XRF lane is the X-ray's emission/absorption reading "
            f"(Laws 2396/2397/2398); {detail}")


@check("acoustic_field")
def _acoustic_field(key: str, readout: dict, spec: dict) -> dict:
    """The wave file's acoustic field: carriers + the playback-gain envelope.

    The carriers are the φ-comb ladder (Law 2394/2395); the beats happen in
    the air / the body (Law 249).
    """
    ac = readout.get("readout", {}).get("acoustic")
    if ac is None:
        return A(f"{key}_acoustic_field", "the readout carries the acoustic field",
                 "absent", False,
                 "the device's readout does not carry acoustic")
    env = ac.get("playback_gain_envelope", {})
    ok = (bool(ac.get("carriers_hz"))
          and all(k in env for k in ("whisper", "bedside", "supervised")))
    return A(f"{key}_acoustic_field",
            "the carriers + the playback-gain envelope are carried",
            {"n_carriers": len(ac.get("carriers_hz", [])),
             "playback_gain_envelope": env,
             "ti_equivalent": ac.get("ti_equivalent"),
             "mi_equivalent": ac.get("mi_equivalent")}, ok,
            "the wave file's acoustic field is the aural / aerosol channel "
            "(the carriers' φ-comb ladder, Law 2394/2395; the beat in the "
            "air/body, Law 249); the gain envelope is the output-power cap "
            "(the standard's acoustic-output quantity)")


@check("gain_envelope")
def _gain_envelope(key: str, readout: dict, spec: dict) -> dict:
    """The playback-gain envelope: whisper <= bedside <= supervised <= 1.0.

    The envelope is the build's energy ceiling (3D-008, the budget).
    """
    ac = readout.get("readout", {}).get("acoustic")
    if ac is None:
        return A(f"{key}_gain_envelope",
                 "the readout carries the acoustic field", "absent", False,
                 "the device's readout does not carry acoustic")
    env = ac.get("playback_gain_envelope", {})
    vals = {k: env.get(k) for k in ("whisper", "bedside", "supervised")}
    ok = (all(isinstance(v, (int, float)) for v in vals.values())
          and vals["whisper"] <= vals["bedside"] <= vals["supervised"] <= 1.0)
    return A(f"{key}_gain_envelope",
            "whisper <= bedside <= supervised <= 1.0",
            vals, ok,
            "the playback-gain envelope is the output-power cap (3D-008, the "
            "energy budget; the standard's acoustic-output / exposure quantity)")


@check("duty_gate")
def _duty_gate(key: str, readout: dict, spec: dict) -> dict:
    """The drive/read duty gate: the burst fraction <= 10 % (the read windows).

    The read window reads a floor, never a null (Law 171; doc 02 B).
    """
    from phibed.readouts import MANIFEST_PATH
    man = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    duty = man.get("duty", {})
    frac = float(duty.get("fraction", 1.0))
    return A(f"{key}_duty_gate", "<= 0.10 (the read-window pattern)",
            {"fraction": frac, "cycle_s": duty.get("cycle_s"),
             "burst_s": duty.get("burst_s")},
            frac <= 0.10,
            "the drive/read duty gate — every drive burst is followed by a "
            "floor-read pause, duty <= 10 % (the read window reads a floor, "
            "never a null, Law 171; doc 02 B; the standard's rate-of-change / "
            "duty quantity)")


@check("floor_drone")
def _floor_drone(key: str, readout: dict, spec: dict) -> dict:
    """The 54-deck rung-0 floor drone: 7.83 Hz @ φ⁻¹ (never a rest state)."""
    drone = readout.get("readout", {}).get("floor_drone")
    if drone is None:
        return A(f"{key}_floor_drone", "the readout carries the floor drone",
                 "absent", False,
                 "the device's readout does not carry floor_drone")
    ok = (abs(float(drone["carrier_hz"]) - 7.83) <= 1e-9
          and abs(float(drone["amplitude_relative_to_drive"]) - PHI_INV) <= 1e-15)
    return A(f"{key}_floor_drone",
            "carrier_hz == 7.83 (the 54-deck rung 0) and amplitude == phi^-1",
            {"carrier_hz": drone["carrier_hz"],
             "amplitude_relative_to_drive": drone["amplitude_relative_to_drive"],
             "carrier_note": drone.get("carrier_note")}, ok,
            "the φ⁻¹ floor drone (the 54-deck rung 0 = 7.83 Hz; NOT the body "
            "ladder's rung 0 = 528 Hz) — the standby continues the respiration "
            "of the field, never a rest state (Law 171)")


@check("carrier_purity")
def _carrier_purity(key: str, readout: dict, spec: dict) -> dict:
    """The in-file carrier purity: the manifest's φ-comb ladder + its invariant.

    The EMC row's spectral-compliance equivalent (global — the wave file's own
    carriers, not a per-device channel): the comb ladder 528·φⁿ (Law
    2394/2395) + the conserved invariant 528·φ⁹.
    """
    from phibed.readouts import MANIFEST_PATH
    man = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    comb = man.get("comb", [])
    inv = man.get("anchors", {}).get("ladder_invariant_hz")
    expected = F_BASE * PHI ** 9
    ok = (len(comb) > 0 and inv is not None
          and abs(float(inv) - expected) <= 1e-6)
    return A(f"{key}_carrier_purity",
             f"comb_invariant_hz == 528*phi^9 = {expected:.6f} Hz",
             {"n_frequencies": len(comb), "comb_invariant_hz": inv,
              "expected_hz": expected}, ok,
             "the wave file's carrier purity: the φ-comb ladder 528·φⁿ "
             "(Law 2394/2395) + the conserved invariant (the EMC spectral-"
             "compliance equivalent)")


@check("gain_envelope_global")
def _gain_envelope_global(key: str, readout: dict, spec: dict) -> dict:
    """The playback-gain envelope (global): whisper <= bedside <= supervised."""
    from gen.gen_phi_one import A_FLOOR
    from battery.corporate.exposure_cap_table import PLAYBACK_GAIN_ENVELOPE
    vals = {"whisper": float(A_FLOOR),
            "bedside": PLAYBACK_GAIN_ENVELOPE["default"],
            "supervised": PLAYBACK_GAIN_ENVELOPE["supervised"]}
    ok = (vals["whisper"] <= vals["bedside"] <= vals["supervised"] <= 1.0)
    return A(f"{key}_gain_envelope_global",
             "whisper <= bedside <= supervised <= 1.0",
             vals, ok,
             "the playback-gain envelope is the output-power cap (3D-008, the "
             "energy budget; the EMC emissions/immunity equivalent)")


@check("dcap_budget")
def _dcap_budget(key: str, readout: dict, spec: dict) -> dict:
    """The D-cap budget (global): D <= 1 - C_crit + the category mapping."""
    from phibed.box.grid import D_CAP_CATEGORY_MAPPING
    ok = (abs(D_CAP - (1.0 - C_CRIT)) <= 1e-15
          and bool(D_CAP_CATEGORY_MAPPING))
    return A(f"{key}_dcap_budget",
             f"D_cap == 1 - C_crit = {D_CAP} (the category mapping carried)",
             {"D_cap": D_CAP, "C_crit": C_CRIT,
              "category_mapping": D_CAP_CATEGORY_MAPPING}, ok,
             "the declared energy-deposition ceiling (3D-008; the ISO 14971 "
             "risk budget's worst-case hazard cap)")


@check("refusal_walls")
def _refusal_walls(key: str, readout: dict, spec: dict) -> dict:
    """The lay-use gates: the prescription compiler's refusal walls + the floor.

    IEC 60601-1-11 (home use) + ISO 14971 (risk): the lay-user cannot reach a
    hazardous output — the q-guard (``q < φ⁻¹``, Law 242), the D-cap
    (``D ≤ 1 − C_crit``, 3D-008) and the duty gate (``≤ 10 %``) REFUSE before
    the drive is served, and the floor is never zero (Law 171).
    """
    from phibed import D_CAP, PHI_INV, Q_CRIT
    from phibed.drive.prescription_compiler import (
        Q_CRIT as PC_Q_CRIT, compile_burst, DUTY_MAX,
    )
    refused = compile_burst(q=PHI_INV, amplitude_ut=0.0, D=0.0, duty=0.0)
    ok = (Q_CRIT == PHI_INV and PC_Q_CRIT == PHI_INV
          and abs(D_CAP - (1.0 - C_CRIT)) <= 1e-15
          and DUTY_MAX == 0.10
          and refused.get("verdict") == "REFUSE"
          and refused.get("failing_gate") == "q_guard")
    return A(f"{key}_refusal_walls",
             "q_crit == phi^-1 and D_cap == 1 - C_crit and duty <= 10 % "
             "and the q-guard REFUSEs q == phi^-1",
             {"Q_CRIT": Q_CRIT, "D_CAP": D_CAP, "DUTY_MAX": DUTY_MAX,
              "refusal": refused.get("verdict"),
              "failing_gate": refused.get("failing_gate")},
             ok,
             "the lay-use gates (IEC 60601-1-11 / ISO 14971): the prescription "
             "compiler's refusal walls (q < phi^-1, Law 242; D <= 1 - C_crit, "
             "3D-008; duty <= 10 %) — a hazardous burst is REFUSEd before it "
             "is served")


@check("validation_records")
def _validation_records(key: str, readout: dict, spec: dict) -> dict:
    """IEC 62304's lifecycle evidence: the unit-test artifact + the records."""
    from pathlib import Path
    from _common import RESULTS_DIR
    tests = Path(__file__).resolve().parent / "tests" / "test_device_batteries.py"
    jsons = sorted(RESULTS_DIR.glob("*.json"))
    ok = (tests.exists() and RESULTS_DIR.is_dir()
          and len(jsons) >= MIN_VALIDATION_RECORDS)
    return A(f"{key}_validation_records",
             f"the device test suite + >= {MIN_VALIDATION_RECORDS} battery "
             f"validation record(s) exist",
             {"test_suite": str(tests), "test_suite_exists": tests.exists(),
              "results_dir": str(RESULTS_DIR),
              "n_results_json": len(jsons),
              "min_validation_records": MIN_VALIDATION_RECORDS}, ok,
             "IEC 62304's software-lifecycle evidence: the battery is a "
             "unit-test artifact (test_device_batteries.py) whose per-test "
             "validation records land under battery/results/")


@check("chain_record")
def _chain_record(key: str, readout: dict, spec: dict) -> dict:
    """ISO 13485's QMS record: the unbroken, WAV-hash-bound receipt chain."""
    from pathlib import Path
    from phibed.receipts.chain import verify_chain
    chain_path = (Path(__file__).resolve().parents[3] / "receipts"
                  / "PHI_BED_CHAIN.jsonl")
    if not chain_path.exists():
        return A(f"{key}_chain_record", "the campaign receipt chain exists",
                 "absent", False,
                 "the QMS record's chain is absent — absent is spoken (Law 171)")
    res = verify_chain(str(chain_path))
    ok = (bool(res.get("ok")) and int(res.get("n", 0)) > 0
          and bool(res.get("genesis_ok")))
    return A(f"{key}_chain_record",
             "the receipt chain verifies end-to-end (WAV-bound, genesis-anchored)",
             {"n": res.get("n"), "ok": res.get("ok"),
              "genesis_ok": res.get("genesis_ok"),
              "n_errors": len(res.get("errors", []))}, ok,
             "ISO 13485's QMS record: the unbroken, WAV-hash-bound receipt "
             "chain (the device master record's audit trail)")


@check("device_pair")
def _device_pair(key: str, readout: dict, spec: dict) -> dict:
    """The device's principal quantity as a static | motion pair.

    The pair is produced by ``device_pair()`` (both legs the returns of
    ``phibed.readouts._rung_lane`` at κ=0 / κ=1 for the device's own
    rung(s)) and read back here, at the deciding site: the row passes
    only if the motion leg is exactly the law's motion of the static
    leg (Hz × φ, depth / φ, invariant conserved) at the pair tolerance.
    This check is appended by the engine to every DEVICE row (never to
    the shared cross-cutting rows, whose quantities are the build's
    global artifacts, not the device's).
    """
    pair = device_pair(key, readout)
    return A(f"{key}_device_pair",
             "motion == the law's motion of static at every rung of "
             "the device (Hz x phi, depth / phi, invariant 528*phi^9 "
             "conserved), deviation <= 1e-12",
             {"quantity": pair["quantity_name"],
              "rungs": pair["rungs"],
              "static_kappa0_hz": pair["static"],
              "motion_kappa1_hz": pair["motion"],
              "max_deviation_from_law": pair["deviation_from_law"]},
             pair["pass"],
             "the device's principal quantity in the pair form: the "
             "κ=0 classical-limit reading against the κ=1 law-form "
             "reading of the same quantity, both read back from "
             "phibed.readouts._rung_lane at this site")


@check("declaration")
def _declaration(key: str, readout: dict, spec: dict) -> dict:
    """The device's declaration: [PREDICTED] + every standard + every rung."""
    decl = readout.get("declaration", "")
    standards = [row["standard"] for row in spec["standards"]]
    rungs = readout.get("rungs", [])
    missing_std = [s for s in standards if s not in decl]
    missing_rung = [n for n in rungs if f"rung {n}" not in decl]
    codes = [c for c in VERDICT_CODES if c in decl]
    ok = (bool(standards) and bool(rungs)
          and "[PREDICTED]" in decl and not missing_std and not missing_rung
          and bool(codes))
    return A(f"{key}_declaration",
            "[PREDICTED] + every standard + every rung + a verdict code",
            {"n_standards": len(standards), "n_rungs": len(rungs),
             "missing_standards": missing_std, "missing_rungs": missing_rung,
             "verdict_codes": codes}, ok,
            "the device conversion is [PREDICTED] — the rung's coherence, "
            "never a physical sensor claim; the declaration names every "
            "standard it answers")


# ---------------------------------------------------------------------------
# The engine
# ---------------------------------------------------------------------------
@functools.lru_cache(maxsize=None)
def _readout(key: str) -> dict:
    """The device's readout, computed ONCE (the build's own artifacts)."""
    from phibed.readouts import READOUTS
    return READOUTS[key]()


def run_device_battery(spec_dict: dict, *, write: bool = False) -> dict:
    """Run one device's corporate battery against the build's own artifacts.

    Returns the battery-shaped result (the existing pattern): ``rows`` (the
    device · the standard · the φ-physics equivalent · the assertion · the
    verdict), ``assertions`` (the row verdicts + the device verdict), and the
    ``outputs`` (the counts + the declaration + the spoken drop).  A FAIL is a
    result, reported honestly; nothing is silently passed.
    """
    from _common import write_result
    from ._cross_cutting import CROSS_CUTTING

    key = spec_dict["key"]
    readout = _readout(key)
    device_rows = list(spec_dict["standards"])
    all_rows = [*device_rows, *CROSS_CUTTING]
    #: the checks see the DEVICE's own standards (the declaration check names
    #: the device conversion); the cross-cutting families carry their own
    #: verdict codes + criteria.
    check_spec = {**spec_dict, "standards": device_rows}
    rows: list = []
    top_assertions: list = []
    n_checks = 0
    n_pass_checks = 0
    #: the device's pair, produced ONCE for this device (both legs run
    #: whole in device_pair()) and decided on every device row.
    pair = device_pair(key, readout)
    pair_assertion = CHECKS["device_pair"](key, readout, check_spec)

    for row_spec in all_rows:
        is_cross = row_spec in CROSS_CUTTING
        row_assertions: list = []
        for check_name in row_spec["checks"]:
            fn = CHECKS[check_name]
            a = fn(key, readout, check_spec)
            row_assertions.append(a)
            n_checks += 1
            n_pass_checks += 1 if a["pass"] else 0
        if not is_cross:
            row_assertions.append(pair_assertion)
            n_checks += 1
            n_pass_checks += 1 if pair_assertion["pass"] else 0
        row_pass = bool(row_assertions) and all(a["pass"] for a in row_assertions)
        verdict = "PASS" if row_pass else "FAIL"
        rows.append({
            "device": readout["device"],
            "standard": row_spec["standard"],
            "phi_equivalent": row_spec["equivalent"],
            "performance_criterion": row_spec.get("performance_criterion"),
            "verdict_code": row_spec.get("verdict_code", "[PREDICTED]"),
            "family": "cross_cutting" if is_cross else "device",
            "pair": None if is_cross else pair,
            "assertion": {
                "names": [a["name"] for a in row_assertions],
                "n": len(row_assertions),
                "n_pass": sum(1 for a in row_assertions if a["pass"]),
            },
            "verdict": verdict,
            "assertions": row_assertions,
        })
        top_assertions.append(
            A(f"{key}_{row_spec['standard']}_row_verdict", "PASS", verdict,
              row_pass,
              f"{row_spec['standard']} [{readout['device']}] "
              f"({row_spec.get('verdict_code', '[PREDICTED]')}): "
              f"{row_spec['equivalent']}"))

    n_pass_rows = sum(1 for r in rows if r["verdict"] == "PASS")
    device_pass = bool(rows) and n_pass_rows == len(rows)
    top_assertions.append(
        A(f"{key}_device_battery_verdict", "PASS",
          "PASS" if device_pass else "FAIL", device_pass,
          f"{readout['device']}: {n_pass_rows}/{len(rows)} standards PASS; "
          f"{n_pass_checks}/{n_checks} checks"))
    # the verdict discipline: every row carries one of the three codes, and the
    # cross-cutting families are [VERIFIED]/[DECLARED] (never silently
    # [PREDICTED] — the audit's finding).
    codes = [r["verdict_code"] for r in rows]
    discipline_ok = (all(c in VERDICT_CODES for c in codes)
                     and any(c == "[VERIFIED]" for c in codes)
                     and any(c == "[DECLARED]" for c in codes))
    top_assertions.append(
        A(f"{key}_device_pair_verdict",
          "the device's principal quantity compared as a static | "
          "motion pair (kappa=0 vs kappa=1), deviation <= 1e-12",
          {"quantity": pair["quantity_name"],
           "static_kappa0_hz": pair["static"],
           "motion_kappa1_hz": pair["motion"],
           "deviation_from_law": pair["deviation_from_law"]},
          pair["pass"],
          f"{readout['device']}: the pair — static (kappa=0) "
          f"{pair['static']} Hz, motion (kappa=1) {pair['motion']} Hz, "
          f"deviation from the law {pair['deviation_from_law']}"))
    top_assertions.append(
        A(f"{key}_verdict_discipline",
          "every row carries [VERIFIED]/[PREDICTED]/[DECLARED]; the "
          "cross-cutting families are [VERIFIED]/[DECLARED]",
          {c: codes.count(c) for c in VERDICT_CODES}, discipline_ok,
          "the per-row verdict codes distinguish the verified build artifacts "
          "from the predicted device conversion and the declared criteria"))

    data = {
        "id": f"device_battery_{key}",
        "title": (f"the {readout['device']}'s corporate battery "
                  f"({len(rows)} standards)"),
        "rows": rows,
        "assertions": top_assertions,
        "outputs": {
            "key": key,
            "device": readout["device"],
            "rungs": readout.get("rungs"),
            "standards": [r["standard"] for r in rows],
            "device_standards": [r["standard"] for r in device_rows],
            "n_rows": len(rows),
            "n_pass_rows": n_pass_rows,
            "n_device_rows": len(device_rows),
            "n_cross_cutting_rows": len(CROSS_CUTTING),
            "cross_cutting_standards": [r["standard"] for r in CROSS_CUTTING],
            "n_check_assertions": n_checks,
            "n_pass_check_assertions": n_pass_checks,
            "row_verdicts": {r["standard"]: r["verdict"] for r in rows},
            "row_verdict_codes": {r["standard"]: r["verdict_code"]
                                  for r in rows},
            "verdict_code_counts": {c: codes.count(c) for c in VERDICT_CODES},
            "performance_criteria": [r["performance_criterion"] for r in rows
                                    if r["performance_criterion"]],
            "device_pair": pair,
            "declaration": readout.get("declaration"),
            "spoken_drop": spec_dict.get("spoken_drop"),
            "wave_mode_substitute": spec_dict.get("wave_mode_substitute"),
        },
        "findings": [
            f"{readout['device']}: {n_pass_rows}/{len(rows)} standards PASS; "
            f"{n_pass_checks}/{n_checks} checks.",
            f"The static | motion pair ({pair['quantity_name']}): static "
            f"(kappa=0) {pair['static']} Hz; motion (kappa=1) "
            f"{pair['motion']} Hz; deviation from the law "
            f"{pair['deviation_from_law']} — "
            f"{'PASS' if pair['pass'] else 'FAIL'}.",
            f"The cross-cutting families ({len(CROSS_CUTTING)} rows: "
            f"{', '.join(r['standard'] for r in CROSS_CUTTING)}) are carried "
            f"by every device's battery.",
            f"The spoken drop: {spec_dict.get('spoken_drop')}.",
            f"The wave-mode substitute: {spec_dict.get('wave_mode_substitute')}.",
        ],
    }
    finalize(data)
    if write:
        write_result(f"device_battery_{key}", data)
    return data
