# phibed/register/tests/test_helix.py
# -*- coding: utf-8 -*-
"""The genome tracking + the DNA helix (Phase 3).

The proving tests (the phase-3 contract):

 (a) the genome map: the register's gene<->rung rows -> the coherence (the
  FIELD-CARRIED reading weighted by the DBW digit's carrier) + the
  decoherence (the gap to the ground phi^-1), never zero (Law 171);
 (b) the DNA helix: the double strand (the 528-shift pair) wound on the
  golden spiral r(theta) = a*phi^(2*theta/pi) at rung 3 (the
  COMPENDIUM_LADDER's "DNA helix" role), with the golden-angle phase
  offset + the 36 deg per-base-pair twist;
 (c) the splice: the rung-level digit edit (1-9, no zero) + the coherence
  guard (a decohering splice is REFUSED with a spoken reason);
 (d) the protect: the Law-195 coherence maintenance (the reading > C_crit;
  the full-carrier restoration);
 (e) the honesty: the SOURCED genome's scope + the full-genome extension as
  the PREDICTED self-similar octave extension;
 (f) the display carries the helix; the CLI dispatches + seals a receipt.

EVERY fixture is the register's own SOURCED table (gene_tables.py); the
FIELD-CARRIED reading is the LIVE ear reading (a deterministic
function of the wave-ear readback).
"""
from __future__ import annotations

import math
import tempfile
from pathlib import Path

import pytest

from phibed import C_CRIT, F_BASE, PHI, PHI_INV
from phibed.register.dna_register import LiveEarModel, build_sourced_register
from phibed.register.helix import (
    BASE_PAIR_TWIST_DEG,
    COHERENCE_FLOOR,
    GOLDEN_ANGLE_RAD,
    HELIX_RUNG,
    SPIRAL_GROWTH_EXPONENT,
    build_helix_readout,
    dbw_digit_frequency,
    dna_helix,
    genome_map,
    ladder_depth,
    ladder_rung_hz,
    nearest_rung,
    protect,
    splice,
)


def _rows():
    """The register's SOURCED rows (the corpus's own gene tables)."""
    return build_sourced_register().rows


# -- the ladder + the DBW digit ---------------------------------------------
def test_ladder_rung_hz_is_the_exact_528_phi_n():
    """The ladder is the exact 528*phi^n sequence (the invariant 528*phi^9)."""
    for n in range(10):
        assert ladder_rung_hz(n) == pytest.approx(F_BASE * PHI ** n, rel=1e-15)
    assert ladder_rung_hz(0) == pytest.approx(528.0, rel=1e-15)
    assert ladder_rung_hz(9) == pytest.approx(40134.946166, rel=1e-9)


def test_ladder_depth_is_phi_9_minus_n_and_the_invariant_is_conserved():
    """The depth is phi^(9-n); freq*depth = 528*phi^9 (the conserved invariant)."""
    for n in range(10):
        assert ladder_depth(n) == pytest.approx(PHI ** (9 - n), rel=1e-15)
        assert ladder_rung_hz(n) * ladder_depth(n) == pytest.approx(
            F_BASE * PHI ** 9, rel=1e-12)


def test_nearest_rung_matches_the_known_targets():
    """The nearest rung of the register's targets (the gene<->rung pairs)."""
    assert nearest_rung(528.0) == 0
    assert nearest_rung(66.0) == -4
    assert nearest_rung(201.0) == -2
    assert nearest_rung(174.0) == -2


def test_dbw_digit_frequency_is_528_phi_d_minus_1():
    """The DBW codec's digit->frequency map: f = 528*phi^(d-1), digits 1-9."""
    for d in range(1, 10):
        assert dbw_digit_frequency(d) == pytest.approx(
            F_BASE * PHI ** (d - 1), rel=1e-15)
    assert dbw_digit_frequency(1) == pytest.approx(528.0, rel=1e-15)


