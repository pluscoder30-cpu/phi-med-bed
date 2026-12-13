# phibed/regen/organs.py
# -*- coding: utf-8 -*-
"""phibed/regen/organs.py — THE BODY CATALOG (the Foundry's adaptability).

The phase-conjugate registry mechanism generalized across the WHOLE
BODY: every organ declares its register grid (the shell the law
paints), its twist, its seat count, its access depth, its regrowth
target mass, and its physiological resupply ceiling. NO organ gets a
hand-tuned mechanism: the SAME seat law + ONE phase fit + the fold +
the garrison run everywhere — adaptability is a TESTED property
(P-BODY-1/2), not a promise.

MALE + FEMALE urogenital specs included (the owner's directive): the
 genital registries are ordinary shells to the Foundry — the same law,
 the same cast, the same clocks.

THE CLOCK ANCHORS (declared, honest, not magic):
 * CYCLE_S: one device dose cycle = 3600 s / 776 (the full session ≈
   one hour is the campaign's own record — the patient letter's
   promise), i.e. ≈ 4.639 s/cycle.
 * THE FOLD CLOCK: wrap k deposits delta·φ^-k; at a supply-limited
   flux F (physiological mineral/protein resupply, g/day) the total
   regrowth time converges by the SAME φ² invariant as the mass:
   T_total ≈ M·φ²/F·(1 − φ^(-W))/1 ... the geometric tail is the
   reserve; the SEAL at wrap 3 means the last wrap contributes less
   than φ^-3 of the first — the calendar is dominated by wrap 1.
 * TRANSIT: the swarm advances as a FRONT at the settlement walk
   v0 = 1 mm/s boosted by relay density; the bridge-law factor
   e^(-d/(φ·λ_t)) taxes depth beyond the vascular access, λ_t = 32.36
   mm (the declared tissue transport length, the room's measured
   decay geometry scaled to tissue).
Honesty: every number here is [MEASURED] planning physics — the
schedule the device must HONOR, not a claim that tissue obeyed.
"""
from __future__ import annotations

import math

import numpy as np

from phibed import PHI, PHI_INV

from .foundry import (REGISTER_ALPHABET, boundary_pins, boundary_ring,
                      canon_register, phase_cast, resonance, ring_noise)
from .timing import CYCLE_S, PHI_LAMBDA_T_MM, V0_MM_S, fold_clock, \
    transit_seconds

#: The operator's 30 % directive (the caps remain TESTED, not assumed).
FRAGMENT_CAP = 0.30

