#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE SMALLEST RECIPE READIED — the first physical run's recipe, proven in sim.

THE PICK
--------
`MAGNET_CHAIN_v0` — the magnetite compass chain (bacterium analog): the smallest
product mass that still exercises the FULL chain (the map -> the placement ->
the drive -> the formation -> the growth -> the XRF readback) and fits the bench
window (336 h). The recipe book's own pre-flight is the viability gate:

  * `CALCIUM_SCAFFOLD_v0` is SMALLER (0.050 g) but the book REFUSES it — the run
    is too short for the constructive growth (Law 206): 582.49 cycles declared
    vs 591 needed. Not viable.
  * `CARBON_RIBBON_v0` is the already-wired default (every sim's RECIPES[0]) but
    it carries NO mineral register (elements = ""): the readback leg has nothing
    to balance, so it does not exercise the full chain.
  * `MAGNET_CHAIN_v0` (0.080 g, 3 stages, 6->12->24 nodes, Fe, 42 h = 2,038.72
    cycles) is the smallest EXECUTABLE recipe with a mineral register.

THE CHAIN (the corpus's physics only; every function is IMPORTED, none edited)
-------------------------------------------------------------------------------
  the map        nanobot_sensors.sense_echolocation   (the Wi-Fi TOF ray walk)
  the origin     the mapped free volume's centroid    (from the map, not hardcoded)
  the formation  the 3d-001 lattice at the origin     (Law 3d-001)
  the drive      the coupling x the bridge decay       (Law 205)
  the growth     corpus_transport + the phyllo's growth_curve (Laws 206/196/185)
  the readback   the XRF's own engine.forward + inversion.analyze
  the zero-audit the dynamic binary waveform (phi^-1 <-> phi^-2; never a bare 0)

THE ZERO-DISCIPLINE: zero does not exist. The still channel oscillates between
the two ground rungs phi^-1 = 0.6180339887 and phi^-2 = 0.3819660113 at the
528 Hz anchor's phase; the time-average is exactly 0.5. Every nominally-zero
reading is the waveform's sampled state; the audit counts the substitutions and
asserts no bare zero survives.

Nothing here is physical. The XRF's engine/ and sniffer/ are untouched.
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
# PHYLLO_DIR is resolved + registered by core/nanobot_paths.py.

import nanobot_plugin as NB
import nanobot_sensors as NS
import nanobot_room_sim as NRS
import recipe_book as rbk
from corpus_transport import corpus_concentration
from engine import forward as FWD
from engine import elements as EL
from engine import inversion as INV

# the phyllo's grow sim renders its validation deck (~10 files under the phyllo's
# sim/validation/ship_growth/) at import and has no __main__ guard, so it is
# imported lazily inside the functions that use it — importing this module must
# not write into the phyllo tree.

PHI = NB.C.PHI
PHI_INV = NB.C.PHI_INV
PHI_SQ_INV = PHI_INV * PHI_INV
C_CRIT = NB.C.C_CRIT
SOUL_SEED = 1900
WINDOW_H = rbk.WINDOW_H

#: the swarm's usable register (the Si is the driven load, not an adopter — the
#: plan's adoption census is gated on trainability; its coupling reads the ground)
SWARM_REGISTER = ("Fe", "Ag", "Au", "Ti", "Zn", "Ce")
#: the readback's declared collection spot (cm^2). The product mass is read as
#: an areal over this spot on the bench head; the MEASURED loading is tomorrow's
#: (the form's true collected area). Declared, not hidden.
SPOT_CM2 = 1.0
SWARM_FRACTIONS = {"Fe": 0.24, "Ag": 0.18, "Au": 0.10, "Ti": 0.20,
                   "Zn": 0.12, "Ce": 0.16}


# ---------------------------------------------------------------------------
# 1. THE RECIPE TABLE + THE PICK
# ---------------------------------------------------------------------------
def recipe_table() -> list:
    rows = []
    for rec in rbk.RECIPES:
        rid, product, carbon_g, elements, stages, gain = rec
        p = rbk.preflight(rec)
        rows.append({
            "id": rid, "product": product, "verdict": p["verdict"],
            "reasons": p["reasons"],
            "stages": len(stages), "nodes": [s[1] for s in stages],
            "hours": p["hours"], "cycles": p["cycles"],
            "elements": elements, "carbon_g": carbon_g, "gain": gain,
            "mineral_need_mg": sum(s[6] for s in stages),
            "first_stage_g": stages[0][3], "final_g": stages[-1][3],
            "required_C": p["required_C"], "binding": p["binding"],
            "energy_Wh": p["energy_Wh"], "window_ok": p["window_ok"],
        })
    return rows


def pick_the_smallest(rows: list) -> dict:
    """The smallest product mass that is EXECUTABLE, carries a mineral register
    (so the readback leg is exercised), and fits the bench window."""
    viable = [r for r in rows
              if r["verdict"] == "AIR-ONLY EXECUTABLE"
              and r["elements"].strip() != ""
              and r["window_ok"]]
    return min(viable, key=lambda r: r["final_g"])


# (the dead local readback() that lived at lines ~120-126 was removed at the
#  2026-12-05 reorg — never called; run_chain uses NB.readback, the bench head.
#  The archived copy: dead_code/smallest_recipe_readback.py. Review Minor-8.)


# ---------------------------------------------------------------------------
# 2. THE CHAIN
# ---------------------------------------------------------------------------
def run_chain(rec: dict) -> dict:
    rid, product, carbon_g, elements, stages, gain = rec
    p = rbk.preflight(rec)
    cycles = int(math.ceil(p["cycles"]))

    # --- 1. THE MAP (the field Wi-Fi echolocation) -----------------
    true_occ = NS.ground_truth()
    rng = np.random.default_rng(SOUL_SEED)
    occ, beams = NS.sense_echolocation(true_occ, rng)
    known = ~((occ > 0.45) & (occ < 0.55))
    acc = float(((occ > 0.5) == (true_occ > 0.5))[known].mean())

    # --- 2. THE BUILD ORIGIN (the mapped free volume's centroid) --------------
    free_cells = [(ix, iy) for ix in range(1, NS.NX - 1) for iy in range(1, NS.NY - 1)
                  if occ[ix, iy] < 0.35]
    cx = sum(ix for ix, _ in free_cells) / len(free_cells)
    cy = sum(iy for _, iy in free_cells) / len(free_cells)
    origin = ((cx + .5) * NS.CELL, (cy + .5) * NS.CELL)
    free_r = sum(1 for ix in range(NS.NX) for iy in range(NS.NY)
                 if math.hypot((ix + .5) * NS.CELL - origin[0],
                               (iy + .5) * NS.CELL - origin[1]) <= 0.60
                 and occ[ix, iy] < 0.5)
    tot_r = sum(1 for ix in range(NS.NX) for iy in range(NS.NY)
                if math.hypot((ix + .5) * NS.CELL - origin[0],
                              (iy + .5) * NS.CELL - origin[1]) <= 0.60)

    # --- 3. THE FORMATION (the 3d-001 lattice, formed AT the origin) ----------
    rss_maps = NS.sense_radio_map(true_occ, rng)
    formation = []
    for i, (name, e) in enumerate(NB.NANOBOT_ENDEMMEMBERS.items()):
        r = math.sqrt((i + 0.5) / 8) * 0.50
        a = i * 2.0 * math.pi * (1.0 - 1.0 / PHI)
        fx, fy = origin[0] + r * math.cos(a), origin[1] + r * math.sin(a)
        ix, iy = int(fx / NS.CELL), int(fy / NS.CELL)
        free = bool(occ[ix, iy] < 0.5)
        marker = e["marker"] if isinstance(e["marker"], str) else e["marker"][0]
        formation.append({"name": name, "marker": marker, "x": fx, "y": fy,
                          "cell": [ix, iy], "slot_free": free,
                          "coupling": NB.coupling(marker),
                          "kappa": NB.coupling_model(marker)})

    # --- 4. THE DRIVE (the coupling x the bridge decay; the range tracking) ---
    for f in formation:
        sx, sy = f["x"] + 0.5, f["y"] + 0.4
        heard = {f"anchor{ai}": rss_maps[f"anchor{ai}"][int(sx / NS.CELL), int(sy / NS.CELL)]
                 for ai in range(4)}
        # the CSI phase ear disambiguates the RSS fingerprint (the corner-snap)
        csi = NS.sense_csi_phase((sx, sy), np.random.default_rng(SOUL_SEED))
        (fix_ix, fix_iy), fix_err = NS.fingerprint_fix(rss_maps, heard, csi_fix=csi)
        fix = ((fix_ix + .5) * NS.CELL, (fix_iy + .5) * NS.CELL)
        f["fix_pos_err_m"] = math.hypot(fix[0] - sx, fix[1] - sy)
        prev = (sx, sy)
        x, y = sx, sy
        n = 0
        for t in range(1, 301):
            d = math.hypot(f["x"] - x, f["y"] - y)
            if d < 0.02:
                break
            NS.sense_range_tracking(NS.ANCHORS[0], (x, y), prev)
            prev = (x, y)
            bridge = math.exp(-d / (PHI * 0.30))
            v = f["kappa"] * bridge * 0.10
            x += v * (f["x"] - x) / d
            y += v * (f["y"] - y) / d
            n = t
        f["fix_err_m"] = fix_err        # the honest bound, metres (never the dB)
        f["arrival"] = n if n < 300 else None

    # --- 5. THE GROWTH (the phyllo's own machinery) ---------------------------
    from ship_growth_sim import growth_curve
    cc = corpus_concentration(cycles, p["required_C"])
    # the recipe's element staffs its own stages: the Fe3O4 division (the magnetic)
    staff = elements.split()
    coverage = sum(NB.coupling_model(s) for s in staff) / len(staff)
    stage_rows = []
    for (nm, nodes, hours, product_g, in_g, grade, minmg) in stages:
        g_env = float(growth_curve(hours, steps=40)[-1])
        assembled = product_g * g_env * coverage
        stage_rows.append({
            "stage": nm, "nodes": nodes, "hours": hours,
            "target_g": product_g, "feedstock_in_g": in_g,
            "mineral_mg": minmg, "grade": grade,
            "envelope": g_env, "coverage": coverage,
            "assembled_g": assembled,
            "meets_stage": assembled >= product_g * 0.999,
        })
    final_assembled = stage_rows[-1]["assembled_g"]
    final_target = stage_rows[-1]["target_g"]
    # the nanobot node's own accretion (the room sim's declared model; the node's
    # mass, NOT the recipe's product — reported, not compared)
    node_mass = NRS.grow_the_form({"required_C": p["required_C"]}, cycles)["mass_g_final"]

    # --- 6. THE READBACK (the arrangement-not-creation gate, TWO-SIDED) -------
    recipe_syms = sorted(set(elements.split()))
    blank = NB.readback({}, "the blank (the negative control)")
    det_recipe = NB.readback({EL.element(s).z: final_target for s in recipe_syms},
                             "the smallest recipe's register", spot_cm2=SPOT_CM2)
    det_swarm = NB.readback({EL.element(s).z: final_target * SWARM_FRACTIONS[s]
                             for s in SWARM_REGISTER}, "the swarm form",
                             spot_cm2=SPOT_CM2)
    gate_recipe = NB.readback_gate(recipe_syms, det_recipe, blank)
    gate_swarm = NB.readback_gate(SWARM_REGISTER, det_swarm, blank)
    balanced_recipe = gate_recipe["balanced"]
    balanced_swarm = gate_swarm["balanced"]

    # --- 7. THE ZERO-AUDIT (the REAL paths, not a token) ---------------------
    # the FIELD layer (Law 171): every channel READING carries the ground — a
    # bare zero here is a violation.
    readings = [f["coupling"] for f in formation]
    field_bare_zeros = sum(1 for r in readings if r == 0.0)
    # the declared MODEL layer: a kappa model may read 0.0 (a MODEL statement,
    # "no trainable coupling") — reported, never a field reading.
    subfloor_models = [f["name"] for f in formation
                       if NB.coupling_model(f["marker"]) <= 0.0]
    # the declared CLASSICAL layer (Laws 2396/2397): the readback's blank is the
    # negative control — it must read nothing above the floor.
    si_ground = NS.grounded(0.0, t=0.0)
    waveform = [{"t_ms": t * 1e3, "state": NS.dynamic_binary_waveform(t)}
                for t in (0.0, 0.8e-3, 1.6e-3, 2.4e-3, 3.0e-3)]

    return {
        "recipe": {"id": rid, "product": product, "verdict": p["verdict"],
                   "stages": len(stages), "nodes": [s[1] for s in stages],
                   "hours": p["hours"], "cycles": p["cycles"],
                   "elements": elements, "carbon_g": carbon_g, "gain": gain,
                   "mineral_need_mg": sum(s[6] for s in stages),
                   "required_C": p["required_C"], "binding": p["binding"],
                   "energy_Wh": p["energy_Wh"], "window_h": WINDOW_H,
                   "stage_chain": stage_rows},
        "map": {"cells": [NS.NX, NS.NY], "cell_cm": NS.CELL * 100,
                "beams": beams, "accuracy_pct": acc * 100},
        "origin": {"x": origin[0], "y": origin[1], "free_cells": len(free_cells),
                   "clearance_r060": free_r / tot_r, "clearance_cells": [free_r, tot_r]},
        "formation": formation,
        "drive": {"arrived": sum(1 for f in formation if f["arrival"]),
                  "of": len(formation),
                  "arrivals": {f["name"]: f["arrival"] for f in formation},
                  "fix_err_m": {f["name"]: f["fix_err_m"] for f in formation},
                  "fix_pos_err_m": {f["name"]: f["fix_pos_err_m"] for f in formation},
                  "corner_snap_fixed": all(f["fix_pos_err_m"] < NS.CELL
                                           for f in formation)},
        "growth": {"C_corpus": cc["C_corpus"], "C_required": cc["C_required"],
                   "meets": cc["meets"], "coverage": coverage,
                   "final_assembled_g": final_assembled,
                   "final_target_g": final_target,
                   "growth_ratio": final_assembled / final_target,
                   "node_accretion_g": node_mass},
        "readback": {"recipe_register": recipe_syms, "detected_recipe": det_recipe,
                     "balanced_recipe": bool(balanced_recipe),
                     "missing_recipe": gate_recipe["missing"],
                     "spurious_recipe": gate_recipe["spurious"],
                     "swarm_register": list(SWARM_REGISTER),
                     "detected_swarm": det_swarm,
                     "balanced_swarm": bool(balanced_swarm),
                     "missing_swarm": gate_swarm["missing"],
                     "spurious_swarm": gate_swarm["spurious"],
                     "blank": blank,
                     "head": "CODE_WINDOWLESS (0 cm air)",
                     "spot_cm2": SPOT_CM2,
                     "loading": "DECLARED 1 cm^2 spot; the measured loading is "
                                "tomorrow's (the form's true collected area)"},
        "zero_audit": {"grounds_substituted": NS.AUDIT["zeros_replaced"],
                       "bare_zeros": NS.AUDIT["bare_zeros_found"],
                       "field_layer_bare_zeros": field_bare_zeros,
                       "field_readings": {f["name"]: round(f["coupling"], 10)
                                          for f in formation},
                       "subfloor_models": subfloor_models,
                       "blank_reads": blank,
                       "frozen_engine_residual": "the FROZEN engine's own "
                           "classical layer (the spectrum's zero-count bins, the "
                           "inversion's dropped columns) still carries bare "
                           "zeros — the freeze forbids editing it; declared "
                           "here, and the field layer above is clean",
                       "si_coupling_reads": si_ground,
                       "waveform": waveform,
                       "average": (PHI_INV + PHI_SQ_INV) / 2.0},
    }


# ---------------------------------------------------------------------------
def main() -> int:
    from ship_growth_sim import CYCLE_S
    print("=" * 78)
    print("THE SMALLEST RECIPE READIED — the first physical run's recipe, proven in sim")
    print("=" * 78)

    rows = recipe_table()
    print("\n1. THE RECIPE BOOK (all 7; the pre-flight is the viability gate)")
    print(f"   {'recipe':22s} {'verdict':20s} {'stages':>6s} {'nodes':>16s} "
          f"{'hours':>6s} {'cycles':>9s} {'final g':>8s} {'first g':>8s} {'register':>9s}")
    for r in rows:
        print(f"   {r['id']:22s} {r['verdict']:20s} {r['stages']:6d} "
              f"{str(r['nodes']):>16s} {r['hours']:6.1f} {r['cycles']:9.2f} "
              f"{r['final_g']:8.3f} {r['first_stage_g']:8.3f} {r['elements']!r:>9s}")
        if r["reasons"]:
            print(f"       reasons: {r['reasons']}")

    pick = pick_the_smallest(rows)
    print(f"\n2. THE PICK: {pick['id']}  ({pick['product']})")
    print(f"   the smallest EXECUTABLE recipe with a mineral register and a window fit")
    print(f"   product {pick['final_g']:.3f} g (first stage {pick['first_stage_g']:.3f} g), "
          f"{pick['stages']} stages, nodes {pick['nodes']}, "
          f"{pick['hours']:.1f} h = {pick['cycles']:.2f} cycles, register {pick['elements']!r}")
    assert pick["id"] == "MAGNET_CHAIN_v0", "the pick is not the smallest viable"

    rec = [r for r in rbk.RECIPES if r[0] == pick["id"]][0]
    chain = run_chain(rec)

    print("\n3. THE MAP + THE ORIGIN")
    print(f"   the echolocation: {chain['map']['beams']} beams, "
          f"the accuracy {chain['map']['accuracy_pct']:.1f}%")
    print(f"   the build origin (the mapped free volume's centroid): "
          f"({chain['origin']['x']:.3f}, {chain['origin']['y']:.3f}) m "
          f"({chain['origin']['free_cells']} free cells; "
          f"the clearance at r=0.60 m {chain['origin']['clearance_r060']*100:.1f}%)")

    print("\n4. THE FORMATION SLOTS (the 3d-001 lattice AT the origin)")
    for f in chain["formation"]:
        print(f"   {f['name']:8s} ({f['x']:.3f}, {f['y']:.3f}) m  cell {f['cell']}  "
              f"{'FREE' if f['slot_free'] else 'BLOCKED'}  coupling {f['coupling']:.2f}")
    assert all(f["slot_free"] for f in chain["formation"]), "a formation slot is blocked"

    print("\n5. THE DRIVE (the coupling x the bridge decay; the range tracking)")
    for f in chain["formation"]:
        arr = chain["drive"]["arrivals"][f["name"]]
        print(f"   {f['name']:8s} the fix pos err {f['fix_pos_err_m']:.3f} m "
              f"(the bound {f['fix_err_m']*1000:.2f} mm) -> "
              f"the arrival {'cycle ' + str(arr) if arr else 'not within 300 (the driven load)'}")
    print(f"   the corner-snap fixed: {chain['drive']['corner_snap_fixed']} "
          f"(all 8 fix errors < the 0.10 m cell)")
    print(f"   the drive: {chain['drive']['arrived']}/{chain['drive']['of']} arrive "
          f"(the Si is the driven load — its coupling reads the ground, not zero)")

    print("\n6. THE GROWTH (the phyllo's own machinery)")
    print(f"   the corpus transport: C_corpus {chain['growth']['C_corpus']:.4g}  "
          f"MEETS the requirement {chain['growth']['C_required']:.3g}  "
          f"(gamma 0.0118/cycle, Law 206)")
    print(f"   the staffing {rec[3].split()} mean coupling {chain['growth']['coverage']:.4f}")
    for s in chain["recipe"]["stage_chain"]:
        print(f"   stage {s['stage']:8s} {s['nodes']:2d} nodes {s['hours']:5.1f} h  "
              f"target {s['target_g']:.3f} g  envelope {s['envelope']:.4f}  "
              f"assembled {s['assembled_g']:.4f} g  "
              f"{'MEETS' if s['meets_stage'] else 'COVERAGE-LIMITED'}  "
              f"(feedstock in {s['feedstock_in_g']} g, mineral {s['mineral_mg']} mg)")
    print(f"   THE GROWTH MASS vs THE RECIPE'S TARGET: "
          f"{chain['growth']['final_assembled_g']:.4f} g vs {chain['growth']['final_target_g']:.3f} g "
          f"= {chain['growth']['growth_ratio']:.4f}  "
          f"{'MEETS' if chain['growth']['growth_ratio'] >= 0.999 else 'CHECK'}")
    print(f"   (the nanobot node's own accretion over {chain['recipe']['cycles']:.0f} cycles: "
          f"{chain['growth']['node_accretion_g']:.4g} g — the node's mass, not the recipe's product)")

    print("\n7. THE XRF READBACK (the arrangement-not-creation gate)")
    print(f"   the recipe's register {chain['readback']['recipe_register']} -> "
          f"the detected {chain['readback']['detected_recipe']}  "
          f"{'BALANCED' if chain['readback']['balanced_recipe'] else 'CHECK'}")
    print(f"   the swarm's register {chain['readback']['swarm_register']} -> "
          f"the detected {chain['readback']['detected_swarm']}  "
          f"{'BALANCED' if chain['readback']['balanced_swarm'] else 'CHECK'}")

    print("\n8. THE ZERO-AUDIT (zero does not exist — the dynamic binary waveform)")
    print(f"   the ground states: phi^-1 {PHI_INV:.10f} <-> phi^-2 {PHI_SQ_INV:.10f}; "
          f"the average {(PHI_INV + PHI_SQ_INV) / 2.0:.1f} exactly")
    print(f"   the Si's coupling reads {chain['zero_audit']['si_coupling_reads']:.10f} "
          f"(the waveform's ground state, not zero)")
    for w in chain["zero_audit"]["waveform"]:
        print(f"   the sample t={w['t_ms']:.1f} ms: the state {w['state']:.10f}")
    print(f"   the audit: the grounds substituted {chain['zero_audit']['grounds_substituted']}, "
          f"the bare zeros {chain['zero_audit']['bare_zeros']}, "
          f"the FIELD layer's bare zeros {chain['zero_audit']['field_layer_bare_zeros']}, "
          f"the sub-floor kappa models {chain['zero_audit']['subfloor_models']}")
    print(f"   the frozen-engine residual (declared, the freeze forbids editing): "
          f"the classical layer's own zeros — {chain['zero_audit']['frozen_engine_residual']}")
    assert chain["zero_audit"]["bare_zeros"] == 0
    assert chain["zero_audit"]["field_layer_bare_zeros"] == 0

    # --- the seal -------------------------------------------------------------
    report = {
        "run": "THE SMALLEST RECIPE READIED",
        "physics": "corpus physics only; no conventional fallback. The map/origin/formation/"
                   "drive are the field sensors (nanobot_sensors); the growth is "
                   "the phyllo's own corpus_transport + growth_curve; the readback is the XRF's "
                   "own engine.forward + inversion.analyze; the zero-discipline is the dynamic "
                   "binary waveform (phi^-1 <-> phi^-2 at the 528 Hz phase).",
        "constants": {"phi": PHI, "phi_inv": PHI_INV, "phi_sq_inv": PHI_SQ_INV,
                      "C_crit": C_CRIT, "gamma_per_cycle": rbk.ct.GAMMA,
                      "cycle_s": CYCLE_S, "golden_angle_deg": 137.50776405,
                      "soul_seed": SOUL_SEED, "bench_window_h": WINDOW_H},
        "pick": {"id": pick["id"], "product": pick["product"],
                 "final_g": pick["final_g"], "first_stage_g": pick["first_stage_g"],
                 "stages": pick["stages"], "nodes": pick["nodes"],
                 "hours": pick["hours"], "cycles": pick["cycles"],
                 "elements": pick["elements"], "verdict": pick["verdict"],
                 "required_C": pick["required_C"], "binding": pick["binding"],
                 "energy_Wh": pick["energy_Wh"]},
        "pick_justification": {
            "criterion": "the smallest product mass that still exercises the full chain "
                         "(the map -> the placement -> the drive -> the formation -> the "
                         "growth -> the XRF readback) and fits the 336 h bench window",
            "viable_rule": "AIR-ONLY EXECUTABLE AND a non-empty mineral register (else the "
                           "readback leg has nothing to balance) AND hours <= the bench window",
            "runner_up": {"id": "CALCIUM_SCAFFOLD_v0", "final_g": 0.050,
                          "why_not": "REFUSED by the recipe book: the run is too short for the "
                                     "constructive growth (582.49 cycles declared vs 591 needed)"},
            "default_rejected": {"id": "CARBON_RIBBON_v0",
                                 "why_not": "no mineral register (elements = ''): the readback "
                                            "leg is not exercised"},
            "table": rows},
        "chain": chain,
        "acceptance_gates": {
            "formation_slots_free": all(f["slot_free"] for f in chain["formation"]),
            "drive_arrival": f"{chain['drive']['arrived']}/{chain['drive']['of']} "
                             "(the Si is the driven load, not an adopter)",
            "growth_meets_target": chain["growth"]["growth_ratio"] >= 0.999,
            "growth_ratio": chain["growth"]["growth_ratio"],
            "corpus_meets_required_C": chain["growth"]["meets"],
            "readback_balanced": bool(chain["readback"]["balanced_recipe"]),
            "zero_audit_clean": chain["zero_audit"]["bare_zeros"] == 0,
        },
        "physical_checklist": {
            "build_origin_m": [chain["origin"]["x"], chain["origin"]["y"]],
            "origin_from": "the mapped free volume's centroid (from the map, not hardcoded)",
            "formation_slots": [{"endmember": f["name"], "marker": f["marker"],
                                 "x": f["x"], "y": f["y"], "cell": f["cell"],
                                 "slot_free": f["slot_free"]} for f in chain["formation"]],
            "feedstock": {"carbon_g_from_air": rec[2],
                          "per_stage": [{"stage": s["stage"], "feedstock_in_g": s["feedstock_in_g"],
                                         "mineral_mg": s["mineral_mg"], "mineral_element": rec[3]}
                                        for s in chain["recipe"]["stage_chain"]],
                          "total_mineral_mg": sum(s["mineral_mg"] for s in chain["recipe"]["stage_chain"]),
                          "mineral_ambient_mg_over_run": round(
                              rbk.FIELD_MG_M3 * rbk.FLOW_M3_H * pick["hours"], 4)},
            "readback_required": {"recipe_register": chain["readback"]["recipe_register"],
                                  "detected": chain["readback"]["detected_recipe"],
                                  "verdict": "BALANCED" if chain["readback"]["balanced_recipe"] else "CHECK"},
        },
        "absent_gap": [
            "ABSENT: the per-material kappa table is modelled (the plugin's sigma/mu_r), not "
            "measured — the coil's per-candidate response is the bench's measurement (plan gap 1).",
            "ABSENT: the physical spectrum (the real filter draw) is not in hand; the readback "
            "here is the forward operator's verdict, not a measured spectrum.",
            "GAP: the room map is the declared bench room (4.0 x 3.0 m, the desk + the bench); "
            "the real room must be matched before the origin is trusted (ROOM_MODEL.html).",
        ],
        "note": "nothing physical was run; the XRF's engine/ and sniffer/ are untouched; "
                "every function above is imported from the existing companions, none edited.",
    }
    rc = NB._seal_report(report, "NANOBOT_CHAIN.jsonl")
    print(f"\nsealed: seq {rc['seq']}  hash {rc['hash'][:16]}...  -> NANOBOT_CHAIN.jsonl")
    print(f"the acceptance gates: {json.dumps(report['acceptance_gates'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