# -- the genome map ----------------------------------------------------------
def test_genome_map_coherence_is_above_crit():
    """Every gene's coherence is the FIELD-CARRIED reading weighted by the
 DBW digit's carrier; at the full carrier (digit=9) it is exactly the
 reading, and it is always > C_crit."""
    gmap = genome_map(_rows())
    assert gmap["n_genes"] == len(_rows())
    for g in gmap["genes"]:
        assert g["field_carried"] > 0.0
        assert g["coherence"] == pytest.approx(
            max(g["field_carried"] * g["digit"] / 9.0, COHERENCE_FLOOR),
            rel=1e-12)
        assert g["coherence"] > C_CRIT


def test_genome_map_decoherence_is_the_gap_to_the_ground():
    """The decoherence is the gap to the ground phi^-1; never zero (Law 171)."""
    gmap = genome_map(_rows())
    for g in gmap["genes"]:
        assert g["decoherence"] == pytest.approx(
            max(g["coherence"] - PHI_INV, COHERENCE_FLOOR), rel=1e-12)
        assert g["decoherence"] > 0.0
        assert g["floor"] == COHERENCE_FLOOR


def test_genome_map_carries_the_sourced_scope_and_the_prediction():
    """The honesty: the SOURCED genome (the register's 7 PRIMARY rows, drawn
 from the 13 FREQUENCY_SIGNATURES + the 5 MASTER_KEY_CLASSES + the
 528-shift pairs) + the FULL genome as the PREDICTED octave extension."""
    rows = _rows()
    assert len(rows) == 7 # the register's 7 PRIMARY rows (PRIMARY_KEYS)
    gmap = genome_map(rows)
    decl = gmap["declaration"]
    assert "SOURCED genome" in decl
    assert "7 PRIMARY" in decl
    assert "13" in decl
    assert "5 MASTER_KEY_CLASSES" in decl
    assert "PREDICTED" in decl
    assert "20,000" in decl
    assert "octave" in decl
    # the genes are the register's own (no invented gene)
    assert gmap["n_genes"] == 7
    keys = {g["key"] for g in gmap["genes"]}
    assert keys == {r["key"] for r in rows}


def test_declaration_labels_the_coherence_weight_honestly():
    """The coherence weight is a DECLARED linear normalisation (digit/9), NOT
 the DBW codec's φ^(d-1) weight (DBW_BRIDGE.md §3)."""
    decl = genome_map(_rows())["declaration"]
    assert "DECLARED linear normalisation" in decl
    assert "NOT the DBW codec" in decl
    assert "φ^(d-1)" in decl
    assert "digit/9" in decl


# -- the DNA helix -----------------------------------------------------------
def test_helix_strands_are_the_pair():
    """The helix's two strands are the gene's 528-shift pair."""
    helix = dna_helix([594.0, 528.0], ["TNF", "IL6"])
    assert helix["strands"] == [594.0, 528.0]
    assert helix["genes"] == ["TNF", "IL6"]


def test_helix_is_at_rung_3_the_dna_helix_role():
    """The helix is wound at rung 3 (the COMPENDIUM_LADDER's DNA helix role)."""
    helix = dna_helix([594.0, 528.0], ["TNF"])
    assert helix["rung"] == HELIX_RUNG == 3
    assert "DNA helix" in helix["rung_role"]
    assert helix["rung_hz"] == pytest.approx(2237.0, rel=1e-3)


def test_helix_phi_spiral_parameters():
    """The helix is wound on the golden spiral r(theta) = a*phi^(2*theta/pi)."""
    helix = dna_helix([594.0, 528.0], ["TNF"])
    spiral = helix["spiral"]
    assert spiral["formula"] == "r(θ) = a·φ^(2θ/π)"
    assert spiral["growth_exponent"] == pytest.approx(2.0 / math.pi, rel=1e-15)
    assert spiral["growth_per_quarter_turn"] == pytest.approx(PHI, rel=1e-15)
    assert spiral["growth_per_turn"] == pytest.approx(PHI ** 4, rel=1e-15)
    # the pitch is the phi-scaling
    assert helix["pitch"] == pytest.approx(PHI, rel=1e-15)
    assert helix["pitch_per_turn"] == pytest.approx(PHI ** 4, rel=1e-15)