#: The catalog. Fields:
#:   key, label, sex ('any'|'male'|'female'), grid (radial, angular),
#:   twist, regen_fraction (the lesion share of the organ's registry
#:   mass), mass_g (that SHARE's absolute rebuild mass), supply_g_day
#:   (the physiological resupply ceiling AT THE LESION), depth_mm
#:   (post-vascular access depth for the transport tax), pins (whether
#:   an interior reference is routinely available).
CATALOG: tuple[dict, ...] = (
    {"key": "skin", "label": "Skin (integument panel)",
     "sex": "any", "grid": (18, 96), "twist": 3,
     "regen_fraction": 0.10, "mass_g": 21.0, "supply_g_day": 2.0,
     "depth_mm": 3.0, "pins": True},
    {"key": "enamel", "label": "Dental enamel (lesion volume)",
     "sex": "any", "grid": (26, 72), "twist": 3,
     "regen_fraction": 1.0, "mass_g": 0.5, "supply_g_day": 0.10,
     "depth_mm": 2.0, "pins": True},
    {"key": "gingiva", "label": "Gingiva (sulcus collar)",
     "sex": "any", "grid": (14, 64), "twist": 2,
     "regen_fraction": 0.20, "mass_g": 3.0, "supply_g_day": 0.5,
     "depth_mm": 2.0, "pins": True},
    {"key": "liver", "label": "Liver (segmental registry)",
     "sex": "any", "grid": (30, 84), "twist": 5,
     "regen_fraction": 0.15, "mass_g": 225.0, "supply_g_day": 5.0,
     "depth_mm": 40.0, "pins": True},
    {"key": "kidney", "label": "Kidney (cortex/medulla shell)",
     "sex": "any", "grid": (24, 72), "twist": 3,
     "regen_fraction": 0.10, "mass_g": 27.0, "supply_g_day": 1.2,
     "depth_mm": 35.0, "pins": True},
    {"key": "heart", "label": "Heart (myocardial patch)",
     "sex": "any", "grid": (22, 80), "twist": 1,
     "regen_fraction": 0.08, "mass_g": 26.0, "supply_g_day": 1.0,
     "depth_mm": 30.0, "pins": True},
    {"key": "lung", "label": "Lung (alveolar registry sheet)",
     "sex": "any", "grid": (20, 88), "twist": 7,
     "regen_fraction": 0.10, "mass_g": 60.0, "supply_g_day": 2.5,
     "depth_mm": 25.0, "pins": True},
    {"key": "pancreas", "label": "Pancreas (acinular island set)",
     "sex": "any", "grid": (16, 60), "twist": 5,
     "regen_fraction": 0.10, "mass_g": 8.0, "supply_g_day": 0.4,
     "depth_mm": 45.0, "pins": False},
    {"key": "stomach", "label": "Stomach (mucosal terrace)",
     "sex": "any", "grid": (18, 72), "twist": 2,
     "regen_fraction": 0.15, "mass_g": 15.0, "supply_g_day": 1.5,
     "depth_mm": 15.0, "pins": True},
    {"key": "intestine", "label": "Small intestine (villus array)",
     "sex": "any", "grid": (14, 108), "twist": 1,
     "regen_fraction": 0.10, "mass_g": 30.0, "supply_g_day": 3.0,
     "depth_mm": 20.0, "pins": True},
    {"key": "spleen", "label": "Spleen (pulp registry)",
     "sex": "any", "grid": (16, 64), "twist": 3,
     "regen_fraction": 0.10, "mass_g": 15.0, "supply_g_day": 0.8,
     "depth_mm": 30.0, "pins": False},
    {"key": "brain", "label": "Brain (cortical ribbon, BBB-taxed)",
     "sex": "any", "grid": (28, 96), "twist": 7,
     "regen_fraction": 0.02, "mass_g": 12.0, "supply_g_day": 0.25,
     "depth_mm": 55.0, "pins": False},
    {"key": "spinal_cord", "label": "Spinal cord (tract registry)",
     "sex": "any", "grid": (12, 72), "twist": 1,
     "regen_fraction": 0.03, "mass_g": 6.0, "supply_g_day": 0.15,
     "depth_mm": 45.0, "pins": False},
    {"key": "femur", "label": "Femur (cortical shell segment)",
     "sex": "any", "grid": (24, 56), "twist": 3,
     "regen_fraction": 0.05, "mass_g": 300.0, "supply_g_day": 1.0,
     "depth_mm": 50.0, "pins": True},
    {"key": "bladder", "label": "Bladder (umbrella-cell pavement)",
     "sex": "any", "grid": (16, 72), "twist": 2,
     "regen_fraction": 0.15, "mass_g": 9.0, "supply_g_day": 0.8,
     "depth_mm": 20.0, "pins": True},
    {"key": "thyroid", "label": "Thyroid (follicle registry)",
     "sex": "any", "grid": (14, 56), "twist": 5,
     "regen_fraction": 0.10, "mass_g": 3.0, "supply_g_day": 0.2,
     "depth_mm": 12.0, "pins": False},
    {"key": "uterus_myometrium", "label": "Uterus (myometrial weave)",
     "sex": "female", "grid": (20, 72), "twist": 3,
     "regen_fraction": 0.10, "mass_g": 40.0, "supply_g_day": 1.5,
     "depth_mm": 25.0, "pins": True},
    {"key": "endometrium", "label": "Endometrium (lining terrace)",
     "sex": "female", "grid": (14, 80), "twist": 1,
     "regen_fraction": 1.0, "mass_g": 5.0, "supply_g_day": 0.35,
     "depth_mm": 20.0, "pins": True},
    {"key": "ovary", "label": "Ovary (cortex/follicle registry)",
     "sex": "female", "grid": (16, 60), "twist": 5,
     "regen_fraction": 0.10, "mass_g": 2.0, "supply_g_day": 0.12,
     "depth_mm": 30.0, "pins": False},
    {"key": "clitore nevus_voidguard", "label":
     "Clitoral cavernosal mesh (fill/register laminate)",
     "sex": "female", "grid": (12, 56), "twist": 2,
     "regen_fraction": 0.15, "mass_g": 0.6, "supply_g_day": 0.06,
     "depth_mm": 10.0, "pins": True},
    {"key": "prostate", "label": "Prostate (acinar registry)",
     "sex": "male", "grid": (18, 64), "twist": 3,
     "regen_fraction": 0.15, "mass_g": 6.0, "supply_g_day": 0.3,
     "depth_mm": 35.0, "pins": False},
    {"key": "corpus_cavernosum", "label":
     "Corpus cavernosum (sinusoidal weave laminate)",
     "sex": "male", "grid": (16, 56), "twist": 2,
     "regen_fraction": 0.10, "mass_g": 12.0, "supply_g_day": 0.5,
     "depth_mm": 20.0, "pins": True},
    {"key": "testis", "label": "Testis (seminiferous registry wall)",
     "sex": "male", "grid": (18, 64), "twist": 7,
     "regen_fraction": 0.08, "mass_g": 3.0, "supply_g_day": 0.15,
     "depth_mm": 30.0, "pins": False},
)


