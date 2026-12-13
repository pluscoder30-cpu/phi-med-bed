# -*- coding: utf-8 -*-
"""THE TOOTH MINERAL REBUILD FROM AIRBORNE MINERALS — the pytest battery.

Every test carries a FALSIFIED-IF (the design's section 6/7 discipline). The
tests read the REAL mineral files on disk (0 new bytes: the COD hydroxyapatite
CIF, the PDB 1CAG collagen, the food-frequency I+-ladder) and the DECLARED
phi-physics model; the floor is never zero (Law 171); the digits are 1-9, no
zero.

The module-scoped ``REBUILD`` fixture runs the whole rebuild ONCE (the mineral
register + the airborne capture + the protocol + the cross-checks + the carry);
the ``DENTAL`` fixture loads the real dental datasets once (cached).
"""
from __future__ import annotations

from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.datasets.coupling import COUPLED_FLOOR
from phibed.datasets.healing import SESSION_CYCLES
from phibed.nanobots.registry import LADDER_INVARIANT_HZ
from phibed.teeth.dataset import DENTAL_DATASETS, load_dental_datasets
from phibed.teeth.rebuild import (
 AIRBORNE_LOAD_HALF_SCALE_UG_M3,
 DEGENERATE_TOL,
 DOSE_TOL,
 GROUND,
 KAPPAS,
 PREDICTIONS,
 airborne_capture,
 find_airborne_dataset,
 mineral_register,
 rebuild_carry_check,
 rebuild_from_air,
 rebuild_invariant_check,
 rebuild_protocol,
 rebuild_trajectory,
 run_rebuild_simulation,
)
from phibed.teeth.tooth_model import (
 TOOTH_ANCHOR_RUNG,
 TOOTH_DEFECT,
 tooth_structure,
)


@pytest.fixture(scope="module")
def DENTAL() -> dict:
    """The REAL dental datasets (loaded once; cached after the first run)."""
    return load_dental_datasets(cache=True)


@pytest.fixture(scope="module")
def REGISTER() -> dict:
    """The mineral register (the real on-disk sources)."""
    return mineral_register()


@pytest.fixture(scope="module")
def CAPTURE() -> dict:
    """The airborne capture (the DECLARED source)."""
    return airborne_capture()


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
def REBUILD(DENTAL, TOOTH, REGISTER, CAPTURE, tmp_path_factory) -> dict:
    """The whole rebuild (a throwaway carry path; the real datasets)."""
    carry = tmp_path_factory.mktemp("rebuild_carry") / "rebuild_carry.json"
    return run_rebuild_simulation(datasets=DENTAL, carry_path=carry)


# ---------------------------------------------------------------------------
# The mineral register (the real on-disk sources)
# ---------------------------------------------------------------------------
def test_the_mineral_register_is_the_real_on_disk_files(REGISTER):
    """The register's HAP/collagen/ladder values are the files' own.

 FALSIFIED IF: a register value mismatches its file (the a/c is not
 ~1.370, the volume is not ~529.086 A^3, Z is not 2, rho is not 3.153, the
 collagen is not a 3-chain / 88-residue helix, or the ladder is not 70
 entries on f(n) = 528*phi^(n/12)).
 """
    hap = REGISTER["hap"]
    assert hap["a_a"] == pytest.approx(9.424)
    assert hap["c_a"] == pytest.approx(6.879)
    assert hap["ac_ratio"] == pytest.approx(1.3699665649, rel=1e-9)
    assert hap["volume_a3"] == pytest.approx(529.0862754, rel=1e-9)
    assert hap["z"] == 2
    assert hap["density_g_cm3"] == pytest.approx(3.153)
    assert hap["n_atom_sites"] == 8
    assert hap["atom_types"] == {"Ca": 2, "P": 1, "O": 4, "H": 1}
    assert hap["verdict"] == "[VALIDATED]"

    col = REGISTER["collagen"]
    assert col["n_chains"] == 3
    assert col["chains"] == ["A", "B", "C"]
    assert col["n_residues"] == 88
    assert col["mean_ca_rise_a"] == pytest.approx(3.8, abs=0.05)
    assert col["verdict"] == "[VALIDATED]"

    lad = REGISTER["food_ladder"]
    assert lad["n_entries"] == 70
    assert lad["ladder"] == "f(n) = 528*phi^(n/12)"
    assert lad["mean_phi_harmonic_hz"] > 0.0
    assert lad["mean_rel_dev_from_ladder"] < 1e-4
    assert lad["verdict"] == "[VALIDATED]"
    assert REGISTER["n_sources"] == 3


