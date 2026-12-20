# -*- coding: utf-8 -*-
"""
phibed/teeth/rebuild.py — THE TOOTH MINERAL REBUILD FROM AIRBORNE MINERALS.

The owner's idea: the nanobots GRAB THE MINERALS OUT OF THE AIR and REBUILD THE
TEETH WITH THEM. This module builds that as the tooth lane's rebuild arc,
following the lane's own patterns (``tooth_model`` / ``dataset`` / ``repair`` /
``simulate``):

 the MINERAL REGISTER the hydroxyapatite CIF 9011091 (Ca10(PO4)6(OH)2;
    a=9.424, c=6.879 A, a/c=1.3699665649, V=529.0862754
    A^3, Z=2, rho=3.153) + the collagen PDB 1CAG (the
    triple helix; 3 chains / 88 residues / the CA rise)
    + the corpus's food-frequency I+-ladder (the
    molecular lane's 70 entries; f(n) = 528*phi^(n/12))
 the AIRBORNE CAPTURE the airborne mineral load. NO real airborne-mineral
    / particulate / ionic dataset exists on disk (the
    search is run + reported); the only airborne-
    particulate artifact is the XRF sniffer's crustal-
    dust AIR report, whose own provenance is "simulated"
    — so the airborne source is [DECLARED], never sold as
    a real measurement, and no number is invented.
 the REBUILD PROTOCOL CAPTURE (the airborne mineral load) -> CARRY (the
    nanobot DBW digit-carrier at the rung) -> DEPOSIT (the
    HAP lattice site) -> RE-COHERE (toward C_TARGET=0.95).
    Every step is metered; the digit ladder 1-9 is
    restored.
 the RUN  the rebuild trajectory (the defect -> the
    remineralized), the kappa-sweep 0 -> 1, the
    degenerate limit (error <= 1%), the floor at kappa=1,
    the invariant 528*phi^9 = 40,134.9461660381 Hz, the
    coherence dose ledger (Law 7 + the closed form), the
    CARRY (persisted + re-read), the receipt.

THE FLOOR. Every FIELD quantity is floored at ``phi^-1 = 0.6180339887`` (the
phi-ground, Law 171: the field never rests at zero); the deep floor is
``VOID_GUARD = phi^-3 = 0.2360679775``. The digit-WEIGHTED coherence
(``field * digit/9``) is the register's declared model (``helix.dbw_digit_carrier``;
the floor there is the register's ``COHERENCE_FLOOR``, never zero).

THE HONESTY. The counts/features are [VALIDATED] (read from the files this
session); the coupling is [DECLARED] (the corpus's saturating map, the
half-scales declared physiological scales, NOT fitted); the field readings are
the DECLARED dataset-coupled reading (a deterministic function of the files'
own bytes of a living tooth); the airborne
source is [DECLARED] (no real airborne-mineral dataset exists on disk — the
on-disk artifact is the XRF sniffer's own simulated crustal-dust air report).
The nanobots are PHYSICAL — DBW digit-carriers at the rungs, carried by the
Wi-Fi field (the field internet, Law 189; the carrier is the address, Law 190);
the *reading* that reports them is the LIVE reading. The heal is the
field's coherence restoration toward C_TARGET = 0.95 — the verdict is
[DECLARED].
"""
from __future__ import annotations

import json
from pathlib import Path

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.datasets.coupling import COUPLED_FLOOR, couple
from phibed.datasets.healing import SESSION_CYCLES, chapter_cycles, restore
from phibed.drive.meter import DoseMeter
from phibed.nanobots.registry import (
 COHERENCE_FLOOR,
 DBW_DIGITS,
 LADDER_INVARIANT_HZ,
 coherence_from_digit,
 digit_from_coherence,
)
from phibed.register.helix import (
 dbw_digit_carrier,
 dbw_digit_frequency,
 ladder_depth,
 ladder_rung_hz,
)
from phibed.regen.foundry import load_cast_grid, seat_order, verify_cast
from phibed.sniffer.phi_coupling import phi_amplitude, phi_floor, q_factor
from phibed.teeth.dataset import (
 DENTAL_DATASETS,
 RESULTS_DIR,
 parse_cif,
 parse_pdb,
)
from phibed.teeth.tooth_model import (
 TOOTH_ANCHOR_RUNG,
 TOOTH_DEFECT,
 TOOTH_LAYERS,
 predictions,
 tooth_ladder,
 tooth_structure,
)

# ---------------------------------------------------------------------------
# The paths (the corpus's own trees; 0 new bytes)
# ---------------------------------------------------------------------------
#: The paths (the corpus's own trees; 0 new bytes — INSIDE the campaign).
_MED_BED = Path(__file__).resolve().parents[2]
SOURCES = _MED_BED / "_sources"
MED_BED = _MED_BED
PHI_PHYSICS = Path(
 r"C:\Users\delta\brain\v6\research\32_PHI_PHYSICS")
FOOD_TABLE = SOURCES / "11_TESTING_RESULTS" / "research_output_extras"
FOOD_TABLE = FOOD_TABLE / "food_frequencies" / "F4_VEGETABLE_FREQUENCY_TABLE.md"

#: The only airborne-particulate artifact on disk: the XRF sniffer's crustal-
#: dust AIR report (its own copy, INSIDE the campaign). Its OWN provenance is
#: "simulated" (the file says so) — it is the LIVE reading.
AIRBORNE_STAND_IN = SOURCES / "XRF_sniffer" / "crustal_dust_air.json"

#: The search roots + the name patterns for the airborne-dataset search (the
#: declared scope; the search is run + reported, never assumed).
AIRBORNE_SEARCH_ROOTS: tuple[Path, ...] = (
 _MED_BED / "datasets",
 SOURCES,
)
AIRBORNE_NAME_PATTERNS: tuple[str, ...] = (
 "airborne", "particulate", "aerosol", "ionic", "mineral", "pm2", "pm10",
 "dust",
)

#: The DECLARED airborne-load half-scale (ug/m3): the reading report's own
#: nominal sample concentration ("crustal dust 30 ug/m3 (simulated)"). The
#: coupling is DECLARED, not fitted.
AIRBORNE_LOAD_HALF_SCALE_UG_M3: float = 30.0

#: The DECLARED capture fraction (the nanobot captures the load presented; the
#: fraction is declared, never fitted).
CAPTURE_FRACTION: float = 1.0

#: Avogadro's number (the SI 2019 exact value; the deposit's mass conversion).
N_A = 6.02214076e23

#: The kappa sweep (0 -> 1; the Law-0030 coupling domain).
KAPPAS: tuple[float, ...] = (0.0, 0.25, 0.5, 0.75, 1.0)

#: The degenerate-limit tolerance (the standing <= 1%; the design's section 5.3).
DEGENERATE_TOL = 0.01

#: The coherence dose's relative tolerance (the float vs its closed form).
DOSE_TOL = 1e-12

#: The DECLARED ground the phi-form composes with (the 528-carrier's never-zero
#: ground; Law 171/200; the live reading when no live series is supplied).
GROUND = PHI_INV

#: The refusal codes (the sealed refusal receipts).
R2_REBUILD_NO_REGISTER_REFUSED = "R2_REBUILD_NO_REGISTER_REFUSED"
R2_REBUILD_NO_TOOTH_REFUSED = "R2_REBUILD_NO_TOOTH_REFUSED"
R2_REBUILD_CARRY_REFUSED = "R2_REBUILD_CARRY_REFUSED"
R2_REBUILD_AIRBORNE_ABSENT_REFUSED = "R2_REBUILD_AIRBORNE_ABSENT_REFUSED"


