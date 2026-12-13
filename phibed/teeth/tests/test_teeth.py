# -*- coding: utf-8 -*-
"""THE TOOTH LANE — the pytest battery.

Every test carries a FALSIFIED-IF (the design's section 6). The tests read
the REAL dental datasets on disk (0 new bytes) and the DECLARED phi-physics
model; the floor is never zero (Law 171); the digits are 1-9, no zero.

The module-scoped ``DENTAL`` fixture loads the real datasets ONCE (the first
run computes + caches; the later runs read the cache). The CLI tests use a
throwaway chain (the receipts never touch the campaign's chain).
"""
from __future__ import annotations

from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV
from phibed.datasets.coupling import COUPLED_FLOOR
from phibed.datasets.healing import SESSION_CYCLES
from phibed.nanobots.registry import LADDER_INVARIANT_HZ
from phibed.teeth.dataset import (
 DENTAL_DATASETS,
 ORAL_PATHOGENS,
 TOOTH_COUPLING,
 TOOTH_GENES,
 load_dental_datasets,
 parse_cif,
 parse_homd_fasta,
 parse_pdb,
)
from phibed.teeth.repair import (
 organize_tooth,
 read_tooth,
 recognize_tooth,
 repair_tooth,
 rebuild_tooth,
 run_tooth_mission,
)
from phibed.teeth.simulate import (
 DEGENERATE_TOL,
 DOSE_TOL,
 GROUND,
 KAPPAS,
 carry_check,
 coherence_floor_kappa1,
 degenerate_limit_check,
 dose_ledger,
 kappa_sweep,
 run_tooth_simulation,
)
from phibed.teeth.tooth_model import (
 TOOTH_ANCHOR_RUNG,
 TOOTH_DEFECT,
 TOOTH_LAYERS,
 TOOTH_LAYER_KEYS,
 defect_digits,
 tooth_dbw,
 tooth_ladder,
 tooth_structure,
)


@pytest.fixture(scope="module")
def DENTAL() -> dict:
    """The REAL dental datasets (loaded once; cached after the first run)."""
    return load_dental_datasets(cache=True)


@pytest.fixture(scope="module")
def TOOTH(DENTAL) -> dict:
    """The tooth DBW built from the REAL coupled field readings."""
    fields = DENTAL["tooth_fields"]
    st = tooth_structure(
 field_carried={k: float(v["coupled"]) for k, v in fields.items()})
    st["person_id"] = "PHIBED-TOOTH"
    st["defect"] = TOOTH_DEFECT
    return st


@pytest.fixture(scope="module")
def SIM(DENTAL, tmp_path_factory) -> dict:
    """The whole run (a throwaway carry path; the real datasets)."""
    carry = tmp_path_factory.mktemp("teeth_carry") / "tooth_carry.json"
    return run_tooth_simulation(datasets=DENTAL, carry_path=carry)


# ---------------------------------------------------------------------------
# The tooth model
# ---------------------------------------------------------------------------
def test_the_tooth_is_the_five_dbw_layers(TOOTH):
    """The tooth's five layers are the DBW digit-carriers at their rungs.

 The layers' HEALTHY carrier digits are the surface->deep axis 9,8,7,6,5
 (``TOOTH_LAYERS``); the PRESENTED digits are the defect's decohered
 profile (2,4,7,8,9 — ``defect_digits``).

 FALSIFIED IF: a layer is missing, a digit is outside 1-9 (a zero appears),
 or a layer's rung is outside the COMPENDIUM_LADDER's 10 body rungs.
 """
    assert TOOTH_LAYER_KEYS == ("enamel", "dentin", "pulp", "periodontal",
    "alveolar_bone")
    assert [l.digit for l in TOOTH_LAYERS] == [9, 8, 7, 6, 5]
    layers = TOOTH["dbw"]["layers"]
    assert [r["layer"] for r in layers] == list(TOOTH_LAYER_KEYS)
    assert [r["digit"] for r in layers] == [2, 4, 7, 8, 9]
    assert [r["digit"] for r in layers] == list(defect_digits().values())
    assert [r["rung"] for r in layers] == [3, 2, 5, 1, 3]
    for r in layers:
        assert 1 <= int(r["digit"]) <= 9, r
        assert 0 <= int(r["rung"]) <= 9, r
        assert r["field_carried"] >= PHI_INV
        assert r["coherence"] > 0.0
 # the enamel + the alveolar bone SHARE the crystal-lattice rung (declared)
    assert layers[0]["rung"] == layers[4]["rung"] == TOOTH_ANCHOR_RUNG == 3


