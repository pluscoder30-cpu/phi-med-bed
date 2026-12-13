# -*- coding: utf-8 -*-
"""THE SKIN / BRAIN AND NERVES / THE REST OF THE ORGANS FAMILY — the pytest
battery.

Every test carries a FALSIFIED-IF (the design's §9 discipline). The tests run
the REAL module bindings (the cached artifacts on disk; 0 new bytes) through
the built ``lane_simulation`` with THROWAWAY carry paths (the campaign's carry
is never touched); the floor is never zero (Law 171); the digits are 1-9, no
zero; the invariant 528·φ⁹ = 40,134.946166 Hz is conserved on every rung.

The battery covers the task's five claims:
  * every spec validates (a LaneSpec node + the design's §7 fields);
  * the invariant + the floors (φ⁻¹ / φ⁻³) on every rung;
  * the seizure module's build-up signature is detected BEFORE the storm;
  * the three emergency modules are flagged MINUTES;
  * a bad key is REFUSED.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.datasets.healing import SESSION_CYCLES
from phibed.families import skin_brain as sb
from phibed.internal.common import LaneSpec
from phibed.nanobots.program import TECHNIQUE_KEYS
from phibed.nanobots.registry import LADDER_INVARIANT_HZ
from phibed.nanobots.waver import VARIANT_KEYS

MODULE_KEYS = sb.MODULE_KEYS
EMERGENCY = sb.EMERGENCY_KEYS
RUNNERS = {"skin": sb.run_skin, "brain": sb.run_brain, "other": sb.run_other}


@pytest.fixture(scope="module")
def SIM(tmp_path_factory) -> dict:
    """Every module's whole run (throwaway carry paths)."""
    carry_dir = tmp_path_factory.mktemp("skin_brain_carry")
    out = {}
    for key in MODULE_KEYS:
        meta = sb.SPECS[key]
        out[key] = RUNNERS[meta.family](
            key, carry_path=carry_dir / f"{key}_carry.json")
    return out


@pytest.fixture(scope="module")
def BIND() -> dict:
    return {key: sb._bind(key) for key in MODULE_KEYS}


# ---------------------------------------------------------------------------
# 1. Every spec validates (a LaneSpec node + the design's §7 fields)
# ---------------------------------------------------------------------------
def test_the_twelve_specs_are_lane_spec_nodes():
    """The registry carries the twelve modules; each IS a LaneSpec node.

    FALSIFIED IF: a spec is absent, is not a LaneSpec, sits outside the body
    ladder 0..9, or its anchor is not one of its rungs.
    """
    assert len(MODULE_KEYS) == 12
    assert set(MODULE_KEYS) == {
        "burns", "chronic_sores", "skin_care", "brain_swelling",
        "brain_clots", "neurodegenerative", "spinal_relay", "seizure",
        "neurochemical", "pancreas", "gallbladder", "thyroid"}
    for key in MODULE_KEYS:
        spec = sb.SPECS[key]
        assert isinstance(spec, LaneSpec), key
        assert spec.key == key
        assert 1 <= len(spec.rungs) <= 4, key
        for rung in spec.rungs:
            assert 0 <= int(rung) <= 9, (key, rung)
        assert spec.anchor_rung in spec.rungs, key
        assert spec.anchor_role, key
        assert spec.feature and spec.source and spec.note, key
        assert spec.law and spec.falsified_if, key
        assert spec.coupling is not None, key
        assert spec.dataset_key and spec.dataset_path, key


@pytest.mark.parametrize("key", MODULE_KEYS)
def test_every_spec_carries_the_design_fields(key):
    """Each module carries the classical / hidden zero / φ-form / program /
    instrument / dataset / clock / FALSIFIED-IF.

    FALSIFIED IF: a field is empty, the protocol or the dispatches are empty,
    the clock's two clocks are absent, or a dispatch's variant is not one of
    the waver's five.
    """
    spec = sb.SPECS[key]
    for field in ("classical", "hidden_zero", "phi_form", "instrument",
                  "dataset", "success", "defect"):
        assert getattr(spec, field), (key, field)
    assert spec.protocol, key
    assert spec.dispatches, key
    assert spec.binding_plan, key
    assert spec.clock is not None, key
    assert spec.clock.activity and spec.clock.tissue, key
    assert spec.clock.source, key
    for d in spec.dispatches:
        assert 0 <= int(d.rung) <= 9, (key, d)
        assert d.variant in VARIANT_KEYS, (key, d)
        assert d.technique in TECHNIQUE_KEYS, (key, d)
        assert d.op and d.role, (key, d)
    # the binding plan's presented digits are 1-9 (no zero)
    for rung, digit, source_key in spec.binding_plan:
        assert 1 <= int(digit) <= 9, (key, rung, digit)
        assert 0 <= int(rung) <= 9, (key, rung)
        assert source_key, (key, rung)