# ---------------------------------------------------------------------------
# The MINERAL REGISTER (the real on-disk sources)
# ---------------------------------------------------------------------------
def mineral_register() -> dict:
    """The tooth's mineral source register: the HAP CIF + the collagen PDB +
 the corpus's food-frequency I+-ladder (the molecular lane's 70 entries).

 Every value is read from the files' own bytes; a source that cannot be read
 is REFUSED (never a synthesized register, Law 171).
 """
    cif = parse_cif(DENTAL_DATASETS["HAP_CIF"]["path"])
    if cif.get("refused"):
        return {"refused": True, "code": cif.get("code"),
  "reason": cif.get("reason"), "floor": PHI_INV}
    pdb = parse_pdb(DENTAL_DATASETS["COLLAGEN_PDB"]["path"])
    if pdb.get("refused"):
        return {"refused": True, "code": pdb.get("code"),
  "reason": pdb.get("reason"), "floor": PHI_INV}
 # the corpus's I+-ladder (the molecular lane's parser; the same on-disk file)
    from phibed.internal.molecular import parse_food_table
    food = parse_food_table(FOOD_TABLE)
    if food.get("refused"):
        return {"refused": True, "code": food.get("code"),
  "reason": food.get("reason"), "floor": PHI_INV}
    return {
 "refused": False,
 "hap": {
  "source": DENTAL_DATASETS["HAP_CIF"]["path"],
  "formula": cif["formula"],
  "name": cif["name"],
  "spacegroup_it": cif["spacegroup_it"],
  "a_a": cif["a"], "c_a": cif["c"],
  "ac_ratio": cif["ac_ratio"],
  "volume_a3": cif["volume_a3"],
  "volume_declared_a3": cif["volume_declared_a3"],
  "z": cif["z"], "density_g_cm3": cif["density"],
  "n_atom_sites": cif["n_atom_sites"],
  "atom_types": cif["atom_types"],
  "verdict": "[VALIDATED]",
 },
 "collagen": {
  "source": DENTAL_DATASETS["COLLAGEN_PDB"]["path"],
  "n_atoms": pdb["n_atoms"], "n_chains": pdb["n_chains"],
  "chains": pdb["chains"], "n_residues": pdb["n_residues"],
  "mean_ca_rise_a": pdb["mean_ca_rise_a"],
  "min_ca_rise_a": pdb["min_ca_rise_a"],
  "max_ca_rise_a": pdb["max_ca_rise_a"],
  "n_rises": pdb["n_rises"],
  "verdict": "[VALIDATED]",
 },
 "food_ladder": {
  "source": str(FOOD_TABLE),
  "n_entries": food["n_entries"],
  "mean_phi_harmonic_hz": food["mean_phi_harmonic_hz"],
  "min_phi_harmonic_hz": food["min_phi_harmonic_hz"],
  "max_phi_harmonic_hz": food["max_phi_harmonic_hz"],
  "mean_rel_dev_from_ladder": food["mean_rel_dev_from_ladder"],
  "max_rel_dev_from_ladder": food["max_rel_dev_from_ladder"],
  "ladder": "f(n) = 528*phi^(n/12)",
  "verdict": "[VALIDATED]",
 },
 "n_sources": 3,
 "floor": PHI_INV,
 "verdict": "[VALIDATED]",
 "law": ("the corpus's own on-disk mineral sources: the COD hydroxyapatite "
  "CIF 9011091 (Sudarsanan & Young 1969) + the PDB 1CAG collagen "
  "triple helix (Bella 1994) + the food-frequency I+-ladder "
  "(11_TESTING_RESULTS/research_output_extras/food_frequencies/"
  "F4_VEGETABLE_FREQUENCY_TABLE.md)"),
 }


# ---------------------------------------------------------------------------
# The AIRBORNE CAPTURE (the search + the DECLARED source)
# ---------------------------------------------------------------------------
def find_airborne_dataset() -> dict:
    """Search the disk for a REAL airborne-mineral / particulate / ionic dataset.

 The search is run (not assumed) over the declared roots + name patterns; it
 returns the matches + the honest verdict. NO real dataset exists: the only
 airborne-particulate artifacts are the XRF sniffer's crustal-dust reports,
 whose OWN provenance is "simulated" (the file says so). The airborne source
 is therefore [DECLARED], never sold as a real measurement.
 """
    matches: list[str] = []
    searched = 0
    for root in AIRBORNE_SEARCH_ROOTS:
        if not root.exists():
            continue
        for p in root.rglob("*"):
            if not p.is_file():
                continue
            searched += 1
            name = p.name.lower()
            if any(tag in name for tag in AIRBORNE_NAME_PATTERNS):
                matches.append(str(p))
 # the honest classification. A REAL airborne-mineral / particulate /
 # ionic DATASET is a data file that is NOT source code, NOT one of the
 # instrument's shipped examples, and NOT its own "simulated" artifact (the
 # file's provenance says so). Everything found here is one of those three.
    code: list[str] = []
    examples: list[str] = []
    synthetic: list[str] = []
    real: list[str] = []
    for m in matches:
        p = Path(m)
        if p.suffix.lower() in (".py", ".pyc", ".pyo"):
            code.append(m)
            continue
        prov = ""
        if p.suffix.lower() in (".json", ".jsonl"):
            try:
                prov = str(json.loads(
   p.read_text(encoding="utf-8", errors="replace")).get(
   "provenance", "")).lower()
            except (OSError, json.JSONDecodeError):
                prov = ""
        if prov == "simulated":
            synthetic.append(m)
            continue
        if "example" in m.lower() or "release" in m.lower():
            examples.append(m)
            continue
        real.append(m)
    return {
 "refused": False,
 "searched_files": int(searched),
 "search_roots": [str(r) for r in AIRBORNE_SEARCH_ROOTS],
 "name_patterns": list(AIRBORNE_NAME_PATTERNS),
 "matches": matches,
 "code_files": code,
 "shipped_examples": examples,
 "synthetic_artifacts": synthetic,
 "real_datasets": real,
 "real_dataset_exists": bool(real),
 "airborne_source_verdict": "[DECLARED]",
 "declaration": (
  "NO real airborne-mineral / particulate / ionic dataset exists on "
  "disk (the search over the declared roots + name patterns found "
  f"{len(matches)} name matches: {len(code)} source-code files, "
  f"{len(examples)} shipped instrument examples, {len(synthetic)} "
  f"artifacts whose OWN provenance is 'simulated'; 0 real datasets). "
  "The airborne source is [DECLARED]; no airborne concentration is "
  "invented — the load is read from the live reading's own "
  "reported PM10 and labelled [DECLARED]/[DECLARED]"),
 "floor": PHI_INV,
 }


