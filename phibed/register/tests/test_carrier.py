# phibed/register/tests/test_carrier.py
# -*- coding: utf-8 -*-
"""Law 176's carrier recursion (Eq 1): the discrete ∇²Φ + the recursion.

The proving tests (the L1 deferral's contract):

 (a) the stencil: the φ-weighted discrete Laplacian is the SECOND DIFFERENCE
  × the φ-scaling, ``∇²Φ_n = Φ·(ψ_{n−1} − 2·ψ_n + ψ_{n+1})``, with NATURAL
  (Neumann) boundaries (the corpus's ``natural_laplacian``);
 (b) the recursion: ``C_{n+1} = (1/Φ)·C_n + Φ·∇²Φ·Ψ_n`` — the closed forms
  (the flat-field φ-retention; the constant-source geometric sum);
 (c) the degenerate proof: the flat-Ψ (no-curvature) case reduces to the
  built φ-retention ``C_{n+1} = (1/Φ)·C_n`` (the built carrier recursion's
  retention term; the fixed point is φ⁻¹, zero approached, never reached);
 (d) the default identity: the DEFAULT ``model="saturating"`` reproduces the
  built person (``PHIBED-6863F9911F69`` / ``[3,8,9,7,9,3,5,5,2,6]``)
  BIT-FOR-BIT;
 (e) the zero-free floors: the carrier-recursion's coherence is floored at
  φ⁻¹ (the corpus's ``phi_floor``), the digits are 1-9 (no zero).

EVERY fixture is the register's own SOURCED table (gene_tables.py); the scan's
signature is the DECLARED LiveEarModel / WaveEar reading (a deterministic
function of the wave-ear readback).
"""
from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from phibed import C_TARGET, GAMMA, PHI, PHI_INV
from phibed.drive.waveform_synth import MODEL_SATURATING, saturating_echo
from phibed.register.carrier import (
    CARRIER_FLOOR,
    MODEL_CARRIER_RECURSION,
    PHI_LAPLACIAN_PHI_WEIGHT,
    PHI_LAPLACIAN_STENCIL,
    carrier_recursion,
    declaration,
    flat_field_degenerate,
    phi_laplacian,
    second_difference,
)
from phibed.register.helix import COHERENCE_FLOOR, dbw_digit_carrier
from phibed.register.seed import (
    GENERATION_CYCLES,
    N_RUNGS,
    build_seed_readout,
    generate,
    make_seed,
)

#: The built default person (the saturating model's BIT-FOR-BIT readings).
BUILT_PERSON_ID = "PHIBED-6863F9911F69"
BUILT_ATOMIC_DIGITS = [3, 8, 9, 7, 9, 3, 5, 5, 2, 6]
#: The default seed's digits (the DBW's initial state).
BUILT_SEED_DIGITS = [2, 8, 9, 7, 9, 2, 4, 4, 1, 6]


def _signature(**over):
    """A scan signature (the live reading's input)."""
    sig = {"chapter": 3, "lane": "ch3", "frame": 123456, "coherence": 0.75}
    sig.update(over)
    return sig


def _psi(digits=None):
    """The field state Ψ: the DBW's digit/carrier state at each rung (digit/9)."""
    digits = BUILT_SEED_DIGITS if digits is None else digits
    return [dbw_digit_carrier(d) for d in digits]


# -- the stencil (the second difference × the φ-scaling) ---------------------
def test_the_stencil_is_the_three_point_second_difference():
    """The stencil is the 3-point second difference [1, −2, 1]."""
    assert PHI_LAPLACIAN_STENCIL == (1.0, -2.0, 1.0)
    assert PHI_LAPLACIAN_PHI_WEIGHT == PHI


def test_second_difference_is_the_plain_stencil_interior():
    """The interior second difference is ψ_{n−1} − 2·ψ_n + ψ_{n+1}."""
    psi = [0.0, 1.0, 4.0, 9.0, 16.0]
    assert second_difference(psi, 1) == pytest.approx(0.0 - 2.0 * 1.0 + 4.0)
    assert second_difference(psi, 2) == pytest.approx(1.0 - 2.0 * 4.0 + 9.0)
    assert second_difference(psi, 3) == pytest.approx(4.0 - 2.0 * 9.0 + 16.0)


def test_second_difference_natural_boundaries():
    """The boundaries are NATURAL (Neumann): the out-of-range neighbour reads
 the boundary value, so a flat field's boundary second difference is 0 (no
 spurious cyclic wrap — the corpus's natural_laplacian)."""
    flat = [0.5] * 4
    for n in range(4):
        assert second_difference(flat, n) == pytest.approx(0.0)
    # the boundary uses the boundary value, NOT the far-end value
    psi = [1.0, 2.0, 3.0]
    assert second_difference(psi, 0) == pytest.approx(1.0 - 2.0 * 1.0 + 2.0)
    assert second_difference(psi, 2) == pytest.approx(2.0 - 2.0 * 3.0 + 3.0)


