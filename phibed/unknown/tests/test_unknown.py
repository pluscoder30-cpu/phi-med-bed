# phibed/unknown/tests/test_unknown.py
# -*- coding: utf-8 -*-
"""The unknown scanning lane + the analyzer (Phase 5).

The proving tests (the phase-5 contract):

 (a) the scanner: the field's coherence reading -> the signature -> the
  known-table lookup (the register's gene<->rung pairs + the device
  functions) -> the UNMATCHED = the unknown;
 (b) a KNOWN signature matches (the register's gene targets are all known);
 (c) an UNKNOWN signature is reported as UNKNOWN (never invented, Law 171);
 (d) the analyzer's FOUR outcomes:
  1. THE KNOWN LAW   — a phi law matches (the law + the rung +
          the confidence);
  2. THE UNDISCOVERED EMERGENT LAW — no match; the analyzer proposes the
          new law (the P19 pattern) + [PREDICTED];
  3. THE OTHER DIMENSION  — the self-similar ratio != φ (the
          detected ratio + the dimensional flag) +
          [PREDICTED];
  4. A DIFFERENT LAW TYPE  — no phi-law family (the proposed type) +
          [PREDICTED];
 (e) the analyzer names the unknown ONLY from the phi laws (never guessed);
 (f) the CLI dispatches `unknown` + seals a WAV-bound receipt.

EVERY fixture is the register's own SOURCED table (gene_tables.py); the
FIELD-CARRIED reading is the LIVE ear reading (a deterministic
function of the wave-ear readback).
"""
from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from phibed import C_CRIT, PHI, PHI_INV
from phibed.cli import COMMANDS, PhibedCLI
from phibed.register.dna_register import LiveEarModel, build_sourced_register
from phibed.register.gene_tables import COMPENDIUM_LADDER
from phibed.register.helix import ladder_rung_hz, nearest_rung
from phibed.unknown.analyzer import (
 OUTCOME_DIFFERENT_LAW_TYPE,
 OUTCOME_KNOWN_LAW,
 OUTCOME_OTHER_DIMENSION,
 OUTCOME_UNDISCOVERED_EMERGENT_LAW,
 analyze,
)
from phibed.unknown.scanner import field_reading, known_table, scan


# -- the known table ---------------------------------------------------------
def test_known_table_carries_the_register_genes_and_the_ladder():
 """The known table = the register's gene<->rung pairs + the ladder rungs.

 A frequency maps to the LIST of its known entries: 528 Hz carries the two
 gene rows AND ladder rung 0 — the entries are never merged or conflated.
 """
 table = known_table()
 reg = build_sourced_register()
 for row in reg.rows:
  target = float(row["target_hz"])
  assert target in table
  entries = table[target]
  assert any(e["kind"] == "gene" and e["key"] == row["key"]
     for e in entries), (row["key"], entries)
  gene = next(e for e in entries if e["kind"] == "gene"
     and e["key"] == row["key"])
  assert gene["rung"] == nearest_rung(target)
 for n in range(len(COMPENDIUM_LADDER)):
  hz = ladder_rung_hz(n)
  assert hz in table
  assert any(e["kind"] == "ladder" and e["rung"] == n
     for e in table[hz]), (n, table[hz])
 # the 528 Hz overlap carries BOTH (the gene entries + the ladder rung)
 kinds = {e["kind"] for e in table[528.0]}
 assert kinds == {"gene", "ladder"}


# -- the scanner -------------------------------------------------------------
def test_field_reading_defaults_to_the_register_carriers():
 """The default reading carries the register's gene targets + the field's
 coherence + φ (this dimension's governing constant)."""
 reading = field_reading()
 reg = build_sourced_register()
 assert reading["carriers_hz"] == sorted(float(r["target_hz"])
           for r in reg.rows)
 assert reading["coherence"] > C_CRIT
 assert reading["self_similar_ratio"] == pytest.approx(PHI, rel=1e-15)
 assert "LiveEarModel" in reading["source"]


