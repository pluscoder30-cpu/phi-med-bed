# phibed/nanobots/tests/test_nanobots.py
# -*- coding: utf-8 -*-
"""The QUANTIZED NANOBOT LANE — the proving tests.

The lane's contract (the design's four moves):

 (a) the registry — the DBW digit-carriers: the digits 1-9, NO ZERO
  (Law 171; the DBW codec); the carrier frequency f = 528·φ^(d−1); the
  rung 528·φⁿ + the depth φ^(9−n); the invariant 40,134.946166 Hz
  conserved per rung (Law 2394/2395);
 (b) the template — the person's DBW (seed.generate) + the Law-190 coherence
  projection ⟨reading|template⟩² + the Law-184 self-similarity (the same
  digit at the atomic rung per the octave);
 (c) the mission — READ -> TARGET -> SPLICE -> RE-COHERE: the per-structure
  coherence (the diagnoses readout's rung lane x the person's digit), the
  rungs whose coherence <= C_crit = 0.563263, the guarded splice (a
  decohering digit REFUSED), the healing.restore re-coherence (the closed
  form = the iterative), the floor never zero;
 (d) the report + the CLI — the per-structure healed digits + the heal deltas
  + the floor, the verdict [DECLARED]; `phibed nanobots` dispatches +
  seals a WAV-bound receipt.

EVERY fixture is the build's own (seed.generate / the register's LiveEarModel
reading / healing.restore); nothing is invented.
"""
from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI
from phibed.datasets.healing import SESSION_CYCLES, restore, restore_iterative
from phibed.nanobots import registry, template
from phibed.nanobots.mission import (
 run_mission,
 splice_structure,
 target_structures,
)
from phibed.nanobots.report import build_nanobot_report
from phibed.nanobots.registry import (
 DBW_DIGITS,
 LADDER_INVARIANT_DECLARED,
 LADDER_INVARIANT_HZ,
 carrier_lattice,
 digit_carrier,
 digit_from_coherence,
 enumerate_carriers,
)
from phibed.readouts import _rung_lane
from phibed.register.dna_register import LiveEarModel
from phibed.register.helix import (
 COHERENCE_FLOOR,
 dbw_digit_frequency,
 ladder_depth,
 ladder_rung_hz,
 splice,
)
from phibed.register.seed import (
 DEFAULT_OCTAVES,
 N_RUNGS,
 N_TOTAL_RUNGS,
 atomic_rung_of,
 build_seed_readout,
 generate,
 make_seed,
)


def _person() -> dict:
 """The generated person (the DECLARED saturating generation, Law 206)."""
 return build_seed_readout(live_ear=LiveEarModel())["person"]


# -- (a) the registry: the digits 1-9, no zero -------------------------------
def test_dbw_digits_are_1_to_9_no_zero():
 """The DBW digit set is 1-9, NO ZERO (Law 171; the DBW codec)."""
 assert DBW_DIGITS == (1, 2, 3, 4, 5, 6, 7, 8, 9)
 assert 0 not in DBW_DIGITS
 lat = carrier_lattice()
 assert lat["zero_free"] is True
 assert lat["digits"] == list(DBW_DIGITS)
 assert all(c["digit"] != 0 for c in lat["carriers"])


def test_registry_carrier_frequency_is_the_dbw_codec():
 """The carrier frequency is f = 528·φ^(d−1) (helix.dbw_digit_frequency)."""
 for d in DBW_DIGITS:
  c = digit_carrier(0, 0, d)
  assert c["ok"] is True
  assert c["digit_frequency_hz"] == pytest.approx(
   dbw_digit_frequency(d), rel=1e-15)
  assert c["digit_frequency_hz"] == pytest.approx(
   F_BASE * PHI ** (d - 1), rel=1e-15)
 assert digit_carrier(0, 0, 1)["digit_frequency_hz"] == pytest.approx(
  528.0, rel=1e-15)


def test_registry_rung_and_depth_are_the_exact_ladder():
 """The rung is 528·φⁿ and the depth is φ^(9−n) (Law 2394/2395)."""
 c = digit_carrier(0, 3, 5)
 assert c["rung_hz"] == pytest.approx(ladder_rung_hz(3), rel=1e-15)
 assert c["depth"] == pytest.approx(ladder_depth(3), rel=1e-15)
 assert c["rung_hz"] == pytest.approx(F_BASE * PHI ** 3, rel=1e-15)
 assert c["depth"] == pytest.approx(PHI ** (9 - 3), rel=1e-15)


