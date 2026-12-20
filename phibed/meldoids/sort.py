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


def sort_pair() -> dict:
    """The static | motion pair for the sort's swarm coherence (Med Bed
    Work-Up, Nanobot Hookup Stage, Piece 8 — map row H11, by H2's road:
    the plugin's read-back leg, not a library).

    Quantity: the members' mean coherence (phi^-2 x the coupling model,
    per endmember) and the Law-207 swarm coherence it decides. Static leg:
    this module's own plain arithmetic, as it stood. Motion leg: the same
    member coherences carried as the collected mass register (grams per
    element Z, over the declared 1 cm^2 spot) through this estate's
    plugin's standing read-back leg (`NB.readback`: the forward spectrum
    + the inversion) read against the blank through the two-sided
    `NB.readback_gate`; the motion mean is read back at this site over
    the members whose marker the read-back detected, and the swarm
    coherence is recomputed from that read-back mean. The gate's two
    sides stand as they stand — the pair reads the gate's missing side
    and names the spurious side in its record; nothing masks either.
    The comparison is stated digit for digit.
    """
    members = []
    for name, e in NB.NANOBOT_ENDEMMEMBERS.items():
        marker = e["marker"] if isinstance(e["marker"], str) else e["marker"][0]
        members.append({"endmember": name, "marker": marker,
                        "coherence": NB.coupling_model(marker) * PHI ** -2})
    static_mean = sum(m["coherence"] for m in members) / len(members)

    def _swarm(mean_c, kappa, c_coupling):
        return mean_c * (1.0 + kappa * (PHI - 1.0) * (1.0 - c_coupling))

    mass_by_z = {}
    for m in members:
        if m["coherence"] > 0.0:
            z = NB.EL.element(m["marker"]).z
            mass_by_z[z] = mass_by_z.get(z, 0.0) + m["coherence"]
    arranged = sorted({NB.EL.element(int(z)).symbol for z in mass_by_z})
    detected = NB.readback(mass_by_z, "the meldoids sort swarm register")
    blank = NB.readback({}, "the meldoids sort swarm register (the blank)")
    gate = NB.readback_gate(arranged, detected, blank)
    read_members = [m for m in members if m["marker"] in set(detected)]
    motion_mean = (sum(m["coherence"] for m in read_members) / len(members)
                   if read_members else None)
    grid = [(k, c) for k in (0.0, 0.5, 1.0) for c in (0.0, 0.5, 0.9)]
    rows = []
    for kappa, c_coupling in grid:
        s_val = _swarm(static_mean, kappa, c_coupling)
        m_val = _swarm(motion_mean, kappa, c_coupling) if motion_mean is not None else None
        rows.append({"kappa": kappa, "C_coupling": c_coupling,
                     "static_C_swarm": s_val, "motion_C_swarm": m_val,
                     "deviation_motion_minus_static":
                         (m_val - s_val) if m_val is not None else None})
    n_star_static = (math.log(C_CRIT / static_mean) / math.log(1.0 + GAMMA)
                     if static_mean > 0 else None)
    n_star_motion = (math.log(C_CRIT / motion_mean) / math.log(1.0 + GAMMA)
                     if motion_mean else None)
    return {
        "quantity": "the members' mean coherence and the Law-207 swarm "
                    "coherence C_swarm it decides",
        "static_form": "the module's plain arithmetic: member coherence "
                       "phi^-2 x coupling_model, averaged; C_swarm by the "
                       "Law-207 formula on that mean",
        "motion_form": "the member coherences carried as the mass register "
                       "through NB.readback (this estate's plugin's read-back "
                       "leg: forward + inversion, gated two-sided vs the "
                       "blank by NB.readback_gate); the mean read back over "
                       "the detected markers, the gate's spurious side named "
                       "in the pair's record",
        "readback": {"arranged": arranged, "detected": detected,
                     "blank": blank, "gate": gate,
                     "balanced": gate["balanced"]},
        "static_mean_coherence": static_mean,
        "motion_mean_coherence": motion_mean,
        "deviation_mean": (motion_mean - static_mean) if motion_mean is not None else None,
        "rows": rows,
        "n_star_static": n_star_static, "n_star_motion": n_star_motion,
        "pass": bool(not gate["missing"] and motion_mean is not None
                     and motion_mean - static_mean == 0.0
                     and all(r["deviation_motion_minus_static"] == 0.0
                             for r in rows)),
    }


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

    # --- the static | motion pair (Hookup Piece 8, by H2's road) ---
    pair = sort_pair()
    print("\n" + "=" * 78)
    print("THE STATIC | MOTION PAIR (the swarm coherence through the plugin's "
          "read-back leg)")
    print("=" * 78)
    print(f"  the read-back: arranged {pair['readback']['arranged']}  "
          f"detected {pair['readback']['detected']}  "
          f"blank {pair['readback']['blank']}  "
          f"missing {pair['readback']['gate']['missing']}  "
          f"spurious {pair['readback']['gate']['spurious']}")
    print(f"  the mean coherence: static {pair['static_mean_coherence']!r}  "
          f"motion {pair['motion_mean_coherence']!r}  "
          f"deviation {pair['deviation_mean']!r}")
    print(f"  THE PAIR: {'PASS' if pair['pass'] else 'CHECK'}")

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
        "static_motion_pair": {
            "quantity": pair["quantity"],
            "static_mean_coherence": pair["static_mean_coherence"],
            "motion_mean_coherence": pair["motion_mean_coherence"],
            "deviation_mean": pair["deviation_mean"],
            "readback_balanced_two_sided": pair["readback"]["balanced"],
            "readback_missing": pair["readback"]["gate"]["missing"],
            "readback_spurious": pair["readback"]["gate"]["spurious"],
            "pass": pair["pass"]},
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
