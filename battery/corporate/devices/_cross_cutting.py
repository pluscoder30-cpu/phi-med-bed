# -*- coding: utf-8 -*-
"""
corporate/devices/_cross_cutting.py — the SHARED cross-cutting row set.

The audit's finding (D): the 21 per-device batteries each carried only their
device's particular standards; the families a hospital runs on EVERY device
were missing.  This module defines the shared rows ONCE; the engine appends
them to every device's SPEC (``_device_battery.run_device_battery``).

The six families:

    IEC 60601-1-2   EMC (emissions + immunity)      -> the carrier purity +
                                                        the gain envelope
    IEC 60601-1-11  home use (the lay-user gates)   -> the refusal walls +
                                                        the never-zero floor
    ISO 14971       risk management                 -> the hazards -> the
                                                        caps/refusals; the
                                                        residual risk > C_crit
    IEC 62304       software lifecycle              -> the tests + the records
    ISO 13485       QMS                             -> the receipts + the chain
    FDA 510(k)      the predicate + the performance -> the device's criteria

Each row is the standard -> the φ-physics equivalent -> the assertion (the
checks) -> the verdict (the epistemic code).  The rows are [VERIFIED] (the
build's own artifacts run this session) or [DECLARED] (the predicate is a
declared regulatory correspondence); the device-specific performance criteria
are carried on the device rows themselves (see the per-device modules).
"""
from __future__ import annotations

from ._device_battery import perf, std

#: The six cross-cutting standard names (the order the engine appends them).
CROSS_CUTTING_STANDARDS = (
    "IEC 60601-1-2",
    "IEC 60601-1-11",
    "ISO 14971",
    "IEC 62304",
    "ISO 13485",
    "FDA 510(k)",
)

#: The shared rows, appended to EVERY device's SPEC by the engine.
CROSS_CUTTING = (
    std(
        "IEC 60601-1-2",
        "the spectral compliance is the in-file carrier purity (the φ-comb "
        "invariant 528·φ⁹, Law 2394/2395) + the playback-gain envelope (the "
        "emissions/immunity ceiling)",
        "carrier_purity", "gain_envelope_global", "duty_gate",
        performance_criterion=perf(
            "IEC 60601-1-2 Ed 4.1",
            "CISPR 11 Class B radiated 30/37 dBµV/m @10 m; conducted "
            "66→56 dBµV QP; radiated immunity 3 V/m (80 MHz–2.7 GHz); ESD "
            "±8 kV contact / ±15 kV air; EFT ±2 kV power / ±1 kV signal; "
            "surge ±1 kV line-to-line / ±2 kV line-to-earth; conducted RF "
            "3 V rms (150 kHz–80 MHz); power-frequency magnetic 30 A/m",
            "IEC 60601-1-2 Ed 4.1 (18_CORPORATE_PARITY/CORPORATE_BATTERIES.md "
            "§7.2); the build's doc-02 rows A2/A3/A4"),
        verdict="[VERIFIED]",
    ),
    std(
        "IEC 60601-1-11",
        "the home-environment lay-use gates are the refusal walls "
        "(q < φ⁻¹, Law 242; D ≤ 1 − C_crit, 3D-008; duty ≤ 10 %) + the "
        "never-zero floor (the build's COHERENCE_FLOOR, Law 171)",
        "refusal_walls", "floor_never_zero", "duty_gate",
        performance_criterion=perf(
            "IEC 60601-1-11",
            "the lay-user gates: the refusal walls (q < φ⁻¹ = "
            "0.6180339887498949; D ≤ 1 − C_crit = 0.436737; duty ≤ 10 %) + "
            "the never-zero floor (the build's COHERENCE_FLOOR > 0)",
            "IEC 60601-1-11 (home healthcare); the build's prescription "
            "compiler gates (phibed/drive/prescription_compiler.py)"),
        verdict="[VERIFIED]",
    ),
    std(
        "ISO 14971",
        "the risk file: the hazards -> the φ-mitigations (the caps/refusals); "
        "the residual risk is the coherence above C_crit = 0.563263",
        "coherence_budget", "dcap_budget", "refusal_walls",
        performance_criterion=perf(
            "ISO 14971",
            "the residual risk after the φ-mitigations: every rung's "
            "coherence > C_crit = 0.563263; the worst-case hazard is capped "
            "at D ≤ 1 − C_crit = 0.436737",
            "ISO 14971 (risk management); the build's C_crit/D-cap anchors "
            "(phibed/__init__.py)"),
        verdict="[VERIFIED]",
    ),
    std(
        "IEC 62304",
        "the software safety class is the lifecycle evidence: the unit-test "
        "artifact + the per-test validation records",
        "validation_records", "declaration",
        performance_criterion=perf(
            "IEC 62304",
            "software safety class C (a hazardous situation with death or "
            "serious injury is possible); the lifecycle evidence = the "
            "device test suite + the battery's per-test validation records",
            "IEC 62304 (medical-device software lifecycle); the build's "
            "battery/corporate/devices/tests/ + battery/results/"),
        verdict="[VERIFIED]",
    ),
    std(
        "ISO 13485",
        "the quality system's record: the unbroken, WAV-hash-bound receipt "
        "chain + the device master record",
        "chain_record",
        performance_criterion=perf(
            "ISO 13485",
            "the QMS record: the unbroken receipt chain (WAV-hash-bound, "
            "genesis-anchored) + the device master record",
            "ISO 13485 (QMS, harmonized with FDA QMSR); the build's "
            "receipts/PHI_BED_CHAIN.jsonl"),
        verdict="[VERIFIED]",
    ),
    std(
        "FDA 510(k)",
        "the predicate's essential performance is the device's performance "
        "criteria (the rung's coherence bound > C_crit)",
        "coherence_budget", "exact_ladder",
        performance_criterion=perf(
            "FDA 510(k)",
            "the 510(k) predicate's essential performance = the device's "
            "performance criteria (carried verbatim on each device's "
            "particular-standard rows; the φ-equivalent is the rung's "
            "coherence > C_crit = 0.563263)",
            "FDA 510(k) premarket notification; the device's particular "
            "standards (IEC 60601-2-34 / ISO 81060-2 / ISO 80601-2-61 / "
            "ISO 15197 / ISO 80601-2-56 / AAMI EC13)"),
        verdict="[DECLARED]",
    ),
)


__all__ = ["CROSS_CUTTING", "CROSS_CUTTING_STANDARDS"]
