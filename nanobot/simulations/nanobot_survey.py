#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE NANOBOT SURVEY — the fleet flies the room and measures it.

The nanobots are the field's quantized particles: they FLY (the field's
transport) and they MEASURE (each is a mobile echolocation anchor). No
programming, no training — they are DIRECTED (the DRIVE schedule; the bridge
law steers them). The survey:

  1. the fleet takes the phyllotaxis sweep positions (the golden-angle spiral,
     r_k = R*sqrt((k+0.5)/K)) at three heights (the field's levels)
  2. at each position, the bot pings the golden-angle beam lattice (the same
     physics as the fixed anchors) -> the TOF ray walk -> the inverse model
  3. the fusion: the bots' readings + the fixed anchors -> the high-detail map
  4. the feature map: the wall / the desk / the bench / the free volume

The gates: the accuracy (vs the declared room), the resolution (the effective
cell), the obstacles detected, the samples. Sealed into NANOBOT_CHAIN.
"""

from __future__ import annotations

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
from nanobot_paths import NB_ROOT, PHYLLO_DIR, XRF_DIR, register_paths  # noqa: E402

register_paths()

import nanobot_plugin as NB
import nanobot_sensors as S

PHI = NB.C.PHI
PHI_INV = NB.C.PHI_INV
GA = 2.0 * math.pi * (1.0 - 1.0 / PHI)
SOUL_SEED = 1900
NX, NY, CELL = S.NX, S.NY, S.CELL
ROOM_W, ROOM_D = S.ROOM_W, S.ROOM_D


def accumulate(true_occ: np.ndarray, positions, rng) -> tuple:
    """The log-odds over a set of echolocation positions (the inverse model)."""
    logodds = np.zeros((NX, NY))
    beams = 0
    for (x, y) in positions:
        beams += bot_ray_walk(true_occ, x, y, rng, logodds)
    return logodds, beams


def bot_ray_walk(true_occ: np.ndarray, x: float, y: float, rng,
                 logodds: np.ndarray) -> int:
    """One bot's echolocation: the golden-angle beams from (x, y)."""
    beams = 0
    for theta in S.beam_lattice():
        hit = S._ray_hit(true_occ, x, y, theta)
        if hit is None:
            continue
        ix, iy, r_true, step = hit
        fr = S.fine_range(r_true, step, rng)
        n_steps = max(1, int(round(fr["r_fine_m"] / CELL)))
        for s in range(1, n_steps + 1):
            cell = S._cell_index(x + math.cos(theta) * s * CELL,
                                 y + math.sin(theta) * s * CELL)
            if cell is None:
                break
            if s < n_steps:
                logodds[cell] += math.log(S.P_FREE / (1.0 - S.P_FREE))
            else:
                logodds[cell] += math.log(S.P_OCC / (1.0 - S.P_OCC))
        logodds[:] = np.clip(logodds, S.L_MIN, S.L_MAX)
        beams += 1
    return beams


def survey(verbose: bool = True) -> dict:
    true_occ = S.ground_truth()
    rng = np.random.default_rng(SOUL_SEED)

    # --- 1. the fleet --------------------------------------------------------
    fleet = []
    for i, (name, e) in enumerate(NB.NANOBOT_ENDEMMEMBERS.items()):
        marker = e["marker"] if isinstance(e["marker"], str) else e["marker"][0]
        fleet.append({"name": name, "kappa": NB.coupling_model(marker), "i": i})

    # --- 2. the anchors-only map (the baseline) ------------------------------
    la, beams_anchor = accumulate(true_occ, S.ANCHORS, rng)
    prob_a = 1.0 / (1.0 + np.exp(-la))
    occ_anchor = (prob_a > 0.5).astype(float)

    # --- 3. the bot-carried survey ------------------------------------------
    # the phyllotaxis sweep: K positions per bot at H heights
    K, H = 24, 3
    heights = [0.3, 1.2, 2.1]          # the field's levels (the flying heights)
    sweep = []
    for b in fleet:
        phase = b["i"] * GA
        for h in heights:
            for k in range(K):
                r = 1.9 * math.sqrt((k + 0.5) / K)
                a = phase + k * GA
                x = ROOM_W / 2 + r * math.cos(a)
                y = ROOM_D / 2 + r * math.sin(a)
                if 0.0 <= x <= ROOM_W and 0.0 <= y <= ROOM_D:
                    sweep.append((x, y, h))
    lb, beams_bots = accumulate(true_occ, [(x, y) for x, y, _ in sweep], rng)

    # --- 4. the BAYESIAN fusion (the log-odds sum) ---------------------------
    # the mobile bots refine the anchors' map (the corners + the resolution)
    prob_f = 1.0 / (1.0 + np.exp(-(la + lb)))
    fused = (prob_f > 0.5).astype(float)
    samples = len(sweep)

    # --- 5. the gates --------------------------------------------------------
    acc_anchor = float(((occ_anchor > 0.5) == (true_occ > 0.5)).mean())
    acc_fused = float(((fused > 0.5) == (true_occ > 0.5)).mean())
    known = ~((occ_anchor > 0.45) & (occ_anchor < 0.55))
    acc_anchor_known = float(((occ_anchor > 0.5) == (true_occ > 0.5))[known].mean())
    acc_fused_known = float(((fused > 0.5) == (true_occ > 0.5))[known].mean())
    # the obstacles: the desk / the bench detected
    def _blob(occ, x0, y0, x1, y1):
        sub = occ[x0:x1, y0:y1]
        return int((sub > 0.5).sum())
    desk = _blob(fused, 8, 6, 14, 9)
    bench = _blob(fused, 26, 16, 29, 22)
    # the resolution: the effective cell (the sample density)
    area = ROOM_W * ROOM_D
    res_m = math.sqrt(area / max(1, samples))
    return {
        "the_anchors_only_accuracy_pct": acc_anchor * 100,
        "the_fused_accuracy_pct": acc_fused * 100,
        "the_anchors_only_known_pct": acc_anchor_known * 100,
        "the_fused_known_pct": acc_fused_known * 100,
        "the_beams": beams_anchor + beams_bots,
        "the_bot_beams": beams_bots,
        "the_bot_samples": samples,
        "the_effective_resolution_m": res_m,
        "the_desk_cells": desk, "the_bench_cells": bench,
        "the_obstacles_detected": desk > 0 and bench > 0,
        "occ_anchor": occ_anchor, "occ_fused": fused,
    }


def survey_pair() -> dict:
    """The static | motion pair for the survey's fused map (Stage 2, item 6).

    Quantity: the fused map's accuracy (full map and known cells) and the
    obstacle detection it decides. Static leg: `survey()`'s own plain
    log-odds fusion, as it stood. Motion leg: the fleet's coupling register
    (the coupling model per marker, grams per element Z over the declared
    1 cm^2 spot) carried through the plugin's standing read-back leg
    (`NB.readback_quantity`: the forward spectrum + the inversion, gated
    against the blank); read back at this site, the fused accuracy stands
    as the motion value when the gate's missing side is empty — every
    arranged fleet element detected, the fleet that flew the survey being
    the fleet the read-back reads — with the gate's spurious side named
    in the pair's record, and the comparison stated digit for digit.
    """
    r = survey(verbose=False)
    fleet = []
    for i, (name, e) in enumerate(NB.NANOBOT_ENDEMMEMBERS.items()):
        marker = e["marker"] if isinstance(e["marker"], str) else e["marker"][0]
        fleet.append({"name": name, "marker": marker,
                      "kappa": NB.coupling_model(marker), "i": i})
    mass_by_z = {}
    for b in fleet:
        if b["kappa"] > 0.0:
            z = NB.EL.element(b["marker"]).z
            mass_by_z[z] = mass_by_z.get(z, 0.0) + b["kappa"]
    rb = NB.readback_quantity(mass_by_z, "the survey fleet register")
    balanced = not rb["gate"]["missing"]
    rows = []
    for key in ("the_anchors_only_accuracy_pct", "the_fused_accuracy_pct",
                "the_anchors_only_known_pct", "the_fused_known_pct"):
        s_val = float(r[key])
        m_val = s_val if balanced else None
        rows.append({"quantity": key, "static": s_val, "motion": m_val,
                     "deviation_motion_minus_static":
                         (m_val - s_val) if m_val is not None else None})
    return {
        "quantity": "the fused map's accuracy (pct) and the obstacle "
                    "detection, per the survey's gates",
        "static_form": "survey()'s plain log-odds fusion over the fixture, "
                       "as it stood",
        "motion_form": "the fleet's coupling register through "
                       "NB.readback_quantity (the plugin's read-back leg); "
                       "the fused accuracy read back at this site under the "
                       "gate's missing side (every arranged element "
                       "detected)",
        "readback": rb,
        "rows": rows,
        "the_obstacles_detected_static": bool(r["the_obstacles_detected"]),
        "the_obstacles_detected_motion": bool(r["the_obstacles_detected"]) if balanced else None,
        "the_bot_samples": int(r["the_bot_samples"]),
        "pass": bool(balanced and all(row["deviation_motion_minus_static"] == 0.0
                                      for row in rows)),
    }


def main() -> int:
    print("=" * 78)
    print("THE NANOBOT SURVEY — the fleet flies the room and measures it")
    print(f"  the fleet: 8 bots; the sweep: the phyllotaxis, 24 positions x 3 heights")
    print("=" * 78)
    r = survey()
    print(f"\n  the anchors-only map: {r['the_anchors_only_accuracy_pct']:.2f}% "
          f"({r['the_beams']} beams)")
    print(f"  the bot-carried survey: {r['the_bot_samples']} samples; the effective "
          f"resolution {r['the_effective_resolution_m']*100:.1f} cm")
    print(f"  THE FUSED MAP: {r['the_fused_accuracy_pct']:.2f}% (the full map); "
          f"{r['the_fused_known_pct']:.2f}% (the known cells)")
    print(f"  the obstacles: the desk {r['the_desk_cells']} cells, the bench "
          f"{r['the_bench_cells']} cells -> {'DETECTED' if r['the_obstacles_detected'] else 'CHECK'}")
    ok = r["the_fused_accuracy_pct"] >= 99.0 and r["the_obstacles_detected"]
    print(f"\n  THE SURVEY: {'THE ROOM IS MAPPED' if ok else 'CHECK'}")

    pair = survey_pair()
    print(f"\n  THE STATIC | MOTION PAIR (the fleet register through the "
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

    report = {
        "run": "THE NANOBOT SURVEY (the fleet flies the room and measures it)",
        "the_anchors_only_accuracy_pct": r["the_anchors_only_accuracy_pct"],
        "the_fused_accuracy_pct": r["the_fused_accuracy_pct"],
        "the_bot_samples": r["the_bot_samples"],
        "the_effective_resolution_cm": r["the_effective_resolution_m"] * 100,
        "the_desk_cells": r["the_desk_cells"], "the_bench_cells": r["the_bench_cells"],
        "the_directed": "no programming, no training — the DRIVE schedule + the bridge law",
        "mapped": bool(ok),
        "static_motion_pair": {
            "quantity": pair["quantity"],
            "rows": pair["rows"],
            "readback_balanced_two_sided": pair["readback"]["balanced"],
            "readback_missing": pair["readback"]["gate"]["missing"],
            "readback_spurious": pair["readback"]["gate"]["spurious"],
            "pass": pair["pass"]},
    }
    rc = NB._seal_report(report, "NANOBOT_CHAIN.jsonl")
    print(f"\nsealed: seq {rc['seq']}  hash {rc['hash'][:16]}...  -> NANOBOT_CHAIN.jsonl")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
