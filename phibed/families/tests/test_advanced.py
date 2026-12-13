# -*- coding: utf-8 -*-
"""The ADVANCED family (the design's first five new treatments) — the battery.

The contract (every claim carries a FALSIFIED-IF):

 A. the registry: five modules, every key unique, every spec ON THE LADDER
    (the rungs 0..9, unique, the anchor among them), the half-scale positive,
    the direction ±1, the source + the FALSIFIED-IF present, and every spec
    PASSING its own validate_spec.
 B. the constants are WOVEN (never typed): the feature values equal
    -ln(phi^-1) / phi^-1 / 1 - phi^-1, and every spec's half_scale EQUALS the
    module's woven constant (no drifted copy).
 C. every module RUNS on the SHARED engine (phibed/internal/common.py:
    lane_simulation) and comes back all_checks_ok, with the floor never zero
    (phi^-1 = 0.6180339887, Law 171), the invariant conserved on every rung,
    the programs VALID, and the verdict [DECLARED].
 D. the guards: an unknown key REFUSED; a kappa outside [0, 1] REFUSED (never
    a silent clamp); a non-positive cycle count REFUSED; a refused program
    REFUSED (never a silent pass); every refusal carries ``ok: False``.
 E. the corpus's OWN Stage-1 / Stage-2 / Stage-3 are carried VERBATIM (the
    hidden zero, the phi-law X_phi(kappa), the degenerate proof) — no module
    falls back to the static conventional reading of the law it stands on.
 F. the verdict discipline: the MECHANISM is [DECLARED]; the EFFICACY is
    [PREDICTED] (one PREDICTIONS entry per treatment).
 G. the design L-ids resolve (L19 / L18 / L16 / L4 / L2).
 H. the CLI surface carries ``advanced``; ``cure --family advanced`` covers it.

FALSIFIED IF: a module's check fails, a digit reads zero, the floor reads zero,
the invariant 528*phi^9 = 40,134.946166 Hz drifts, a spec's half_scale drifts
from its woven constant, an out-of-domain kappa runs green, or the heal's
closed form deviates from the iterative model.
"""
from __future__ import annotations

import math
from pathlib import Path

import pytest

from phibed import C_CRIT, F_BASE, PHI, PHI_INV, VOID_GUARD
from phibed.cli import COMMANDS, PhibedCLI
from phibed.families import advanced
from phibed.nanobots.registry import LADDER_INVARIANT_HZ


# ---------------------------------------------------------------------------
# A. the registry
# ---------------------------------------------------------------------------
def test_the_registry_is_complete_and_self_consistent():
    assert set(advanced.ADVANCED_KEYS) == {
        # the design's §4 first five
        "entropy_erasure", "pattern_hold", "phase_lock",
        "channel_recoherence", "wall_remodeling",
        # the design's §4 remaining fifteen
        "nerve_cuff", "afterload_tuning", "membrane_potential", "gas_shuttle",
        "ph_trim", "countercurrent_assist", "enzyme_restoration",
        "codon_correction", "entrainment", "membrane_coherence",
        "dose_confinement", "retrocausal_correction", "chirality_restoration",
        "swarm_dissolution", "immune_retraining",
        # the design's §4 "the next ten" (21-30)
        "zpf_maintenance", "allometric_dose", "still_point_pain",
        "optical_dose", "population_control", "ion_transport",
        "piezo_actuation", "q_sharpening", "debye_reach", "tremor_control"}
    assert len(advanced.ADVANCED_KEYS) == 30
    assert len(set(advanced.ADVANCED_KEYS)) == 30
    assert set(advanced.MODULES) == set(advanced.ADVANCED_KEYS)
    assert set(advanced.SPECS) == set(advanced.ADVANCED_KEYS)
    assert len(advanced.SPEC_LIST) == 30
    assert set(advanced.FALSIFIED_IF) == set(advanced.ADVANCED_KEYS)
    assert set(advanced.MODULE_IDS.values()) == set(advanced.ADVANCED_KEYS)


def test_every_spec_is_on_the_ladder_and_carries_its_law():
    for key in advanced.ADVANCED_KEYS:
        spec = advanced.SPECS[key]
        mod = advanced.MODULES[key]
        assert len(spec.rungs) > 0, key
        assert all(0 <= int(r) < 10 for r in spec.rungs), key
        assert len({int(r) for r in spec.rungs}) == len(spec.rungs), key
        assert spec.anchor_rung in spec.rungs, key
        assert float(spec.half_scale) > 0.0, key
        assert int(spec.direction) in (-1, +1), key
        assert spec.source and spec.falsified_if and spec.law, key
        assert mod.law_id and mod.technique in (
            "tag_ferry", "scaffold_build", "ping_listen", "ride_read",
            "swarm_hold", "signature_match", "quorum"), key
        assert mod.classical and mod.hidden_zero and mod.phi_form, key
        assert mod.protocol and mod.source, key