def test_phi_laplacian_is_the_second_difference_times_the_phi_weight():
    """∇²Φ_n = Φ·(ψ_{n−1} − 2·ψ_n + ψ_{n+1}) at every rung (interior + boundary)."""
    psi = _psi()
    for n in range(N_RUNGS):
        assert phi_laplacian(psi, n) == pytest.approx(
            PHI * second_difference(psi, n), rel=1e-15)
    # the φ-weight is explicit: the Laplacian is Φ × the plain second difference
    assert phi_laplacian(psi, 3) == pytest.approx(PHI * (4.0 / 9.0), rel=1e-15)  # standing seed digits [2,8,9,7,...]: (9 - 2*7 + 9)/9 = 4/9


def test_the_laplacian_refuses_an_empty_field_or_a_bad_rung():
    """An empty field or an out-of-range rung is REFUSED (never a silent no-op)."""
    with pytest.raises(ValueError):
        phi_laplacian([], 0)
    with pytest.raises(ValueError):
        phi_laplacian([0.5, 0.6], 2)
    with pytest.raises(ValueError):
        phi_laplacian([0.5, 0.6], -1)


# -- the recursion's closed forms -------------------------------------------
def test_one_step_is_the_law_176_recursion():
    """One step: C_1 = max((1/Φ)·C_0 + Φ·∇²Φ·Ψ_n, φ⁻¹)."""
    psi = _psi()
    for n in range(N_RUNGS):
        c0 = psi[n]
        got = carrier_recursion(c0, psi, n, 1)
        want = max((1.0 / PHI) * c0 + phi_laplacian(psi, n), PHI_INV)
        assert got == pytest.approx(want, rel=1e-15)


def test_the_closed_form_is_the_geometric_sum():
    """The unfloored recursion is the geometric sum:
 C_k = (1/Φ)^k·C_0 + src·(1−(1/Φ)^k)/(1−1/Φ), src = ∇²Φ_n."""
    psi = _psi()
    for n in (0, 3, 5, 8):
        src = phi_laplacian(psi, n)
        c0 = psi[n]
        for k in (1, 2, 5, 10):
            got = carrier_recursion(c0, psi, n, k, floor=float("-inf"))
            want = (1.0 / PHI) ** k * c0 + src * (
                1.0 - (1.0 / PHI) ** k) / (1.0 - 1.0 / PHI)
            assert got == pytest.approx(want, rel=1e-12)


def test_the_flat_field_degenerate_is_the_pure_phi_retention():
    """The no-curvature / flat-Ψ case: ∇²Φ = 0 ⟹ C_{n+1} = (1/Φ)·C_n
 (the built carrier recursion's retention term), floored at φ⁻¹."""
    for c0 in (PHI_INV, 0.75, 1.0):
        for k in (1, 2, 10):
            got = flat_field_degenerate(c0, k)
            want = max((1.0 / PHI) ** k * c0, PHI_INV)
            assert got == pytest.approx(want, rel=1e-15)


def test_the_flat_field_fixed_point_is_the_phi_ground():
    """The flat-field recursion's fixed point is φ⁻¹ (zero approached, never
 reached — Law 171); the floor is never zero."""
    assert flat_field_degenerate(PHI_INV, 10) == pytest.approx(PHI_INV)
    assert CARRIER_FLOOR == PHI_INV > 0.0


def test_the_kappa_phi_zero_limit_is_the_pure_retention():
    """lim_{κ_φ→0} of Eq 1 kills the φ-correction term Φ·∇²Φ·Ψ_n -> the pure
 φ-retention (the classical / no-curvature reading)."""
    psi = _psi()
    for n in range(N_RUNGS):
        got = carrier_recursion(psi[n], psi, n, GENERATION_CYCLES,
                                kappa_phi=0.0)
        assert got == pytest.approx(
            flat_field_degenerate(psi[n], GENERATION_CYCLES), rel=1e-15)