# ---------------------------------------------------------------------------
# The airborne capture (the honest search + the DECLARED source)
# ---------------------------------------------------------------------------
def test_no_real_airborne_dataset_exists_and_the_source_is_declared():
    """The disk search finds NO real airborne-mineral/particulate/ionic dataset.

 FALSIFIED IF: a real airborne dataset is found on disk, or the search is
 assumed (not run), or the source is sold as a real measurement.
 """
    s = find_airborne_dataset()
    assert s["refused"] is False
    assert s["searched_files"] > 0
    assert s["real_dataset_exists"] is False
    assert s["real_datasets"] == []
    assert s["airborne_source_verdict"] == "[DECLARED]"
    assert s["matches"], "the search must actually run (never assumed)"
 # every match is source code / a shipped example / a simulated artifact
    assert (len(s["code_files"]) + len(s["shipped_examples"])
  + len(s["synthetic_artifacts"])) == len(s["matches"])
    assert "NO real airborne-mineral" in s["declaration"]


def test_the_airborne_load_is_read_from_the_declared_stand_in(CAPTURE):
    """The airborne load is the reading's OWN PM10, labelled [DECLARED].

 FALSIFIED IF: the load is invented (not the reading's reported value), the
 reading's provenance is not "simulated", or the source is sold as real.
 """
    assert CAPTURE["refused"] is False
    assert CAPTURE["verdict"] == "[DECLARED]"
    assert CAPTURE["source_provenance"] == "simulated"
    assert CAPTURE["source_pm10_ug_m3"] == pytest.approx(
 CAPTURE["airborne_load_ug_m3"])
    assert CAPTURE["airborne_load_ug_m3"] > 0.0
    assert CAPTURE["capture_fraction"] == 1.0
    assert CAPTURE["half_scale_ug_m3"] == AIRBORNE_LOAD_HALF_SCALE_UG_M3
    assert CAPTURE["search"]["real_dataset_exists"] is False
    assert "crustal_dust_air" in CAPTURE["source_path"]


def test_the_capture_is_metered_and_coupled(CAPTURE):
    """The capture's coherence is the corpus's declared saturating map.

 FALSIFIED IF: the captured coherence is below the coupled floor, is not
 ``couple(load, K, +1)``, or the carry digit is outside 1-9.
 """
    load = CAPTURE["airborne_load_ug_m3"]
    k = AIRBORNE_LOAD_HALF_SCALE_UG_M3
    u = load / (load + k)
    expect = C_CRIT + (1.0 - C_CRIT) * (PHI_INV + (1.0 - PHI_INV) * u)
    assert CAPTURE["captured_coherence"] == pytest.approx(expect, rel=1e-12)
    assert CAPTURE["captured_coherence"] >= COUPLED_FLOOR
    assert CAPTURE["captured_coherence"] >= PHI_INV
    assert 1 <= int(CAPTURE["carry_digit"]) <= 9


# ---------------------------------------------------------------------------
# The CARRY + the DEPOSIT
# ---------------------------------------------------------------------------
def test_the_carry_is_the_dbw_digit_carrier_at_the_rung(REGISTER, CAPTURE):
    """The CARRY is the nanobot DBW digit-carrier at the anchor rung.

 FALSIFIED IF: the carrier frequency is not ``528*phi^(d-1)``, the digit is
 outside 1-9, or the ladder invariant is not conserved.
 """
    proto = rebuild_protocol(REGISTER, CAPTURE)
    carry = proto["steps"]["CARRY"]
    d = int(carry["carry_digit"])
    assert 1 <= d <= 9
    assert carry["carry_frequency_hz"] == pytest.approx(
 F_BASE * PHI ** (d - 1), rel=1e-12)
    assert carry["anchor_rung"] == TOOTH_ANCHOR_RUNG == 3
    assert carry["rung_hz"] == pytest.approx(F_BASE * PHI ** 3, rel=1e-12)
    assert carry["invariant_hz"] == pytest.approx(LADDER_INVARIANT_HZ, rel=1e-9)
    assert proto["invariant_conserved"] is True


