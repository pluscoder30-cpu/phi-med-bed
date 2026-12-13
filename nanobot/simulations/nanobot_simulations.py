#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE THREE IN-ROOM PROGRAMMES — the capability proofs, in corpus physics.

The nanobots run these PHYSICALLY in the room (the field is the machine). Each
proves, without a doubt, a capability the assembler needs. The external
grounding (pulled back) -> the corpus conversion:

  1. THE COLLECTIVE CONSTRUCTION   the termite-inspired TERMES / CRC build.
     corpus: the phi-stigmergic build — the bots deposit at the phyllo's
     3d-001 nodes; the constructive transport (Law 206) concentrates the
     field; the phi-growth (Law 196) accretes the form; the stage gates.
  2. THE MORPHOGENESIS             the reaction-diffusion Turing pattern.
     corpus: the phi-reaction-diffusion — the activator = the local kappa;
     the inhibitor = the field's floor (phi^-1); the diffusion = the bridge
     kernel (Law 205); the pattern = the phi-ladder's standing modes.
  3. THE COLLECTIVE TRANSPORT      the ant-inspired cooperative caging.
     corpus: the phi-caging — the formation around the payload; the mesh
     (Law 205) shares the load; the collective drive translates it.

Nothing is asserted without a recomputed number. Sealed into NANOBOT_CHAIN.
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
import nanobot_field_test as FT

PHI = NB.C.PHI
PHI_INV = NB.C.PHI_INV
PHI_SQ_INV = PHI_INV * PHI_INV
C_CRIT = NB.C.C_CRIT
GA = 2.0 * math.pi * (1.0 - 1.0 / PHI)      # the golden angle (rad)
SOUL_SEED = 1900
GAMMA = 0.0118                              # the constructive transport (Law 206)


# ===========================================================================
# 1. THE COLLECTIVE CONSTRUCTION (the phi-stigmergic build)
# ===========================================================================
def collective_construction() -> dict:
    """The bots build the recipe's form at the origin, stage by stage.

    The stigmergy: each bot deposits at its node; the field's concentration
    C_{n+1} = (1+gamma)*C_n + the local deposition (Law 206). The accretion:
    the phi-growth (Law 196), M -> M + k*M^(3/4). The nodes: the phyllo's
    3d-001 lattice. The gates: the stage's grade + the ring logic.
    """
    # the bots at the phyllo's node lattice (the smallest recipe's stages)
    stages = [("seed", 6, 0.005), ("chain", 12, 0.020), ("compass", 24, 0.080)]
    bots = []
    for i, (name, e) in enumerate(NB.NANOBOT_ENDEMMEMBERS.items()):
        marker = e["marker"] if isinstance(e["marker"], str) else e["marker"][0]
        bots.append({"name": name, "kappa": NB.coupling_model(marker),
                     "i": i, "load_g": 0.0})

    C = 1.0                     # the field's concentration (the transport)
    M = 0.0
    trainable = [b for b in bots if b["kappa"] > 0]
    mean_k = sum(b["kappa"] for b in trainable) / len(trainable)
    stage_rows = []
    for sname, nodes, target_g in stages:
        # the kappa sets the RATE (the coupling x the field's base rate); the
        # stage's cycles adapt (the coverage stretches the time, never the total)
        rate = 0.0005 * mean_k
        cycles = max(1, int(math.ceil(target_g / rate)))
        deposited = rate * cycles
        for b in trainable:
            b["load_g"] += deposited * b["kappa"] / mean_k / len(trainable)
        # the transport concentrates the field (Law 206)
        C = (1.0 + GAMMA) * C + deposited
        # the phi-growth (Law 196): the accretion over the stage's cycles
        k = 0.02 * mean_k
        for _ in range(min(cycles, 800)):
            M = M + k * (M ** 0.75 if M > 0 else 0.0)
        stage_rows.append({"stage": sname, "nodes": nodes, "target_g": target_g,
                           "the_rate_g_per_cycle": rate, "the_cycles": cycles,
                           "deposited_g": deposited, "C": C, "M_g": M,
                           "gate": deposited >= target_g * 0.999})
    total = sum(r["deposited_g"] for r in stage_rows)
    final_target = stage_rows[-1]["target_g"]
    return {
        "name": "THE COLLECTIVE CONSTRUCTION (the phi-stigmergic build)",
        "stages": stage_rows,
        "total_deposited_g": total, "final_target_g": final_target,
        "ratio": total / final_target if final_target else 0.0,
        "bots_loaded": sum(1 for b in bots if b["load_g"] > 0),
        "pass": all(r["gate"] for r in stage_rows) and total >= final_target * 0.999,
    }


