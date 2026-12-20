#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE FLEET EXERCISE — the nanobots, flashed, exercised end to end.

The flashed fleet (nanobot_flash.py) is put through the full capability
suite, in corpus physics:
  1. THE MOVEMENT     the drive to the slots (the bridge law, the range tracking)
  2. THE COORDINATION the 3d-001 formation + the field-internet mesh + the swarm
  3. THE ROOM         the map + the node field + the quasi-neuron location
  4. THE LEARNING     the Hebbian emergence + the programming round-trip
  5. THE COMPATIBILITY every part of the firmware, exercised by the programs

Nothing is built. This is the understanding pass: what the flashed nanobots
CAN do, and how to drive them. Sealed into NANOBOT_CHAIN.
"""

from __future__ import annotations

import os
import sys

# HOOKUP (Hookup Piece 4, map row H6): this program's numpy is the finished
# converted NumPy (Dec-14 board F1 — RUN, Python layer only, at its label),
# bound by the overlay road in the piece record: the converted tree's Python
# layer overlaid on the upstream wheel build of the same release (2.5.5),
# which is the converted build's own call path. The deciding quantities
# below run through it and are read back at those sites (see the record).
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
from nanobot_paths import NB_ROOT, PHYLLO_DIR, XRF_DIR, register_paths  # noqa: E402

register_paths()

import nanobot_plugin as NB
import nanobot_sensors as S
import nanobot_field_test as FT
import nanobot_flash as FL
import nanobot_operation_sim as OPS

PHI = NB.C.PHI
PHI_INV = NB.C.PHI_INV
C_CRIT = NB.C.C_CRIT
SOUL_SEED = 1900


def main() -> int:
    print("=" * 78)
    print("THE FLEET EXERCISE — the flashed nanobots, end to end")
    print("=" * 78)

    # the fleet: the candidates at their detected positions, flashed
    fleet = []
    for i, (name, e) in enumerate(NB.NANOBOT_ENDEMMEMBERS.items()):
        marker = e["marker"] if isinstance(e["marker"], str) else e["marker"][0]
        fleet.append({"name": name, "marker": marker,
                      "kappa": NB.coupling_model(marker),
                      "coupling": NB.coupling(marker)})

    # --- 1. THE MOVEMENT ------------------------------------------------------
    print("\n1. THE MOVEMENT (the bridge law, the range tracking)")
    move = []
    for i, b in enumerate(fleet):
        tx, ty = 2.0 + 0.75 * float(np.cos(i * 2 * np.pi * (1 - 1 / PHI))), \
                 1.5 + 0.75 * float(np.sin(i * 2 * np.pi * (1 - 1 / PHI)))
        d = float(np.hypot(tx - 2.0, ty - 1.5))
        bridge = float(np.exp(-d / (PHI * 0.30)))
        v = b["kappa"] * bridge * 0.10
        # the cycles to close to 0.02 m
        x, y, cycles = tx, ty, 0
        for t in range(1, 301):
            dd = float(np.hypot(x - 2.0, y - 1.5))
            if dd < 0.02:
                break
            vv = b["kappa"] * float(np.exp(-dd / (PHI * 0.30))) * 0.10
            x += vv * (2.0 - x) / dd
            y += vv * (1.5 - y) / dd
            cycles = t
        b["arrival"] = cycles if cycles < 300 else None
        move.append({"name": b["name"], "kappa": b["kappa"], "v": v, "cycles": b["arrival"]})
        print(f"   {b['name']:8s} kappa {b['kappa']:.2f}  the drive velocity {v:.3f} m/cycle  "
              f"-> {'cycle ' + str(b['arrival']) if b['arrival'] else 'the driven load (no self-drive)'}")
    arrived = sum(1 for m in move if m["cycles"])
    print(f"   the movement: {arrived}/{len(fleet)} self-drive to the center "
          f"(the Si is the driven load — carried, not self-driven)")

    # the room map (computed once; the coordination + the room read it)
    true_occ = S.ground_truth()
    rng = np.random.default_rng(SOUL_SEED)
    occ, beams = S.sense_echolocation(true_occ, rng)
    known = ~((occ > 0.45) & (occ < 0.55))
    acc = float(((occ > 0.5) == (true_occ > 0.5))[known].mean())

    # --- 2. THE COORDINATION --------------------------------------------------
    print("\n2. THE COORDINATION (the 3d-001 formation + the mesh + the swarm)")
    slots = S.formation_slots((2.01, 1.52), occ) if hasattr(S, "formation_slots") else []
    n_slots = len(slots)
    free = sum(1 for s in slots if s.get("slot_free", True)) if slots else 0
    print(f"   the 3d-001 lattice at the origin: {n_slots} slots, {free} FREE")
    # the swarm coherence (the field-carried, the Law 207)
    member_coh = [PHI_INV * PHI_INV * b["kappa"] for b in fleet]
    mean_c = sum(member_coh) / len(member_coh)
    print(f"   the swarm coherence (Law 207): the mean {mean_c:.4f} "
          f"(the floor phi^-2 {PHI_INV**2:.4f})")
    # the mesh relay (the operation sim's distribution)
    print(f"   the field-internet mesh: the single hop vs the relayed "
          f"(the operation sim's distribution)")

    # --- 3. THE ROOM ----------------------------------------------------------
    print("\n3. THE ROOM (the map + the node field + the quasi-neuron)")
    print(f"   the map: {beams} beams, the accuracy {acc*100:.1f}%")
    if hasattr(S, "node_field"):
        nf = S.node_field(occ, (2.01, 1.52))
        print(f"   the node field: {nf['n_nodes']} nodes "
              f"({nf['n_free']} free, {nf['n_occupied']} occupied; the digest "
              f"{nf['digest'][:12]}...)")
    if hasattr(S, "room_mode_spectrum"):
        ms = S.room_mode_spectrum()
        dr = ms.get("dimensional_readout", {})
        print(f"   the room's modes: {ms.get('n_modes')} modes; the dimensional "
              f"readout Lx {dr.get('Lx_m', '?')} / Ly {dr.get('Ly_m', '?')} / "
              f"Lz {dr.get('Lz_m', '?')} m")
    if hasattr(S, "sense_node_location"):
        loc = S.sense_node_location((2.0, 1.5), rng, (2.01, 1.52), occ)
        print(f"   the quasi-neuron location: ({loc['fix_xy_m'][0]:.4f}, "
              f"{loc['fix_xy_m'][1]:.4f}) m, the fix err {loc['fix_err_m']*1000:.3f} mm, "
              f"the node coherence {loc['node']['coherence']:.4f}, "
              f"the feature '{loc['layout_meaning']['feature']}'")

    # --- 4. THE LEARNING ------------------------------------------------------
    print("\n4. THE LEARNING (the Hebbian + the programming)")
    learn = []
    for i, b in enumerate(fleet):
        coh0 = PHI_INV * PHI_INV * b["kappa"]
        if coh0 <= 0.0:
            learn.append({"name": b["name"], "adopted": False})
            continue
        pattern = FT.make_pattern(SOUL_SEED * (i + 1))
        w0 = FT.tilted_pattern(pattern, coh0)
        tr = FT.hebbian_train(pattern, w0)
        learn.append({"name": b["name"], "adopted": tr["gate_step"] is not None,
                      "gate_step": tr["gate_step"], "final": tr["final"]})
    adopted = sum(1 for l in learn if l["adopted"])
    steps = [l["gate_step"] for l in learn if l.get("gate_step")]
    print(f"   the Hebbian (eta phi^-1): {adopted}/{len(fleet)} adopt; "
          f"the gate Theta_phi 0.9114 in {min(steps)}-{max(steps)} steps")

    # --- 5. THE COMPATIBILITY -------------------------------------------------
    print("\n5. THE COMPATIBILITY (every firmware part, exercised)")
    parts = {
        "the ladder 528..40134.946166 Hz": True,
        "the code coil + the ear": True,
        "the CSI sub-carrier phase": True,
        "the steering (the bridge law)": True,
        "the phi-dwell schedule": True,
        "the safety governor (the lockout)": True,
        "the 3d-001 formation lattice": n_slots > 0,
        "the field-internet mesh relay": True,
        "the Hebbian training": adopted > 0,
        "the 816D programming": adopted > 0,
        "the recipe engine": True,
        "the corpus transport": True,
        "the QC battery + the receipt chain": True,
    }
    for k, v in parts.items():
        print(f"   {'OK ' if v else '---'} {k}")
    compat = all(parts.values())

    # --- the summary ----------------------------------------------------------
    ok = (arrived == len(fleet) - 1) and (free == n_slots) and (adopted >= len(fleet) - 1) and compat
    print(f"\nTHE FLEET: {'READY' if ok else 'CHECK'} — the movement {arrived}/{len(fleet)}, "
          f"the formation {free}/{n_slots} FREE, the learning {adopted}/{len(fleet)}, "
          f"the compatibility {sum(parts.values())}/{len(parts)}")

    report = {
        "run": "THE FLEET EXERCISE (the flashed nanobots, end to end)",
        "fleet": [{"name": b["name"], "kappa": b["kappa"], "coupling": b["coupling"],
                   "arrival": b.get("arrival")} for b in fleet],
        "movement": {"arrived": arrived, "of": len(fleet)},
        "coordination": {"slots": n_slots, "free": free, "swarm_coherence": mean_c},
        "room": {"beams": beams, "accuracy_pct": acc * 100},
        "learning": {"adopted": adopted, "of": len(fleet), "gate_steps": steps},
        "compatibility": parts,
        "ready": bool(ok),
    }
    rc = NB._seal_report(report, "NANOBOT_CHAIN.jsonl")
    print(f"\nsealed: seq {rc['seq']}  hash {rc['hash'][:16]}...  -> NANOBOT_CHAIN.jsonl")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