# -- the degenerate proof ----------------------------------------------------
def test_flat_psi_degenerate_reduces_to_the_built_retention():
    """The flat-Ψ (no-curvature) case of Eq 1 reduces to the BUILT carrier
 recursion's retention term C_{n+1} = (1/Φ)·C_n — the built values, not the
 saturating default's (the saturating model is the declared default
 reading, carried by model='saturating')."""
    psi = _psi()
    flat = [flat_field_degenerate(psi[n], GENERATION_CYCLES)
            for n in range(N_RUNGS)]
    # the built retention: (1/Φ)^k·C_0 floored at φ⁻¹
    for n in range(N_RUNGS):
        assert flat[n] == pytest.approx(
            max((1.0 / PHI) ** GENERATION_CYCLES * psi[n], PHI_INV), rel=1e-15)
    # the flat-field reading is the φ-ground (the built retention's fixed point)
    assert all(c == pytest.approx(PHI_INV) for c in flat)
    # the declared saturating DEFAULT is a separate reading (the built person)
    default = generate(make_seed(_signature()), model=MODEL_SATURATING)
    assert default["generation"]["model"] == MODEL_SATURATING
    assert default["atomic_digits"] != [max(1, min(9, int(round(c * 9))))
                                        for c in flat]


# -- the generation mode -----------------------------------------------------
def test_generate_carrier_recursion_mode_dispatches():
    """model='carrier-recursion' runs Eq 1 and carries the full declaration."""
    seed = make_seed(_signature())
    person = generate(seed, model=MODEL_CARRIER_RECURSION)
    gen = person["generation"]
    assert gen["model"] == MODEL_CARRIER_RECURSION == "carrier-recursion"
    assert gen["n_cycles"] == GENERATION_CYCLES
    assert "Φ·∇²Φ·Ψ_n" in gen["law"]
    carrier = gen["carrier"]
    assert carrier["equation"] == "C_{n+1} = (1/Φ)·C_n + Φ·∇²Φ·Ψ_n"
    assert carrier["stencil"] == list(PHI_LAPLACIAN_STENCIL) == [1.0, -2.0, 1.0]
    assert carrier["phi_weight"] == PHI
    assert carrier["boundaries"] == "natural (Neumann)"
    assert carrier["floor"] == PHI_INV
    # the field state Ψ is the DBW's digit/carrier state
    psi = [dbw_digit_carrier(d) for d in seed["digits"]]
    assert carrier["psi_field"] == pytest.approx(psi, rel=1e-15)
    # the Laplacian field is the φ-weighted second difference
    for n in range(N_RUNGS):
        assert carrier["laplacian_field"][n] == pytest.approx(
            phi_laplacian(psi, n), rel=1e-15)
    # the rungs carry the recursion's per-rung values
    for row in gen["rungs"]:
        n = row["rung"]
        assert row["c0"] == pytest.approx(psi[n], rel=1e-15)
        assert row["c_final"] == pytest.approx(
            carrier_recursion(psi[n], psi, n, GENERATION_CYCLES), rel=1e-15)
        assert row["digit"] == max(1, min(9, int(round(row["c_final"] * 9))))
    # the person's DBW carries the digits (1-9, no zero) + the floors
    assert all(1 <= r["digit"] <= 9 for r in person["dbw"])
    assert all(r["floor"] > 0.0 for r in person["dbw"])


def test_the_two_models_give_different_people():
    """The carrier-recursion reading differs from the declared saturating one."""
    seed = make_seed(_signature())
    sat = generate(seed, model=MODEL_SATURATING)
    car = generate(seed, model=MODEL_CARRIER_RECURSION)
    assert sat["person_id"] != car["person_id"]
    assert sat["atomic_digits"] != car["atomic_digits"]


def test_generate_refuses_an_unknown_model():
    """An unknown generation model is REFUSED (the absent is spoken)."""
    with pytest.raises(ValueError):
        generate(make_seed(_signature()), model="not-a-model")


def test_the_default_model_is_the_saturating_reading():
    """The default (no model=) is the saturating reading (the built default)."""
    person = generate(make_seed(_signature()))
    assert person["generation"]["model"] == MODEL_SATURATING


# -- the default identity (the built values do not drift) --------------------
def test_default_identity_seed_and_person_are_bit_for_bit():
    """The DEFAULT path reproduces the built person BIT-FOR-BIT:
 PHIBED-6863F9911F69 / [3,8,9,7,9,3,5,5,2,6]."""
    readout = build_seed_readout()
    assert readout["seed"]["digits"] == BUILT_SEED_DIGITS
    assert readout["person"]["person_id"] == BUILT_PERSON_ID
    assert readout["person"]["atomic_digits"] == BUILT_ATOMIC_DIGITS
    assert readout["person"]["generation"]["model"] == MODEL_SATURATING