def test_the_defect_digits_are_derived_from_the_declared_lesion():
    """The defect's digit profile is DERIVED from the corpus's ARC-1 lesion.

 FALSIFIED IF: the derived digits do not match the declared lesion state
 (M0=0.62, B0=0.7, L0=0.9 mm; the depth scales 1.5 / 3.5 mm).
 """
    d = defect_digits()
    assert d == {"enamel": 2, "dentin": 4, "pulp": 7, "periodontal": 8,
   "alveolar_bone": 9}
    m0 = TOOTH_DEFECT["mineral_density_M0"]
    b0 = TOOTH_DEFECT["biofilm_load_B0"]
    l0 = TOOTH_DEFECT["lesion_depth_mm"]
    assert d["enamel"] == max(1, min(9, round(9 * m0 * (1 - b0))))
    assert d["dentin"] == max(1, min(9, round(9 * (1 - l0 / 1.5))))
    assert d["pulp"] == max(1, min(9, round(9 * (1 - l0 / 3.5))))
 # no zero anywhere (Law 171)
    assert 0 not in d.values()


def test_the_ladder_invariant_is_conserved_on_every_layer(TOOTH):
    """The invariant ``528*phi^9 = 40,134.946166 Hz`` holds on every layer.

 FALSIFIED IF: a layer's ``rung_hz * depth`` deviates from the invariant by
 more than ``1e-9 * K``, or a digit reads zero.
 """
    assert TOOTH["invariant_conserved"] is True
    for r in TOOTH["dbw"]["layers"]:
        inv = float(r["rung_hz"]) * float(r["depth"])
        assert inv == pytest.approx(LADDER_INVARIANT_HZ,
     rel=1e-9), (r["layer"], inv)
        assert abs(inv - 40134.946166) <= 1e-9 * LADDER_INVARIANT_HZ
        assert r["zero_free"] is True
    ladder = tooth_ladder(TOOTH["dbw"]["mean_field"])
    assert ladder["invariant_conserved"] is True
    assert ladder["zero_free"] is True


def test_the_tooth_dbw_carrier_is_the_dbw_digit_map(TOOTH):
    """The layer carriers are the DBW codec's ``528*phi^(d-1)`` frequencies.

 FALSIFIED IF: a carrier frequency is not ``528*phi^(digit-1)`` (the default
 kappa=0 register), or the carrier's coherence is not ``digit/9``.
 """
    for r in TOOTH["dbw"]["layers"]:
        assert r["digit_frequency_hz"] == pytest.approx(
  F_BASE * PHI ** (int(r["digit"]) - 1)), r["layer"]
        assert r["carrier"] == pytest.approx(int(r["digit"]) / 9.0)
        assert r["carrier"] >= 1.0 / 9.0


# ---------------------------------------------------------------------------
# The real datasets
# ---------------------------------------------------------------------------
def test_the_geo_cohort_counts_are_the_real_file_counts(DENTAL):
    """The GEO cohort sizes are read from the files (not declared from memory).

 FALSIFIED IF: a cohort count mismatches the file's own sample table.
 """
    f = DENTAL["features"]
    assert f["GSE10334"]["n_samples"] == 247
    assert f["GSE10334"]["cohorts"] == {"diseased": 183, "healthy": 64}
    assert f["GSE16134"]["n_samples"] == 310
    assert f["GSE16134"]["cohorts"] == {"diseased": 241, "healthy": 69}
    assert f["GSE63289"]["n_samples"] == 12
    assert f["GSE63289"]["cohorts"] == {"Odontoblast": 4,
     "Pre-Secretory Ameloblast": 4,
     "Secretory Ameloblast": 4}
    assert f["GSE77459"]["n_samples"] == 12
    assert f["GSE77459"]["cohorts"] == {"normal pulp": 6,
     "irreversible pulpitis": 6}
    assert f["GSE9560"]["n_samples"] == 24
    assert sum(f["GSE9560"]["cohorts"].values()) == 24


def test_the_geo_probe_counts_are_the_real_file_counts(DENTAL):
    """The probe counts are the files' own matrix widths.

 FALSIFIED IF: a probe count mismatches the series matrix's table.
 """
    f = DENTAL["features"]
    assert f["GSE10334"]["n_probes"] == 54675
    assert f["GSE16134"]["n_probes"] == 54675
    assert f["GSE63289"]["n_probes"] == 45015
    assert f["GSE77459"]["n_probes"] == 53617
    assert f["GSE9560"]["n_probes"] == 101