# ---------------------------------------------------------------------------
# 2. The binding (the real cached artifacts; 0 new bytes)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", MODULE_KEYS)
def test_every_module_binds_its_real_dataset(key, BIND):
    """Every module binds its REAL dataset (0 new bytes; no invented numbers).

    FALSIFIED IF: a binding is refused, its totals carry a non-zero new-byte
    count, a floor reads below φ⁻¹, a field reads below φ⁻¹, or a digit reads
    outside 1-9.
    """
    b = BIND[key]
    assert b.get("refused") is False, (key, b.get("refusal_reason"))
    assert b["totals"]["new_dataset_bytes"] == 0, key
    assert b["floor"] == PHI_INV, key
    assert b["dataset"], key
    for rung, field in b["field_carried"].items():
        assert float(field) >= PHI_INV, (key, rung)
    for rung, digit in b["digits"].items():
        assert 1 <= int(digit) <= 9, (key, rung)


# ---------------------------------------------------------------------------
# 3. The invariant + the floors on every rung
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", MODULE_KEYS)
def test_every_module_simulation_is_green(key, SIM):
    """The module's cross-checks all pass; the floors are never zero.

    FALSIFIED IF: any check is False (the degenerate limit, the κ=1 floor,
    the invariant, the dose, the ledger, the carry, the full ladder, the
    zero-free, the above-C_crit-after), the floor is not φ⁻¹, the deep floor
    is not φ⁻³, or the verdict is not [DECLARED].
    """
    doc = SIM[key]
    assert doc.get("refused") is False, (key, doc.get("refusal_reason"))
    assert doc["all_checks_ok"] is True, (key, doc["checks"])
    assert all(doc["checks"].values()), (key, doc["checks"])
    assert doc["verdict"] == "[DECLARED]", key
    assert doc["floor"] == PHI_INV, key
    assert doc["deep_floor"] == VOID_GUARD, key
    assert doc["invariant_conserved"] is True, key
    assert doc["invariant_hz"] == pytest.approx(
        LADDER_INVARIANT_HZ, rel=1e-9), key
    assert doc["receipt"]["sha256"], key
    # the design's §7 fields ride on the run document
    for field in ("classical", "hidden_zero", "phi_form", "instrument",
                  "dataset", "falsified_if"):
        assert doc[field], (key, field)
    assert doc["clock"]["activity"] and doc["clock"]["tissue"], key


@pytest.mark.parametrize("key", MODULE_KEYS)
def test_the_invariant_and_the_floors_on_every_rung(key, SIM):
    """Every rung carries the conserved invariant; no digit reads zero.

    FALSIFIED IF: a rung's ``rung_hz·depth`` deviates from the invariant by
    more than 1e-9·K, a rung sits outside 0..9, a digit reads outside 1-9, a
    coherence reads at/below zero, or a field reads below φ⁻¹.
    """
    sim = SIM[key]["simulation"]
    dbw = sim["dbw"]
    assert dbw["all_invariant_conserved"] is True, key
    assert dbw["all_zero_free"] is True, key
    assert dbw["mean_field"] >= PHI_INV, key
    for r in dbw["rungs"]:
        assert 0 <= int(r["rung"]) <= 9, (key, r)
        assert 1 <= int(r["digit"]) <= 9, (key, r)
        assert r["coherence"] > 0.0, (key, r)
        assert r["field_carried"] >= PHI_INV, (key, r)
        assert r["invariant_hz"] == pytest.approx(
            LADDER_INVARIANT_HZ, rel=1e-9), (key, r)
        assert r["invariant_conserved"] is True, (key, r)
        assert r["floor"] == PHI_INV, (key, r)
    # the rebuilt ladder is zero-free and restored to the full carrier
    rebuild = sim["rebuild"]
    assert rebuild["zero_free"] is True, key
    assert rebuild["full_ladder_restored"] is True, key
    assert rebuild["invariant_conserved"] is True, key
    # the degenerate proof + the κ=1 floor
    assert sim["degenerate_limit"]["ok"] is True, key
    assert sim["degenerate_limit"]["error"] <= 0.01, key
    assert sim["coherence_floor_kappa1"]["ok"] is True, key
    assert sim["coherence_floor_kappa1"]["never_zero"] is True, key