def test_default_identity_the_saturating_recursion_is_unchanged():
    """The default rungs still run the Law-206 saturating model (bit-for-bit)."""
    seed = make_seed(_signature())
    person = generate(seed)
    for row in person["generation"]["rungs"]:
        c = dbw_digit_carrier(seed["digits"][row["rung"]])
        for _ in range(GENERATION_CYCLES):
            c = saturating_echo(c, GAMMA, C_TARGET)
        assert row["c_final"] == pytest.approx(c, rel=1e-12)
        assert row["digit"] == max(1, min(9, int(round(c * 9))))


# -- the zero-free floors ----------------------------------------------------
def test_the_carrier_recursion_is_zero_free():
    """The carrier-recursion's coherence is floored at φ⁻¹ (never zero); the
 digits are 1-9 (no zero; the DBW codec carries no digit 0)."""
    seed = make_seed(_signature())
    person = generate(seed, model=MODEL_CARRIER_RECURSION)
    for row in person["generation"]["rungs"]:
        assert row["c0"] > 0.0
        assert row["c_final"] >= PHI_INV > 0.0
        assert 1 <= row["digit"] <= 9
        assert row["digit_frequency_hz"] > 0.0
    for rung in person["dbw"]:
        assert rung["coherence"] > 0.0
        assert rung["floor"] == COHERENCE_FLOOR > 0.0


# -- the readout threading ---------------------------------------------------
def test_the_readout_threads_the_model():
    """build_seed_readout carries the selected model end-to-end (the person's
 generation block carries it; the default readout's top level is unchanged)."""
    sat = build_seed_readout(model=MODEL_SATURATING)
    car = build_seed_readout(model=MODEL_CARRIER_RECURSION)
    assert sat["person"]["generation"]["model"] == MODEL_SATURATING
    assert car["person"]["generation"]["model"] == MODEL_CARRIER_RECURSION
    assert "model" not in sat # the default readout's top level is unchanged
    assert car["person"]["person_id"] != sat["person"]["person_id"]


def test_the_declaration_carries_the_honest_scope():
    """The declaration() carries the stencil, the φ-weight, the floor, the
 degenerate proof, and the relationship to the declared saturating default."""
    d = declaration()
    assert "second difference × the φ-scaling" in d
    assert "[1, −2, 1]" in d
    assert "NATURAL (Neumann)" in d
    assert "φ⁻¹" in d
    assert "C_{n+1} = (1/Φ)·C_n" in d
    assert "NOT a literal degenerate case of Eq 1" in d
    assert "Law-206" in d
    # the generation declaration carries the same honest scope
    person = generate(make_seed(_signature()), model=MODEL_CARRIER_RECURSION)
    gdecl = person["declaration"]
    assert "DECLARED saturating model" in gdecl
    assert "(the DEFAULT)" in gdecl
    assert "NOT IMPLEMENTED" in gdecl
    assert "carrier-recursion" in gdecl
    assert "∇²Φ" in gdecl


# -- the CLI wiring ----------------------------------------------------------
def _seed_cli():
    from phibed.cli import PhibedCLI
    td = tempfile.TemporaryDirectory()
    cli = PhibedCLI(chain_path=Path(td.name) / "chain.jsonl",
                    chain_dir=Path(td.name) / "sessions")
    return td, cli


def test_cli_seed_model_carrier_recursion_dispatches():
    """`seed --model carrier-recursion` dispatches + seals a WAV-bound receipt."""
    td, cli = _seed_cli()
    try:
        result = cli.command(["seed", "--model", "carrier-recursion"])
    finally:
        td.cleanup()
    assert "error" not in result, result
    assert (result["seed"]["person"]["generation"]["model"]
            == MODEL_CARRIER_RECURSION)
    assert result["receipt"]["input_sha256"]


def test_cli_seed_unknown_model_seals_a_refusal():
    """`seed --model bogus` -> a spoken REFUSED + a sealed receipt."""
    td, cli = _seed_cli()
    try:
        result = cli.command(["seed", "--model", "bogus"])
    finally:
        td.cleanup()
    assert result["seed"] is None
    refusal = result["refusal"]["report"]["refusal"]
    assert refusal["code"] == "R2_SEED_MODEL_RANGE_REFUSED"
    assert "unknown" in refusal["reason"]
    assert result["refusal"]["hash"]
    assert result["receipt"]["seq"] == result["refusal"]["seq"]


def test_cli_seed_default_is_the_saturating_reading():
    """`seed` (no --model) is the DECLARED saturating default."""
    td, cli = _seed_cli()
    try:
        result = cli.command(["seed"])
    finally:
        td.cleanup()
    assert "error" not in result, result
    assert (result["seed"]["person"]["generation"]["model"]
            == MODEL_SATURATING)
    assert result["seed"]["person"]["person_id"] == BUILT_PERSON_ID