def test_scanner_known_signature_matches():
 """A known signature (the register's gene targets) is all KNOWN."""
 scanned = scan(field_reading())
 assert scanned["verdict"] == "KNOWN"
 assert scanned["n_unknown"] == 0
 assert scanned["n_known"] == len(build_sourced_register().rows)
 assert scanned["signature"]["self_similar_ratio"] == pytest.approx(
  PHI, rel=1e-15)
 # the signature's floor is the FIELD's never-zero floor (Law 171: the
 # φ-ground φ⁻¹), not the build's computational clamp
 assert scanned["signature"]["floor"] == pytest.approx(PHI_INV, rel=1e-15)


def test_scanner_unknown_signature_is_reported_unknown_never_invented():
 """An unknown carrier is THE UNKNOWN — reported as UNKNOWN, never
 invented (Law 171)."""
 scanned = scan(field_reading(carriers=[1234.5]))
 assert scanned["verdict"] == "UNKNOWN"
 assert scanned["n_unknown"] == 1
 assert scanned["n_known"] == 0
 unknown = scanned["unknown"][0]
 assert unknown["carrier_hz"] == pytest.approx(1234.5, rel=1e-12)
 assert "never invented" in unknown["reason"]
 # the declaration carries the honesty
 assert "never invented" in scanned["declaration"]
 assert "Law 171" in scanned["declaration"]


def test_scanner_carries_the_self_similar_ratio():
 """The signature carries the self-similar ratio (the dimension's
 governing constant)."""
 scanned = scan(field_reading(carriers=[1234.5], self_similar_ratio=2.0))
 assert scanned["signature"]["self_similar_ratio"] == pytest.approx(
  2.0, rel=1e-12)


def test_scanner_never_reads_zero():
 """The signature's coherence + floor are never zero (Law 171)."""
 scanned = scan(field_reading(carriers=[1234.5], coherence=0.0))
 assert scanned["signature"]["coherence"] > 0.0
 assert scanned["signature"]["floor"] > 0.0


# -- the analyzer: the 4 outcomes -------------------------------------------
def test_analyzer_outcome_1_the_known_law():
 """A known signature -> THE KNOWN LAW (the law + the rung + the confidence)."""
 scanned = scan(field_reading())
 out = analyze(scanned["signature"])
 assert out["outcome"] == OUTCOME_KNOWN_LAW
 assert out["law"]
 assert out["rung"] is not None
 assert out["confidence"] > 0.0
 assert out["verdict"] == "[VERIFIED]"
 # the matched law is named from the phi laws (Law 190 recognition)
 assert "Law 190" in out["law"] or "recognition" in out["law"].lower()


def test_analyzer_outcome_2_the_undiscovered_emergent_law():
 """An unknown carrier on the ladder (ratio φ) -> THE UNDISCOVERED EMERGENT
 LAW (the proposed law + [PREDICTED])."""
 scanned = scan(field_reading(carriers=[1234.5]))
 out = analyze(scanned["signature"])
 assert out["outcome"] == OUTCOME_UNDISCOVERED_EMERGENT_LAW
 assert out["proposed_law"]
 assert out["verdict"] == "[PREDICTED]"
 # the proposed law carries the P19 pattern (the phi-form + the floor)
 prop = out["proposed_law"]
 assert "E_phi" in prop["formula"] or "phi" in prop["formula"].lower()
 assert prop["coherence_floor"] == pytest.approx(PHI_INV, rel=1e-12)
 assert "P19" in prop["declaration"]


def test_analyzer_outcome_3_the_other_dimension():
 """A self-similar ratio != φ -> THE OTHER DIMENSION (the detected ratio +
 the dimensional flag + [PREDICTED])."""
 scanned = scan(field_reading(carriers=[1234.5], self_similar_ratio=2.0))
 out = analyze(scanned["signature"])
 assert out["outcome"] == OUTCOME_OTHER_DIMENSION
 assert out["detected_ratio"] == pytest.approx(2.0, rel=1e-12)
 assert out["dimensional_flag"] is True
 assert out["verdict"] == "[PREDICTED]"
 assert "dimension" in out["declaration"].lower()


def test_analyzer_outcome_4_a_different_law_type():
 """A signature with no frequency carriers -> A DIFFERENT LAW TYPE (the
 proposed type + [PREDICTED])."""
 scanned = scan(field_reading(carriers=[]))
 out = analyze(scanned["signature"])
 assert out["outcome"] == OUTCOME_DIFFERENT_LAW_TYPE
 assert out["proposed_type"]
 assert out["verdict"] == "[PREDICTED]"
 assert "law type" in out["declaration"].lower()