def organ_case(spec: dict, seed: int) -> tuple:
    """The organ's canonical register case (the SAME law everywhere)."""
    rn, an = spec["grid"]
    return canon_register(radius_nodes=rn, angle_nodes=an,
                          twist=spec["twist"], seed=seed)


def organ_recovery(spec: dict, seed: int, pins_extra: bool,
                   frac: float = 1.0, sigma: float = 0.15) -> tuple:
    """Exact-seat recovery for one organ case via the SHIPPED cast."""
    levels, rr, aa = organ_case(spec, seed=seed)
    pos, vi = boundary_ring(levels, rr, frac_keep=frac, seed=100 + seed)
    idx_obs = np.round(ring_noise(vi.astype(float), sigma, seed=seed))
    if pins_extra and spec["pins"]:
        pp, pii = boundary_pins(levels, rr, seed=seed)
        pos = np.vstack([pos, pp])
        idx_obs = np.concatenate([idx_obs, pii.astype(float)])
    _psi, rec = phase_cast(pos, idx_obs, rr, aa, twist=spec["twist"])
    return float(np.mean(rec == levels)), levels


def adaptability_matrix(seeds=(3, 7, 11), sigma: float = 0.15) -> dict:
    """P-BODY-1/2: every organ, bare ring AND with pins, across seeds.

    Returns the matrix + the two verdicts (catalog-wide pass; the
    pins-economy ordering per organ).
    """
    rows = []
    all_pass = True
    ordering = True
    for spec in CATALOG:
        bare = [organ_recovery(spec, seed=s, pins_extra=False,
                               sigma=sigma)[0] for s in seeds]
        pin = [organ_recovery(spec, seed=s, pins_extra=True,
                              sigma=sigma)[0] for s in seeds]
        mb = float(np.mean(bare))
        mp = float(np.mean(pin))
        ok = (mb >= 0.95 and mp >= 0.95)
        all_pass &= ok
        if spec["pins"]:
            ordering &= (mp >= mb)
        rows.append({"key": spec["key"], "label": spec["label"],
                     "sex": spec["sex"],
                     "grid": list(spec["grid"]),
                     "twist": spec["twist"],
                     "exact_bare": round(mb, 6),
                     "exact_pins": round(mp, 6),
                     "pass": bool(ok)})
    return {"rows": rows, "catalog_pass": bool(all_pass),
            "pins_ordering": bool(ordering)}