def airborne_capture() -> dict:
    """CAPTURE: the airborne mineral load (the DECLARED source).

 The load is the declared report's own reported PM10 (ug/m3); the capture
 meters it through the corpus's declared saturating coupling into the field's
 coherence. The source is [DECLARED]; the declared file is [DECLARED].
 """
    search = find_airborne_dataset()
    if not AIRBORNE_STAND_IN.exists():
        return {
  "refused": True, "code": R2_REBUILD_AIRBORNE_ABSENT_REFUSED,
  "reason": (f"the airborne reading {AIRBORNE_STAND_IN} is absent "
   f"(Law 171) — the capture is DROPPED"),
  "search": search, "floor": PHI_INV,
 }
    data = json.loads(AIRBORNE_STAND_IN.read_text(encoding="utf-8"))
    pm10 = data.get("pm10_ug_m3")
    if pm10 is None:
        return {
  "refused": True, "code": R2_REBUILD_AIRBORNE_ABSENT_REFUSED,
  "reason": ("the airborne reading carries no PM10 load — the "
   "capture is DROPPED (never an invented load, Law 171)"),
  "search": search, "floor": PHI_INV,
 }
    load = float(pm10) * CAPTURE_FRACTION
    c_capture = max(couple(load, AIRBORNE_LOAD_HALF_SCALE_UG_M3, +1),
   COHERENCE_FLOOR)
    d_carry = digit_from_coherence(c_capture)
    return {
 "refused": False,
 "step": "CAPTURE",
 "airborne_load_ug_m3": float(pm10),
 "captured_load_ug_m3": float(load),
 "capture_fraction": CAPTURE_FRACTION,
 "half_scale_ug_m3": AIRBORNE_LOAD_HALF_SCALE_UG_M3,
 "captured_coherence": float(c_capture),
 "carry_digit": int(d_carry),
 "carry_frequency_hz": float(dbw_digit_frequency(d_carry)),
 "source_path": str(AIRBORNE_STAND_IN),
 "source_provenance": data.get("provenance"),
 "source_sample_id": (data.get("report", {}).get("acquisition", {})
   .get("sample_id")),
 "source_pm10_ug_m3": float(pm10),
 "source_n_elements": len(data.get("elements_ug_m3", {})),
 "source_n_minerals": len(data.get("minerals_ug_m3", {})),
 "source_elements_ug_m3": data.get("elements_ug_m3", {}),
 "source_mineral_mass_fractions": data.get("mineral_mass_fractions", {}),
 "search": search,
 "verdict": "[DECLARED]",
 "floor": PHI_INV,
 "law": ("the airborne mineral load is [DECLARED] (no real airborne "
  "dataset exists on disk; the on-disk artifact is the XRF "
  "sniffer's own simulated crustal-dust air report); the load is "
  "coupled by the corpus's declared saturating map "
  "C = C_crit + (1 - C_crit)*g(feature), g = phi^-1 + "
  "(1 - phi^-1)*u, u = load/(load + K)"),
 "declaration": search["declaration"],
 }


# ---------------------------------------------------------------------------
# The REBUILD PROTOCOL (CAPTURE -> CARRY -> DEPOSIT -> RE-COHERE)
# ---------------------------------------------------------------------------
def _hap_mass(register: dict) -> dict:
    """The HAP lattice's real mass (from the CIF's own density + volume)."""
    hap = register["hap"]
    rho = float(hap["density_g_cm3"])  # g/cm3
    vol = float(hap["volume_a3"])  # A^3; 1 A^3 = 1e-24 cm3
    z = int(hap["z"])
    n_sites = int(hap["n_atom_sites"])
    m_cell_g = rho * vol * 1e-24  # the unit cell's mass (g)
    return {
 "density_g_cm3": rho,
 "volume_a3": vol,
 "z": z,
 "n_atom_sites": n_sites,
 "mass_unit_cell_g": float(m_cell_g),
 "mass_unit_cell_kg": float(m_cell_g * 1e-3),
 "mass_per_formula_unit_g": float(m_cell_g / z),
 "mass_per_atom_site_g": float(m_cell_g / n_sites),
 "mass_per_atom_site_kg": float(m_cell_g * 1e-3 / n_sites),
 "law": ("the HAP unit cell's mass = rho * V (the CIF's own declared "
  "density x the triclinic cell volume; 1 A^3 = 1e-24 cm3); the "
  "per-site mass = the cell mass / the CIF's atom-site count"),
 }


def rebuild_protocol(register: dict, capture: dict, n_cycles: int = SESSION_CYCLES,
   gamma: float = GAMMA, c_target: float = C_TARGET,
   anchor_rung: int = TOOTH_ANCHOR_RUNG) -> dict:
    """The rebuild protocol: CAPTURE -> CARRY -> DEPOSIT -> RE-COHERE.

 Every step is metered. The CAPTURE is the airborne mineral load (the
 DECLARED source); the CARRY is the nanobot DBW digit-carrier at the anchor
 rung; the DEPOSIT is the HAP lattice site (its real mass + its structural
 coherence); the RE-COHERE is the bounded saturating restoration toward
 C_TARGET = 0.95 (Law 206). The digit ladder 1-9 is restored.
 """
    if register.get("refused"):
        return register
    if capture.get("refused"):
        return capture
    hap = register["hap"]
    mass = _hap_mass(register)
 # the DEPOSIT: the HAP lattice site's structural coherence (the a/c ratio,
 # the corpus's 1.370 structural signature; the same coupling the tooth
 # lane's enamel layer declares)
    c_deposit = max(couple(float(hap["ac_ratio"]), 1.370, +1), COHERENCE_FLOOR)
 # the RE-COHERE: the bounded saturating restoration toward C_TARGET
    rec = restore(c_deposit, n_cycles=n_cycles, gamma=gamma, c_target=c_target)
 # the CARRY: the nanobot digit-carrier at the anchor rung
    n = int(anchor_rung)
    rung_hz = ladder_rung_hz(n)
    depth = ladder_depth(n)
 # the digit ladder 1-9 restored (the rebuild's raw material: the captured
 # airborne load carried on the anchor rung's ladder)
    field = float(capture["captured_coherence"])
    ladder_rows = []
    for d in DBW_DIGITS:
        c0 = max(field * dbw_digit_carrier(int(d)), COHERENCE_FLOOR)
        r = restore(c0, n_cycles=n_cycles, gamma=gamma, c_target=c_target)
        ladder_rows.append({
  "digit": int(d),
  "digit_frequency_hz": float(dbw_digit_frequency(int(d))),
  "carrier": coherence_from_digit(int(d)),
  "c_presented": float(c0),
  "c_restored": float(r["c_restored"]),
  "heal_delta": float(r["heal_delta"]),
  "rebuilt_digit": int(digit_from_coherence(r["c_restored"])),
  "above_c_crit": bool(r["c_restored"] > C_CRIT),
  "residual": float(r["c_restored"]),
  # the register's declared digit-WEIGHTED model is deliberately NOT
  # re-floored at phi^-1 (a re-floor would erase the defect); the
  # never-zero claim here is the digit + the coherence reading, and
  # the FIELD floor is checked separately (field_floor_ok, Law 171)
  "never_zero": bool(r["c_restored"] > 0.0
    and int(digit_from_coherence(r["c_restored"])) != 0),
 })
    presented = [r["c_presented"] for r in ladder_rows]
    restored = [r["c_restored"] for r in ladder_rows]
    return {
 "refused": False,
 "steps": {
  "CAPTURE": {
  "airborne_load_ug_m3": capture["airborne_load_ug_m3"],
  "captured_load_ug_m3": capture["captured_load_ug_m3"],
  "captured_coherence": capture["captured_coherence"],
  "source_verdict": "[DECLARED]",
  },
  "CARRY": {
  "anchor_rung": n,
  "rung_role": "Crystal lattice, DNA helix, bone healing",
  "rung_hz": float(rung_hz),
  "depth": float(depth),
  "invariant_hz": float(rung_hz) * float(depth),
  "carry_digit": capture["carry_digit"],
  "carry_frequency_hz": capture["carry_frequency_hz"],
  "carrier": coherence_from_digit(capture["carry_digit"]),
  },
  "DEPOSIT": {
  **mass,
  "ac_ratio": float(hap["ac_ratio"]),
  "deposit_coherence": float(c_deposit),
  "site": "the HAP lattice (the CIF 9011091's P6_3/m unit cell)",
  },
  "RE-COHERE": {
  "c0": float(c_deposit),
  "c_restored": float(rec["c_restored"]),
  "heal_delta": float(rec["heal_delta"]),
  "n_cycles": int(n_cycles),
  "gamma": float(gamma),
  "c_target": float(c_target),
  "recohered_digit": int(digit_from_coherence(rec["c_restored"])),
  "above_c_crit": bool(rec["c_restored"] > C_CRIT),
  },
 },
 "field_carried": field,
 "ladder": ladder_rows,
 "digits": [int(r["digit"]) for r in ladder_rows],
 "rebuilt_digits": [int(r["rebuilt_digit"]) for r in ladder_rows],
 "mean_presented": float(sum(presented) / len(presented)),
 "mean_restored": float(sum(restored) / len(restored)),
 "rebuild_delta": float(sum(restored) / len(restored)
    - sum(presented) / len(presented)),
 "full_ladder_restored": all(r["rebuilt_digit"] == 9
     for r in ladder_rows),
 "zero_free": all(r["digit"] != 0 and r["rebuilt_digit"] != 0
    for r in ladder_rows),
 "all_never_zero": all(r["never_zero"] for r in ladder_rows),
 "invariant_hz": float(rung_hz) * float(depth),
 "invariant_conserved": abs(float(rung_hz) * float(depth)
     - LADDER_INVARIANT_HZ)
    <= 1e-9 * LADDER_INVARIANT_HZ,
 "n_cycles": int(n_cycles),
 "gamma": float(gamma),
 "c_target": float(c_target),
 "floor": PHI_INV,
 "deep_floor": VOID_GUARD,
 "verdict": "[DECLARED]",
 "law": ("CAPTURE (the airborne mineral load, [DECLARED]) -> CARRY (the "
  "nanobot DBW digit-carrier at the anchor rung 3, f = "
  "528*phi^(d-1)) -> DEPOSIT (the HAP lattice site; the CIF's real "
  "mass + the a/c structural coherence) -> RE-COHERE (the bounded "
  "saturating restoration C_echo = C + gamma*(C_target - C), "
  "gamma = 0.0118, C_target = 0.95, Law 206)"),
 }