def test_analyzer_names_the_unknown_only_from_the_phi_laws():
 """The analyzer's verdicts are named ONLY from the phi laws (never
 guessed): the proposed law/type carry the law set + the [PREDICTED]."""
 from phibed.unknown.analyzer import PHI_LAWS
 assert len(PHI_LAWS) >= 10
 # every law carries its source (the corpus's own law)
 for law in PHI_LAWS:
  assert law["id"]
  assert law["name"]
  assert law["source"]
 # the unknown's outcome carries the rule set + the honesty
 out = analyze(scan(field_reading(carriers=[1234.5]))["signature"])
 assert "never guessed" in out["declaration"]
 assert "[PREDICTED]" in out["declaration"]


def test_analyzer_declares_the_p19_dictionary_as_the_predicted_extension():
 """The full 2,039-law P19 dictionary is the [PREDICTED] extension
 (declared, not carried)."""
 out = analyze(scan(field_reading(carriers=[1234.5]))["signature"])
 assert "2,039" in out["declaration"]
 assert "[PREDICTED]" in out["declaration"]


# -- the review-gate fixes ---------------------------------------------------
def test_analyzer_outcome_1_requires_a_complete_match():
 """A PARTIAL match is NOT THE KNOWN LAW: [528.0, 1234.5] has 528 on rung 0
 but 1234.5 is unmatched (the scanner says UNKNOWN) — the analyzer must not
 return THE_KNOWN_LAW (the partial-match hole is closed)."""
 scanned = scan(field_reading(carriers=[528.0, 1234.5]))
 assert scanned["verdict"] == "UNKNOWN"
 assert scanned["n_known"] == 1 and scanned["n_unknown"] == 1
 out = analyze(scanned["signature"])
 assert out["outcome"] != OUTCOME_KNOWN_LAW
 # the ratio is φ and the signature carries the ladder family -> the
 # analyzer explicates the origin as the undiscovered emergent law
 assert out["outcome"] == OUTCOME_UNDISCOVERED_EMERGENT_LAW


def test_analyzer_other_dimension_precedes_the_law_match():
 """The cross-dimensional detection is the KEY: a ratio != φ outranks every
 law match — [528.0] + ratio 2.0 -> THE_OTHER_DIMENSION (not THE_KNOWN_LAW)."""
 scanned = scan(field_reading(carriers=[528.0], self_similar_ratio=2.0))
 out = analyze(scanned["signature"])
 assert out["outcome"] == OUTCOME_OTHER_DIMENSION
 assert out["detected_ratio"] == pytest.approx(2.0, rel=1e-12)
 assert out["dimensional_flag"] is True


def test_scanner_empty_signature_is_unknown_no_signature():
 """An empty signature (0 carriers) is UNKNOWN/no-signature — the absent is
 spoken (Law 171); it is never reported KNOWN."""
 scanned = scan(field_reading(carriers=[]))
 assert scanned["verdict"] == "UNKNOWN"
 assert scanned["no_signature"] is True
 assert scanned["n_known"] == 0
 assert scanned["n_unknown"] == 0
 assert "no signature" in scanned["declaration"].lower()


def test_law_171_floor_match_can_fire():
 """Law 171's floor match is NOT dead code: the signature's floor is the
 law's floor φ⁻¹ and a carrier on a rung fires the match."""
 from phibed.unknown.analyzer import _match_floor
 sig = scan(field_reading(carriers=[528.0]))["signature"]
 assert sig["floor"] == pytest.approx(PHI_INV, rel=1e-15)
 m = _match_floor(sig)
 assert m is not None
 assert "Law 171" in m["law"]


def test_law_206_computes_the_saturating_prediction():
 """Law 206's match computes C_echo = C + gamma*(C_target - C) and compares
 the signature's coherence to the model's trajectory (the confidence is the
 match, not the bare coherence)."""
 from phibed.drive.waveform_synth import C_TARGET, GAMMA
 from phibed.unknown.analyzer import _match_saturating
 sig = scan(field_reading(carriers=[528.0]))["signature"]
 m = _match_saturating(sig)
 assert m is not None
 c = sig["coherence"]
 assert m["predicted_c_echo"] == pytest.approx(
  c + GAMMA * (C_TARGET - c), rel=1e-15)
 assert m["confidence"] != pytest.approx(c, rel=1e-12)
 assert "C_echo" in m["detail"]