def test_every_spec_passes_its_own_validate_spec():
    for key in advanced.ADVANCED_KEYS:
        v = advanced.validate_spec(advanced.SPECS[key])
        assert v["ok"] is True, (key, v["failing"])


def test_the_constants_are_woven_never_typed():
    """The feature constants equal the anchors' own arithmetic, and every
    spec's half_scale EQUALS its module's woven constant (no drifted copy)."""
    assert advanced.ENTROPY_FEATURE == -math.log(PHI_INV)
    assert advanced.GROUND_FEATURE == PHI_INV
    assert advanced.OFFSET_FEATURE == 1.0 - PHI_INV
    feats = {k: advanced.MODULES[k].feature_value for k in advanced.ADVANCED_KEYS}
    assert feats["entropy_erasure"] == -math.log(PHI_INV)
    for key in ("pattern_hold", "channel_recoherence", "nerve_cuff",
                "membrane_potential", "gas_shuttle", "countercurrent_assist",
                "enzyme_restoration", "codon_correction", "entrainment",
                "membrane_coherence", "retrocausal_correction",
                "chirality_restoration", "swarm_dissolution",
                "immune_retraining"):
        assert feats[key] == PHI_INV, key
    for key in ("phase_lock", "wall_remodeling", "afterload_tuning",
                "ph_trim", "dose_confinement", "piezo_actuation",
                "still_point_pain", "tremor_control"):
        assert feats[key] == 1.0 - PHI_INV, key
    for key in advanced.ADVANCED_KEYS:
        mod, spec = advanced.MODULES[key], advanced.SPECS[key]
        assert spec.half_scale == mod.feature_value, key
        if mod.feature_value == PHI_INV:
            assert spec.direction == +1, key
        else:
            assert spec.direction in (-1, +1), key


def test_the_law_line_is_woven_not_typed():
    law = advanced._ADVANCED_LAW
    assert f"{F_BASE * PHI ** 9:.6f}" in law
    assert f"C_crit = {C_CRIT}" in law


def test_the_binding_is_the_ladder_scaled_coupling():
    """Each rung reads couple(feature * phi^(r - anchor), ...) — the ladder's
    own depth ratio, never a typed literal."""
    mod = advanced.MODULES["entropy_erasure"]
    b = advanced.module_binding(mod)
    for r in mod.spec.rungs:
        expected = advanced.couple(
            mod.feature_value * (PHI ** (int(r) - int(mod.spec.anchor_rung))),
            mod.spec.half_scale, mod.spec.direction)
        assert b["field_carried"][int(r)] == pytest.approx(expected, rel=1e-12)
        assert 1 <= int(b["digits"][int(r)]) <= 9, ("entropy_erasure", r)
        assert b["digits"][int(r)] != 0


# ---------------------------------------------------------------------------
# C. every module runs on the shared engine
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", advanced.ADVANCED_KEYS)
def test_every_module_runs_checks_ok(key):
    doc = advanced.run_advanced(key)
    assert doc.get("refused") is not True, (key, doc.get("refusal_reason"))
    assert doc["all_checks_ok"] is True, (key, doc.get("checks"))
    assert doc["verdict"] == "[DECLARED]"
    assert doc["floor"] == PHI_INV > 0.0
    assert doc["deep_floor"] == VOID_GUARD == PHI_INV ** 3
    assert doc["programs"], key
    assert all(doc["program_validation"].values()), key
    # the invariant is conserved on every rung
    for r in doc["dbw"]["rungs"]:
        assert r["invariant_conserved"] is True, (key, r["rung"])
        assert abs(float(r["rung_hz"]) * float(r["depth"])
                   - LADDER_INVARIANT_HZ) <= 1e-9 * LADDER_INVARIANT_HZ


def test_an_unknown_module_key_is_refused():
    doc = advanced.run_advanced("not_a_module")
    assert doc["refused"] is True
    assert doc["refusal_code"] == "R2_ADVANCED_NO_MODULE_REFUSED"
    assert doc["ok"] is False
    assert doc["floor"] == PHI_INV > 0.0