@pytest.mark.parametrize("key", MODULE_KEYS)
def test_the_repair_clears_c_crit_and_is_bounded(key, SIM):
    """The targeted rung's splice clears C_crit; the restoration is bounded.

    FALSIFIED IF: a splice decoheres (refused), a restored coherence leaves
    [min(C_spliced, C_target), max(C_spliced, C_target)], a healed digit
    reads zero, or no rung is targeted.
    """
    rep = SIM[key]["simulation"]["repair"]
    assert rep["n_refused"] == 0, key
    assert rep["n_targeted"] >= 1, key
    for r in rep["rungs"]:
        assert 1 <= int(r["healed_digit"]) <= 9, (key, r)
        if not r["targeted"]:
            assert r["heal_delta"] == 0.0, (key, r)
            continue
        assert r["coherence_after_splice"] > C_CRIT, (key, r)
        assert r["splice"]["refused"] is False, (key, r)
        lo = min(r["coherence_after_splice"], C_TARGET)
        hi = max(r["coherence_after_splice"], C_TARGET)
        assert lo - 1e-12 <= r["c_restored"] <= hi + 1e-12, (key, r)
        assert r["heal_delta"] > 0.0, (key, r)
        assert r["healed_digit"] >= r["splice_digit"], (key, r)


@pytest.mark.parametrize("key", MODULE_KEYS)
def test_the_dose_ledger_and_the_carry_balance(key, SIM):
    """The coherence dose matches its closed form; the Law-7 ledger balances.

    FALSIFIED IF: the float Ω_C misses its closed form (rel 1e-12), the
    integer ledger does not balance (served + owed == granted), or the carry
    does not re-read the same number.
    """
    sim = SIM[key]["simulation"]
    dose = sim["dose_ledger"]
    assert dose["dose_ok"] is True, key
    assert dose["ledger_balanced"] is True, key
    assert dose["omega_C"] == pytest.approx(
        dose["omega_C_closed_form"], rel=1e-12), key
    assert dose["ledger"]["ok"] is True, key
    assert sim["carry"]["ok"] is True, key
    assert sim["carry"]["mean_coherence_written"] == \
        sim["carry"]["mean_coherence_read"], key


# ---------------------------------------------------------------------------
# 4. The nanobot programs (the built NanobotProgram records)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", MODULE_KEYS)
def test_every_module_composes_valid_nanobot_programs(key, SIM):
    """Each module's dispatches compose NanobotProgram records that validate.

    FALSIFIED IF: a program is refused, its validation fails, its technique
    is not one of the seven, its variant is not one of the waver's five, its
    digit reads outside 1-9, its steps carry a zero digit, or its target
    address's invariant is not conserved.
    """
    programs = SIM[key]["programs"]
    assert programs, key
    for entry in programs:
        assert entry.get("refused") is False, (key, entry)
        prog = entry["program"]
        assert prog["program_id"], (key, prog)
        assert prog["technique"] in TECHNIQUE_KEYS, (key, prog)
        assert prog["variant"] in VARIANT_KEYS, (key, prog)
        assert 1 <= int(prog["digit"]) <= 9, (key, prog)
        assert entry["program_ok"] is True, (key, entry["validation"])
        assert entry["validation"]["ok"] is True, (key, entry["validation"])
        addr = prog["target_address"]
        assert addr["invariant_conserved"] is True, (key, addr)
        assert addr["invariant_hz"] == pytest.approx(
            LADDER_INVARIANT_HZ, rel=1e-9), (key, addr)
        assert addr["lock_on"]["on_ladder"] is True, (key, addr)
        assert addr["digit_frequency_hz"] > 0.0, (key, addr)
        for step in prog["steps"]:
            assert 1 <= int(step["target"]["digit"]) <= 9, (key, step)
            assert step["target"]["variant"] in VARIANT_KEYS, (key, step)


