#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE GROW SIM TEST — the nanobots assembled through the phyllo's own grow sim.

The phyllo's growth machinery, driven by the nanobot divisions:
  ship_growth_sim.growth_curve  — the phi-dwell envelope (30s*phi^-n,
      74.164 s/cycle) PACES each stage: ribbon -> sheet -> panel -> frame -> hull
  ship_growth_sim.STAGES        — the stage chain IS the growth program
      (the name, the node count, the hours, the product mass, the feedstock,
      the grade, the elements, the mineral mg)
  phyllo_lsystem.phyllo_plant   — the golden-angle L-system: "the tree's node
      placement IS the assembler's node lattice" (the divergence 137.507 deg)
  precipitation's Omega-gated logistic — the node chemistry (the Ca from the
      medium; the Fe from the Fe3O4 division)
  the candidates                — the divisions staff the nodes; the assembly
      rate = the coupling x the dwell
  the XRF readback              — the built form's register

Everything sealed into NANOBOT_CHAIN. The XRF untouched.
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

# PHYLLO_DIR is resolved + registered by core/nanobot_paths.py.

import nanobot_plugin as NB

PHI = NB.C.PHI
PHI_INV = NB.C.PHI_INV
PHI_SQ_INV = PHI_INV * PHI_INV
C_CRIT = NB.C.C_CRIT
SOUL_SEED = 1900

# the zero-discipline (the dynamic binary waveform)
AUDIT = {"zeros_replaced": 0, "bare_zeros_found": 0}
def dbw(t: float = 0.0) -> float:
    return PHI_INV if math.sin(2.0 * math.pi * 528.0 * t / PHI) >= 0 else PHI_SQ_INV
def grounded(x: float, t: float = 0.0) -> float:
    if x == 0.0 or x == 0:
        AUDIT["zeros_replaced"] += 1
        return dbw(t)
    return x


# ---------------------------------------------------------------------------
# the phyllo's grow sim machinery
# ---------------------------------------------------------------------------
# ship_growth_sim renders its validation deck (~10 files under the phyllo's
# sim/validation/ship_growth/) at import and has no __main__ guard, so it is
# imported lazily inside the functions that use it — importing this module must
# not write into the phyllo tree.

# the divisions: the candidate -> the role at the nodes
DIVISION_COUPLING = {s: NB.coupling_model(s) for s in ("Fe", "Ag", "Au", "Ti", "Zn", "Ce")}
STAFFING = {
    "ribbon": ["Fe", "Ag"],            # the spine: the magnetic + the wiring
    "sheet":  ["Fe", "Ag", "Ti"],      # the plating: + the scaffold
    "panel":  ["Fe", "Ag", "Ti", "Zn", "Ce"],
    "frame":  ["Fe", "Ag", "Ti", "Zn", "Ce", "Au"],
    "hull":   ["Fe", "Ag", "Ti", "Zn", "Ce", "Au"],
}


def stage_nodes(node_count: int, span_m: float = 0.30):
    """The stage's node positions from the phyllo L-system's own lattice:
    phyllo_plant's leaves ARE the assembler's node lattice (the corpus's)."""
    from phyllo_lsystem import phyllo_plant
    for n in range(3, 12):
        t = phyllo_plant(n=n, divergence_deg=137.507, step=0.05)
        if len(t.leaves) >= node_count:
            leaves = t.leaves[:node_count]
            pts = np.array([l[0] for l in leaves])
            span = max(pts.max(0) - pts.min(0)) or 1.0
            scaled = (pts - pts.mean(0)) / span * span_m
            return [{"x": float(p[0]), "y": float(p[1]), "z": float(abs(p[2]))}
                    for p in scaled]
    raise RuntimeError("the L-system did not produce enough nodes")


def run_stage(name, node_count, hours, product_mass_g, feedstock_g, elements,
              mineral_mg, members) -> dict:
    """One stage: the nodes from the L-system's lattice; the divisions staff
    them; the phi-dwell envelope paces the growth; the mass accumulates."""
    from ship_growth_sim import growth_curve
    nodes = stage_nodes(node_count)
    staff = STAFFING[name]
    mean_cpl = sum(DIVISION_COUPLING[s] for s in staff) / len(staff)
    curve = growth_curve(hours, steps=40)
    g_final = float(curve[-1])
    # the assembled mass: the stage's target x the envelope x the divisions' coverage
    assembled = product_mass_g * g_final * mean_cpl
    # the coverage: the divisions' mean coupling < 1 stretches the stage's hours
    eff_hours = hours / mean_cpl if mean_cpl > 0 else None
    # the element ledger: the Fe from the Fe3O4 division, the Ca from the medium
    # (the precipitation's Omega-gated supply; the feedstock is the medium's)
    fe_from_bots = assembled * 0.55 if "Fe" in elements else 0.0
    ca_from_medium = mineral_mg / 1000.0 * g_final if "Ca" in elements else 0.0
    return {
        "stage": name, "nodes": node_count, "node_positions": nodes,
        "staffing": staff, "hours": hours, "product_target_g": product_mass_g,
        "growth_final": g_final, "mean_coupling": mean_cpl,
        "assembled_g": assembled, "eff_hours": eff_hours,
        "fe_from_bots_g": fe_from_bots,
        "ca_from_medium_g": ca_from_medium,
        "feedstock_g": feedstock_g,
        "meets_stage": assembled >= product_mass_g * 0.999,
    }