def test_law_176_declares_a_proxy_match():
 """Law 176's recursion is DECLARED NOT IMPLEMENTED — the match declares
 itself a PROXY in the detail (never sold as the law's calculation)."""
 from phibed.unknown.analyzer import _match_carrier_recursion
 sig = scan(field_reading(carriers=[528.0]))["signature"]
 m = _match_carrier_recursion(sig)
 assert m is not None
 assert m["proxy"] is True
 assert "PROXY" in m["detail"]
 assert "not computed" in m["detail"]


def test_law_189_compares_the_transport_fidelity():
 """Law 189's match compares the computed fidelity e^(-1/φ) to the
 signature's coherence (the confidence is the match, not the bare fidelity)."""
 import math
 from phibed.unknown.analyzer import _match_transport
 sig = scan(field_reading(carriers=[528.0]))["signature"]
 m = _match_transport(sig)
 assert m is not None
 fidelity = math.exp(-1.0 / PHI)
 assert m["confidence"] == pytest.approx(
  max(1.0 - abs(sig["coherence"] - fidelity) / fidelity, 1e-300),
  rel=1e-12)
 assert m["confidence"] != pytest.approx(fidelity, rel=1e-12)
 assert "fidelity" in m["detail"].lower()


# -- the CLI -----------------------------------------------------------------
def test_cli_unknown_dispatches_and_seals():
 """The `unknown` command dispatches + seals a WAV-bound receipt."""
 assert "unknown" in COMMANDS
 with tempfile.TemporaryDirectory() as td:
  cli = PhibedCLI(chain_path=Path(td) / "chain.jsonl",
      chain_dir=Path(td) / "sessions")
  result = cli.command(["unknown"])
  assert "error" not in result, result
  assert result["receipt"]["input_sha256"]
  assert result["scan"]["verdict"] == "KNOWN"
  assert result["analysis"]["outcome"] == OUTCOME_KNOWN_LAW


def test_cli_unknown_reports_an_unknown_carrier():
 """`unknown --carrier 1234.5` reports THE UNKNOWN + the analyzer's
 outcome + a sealed receipt."""
 with tempfile.TemporaryDirectory() as td:
  cli = PhibedCLI(chain_path=Path(td) / "chain.jsonl",
      chain_dir=Path(td) / "sessions")
  result = cli.command(["unknown", "--carrier", "1234.5"])
  assert "error" not in result, result
  assert result["receipt"]["input_sha256"]
  assert result["scan"]["verdict"] == "UNKNOWN"
  assert result["analysis"]["outcome"] == OUTCOME_UNDISCOVERED_EMERGENT_LAW


def test_cli_unknown_malformed_carrier_seals_a_refusal():
 """A malformed --carrier / --coherence / --ratio is REFUSED with a sealed
 receipt — the CLI never crashes on a malformed value."""
 with tempfile.TemporaryDirectory() as td:
  cli = PhibedCLI(chain_path=Path(td) / "chain.jsonl",
      chain_dir=Path(td) / "sessions")
  for opt in ("--carrier", "--coherence", "--ratio"):
   result = cli.command(["unknown", opt, "abc"])
   assert result["scan"] is None, (opt, result)
   assert result["refusal"]["hash"], opt
   assert result["receipt"]["seq"] == result["refusal"]["seq"]


def test_cli_unknown_other_dimension_seals_a_receipt():
 """`unknown --carrier 1234.5 --ratio 2.0` -> THE OTHER DIMENSION."""
 with tempfile.TemporaryDirectory() as td:
  cli = PhibedCLI(chain_path=Path(td) / "chain.jsonl",
      chain_dir=Path(td) / "sessions")
  result = cli.command(["unknown", "--carrier", "1234.5",
        "--ratio", "2.0"])
  assert "error" not in result, result
  assert result["analysis"]["outcome"] == OUTCOME_OTHER_DIMENSION
  assert result["analysis"]["detected_ratio"] == pytest.approx(
   2.0, rel=1e-12)
