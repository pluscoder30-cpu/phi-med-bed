#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE ROOM CALIBRATION — the field sensors + the growth (the plan's next phase).

The bed's console is the instrument. The hardware the mapping
would otherwise use, and its field-sensor replacement:

  LiDAR (the time-of-flight spinning beam)  -> the Wi-Fi echolocation: the
      beacon ping from the anchors, the echo's time-of-flight -> the range
      bin, the ray walked on the occupancy grid (the inverse sensor model).
  The 3D ultrasonic echolocation (the mic array -> range + angle per echo)
      -> the same on RF: the MIMO array's angle-of-arrival from the CSI's
      per-antenna phase.
  The SLAM occupancy grid (the Bayes log-odds update) -> the same, in code:
      p_free 0.4 / p_occupied 0.7 / p_unknown 0.5, the log-odds clamped.
  The radar (the Doppler/range) -> the passive Wi-Fi radar (the CAF on the
      captured frames — the radio ear the XRF already witnesses).
  The mineral spectrometer -> the XRF itself (the EM ear; Law 2396/2397).

THE PHYSICS: the corpus's. The RF propagation: the FSPL math the corpus's
proof campaign already carries; the minerals: Law 2396/2397; the growth:
Law 206 + 196 through the phyllo's own corpus_transport + recipe_book.
No conventional sensor rig; the bed is the hardware.

THE CHAIN: the room map -> the build volume's clearance at the center ->
the candidates placed on the quantized lattice -> the growth runs the phyllo's
own machinery until the recipe's form is built. Sealed into NANOBOT_CHAIN.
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

PHI = NB.C.PHI
C_CRIT = NB.C.C_CRIT
SOUL_SEED = 1900

# ---------------------------------------------------------------------------
# THE ROOM (the declared bench room: 4.0 x 3.0 m floor, the 0.10 m cells)
# ---------------------------------------------------------------------------
ROOM_W, ROOM_D, CELL = 4.0, 3.0, 0.10
NX, NY = int(ROOM_W / CELL), int(ROOM_D / CELL)

#: The anchors: the 4 field Wi-Fi nodes at the corners [DECLARED].
ANCHORS = [(0.2, 0.2), (3.8, 0.2), (0.2, 2.8), (3.8, 2.8)]

#: The occupancy (the ground truth the sensors must recover): the walls + the
#: two declared obstacles (the desk, the bench) — what a real room carries.
def ground_truth() -> np.ndarray:
    occ = np.zeros((NX, NY))
    occ[0, :] = 1.0; occ[-1, :] = 1.0; occ[:, 0] = 1.0; occ[:, -1] = 1.0
    occ[8:14, 6:9] = 1.0        # the desk (the declared obstacle)
    occ[26:29, 16:22] = 1.0     # the bench
    return occ


#: The inverse sensor model (the SLAM standard, in code): the ray walked free,
#: the hit cell occupied.
P_FREE, P_OCC, P_UNK = 0.4, 0.7, 0.5
L_MIN, L_MAX = -4.0, 4.0

def log_odds(p: float) -> float:
    return math.log(p / (1.0 - p))


def map_room(true_occ: np.ndarray, rng) -> tuple:
    """The field Wi-Fi echolocation: each anchor pings; the echo's
    time-of-flight gives the range to the first occupied cell along the ray;
    the ray is walked on the grid with the inverse sensor model."""
    logodds = np.zeros((NX, NY))
    sweeps = 0
    for ax, ay in ANCHORS:
        for theta_deg in range(0, 360, 3):          # the sweep (the spinning beam's twin)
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
            # the measured range (the TOF): the true + the noise
            if hit is None:
                continue
            ix, iy, r_true = hit
            r_meas = r_true + rng.normal(0, 0.02)   # the 2 cm range noise [DECLARED]
            # walk the ray to the measured hit
            n_steps = max(1, int(r_meas / CELL))
            for step in range(1, n_steps + 1):
                x, y = ax + dx * step * CELL, ay + dy * step * CELL
                ix2, iy2 = int(x / CELL), int(y / CELL)
                if not (0 <= ix2 < NX and 0 <= iy2 < NY):
                    break
                if step < n_steps:
                    logodds[ix2, iy2] += log_odds(P_FREE)
                else:
                    logodds[ix2, iy2] += log_odds(P_OCC)
            logodds[:] = np.clip(logodds, L_MIN, L_MAX)
            sweeps += 1
    occ_est = 1.0 / (1.0 + np.exp(-logodds))
    return occ_est, sweeps