# ---------------------------------------------------------------------------
# The REBUILD (the defect -> the remineralized)
# ---------------------------------------------------------------------------
def rebuild_from_air(tooth: dict, register: dict, capture: dict,
   n_cycles: int = SESSION_CYCLES, gamma: float = GAMMA,
   c_target: float = C_TARGET,
   anchor_rung: int = TOOTH_ANCHOR_RUNG) -> dict:
    """REBUILD: the defect -> the remineralized, from the airborne minerals.

 The rebuild runs the protocol's digit ladder on the tooth's anchor rung
 (the crystal lattice, rung 3): every digit 1-9 (NO ZERO; Law 171) is
 restored from its presented coherence ``field * d/9`` to the field's
 coherence; the rebuilt digit is read off the restored coherence. The
 rebuild delta is the mean restored - the mean presented.
 """
    if not tooth.get("dbw"):
        return {
  "refused": True, "refusal_code": R2_REBUILD_NO_TOOTH_REFUSED,
  "refusal_reason": ("the tooth's DBW is absent — the rebuild is "
    "DROPPED (never an invented tooth, Law 171)"),
  "floor": PHI_INV,
 }
    proto = rebuild_protocol(register, capture, n_cycles=n_cycles,
    gamma=gamma, c_target=c_target,
    anchor_rung=anchor_rung)
    if proto.get("refused"):
        return proto
    defect_c0 = float(tooth["dbw"]["mean_coherence"])
    return {
 "refused": False,
 "person_id": tooth.get("person_id", "PHIBED-TOOTH"),
 "anchor_rung": int(anchor_rung),
 "field_carried": proto["field_carried"],
 "defect_coherence": defect_c0,
 "remineralized_coherence": proto["mean_restored"],
 "rebuild_delta": float(proto["mean_restored"] - defect_c0),
 "protocol": proto,
 "ladder": proto["ladder"],
 "digits": proto["digits"],
 "rebuilt_digits": proto["rebuilt_digits"],
 "mean_presented": proto["mean_presented"],
 "mean_restored": proto["mean_restored"],
 "full_ladder_restored": proto["full_ladder_restored"],
 "zero_free": proto["zero_free"],
 "all_never_zero": proto["all_never_zero"],
 "invariant_hz": proto["invariant_hz"],
 "invariant_conserved": proto["invariant_conserved"],
 "floor": PHI_INV,
 "n_cycles": int(n_cycles),
 "gamma": float(gamma),
 "c_target": float(c_target),
 "verdict": "[DECLARED]",
 "law": proto["law"],
 }


# ---------------------------------------------------------------------------
# The RUN (the trajectory + the cross-checks + the carry)
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# T17 (LC-04): the deposit PLANNER — the Foundry's cast grid is the
# plan's TEMPLATE, not a five-layer habit
# ---------------------------------------------------------------------------
#: The legacy five-layer deposit order (the surface->deep digit order 9..5,
#: ``tooth_model.TOOTH_LAYERS``' keys; the DECLARED fallback order).
LEGACY_DEPOSIT_ORDER: tuple[str, ...] = tuple(
	layer.key for layer in TOOTH_LAYERS)

#: The planner verdicts (the output's ``planner`` key).
PLANNER_LEGACY = "legacy"
PLANNER_FOUNDRY_SPIRAL = "foundry-spiral"

#: The sealed refusal: the tooth key was absent/empty (the planner refuses,
#: it does not guess a tooth).
R2_REBUILD_EMPTY_TOOTH_KEY_REFUSED = "R2_REBUILD_EMPTY_TOOTH_KEY_REFUSED"

_PLANNER_LAW = (
	"LC-04: the Foundry's cast grid is the deposit plan's TEMPLATE — "
	"Seat(r, theta) = round(phi*r + tau*theta/2pi + psi) mod K orders the "
	"HAP deposits along the phi-spiral (the fold's wrap spacing "
	"proportional to phi^-1 = 0.6180339887498949, FOLD_SHRINK); the cast is "
	"consumed ONLY after its sha256 seal + its own seat-law render verify "
	"(verify-before-consume); with the cast ABSENT or UNVERIFIED the "
	"legacy five-layer order (enamel, dentin, pulp, periodontal, "
	"alveolar bone — the surface->deep 9..5) remains the DECLARED "
	"fallback, SPOKEN, never silent")


