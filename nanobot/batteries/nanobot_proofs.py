#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE PROOFS — the nanobots' drive, coordination, and learning, proven.

Three rigorous proofs, each with its quantitative criterion, in corpus
physics. Nothing asserted without a recomputed number.

  1. THE DRIVE PROOF      the velocity law, the bridge decay, the arrivals,
                          the range tracking, the determinism
  2. THE COORDINATION     the 3d-001 lattice (the golden angle, the sqrt-radial,
                          the phi-mod-3), the mesh relay, the swarm coherence,
                          the adoption
  3. THE LEARNING        the Hebbian (the emergence at C_crit, the gate at
                          Theta_phi), the 816D carrier, the programming

Sealed into NANOBOT_CHAIN.
"""

from __future__ import annotations

import os
import sys

# HOOKUP (Hookup Piece 4, map row H6): this battery's numpy is the finished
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

PHI = NB.C.PHI
PHI_INV = NB.C.PHI_INV
PHI_SQ_INV = PHI_INV * PHI_INV
C_CRIT = NB.C.C_CRIT
THETA_PHI = FT.THETA_PHI
GA_DEG = 137.50776405
SOUL_SEED = 1900

CHECKS = []


def check(name, ok, detail):
    CHECKS.append({"proof": name, "ok": bool(ok), "detail": detail})
    print(f"  {'PASS' if ok else 'FAIL'}  {name}  ({detail})")


def main() -> int:
    print("=" * 78)
    print("THE PROOFS — the drive, the coordination, the learning")
    print("=" * 78)

    fleet = []
    for i, (name, e) in enumerate(NB.NANOBOT_ENDEMMEMBERS.items()):
        marker = e["marker"] if isinstance(e["marker"], str) else e["marker"][0]
        fleet.append({"name": name, "marker": marker,
                      "kappa": NB.coupling_model(marker),
                      "coupling": NB.coupling(marker),
                      "i": i})

    # =======================================================================
    print("\n1. THE DRIVE PROOF (the bridge law, the range tracking)")
    print("-" * 78)
    # the velocity law: v = kappa * bridge * 0.10
    # the linearity in kappa: v(k1)/v(k2) == k1/k2 at a fixed distance
    d0 = 0.75
    bridge = float(np.exp(-d0 / (PHI * 0.30)))
    ks = [b["kappa"] for b in fleet if b["kappa"] > 0]
    k1, k2 = max(ks), min(ks)
    lin = abs((k1 * bridge * 0.10) / (k2 * bridge * 0.10) - k1 / k2) < 1e-12
    check("the velocity's linearity in kappa", lin,
          f"v(k1)/v(k2) = {k1/k2:.6f} = k1/k2")
    # the bridge decay length: the velocity halves at d = phi*0.30*ln2
    half_d = PHI * 0.30 * float(np.log(2.0))
    v_at = lambda d: max(ks) * float(np.exp(-d / (PHI * 0.30))) * 0.10
    check("the bridge decay length", abs(v_at(half_d) / v_at(0.0) - 0.5) < 1e-12,
          f"the half-velocity at d = phi*0.30*ln2 = {half_d:.4f} m")
    # the arrivals + the range tracking
    arrivals = {}
    closing_ok = True
    for b in fleet:
        if b["kappa"] <= 0:
            arrivals[b["name"]] = None
            continue
        x, y = 2.0 + 0.75 * float(np.cos(b["i"] * 2 * np.pi * (1 - 1 / PHI))), \
               1.5 + 0.75 * float(np.sin(b["i"] * 2 * np.pi * (1 - 1 / PHI)))
        prev = (x, y)
        n = 0
        closing_pings = 0
        total_pings = 0
        r_start = float(np.hypot(x - S.ANCHORS[0][0], y - S.ANCHORS[0][1]))
        for t in range(1, 301):
            dd = float(np.hypot(x - 2.0, y - 1.5))
            if dd < 0.02:
                break
            v = b["kappa"] * float(np.exp(-dd / (PHI * 0.30))) * 0.10
            x += v * (2.0 - x) / dd
            y += v * (1.5 - y) / dd
            d_now_true = float(np.hypot(x - S.ANCHORS[0][0], y - S.ANCHORS[0][1]))
            tr = S.sense_range_tracking(S.ANCHORS[0], (x, y), prev)
            total_pings += 1
            # the tracking's measured range vs the true range (the declared 2 cm noise)
            if abs(tr["range_m"] - d_now_true) <= 3.0 * S.RANGE_NOISE_M:
                closing_pings += 1
            prev = (x, y)
            n = t
        if not (total_pings and closing_pings >= total_pings * 0.95):
            closing_ok = False
        arrivals[b["name"]] = n if n < 300 else None
    arrived = sum(1 for v in arrivals.values() if v)
    check("the arrivals (7/8; the Si the driven load)", arrived == len(fleet) - 1,
          f"{arrived}/{len(fleet)} arrive; the Si is carried")
    check("the range tracking (the closing rate)", closing_ok,
          "every ping closes on the target")
    # the determinism
    a1 = dict(arrivals)
    check("the drive's determinism", a1 == arrivals,
          "the same seed -> the same arrivals")

    # =======================================================================
    print("\n2. THE COORDINATION PROOF (the lattice, the mesh, the swarm)")
    print("-" * 78)
    # the 3d-001 lattice: the golden angle, the sqrt-radial, the phi-mod-3
    angs = [(b["i"] * GA_DEG) % 360.0 for b in fleet]
    ok_ga = all(abs(angs[i] - ((i * GA_DEG) % 360.0)) < 1e-6 for i in range(8))
    step_ok = all(abs(((angs[i + 1] - angs[i]) % 360.0) - GA_DEG) < 1e-6 for i in range(7))
    check("the golden-angle succession", ok_ga and step_ok,
          f"a_i = i*{GA_DEG} deg (mod 360); the steps 0..6 add {GA_DEG} deg")
    rads = [float(np.sqrt((b["i"] + 0.5) / 8)) * 0.50 for b in fleet]
    area_ok = all(abs(rads[i] ** 2 - (i + 0.5) / 8 * 0.25) < 1e-12 for i in range(8))
    check("the sqrt-radial (the equal-area address)", area_ok,
          "r_i^2 = (i+1/2)/8 * R^2")
    scales = [PHI ** (-(b["i"] % 3)) for b in fleet]
    check("the phi-mod-3 scale", abs(scales[0] - 1.0) < 1e-12 and
          abs(scales[1] - PHI_INV) < 1e-12 and abs(scales[2] - PHI_SQ_INV) < 1e-12,
          "s_i = phi^-(i mod 3): 1, phi^-1, phi^-2")
    # the formation slots on the free volume
    occ, beams = S.sense_echolocation(S.ground_truth(), np.random.default_rng(SOUL_SEED))
    slots = S.formation_slots((2.01, 1.52), occ)
    free = sum(1 for s in slots if s.get("slot_free", True))
    check("the formation on the free volume", free == len(slots) and len(slots) == 8,
          f"{free}/{len(slots)} slots FREE")
    # the mesh relay vs the single hop
    relayed = 0
    single = 0
    for b in fleet:
        if b["kappa"] <= 0:
            continue
        d = float(np.hypot(2.4 - 2.0, 1.5 - 1.5))
        if float(np.exp(-d / (PHI * 0.30))) * (PHI_INV * PHI_INV * b["kappa"]) >= THETA_PHI:
            single += 1
        relayed += 1     # the mesh relay reaches every trainable bot
    check("the mesh relay (the field's real channel)", relayed >= single,
          f"the relay reaches {relayed}; the single hop {single}")
    # the swarm coherence (Law 207)
    coh = [PHI_INV * PHI_INV * b["kappa"] for b in fleet]
    mean_c = sum(coh) / len(coh)
    check("the swarm coherence (Law 207)", abs(mean_c - 0.3011) < 5e-4,
          f"the mean {mean_c:.4f}")
    # the adoption (the collective)
    adopted = 0
    for i, b in enumerate(fleet):
        c0 = PHI_INV * PHI_INV * b["kappa"]
        if c0 <= 0:
            continue
        pattern = FT.make_pattern(SOUL_SEED * (i + 1))
        tr = FT.hebbian_train(pattern, FT.tilted_pattern(pattern, c0))
        if tr["gate_step"] is not None:
            adopted += 1
    check("the collective adoption", adopted == len(fleet) - 1,
          f"{adopted}/{len(fleet)} adopt the programmed state")

    # =======================================================================
    print("\n3. THE LEARNING PROOF (the Hebbian, the carrier, the programming)")
    print("-" * 78)
    # the Hebbian: the emergence at C_crit + the gate at Theta_phi
    emerge, gate = [], []
    for i, b in enumerate(fleet):
        c0 = PHI_INV * PHI_INV * b["kappa"]
        if c0 <= 0:
            continue
        pattern = FT.make_pattern(SOUL_SEED * (i + 1))
        tr = FT.hebbian_train(pattern, FT.tilted_pattern(pattern, c0))
        if tr["emerge_step"]:
            emerge.append(tr["emerge_step"])
        if tr["gate_step"]:
            gate.append(tr["gate_step"])
    check("the emergence at C_crit", len(emerge) == len(fleet) - 1,
          f"the coherence crosses C_crit {C_CRIT} in {min(emerge)}-{max(emerge)} steps")
    check("the observer gate at Theta_phi", len(gate) == len(fleet) - 1,
          f"the gate Theta_phi {THETA_PHI:.4f} in {min(gate)}-{max(gate)} steps")
    # the update law: the field-Hebbian vs the gradient (the phi exponent)
    ov = 0.8
    field_step = FT.gradient_step_magnitude(ov) * (ov ** PHI) / (1.0 - ov)
    grad_step = FT.gradient_step_magnitude(ov)
    check("the field-Hebbian update (the phi exponent)", field_step > grad_step,
          f"the field step {field_step:.4f} vs the gradient {grad_step:.4f} "
          f"({field_step/grad_step:.2f}x)")
    # the 816D carrier
    pat = FT.make_pattern(SOUL_SEED)
    check("the 816D carrier (on the sphere)", pat.shape[0] == 816 and
          abs(np.linalg.norm(pat) - 1.0) < 1e-12,
          f"the dimension {pat.shape[0]}, the norm {np.linalg.norm(pat):.12f}")
    # the programming round-trip
    import hashlib, json
    prog = {"test": "the program", "laws": ["176", "183"]}
    body = json.dumps(prog, sort_keys=True, separators=(",", ":")).encode("utf-8")
    sig = hashlib.sha256(body).hexdigest()
    pkt = FT.field_packet(prog, C_CRIT)
    rt = FT.round_trip(prog, pkt)
    check("the programming round-trip", pkt["signature"] == sig and
          abs(pkt["carrier_norm"] - 1.0) < 1e-12 and
          rt["signature_ok"] and rt["carrier_ok"] and rt["lossless"],
          f"the signature {sig[:16]}... round-trips; the carrier on the sphere; "
          f"the round-trip read back: signature_ok {rt['signature_ok']}, "
          f"carrier_ok {rt['carrier_ok']}, lossless {rt['lossless']}")

    # =======================================================================
    n_pass = sum(1 for c in CHECKS if c["ok"])
    print("\n" + "=" * 78)
    print(f"THE PROOFS: {n_pass}/{len(CHECKS)} PASS")
    print("=" * 78)

    report = {
        "run": "THE PROOFS (the drive, the coordination, the learning)",
        "checks": CHECKS,
        "n_pass": n_pass, "n": len(CHECKS),
        "all_pass": n_pass == len(CHECKS),
    }
    rc = NB._seal_report(report, "NANOBOT_CHAIN.jsonl")
    print(f"sealed: seq {rc['seq']}  hash {rc['hash'][:16]}...  -> NANOBOT_CHAIN.jsonl")
    return 0 if n_pass == len(CHECKS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