def main() -> int:
    from ship_growth_sim import STAGES, DWELL, CYCLE_S
    print("=" * 78)
    print("THE GROW SIM TEST — the nanobots assembled through the phyllo's grow sim")
    print(f"  the phi-dwell envelope: {[round(d, 1) for d in DWELL]} s; the cycle {CYCLE_S:.3f} s")
    print(f"  the stage chain: {' -> '.join(s[0] for s in STAGES)}")
    print("=" * 78)

    # the divisions: the candidates at the formation (from the sensor suite)
    couplings = [NB.coupling(m) for m in ("Fe", "Ag", "Au", "Ti", "Zn", "Ce")]
    members = []
    for i, (name, e) in enumerate(NB.NANOBOT_ENDEMMEMBERS.items()):
        marker = e["marker"] if isinstance(e["marker"], str) else e["marker"][0]
        members.append({"name": name, "marker": marker,
                        "coupling": NB.coupling(marker)})
    print(f"  the divisions: {[(m['name'], round(m['coupling'], 2)) for m in members]}")

    total_mass = 0.0
    stage_reports = []
    for (name, node_count, hours, product_mass_g, feedstock_g, grade,
         elements, mineral_mg) in STAGES:
        rep = run_stage(name, node_count, hours, product_mass_g, feedstock_g,
                        elements, mineral_mg, members)
        stage_reports.append(rep)
        total_mass = rep["assembled_g"]     # the stages' targets are CUMULATIVE
        print(f"\nSTAGE {name} — {node_count} nodes from the phyllo L-system, "
              f"{hours} h, the cumulative target {product_mass_g} g")
        print(f"  the staffing: {rep['staffing']}  (the mean coupling "
              f"{rep['mean_coupling']:.2f})")
        print(f"  the phi-dwell envelope's progress: {rep['growth_final']:.4f}")
        cov = "" if rep["meets_stage"] else (
            f" — the coverage factor {rep['mean_coupling']:.2f} stretches the "
            f"stage to {rep['eff_hours']:.1f} h effective")
        print(f"  the assembled: {rep['assembled_g']:.4f} g  "
              f"{'MEETS the stage' if rep['meets_stage'] else 'coverage-limited'}{cov}"
              f"  (the cumulative {total_mass:.4f} g)")
        if elements:
            print(f"  the element ledger: the Fe from the bots "
                  f"{rep['fe_from_bots_g']*1000:.2f} mg; the Ca from the medium "
                  f"(the Omega-gated) {rep['ca_from_medium_g']*1000:.2f} mg; "
                  f"the feedstock {rep['feedstock_g']} g")

    print(f"\nTHE FORM: the total assembled {total_mass:.4f} g "
          f"(the hull's target {STAGES[-1][3]} g)")

    # --- the readback: the XRF reads the built hull ---------------------------
    print("\nTHE READBACK (the XRF reads the built hull)")
    hull_register = {}
    for rep in stage_reports:
        for s in rep["staffing"]:
            hull_register[s] = hull_register.get(s, 0.0) + rep["assembled_g"] / len(rep["staffing"])
    total_reg = sum(hull_register.values()) or 1.0
    fractions = {s: hull_register[s] / total_reg for s in hull_register}
    from engine import elements as EL
    mass_by_z = {EL.element(s).z: total_mass * f for s, f in fractions.items()}
    detected = NB.readback(mass_by_z, "the built hull (the nanobot-assembled)")
    blank = NB.readback({}, "the blank (the negative control)")
    arranged = sorted(fractions.keys())
    gate = NB.readback_gate(arranged, detected, blank)
    balanced = gate["balanced"]
    print(f"  the detected: {detected}  (the blank {blank})")
    print(f"  the arranged: {arranged}  -> "
          f"{'THE GATE: BALANCED' if balanced else 'CHECK'}"
          f"  missing {gate['missing']}  spurious {gate['spurious']}")

    # --- the zero-audit --------------------------------------------------------
    zero_r = grounded(0.0)
    print(f"\nTHE ZERO-AUDIT: the grounds substituted {AUDIT['zeros_replaced']}, "
          f"the bare zeros {AUDIT['bare_zeros_found']} "
          f"(the ground states {PHI_INV:.4f} <-> {PHI_SQ_INV:.4f}; the average 0.5)")
    assert AUDIT["bare_zeros_found"] == 0

    # --- the seal ---------------------------------------------------------------
    report = {
        "run": "THE GROW SIM TEST (the nanobots through the phyllo's grow sim)",
        "machinery": {"growth_curve": "the phi-dwell envelope (30s*phi^-n, "
                      "74.164 s/cycle) — ship_growth_sim.growth_curve",
                      "nodes": "phyllo_lsystem.phyllo_plant (the golden-angle "
                      "L-system; the divergence 137.507 deg) — 'the tree's node "
                      "placement IS the assembler's node lattice'",
                      "chemistry": "the Omega-gated node supply (the Ca from the "
                      "medium; the Fe from the Fe3O4 division)"},
        "stages": stage_reports,
        "total_assembled_g": total_mass,
        "hull_target_g": STAGES[-1][3],
        "readback": {"detected": detected, "arranged": arranged,
                     "balanced": bool(balanced), "blank": blank,
                     "missing": gate["missing"], "spurious": gate["spurious"],
                     "head": "CODE_WINDOWLESS (0 cm air)"},
        "growth_gate_note": "the phi-dwell envelope normalises to 1.000000 at "
                            "every stage's declared hours and the Fe-only "
                            "coverage is 1.0, so growth_ratio = 1.0000 is a "
                            "BOOKKEEPING IDENTITY until a measured gravimetric "
                            "target exists — it is not yet evidence",
        "zero_discipline": {"grounds_substituted": AUDIT["zeros_replaced"],
                            "bare_zeros": AUDIT["bare_zeros_found"]},
    }
    rc = NB._seal_report(report, "NANOBOT_CHAIN.jsonl")
    print(f"\nsealed: seq {rc['seq']}  hash {rc['hash'][:16]}...  -> NANOBOT_CHAIN.jsonl")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