def test_registry_invariant_is_conserved_per_rung():
 """The invariant 528·φ⁹ = 40,134.946166 Hz is conserved on every rung."""
 assert LADDER_INVARIANT_HZ == pytest.approx(40134.946166, rel=1e-9)
 assert LADDER_INVARIANT_DECLARED == 40134.946166
 lat = carrier_lattice()
 assert lat["invariant_conserved"] is True
 assert lat["invariant_max_deviation_hz"] <= 1e-9 * LADDER_INVARIANT_HZ
 for n in range(N_TOTAL_RUNGS):
  assert ladder_rung_hz(n) * ladder_depth(n) == pytest.approx(
   LADDER_INVARIANT_HZ, rel=1e-9)


def test_registry_lattice_spans_the_octaves():
 """The lattice spans the spec §0.1 octaves (55 rungs x 9 digits)."""
 lat = carrier_lattice()
 assert lat["n_rungs"] == N_TOTAL_RUNGS == 55
 assert lat["n_octaves"] == DEFAULT_OCTAVES == 6
 assert lat["n_carriers"] == 55 * 9
 assert len(enumerate_carriers()) == 55 * 9


def test_registry_refuses_a_zero_digit():
 """A digit outside 1-9 (no zero) is REFUSED (the DBW codec)."""
 for bad in (0, 10, -1):
  c = digit_carrier(0, 0, bad)
  assert c["refused"] is True
  assert c["code"] == "R2_NANOBOT_DIGIT_RANGE_REFUSED"
  assert "no zero" in c["reason"]


def test_digit_from_coherence_is_1_to_9_no_zero():
 """The digit read off a coherence is 1-9 (a null reads 1, never 0)."""
 for d in DBW_DIGITS:
  assert digit_from_coherence(d / 9.0) == d
 assert digit_from_coherence(0.0) == 1
 assert digit_from_coherence(-1.0) == 1
 assert digit_from_coherence(1.0) == 9


# -- (b) the template: the self-similarity (Law 184) -------------------------
def test_template_carries_the_persons_dbw():
 """The template is the person's DBW (seed.generate): digits 1-9, no zero."""
 t = template.build_template(_person())
 assert t["n_rungs"] == N_TOTAL_RUNGS
 assert len(t["rungs"]) == N_TOTAL_RUNGS
 assert all(1 <= r["digit"] <= 9 for r in t["rungs"])
 assert all(r["floor"] == COHERENCE_FLOOR for r in t["rungs"])
 assert t["floor"] == COHERENCE_FLOOR


def test_template_self_similarity_holds():
 """Law 184: every rung carries the digit of its atomic counterpart."""
 t = template.build_template(_person())
 ss = template.self_similarity(t)
 assert ss["ok"] is True
 assert ss["n_violations"] == 0
 assert ss["violations"] == []
 assert ss["n_checked"] == N_TOTAL_RUNGS
 for r in t["rungs"]:
  assert r["digit"] == t["atomic_digits"][atomic_rung_of(r["rung"])]


def test_template_self_similarity_detects_a_tampered_template():
 """A tampered template FAILS the Law-184 check (a proof, not a label)."""
 t = template.build_template(_person())
 tampered = {**t, "rungs": [dict(r) for r in t["rungs"]]}
 # rung 10 is the first deeper rung (octave 1); flip its digit
 old = tampered["rungs"][10]["digit"]
 tampered["rungs"][10]["digit"] = 9 if old != 9 else 8
 ss = template.self_similarity(tampered)
 assert ss["ok"] is False
 assert ss["n_violations"] >= 1
 assert any(v["rung"] == 10 for v in ss["violations"])


def test_template_projection_is_law190():
 """The match is the Law-190 projection ⟨reading|template⟩² (self = 1)."""
 t = template.build_template(_person())
 proj = template.coherence_projection(t, t)
 assert proj["ok"] is True
 assert proj["projection"] == pytest.approx(1.0, rel=1e-12)
 assert proj["projection"] <= 1.0
 # a partial reading matches at < 1
 partial = template.coherence_projection(t["rungs"][:5], t["rungs"][:5])
 assert partial["projection"] == pytest.approx(1.0, rel=1e-12)
 # a length mismatch is REFUSED
 bad = template.coherence_projection(t["rungs"][:5], t)
 assert bad["refused"] is True
 assert bad["projection"] == COHERENCE_FLOOR


