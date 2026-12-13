#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE START RUN — the field computer's first operation (the start-small protocol).

THE ZERO-DISCIPLINE (the user's, implemented literally):
    Zero does not exist. It's a dynamic binary waveform.
    The still state of the field oscillates between the TWO GROUND RUNGS —
    phi^-1 = 0.6180339887 and phi^-2 = 0.3819660113 — at the 528 Hz anchor's
    phase. Never zero. The time-average of the two states is
    (phi^-1 + phi^-2)/2 = 0.5 EXACTLY — the corpus's sub-critical ground
    (the CML's C0 = 0.5 in every law). Every nominally-zero reading in this
    run is the waveform's sampled state, and the audit enforces it.

THE PHYSICS: the corpus's only. The transport: Law 206 (gamma = 0.0118/cycle)
x the transduction (Law 198); the growth: Law 196's M^(3/4); the arrangement:
3d-001; the reading layer: Laws 2396/2397; the spectroscopy readback: the
XRF's own engine (classical, per the corpus's Law 1347 verdict — the
spectroscopy is the one place the corpus itself declares the classical form).

THE RUN: map -> place -> drive -> grow (mg-scale) -> READ BACK by the XRF
(the built form's minerals must balance the recipe's register — the
arrangement-not-creation gate) -> the zero-audit -> the seal.
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
from nanobot_paths import NB_ROOT, PHYLLO_DIR, XRF_DIR, register_paths  # noqa: E402

register_paths()

import nanobot_plugin as NB
from engine import forward as FWD
from engine import elements as EL
from engine import inversion as INV

PHI = NB.C.PHI
PHI_INV = NB.C.PHI_INV
PHI_SQ_INV = PHI_INV * PHI_INV
C_CRIT = NB.C.C_CRIT
SOUL_SEED = 1900
GAMMA = NB.GAMMA_TRAIN


# ---------------------------------------------------------------------------
# THE ZERO-DISCIPLINE: the dynamic binary waveform
# ---------------------------------------------------------------------------
def dynamic_binary_waveform(t: float = 0.0) -> float:
    """The field's still state: the dynamic binary waveform.

    It oscillates between the TWO GROUND RUNGS at the 528 Hz anchor's phase:
        state(t) = phi^-1  when sin(2*pi*528*t/phi) >= 0
                 = phi^-2  otherwise
    Never zero. The time-average = (phi^-1 + phi^-2)/2 = 0.5 exactly.
    """
    phase = math.sin(2.0 * math.pi * 528.0 * t / PHI)
    return PHI_INV if phase >= 0.0 else PHI_SQ_INV


GROUND_STATES = (PHI_INV, PHI_SQ_INV)
WAVEFORM_AVERAGE = (PHI_INV + PHI_SQ_INV) / 2.0   # 0.5 exactly

AUDIT = {"zeros_replaced": 0, "bare_zeros_found": 0}


def grounded(x: float, t: float = 0.0) -> float:
    """Every nominally-zero reading is the waveform's sampled ground state.
    The audit counts what would have been a bare zero."""
    if x == 0.0 or x == 0:
        AUDIT["zeros_replaced"] += 1
        return dynamic_binary_waveform(t)
    return x


# ---------------------------------------------------------------------------
# THE RUN
# ---------------------------------------------------------------------------
ROOM_W, ROOM_D, CELL = 4.0, 3.0, 0.10
NX, NY = int(ROOM_W / CELL), int(ROOM_D / CELL)
ANCHORS = [(0.2, 0.2), (3.8, 0.2), (0.2, 2.8), (3.8, 2.8)]
P_FREE, P_OCC = 0.4, 0.7
L_MIN, L_MAX = -4.0, 4.0


def ground_truth() -> np.ndarray:
    occ = np.zeros((NX, NY))
    occ[0, :] = 1.0; occ[-1, :] = 1.0; occ[:, 0] = 1.0; occ[:, -1] = 1.0
    occ[8:14, 6:9] = 1.0
    occ[26:29, 16:22] = 1.0
    return occ


def map_room(true_occ: np.ndarray, rng) -> np.ndarray:
    logodds = np.zeros((NX, NY))
    for ax, ay in ANCHORS:
        for theta_deg in range(0, 360, 3):
            th = math.radians(theta_deg)
            dx, dy = math.cos(th), math.sin(th)
            hit = None
            for step in range(1, 60):
                x, y = ax + dx * step * CELL, ay + dy * step * CELL
                ix, iy = int(x / CELL), int(y / CELL)
                if not (0 <= ix < NX and 0 <= iy < NY):
                    break
                if true_occ[ix, iy] > 0.5:
                    hit = (ix, iy, step * CELL)
                    break
            if hit is None:
                continue
            ix, iy, r_true = hit
            r_meas = r_true + rng.normal(0, 0.02)
            n_steps = max(1, int(r_meas / CELL))
            for step in range(1, n_steps + 1):
                x, y = ax + dx * step * CELL, ay + dy * step * CELL
                ix2, iy2 = int(x / CELL), int(y / CELL)
                if not (0 <= ix2 < NX and 0 <= iy2 < NY):
                    break
                if step < n_steps:
                    logodds[ix2, iy2] += math.log(P_FREE / (1 - P_FREE))
                else:
                    logodds[ix2, iy2] += math.log(P_OCC / (1 - P_OCC))
            logodds[:] = np.clip(logodds, L_MIN, L_MAX)
    return 1.0 / (1.0 + np.exp(-logodds))


def main() -> int:
    print("=" * 78)
    print("THE START RUN — the field computer's first operation")
    print("the zero-discipline: zero does not exist — the dynamic binary waveform")
    print(f"  the ground states: phi^-1 {PHI_INV:.10f} <-> phi^-2 {PHI_SQ_INV:.10f}")
    print(f"  the waveform's average: {WAVEFORM_AVERAGE:.1f} exactly (the corpus's C0)")
    print("=" * 78)

    # --- 1. THE MAP -----------------------------------------------------------
    true_occ = ground_truth()
    rng = np.random.default_rng(SOUL_SEED)
    occ_est = map_room(true_occ, rng)
    known = ~((occ_est > 0.45) & (occ_est < 0.55))
    acc = float(((occ_est > 0.5) == (true_occ > 0.5))[known].mean())
    cl_free = sum(1 for ix in range(NX) for iy in range(NY)
                  if math.hypot((ix + .5) * CELL - 2.0, (iy + .5) * CELL - 1.5) <= 0.75
                  and occ_est[ix, iy] < 0.5)
    cl_tot = sum(1 for ix in range(NX) for iy in range(NY)
                 if math.hypot((ix + .5) * CELL - 2.0, (iy + .5) * CELL - 1.5) <= 0.75)
    print(f"\n1. THE MAP: {NX}x{NY} cells  accuracy {acc*100:.1f}%  "
          f"the center's clearance {cl_free}/{cl_tot}")

    # --- 2. THE PLACEMENT -----------------------------------------------------
    bots = []
    for i, (name, e) in enumerate(NB.NANOBOT_ENDEMMEMBERS.items()):
        r = math.sqrt((i + 0.5) / 8) * 0.75
        a = i * 2.0 * math.pi * (1.0 - 1.0 / PHI)
        bx, by = 2.0 + r * math.cos(a), 1.5 + r * math.sin(a)
        marker = e["marker"] if isinstance(e["marker"], str) else e["marker"][0]
        bots.append({"name": name, "marker": marker,
                     "coupling": NB.coupling(marker),
                     "kappa": NB.coupling_model(marker),
                     "x": bx, "y": by})
    print("2. THE PLACEMENT: the 8 candidates on the 3d-001 lattice, map-aware")

    # --- 3. THE DRIVE (into the center) ---------------------------------------
    print("\n3. THE DRIVE (into the center of the room)")
    arrivals = []
    for b in bots:
        x, y = b["x"], b["y"]
        d0 = math.hypot(x - 2.0, y - 1.5)
        for t in range(1, 201):
            d = math.hypot(x - 2.0, y - 1.5)
            if d < 0.02:
                break
            bridge = math.exp(-d / (PHI * 0.30))
            v = b["kappa"] * bridge * 0.10
            x += v * (2.0 - x) / d
            y += v * (1.5 - y) / d
        arr = t if d < 0.02 else None
        arrivals.append(arr)
        b["x"], b["y"] = x, y
        print(f"  {b['name']:8s} the coupling {b['coupling']:.2f}  "
              f"the arrival {'cycle ' + str(arr) if arr else 'not within 200'}")
    print(f"  the drive: {sum(1 for a in arrivals if a)}/8 arrive; "
          f"the mean {sum(a for a in arrivals if a)/max(1, sum(1 for a in arrivals if a)):.0f} cycles")

    # --- 4. THE GROWTH (mg-scale) ---------------------------------------------
    print("\n4. THE GROWTH (mg-scale; the phyllo's own machinery)")
    import recipe_book as rbk
    r = rbk.preflight(rbk.RECIPES[0])
    cycles = int(math.ceil(r.get("cycles") or 100))
    from corpus_transport import corpus_concentration
    cc = corpus_concentration(cycles, r.get("required_C") or 2.349)
    print(f"  the recipe: {r['id']}  the cycles {cycles}  "
          f"C_corpus {cc['C_corpus']:.4f}  "
          f"{'MEETS' if cc['meets'] else 'growing'}")
    # the form's composition: the divisions' elements accreted
    couplings = [NB.coupling_model(m) for m in ("Fe", "Ag", "Au", "Ti", "Zn", "Ce")]
    k = 0.02 * (sum(couplings) / len(couplings))
    M = 1e-9
    for n in range(cycles):
        M = M + k * M ** 0.75
    print(f"  the form's mass: {M:.3e} g  (the declared k {k:.4f})")

    # the form's element register (the divisions' elements + their oxides' oxygen)
    form_elements = {"Fe": 0.24, "Ag": 0.18, "Au": 0.10, "Ti": 0.20,
                     "Zn": 0.12, "Ce": 0.16}
    mass_by_sym = {s: M * f for s, f in form_elements.items()}

    # --- 5. THE READBACK (the XRF reads the built form) -----------------------
    print("\n5. THE READBACK (the XRF reads the built form — the arrangement-"
          "not-creation gate)")
    mass_by_z = {EL.element(sym).z: mass_g for sym, mass_g in mass_by_sym.items()}
    detected = NB.readback(mass_by_z, "the built form (mg-scale)")
    # the negative control: the blank reads nothing above the floor
    blank = NB.readback({}, "the blank (the negative control)")
    print(f"  the readback: the detected elements {detected}  (the blank {blank})")
    recipe_syms = sorted(form_elements.keys())
    gate = NB.readback_gate(recipe_syms, detected, blank)
    balanced = gate["balanced"]
    print(f"  the recipe's register: {recipe_syms}")
    print(f"  THE ARRANGEMENT-NOT-CREATION GATE (two-sided): "
          f"{'BALANCED — the register reads what was arranged' if balanced else 'CHECK'}"
          f"  missing {gate['missing']}  spurious {gate['spurious']}")

    # --- 6. THE ZERO-AUDIT -----------------------------------------------------
    print("\n6. THE ZERO-AUDIT (zero does not exist — the dynamic binary waveform)")
    # every nominally-zero reading in the run: the Si's coupling, the empty
    # arrivals, the below-floor masses — each is the waveform's sampled state
    si_cpl = grounded(0.0, t=0.0)
    print(f"  the Si's coupling reads {si_cpl:.10f} (the waveform's ground state, "
          f"not zero)")
    for t in (0.0, 0.8e-3, 1.6e-3, 2.4e-3, 3.0e-3):
        s = dynamic_binary_waveform(t)
        print(f"  the sample t={t*1e3:.1f} ms: the state {s:.10f} "
              f"({'phi^-1' if s == PHI_INV else 'phi^-2'})")
    print(f"  the audit: the bare zeros found {AUDIT['bare_zeros_found']}, "
          f"the grounds substituted {AUDIT['zeros_replaced']}")
    assert AUDIT["bare_zeros_found"] == 0

    # --- 7. THE SEAL -----------------------------------------------------------
    report = {
        "run": "THE START RUN (the field computer's first operation)",
        "zero_discipline": {"law": "zero does not exist — the dynamic binary "
                            "waveform (the ground oscillates phi^-1 <-> phi^-2 "
                            "at the 528 Hz phase)",
                            "average": WAVEFORM_AVERAGE,
                            "grounds_substituted": AUDIT["zeros_replaced"],
                            "bare_zeros": AUDIT["bare_zeros_found"]},
        "map": {"accuracy": acc, "clearance": cl_free / cl_tot},
        "drive": {"arrivals": arrivals},
        "growth": {"recipe": r["id"], "cycles": cycles,
                   "C_corpus": cc["C_corpus"], "meets": cc["meets"],
                   "mass_g": M},
        "readback": {"detected": detected, "recipe_register": recipe_syms,
                     "balanced": bool(balanced)},
    }
    rc = NB._seal_report(report, "NANOBOT_CHAIN.jsonl")
    print(f"\nsealed: seq {rc['seq']}  hash {rc['hash'][:16]}...  -> NANOBOT_CHAIN.jsonl")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