def test_the_primary_program_carries_the_session_dose_grant(SIM):
    """The anchor dispatch's program carries the session's dose grant.

    FALSIFIED IF: the anchor program's grant is not SESSION_CYCLES, or the
    guard dispatches carry a grant of their own.
    """
    for key in MODULE_KEYS:
        spec = sb.SPECS[key]
        programs = SIM[key]["programs"]
        anchor = [p for p in programs
                  if int(p["dispatch"]["rung"]) == int(spec.anchor_rung)]
        assert anchor, key
        assert int(anchor[0]["program"]["dose_grant"]) == SESSION_CYCLES, key
        for p in programs:
            if int(p["dispatch"]["rung"]) != int(spec.anchor_rung):
                assert int(p["program"]["dose_grant"]) == 0, (key, p)


# ---------------------------------------------------------------------------
# 5. The clocks — the three emergency modules run on MINUTES
# ---------------------------------------------------------------------------
def test_the_three_emergency_modules_are_flagged_minutes(SIM):
    """The emergency modules carry emergency=True + emergency_clock='minutes'.

    FALSIFIED IF: an emergency module is not flagged, its clock does not say
    minutes, the run document's minutes_matter is not True, or a
    non-emergency module is flagged.
    """
    assert set(EMERGENCY) == {"brain_swelling", "brain_clots", "seizure"}
    for key in MODULE_KEYS:
        spec = sb.SPECS[key]
        doc = SIM[key]
        if key in EMERGENCY:
            assert spec.emergency is True, key
            assert spec.clock.emergency is True, key
            assert spec.clock.emergency_clock == sb.MINUTES, key
            assert spec.clock.why, key
            assert doc["emergency"] is True, key
            assert doc["minutes_matter"] is True, key
            assert doc["clock"]["emergency_clock"] == sb.MINUTES, key
        else:
            assert spec.emergency is False, key
            assert doc["emergency"] is False, key
            assert doc["minutes_matter"] is False, key


def test_the_two_clocks_are_never_merged(SIM):
    """Every module carries the activity clock AND the tissue clock.

    FALSIFIED IF: a module's activity clock or tissue clock is absent, or the
    activity clock is claimed as a clinical time-to-treatment.
    """
    for key in MODULE_KEYS:
        clock = SIM[key]["clock"]
        assert clock["activity"], key
        assert clock["tissue"], key
        assert clock["activity"] != clock["tissue"], key
        if key in EMERGENCY:
            # the emergency modules' activity clock is the session's zap
            assert "3600" in clock["activity"], key
        assert clock["source"], key


# ---------------------------------------------------------------------------
# 6. The seizure build-up signature (detected BEFORE the storm)
# ---------------------------------------------------------------------------
def test_the_seizure_buildup_is_detected_before_the_storm():
    """The build-up signature is detected before the storm takes the network.

    FALSIFIED IF: the build-up is not detected, the storm is reached before
    the detection, or a healthy (sub-threshold) series is detected.
    """
    sig = sb.seizure_buildup_signature(sb.SEIZURE_DECLARED_SERIES)
    assert sig["refused"] is False
    assert sig["detected"] is True
    assert sig["detected_at"] is not None
    assert sig["storm_at"] is not None
    assert sig["detected_before_storm"] is True
    assert sig["detected_at"] < sig["storm_at"]
    assert sig["storm_took_network"] is False
    assert sig["gate_floor"] == PHI_INV
    # the corpus's law: the prediction rises toward the seizure template
    assert sb.seizure_prediction(0.95) == pytest.approx(1.0)
    assert sb.seizure_prediction(0.85) > sb.seizure_prediction(0.70)
    # a healthy series is NOT detected
    healthy = sb.seizure_buildup_signature([0.50, 0.50, 0.50])
    assert healthy["detected"] is False
    assert healthy["detected_before_storm"] is False


def test_the_seizure_run_carries_the_detected_signature(SIM):
    """The seizure module's run document carries the build-up signature.

    FALSIFIED IF: the run document has no seizure block, or its
    detected_before_storm is not True.
    """
    doc = SIM["seizure"]
    assert "seizure" in doc
    sig = doc["seizure"]
    assert sig["detected_before_storm"] is True
    assert sig["storm_took_network"] is False
    assert sig["gate_floor"] == PHI_INV
    assert doc["success"]["coherence_above_c_crit"] is True