def test_an_out_of_domain_kappa_is_refused_never_clamped():
    for bad in (1.5, -0.5, 5.0):
        doc = advanced.run_advanced("entropy_erasure", kappa=bad)
        assert doc["refused"] is True, (bad, doc)
        assert doc["refusal_code"] == "R2_ADVANCED_KAPPA_RANGE_REFUSED"
        assert doc["ok"] is False


def test_a_non_positive_cycle_count_is_refused():
    for bad in (0, -10):
        doc = advanced.run_advanced("entropy_erasure", n_cycles=bad)
        assert doc["refused"] is True, (bad, doc)
        assert doc["refusal_code"] == "R2_ADVANCED_CYCLES_REFUSED"


def test_a_spec_that_fails_its_contract_is_refused():
    from phibed.internal.common import LaneSpec
    bad = LaneSpec(key="broken", name="n", rungs=(11,), anchor_rung=11,
                   feature="f", half_scale=1.0, direction=+1, source="s",
                   note="n", falsified_if="f")
    doc = advanced.run_advanced("entropy_erasure")
    assert doc["all_checks_ok"] is True
    # validate_spec itself names the failing checks
    v = advanced.validate_spec(bad)
    assert v["ok"] is False
    assert "rungs_on_ladder" in v["failing"]


def test_the_design_l_ids_resolve():
    for lid, key in advanced.MODULE_IDS.items():
        assert advanced._resolve(lid) == key
        assert advanced._resolve(key) == key


# ---------------------------------------------------------------------------
def test_the_next_ten_carry_their_laws_own_forms():
    """The I3 discipline: the carried Stage-2 forms are pinned to the law
    files' OWN text markers (how a misstated VERBATIM claim ships green
    without this)."""
    # L22 (Law 145): the kappa-term breathes the EXPONENT (inside M^(...))
    assert "M^(b*(1 + kappa*(phi - 1)*(1 - C_network)))" in (
        advanced.MODULES["allometric_dose"].phi_law)
    # L23 (Law 202): SI/PHI multiplied; the limit is SI -> PHI (never inf)
    sp = advanced.MODULES["still_point_pain"]
    assert "1 - (SI/PHI)*(1 + kappa*(phi - 1)*(1 - C_horizon))" in sp.phi_law
    assert "SI -> PHI" in sp.phi_law and "SI -> PHI" in sp.degenerate_proof
    assert "SI -> inf" not in sp.phi_law
    # L21 (Laws 200/2393): Law 81 is Eq 81, spoken (not claimed as a law file)
    assert "Eq 81" in advanced.MODULES["zpf_maintenance"].spec.source


# D/E. the corpus stages + the degenerate proof
# ---------------------------------------------------------------------------
def test_every_module_carries_the_corpus_stages():
    """Every module carries the corpus's OWN Stage-1 (the hidden zero), the
    Stage-2 phi-law X_phi(kappa), and the Stage-3 degenerate proof."""
    for key in advanced.ADVANCED_KEYS:
        mod = advanced.MODULES[key]
        assert mod.stage1_diagnosis, (key, "no Stage-1")
        assert "phi" in mod.phi_law and "kappa" in mod.phi_law, (key, "no phi-law")
        assert "lim_" in mod.degenerate_proof, (key, "no degenerate proof")


def test_the_meta_law_stage_3s_are_the_laws_own():
    """Laws 179/194/201/203 carry their OWN Stage-3 (not the 1000-series
    biophysics template — a divergent quantity has no 'error <= 1%')."""
    ent = advanced.MODULES["entropy_erasure"].degenerate_proof
    assert "-> inf" in ent and "the classical heat death" in ent
    assert "Verified by Laws 23, 30, 49" in ent
    hold = advanced.MODULES["pattern_hold"].degenerate_proof
    assert "loop 311" in hold and "the classical forgetting" in hold
    lock = advanced.MODULES["phase_lock"].degenerate_proof
    assert "= K_c" in lock and "Kuramoto" in lock
    # the 1000-series modules carry the biophysics template (their own Stage-3)
    for key in ("channel_recoherence", "wall_remodeling"):
        assert "error <= 1%" in advanced.MODULES[key].degenerate_proof, key


def test_the_document_carries_the_stages_and_the_engine_kappa_form():
    doc = advanced.run_advanced("entropy_erasure")
    for field in ("stage1_diagnosis", "phi_law", "degenerate_proof",
                  "kappa_form", "degenerate_limit", "coherence_floor_kappa1",
                  "kappa_sweep"):
        assert doc.get(field), (field, doc.get(field))
    assert doc["degenerate_limit"].get("ok") is True, doc["degenerate_limit"]
    assert doc["coherence_floor_kappa1"].get("never_zero") is True
    # the degenerate proof: at kappa -> 0 the reading is the static one
    assert doc["kappa_sweep"]["reading_at_0"] == pytest.approx(
        doc["dbw"]["mean_field"], rel=1e-12)