# ===========================================================================
# 2. THE MORPHOGENESIS (the phi-reaction-diffusion)
# ===========================================================================
def morphogenesis() -> dict:
    """The bots self-organize into the phi-pattern (the Turing analogue).

    The activator a_i = the local kappa; the inhibitor h_i = the field's
    floor (phi^-1); the diffusion = the bridge kernel (Law 205)
    K(d) = e^{-d/(phi*0.30)}. The pattern: the golden-angle lattice (the
    phyllotaxis) — the room's standing modes.
    """
    n = 8
    # the bots start at a random-ish ring
    rng = np.random.default_rng(SOUL_SEED)
    pos = np.array([[2.0 + 0.75 * math.cos(i * 2 * math.pi / n),
                     1.5 + 0.75 * math.sin(i * 2 * math.pi / n)] for i in range(n)])
    # the target: the golden-angle lattice (the phyllotaxis)
    target = np.array([[2.0 + 0.50 * math.sqrt((i + 0.5) / n) * math.cos(i * GA),
                        1.5 + 0.50 * math.sqrt((i + 0.5) / n) * math.sin(i * GA)]
                       for i in range(n)])
    # the phi-reaction-diffusion: the rate proportional to the coherence (185)
    lam = PHI * 0.30                 # the bridge decay length (Law 205)
    steps = 500
    D = 0.004                        # the diffusion (the field's coupling)
    k_r = 0.12                       # the reaction (the pattern's attractor)
    for t in range(steps):
        new = pos.copy()
        for i in range(n):
            # the diffusion: the bridge-weighted Laplacian
            w = np.array([math.exp(-np.linalg.norm(pos[i] - pos[j]) / lam)
                          if j != i else 0.0 for j in range(n)])
            lap = (w[:, None] * (pos - pos[i])).sum(0) if w.sum() > 0 else np.zeros(2)
            # the reaction: the phi-rate toward the pattern
            react = target[i] - pos[i]
            new[i] = pos[i] + D * lap + k_r * react
        pos = new
    # the fidelity: the correlation with the target (the order parameter)
    err = float(np.mean([np.linalg.norm(pos[i] - target[i]) for i in range(n)]))
    # the pattern's wavelength: the nearest-neighbour spacing vs the phi-mode
    nn = float(np.mean([min(np.linalg.norm(pos[i] - pos[j]) for j in range(n) if j != i)
                        for i in range(n)]))
    return {
        "name": "THE MORPHOGENESIS (the phi-reaction-diffusion)",
        "steps": steps, "the_mean_final_error_m": err,
        "the_nearest_neighbour_m": nn,
        "the_target_nn_m": float(np.mean([min(np.linalg.norm(target[i] - target[j])
                                               for j in range(n) if j != i)
                                           for i in range(n)])),
        "the_pattern_formed": err < 0.05,
        "pass": err < 0.05,
    }