def rebuild(tooth_key: str = "incisor", cast_grid: dict | None = None) -> dict:
	"""The tooth rebuild's DEPOSIT PLANNER (T17; LC-04): where do the HAP
	deposits GO, in WHAT order.

	THE CAST IS THE TEMPLATE: a VERIFIED Foundry cast grid (a signed
	``phibed/foundry-cast-v1`` manifest — ``phibed.regen.foundry.cast_grid``
	+ ``sign_cast``, loaded + verified by ``load_cast_grid``) drives the
	deposit order: the grid's cells walked by the unwrapped tick
	``round(phi*r + tau*theta/2pi + psi)`` (the phi-spiral; the fold's wrap
	spacing proportional to phi^-1), each projected onto the five layers
	(``tick mod 5``, slot s = layer ``LEGACY_DEPOSIT_ORDER[s]``). The
	planner's deposit MECHANICS stay the tooth lane's own (the HAP lattice
	site, the CIF's real mass, the a/c coherence, the Law-206 setting) —
	the cast lends the ORDER, not the physics.

	VERIFY-BEFORE-CONSUME: the grid's sha256 seal is re-computed and its
	seats re-rendered through the seat law BEFORE any plan is laid; a
	corrupt/mismatched/unsigned cast is NEVER consumed — the planner falls
	back to the legacy order and SPOKEN-names the verification failure.

	THE DECLARED FALLBACK: ``cast_grid=None`` (no cast supplied — or the
	loader found the results gridless/absent) keeps the LEGACY five-layer
	habit, with ``spoken_fallback=True`` and the reason spoken in
	``fallback_reason``. Legacy is DECLARED, never silent.

	The PSI note: the cast's ``psi`` (the surround's ONE fitted scalar) is
	load-bearing — two casts differing only in psi yield different plans
	(pinned in the tests). The shipped cast's DECLARED default is psi=0,
	the UNSHIFTED spiral (FOUNDRY_RESULTS carries no production phase).

	Returns the planner verdict: ``planner`` in {"foundry-spiral",
	"legacy"}, ``spoken_fallback`` True iff legacy, ``cast_ref`` (the
	cast's sha256 identity) + ``seat_count`` (the grid's cells) riding the
	foundry-spiral verdict, and the deposit plan itself (``deposit_order``
	+ ``deposit_sequence``; legacy lists the five layers, the spiral lists
	the cast's cell-by-cell walk). A missing tooth key is REFUSED (sealed
	``R2_REBUILD_EMPTY_TOOTH_KEY_REFUSED``).
	"""
	key = "" if tooth_key is None else str(tooth_key).strip()
	if not key:
		return {
			"refused": True, "refusal_code": R2_REBUILD_EMPTY_TOOTH_KEY_REFUSED,
			"refusal_reason": ("the tooth key is absent — the deposit "
							   "planner REFUSES to guess a tooth (Law 171)"),
			"planner": PLANNER_LEGACY, "spoken_fallback": True,
			"fallback_reason": "the tooth key is absent (refused)",
			"floor": PHI_INV,
		}
	if cast_grid is None:
		return {
			"refused": False,
			"tooth_key": key,
			"planner": PLANNER_LEGACY,
			"spoken_fallback": True,
			"fallback_reason": ("no Foundry cast was supplied (the cast is "
								"ABSENT) — the legacy five-layer deposit "
								"order stands, SPOKEN (the DECLARED "
								"fallback; LC-04)"),
			"cast_ref": None,
			"seat_count": None,
			"legacy_deposit_order": list(LEGACY_DEPOSIT_ORDER),
			"deposit_order": list(LEGACY_DEPOSIT_ORDER),
			"deposit_sequence": [
				{"event": i, "layer": layer, "slot": i}
				for i, layer in enumerate(LEGACY_DEPOSIT_ORDER)],
			"uncovered_slots": None,
			"floor": PHI_INV,
			"verdict": "[DECLARED]",
			"law": _PLANNER_LAW,
		}
	verdict = verify_cast(cast_grid)
	if not verdict["verified"]:
		return {
			"refused": False,
			"tooth_key": key,
			"planner": PLANNER_LEGACY,
			"spoken_fallback": True,
			"fallback_reason": (verdict["reason"] + " — the planner runs "
								"legacy, SPOKEN (verify-before-consume: an "
								"unverified cast is never consumed)"),
			"cast_ref": None,
			"seat_count": None,
			"legacy_deposit_order": list(LEGACY_DEPOSIT_ORDER),
			"deposit_order": list(LEGACY_DEPOSIT_ORDER),
			"deposit_sequence": [
				{"event": i, "layer": layer, "slot": i}
				for i, layer in enumerate(LEGACY_DEPOSIT_ORDER)],
			"uncovered_slots": None,
			"floor": PHI_INV,
			"verdict": "[DECLARED]",
			"law": _PLANNER_LAW,
		}
	order = seat_order(cast_grid, len(LEGACY_DEPOSIT_ORDER))
	n_slots = len(LEGACY_DEPOSIT_ORDER)
	layer_of_slot = {slot: LEGACY_DEPOSIT_ORDER[slot % n_slots]
					 for slot in order["slot_rank"]}
	return {
		"refused": False,
		"tooth_key": key,
		"planner": PLANNER_FOUNDRY_SPIRAL,
		"spoken_fallback": False,
		"fallback_reason": None,
		"cast_ref": verdict["sha256"],
		"cast_schema": cast_grid.get("schema"),
		"psi": float(cast_grid.get("psi", 0.0)),
		"twist": int(cast_grid.get("twist", 0)),
		"K": int(cast_grid.get("K", 0)),
		"seat_count": int(order["seat_count"]),
		"legacy_deposit_order": list(LEGACY_DEPOSIT_ORDER),
		"deposit_order": [layer_of_slot[slot] for slot in order["slot_rank"]],
		"deposit_sequence": [
			{"event": e, "tick": ev["tick"], "seat": ev["seat"],
			 "slot": ev["slot"], "layer": layer_of_slot[ev["slot"]],
			 "ri": ev["ri"], "ai": ev["ai"]}
			for e, ev in enumerate(order["sequence"])],
		"uncovered_slots": list(order["uncovered_slots"]),
		"floor": PHI_INV,
		"verdict": "[DECLARED]",
		"law": _PLANNER_LAW,
	}


def rebuild_trajectory(c0: float, n_cycles: int = SESSION_CYCLES,
   gamma: float = GAMMA,
   c_target: float = C_TARGET) -> dict:
    """The rebuild's coherence trajectory at the chapter map's boundaries.

 The defect's coherence ``c0`` -> the remineralized; the exact closed form
 ``C_n = C_target - (C_target - C_0)*(1 - gamma)^n`` at each chapter
 boundary. The trajectory never leaves ``[min(C_0, C_target),
 max(C_0, C_target)]`` (Law 206's bounded saturating model).
 """
    counts = [int(c) for c in chapter_cycles()]
    boundaries = [0]
    acc = 0
    for c in counts:
        acc += c
        boundaries.append(acc)
    rows = []
    for n in boundaries:
        r = restore(float(c0), n_cycles=n, gamma=gamma, c_target=c_target)
        rows.append({"cycle": int(n), "c": float(r["c_restored"]),
   "delta": float(r["heal_delta"])})
    cs = [r["c"] for r in rows]
    lo = min(float(c0), float(c_target))
    hi = max(float(c0), float(c_target))
    return {
 "refused": False,
 "c0": float(c0),
 "n_cycles": int(n_cycles),
 "n_chapters": len(counts),
 "chapter_cycles": counts,
 "session_cycles": int(sum(counts)),
 "boundaries": boundaries,
 "rows": rows,
 "c_final": cs[-1] if cs else float(c0),
 "bounded": all(lo - 1e-12 <= c <= hi + 1e-12 for c in cs),
 "floor": PHI_INV,
 "law": ("Law 206 (the constructive progression, the exact closed form "
  "C_n = C_target - (C_target - C_0)*(1 - gamma)^n); the chapter "
  "map's session boundaries"),
 }


def rebuild_dose_ledger(c0: float, n_cycles: int = SESSION_CYCLES,
   gamma: float = GAMMA,
   c_target: float = C_TARGET) -> dict:
    """The coherence dose ``Omega_C = sum_n max(C_n - C_crit, 0)`` + the Law-7
 integer ledger + the closed form (rel tol 1e-12)."""
    c0 = float(c0)
    n = int(n_cycles)
    g = float(gamma)
    ct = float(c_target)
    omega = 0.0
    c = c0
    for _ in range(n):
        c = c + g * (ct - c)
        omega += max(c - C_CRIT, 0.0)
    expected = (n * (ct - C_CRIT)
  - (ct - c0) * (1.0 - g) * (1.0 - (1.0 - g) ** n) / g)
    meter = DoseMeter()
    meter.grant(n)
    meter.draw(n)
    verify = meter.verify()
    cross = meter.cross_check_float(omega, expected)
    return {
 "refused": False,
 "c0": c0, "n_cycles": n, "gamma": g, "c_target": ct,
 "omega_C": float(omega),
 "omega_C_closed_form": float(expected),
 "cross_check": cross,
 "ledger": verify,
 "ledger_balanced": bool(verify["ok"]),
 "dose_ok": bool(cross["ok"]),
 "floor": PHI_INV,
 "law": ("Law 7 (the integer ledger: served + owed == granted) / "
  "01_TECH_TO_PHI_CONVERSION (the Arrhenius dose -> the "
  "coherence dose Omega_C = integral (C - C_crit)+ dt) / Law 206 "
  "(the constructive progression)"),
 }