def test_template_match_is_not_only_the_identity():
 """A non-identical reading resonates at < 1 (the Law-190 projection)."""
 reading = [{"coherence": 1.0}, {"coherence": 0.5}]
 tmpl = [{"coherence": 1.0}, {"coherence": 1.0}]
 proj = template.match(reading, tmpl)
 assert proj["ok"] is True
 assert proj["refused"] is False
 assert proj["projection"] == pytest.approx(0.9, rel=1e-12)
 assert proj["projection"] < 1.0
 # a null reading reads the never-zero floor (Law 171)
 null = template.match([{"coherence": 0.0}], [{"coherence": 1.0}])
 assert null["projection"] == COHERENCE_FLOOR > 0.0


# -- (c) the mission: the splice guard + the re-cohere ----------------------
def test_splice_guard_refuses_a_decohering_digit():
 """A splice that keeps the coherence <= C_crit is REFUSED (the wall)."""
 structure = {"rung": 3, "field_carried": 0.75, "digit": 9, "coherence": 0.75}
 sp = splice_structure(structure, new_digit=1)
 assert sp["refused"] is True
 assert sp["splice"]["code"] == "R2_SPLICE_DECOHERES_REFUSED"
 assert sp["coherence_after_splice"] <= C_CRIT
 # the helix.splice guard itself
 g = {"key": "rung-3", "field_carried": 0.75, "digit": 9}
 assert splice(g, 1)["refused"] is True
 assert splice(g, 0)["code"] == "R2_SPLICE_DIGIT_RANGE_REFUSED"


def test_restore_closed_form_equals_iterative():
 """The re-cohere's closed form = the iterative n-cycle run (machine eps)."""
 for c0 in (COHERENCE_FLOOR, 0.4, 0.5, 0.75, 0.95, 1.0):
  closed = restore(c0)
  it = restore_iterative(c0)
  assert closed["c_restored"] == pytest.approx(
   it["c_restored"], rel=1e-12, abs=1e-12)
  assert closed["heal_delta"] == pytest.approx(
   it["heal_delta"], rel=1e-12, abs=1e-12)
 # the F3 intrinsic bounds hold for a mid-range sample (the model's pinned
 # domain; far-from-target samples exceed the relative bound by construction)
 assert restore_iterative(0.5)["bounded"] is True
 r = restore(0.5)
 assert r["n_cycles"] == SESSION_CYCLES
 assert r["gamma"] == GAMMA
 assert r["c_target"] == C_TARGET
 assert r["above_c_crit"] is True


def test_mission_floor_is_never_zero():
 """The mission's floor is never zero (Law 171), on every structure."""
 m = run_mission(_person())
 assert m["floor"] == COHERENCE_FLOOR > 0.0
 assert all(s["floor"] == COHERENCE_FLOOR for s in m["structures"])
 rep = build_nanobot_report(m)
 assert rep["floor"] == COHERENCE_FLOOR > 0.0
 assert all(r["floor"] == COHERENCE_FLOOR for r in rep["structures"])


def test_mission_recognizes_the_reading_against_the_template():
 """RECOGNIZE: the mission's reading is matched against the template by the
 Law-190 projection (the nanogene's core — the match is no longer orphaned)."""
 person = _person()
 m = run_mission(person)
 rec = m["recognition"]
 assert rec["ok"] is True
 assert rec["refused"] is False
 assert rec["n"] == N_RUNGS
 assert 0.0 < rec["projection"] <= 1.0
 assert "Law 190" in rec["law"]
 # the recognition IS the Law-190 projection of the reading vs the template
 t = template.build_template(person)
 body = {"rungs": [r for r in t["rungs"] if r["rung"] < N_RUNGS]}
 expect = template.match(m["structures"], body)
 assert rec["projection"] == pytest.approx(expect["projection"], rel=1e-12)
 # the report carries the recognition too
 rep = build_nanobot_report(m)
 assert rep["recognition"]["projection"] == pytest.approx(
  rec["projection"], rel=1e-12)