# ---------------------------------------------------------------------------
# 7. A bad key is REFUSED
# ---------------------------------------------------------------------------
def test_a_bad_key_is_refused():
    """An unknown module key, or a key from the wrong family, is REFUSED.

    FALSIFIED IF: a bad key runs, or the refusal carries no code / no floor.
    """
    for runner, bad in ((sb.run_skin, "nope"),
                        (sb.run_brain, "not_a_module"),
                        (sb.run_other, "burns")):
        doc = runner(bad)
        assert doc.get("refused") is True, (runner.__name__, bad)
        assert doc["refusal_code"] == sb.R2_SKIN_BRAIN_NO_MODULE_REFUSED
        assert doc["refusal_reason"]
        assert doc["floor"] == PHI_INV


def test_a_key_from_the_wrong_family_is_refused():
    """A real module key addressed through the wrong family is REFUSED.

    FALSIFIED IF: ``run_brain('burns')`` or ``run_other('seizure')`` runs.
    """
    for runner, key in ((sb.run_brain, "burns"),
                        (sb.run_other, "seizure"),
                        (sb.run_skin, "pancreas")):
        doc = runner(key)
        assert doc.get("refused") is True, (runner.__name__, key)
        assert doc["refusal_code"] == sb.R2_SKIN_BRAIN_NO_MODULE_REFUSED
        assert doc["floor"] == PHI_INV


def test_a_bad_family_is_refused():
    """``run_family`` refuses an unknown family.

    FALSIFIED IF: an unknown family runs.
    """
    doc = sb.run_family("nope")
    assert doc.get("refused") is True
    assert doc["refusal_code"] == sb.R2_SKIN_BRAIN_NO_MODULE_REFUSED


# ---------------------------------------------------------------------------
# 8. The FALSIFIED-IF discipline
# ---------------------------------------------------------------------------
def test_every_claim_carries_a_falsified_if():
    """Every module's FALSIFIED-IF is present; the global one is present.

    FALSIFIED IF: a module's falsified-if is empty, the keys do not match the
    registry, or the global falsified-if is empty.
    """
    assert set(sb.FALSIFIED_IF) == set(MODULE_KEYS)
    for key, text in sb.FALSIFIED_IF.items():
        assert isinstance(text, str) and len(text) >= 20, key
    assert sb.FALSIFIED_IF_GLOBAL
    assert "zero" in sb.FALSIFIED_IF_GLOBAL


def test_the_emergency_modules_name_their_living_gate():
    """The emergency modules' falsified-if names the clinical study.

    FALSIFIED IF: an emergency module's falsified-if does not name a
    controlled study.
    """
    for key in EMERGENCY:
        assert "zero delta" in sb.FALSIFIED_IF[key] or \
            "controlled" in sb.FALSIFIED_IF[key], key


# ---------------------------------------------------------------------------
# 9. The family runner + the declaration
# ---------------------------------------------------------------------------
def test_run_family_runs_the_three_modules(tmp_path):
    """``run_family`` runs a whole family green with throwaway carries.

    FALSIFIED IF: a family's module is refused, a check fails, or the
    family's all_modules_ok is not True.
    """
    for family, keys in sb.FAMILY_KEYS.items():
        doc = sb.run_family(family, carry_dir=tmp_path / family)
        assert doc.get("refused") is False, family
        assert doc["all_modules_ok"] is True, (family, doc["n_all_checks_ok"])
        assert doc["n_modules"] == len(keys), family
        assert doc["floor"] == PHI_INV
        assert doc["receipt"]["sha256"]
        for key in keys:
            assert doc["modules"][key]["all_checks_ok"] is True, (family, key)


def test_the_declaration_and_the_constants():
    """The declaration is present; the constants are the exact anchors.

    FALSIFIED IF: the declaration is empty, or the module binds a rounded
    constant (the asserts in the module would have failed at import).
    """
    assert sb.declaration()
    assert PHI == 1.618033988749895
    assert C_CRIT == 0.563263
    assert C_TARGET == 0.95
    assert F_BASE == 528.0
    assert GAMMA == 0.0118
    assert PHI_INV == 0.6180339887498949
    assert VOID_GUARD == PHI_INV ** 3
    assert LADDER_INVARIANT_HZ == F_BASE * PHI ** 9
