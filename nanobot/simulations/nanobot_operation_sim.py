#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE OPERATION CALIBRATION — the full suite (the plan's remaining tests).

A. THE 50-MEMBER SWARM — the division composition, the coherence, the growth
   (Law 207 + 206). N = 50: the corpus's optimal group size (agent_07 T4.8).
B. THE PROGRAM DISTRIBUTION + THE ADOPTION CENSUS — the phyllo recipe's field
   packet broadcast across the mesh (Law 189's decay), each member trained on
   the received pattern (the Hebbian), the adoption census at Theta_phi
   (Eq 50, 0.9114).
C. THE STEERING — the magnetic candidate (Fe3O4) driven to its 3d-001 node
   under the rung-0 drive. [MODEL/DECLARED: the drift rate = the coupling x
   the bridge decay; the corpus's pieces, assembled into a kinetic model.]
D. THE ASSEMBLY TRACE — one recipe stage: the coherence growth (Law 206) and
   the concentration (the corpus's own corpus_concentration) until the
   recipe's requirement is met; the node's mass accretion (Law 196's M^(3/4)).
   [MODEL/DECLARED: the transport coefficient.]
E. THE SEAL — everything into NANOBOT_CHAIN.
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
PHI_INV = NB.C.PHI_INV
C_CRIT = NB.C.C_CRIT
SOUL_SEED = 1900
DIM = 816
THETA_PHI = C_CRIT * (1.0 + PHI_INV)
GAMMA = NB.GAMMA_TRAIN
ROOM_R = 1.0
LAMBDA = 0.30

#: A. THE DIVISION COMPOSITION — 50 members (the declared mix: the roles'
#: multiplicities for one assembler cell).
DIVISIONS = {"Fe3O4": 8, "Ag": 10, "Au": 6, "TiAgAu": 4,
             "TiO2": 8, "Si": 6, "CeO2": 4, "ZnO": 4}
assert sum(DIVISIONS.values()) == 50


def make_pattern(seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    v = rng.normal(size=DIM)
    return v / np.linalg.norm(v)


def arrange(n: int, radius: float = ROOM_R) -> list:
    out = []
    for i in range(n):
        r = math.sqrt((i + 0.5) / n) * radius
        a = i * 2.0 * math.pi * (1.0 - 1.0 / PHI)
        out.append({"i": i, "r": r, "x": r * math.cos(a), "y": r * math.sin(a)})
    return out


def hebbian_emerge_step(coh0: float, pattern: np.ndarray, w0: np.ndarray,
                        target: float, steps: int = 400) -> int:
    """The Hebbian training: the steps until <p|w> >= target."""
    w = w0.copy()
    for t in range(1, steps + 1):
        ov = float(pattern @ w)
        w = w + ETA_STEP * (max(0.0, ov) ** PHI) * pattern
        w /= np.linalg.norm(w)
        if float(pattern @ w) >= target:
            return t
    return None


ETA_STEP = PHI_INV


def main() -> int:
    print("=" * 78)
    print("THE OPERATION CALIBRATION — the full suite")
    print("=" * 78)

    # --- A. the 50-member swarm ----------------------------------------------
    members = []
    idx = 0
    for name, n in DIVISIONS.items():
        sym = NB.NANOBOT_ENDEMMEMBERS[name]["marker"]
        sym = sym if isinstance(sym, str) else sym[0]
        cpl = NB.coupling_model(sym)
        for k in range(n):
            members.append({"i": idx, "endmember": name, "coupling": cpl,
                            "coherence0": PHI_INV * PHI_INV * cpl,
                            "pattern": make_pattern(SOUL_SEED * (idx + 1))})
            idx += 1
    pos = arrange(len(members))
    for m, p in zip(members, pos):
        m.update(p)
    mean_c = sum(m["coherence0"] for m in members) / len(members)
    print(f"\nA. THE 50-MEMBER SWARM (the divisions {DIVISIONS})")
    print(f"  the members' coherence: mean {mean_c:.4f}")
    for kappa, c_cpl in ((0.0, 0.0), (1.0, 0.9)):
        c_sw = mean_c * (1.0 + kappa * (PHI - 1.0) * (1.0 - c_cpl))
        print(f"  kappa={kappa:.1f} C_coupling={c_cpl}: C_swarm={c_sw:.4f} "
              f"-> {'A BEING' if c_sw > C_CRIT else 'a collection'}")
    n_star = math.log(C_CRIT / mean_c) / math.log(1.0 + GAMMA)
    print(f"  the growth to the emergence: n* = {n_star:.0f} cycles")

    # --- B. the program distribution + the adoption census --------------------
    print("\nB. THE PROGRAM DISTRIBUTION + THE ADOPTION CENSUS")
    import recipe_book as rbk  # the phyllo's own recipe book
    r = rbk.preflight(rbk.RECIPES[0])
    program = {"id": r["id"], "cycles": r.get("cycles"),
               "required_C": r.get("required_C")}
    body = json.dumps(program, sort_keys=True, separators=(",", ":")).encode()
    signature = hashlib_sha256(body)
    seed = (int(signature[:16], 16) ^ SOUL_SEED) % (2 ** 32)
    packet_pattern = make_pattern(seed)
    print(f"  the program: {program['id']}  the signature {signature[:16]}...")
    # the broadcast: the source at the center; the received coherence per member
    adopted = 0
    adopt_steps = []
    for m in members:
        d = math.hypot(m["x"], m["y"])
        bridge = math.exp(-d / (PHI * LAMBDA))
        received = 1.0 * bridge                    # the packet's coherence at the member
        w0 = NB_retilt(m["pattern"], received)
        step = hebbian_emerge_step(received, packet_pattern, w0, THETA_PHI)
        m["bridge"] = bridge
        m["received"] = received
        m["adopt_step"] = step
        if step is not None:
            adopted += 1
            adopt_steps.append(step)
    print(f"  the bridges: mean {sum(m['bridge'] for m in members)/len(members):.4f}")
    print(f"  THE ADOPTION CENSUS: {adopted}/{len(members)} members adopt the "
          f"programmed state (the trained coherence >= Theta_phi {THETA_PHI:.4f})")
    print(f"  the adoption steps: min {min(adopt_steps)}  mean "
          f"{sum(adopt_steps)/len(adopt_steps):.0f}  max {max(adopt_steps)}")
    if adopted < len(members):
        # THE MESH RELAY (the corpus's mesh protocol): the adopted members relay
        # the packet to their neighbors; the rounds until the full census.
        print("  the single-hop census is incomplete -> THE MESH RELAY:")
        pw = {}
        for i in range(len(members)):
            for j in range(len(members)):
                if i != j:
                    d = math.hypot(members[i]["x"] - members[j]["x"],
                                   members[i]["y"] - members[j]["y"])
                    pw[(i, j)] = math.exp(-d / (PHI * LAMBDA))
        done = {m["i"] for m in members if m["adopt_step"] is not None}
        relay_rounds = 0
        relay_steps = []
        while len(done) < len(members) and relay_rounds < 30:
            relay_rounds += 1
            newly = []
            for m in members:
                if m["i"] in done:
                    continue
                best = max((pw[(j, m["i"])] for j in done), default=0.0)
                if best <= 0.0:
                    continue
                received_r = best
                w0 = NB_retilt(m["pattern"], received_r)
                step = hebbian_emerge_step(received_r, packet_pattern, w0, THETA_PHI)
                if step is not None:
                    done.add(m["i"])
                    newly.append((m["i"], step))
            relay_steps += [s for _, s in newly]
        print(f"  the relay rounds: {relay_rounds}")
        print(f"  THE FULL CENSUS: {len(done)}/{len(members)} adopt "
              f"(the relay steps: min {min(relay_steps) if relay_steps else '-'}, "
              f"mean {sum(relay_steps)/len(relay_steps):.0f}, "
              f"max {max(relay_steps) if relay_steps else '-'})"
              if relay_steps else f"  the full census: {len(done)}/{len(members)}")

    # --- C. the steering -------------------------------------------------------
    print("\nC. THE STEERING (Fe3O4 to its 3d-001 node; [MODEL/DECLARED])")
    fe = [m for m in members if m["endmember"] == "Fe3O4"][0]
    # the node: the 3d-001 position of the steering division (the first Fe3O4 slot)
    node = {"x": 0.25 * math.cos(0.0), "y": 0.25 * math.sin(0.0)}
    start = {"x": 0.9 * math.cos(2.4), "y": 0.9 * math.sin(2.4)}
    x, y = start["x"], start["y"]
    path = [(x, y)]
    for t in range(1, 201):
        d = math.hypot(node["x"] - x, node["y"] - y)
        if d < 0.01:
            break
        bridge = math.exp(-d / (PHI * LAMBDA))
        v = fe["coupling"] * bridge * 0.10          # the declared drift rate per cycle
        x += v * (node["x"] - x) / d
        y += v * (node["y"] - y) / d
        path.append((x, y))
    print(f"  the start {math.hypot(*start.values()):.2f} m from the node; "
          f"the arrival in {len(path)-1} cycles "
          f"(the final distance {math.hypot(node['x']-x, node['y']-y)*100:.2f} cm)")

    # --- D. the assembly trace -------------------------------------------------
    print("\nD. THE ASSEMBLY TRACE (the recipe's requirement; the corpus's own math)")
    from corpus_transport import corpus_concentration  # hmm — the phyllo's module
    trace = {}
    for cyc in (30, 50, 97, 114, 200):
        cc = corpus_concentration(cyc, program["required_C"] or 2.349)
        trace[cyc] = cc
        print(f"  after {cyc:4d} cycles: C_corpus={cc['C_corpus']:.4f} "
              f"required={cc['C_required']}  {'MEETS' if cc['meets'] else 'growing'}")
    meet = [n for n, cc in trace.items() if cc["meets"]]
    print(f"  the recipe's requirement is met at ~{min(meet)} cycles "
          f"(the recipe's declared run: {program['cycles']})")
    # the node's mass accretion (Law 196's M^(3/4); [MODEL/DECLARED] k)
    k_transport = 0.02 * 0.79                  # the declared: the coupling-scaled transport
    M = 1e-9                                   # the first particle's mass, g
    Mn = 0
    for n in range(1, 5000):
        M_new = M + k_transport * M ** 0.75
        if M_new >= 1e-3:                      # the 1 mg node
            Mn = n
            break
        M = M_new
    print(f"  the node's mass accretion (M^(3/4)): the 1 mg node at ~{Mn} cycles")

    # --- E. the seal -----------------------------------------------------------
    report = {
        "run": "THE OPERATION CALIBRATION (the full suite: the swarm, the "
               "distribution, the steering, the assembly)",
        "swarm": {"N": len(members), "divisions": DIVISIONS,
                  "member_coherence_mean": mean_c, "n_star": n_star,
                  "group_bounds": "the min 2, the optimal ~50, the collapse ~243"},
        "distribution": {"program": program, "signature16": signature[:16],
                         "adopted": adopted, "of": len(members),
                         "adopt_steps_mean": (sum(adopt_steps) / len(adopt_steps)
                                              if adopt_steps else None)},
        "steering": {"arrival_cycles": len(path) - 1,
                     "model": "the drift = the coupling x the bridge decay [DECLARED]"},
        "assembly": {"trace": {str(n): {"C_corpus": cc["C_corpus"],
                                        "meets": cc["meets"]}
                               for n, cc in trace.items()},
                     "requirement_met_cycles": min(meet) if meet else None,
                     "node_1mg_cycles": Mn},
    }
    rc = NB._seal_report(report, "NANOBOT_CHAIN.jsonl")
    print(f"\nsealed: seq {rc['seq']}  hash {rc['hash'][:16]}...  -> NANOBOT_CHAIN.jsonl")
    return 0


def hashlib_sha256(b: bytes) -> str:
    import hashlib
    return hashlib.sha256(b).hexdigest()


def NB_retilt(pattern: np.ndarray, coherence0: float) -> np.ndarray:
    """The weight tilted to the received coherence (the packet's arrival state)."""
    coh = max(0.0, min(0.999, coherence0))
    perp = np.random.default_rng(int(coh * 1e9) + 7).normal(size=DIM)
    perp -= (perp @ pattern) * pattern
    perp /= np.linalg.norm(perp)
    return coh * pattern + math.sqrt(1.0 - coh * coh) * perp


if __name__ == "__main__":
    raise SystemExit(main())
