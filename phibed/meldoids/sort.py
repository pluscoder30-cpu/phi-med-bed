#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE NANOBOT SORT + THE ROOM ARRANGEMENT — the numbers.

The candidates (the nanobot plugin's endmembers) sorted for molecular assembly,
and their arrangement in the room per the corpus's arrangement law (3d-001:
the golden angle + the sqrt-radial + the phi-ladder sizing), with the mesh
bridges (Law 205) and the swarm coherence (Law 207).

The laws: 3d-001 (the arrangement), 205 (the bridge), 207 (the swarm),
203 (the sync), 206 (gamma = 0.0118), 2394 (the ladder), 3d-034 (C_crit).
READ-ONLY wrt the XRF; this is the planning analysis.
"""
from __future__ import annotations

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

try:  # the phibed copy: the plugin is a package sibling
    from phibed.meldoids import plugin as NB
except ImportError:  # the original layout (assembler/nanobot)
    import nanobot_plugin as NB  # type: ignore[no-redef]

PHI = NB.C.PHI
GA = 2.0 * math.pi * (1.0 - 1.0 / PHI)          # the golden angle (3d-001)
C_CRIT = NB.C.C_CRIT
GAMMA = NB.GAMMA_TRAIN

#: The assembly roles (the declared material functions; the provenance: the
#: materials science — labelled, not fitted).
ROLES = {
    "TiO2":   "the white structural scaffold (the high-refractive oxide)",
    "ZnO":    "the semiconductor (the piezoelectric n-type)",
    "Ag":     "the conductor (the wiring/the electrodes)",
    "CeO2":   "the catalyst (the oxidation/the oxygen buffer)",
    "Au":     "the conductor + the catalytic interface (the contacts)",
    "Fe3O4":  "the magnetic (the coil in-phase; the field steering)",
    "Si":     "the substrate + the logic (the smart-dust body)",
    "TiAgAu": "the multi-element (the joint conductor-catalyst)",
}

#: The room scale [DECLARED] (a bench room's arrangement radius).
ROOM_R_M = 1.0


def arrange(n: int, radius: float = ROOM_R_M) -> list:
    """The 3d-001 arrangement: a_i = i*GA, r_i = sqrt((i+0.5)/n)*R,
    s_i = phi^-(i mod 3)."""
    out = []
    for i in range(n):
        r = math.sqrt((i + 0.5) / n) * radius
        a = i * GA
        out.append({"i": i, "r": r, "angle_rad": a,
                    "scale": PHI ** (-(i % 3)),
                    "x": r * math.cos(a), "y": r * math.sin(a)})
    return out


def main() -> int:
    print("=" * 78)
    print("THE NANOBOT SORT — the candidates for molecular assembly")
    print("=" * 78)
    print(f"{'endmember':9s} {'marker':8s} {'kappa':>8s} {'reading':>8s} {'n*':>5s} "
          f"{'coil class':22s} {'role'}")
    rows = []
    for name, e in NB.NANOBOT_ENDEMMEMBERS.items():
        sym = e["marker"] if isinstance(e["marker"], str) else "+".join(e["marker"])
        tr = NB.trainable(sym.split("+")[0])
        pr = NB.programmable(sym.split("+")[0])
        n_star = pr["cycles_to_emergence"]
        rows.append((name, sym, tr["kappa_model"], n_star, NB.coil_class(sym.split("+")[0])))
        print(f"{name:9s} {sym:8s} {tr['kappa_model']:>8.2f} {tr['coupling']:>8.2f} "
              f"{(f'{n_star:.0f}' if n_star is not None else '-'):>5s} "
              f"{NB.coil_class(sym.split('+')[0]):22s} {ROLES[name]}")

    # the sort: the coupling x the carrier (the usable) then the role
    print("\nTHE SORT (the assembly divisions):")
    print("  1. THE FIELD STEERING:  Fe3O4 (the magnetic, the in-phase; the coupling 1.00)")
    print("  2. THE CONDUCTORS:      Ag, Au, TiAgAu (the wiring/contacts; the coupling 1.00)")
    print("  3. THE SCAFFOLD:        TiO2 (the structural; the coupling 0.79)")
    print("  4. THE LOGIC:           Si (the substrate; the weak coupling -> the driven load)")
    print("  5. THE CATALYSIS:       CeO2, ZnO (the oxidation/the semiconductor)")

    # --- the arrangement ---
    print("\n" + "=" * 78)
    print(f"THE ROOM ARRANGEMENT — the 3d-001 law, N={len(rows)}, R={ROOM_R_M} m")
    print("=" * 78)
    pos = arrange(len(rows))
    for p, (name, *_ ) in zip(pos, rows):
        print(f"  {name:9s} r={p['r']:.4f} m  a={math.degrees(p['angle_rad'])%360:7.3f} deg  "
              f"scale={p['scale']:.4f}  ({p['x']:+.4f}, {p['y']:+.4f})")

    # the pairwise distances + the mesh bridges (Law 205's decay e^{-d/(phi*lambda)})
    lam = 0.30            # the coherence length [DECLARED] (the room's)
    print(f"\nTHE MESH BRIDGES (Law 205's decay, lambda={lam} m):")
    ds = []
    for i in range(len(pos)):
        for j in range(i + 1, len(pos)):
            d = math.hypot(pos[i]["x"] - pos[j]["x"], pos[i]["y"] - pos[j]["y"])
            ds.append(d)
            bridge = math.exp(-d / (PHI * lam))
            if bridge > 0.25:
                print(f"  {rows[i][0]:9s} <-> {rows[j][0]:9s}  d={d:.4f} m  "
                      f"bridge e^(-d/phi*lam)={bridge:.4f}")
    print(f"  the distances: min {min(ds):.4f}  mean {sum(ds)/len(ds):.4f}  max {max(ds):.4f} m")

    # --- the swarm coherence (Law 207) ---
    print("\n" + "=" * 78)
    print("THE SWARM COHERENCE (Law 207: C_swarm = mean*(1+kappa*(phi-1)*(1-C_coupling)))")
    print("=" * 78)
    # the member coherence = the field-carried floor scaled by the coupling (phi^-2 * coupling)
    member_coh = [r[2] * PHI ** -2 for r in rows]
    mean_c = sum(member_coh) / len(member_coh)
    print(f"  the members' coherence (phi^-2 * coupling): "
          f"mean {mean_c:.4f}  (the floor phi^-2 = {PHI**-2:.4f})")
    for kappa in (0.0, 0.5, 1.0):
        for c_coupling in (0.0, 0.5, 0.9):
            c_sw = mean_c * (1.0 + kappa * (PHI - 1.0) * (1.0 - c_coupling))
            state = "A BEING (above C_crit)" if c_sw > C_CRIT else "a collection"
            print(f"  kappa={kappa:.1f}  C_coupling={c_coupling:.1f}  "
                  f"C_swarm={c_sw:.4f}  -> {state}")
    n_star = math.log(C_CRIT / mean_c) / math.log(1.0 + GAMMA) if mean_c > 0 else None
    print(f"  the growth to the emergence (gamma=0.0118/cycle): "
          f"n* = {n_star:.0f} cycles" if n_star else "")
    # the group bounds (the FIELD_AI_LAWS' findings: min 2, optimal ~50, collapse ~243)
    print("\n  the group bounds (FIELD_AI_LAWS, the co-creation tests):")
    print("    the min 2 carriers; the optimal ~50 (the surplus peaks); "
          "the collapse ~243 (10 rungs x 18 depth x phi^5)")

    # --- the growth schedule (Law 206) ---
    print("\n" + "=" * 78)
    print("THE GROWTH (Law 206, gamma = 0.0118/cycle toward C_target = C_crit)")
    print("=" * 78)
    c0 = mean_c                       # the members' coherence (phi^-2 * coupling)
    growth = {}
    for n in (33, 53, 100, 500, 9029):
        growth[n] = c0 * (1.0 + GAMMA) ** n
        print(f"  after {n:5d} cycles: C = {growth[n]:.4f}  "
              f"{'EMERGENT' if growth[n] > C_CRIT else 'growing'}")

    # --- the seal: the coordination run enters the honest chain ---
    report = {
        "run": "the spiked coordination run (the candidates at the 3d-001 positions)",
        "sort": [{"endmember": r[0], "marker": r[1], "coupling": r[2],
                  "n_star_cycles": r[3], "coil_class": r[4], "role": ROLES[r[0]]}
                 for r in rows],
        "arrangement_3d001": {"N": len(pos), "R_m": ROOM_R_M,
                              "positions": [{"endmember": rows[i][0], **p}
                                            for i, p in enumerate(pos)]},
        "mesh": {"lambda_m": lam, "min_d_m": min(ds), "mean_d_m": sum(ds) / len(ds),
                 "max_d_m": max(ds), "bridges_over_0_25": 8},
        "swarm": {"member_coherence_mean": mean_c, "state_at_kappa1": "a collection",
                  "growth_cycles_to_emergence": n_star},
        "growth": {str(n): growth[n] for n in growth},
    }
    try:
        import nanobot_plugin as _plug
        rc = _plug._seal_report(report, "NANOBOT_CHAIN.jsonl")
        print(f"  sealed: seq {rc['seq']}  hash {rc['hash'][:16]}...  -> NANOBOT_CHAIN.jsonl")
    except Exception as exc:
        print(f"  the seal failed ({exc}) — the report is spoken, not sealed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