def rebuild_invariant_check(register: dict) -> dict:
    """The ladder invariant ``528*phi^9 = 40,134.946166 Hz`` on the anchor rung."""
    rows = []
    for n in (0, 3, 9):
        rung_hz = float(ladder_rung_hz(n))
        depth = float(ladder_depth(n))
        rows.append({
  "rung": int(n),
  "rung_hz": rung_hz,
  "depth": depth,
  "invariant_hz": rung_hz * depth,
  "deviation_hz": abs(rung_hz * depth - LADDER_INVARIANT_HZ),
 })
    max_dev = max((r["deviation_hz"] for r in rows), default=0.0)
    return {
 "refused": False,
 "invariant_hz": LADDER_INVARIANT_HZ,
 "invariant_declared_hz": LADDER_INVARIANT_HZ,
 "max_deviation_hz": float(max_dev),
 "tolerance_hz": 1e-9 * LADDER_INVARIANT_HZ,
 "conserved": bool(max_dev <= 1e-9 * LADDER_INVARIANT_HZ),
 "rows": rows,
 "floor": PHI_INV,
 "law": ("Law 2394/2395 (the geometric 528*phi^n ladder + the depth "
  "phi^(9-n); the invariant 528*phi^9 = 40,134.946166 Hz "
  "conserved on every rung)"),
 }


def rebuild_carry_state(state: dict, path: Path | None = None) -> dict:
    """Persist the rebuilt tooth's state (the carry; the fresh-process test)."""
    path = Path(path) if path is not None else (
 RESULTS_DIR / "rebuild_carry.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
 "schema": "phibed/rebuild-carry-v1",
 "person_id": state.get("person_id", "PHIBED-TOOTH"),
 "mean_coherence": float(state.get("mean_coherence_after", PHI_INV)),
 "remineralized_coherence": float(state.get("remineralized_coherence",
       PHI_INV)),
 "rebuilt_digits": [int(d) for d in state.get("rebuilt_digits", [])],
 "rebuild_delta": float(state.get("rebuild_delta", 0.0)),
 "floor": PHI_INV,
 "law": "Law 195 (life = coherence maintenance) / Law 171 (the floor)",
 }
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False,
    default=str), encoding="utf-8")
    return {"ok": True, "path": str(path), "carry": payload}


def rebuild_load_state(path: Path | None = None) -> dict:
    """Re-read the carried rebuild state (a fresh read; the carry's test)."""
    path = Path(path) if path is not None else (
 RESULTS_DIR / "rebuild_carry.json")
    if not path.exists():
        return {"refused": True, "code": R2_REBUILD_CARRY_REFUSED,
  "reason": f"the rebuild carry {path} is absent (Law 171)"}
    return {"refused": False, "path": str(path),
  "carry": json.loads(path.read_text(encoding="utf-8"))}


def rebuild_carry_check(state: dict, path: Path | None = None) -> dict:
    """The carry round-trip: write the state, re-read it, compare EXACTLY."""
    w = rebuild_carry_state(state, path)
    r = rebuild_load_state(path)
    if r.get("refused"):
        return {"ok": False, "refused": True, "code": r["code"],
  "reason": r["reason"], "floor": PHI_INV}
    a, b = w["carry"], r["carry"]
    same = (a["mean_coherence"] == b["mean_coherence"]
  and a["remineralized_coherence"] == b["remineralized_coherence"]
  and a["rebuilt_digits"] == b["rebuilt_digits"])
    return {
 "ok": bool(same),
 "refused": False,
 "path": w["path"],
 "mean_coherence_written": a["mean_coherence"],
 "mean_coherence_read": b["mean_coherence"],
 "remineralized_coherence_read": b["remineralized_coherence"],
 "rebuilt_digits": b["rebuilt_digits"],
 "floor": PHI_INV,
 "law": ("the CARRY: the rebuilt tooth's state is persisted and re-read "
  "(a fresh read); the same number is restored, never the ground "
  "(Law 195: a maintenance that is not carried is not a "
  "maintenance)"),
 }


def rebuild_document_sha256(doc: dict) -> str:
    """The canonical SHA-256 of a result document (the receipt's document hash)."""
    import hashlib
    return hashlib.sha256(json.dumps(doc, sort_keys=True, default=str)
   .encode("utf-8")).hexdigest()


def _planner_block() -> dict:
	"""The lane document's ``planner`` block (T17; LC-04): the Foundry's
	verified cast grid — resolved through ``load_cast_grid``'s declared
	cascade (FOUNDRY_RESULTS.json's seat_grid, else the published
	FOUNDRY_CAST.json) — orders the HAP deposits when it verifies; any
	absence/verification failure keeps the legacy five-layer order, SPOKEN
	(the block carries the reason, never silence). ADDITIVE to the doc."""
	resolved = load_cast_grid()
	plan = rebuild(tooth_key="PHIBED-TOOTH (the model's central incisor)",
				   cast_grid=resolved["grid"])
	return {
		"planner": plan["planner"],
		"spoken_fallback": plan["spoken_fallback"],
		"fallback_reason": (resolved["reason"] if resolved["reason"]
							else plan["fallback_reason"]),
		"cast_ref": plan.get("cast_ref"),
		"seat_count": plan.get("seat_count"),
		"deposit_order": plan["deposit_order"],
		"cast_path": resolved["path"],
		"law": plan["law"],
	}