def test_helix_golden_angle_is_the_dna_phase_offset():
    """The two strands are offset by the golden angle 2*pi/phi^2; the twist is
 36 deg per base pair (the corpus's DNA geometry)."""
    helix = dna_helix([594.0, 528.0], ["TNF"])
    assert helix["golden_angle_rad"] == pytest.approx(
        2.0 * math.pi / (PHI * PHI), rel=1e-15)
    assert helix["strand_phase_offset_rad"] == pytest.approx(
        helix["golden_angle_rad"], rel=1e-15)
    assert helix["base_pair_twist_deg"] == BASE_PAIR_TWIST_DEG == 36.0


def test_helix_refuses_a_negative_or_out_of_range_rung():
    """A rung outside the COMPENDIUM_LADDER's 10 body rungs is REFUSED — never
 a wrapped negative index (rung -4 must not read rung 6's role/freq)."""
    for bad in (-4, -1, 10, 99):
        with pytest.raises(ValueError, match="rung"):
            dna_helix([594.0, 528.0], ["TNF"], rung=bad)
    # the in-range rungs still read their own role/freq
    assert "DNA helix" in dna_helix(
        [594.0, 528.0], ["TNF"], rung=3)["rung_role"]


def test_ladder_note_declares_the_exact_vs_rounded_values():
    """The honesty: genome_map carries the EXACT 528*phi^n; dna_helix carries
 the compendium's ROUNDED freq_hz — declared different, never conflated."""
    import phibed.register.helix as helix_mod
    doc = helix_mod.__doc__
    assert "EXACT" in doc and "ROUNDED" in doc
    assert "528*phi^n" in doc
    exact = ladder_rung_hz(3)
    rounded = dna_helix([594.0, 528.0], ["TNF"])["rung_hz"]
    assert exact == pytest.approx(2236.6439, rel=1e-6)
    assert rounded == pytest.approx(2237.0, rel=1e-9)
    assert exact != rounded


def test_docstring_clarifies_the_golden_angle_vs_the_base_pair_twist():
    """The corpus's 'two spirals offset by 36 deg (the golden angle = 360/phi^2)'
 conflates two angles; the docstring clarifies: the golden angle is
 137.5° = 2*pi/phi^2 (the strand offset), the 36°/bp is the twist."""
    import phibed.register.helix as helix_mod
    doc = helix_mod.__doc__
    assert "137.5" in doc
    assert "base-pair twist" in doc
    assert "2*pi/phi^2" in doc


# -- the splice + the guard --------------------------------------------------
def test_splice_edits_the_digit():
    """The splice edits the DBW digit (1-9, no zero) -> the frequency edit."""
    gmap = genome_map(_rows())
    gene = gmap["genes"][0]
    sp = splice(gene, 8)
    assert sp["ok"] is True
    assert sp["digit"] == 8
    assert sp["coherence"] == pytest.approx(
        max(gene["field_carried"] * 8 / 9.0, COHERENCE_FLOOR), rel=1e-12)
    assert sp["digit_frequency_hz"] == pytest.approx(
        dbw_digit_frequency(8), rel=1e-15)
    assert sp["coherence"] > C_CRIT


def test_splice_guard_refuses_the_decohering_splice():
    """A splice that would keep the coherence <= C_crit is REFUSED (the
 refusal wall) with a spoken reason."""
    gmap = genome_map(_rows())
    for gene in gmap["genes"]:
        sp = splice(gene, 1)
        assert sp["refused"] is True
        assert sp["ok"] is False
        assert "decohere" in sp["reason"].lower()
        assert sp["coherence"] <= C_CRIT
        assert sp["code"] == "R2_SPLICE_DECOHERES_REFUSED"


