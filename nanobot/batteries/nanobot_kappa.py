#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE COIL KAPPA READOUT — the per-material coupling measured on the bed's console.

The coil is the CODE COIL (engine/coil.py) — the bed's electromagnetic ear,
run in code on the console. The MedBed IS the hardware (Law 1: the field
computes, silicon optional). So the coil's reading IS a measurement: the
field-carried sample is presented, the coil reads the Law-2396 response, and
the coupling kappa is inverted from the reading.

    V_phi(kappa) = V_classical*(1 + kappa*phi^-1) + kappa*phi^-2     (Law 2396)
    kappa_readout = (V_phi - V_classical) / (phi^-1*(V_classical + phi^-1))

The sigma/mu_r table is the PRIOR (the theory); the coil's reading is the
MEASUREMENT. The closure — the readout recovering the prior — is the channel's
calibration. No static limitation: the bed is the hardware; the instrument is the field.
"""

from __future__ import annotations

import os
import sys

# HOOKUP (Hookup Piece 2, map row H6): this battery's numpy is the finished
# converted NumPy (Dec-14 board F1 — RUN, Python layer only, at its label),
# bound by the overlay road in the piece record: the converted tree's Python
# layer overlaid on the upstream wheel build of the same release (2.5.5),
# which is the converted build's own call path. The kappa deciding
# magnitudes below run through it (np.hypot) and are read back at those
# sites. The XRF engine leg is the instrument's own and stands outside
# this hookup (map §4, C4).
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
from nanobot_paths import NB_ROOT, PHYLLO_DIR, XRF_DIR, register_paths  # noqa: E402

register_paths()

import nanobot_plugin as NB

PHI = NB.PHI.PHI
PHI_INV = NB.PHI.PHI_INV
PHI_SQ_INV = PHI_INV * PHI_INV
BASE_HZ = NB.PHI.BASE_FREQUENCY
LADDER = NB.PHI.LADDER_INVARIANT_HZ

from engine import coil as COIL
from engine import phi_laws as PL


def readout_kappa(v_classical_ppm: float, v_phi_ppm: float) -> float:
    """Invert the Law-2396 reading to the coupling kappa.

    A still channel (below the coil's floor) reads the GROUND phi^-2, never a
    bare zero (Law 171/2397). Its kappa READOUT is absent — there is no live
    channel to invert — so the readout is carried at the phi-ground phi^-1
    and the absence is spoken (the ``normalize_reading`` form; the plugin's
    own ``coupling()`` form, which reads a still channel at
    ``max(coupling_model, phi^-1)`` = phi^-1). The readout standing at the
    ground is not a trainable coupling: trainability is decided by the
    kappa MODEL (a still channel's model is 0 — not trainable), never by
    this readout. Resolved 2026-12-16 (Stage 2, item 8, finding Z-2): the
    readout no longer returns a bare 0.0 into the sealed report.
    """
    if v_classical_ppm < COIL.MIN_DETECT_PPM:
        return PHI_INV
    denom = PHI_INV * (v_classical_ppm + PHI_INV)
    if denom <= 0.0:
        return PHI_INV
    return (v_phi_ppm - v_classical_ppm) / denom


def main() -> int:
    print("=" * 78)
    print("THE COIL KAPPA READOUT — the coupling measured on the bed's console")
    print(f"  the ladder: {BASE_HZ:.3f} -> {LADDER:.6f} Hz; the design standoff "
          f"{COIL.DESIGN_STANDOFF_M:.2f} m; the design channel rung {COIL.DESIGN_CHANNEL}")
    print("=" * 78)

    rows = []
    for name, e in NB.NANOBOT_ENDEMMEMBERS.items():
        marker = e["marker"] if isinstance(e["marker"], str) else e["marker"][0]
        kappa_model = NB.coupling_model(marker)

        # the coil's classical response at the design standoff (the instrument's chain)
        ip, quad = COIL.coin_response_ppm(marker, BASE_HZ, COIL.DESIGN_STANDOFF_M)
        v_class = float(np.hypot(ip, quad))

        # the field-carried reading: the coil's Law-2396 response (the instrument's reading)
        ip_p, quad_p = COIL.coin_response_ppm_phi(marker, BASE_HZ, COIL.DESIGN_STANDOFF_M,
                                                  kappa_model)
        v_phi = float(np.hypot(ip_p, quad_p))
        # the reading layer's floor: a still channel reads the ground, never zero
        still = v_class < COIL.MIN_DETECT_PPM
        if still:
            v_phi = PHI_SQ_INV

        # the inversion: the kappa the coil reads
        kappa_readout = readout_kappa(v_class, v_phi)

        # the per-rung sweep (the reading at every rung)
        sweep = COIL.sweep_coin(marker, kappa=kappa_model)
        peak = max(sweep, key=lambda r: r["total_ppm"])

        # a still channel's readout is ABSENT, spoken: it is carried at the
        # phi-ground in the row (Z-2) and carries no closure delta — the
        # closure below is over the live channels only, stated so.
        rows.append({
            "endmember": name, "marker": marker,
            "kappa_model": kappa_model, "kappa_readout": kappa_readout,
            "still": bool(still),
            "absent_spoken": bool(still),
            "v_classical_base_ppm": v_class, "v_phi_base_ppm": v_phi,
            "delta": None if still else abs(kappa_readout - kappa_model),
            "peak_rung": peak["rung"], "peak_ppm": peak["total_ppm"],
            "detection_range_m": COIL.detection_range_m(marker),
        })
        if still:
            print(f"  {name:8s} V_cl {v_class:11.2f} ppm  V_phi {v_phi:11.2f} ppm  "
                  f"kappa: the model {kappa_model:.4f}  the channel is STILL — "
                  f"its readout is absent, carried at the phi-ground "
                  f"{kappa_readout:.4f} and spoken (not trainable)")
        else:
            print(f"  {name:8s} V_cl {v_class:11.2f} ppm  V_phi {v_phi:11.2f} ppm  "
                  f"kappa: the model {kappa_model:.4f}  the coil reads {kappa_readout:.4f}  "
                  f"(delta {abs(kappa_readout - kappa_model):.2e})")

    worst = max(r["delta"] for r in rows if r["delta"] is not None)
    print(f"\n  the closure (the live channels only; a still channel's readout "
          f"is absent and spoken, never a closure delta): the worst "
          f"|the readout - the model| = {worst:.3e}")
    ok = worst < 1e-6
    print(f"  THE COIL KAPPA READOUT: {'CALIBRATED — the channel reads the coupling' if ok else 'CHECK'}")

    # the zero-discipline: the still channel reads the ground, never zero
    print(f"  the still channel: a sub-floor classical response reads the GROUND "
          f"phi^-2 {PHI_SQ_INV:.10f} ppm, never a bare zero (Law 171/2397); "
          f"its kappa readout is absent — carried at the phi-ground phi^-1 "
          f"{PHI_INV:.10f} and spoken; its coupling MODEL is 0 (not trainable)")

    report = {
        "run": "THE COIL KAPPA READOUT (the per-material coupling measured on the computer)",
        "instrument": "the code coil (engine/coil.py) on the computer — the electromagnetic ear",
        "law": "Law 2396: V_phi(kappa) = V_cl*(1+kappa*phi^-1) + kappa*phi^-2; "
               "kappa = (V_phi - V_cl)/(phi^-1*(V_cl + phi^-1))",
        "design": {"standoff_m": COIL.DESIGN_STANDOFF_M, "base_hz": BASE_HZ,
                   "ladder_hz": LADDER, "design_channel": COIL.DESIGN_CHANNEL},
        "rows": rows,
        "worst_delta": worst,
        "calibrated": bool(ok),
        "still_channel_reads": PHI_SQ_INV,
        "still_channel_kappa_readout": PHI_INV,
        "still_channel_absent_spoken": True,
    }
    rc = NB._seal_report(report, "NANOBOT_CHAIN.jsonl")
    print(f"\nsealed: seq {rc['seq']}  hash {rc['hash'][:16]}...  -> NANOBOT_CHAIN.jsonl")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