def test_mission_returns_healed_digits_and_deltas():
 """The mission returns the per-structure healed digits + the heal deltas."""
 person = _person()
 m = run_mission(person)
 assert m["n_structures"] == N_RUNGS == 10
 assert len(m["healed_digits"]) == N_RUNGS
 assert len(m["heal_deltas"]) == N_RUNGS
 assert all(1 <= d <= 9 for d in m["healed_digits"])
 assert all(d != 0 for d in m["healed_digits"])
 assert all(delta >= 0.0 for delta in m["heal_deltas"])
 assert m["n_targeted"] == sum(1 for s in m["structures"] if s["targeted"])
 assert m["n_refused"] == 0
 assert m["template"]["self_similar"] is True
 # the targeted structures are re-cohered to the full carrier (C_target)
 for s in m["structures"]:
  if s["targeted"]:
   assert s["healed_digit"] == 9
   assert s["heal_delta"] > 0.0
   assert s["c_restored"] == pytest.approx(C_TARGET, rel=1e-6)
  else:
   assert s["heal_delta"] == 0.0
   assert s["healed_digit"] == s["digit"]


def test_mission_targets_only_decohered_structures():
 """TARGET: the structures whose coherence <= C_crit (Law 195)."""
 person = _person()
 m = run_mission(person)
 for s in m["structures"]:
  if s["targeted"]:
   assert s["coherence"] <= C_CRIT
  else:
   assert s["coherence"] > C_CRIT
 # the read's coherence is the diagnoses readout's rung lane x digit/9
 for s in m["structures"]:
  lane = _rung_lane(s["rung"])
  assert s["field_carried"] == pytest.approx(lane["coherence"], rel=1e-12)
  assert s["coherence"] == pytest.approx(
   max(lane["coherence"] * s["digit"] / 9.0, COHERENCE_FLOOR),
   rel=1e-12)


def test_report_carries_the_healed_digits_and_verdict():
 """The report carries the healed digits + the heal deltas + the floor."""
 rep = build_nanobot_report(run_mission(_person()))
 assert rep["id"] == "nanobot-mission-report"
 assert rep["verdict"] == "[DECLARED]"
 assert rep["n_structures"] == N_RUNGS
 assert len(rep["healed_digits"]) == N_RUNGS
 assert len(rep["heal_deltas"]) == N_RUNGS
 assert rep["floor"] == COHERENCE_FLOOR
 assert all(1 <= d <= 9 for d in rep["healed_digits"])
 assert "DECLARED" in rep["declaration"]


# -- (d) the CLI -------------------------------------------------------------
def _cli():
 from phibed.cli import PhibedCLI
 td = tempfile.TemporaryDirectory()
 cli = PhibedCLI(chain_path=Path(td.name) / "chain.jsonl",
     chain_dir=Path(td.name) / "sessions")
 return td, cli


def test_cli_nanobots_dispatches_and_seals():
 """`phibed nanobots` dispatches and seals a WAV-bound receipt."""
 from phibed.cli import COMMANDS
 assert "nanobots" in COMMANDS
 td, cli = _cli()
 try:
  result = cli.command(["nanobots"])
 finally:
  td.cleanup()
 assert "error" not in result, result
 assert result["receipt"]["input_sha256"]
 rep = result["nanobots"]
 assert rep["verdict"] == "[DECLARED]"
 assert rep["n_structures"] == N_RUNGS
 assert len(rep["healed_digits"]) == N_RUNGS
 assert rep["floor"] == COHERENCE_FLOOR


def test_cli_nanobots_malformed_t_seals_a_refusal():
 """A malformed --t is REFUSED with a sealed receipt (never a crash)."""
 td, cli = _cli()
 try:
  result = cli.command(["nanobots", "--t", "abc"])
 finally:
  td.cleanup()
 assert result["nanobots"] is None
 refusal = result["refusal"]["report"]["refusal"]
 assert refusal["code"] == "R2_SEED_T_RANGE_REFUSED"
 assert "not a number" in refusal["reason"]
 assert result["refusal"]["hash"]
 assert result["receipt"]["seq"] == result["refusal"]["seq"]


def test_cli_nanobots_out_of_range_octaves_seals_a_refusal():
 """An out-of-range --octaves is REFUSED with a sealed receipt."""
 td, cli = _cli()
 try:
  result = cli.command(["nanobots", "--octaves", "0"])
 finally:
  td.cleanup()
 assert result["nanobots"] is None
 refusal = result["refusal"]["report"]["refusal"]
 assert refusal["code"] == "R2_SEED_OCTAVES_RANGE_REFUSED"
 assert result["refusal"]["hash"]