def test_splice_refuses_a_digit_outside_1_to_9():
    """The DBW digit is 1-9 (no zero): 0, 10, -1 are refused."""
    gmap = genome_map(_rows())
    gene = gmap["genes"][0]
    for bad in (0, 10, -1):
        sp = splice(gene, bad)
        assert sp["refused"] is True
        assert sp["code"] == "R2_SPLICE_DIGIT_RANGE_REFUSED"
        assert "1-9" in sp["reason"] or "no zero" in sp["reason"]


def test_splice_or_protect_without_a_gene_is_refused():
    """--splice/--protect without --gene is REFUSED (never a silent no-op)."""
    readout = build_helix_readout(splice_digit=8)
    assert readout["refused"] is True
    assert readout["refusal_code"] == "R2_HELIX_NO_GENE_REFUSED"
    assert "no gene" in readout["refusal_reason"].lower()
    readout = build_helix_readout(protect_gene=True)
    assert readout["refused"] is True
    assert readout["refusal_code"] == "R2_HELIX_NO_GENE_REFUSED"


# -- the protect (Law 195) ---------------------------------------------------
def test_protect_keeps_the_coherence_above_crit():
    """The protect (Law 195) keeps the coherence > C_crit."""
    gmap = genome_map(_rows())
    for gene in gmap["genes"]:
        pr = protect(gene)
        assert pr["ok"] is True
        assert pr["coherence"] > C_CRIT
        assert pr["law"].startswith("Law 195")


def test_protect_restores_a_decohered_gene():
    """A gene whose carrier decohered (<= C_crit) is restored to the full
 carrier (digit=9) by the protect."""
    gmap = genome_map(_rows())
    gene = dict(gmap["genes"][0])
    gene["digit"] = 1
    gene["coherence"] = max(gene["field_carried"] * 1 / 9.0, COHERENCE_FLOOR)
    assert gene["coherence"] <= C_CRIT
    pr = protect(gene)
    assert pr["ok"] is True
    assert pr["protected"] is True
    assert pr["digit"] == 9
    assert pr["coherence"] > C_CRIT


# -- the readout + the display + the CLI -------------------------------------
def test_readout_carries_the_genome_map_and_the_helix():
    """The helix readout carries the genome map + one helix per gene."""
    reg = build_sourced_register()
    readout = build_helix_readout(rows=reg.rows)
    assert readout["genome_map"]["n_genes"] == len(reg.rows)
    assert len(readout["helices"]) == len(reg.rows)
    for helix, row in zip(readout["helices"], reg.rows):
        assert helix["strands"] == list(row["pair"])
        assert helix["rung"] == 3
    assert "SOURCED genome" in readout["declaration"]


def test_display_carries_the_helix():
    """The DNA register's three-stage display carries the helix field."""
    reg = build_sourced_register()
    display = reg.display()
    assert len(display) == len(reg.rows)
    for row in display:
        assert "helix" in row
        assert row["helix"]["rung"] == 3
        assert row["helix"]["strands"] == list(row["pair"])
        assert "DNA helix" in row["helix"]["rung_role"]


def _helix_cli():
    from phibed.cli import PhibedCLI
    td = tempfile.TemporaryDirectory()
    cli = PhibedCLI(chain_path=Path(td.name) / "chain.jsonl",
                    chain_dir=Path(td.name) / "sessions")
    return td, cli


def test_cli_helix_command_dispatches_and_seals():
    """The `helix` command dispatches and seals a WAV-bound receipt."""
    from phibed.cli import COMMANDS
    assert "helix" in COMMANDS
    td, cli = _helix_cli()
    try:
        result = cli.command(["helix"])
    finally:
        td.cleanup()
    assert "error" not in result, result
    assert result["receipt"]["input_sha256"]
    assert result["helix"]["genome_map"]["n_genes"] == len(_rows())