def test_the_deposit_is_the_hap_lattice_site(REGISTER, CAPTURE):
    """The DEPOSIT is the HAP lattice site (the CIF's real mass + a/c coherence).

 FALSIFIED IF: the deposit mass is zero/negative or is not ``rho*V`` from
 the CIF, or the a/c ratio is not the corpus's 1.370 signature.
 """
    proto = rebuild_protocol(REGISTER, CAPTURE)
    dep = proto["steps"]["DEPOSIT"]
    hap = REGISTER["hap"]
    expect_mass = (hap["density_g_cm3"] * hap["volume_a3"] * 1e-24)
    assert dep["mass_unit_cell_g"] == pytest.approx(expect_mass, rel=1e-12)
    assert dep["mass_unit_cell_g"] > 0.0
    assert dep["mass_per_atom_site_g"] == pytest.approx(
 expect_mass / hap["n_atom_sites"], rel=1e-12)
    assert dep["ac_ratio"] == pytest.approx(1.3699665649, rel=1e-9)
    assert dep["deposit_coherence"] >= COUPLED_FLOOR


# ---------------------------------------------------------------------------
# The RE-COHERE + the digit ladder
# ---------------------------------------------------------------------------
def test_the_recohere_closes_toward_c_target_and_never_zero(REGISTER, CAPTURE):
    """The RE-COHERE is bounded toward C_TARGET; the reading is never zero.

 FALSIFIED IF: the restored coherence leaves [min(c0, C_target),
 max(c0, C_target)], reads zero, or the recohered digit is outside 1-9.
 """
    proto = rebuild_protocol(REGISTER, CAPTURE)
    rc = proto["steps"]["RE-COHERE"]
    c0 = float(rc["c0"])
    c1 = float(rc["c_restored"])
    lo, hi = min(c0, C_TARGET), max(c0, C_TARGET)
    assert lo - 1e-12 <= c1 <= hi + 1e-12
    assert c1 > 0.0
    assert 1 <= int(rc["recohered_digit"]) <= 9
    assert rc["above_c_crit"] is True
    assert rc["n_cycles"] == SESSION_CYCLES


def test_the_digit_ladder_1_to_9_is_restored(REGISTER, CAPTURE):
    """The rebuild restores the FULL digit ladder 1-9 on the anchor rung.

 FALSIFIED IF: a rebuilt digit is not 9 at the session's cycles, a digit
 reads zero, or the ladder's digits are not 1-9.
 """
    proto = rebuild_protocol(REGISTER, CAPTURE)
    assert proto["digits"] == [1, 2, 3, 4, 5, 6, 7, 8, 9]
    assert proto["rebuilt_digits"] == [9, 9, 9, 9, 9, 9, 9, 9, 9]
    assert proto["full_ladder_restored"] is True
    assert proto["zero_free"] is True
    assert proto["all_never_zero"] is True
    assert proto["rebuild_delta"] > 0.0
    for r in proto["ladder"]:
        assert 1 <= int(r["digit"]) <= 9
        assert 1 <= int(r["rebuilt_digit"]) <= 9
        assert r["c_restored"] >= r["c_presented"]


def test_the_rebuild_maps_the_defect_to_the_remineralized(TOOTH, REGISTER,
        CAPTURE):
    """The rebuild's defect -> remineralized closes upward.

 FALSIFIED IF: the remineralized coherence is not above the defect, or the
 rebuild delta is not positive.
 """
    rb = rebuild_from_air(TOOTH, REGISTER, CAPTURE)
    assert rb["refused"] is False
    assert rb["remineralized_coherence"] > rb["defect_coherence"]
    assert rb["rebuild_delta"] > 0.0
    assert rb["full_ladder_restored"] is True
    assert rb["invariant_conserved"] is True