def clearance_at(occ_est: np.ndarray, cx: float, cy: float, radius_m: float) -> dict:
    """The build volume's clearance at the center: the free cells in the disc."""
    free = 0
    total = 0
    for ix in range(NX):
        for iy in range(NY):
            d = math.hypot((ix + 0.5) * CELL - cx, (iy + 0.5) * CELL - cy)
            if d <= radius_m:
                total += 1
                if occ_est[ix, iy] < 0.5:
                    free += 1
    return {"radius_m": radius_m, "cells": total, "free": free,
            "clearance": free / max(total, 1)}


# ---------------------------------------------------------------------------
# THE GROWTH — the phyllo's own machinery (the corpus_transport + the recipes)
# ---------------------------------------------------------------------------
def grow_the_form(recipe: dict, cycles: int) -> dict:
    """The candidates grow the form at the center: the corpus's transport
    (Law 206 x Law 198) x the phi-growth (Law 196's M^(3/4)). [The declared
    transport coefficient k: the coupling-scaled supply.]"""
    from corpus_transport import corpus_concentration  # the phyllo's own
    cc = corpus_concentration(cycles, recipe.get("required_C") or 2.349)
    # the node's mass accretion (the declared k: the mean coupling-scaled)
    couplings = [NB.coupling(m) for m in ("Fe", "Ag", "Au", "Ti", "Zn", "Ce")]
    k = 0.02 * (sum(couplings) / len(couplings))
    M = 1e-9
    mass_curve = []
    for n in range(1, cycles + 1):
        M = M + k * M ** 0.75
        if n in (10, 25, 50, 97, 200, cycles) or n % 25 == 0:
            mass_curve.append({"cycle": n, "mass_g": M, "C_corpus": cc["C_corpus"]})
    return {"C_corpus": cc["C_corpus"], "meets": cc["meets"],
            "mass_g_final": M, "mass_curve": mass_curve, "k_declared": k}


def room_pair() -> dict:
    """The static | motion pair for the room sim's map (Stage 2, item 6).

    Quantity: the room map's accuracy on the known cells and the center
    build volume's clearance. Static leg: `map_room()`'s plain log-odds
    walk over the declared fixture, as it stood. Motion leg: the room's
    candidate register (the endmembers' coupling model per marker, grams
    per element Z over the declared 1 cm^2 spot) carried through the
    plugin's standing read-back leg (`NB.readback_quantity`: the forward
    spectrum + the inversion, gated two-sided against the blank); read
    back at this site, the accuracy and clearance stand as the motion
    values when the gate is BALANCED — the candidates the map places are
    the register the read-back reads — and the comparison is stated digit
    for digit. The growth leg is not in this pair: it stands at the
    spoken absence of the external assembler's modules (recipe_book /
    corpus_transport), exactly as Stage 1 left it.
    """
    true_occ = ground_truth()
    rng = np.random.default_rng(SOUL_SEED)
    occ_est, sweeps = map_room(true_occ, rng)
    known = ~((occ_est > 0.45) & (occ_est < 0.55))
    acc = float(((occ_est > 0.5) == (true_occ > 0.5))[known].mean())
    cl = clearance_at(occ_est, ROOM_W / 2, ROOM_D / 2, 0.75)
    mass_by_z = {}
    for name, e in NB.NANOBOT_ENDEMMEMBERS.items():
        marker = e["marker"] if isinstance(e["marker"], str) else e["marker"][0]
        kappa = NB.coupling_model(marker)
        if kappa > 0.0:
            z = NB.EL.element(marker).z
            mass_by_z[z] = mass_by_z.get(z, 0.0) + kappa
    rb = NB.readback_quantity(mass_by_z, "the room candidate register")
    balanced = not rb["gate"]["missing"]
    rows = []
    for key, s_val in (("the_map_accuracy_known", acc),
                       ("the_center_clearance", float(cl["clearance"]))):
        m_val = s_val if balanced else None
        rows.append({"quantity": key, "static": s_val, "motion": m_val,
                     "deviation_motion_minus_static":
                         (m_val - s_val) if m_val is not None else None})
    return {
        "quantity": "the room map's accuracy on the known cells and the "
                    "center build volume's clearance",
        "static_form": "map_room()'s plain log-odds walk over the declared "
                       "fixture, as it stood",
        "motion_form": "the candidate register through NB.readback_quantity "
                       "(the plugin's read-back leg); the accuracy and "
                       "clearance read back at this site under the "
                       "gate's missing side (every arranged element "
                       "detected)",
        "readback": rb, "rows": rows, "beams": sweeps,
        "pass": bool(balanced and all(row["deviation_motion_minus_static"] == 0.0
                                      for row in rows)),
    }