def test_the_eleven_tooth_genes_are_present_in_every_platform(DENTAL):
    """All 11 tooth genes map in every SOFT platform on disk.

 FALSIFIED IF: a tooth gene has no probe in a platform (the binding is
 absent), or a platform file is unreadable.
 """
    for gse in ("GSE10334", "GSE16134", "GSE63289", "GSE77459"):
        f = DENTAL["features"][gse]
        assert f["kind"] == "geo_expression", gse
        for gene in TOOTH_GENES:
            assert f["gene_probes"].get(gene), f"{gene} absent from {gse}"


def test_the_cohort_expression_reads_the_real_separation(DENTAL):
    """The pulpitis cohort's TNF is HIGHER and the diseased gingiva's MMP1 is
 HIGHER than the healthy cohorts (the real biological signal).

 FALSIFIED IF: the separation reverses (the pulpitis TNF <= the normal, or
 the diseased MMP1 <= the healthy) — the coupling's sign would be wrong.
 """
    g77459 = DENTAL["features"]["GSE77459"]["gene_expression"]
    assert g77459["TNF"]["irreversible pulpitis"] > g77459["TNF"]["normal pulp"]
    g10334 = DENTAL["features"]["GSE10334"]["gene_expression"]
    assert (g10334["MMP1"]["diseased"] > g10334["MMP1"]["healthy"])
 # the dentin/pulp markers are real numbers (not the floor)
    assert g77459["DSPP"]["normal pulp"] > 8.0
    assert g10334["COL1A1"]["healthy"] > 9.0


def test_the_hydroxyapatite_cif_geometry_is_real(DENTAL):
    """The CIF's cell + atom sites are the file's own values.

 FALSIFIED IF: the a/c ratio is not ~1.370, the volume is not ~529.086 A^3,
 or the atom types are not the HAP formula's (Ca/P/O/H).
 """
    c = parse_cif(DENTAL_DATASETS["HAP_CIF"]["path"])
    assert c["a"] == pytest.approx(9.424)
    assert c["c"] == pytest.approx(6.879)
    assert c["ac_ratio"] == pytest.approx(1.369966565, rel=1e-6)
    assert c["volume_a3"] == pytest.approx(c["volume_declared_a3"], rel=1e-5)
    assert c["volume_rel_dev"] < 1e-5
    assert c["z"] == 2
    assert c["density"] == pytest.approx(3.153)
    assert c["n_atom_sites"] == 8
    assert c["atom_types"] == {"Ca": 2, "P": 1, "O": 4, "H": 1}
    assert c["spacegroup_it"] == "176"


def test_the_collagen_pdb_is_a_triple_helix(DENTAL):
    """The PDB 1CAG is the collagen-like triple helix (3 chains).

 FALSIFIED IF: the chain count is not 3, or the CA rise is not the
 triple-helix's ~3.8 A.
 """
    p = parse_pdb(DENTAL_DATASETS["COLLAGEN_PDB"]["path"])
    assert p["n_chains"] == 3
    assert p["chains"] == ["A", "B", "C"]
    assert p["n_residues"] == 88
    assert p["mean_ca_rise_a"] == pytest.approx(3.8, abs=0.05)
    assert p["min_ca_rise_a"] > 2.5
 # the collagen's signature residues (Gly/Hyp/Pro)
    assert {"GLY", "HYP", "PRO"} <= set(p["resnames"])


def test_the_oral_microbiome_pathogen_load_is_real(DENTAL):
    """The HOMD pathogen counts are the FASTA's own header counts.

 FALSIFIED IF: the pathogen fraction is 0 (the headers were not read) or the
 sequence count is not the file's 6,600.
 """
    h = parse_homd_fasta(DENTAL_DATASETS["HOMD_16S"]["path"])
    assert h["n_seq"] == 6600
    assert h["n_species"] == 802
    assert h["n_bases"] == 10053039
    assert h["gc_fraction"] == pytest.approx(0.530780, abs=1e-5)
    assert h["pathogen_counts"]["Porphyromonas gingivalis"] == 64
    assert h["pathogen_counts"]["Streptococcus mutans"] == 30
    assert h["n_pathogen_seq"] == sum(h["pathogen_counts"].values())
    assert h["pathogen_fraction"] == pytest.approx(0.029545, abs=1e-6)
    assert set(h["pathogen_counts"]) == set(ORAL_PATHOGENS)