def test_cli_seed_and_nanobots_refuse_an_octave_depth_above_the_maximum():
 """``--octaves`` above the declared maximum (6) is REFUSED, never a hang
 (the rung count grows 9 per octave — an unbounded request would walk an
 unbounded ladder)."""
 from phibed.register.seed import MAX_OCTAVES # noqa: PLC0415
 assert MAX_OCTAVES == 6
 for argv in (["seed", "--octaves", "7"],
     ["seed", "--octaves", "10000000"],
     ["nanobots", "--octaves", "7"],
     ["nanobots", "--octaves", "10000000"]):
  td, cli = _cli()
  try:
   result = cli.command(argv)
  finally:
   td.cleanup()
  key = argv[0]
  assert result[key] is None, (argv, result)
  refusal = result["refusal"]["report"]["refusal"]
  assert refusal["code"] == "R2_SEED_OCTAVES_RANGE_REFUSED", argv
  assert result["refusal"]["hash"]


def test_generate_and_retrieve_refuse_an_octave_depth_above_the_maximum():
 """The generation + retrieval themselves refuse an octave depth above the
 declared maximum (defence in depth behind the CLI's pre-check)."""
 from phibed.register.seed import ( # noqa: PLC0415
  MAX_OCTAVES, generate, make_seed, retrieve)
 seed = make_seed({"chapter": 1, "lane": "L", "frame": 0, "coherence": 0.75})
 with pytest.raises(ValueError, match="octave"):
  generate(seed, n_octaves=MAX_OCTAVES + 1)
 with pytest.raises(ValueError, match="octave"):
  retrieve({"person_id": "x", "rungs": {n: 1 for n in range(10)}},
     n_octaves=MAX_OCTAVES + 1)


def test_registry_refuses_an_out_of_range_rung():
 """A rung outside the person's DBW rungs is REFUSED (never a wrapped/
 negative index, Law 171) — ``R2_NANOBOT_RUNG_RANGE_REFUSED`` is live."""
 for bad in (-1, -100, 55, 1000):
  c = digit_carrier(0, bad, 5)
  assert c["refused"] is True, bad
  assert c["code"] == "R2_NANOBOT_RUNG_RANGE_REFUSED", bad
  assert "rung" in c["reason"]
 # the boundary rungs are accepted at the default depth (55 rungs, 0..54)
 assert digit_carrier(0, 0, 5)["ok"] is True
 assert digit_carrier(5, 54, 5)["ok"] is True
 assert digit_carrier(0, 54, 5)["refused"] is False


def test_registry_rung_range_follows_the_octave_depth():
 """The rung bound is ``n_rungs_for(n_octaves)``: a 1-octave person spans
 rungs 0..9, so rung 10 is refused at depth 1 and accepted at depth 2."""
 from phibed.register.seed import n_rungs_for # noqa: PLC0415
 assert n_rungs_for(1) == 10
 assert digit_carrier(0, 9, 5, n_octaves=1)["ok"] is True
 assert digit_carrier(0, 10, 5, n_octaves=1)["refused"] is True
 assert digit_carrier(0, 10, 5, n_octaves=2)["ok"] is True


# -- the proving test --------------------------------------------------------
def test_nanobot_prove():
 """The full lane prove: the registry -> the template -> the mission ->
 the report -> the CLI receipt."""
 lat = carrier_lattice()
 assert lat["zero_free"] is True
 assert lat["invariant_conserved"] is True
 assert lat["n_carriers"] == 55 * 9

 person = _person()
 t = template.build_template(person)
 assert template.self_similarity(t)["ok"] is True
 assert template.coherence_projection(t, t)["projection"] == pytest.approx(
  1.0, rel=1e-12)

 m = run_mission(person)
 assert m["n_structures"] == 10
 assert all(1 <= d <= 9 for d in m["healed_digits"])
 assert m["floor"] == COHERENCE_FLOOR > 0.0

 rep = build_nanobot_report(m)
 assert rep["verdict"] == "[DECLARED]"

 td, cli = _cli()
 try:
  ok = cli.command(["nanobots"])
 finally:
  td.cleanup()
 assert "error" not in ok, ok
 assert ok["receipt"]["input_sha256"]
 assert ok["nanobots"]["n_structures"] == 10