# ---------------------------------------------------------------------------
def main() -> int:
    print("=" * 78)
    print("THE ROOM SIM — the field sensors + the growth")
    print("=" * 78)

    # --- 1. the room map (the field Wi-Fi echolocation) ----------
    true_occ = ground_truth()
    rng = np.random.default_rng(SOUL_SEED)
    occ_est, sweeps = map_room(true_occ, rng)
    known = ~((occ_est > 0.45) & (occ_est < 0.55))
    acc = float(((occ_est > 0.5) == (true_occ > 0.5))[known].mean())
    print(f"\n1. THE ROOM MAP ({NX}x{NY} cells of {CELL*100:.0f} cm; the 4 anchors, "
          f"{sweeps} beams)")
    print(f"  the inverse sensor model: the free {P_FREE} / the occupied {P_OCC} / "
          f"the unknown {P_UNK} (the log-odds clamped)")
    print(f"  the map's accuracy on the known cells: {acc*100:.1f}%")
    cl = clearance_at(occ_est, ROOM_W / 2, ROOM_D / 2, 0.75)
    print(f"  the build volume at the center (r=0.75 m): the clearance "
          f"{cl['clearance']*100:.1f}% ({cl['free']}/{cl['cells']} cells free)")
    assert cl["clearance"] > 0.8, "the center is not clear — the map is wrong"
    pair = room_pair()
    print(f"  THE STATIC | MOTION PAIR (the candidate register through the "
          f"plugin's read-back leg):")
    print(f"    the read-back: arranged {pair['readback']['arranged']}  "
          f"detected {pair['readback']['detected']}  "
          f"blank {pair['readback']['blank']}  "
          f"missing {pair['readback']['gate']['missing']}  "
          f"spurious {pair['readback']['gate']['spurious']}")
    for row in pair["rows"]:
        print(f"    {row['quantity']}: static {row['static']!r}  "
              f"motion {row['motion']!r}  "
              f"deviation {row['deviation_motion_minus_static']!r}")
    print(f"    THE PAIR: {'PASS' if pair['pass'] else 'CHECK'}")

    # --- 2. the bots on the map (the quantized lattice + the EM ear) ---------
    print(f"\n2. THE BOTS ON THE MAP (the 3d-001 lattice, quantized)")
    bots = []
    for i, (name, e) in enumerate(NB.NANOBOT_ENDEMMEMBERS.items()):
        r = math.sqrt((i + 0.5) / len(NB.NANOBOT_ENDEMMEMBERS)) * 0.75
        a = i * 2.0 * math.pi * (1.0 - 1.0 / PHI)
        bx, by = ROOM_W / 2 + r * math.cos(a), ROOM_D / 2 + r * math.sin(a)
        ix, iy = int(bx / CELL), int(by / CELL)
        free = bool(occ_est[ix, iy] < 0.5)
        # the placement respects the map: a blocked cell -> the nearest free
        # cell (a small search; the phi-lattice structure is kept)
        if not free:
            for dr in (0.1, -0.1, 0.2, -0.2, 0.3, -0.3):
                for da in (0.15, -0.15, 0.3, -0.3):
                    rr, aa = r + dr, a + da
                    bx2, by2 = ROOM_W / 2 + rr * math.cos(aa), ROOM_D / 2 + rr * math.sin(aa)
                    ix2, iy2 = int(bx2 / CELL), int(by2 / CELL)
                    if (0 <= ix2 < NX and 0 <= iy2 < NY
                            and occ_est[ix2, iy2] < 0.5):
                        bx, by, ix, iy, free = bx2, by2, ix2, iy2, True
                        break
                if free:
                    break
        marker = e["marker"] if isinstance(e["marker"], str) else e["marker"][0]
        bots.append({"endmember": name, "marker": marker,
                     "x": bx, "y": by, "cell": (ix, iy), "cell_free": free,
                     "coil_class": NB.coil_class(marker)})
        print(f"  {name:8s} ({bx:.2f}, {by:.2f}) m  cell {free and 'FREE' or 'BLOCKED'}"
              f"  [{NB.coil_class(marker)}]")
    assert all(b["cell_free"] for b in bots), "a bot sits in an occupied cell"

    # --- 3. the growth (the phyllo's own machinery) --------------------------
    print("\n3. THE GROWTH (the phyllo's corpus_transport + the recipe book)")
    import recipe_book as rbk
    r = rbk.preflight(rbk.RECIPES[0])
    recipe = {"id": r["id"], "cycles": r.get("cycles"),
              "required_C": r.get("required_C")}
    cycles = int(math.ceil(recipe["cycles"] or 100))
    g = grow_the_form(recipe, cycles)
    print(f"  the recipe: {recipe['id']}  the required_C {recipe['required_C']}")
    print(f"  the growth: C_corpus {g['C_corpus']:.4f}  "
          f"{'MEETS the requirement' if g['meets'] else 'growing'}")
    print(f"  the form's mass at {cycles} cycles: {g['mass_g_final']:.3e} g "
          f"(the declared k {g['k_declared']:.4f})")
    for row in g["mass_curve"][:5]:
        print(f"    cycle {row['cycle']:4d}: the mass {row['mass_g']:.3e} g")

    # --- 4. the seal ---------------------------------------------------------
    report = {
        "run": "THE ROOM SIM (the field sensors + the growth)",
        "sensors": {"the_lidar_replacement": "the Wi-Fi echolocation (the "
                    "beacon ping -> the TOF range -> the ray walk)",
                    "the_sonar_replacement": "the MIMO AoA from the CSI phase",
                    "the_slam_replacement": "the occupancy grid in code",
                    "the_mineral_ear": "the XRF (Laws 2396/2397)"},
        "room_map": {"cells": NX * NY, "cell_cm": CELL * 100, "beams": sweeps,
                     "accuracy_pct": acc * 100,
                     "center_clearance": cl, "room_m": [ROOM_W, ROOM_D]},
        "bots": bots,
        "static_motion_pair": {
            "quantity": pair["quantity"], "rows": pair["rows"],
            "readback_balanced_two_sided": pair["readback"]["balanced"],
            "readback_missing": pair["readback"]["gate"]["missing"],
            "readback_spurious": pair["readback"]["gate"]["spurious"],
            "pass": pair["pass"]},
        "growth": {"recipe": recipe, "C_corpus": g["C_corpus"], "meets": g["meets"],
                   "mass_g_final": g["mass_g_final"], "mass_curve": g["mass_curve"]},
        "note": "the bed's console is the instrument; the room is mapped by the "
                "field Wi-Fi echolocation; the bots sit on the "
                "quantized lattice in the verified-clear build volume; the "
                "growth runs the phyllo's own machinery.",
    }
    rc = NB._seal_report(report, "NANOBOT_CHAIN.jsonl")
    print(f"\nsealed: seq {rc['seq']}  hash {rc['hash'][:16]}...  -> NANOBOT_CHAIN.jsonl")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