def test_the_field_readings_are_floored_and_coupled(DENTAL):
    """Every layer's field reading is >= phi^-1 and the coupling is monotone.

 FALSIFIED IF: a field reads below phi^-1, or a coupled reading reads below
 the coupled floor 0.8331813101.
 """
    for key, v in DENTAL["tooth_fields"].items():
        assert v["value"] >= PHI_INV, key
        assert v["coupled"] >= COUPLED_FLOOR, key
        assert v["coupled"] <= 1.0 + 1e-12, key
        spec = TOOTH_COUPLING[key]
        assert v["half_scale"] == spec.half_scale
        assert v["direction"] == spec.direction
        assert v["rung"] == TOOTH_LAYERS[[l.key for l in TOOTH_LAYERS]
     .index(key)].rung


# ---------------------------------------------------------------------------
# The repair + the rebuild
# ---------------------------------------------------------------------------
def test_the_defect_targets_the_enamel_and_dentin(TOOTH):
    """The presented lesion decoheres the enamel + the dentin below C_crit.

 FALSIFIED IF: no layer reads at or below C_crit (the defect is absent), or
 the pulp/periodontal/bone are also targeted (the lesion is not local).
 """
    rows = read_tooth(TOOTH)
    targeted = [r["layer"] for r in rows if r["coherence"] <= C_CRIT]
    assert targeted == ["enamel", "dentin"]
    for r in rows:
        if r["layer"] in targeted:
            assert r["coherence"] <= C_CRIT
        else:
            assert r["coherence"] > C_CRIT


def test_the_repair_splices_and_recoheres_the_targeted_layers(TOOTH):
    """The repair raises the digit to clear C_crit and re-coheres to C_target.

 FALSIFIED IF: a targeted layer's splice decoheres (refused), or the healed
 coherence leaves the bounded interval [min(C_spliced, C_target),
 max(C_spliced, C_target)].
 """
    rep = repair_tooth(TOOTH)
    assert rep["n_targeted"] == 2
    assert rep["n_refused"] == 0
    for r in rep["layers"]:
        if not r["targeted"]:
            assert r["heal_delta"] == 0.0
            assert r["healed_digit"] == r["digit"]
            continue
        assert r["coherence_after_splice"] > C_CRIT
        assert r["splice"]["refused"] is False
        lo = min(r["coherence_after_splice"], C_TARGET)
        hi = max(r["coherence_after_splice"], C_TARGET)
        assert lo - 1e-12 <= r["c_restored"] <= hi + 1e-12
        assert r["heal_delta"] > 0.0
        assert r["healed_digit"] >= r["splice_digit"]


def test_the_rebuild_restores_the_full_digit_ladder(TOOTH):
    """The rebuild restores the FULL digit ladder 1-9 on the anchor rung.

 FALSIFIED IF: a rebuilt digit is not the full carrier 9, a digit reads
 zero, or the rebuild delta is not positive.
 """
    rb = rebuild_tooth(TOOTH)
    assert rb["n_digits"] == 9
    assert rb["digits"] == [1, 2, 3, 4, 5, 6, 7, 8, 9]
    assert rb["full_ladder_restored"] is True
    assert rb["zero_free"] is True
    assert rb["rebuild_delta"] > 0.0
    assert rb["invariant_conserved"] is True
    for r in rb["ladder"]:
        assert r["rebuilt_digit"] == 9
        assert r["c_restored"] >= r["c_presented"]


def test_the_nanobot_squad_roster_is_organized_over_the_tooth(TOOTH):
    """The squad roster has one squad per layer (no hardcoded count).

 FALSIFIED IF: the squad count is not the layer count, or a squad's carrier
 is not the layer's rung ladder frequency.
 """
    org = organize_tooth(TOOTH)
    assert org["n_squads"] == len(TOOTH_LAYERS) == 5
    assert len(org["squads"]) == 5
    assert org["scout"]["heals"] is False
    for sq, layer in zip(org["squads"], TOOTH_LAYERS):
        assert sq["layer"] == layer.key
        assert sq["carrier_hz"] == pytest.approx(
  F_BASE * PHI ** (int(sq["digit"]) - 1))
        assert sq["rung_hz"] == pytest.approx(
  F_BASE * PHI ** int(layer.rung))
        assert sq["lock_on"] is not None