# ---------------------------------------------------------------------------
# The run's cross-checks
# ---------------------------------------------------------------------------
def test_the_kappa_sweep_degenerate_limit_floor_invariant(REBUILD):
    """The kappa-sweep / degenerate limit / kappa=1 floor / invariant pass.

 FALSIFIED IF: the kappa=0 reading drifts by more than 1%, the kappa=1
 floor reads zero, or the invariant drifts.
 """
    deg = REBUILD["degenerate_limit"]
    assert deg["ok"] is True
    assert deg["error"] <= DEGENERATE_TOL
    assert deg["reading_phi_0"] == pytest.approx(deg["static"], rel=1e-15)
    sweep = REBUILD["kappa_sweep"]
    assert [r["kappa"] for r in sweep["rows"]] == list(KAPPAS)
    vals = [r["reading_phi"] for r in sweep["rows"]]
    assert all(b >= a - 1e-12 for a, b in zip(vals, vals[1:]))
    assert sweep["rows"][-1]["q_factor"] == pytest.approx(PHI, rel=1e-15)
    fl = REBUILD["coherence_floor_kappa1"]
    assert fl["ok"] is True
    assert fl["never_zero"] is True
    assert fl["floor_kappa1"] == pytest.approx(PHI_INV * GROUND, rel=1e-15)
    inv = REBUILD["invariant"]
    assert inv["conserved"] is True
    assert inv["max_deviation_hz"] <= 1e-9 * LADDER_INVARIANT_HZ
    assert inv["invariant_hz"] == pytest.approx(40134.9461660381, rel=1e-12)


def test_the_trajectory_is_bounded_by_the_session_chapters(REBUILD):
    """The rebuild trajectory never leaves [min(C0, C_target), max(C0, C_target)].

 FALSIFIED IF: a chapter boundary's coherence leaves the bounded interval,
 or the chapter cycles do not sum to the session's 3600.
 """
    t = REBUILD["trajectory"]
    assert t["bounded"] is True
    assert t["session_cycles"] == SESSION_CYCLES == 3600
    assert sum(t["chapter_cycles"]) == SESSION_CYCLES
    assert t["c_final"] > t["c0"]


def test_the_dose_ledger_matches_its_closed_form(REBUILD):
    """The coherence dose matches its closed form (rel 1e-12) + the Law-7 ledger.

 FALSIFIED IF: the accumulator's Omega_C deviates from the closed form by
 more than 1e-12 (relative), or the integer ledger does not balance.
 """
    d = REBUILD["dose_ledger"]
    assert d["dose_ok"] is True
    assert d["cross_check"]["delta"] <= DOSE_TOL * max(
 1.0, abs(d["omega_C_closed_form"]))
    assert d["ledger_balanced"] is True
    assert d["ledger"]["served"] + d["ledger"]["owed"] == d["ledger"]["granted"]
    assert REBUILD["law7_ledger"]["ok"] is True


def test_the_carry_round_trip_preserves_the_rebuilt_state(REBUILD):
    """The carry persists + re-reads the SAME rebuilt state (never the ground).

 FALSIFIED IF: the re-read coherence differs from the written value, or the
 re-read digits differ from the written digits.
 """
    c = REBUILD["carry"]
    assert c["ok"] is True
    assert c["mean_coherence_written"] == c["mean_coherence_read"]
    assert c["rebuilt_digits"] == [9, 9, 9, 9, 9, 9, 9, 9, 9]
    assert c["mean_coherence_read"] > PHI_INV


def test_the_whole_rebuild_simulation_passes_every_check(REBUILD):
    """The whole rebuild lane's cross-checks all pass.

 FALSIFIED IF: any check is False (the degenerate limit, the kappa=1 floor,
 the invariant, the dose, the ledger, the carry, the full ladder, the
 bounded trajectory, the field floor, the declared airborne source).
 """
    assert REBUILD["all_checks_ok"] is True
    assert all(REBUILD["checks"].values())
    assert REBUILD["verdict"] == "[DECLARED]"
    assert REBUILD["floor"] == PHI_INV
    assert REBUILD["receipt"]["sha256"]
    assert REBUILD["airborne_capture"]["verdict"] == "[DECLARED]"
    assert REBUILD["airborne_capture"]["search"]["real_dataset_exists"] is False