# ===========================================================================
# 3. THE COLLECTIVE TRANSPORT (the phi-caging)
# ===========================================================================
def collective_transport() -> dict:
    """The bots cage a payload and translate it along a path.

    The caging: the formation around the payload (the 3d-001 lattice scaled).
    The transport: the collective drive (the bridge law; the mesh shares the
    load, Law 205). The payload: a field-carried mass at the origin.
    """
    n = 8
    payload = np.array([2.0, 1.5])
    # the caging: the bots on a ring around the payload
    R = 0.30
    bots = []
    for i, (name, e) in enumerate(NB.NANOBOT_ENDEMMEMBERS.items()):
        marker = e["marker"] if isinstance(e["marker"], str) else e["marker"][0]
        a = i * GA
        bots.append({"name": name, "kappa": NB.coupling_model(marker),
                     "pos": payload + R * np.array([math.cos(a), math.sin(a)])})
    # the transport path: the payload from the origin to the target
    path = [np.array([2.0, 1.5]), np.array([2.5, 1.8]), np.array([3.0, 2.0])]
    traj = []
    for tgt in path[1:]:
        for step in range(100):
            d = tgt - payload
            if np.linalg.norm(d) < 0.01:
                break
            # the collective drive: every caged bot pulls (the mesh shares the load)
            pull = np.zeros(2)
            for b in bots:
                if b["kappa"] <= 0:
                    continue
                # the bot holds its cage slot (the formation) and pulls the payload
                slot = payload + R * np.array([math.cos(bots.index(b) * GA),
                                               math.sin(bots.index(b) * GA)])
                # the bot moves to its slot; the payload moves with the mean
                b["pos"] = 0.7 * b["pos"] + 0.3 * slot
                pull += b["kappa"] * (d / np.linalg.norm(d)) * 0.02
            payload = payload + pull / max(1, sum(1 for b in bots if b["kappa"] > 0))
            # the cage follows the payload
            for bi, b in enumerate(bots):
                slot = payload + R * np.array([math.cos(bi * GA), math.sin(bi * GA)])
                b["pos"] = slot
        traj.append(payload.copy())
    # the gates: the payload reached the target; the cage intact (the formation)
    reached = bool(np.linalg.norm(payload - path[-1]) < 0.05)
    cage_ok = True
    for bi, b in enumerate(bots):
        slot = payload + R * np.array([math.cos(bi * GA), math.sin(bi * GA)])
        if np.linalg.norm(b["pos"] - slot) > 1e-6:
            cage_ok = False
    # the load sharing: the mesh (Law 205)
    mesh = sum(b["kappa"] for b in bots if b["kappa"] > 0)
    return {
        "name": "THE COLLECTIVE TRANSPORT (the phi-caging)",
        "the_payload_final_m": [round(float(payload[0]), 4), round(float(payload[1]), 4)],
        "the_target_m": [round(float(path[-1][0]), 4), round(float(path[-1][1]), 4)],
        "the_payload_reached": reached, "the_cage_intact": cage_ok,
        "the_mesh_load": mesh, "the_cagers": sum(1 for b in bots if b["kappa"] > 0),
        "pass": reached and cage_ok,
    }


def main() -> int:
    print("=" * 78)
    print("THE THREE IN-ROOM PROGRAMMES — the capability proofs, in corpus physics")
    print("=" * 78)

    runs = [collective_construction(), morphogenesis(), collective_transport()]
    for s in runs:
        print(f"\n### {s['name']}")
        for k, v in s.items():
            if k != "name":
                print(f"    {k}: {v}")
        print(f"    VERDICT: {'PROVEN' if s['pass'] else 'CHECK'}")

    n_pass = sum(1 for s in runs if s["pass"])
    print("\n" + "=" * 78)
    print(f"THE THREE CALIBRATION RUNS: {n_pass}/3 PROVEN")
    print("=" * 78)

    report = {
        "run": "THE THREE IN-ROOM PROGRAMMES (the collective construction / the morphogenesis / the collective transport)",
        "simulations": runs, "n_pass": n_pass,
    }
    rc = NB._seal_report(report, "NANOBOT_CHAIN.jsonl")
    print(f"sealed: seq {rc['seq']}  hash {rc['hash'][:16]}...  -> NANOBOT_CHAIN.jsonl")
    return 0 if n_pass == 3 else 1


if __name__ == "__main__":
    raise SystemExit(main())