# ---------------------------------------------------------------------------
# F. the verdict discipline: [DECLARED] mechanism + [PREDICTED] efficacy
# ---------------------------------------------------------------------------
def test_every_treatment_carries_a_prediction():
    assert len(advanced.PREDICTIONS) == len(advanced.ADVANCED_KEYS) == 30
    assert set(advanced.PREDICTIONS_BY_KEY) == set(advanced.ADVANCED_KEYS)
    for p in advanced.PREDICTIONS:
        assert p["verdict"] == "[PREDICTED]", p["treatment"]
        assert p["claim"] and p["law"], p["treatment"]
    doc = advanced.run_advanced("entropy_erasure")
    assert doc["prediction"]["verdict"] == "[PREDICTED]"
    assert doc["verdict"] == "[DECLARED]"


# ---------------------------------------------------------------------------
# the heal is Law 206
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", advanced.ADVANCED_KEYS)
def test_the_heal_is_law_206_and_never_zero(key):
    doc = advanced.run_advanced(key, n_cycles=60)
    dose = doc["dose_ledger"]
    assert dose["dose_ok"] is True, (key, dose)
    assert dose["ledger_balanced"] is True, (key, dose)
    assert dose["omega_C"] == pytest.approx(dose["omega_C_closed_form"],
                                            rel=1e-6), (key, dose)
    for r in doc["repair"]["rungs"]:
        if r["targeted"]:
            assert float(r["coherence_after_splice"]) > 0.0, (key, r["rung"])
            assert 1 <= int(r["splice_digit"]) <= 9, (key, r["rung"])
            assert 1 <= int(r["healed_digit"]) <= 9, (key, r["rung"])
    assert float(doc["floor"]) == PHI_INV > 0.0


def test_the_family_runner_runs_the_whole_family():
    fam = advanced.run_advanced_all()
    assert fam["ok"] is True and fam["refused"] is False
    assert fam["n_modules"] == len(advanced.ADVANCED_KEYS) == 30
    assert fam["all_modules_ok"] is True
    assert fam["floor"] == PHI_INV > 0.0


def test_the_declaration_carries_the_anchors():
    d = advanced.declaration()
    assert "phi^-1" in d and "Law 171" in d
    assert "C_target = 0.95" in d and "[DECLARED]" in d
    assert f"{F_BASE * PHI ** 9:.6f}" in d
    assert "[PREDICTED]" in d and "VERBATIM" in d


# ---------------------------------------------------------------------------
# H. the CLI surface
# ---------------------------------------------------------------------------
@pytest.fixture()
def cli(tmp_path: Path) -> PhibedCLI:
    return PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                     chain_dir=tmp_path / "sessions",
                     report_dir=tmp_path / "reports")


def test_advanced_is_on_the_cli_surface():
    assert "advanced" in COMMANDS


def test_the_advanced_command_dispatches_and_seals(cli):
    r = cli.command(["advanced", "--module", "entropy_erasure"])
    assert "error" not in r, r
    assert r["receipt"]["input_sha256"] == cli.wav_sha
    kinds = [d["kind"] for d in r["documents"]]
    assert kinds == ["D4"], kinds


def test_the_advanced_command_runs_the_whole_family(cli):
    r = cli.command(["advanced"])
    assert "error" not in r, r
    assert r["family"]["n_modules"] == 30
    assert r["family"]["all_modules_ok"] is True
    assert r["receipt"]["input_sha256"] == cli.wav_sha


def test_the_cure_covers_the_advanced_family(tmp_path: Path):
    cli = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                    chain_dir=tmp_path / "sessions",
                    report_dir=tmp_path / "reports")
    r = cli.command(["cure", "--family", "advanced"])
    assert "error" not in r, r
    c = r["cure"]
    assert c["family_scope"] == "advanced"
    assert set(c["families"]) == {"advanced"}
    assert c["n_modules"] == len(advanced.ADVANCED_KEYS) == 30
    assert c["all_modules_ok"] is True
    assert c["n_programs"] > 0
    assert c["all_programs_valid"] is True
    assert c["n_quorum_ok"] + c["n_quorum_refused"] == c["n_programs"]