def test_the_carry_check_is_an_exact_round_trip(REBUILD):
    """The carry check writes + re-reads + compares EXACTLY.

 FALSIFIED IF: the round-trip reports ok while the written/read values
 differ, or the check is refused.
 """
    state = {"person_id": "PHIBED-TOOTH", "mean_coherence_after": 0.9,
  "remineralized_coherence": 0.95, "rebuilt_digits": [9] * 9,
  "rebuild_delta": 0.1}
    c = rebuild_carry_check(state)
    assert c["ok"] is True
    assert c["refused"] is False
    assert c["mean_coherence_written"] == c["mean_coherence_read"]


# ---------------------------------------------------------------------------
# The CLI + the prediction register
# ---------------------------------------------------------------------------
def test_the_cli_rebuild_command_is_on_the_surface_and_seals_a_receipt(tmp_path):
    """``rebuild`` is a CLI command; it runs the lane + seals a WAV-bound receipt.

 FALSIFIED IF: ``rebuild`` is not in COMMANDS, the command errors, or the
 receipt's seq/hash is absent.
 """
    from phibed.cli import COMMANDS, PhibedCLI
    assert "rebuild" in COMMANDS
    cli = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
   chain_dir=tmp_path / "sessions")
    out = cli.command(["rebuild"])
    assert "error" not in out, out
    assert out["command"] == "rebuild"
    rb = out["rebuild"]
    assert rb["rebuild"]["full_ladder_restored"] is True
    assert rb["airborne_capture"]["verdict"] == "[DECLARED]"
    assert rb["airborne_real_dataset_exists"] is False
    assert rb["all_checks_ok"] is True
    assert rb["document_sha256"]
    assert rb["cycles"] == SESSION_CYCLES
    assert out["receipt"]["seq"] >= 1
    assert out["receipt"]["hash"]
    v = cli.session.verify()
    assert v["ok"] is True, v["errors"]
 # the receipt's model stays "classical" with a law + a label
    import json
    lines = (tmp_path / "chain.jsonl").read_text(encoding="utf-8").splitlines()
    last = json.loads(lines[-1])
    assert last["model"]["physics"] == "classical"
    assert last["model"]["label"] == "[DECLARED]"
    assert last["report"]["model"]["physics"] == "classical"
    assert "Law 171" in last["report"]["model"]["law"]


def test_the_cli_teeth_rebuild_flag_runs_the_rebuild(tmp_path):
    """``teeth --rebuild`` runs the tooth lane AND the mineral rebuild.

 FALSIFIED IF: the flag is accepted but the rebuild block is absent, or the
 command errors.
 """
    from phibed.cli import PhibedCLI
    cli = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
   chain_dir=tmp_path / "sessions")
    out = cli.command(["teeth", "--rebuild"])
    assert "error" not in out, out
    assert out["command"] == "teeth"
    assert out["tooth"]["n_layers"] == 5
    assert "mineral_rebuild" in out["tooth"]
    mr = out["tooth"]["mineral_rebuild"]
    assert mr["full_ladder_restored"] is True
    assert mr["airborne_source_verdict"] == "[DECLARED]"
    assert mr["airborne_real_dataset_exists"] is False
    assert out["receipt"]["hash"]


def test_the_cli_rebuild_refuses_a_bad_kappa(tmp_path):
    """A kappa outside [0, 1] is REFUSED (never a silent clamp).

 FALSIFIED IF: the command accepts the out-of-domain kappa and runs.
 """
    from phibed.cli import PhibedCLI
    cli = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
   chain_dir=tmp_path / "sessions")
    out = cli.command(["rebuild", "--kappa", "1.5"])
    assert out.get("note")
    assert "REFUSED" in out["note"]
    assert out["receipt"]["hash"]


# ---------------------------------------------------------------------------
# T17 — the Foundry graft (LC-04): the cast grid drives the deposit planner
# ---------------------------------------------------------------------------
def _t17_cast_fixture() -> dict:
    """A REAL FOUNDRY_RESULTS-shaped doc: the corpus's own proof block (a
    copied-in-memory read of the real results file) carrying the Foundry's
    SIGNED seat grid under ``seat_grid`` (the cast the planners consume)."""
    import json

    from phibed.regen import foundry as F
    from phibed.regen import proofs as P

    real = json.loads(P.RESULTS_DEFAULT.read_text(encoding="utf-8"))
    doc = {"law": real["law"], "declaration": real["declaration"],
           "n_proven": real["n_proven"], "n_predictions": real["n_predictions"],
           "all_proven": real["all_proven"],
           "proofs": [dict(p) for p in real["proofs"]],
           "seat_grid": F.sign_cast(F.cast_grid())}
    return doc