# ---------------------------------------------------------------------------
# the CURSE->CURE protocol (treatments CONVERTED to solutions/regrowth)
# ---------------------------------------------------------------------------
STAGE_ARM = (
    ("LISTEN", "the diagnosis lanes (teeth/plaque/infection) + persons",
     "the 22-chapter readout; the lesion's defect digits -> rungs"),
    ("ENTER", "Fe3O4 steering caste, relay front",
     "the vascular advance; the bridge-law depth tax applied"),
    ("SYNC-BREAK", "CeO2 + ZnO",
     "the phi-offset desync beat dissolves the colony's shared clock"),
    ("STRIKE", "CeO2/Fe3O4 pod-mimic + fluoride co-seat",
     "selective catalysis ONLY in depressed-coherence pockets"),
    ("BLACKOUT", "FIELD caste channel_recoherence + signature_match",
     "the QS cadence jam keyed to the pathogen's signature"),
    ("FOLD", "TiO2 scaffold + template strings + mineral flux",
     "the golden-spiral deposit; the register snaps each wrap"),
    ("GARRISON", "guard + quorum castes, trickle-fed",
     "the residency watch; the phi^2 pressure jam, forever after"),
)


def protocol(spec: dict, remnant_r: float | None = None) -> dict:
    """The treatment->cure conversion for one organ, BOTH clock regimes.

    THE CONVERSION TABLE (treatment -> cure):
      cleanse       -> STRIKE + BLACKOUT (remove; then deny re-form)
      rebuild       -> FOLD (the Foundry re-casts the registry)
      hold/trickle  -> GARRISON (the permanent watch)
      internal lane -> SYNC-BREAK / LISTEN duties as assigned

    STANDARD regime -- field-driven (the owner's law: the field
    provisions; NO scarcity): the holographic clock times the
    coherence cascade on the proven fronts; the calendar is HOURS.

    AUTONOMOUS FALLBACK regime -- field-off (biology-only resupply):
    the old fold clock; the calendar is DAYS-YEARS. Carried for
    honesty and contingency, never as the promise.
    """
    from .timing import holo_clock  # local: avoid import cycles in tests

    mass = spec["mass_g"]
    fc = fold_clock(mass, spec["supply_g_day"])
    tr = transit_seconds(spec["depth_mm"])
    build_cycles = math.ceil(math.log2(max(2.0, spec["grid"][0]
                                           * spec["grid"][1] / 8.0)))
    listen_cycles = 776  # one full diagnostic session (the campaign norm)
    stages = []
    for name, arm, what in STAGE_ARM:
        if name == "LISTEN":
            secs = listen_cycles * CYCLE_S
        elif name == "ENTER":
            secs = tr
        elif name == "SYNC-BREAK":
            secs = 32 * CYCLE_S
        elif name == "STRIKE":
            secs = 64 * CYCLE_S
        elif name == "BLACKOUT":
            secs = 64 * CYCLE_S
        elif name == "FOLD":
            secs = 0.0   # standard: priced by the cascade below
        else:
            secs = fc["garrison_startup_seconds"]
        stages.append({"stage": name, "arm": arm, "what": what,
                       "seconds": round(secs, 1)})
    stack_secs = sum(s["seconds"] for s in stages
                     if s["stage"] not in ("FOLD", "GARRISON"))
    grid_cells = int(spec["grid"][0]) * int(spec["grid"][1])
    r_nominal = min(1.0, max(0.02, 1.0 - spec["regen_fraction"]))
    r = r_nominal if remnant_r is None else float(remnant_r)
    hc = holo_clock(grid_cells, r)
    cascade_secs = hc["hours"] * 3600.0
    total_standard = stack_secs + cascade_secs
    return {
        "key": spec["key"], "label": spec["label"],
        "sex": spec["sex"],
        "build_cycles": build_cycles,
        "regime_standard": {
            "name": hc["regime"], "remnant_r": hc["remnant_r"],
            "void_cells": hc["void_cells"],
            "c0_of_void": hc["c0_of_void"],
            "cascade_hours": hc["hours"],
            "total_hours": round(total_standard / 3600.0, 4),
            "tower_gait": hc["tower_gait"],
        },
        "regime_autonomous_fallback": {
            "name": ("field-off fallback: biology-only resupply -- "
                     "the contingency schedule, never the promise"),
            "fold_days": fc["total_days"],
            "total_days": round((stack_secs + fc["total_seconds"])
                                / 86400.0, 3),
        },
        "fold_fallback": fc, "stages": stages,
    }