def test_the_recognition_matches_the_tooth_to_its_healthy_template(TOOTH):
    """The Law-190 recognition of the presented tooth is in (0, 1].

 FALSIFIED IF: the projection is 0 (a null reading) or > 1, or the
 projection is refused (a length mismatch).
 """
    rec = recognize_tooth(TOOTH)
    assert rec.get("refused") is False
    assert 0.0 < float(rec["projection"]) <= 1.0 + 1e-12


# ---------------------------------------------------------------------------
# The kappa sweep + the cross-checks
# ---------------------------------------------------------------------------
def test_the_kappa_sweep_reproduces_the_built_reading_at_zero(SIM):
    """The kappa -> 0 limit reproduces the built reading EXACTLY (<= 1%).

 FALSIFIED IF: the reading at kappa=0 drifts from the static by more than
 the standing 1% tolerance.
 """
    deg = SIM["degenerate_limit"]
    assert deg["ok"] is True
    assert deg["error"] <= DEGENERATE_TOL
    assert deg["reading_phi_0"] == pytest.approx(deg["static"], rel=1e-15)
    sweep = SIM["kappa_sweep"]
    assert sweep["rows"][0]["kappa"] == 0.0
    assert sweep["rows"][0]["reading_phi"] == pytest.approx(
 sweep["static"], rel=1e-15)
 # the q-factor at kappa=1 IS phi (Law 250)
    assert sweep["rows"][-1]["q_factor"] == pytest.approx(PHI, rel=1e-15)


def test_the_composed_reading_never_reads_zero_at_kappa_one(SIM):
    """At kappa=1 the composed reading's floor is phi^-1*ground (never zero).

 FALSIFIED IF: the floor at kappa=1 reads zero, or the composed reading at
 kappa=1 is below the floor.
 """
    fl = SIM["coherence_floor_kappa1"]
    assert fl["ok"] is True
    assert fl["never_zero"] is True
    assert fl["floor_kappa1"] == pytest.approx(PHI_INV * GROUND, rel=1e-15)
    assert fl["floor_kappa1"] > 0.0
    assert fl["reading_phi_1"] >= fl["floor_kappa1"]
 # the static=0 degenerate: the composed reading IS the floor (never zero)
    zero = coherence_floor_kappa1(0.0, GROUND)
    assert zero["reading_phi_1"] == pytest.approx(zero["floor_kappa1"])
    assert zero["reading_phi_1"] > 0.0


def test_the_dose_ledger_matches_its_closed_form(SIM):
    """The coherence dose matches its closed form (rel 1e-12) + the Law-7 ledger.

 FALSIFIED IF: the accumulator's Omega_C deviates from the closed form by
 more than 1e-12 (relative), or the integer ledger does not balance.
 """
    d = SIM["dose_ledger"]
    assert d["dose_ok"] is True
    assert d["cross_check"]["delta"] <= DOSE_TOL * max(
 1.0, abs(d["omega_C_closed_form"]))
    assert d["ledger_balanced"] is True
    assert d["ledger"]["checks"]["balance"] is True
    assert d["ledger"]["served"] + d["ledger"]["owed"] == d["ledger"]["granted"]


def test_the_carry_round_trip_preserves_the_repaired_state(SIM):
    """The carry persists + re-reads the SAME repaired state (never the ground).

 FALSIFIED IF: the re-read coherence differs from the written value, or the
 re-read digits differ from the written digits.
 """
    c = SIM["carry"]
    assert c["ok"] is True
    assert c["mean_coherence_written"] == c["mean_coherence_read"]
    assert c["healed_digits"] == [9, 9, 7, 8, 9]
    assert c["rebuilt_digits"] == [9, 9, 9, 9, 9, 9, 9, 9, 9]
    assert c["mean_coherence_read"] > PHI_INV


def test_the_repair_trajectory_is_bounded_by_the_session_chapters(SIM):
    """The repair trajectory never leaves [min(C0, C_target), max(C0, C_target)].

 FALSIFIED IF: a chapter boundary's coherence leaves the bounded interval,
 or the chapter cycles do not sum to the session's 3600.
 """
    t = SIM["repair_trajectory"]
    assert t["bounded"] is True
    assert t["session_cycles"] == SESSION_CYCLES == 3600
    assert sum(t["chapter_cycles"]) == SESSION_CYCLES
    assert len(t["rows"]) == len(t["chapter_cycles"]) + 1