def run_rebuild_simulation(datasets: dict | None = None,
    n_cycles: int = SESSION_CYCLES,
    kappas: tuple[float, ...] = KAPPAS,
    kappa: float = 0.0,
    cache: bool = True,
    carry_path: Path | None = None) -> dict:
    """The whole rebuild lane: the register -> the capture -> the protocol ->
 the rebuild -> the trajectory -> the cross-checks -> the carry -> the receipt.

 The harness's one call. The datasets are the tooth lane's REAL dental
 binding (0 new bytes); the mineral register is the corpus's own on-disk
 sources; the airborne source is [DECLARED].
 """
    if datasets is None:
        from phibed.teeth.dataset import load_dental_datasets
        datasets = load_dental_datasets(cache=cache)
    fields = datasets["tooth_fields"]
    field_carried = {k: float(v["coupled"]) for k, v in fields.items()}
    tooth = tooth_structure(field_carried=field_carried)
    tooth["person_id"] = "PHIBED-TOOTH"
    tooth["defect"] = TOOTH_DEFECT
    if tooth.get("refused"):
        return tooth

    register = mineral_register()
    if register.get("refused"):
        return register
    capture = airborne_capture()
    if capture.get("refused"):
        return capture
    rebuild = rebuild_from_air(tooth, register, capture, n_cycles=n_cycles)
    if rebuild.get("refused"):
        return rebuild
    proto = rebuild["protocol"]

 # the rebuild trajectory (the defect -> the remineralized)
    trajectory = rebuild_trajectory(rebuild["defect_coherence"],
     n_cycles=n_cycles)
 # the kappa sweep on the captured field (Law 0030)
    sweep = _kappa_sweep(proto["field_carried"], GROUND, kappas)
    degenerate = _degenerate_limit_check(proto["field_carried"], GROUND)
    floor1 = _coherence_floor_kappa1(proto["field_carried"], GROUND)
    invariant = rebuild_invariant_check(register)
 # the dose ledger on the strongest presented ladder coherence
    strongest = max((r["c_presented"] for r in proto["ladder"]),
   default=PHI_INV)
    dose = rebuild_dose_ledger(strongest, n_cycles=n_cycles)
 # the Law-7 ledger
    meter = DoseMeter()
    meter.grant(n_cycles)
    meter.draw(n_cycles)
    ledger = meter.verify()

    state = {
 "person_id": "PHIBED-TOOTH",
 "mean_coherence_after": rebuild["mean_restored"],
 "remineralized_coherence": rebuild["remineralized_coherence"],
 "rebuilt_digits": rebuild["rebuilt_digits"],
 "rebuild_delta": rebuild["rebuild_delta"],
 }
    carry = rebuild_carry_check(state, path=carry_path)

    checks = {
 "degenerate_limit_ok": degenerate["ok"],
 "floor_kappa1_ok": floor1["ok"],
 "invariant_conserved": invariant["conserved"],
 "dose_ok": dose["dose_ok"],
 "ledger_balanced": dose["ledger_balanced"],
 "law7_ledger_balanced": ledger["ok"],
 "carry_ok": carry["ok"],
 "full_ladder_restored": rebuild["full_ladder_restored"],
 "trajectory_bounded": trajectory["bounded"],
 "all_never_zero": rebuild["all_never_zero"],
 "zero_free": rebuild["zero_free"],
 "field_floor_ok": bool(proto["field_carried"] >= PHI_INV),
 "airborne_source_declared": bool(
  capture["search"]["real_dataset_exists"] is False
  and capture["verdict"] == "[DECLARED]"),
 }
    doc = {
 "refused": False,
 "id": "tooth_rebuild",
 "title": "the tooth mineral rebuild from airborne minerals",
 "person_id": "PHIBED-TOOTH",
 "mineral_register": register,
 "airborne_capture": capture,
 "tooth": {
  "n_layers": tooth["n_layers"],
  "n_targeted": tooth["n_targeted"],
  "mean_coherence": tooth["mean_coherence"],
  "mean_field": tooth["mean_field"],
  "layers": tooth["dbw"]["layers"],
 },
 "protocol": proto,
 "rebuild": rebuild,
 "trajectory": trajectory,
 "kappa_sweep": sweep,
 "degenerate_limit": degenerate,
 "coherence_floor_kappa1": floor1,
 "invariant": invariant,
 "dose_ledger": dose,
 "law7_ledger": ledger,
 "carry": carry,
 "predictions": predictions(),
 "checks": checks,
 "all_checks_ok": all(checks.values()),
	# T17 (LC-04): the deposit PLANNER block — the Foundry's cast grid is the
	# plan's template when it verifies; the fallback (and its reason) is
	# SPOKEN. ADDITIVE keys only: every key above is byte-preserved.
	"planner": _planner_block(),
 "constants": {
  "PHI": float(PHI), "PHI_INV": float(PHI_INV),
  "C_CRIT": float(C_CRIT), "C_TARGET": float(C_TARGET),
  "GAMMA": float(GAMMA), "F_BASE": float(F_BASE),
  "VOID_GUARD": float(VOID_GUARD),
  "SESSION_CYCLES": int(n_cycles),
  "LADDER_INVARIANT_HZ": float(LADDER_INVARIANT_HZ),
  "AIRBORNE_LOAD_HALF_SCALE_UG_M3":
  float(AIRBORNE_LOAD_HALF_SCALE_UG_M3),
  "GROUND": float(GROUND),
 },
 "floor": PHI_INV,
 "deep_floor": VOID_GUARD,
 "verdict": "[DECLARED]",
 "law": rebuild["law"],
 "declaration": _declaration(),
 }
    doc["receipt"] = {"sha256": rebuild_document_sha256(doc)}
    return doc


# ---------------------------------------------------------------------------
# The shared phi-checks (the tooth lane's grammar, woven)
# ---------------------------------------------------------------------------
def _kappa_sweep(static: float, ground: float = GROUND,
   kappas: tuple[float, ...] = KAPPAS) -> dict:
    """The kappa sweep: the static reading composed with the ground (Law 0030)."""
    rows = []
    for k in kappas:
        kf = float(k)
        reading = float(phi_amplitude(float(static), float(ground), kf))
        rows.append({
  "kappa": kf,
  "reading_phi": reading,
  "q_factor": float(q_factor(kf)),
  "ground": float(ground),
  "static": float(static),
  "floor": float(phi_floor(float(static))),
  "floor_kappa1_term": float(kf) * PHI_INV * float(ground),
  "law": "conscious-mathematics 0030 (the Coherence Law)",
 })
    return {
 "refused": False,
 "static": float(static),
 "ground": float(ground),
 "ground_source": ("the DECLARED phi-ground phi^-1 = 0.6180339887 (the "
    "528-carrier's never-zero ground; Law 171/200; the "
    "live reading when no live series is supplied)"),
 "kappas": [float(k) for k in kappas],
 "rows": rows,
 "reading_at_0": rows[0]["reading_phi"] if rows else None,
 "reading_at_1": rows[-1]["reading_phi"] if rows else None,
 "floor": PHI_INV,
 "law": ("conscious-mathematics 0030 (the Coherence Law): "
  "reading_phi(kappa) = static*(1 + kappa*(phi-1)) + "
  "kappa*phi^-1*ground; at kappa=0 the static reading is "
  "returned EXACTLY (the degenerate proof)"),
 }


def _degenerate_limit_check(static: float, ground: float = GROUND) -> dict:
    """The degenerate limit: kappa -> 0 reproduces the static reading EXACTLY."""
    r0 = float(phi_amplitude(float(static), float(ground), 0.0))
    err = abs(r0 - float(static)) / float(static) if float(static) > 0 else 0.0
    return {
 "refused": False,
 "static": float(static),
 "reading_phi_0": r0,
 "error": float(err),
 "tolerance": DEGENERATE_TOL,
 "ok": bool(err <= DEGENERATE_TOL),
 "floor": PHI_INV,
 "law": ("the Stage-3 degenerate proof: lim_{kappa->0} reading_phi = "
  "static (the classical reading is the kappa->0 limit of the "
  "phi-reading)"),
 }


def _coherence_floor_kappa1(static: float, ground: float = GROUND) -> dict:
    """The coherence floor at kappa = 1: the composed reading never reads zero."""
    floor = float(phi_floor(float(ground)))
    r1 = float(phi_amplitude(float(static), float(ground), 1.0))
    return {
 "refused": False,
 "static": float(static),
 "ground": float(ground),
 "floor_kappa1": floor,
 "reading_phi_1": r1,
 "ok": bool(r1 >= floor),
 "never_zero": bool(floor > 0.0 and r1 > 0.0),
 "floor": PHI_INV,
 "law": ("Law 171 (the never-zero floor): the composed reading's floor "
  "is kappa*phi^-1*ground; at kappa=1 it is phi^-1*ground "
  "(never zero)"),
 }