@pytest.fixture(scope="module")
def foundry_results() -> dict:
    """The plan's fixture name: a FOUNDRY_RESULTS dict WITH its seat grid."""
    return _t17_cast_fixture()


def test_the_prediction_register_carries_a_falsified_if():
    """Every rebuild claim carries a verdict + a falsified-if.

 FALSIFIED IF: a prediction lacks a falsified-if, or a claim is sold as
 [VALIDATED] when it is new.
 """
    assert len(PREDICTIONS) >= 4
    for p in PREDICTIONS:
        assert p["verdict"] in ("[PREDICTED]", "[VALIDATED]",
    "[DECLARED]", "[DECLARED]"), p
        assert p["falsified_if"], p["id"]
        assert p["claim"]
    eff = next(p for p in PREDICTIONS
  if p["id"] == "rebuild-biological-efficacy")
    assert "ZERO remineralization delta" in eff["falsified_if"]


# ---------------------------------------------------------------------------
# T17 — the Foundry graft (LC-04): cast-grid drives the deposit planner
# ---------------------------------------------------------------------------
def test_t17_teeth_rebuild_consumes_foundry_cast_when_present(foundry_results):
    """A verified cast → the foundry-spiral planner lays the HAP deposits IN
    CAST ORDER (Seat(r,θ) = round(φ·r + τ·θ/2π + ψ) mod K; the φ⁻¹ wrap).

    FALSIFIED IF: a verified cast leaves the planner on ``legacy``, or the
    foundry-spiral result omits its cast_ref / seat_count.
    """
    from phibed.teeth.rebuild import rebuild

    grid = foundry_results["seat_grid"]
    r = rebuild(tooth_key="incisor", cast_grid=grid)
    assert r["refused"] is False
    assert r["planner"] == "foundry-spiral"          # φ-spiral seats
    assert r["spoken_fallback"] is False
    assert r["cast_ref"] == grid["sha256"]           # the grid's identity
    assert r["seat_count"] == len(grid["radii"]) * len(grid["angles"])
    # the cast's slot rank drives the layer order (the planner's deposit
    # mechanics stay the tooth lane's own; only the ORDER is the cast's)
    assert r["deposit_order"], "the cast-ordered layer plan is spoken"


def test_t17_absent_foundry_keeps_legacy_path_spoken():
    """No cast → the legacy five-layer order stands, SPOKEN (never silent).

    FALSIFIED IF: the absent-cast path plans silently, or claims a cast.
    """
    from phibed.teeth.rebuild import rebuild

    r = rebuild(tooth_key="incisor", cast_grid=None)
    assert r["planner"] == "legacy" and r["spoken_fallback"] is True
    assert r["fallback_reason"] and "absent" in r["fallback_reason"].lower()
    assert r["cast_ref"] is None
    assert r["deposit_order"] == list(r["legacy_deposit_order"])


def test_t17_corrupt_sha_cast_falls_back_legacy_naming_the_verification(
        tmp_path):
    """A sha-mismatched cast is NEVER consumed: legacy + a SPOKEN reason that
    NAMES the verification failure (verify-before-consume).

    FALSIFIED IF: an integrity-failed cast drives the planner, or the
    fallback reason hides which check failed.
    """
    import json

    from phibed.regen import foundry as F
    from phibed.teeth.rebuild import rebuild

    # a tampered payload (one seat flipped) against the recorded sha256
    doc = _t17_cast_fixture()
    grid = doc["seat_grid"]
    grid["seats"][0][0] = (int(grid["seats"][0][0]) + 1) % int(grid["K"])
    verdict = F.verify_cast(grid)
    assert verdict["verified"] is False
    assert "sha256" in verdict["reason"].lower()
    r = rebuild(tooth_key="incisor", cast_grid=grid)
    assert r["planner"] == "legacy" and r["spoken_fallback"] is True
    assert "sha256" in r["fallback_reason"].lower()

    # ...and the FILE road: a corrupt results doc on disk refuses the same way
    doc2 = _t17_cast_fixture()
    doc2["seat_grid"]["psi"] = 9.9  # tamper AFTER signing
    path = tmp_path / "FOUNDRY_RESULTS_corrupt.json"
    path.write_text(json.dumps(doc2), encoding="utf-8")
    loaded = F.load_cast_grid(results_path=path)
    assert loaded["ok"] is False and "sha256" in loaded["reason"].lower()