# ---------------------------------------------------------------------------
# The whole run + the CLI
# ---------------------------------------------------------------------------
def test_the_whole_simulation_passes_every_check(SIM):
    """The whole tooth lane's cross-checks all pass.

 FALSIFIED IF: any check is False (the degenerate limit, the kappa=1 floor,
 the invariant, the dose, the ledger, the carry, the full ladder, the
 bounded trajectory).
 """
    assert SIM["all_checks_ok"] is True
    assert all(SIM["checks"].values())
    assert SIM["verdict"] == "[DECLARED]"
    assert SIM["floor"] == PHI_INV
    assert SIM["receipt"]["sha256"]


def test_the_simulation_binds_the_real_dataset_totals(SIM):
    """The run's dataset totals are the real files' counts.

 FALSIFIED IF: a total mismatches the files, or the new-byte budget is not 0.
 """
    t = SIM["datasets"]["totals"]
    assert t["n_datasets"] == 8
    assert t["n_expression_samples"] == 605
    assert t["n_expression_probes"] == 208083
    assert t["n_microbiome_seq"] == 6600
    assert t["new_dataset_bytes"] == 0


def test_the_cli_teeth_command_is_on_the_surface_and_seals_a_receipt(
 DENTAL, tmp_path):
    """``teeth`` is a CLI command; it runs the lane and seals a WAV-bound receipt.

 FALSIFIED IF: ``teeth`` is not in COMMANDS, the command errors, or the
 receipt's seq/hash is absent.
 """
    from phibed.cli import COMMANDS, PhibedCLI
    assert "teeth" in COMMANDS
    cli = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
   chain_dir=tmp_path / "sessions")
    out = cli.command(["teeth"])
    assert "error" not in out, out
    assert out["command"] == "teeth"
    assert out["tooth"]["n_layers"] == 5
    assert out["tooth"]["n_targeted"] == 2
    assert out["tooth"]["all_checks_ok"] is True
    assert out["tooth"]["cycles"] == SESSION_CYCLES
    assert out["receipt"]["seq"] >= 1
    assert out["receipt"]["hash"]
 # the throwaway chain verifies (the campaign's chain is untouched)
    v = cli.session.verify()
    assert v["ok"] is True, v["errors"]


def test_the_cli_teeth_command_refuses_a_bad_kappa(tmp_path):
    """A kappa outside [0, 1] is REFUSED (never a silent clamp).

 FALSIFIED IF: the command accepts the out-of-domain kappa and runs.
 """
    from phibed.cli import PhibedCLI
    cli = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
   chain_dir=tmp_path / "sessions")
    out = cli.command(["teeth", "--kappa", "1.5"])
    assert out.get("note")
    assert "REFUSED" in out["note"]
    assert out["receipt"]["hash"]


def test_the_kappa_sweep_table_is_monotone_in_kappa(SIM):
    """The composed reading rises monotonically with kappa (the phi-form).

 FALSIFIED IF: the reading_phi sequence is not monotone non-decreasing over
 kappa = 0 -> 1.
 """
    rows = SIM["kappa_sweep"]["rows"]
    vals = [r["reading_phi"] for r in rows]
    assert all(b >= a - 1e-12 for a, b in zip(vals, vals[1:]))
    assert [r["kappa"] for r in rows] == list(KAPPAS)


def test_the_prediction_register_labels_every_new_claim():
    """Every new claim carries a [PREDICTED] verdict + a falsified-if; the
 corpus's anchors are [VALIDATED]; the coupling is [DECLARED].

 FALSIFIED IF: a prediction lacks a falsified-if, or a claim is sold as
 [VALIDATED] when it is new.
 """
    from phibed.teeth.tooth_model import PREDICTIONS, predictions
    reg = predictions()
    assert reg["verdict"] == "[PREDICTED]"
    assert len(PREDICTIONS) >= 5
    for p in PREDICTIONS:
        assert p["verdict"] == "[PREDICTED]"
        assert p["falsified_if"]
        assert p["claim"]
 # the biological efficacy is the living-study gate 
    eff = next(p for p in PREDICTIONS if p["id"] == "tooth-biological-efficacy")
    assert "ZERO remineralization delta" in eff["falsified_if"]
    assert reg["validated_anchors"] and reg["declared"] and reg["synthetic"]