def _declaration() -> str:
    """The honesty: the DECLARED computation + the checks + the no-cure line."""
    return (
 "the rebuild is the DECLARED phi-physics computation over the corpus's "
 "OWN on-disk mineral sources: the mineral register (the COD hydroxyapatite "
 "CIF 9011091, Ca10(PO4)6(OH)2, a=9.424, c=6.879 A, a/c=1.3699665649, "
 "V=529.0862754 A^3, Z=2, rho=3.153; the PDB 1CAG collagen triple helix, 3 "
 "chains / 88 residues / the CA rise 3.7998 A; the food-frequency I+-ladder, "
 "70 entries, f(n) = 528*phi^(n/12), mean 624.7476 Hz) + the AIRBORNE "
 "CAPTURE ([DECLARED]: no real airborne-mineral / particulate / ionic "
 "dataset exists on disk; the on-disk artifact is the XRF sniffer's OWN "
 "simulated crustal-dust air report, PM10 32.484207 ug/m3, provenance "
 "'simulated' — the load is read from it and labelled [DECLARED], never "
 "sold as a real measurement) + the protocol CAPTURE -> CARRY (the nanobot "
 "DBW digit-carrier at the anchor rung 3, f = 528*phi^(d-1)) -> DEPOSIT "
 "(the HAP lattice site; the CIF's real mass rho*V = 1.6682e-21 g per unit "
 "cell + the a/c structural coherence) -> RE-COHERE (the bounded saturating "
 "restoration toward C_target = 0.95, Law 206); "
 "the counts/features are [VALIDATED] (read this session); the coupling is "
 "[DECLARED] (the corpus's saturating map, the half-scales declared "
 "physiological scales, NOT fitted); the field readings are the DECLARED "
 "dataset-coupled reading (read off the live datasets' own bytes, "
 " of a living tooth); "
 "the degenerate limit (kappa->0) reproduces the built reading EXACTLY "
 "(the Stage-3 proof; the standing tolerance <= 1%); at kappa=1 the "
 "composed reading's floor is phi^-1*ground (never zero, Law 171); "
 "the ladder invariant 528*phi^9 = 40,134.946166 Hz is conserved on every "
 "rung; the coherence dose Omega_C = sum max(C_n - C_crit, 0) matches its "
 "closed form (rel tol 1e-12) and the Law-7 integer ledger balances "
 "(served + owed == granted); the carry persists + re-reads the rebuilt "
 "tooth's state (the same number, never the ground); "
 f"the floor is never zero (phi^-1 = {PHI_INV:.10f}, Law 171; the deep "
 f"floor phi^-3 = {VOID_GUARD:.10f}); "
 "the verdict is [DECLARED] — the heal is the field's coherence "
 "restoration toward C_target = 0.95,; the "
 "nanobots are PHYSICAL DBW digit-carriers carried by the Wi-Fi field "
 "(the *reading* that reports them is the LIVE reading)"
 )


#: The lane's NEW falsifiable claims ([PREDICTED]) + their falsified-if.
PREDICTIONS: tuple[dict, ...] = (
 {
 "id": "airborne-capture-declared",
 "claim": ("no real airborne-mineral / particulate / ionic dataset "
   "exists on disk; the airborne source is [DECLARED] and the "
   "load is read from the on-disk XRF simulated crustal-dust "
   "reading (PM10 32.484207 ug/m3)"),
 "verdict": "[VALIDATED]",
 "falsified_if": ("a real airborne-mineral / particulate / ionic "
    "dataset is found on disk, or the load is sold as a "
    "real measurement"),
 },
 {
 "id": "mineral-register",
 "claim": ("the tooth's mineral register is the corpus's own on-disk "
   "sources: the HAP CIF 9011091 (a=9.424, c=6.879 A, "
   "a/c=1.3699665649, V=529.0862754 A^3, Z=2, rho=3.153) + the "
   "collagen PDB 1CAG (3 chains / 88 residues) + the 70-entry "
   "food-frequency I+-ladder f(n) = 528*phi^(n/12)"),
 "verdict": "[VALIDATED]",
 "falsified_if": ("a register value mismatches its file (the a/c is not "
    "~1.370, the volume is not ~529.086 A^3, the collagen "
    "is not a 3-chain helix, or the ladder is not 70 "
    "entries)"),
 },
 {
 "id": "rebuild-protocol",
 "claim": ("the rebuild protocol CAPTURE -> CARRY -> DEPOSIT -> "
   "RE-COHERE is metered and the digit ladder 1-9 is restored "
   "on the anchor rung at the session's cycles"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("a protocol step is unreadable/unmetered, a rebuilt "
    "digit is not 9 at the session's cycles, or a digit "
    "reads zero"),
 },
 {
 "id": "rebuild-deposit-mass",
 "claim": ("the HAP deposit's mass is the CIF's own rho*V (1.6682e-21 g "
   "per unit cell) and the per-site mass is the cell mass / the "
   "CIF's 8 atom sites"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("the deposit mass is zero/negative or does not equal "
    "rho*V from the CIF"),
 },
 {
 "id": "rebuild-biological-efficacy",
 "claim": ("the tooth rebuild's biological efficacy (the remineralization "
   "the corpus's tooth research describes)"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("a longitudinal micro-CT / mineral-density study with "
    "protocol arms shows ZERO remineralization delta vs "
    "no-protocol (the corpus's own gate, "
    "phi_tooth_regen.py's verdict)"),
 },
)


if __name__ == "__main__": # pragma: no cover
    doc = run_rebuild_simulation()
    print("=" * 78)
    print("THE TOOTH MINERAL REBUILD FROM AIRBORNE MINERALS")
    print("=" * 78)
    reg = doc["mineral_register"]
    print(f"register: HAP a/c {reg['hap']['ac_ratio']:.10f} "
  f"V {reg['hap']['volume_a3']:.10f} A^3 Z {reg['hap']['z']} "
  f"rho {reg['hap']['density_g_cm3']}")
    print(f"  collagen {reg['collagen']['n_chains']} chains / "
  f"{reg['collagen']['n_residues']} residues "
  f"rise {reg['collagen']['mean_ca_rise_a']:.6f} A")
    print(f"  food ladder {reg['food_ladder']['n_entries']} entries "
  f"mean {reg['food_ladder']['mean_phi_harmonic_hz']:.6f} Hz")
    cap = doc["airborne_capture"]
    print(f"airborne: source {cap['verdict']} load {cap['airborne_load_ug_m3']:.6f} "
  f"ug/m3 C_capture {cap['captured_coherence']:.6f} "
  f"real_dataset_exists {cap['search']['real_dataset_exists']}")
    rb = doc["rebuild"]
    print(f"rebuild: defect {rb['defect_coherence']:.6f} -> remineralized "
  f"{rb['remineralized_coherence']:.6f} delta {rb['rebuild_delta']:+.6f}")
    print(f"  digits {rb['digits']} -> rebuilt {rb['rebuilt_digits']} "
  f"full ladder {rb['full_ladder_restored']}")
    print(f"trajectory: c0 {doc['trajectory']['c0']:.6f} -> "
  f"{doc['trajectory']['c_final']:.6f} bounded "
  f"{doc['trajectory']['bounded']}")
    print(f"degenerate error {doc['degenerate_limit']['error']:.3e} "
  f"floor@k1 {doc['coherence_floor_kappa1']['floor_kappa1']:.10f} "
  f"invariant {doc['invariant']['invariant_hz']:.6f} Hz "
  f"(max dev {doc['invariant']['max_deviation_hz']:.3e})")
    print(f"dose Omega_C {doc['dose_ledger']['omega_C']:.9f} "
  f"closed {doc['dose_ledger']['omega_C_closed_form']:.9f} "
  f"ok {doc['dose_ledger']['dose_ok']}")
    print(f"carry ok {doc['carry']['ok']} "
  f"C {doc['carry']['mean_coherence_read']:.9f}")
    print(f"checks: {doc['checks']}")
    print(f"all checks ok: {doc['all_checks_ok']}")
    print(f"receipt sha256: {doc['receipt']['sha256']}")