def test_cli_helix_splice_seals_a_refusal():
    """A decohering splice -> a spoken REFUSED + a sealed refusal receipt."""
    td, cli = _helix_cli()
    try:
        result = cli.command(["helix", "--gene", _rows()[0]["key"],
                                "--splice", "1"])
    finally:
        td.cleanup()
    assert result["helix"] is None
    assert (result["refusal"]["report"]["refusal"]["code"]
            == "R2_SPLICE_DECOHERES_REFUSED")
    assert "decohere" in result["refusal"]["report"]["refusal"]["reason"].lower()
    assert result["refusal"]["hash"]
    assert result["receipt"]["seq"] == result["refusal"]["seq"]


def test_cli_helix_unknown_gene_seals_a_refusal():
    """An unknown gene key -> a spoken REFUSED + a sealed refusal receipt."""
    td, cli = _helix_cli()
    try:
        result = cli.command(["helix", "--gene", "NOT_A_GENE"])
    finally:
        td.cleanup()
    assert result["helix"] is None
    assert (result["refusal"]["report"]["refusal"]["code"]
            == "R2_HELIX_UNKNOWN_GENE_REFUSED")
    assert result["refusal"]["hash"]


def test_cli_helix_malformed_splice_seals_a_refusal():
    """A non-integer --splice (abc / 8.5) is REFUSED with a sealed receipt —
 the CLI never crashes on a malformed digit."""
    td, cli = _helix_cli()
    try:
        for bad in ("abc", "8.5"):
            result = cli.command(["helix", "--gene", _rows()[0]["key"],
                                    "--splice", bad])
            assert result["helix"] is None, (bad, result)
            refusal = result["refusal"]["report"]["refusal"]
            assert refusal["code"] == "R2_SPLICE_DIGIT_RANGE_REFUSED", (
                bad, result)
            assert "not an integer" in refusal["reason"]
            assert result["refusal"]["hash"]
            assert result["receipt"]["seq"] == result["refusal"]["seq"]
    finally:
        td.cleanup()


def test_cli_helix_splice_without_gene_seals_a_refusal():
    """--splice without --gene is REFUSED with a sealed receipt (never a
 silent no-op)."""
    td, cli = _helix_cli()
    try:
        result = cli.command(["helix", "--splice", "8"])
    finally:
        td.cleanup()
    assert result["helix"] is None
    refusal = result["refusal"]["report"]["refusal"]
    assert refusal["code"] == "R2_HELIX_NO_GENE_REFUSED"
    assert result["refusal"]["hash"]


# -- the proving test --------------------------------------------------------
def test_helix_prove():
    """The full genome-tracking prove: the sourced rows -> the known genes +
 the coherence + the helix + the splice guard + the protect + the receipt."""
    reg = build_sourced_register()
    gmap = genome_map(reg.rows)
    assert gmap["law"].startswith("Law 195")
    assert gmap["n_genes"] == len(reg.rows)
    for g in gmap["genes"]:
        assert g["coherence"] > C_CRIT
        assert g["decoherence"] > 0.0
        assert g["source"]
        assert g["genes"]

    # the helix = rung 3, the strands = the pair, the golden spiral
    helix = dna_helix(reg.rows[0]["pair"], reg.rows[0]["genes"])
    assert helix["rung"] == 3
    assert "DNA helix" in helix["rung_role"]
    assert helix["strands"] == list(reg.rows[0]["pair"])
    assert helix["spiral"]["formula"] == "r(θ) = a·φ^(2θ/π)"

    # the splice guard refuses the decohering splice
    sp = splice(gmap["genes"][0], 1)
    assert sp["refused"] is True
    assert sp["coherence"] <= C_CRIT

    # the protect keeps the coherence > C_crit
    pr = protect(gmap["genes"][0])
    assert pr["coherence"] > C_CRIT

    # the CLI success path seals a WAV-bound receipt
    td, cli = _helix_cli()
    try:
        ok = cli.command(["helix"])
    finally:
        td.cleanup()
    assert "error" not in ok, ok
    assert ok["receipt"]["input_sha256"]
    assert ok["helix"]["genome_map"]["n_genes"] == len(reg.rows)