def test_t17_foundry_results_without_a_seat_grid_is_spoken_absent(tmp_path):
    """The REAL FOUNDRY_RESULTS schema (proofs only, no seat_grid) → the
    loader refuses with a SPOKEN reason; the planner stays legacy.

    FALSIFIED IF: the loader invents a grid from a gridless results file.
    """
    import json

    from phibed.regen import proofs as P
    from phibed.regen import foundry as F
    from phibed.teeth.rebuild import rebuild

    real = json.loads(P.RESULTS_DEFAULT.read_text(encoding="utf-8"))
    assert "seat_grid" not in real  # the estate truth this test pins
    path = tmp_path / "FOUNDRY_RESULTS.json"
    path.write_text(json.dumps(real), encoding="utf-8")
    loaded = F.load_cast_grid(results_path=path)
    assert loaded["ok"] is False
    assert "seat_grid" in loaded["reason"].lower()
    assert loaded["grid"] is None
    r = rebuild(tooth_key="incisor", cast_grid=loaded["grid"])
    assert r["planner"] == "legacy" and r["spoken_fallback"] is True


def test_t17_cast_shifts_the_layer_plan_by_its_fitted_phase():
    """The ψ phase is LOAD-BEARING: a ψ-shifted cast reorders the deposit
    plan by the seat law's own arithmetic (hand-pinned below).

    FALSIFIED IF: the planner ignores ψ (two different casts giving the
    same plan) — the surround's ONE scalar must steer the deposits.
    """
    from phibed.regen import foundry as F
    from phibed.teeth.rebuild import rebuild

    legacy = ["enamel", "dentin", "pulp", "periodontal", "alveolar_bone"]
    # ψ = 0: the unshifted spiral — slot_rank leads 0,1,2,3 (the hand pin
    # lives in regen/tests/test_foundry.py; same arithmetic)
    r0 = rebuild(tooth_key="incisor", cast_grid=F.sign_cast(
        F.cast_grid(radius_nodes=3, angle_nodes=3, psi=0.0)))
    assert r0["planner"] == "foundry-spiral"
    assert r0["deposit_order"][:3] == legacy[:3]
    # ψ = 2.3 (a proof-class fitted phase): first tick 2 → slot 2 leads —
    # hand-computed on the 3×3 grid (radii 0,.5,1; angles j·2π/3; τ=3, one
    # full tick per angle step): ticks row0 [2,3,4], row1 [3,4,5],
    # row2 [4,5,6]; slot = tick mod 5 → first appearances [2,3,4,0,1]
    r1 = rebuild(tooth_key="incisor", cast_grid=F.sign_cast(
        F.cast_grid(radius_nodes=3, angle_nodes=3, psi=2.3)))
    assert r1["planner"] == "foundry-spiral"
    assert r1["deposit_order"] == [legacy[2], legacy[3], legacy[4],
                                   legacy[0], legacy[1]]
    assert r1["uncovered_slots"] == []
    assert r1["cast_ref"] != r0["cast_ref"]


def test_t17_the_simulation_reports_the_planner_additively(REBUILD):
    """The whole-lane document gains a ``planner`` block (additive only; the
    existing keys byte-preserve — the suite above is the shape police).

    FALSIFIED IF: the lane doc loses a legacy key, or the planner block
    ships unspoken on the no-cast repo state.
    """
    p = REBUILD["planner"]
    assert p["planner"] in ("foundry-spiral", "legacy")
    assert p["spoken_fallback"] is (p["planner"] == "legacy")
    if p["planner"] == "legacy":
        assert p["fallback_reason"], "a legacy run speaks its fallback"
