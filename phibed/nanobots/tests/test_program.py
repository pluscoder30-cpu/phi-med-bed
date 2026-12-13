# phibed/nanobots/tests/test_program.py
# -*- coding: utf-8 -*-
"""The NANOBOT PROGRAM + the QUORUM vote — the proving tests.

The contract:

 (a) the record: a ``NanobotProgram`` is a DECLARATIVE, HUMAN-AUTHORED,
   HASH-BOUND step list — DATA, not code (no labels / loss / gradients /
   mutation); the ``program_id`` is the sha256 of the canonical content;
 (b) the validation: the technique is one of the seven; the digit is 1-9
   (NO ZERO); the rung is on the body ladder 0..9; the invariant
   528·φ⁹ = 40,134.946166 Hz is conserved; the floor is φ⁻¹ (never zero);
   C_crit = 0.563263 and C_TARGET = 0.95 are exact;
 (c) the quorum: the Law-203 φ-resonance agreement ⟨a|b⟩ over the roster's
   carriers + the φ-lock threshold (C_crit); the vote PASSES at/above the
   threshold and is REFUSED (sealed) below it; nobody acts alone;
 (d) the seal: the program is bound to the EXISTING chain (a
   ``kind: "nanobot-program"`` receipt, ``physics: "classical"``, ``label``
   + ``law``) and the dose grant is MINTED through the existing
   ``DoseMeter`` (Law 7: served + owed == granted); the receipt is
   WAV-bound.

EVERY fixture is the build's own (seed / waver / squads / receipts.chain /
drive.meter); nothing is invented.
"""
from __future__ import annotations

import json

import pytest

from phibed import C_CRIT, C_TARGET, PHI, PHI_INV, VOID_GUARD
from phibed.drive.meter import LEDGER_LAW, DoseMeter
from phibed.nanobots import program as prog_mod
from phibed.nanobots import waver
from phibed.nanobots.registry import LADDER_INVARIANT_HZ
from phibed.nanobots.results import run_mission
from phibed.nanobots.squads import dispatch
from phibed.receipts.chain import ReceiptChain, verify_receipt
from phibed.register.dna_register import LiveEarModel
from phibed.register.seed import build_seed_readout


def _person():
 return build_seed_readout(live_ear=LiveEarModel())["person"]


def _mission(person):
 return run_mission(person)


def _program(person=None, **kw):
 person = _person() if person is None else person
 return prog_mod.build_program(person, mission=_mission(person), **kw)


def _far_squad(squad, rung=0):
 """A squad carrier moved far from the roster (the quorum's falsifier)."""
 from phibed.sniffer.people import lock_on
 far = dict(squad)
 far["squad_id"] = "SQ-FAR"
 far["rung"] = int(rung)
 far["carrier_hz"] = 528.0 * PHI ** int(rung)
 far["rung_hz"] = far["carrier_hz"]
 lock = lock_on(far["carrier_hz"])
 far["lock_on"] = {
  "projection": lock["law190_projection"],
  "law190_projection": lock["law190_projection"],
  "match_strength": lock["match_strength"],
  "on_ladder": lock["on_ladder"],
  "rung": lock["rung"],
 }
 return far


def _tmp_chain(tmp_path, input_sha256="a" * 64):
 return ReceiptChain(tmp_path / "PHI_BED_CHAIN.jsonl",
  input_sha256=input_sha256)


# -- (a) the record ---------------------------------------------------------
def test_the_seven_techniques_are_the_toolbox():
 """The seven techniques (the pipeline order) + their stages/op/law."""
 assert prog_mod.TECHNIQUE_KEYS == (
  "ride_read", "ping_listen", "tag_ferry", "swarm_hold", "scaffold_build",
  "signature_match", "quorum")
 for key in prog_mod.TECHNIQUE_KEYS:
  spec = prog_mod.TECHNIQUES[key]
  assert spec["key"] == key
  assert spec["stages"]
  assert spec["op"]
  assert spec["law"]
  assert spec["falsified_if"]


def test_a_valid_program_is_hash_bound_and_deterministic():
 """The program_id is the content hash; the same inputs -> the same id."""
 person = _person()
 p1 = _program(person, technique="signature_match", rung=5, digit=5)
 p2 = _program(person, technique="signature_match", rung=5, digit=5)
 assert p1["schema"] == prog_mod.SCHEMA
 assert p1["program_id"] == p2["program_id"]
 content = {k: v for k, v in p1.items()
  if k not in ("program_id", "receipt")}
 assert p1["program_id"] == prog_mod.canonical_sha256(content)
 assert p1["receipt"] is None
 assert p1["verdict"] == "[DECLARED]"


def test_the_program_carries_the_declared_fields():
 """The record's fields: the address + the steps + the dose grant + the law."""
 p = _program(technique="swarm_hold", rung=5, digit=7, dose_grant=9)
 for key in ("program_id", "name", "technique", "rung", "digit", "variant",
   "target_address", "steps", "dose_grant", "receipt", "law", "verdict"):
  assert key in p
 assert p["technique"] == "swarm_hold"
 assert p["rung"] == 5 and p["digit"] == 7
 assert p["variant"] in waver.VARIANT_KEYS
 assert p["dose_grant"] == 9
 ta = p["target_address"]
 assert ta["target_rung_hz"] == pytest.approx(528.0 * PHI ** 5)
 assert ta["digit_frequency_hz"] == pytest.approx(528.0 * PHI ** 6)
 assert ta["digit_carrier"] == pytest.approx(7 / 9.0)
 assert ta["lock_on"]["on_ladder"] is True
 assert [s["step_id"] for s in p["steps"]] == list(
  range(1, len(p["steps"]) + 1))
 assert all(s["target"]["rung"] == 5 and s["target"]["digit"] == 7
  for s in p["steps"])


def test_the_program_is_data_not_training():
 """A program carries NO labels / loss / gradients / weights / mutation."""
 p = _program(technique="scaffold_build", rung=3, digit=9)
 blob = json.dumps(p)
 for forbidden in ("label", "loss", "gradient", "weight", "backward",
   "train_step", "epoch"):
  assert forbidden not in blob.lower()


def test_the_record_round_trips_through_the_dataclass():
 """The ``NanobotProgram`` record rebuilds from its dict (the JSON boundary)."""
 p = _program(technique="quorum", rung=5, digit=5)
 rec = prog_mod.NanobotProgram.from_dict(p)
 assert rec.to_dict() == p
 assert rec.program_id == p["program_id"]


# -- (b) the validation -----------------------------------------------------
def test_the_invariant_is_conserved_on_every_rung():
 """528·φ⁹ = 40,134.946166 Hz is conserved on every rung 0..9."""
 person = _person()
 for rung in range(10):
  p = _program(person, technique="signature_match", rung=rung, digit=5)
  assert p.get("refused") is not True
  ta = p["target_address"]
  assert ta["invariant_hz"] == pytest.approx(LADDER_INVARIANT_HZ)
  assert ta["invariant_hz"] == pytest.approx(40134.946166, rel=1e-9)
  assert ta["invariant_conserved"] is True
  assert prog_mod.validate_program(p)["checks"]["invariant_conserved"]


def test_the_floor_and_the_constants_are_exact():
 """The floor is φ⁻¹ (never zero); C_crit / C_TARGET are exact."""
 assert PHI_INV == 0.6180339887498949 > 0.0
 assert VOID_GUARD == PHI_INV ** 3 > 0.0
 assert C_CRIT == 0.563263 and C_TARGET == 0.95
 p = _program(technique="ride_read", rung=1, digit=1)
 v = prog_mod.validate_program(p)
 assert v["ok"] is True and v["refused"] is False
 assert v["floor"] == PHI_INV > 0.0
 assert v["checks"]["floor_never_zero"] is True
 assert v["checks"]["c_crit_exact"] is True
 assert v["checks"]["c_target_exact"] is True


def test_a_digit_zero_is_refused():
 """The digit 0 is REFUSED (the digit set is 1-9, NO ZERO — Law 171)."""
 person = _person()
 for digit in (0, 10, -1):
  p = prog_mod.build_program(person, technique="signature_match",
   rung=5, digit=digit)
  assert p["refused"] is True
  assert p["refusal_code"] == prog_mod.R2_PROGRAM_DIGIT_RANGE_REFUSED
  assert p["floor"] == PHI_INV > 0.0


def test_an_off_ladder_rung_is_refused():
 """A rung outside the body ladder 0..9 is REFUSED (never wrapped)."""
 person = _person()
 for rung in (10, -1, 11):
  p = prog_mod.build_program(person, technique="signature_match",
   rung=rung, digit=5)
  assert p["refused"] is True
  assert p["refusal_code"] == prog_mod.R2_PROGRAM_RUNG_RANGE_REFUSED


def test_an_unknown_technique_or_variant_is_refused():
 """A technique/variant outside the registries is REFUSED."""
 person = _person()
 p = prog_mod.build_program(person, technique="teleport", rung=5, digit=5)
 assert p["refused"] is True
 assert p["refusal_code"] == prog_mod.R2_PROGRAM_TECHNIQUE_UNKNOWN_REFUSED
 p = prog_mod.build_program(person, technique="signature_match", rung=5,
  digit=5, variant="warp")
 assert p["refused"] is True
 assert p["refusal_code"] == prog_mod.R2_PROGRAM_VARIANT_UNKNOWN_REFUSED


def test_the_validation_catches_a_tampered_digit():
 """A tampered digit in the record is REFUSED by validate_program."""
 p = _program(technique="signature_match", rung=5, digit=5)
 bad = dict(p)
 bad["digit"] = 0
 v = prog_mod.validate_program(bad)
 assert v["ok"] is False and v["refused"] is True
 assert v["refusal_code"] == prog_mod.R2_PROGRAM_DIGIT_RANGE_REFUSED


# -- (c) the quorum --------------------------------------------------------
def test_the_quorum_passes_at_or_above_the_threshold():
 """The real roster's φ-resonance agreement clears the φ-lock threshold."""
 person = _person()
 m = _mission(person)
 prog = _program(person, technique="quorum", rung=5, digit=5)
 roster = dispatch(person, mission=m)
 v = prog_mod.quorum_vote(prog, roster)
 assert v["refused"] is False and v["quorum_ok"] is True
 assert v["agreement_coherence"] >= prog_mod.QUORUM_THRESHOLD
 assert v["n_aye"] >= prog_mod.QUORUM_MIN_AYE
 assert v["n_aye"] > v["n_nay"]
 assert v["target_represented"] is True
 assert v["phi_locked"] is True
 assert v["quorum_threshold"] == C_CRIT
 assert v["floor"] == PHI_INV > 0.0


def test_the_quorum_agreement_is_the_mean_pairwise_projection():
 """Two identical carriers read 1.0; two far carriers read below the lock."""
 same = prog_mod.agreement_coherence([528.0 * PHI ** 5, 528.0 * PHI ** 5])
 assert same == pytest.approx(1.0)
 far = prog_mod.agreement_coherence([528.0 * PHI ** 5, 528.0])
 assert far < prog_mod.QUORUM_THRESHOLD
 assert far > 0.0  # the floor is never zero (Law 171)


def test_the_quorum_refuses_below_the_threshold():
 """A roster whose carriers do not resonate is REFUSED (the φ-lock)."""
 person = _person()
 m = _mission(person)
 prog = _program(person, technique="quorum", rung=5, digit=5)
 roster = dispatch(person, mission=m)
 target = next(s for s in roster["squads"] if int(s["rung"]) == 5)
 v = prog_mod.quorum_vote(prog, {"squads": [target, _far_squad(target, 0)]})
 assert v["refused"] is True and v["quorum_ok"] is False
 assert v["refusal_code"] == prog_mod.R2_QUORUM_BELOW_THRESHOLD_REFUSED
 assert v["agreement_coherence"] < prog_mod.QUORUM_THRESHOLD
 assert v["phi_locked"] is False


def test_the_quorum_refuses_a_single_squad():
 """Nobody acts alone: one squad at the target is REFUSED."""
 person = _person()
 m = _mission(person)
 prog = _program(person, technique="quorum", rung=5, digit=5)
 roster = dispatch(person, mission=m)
 target = next(s for s in roster["squads"] if int(s["rung"]) == 5)
 v = prog_mod.quorum_vote(prog, {"squads": [target]})
 assert v["refused"] is True
 assert v["refusal_code"] == prog_mod.R2_QUORUM_MIN_AYE_REFUSED


def test_the_quorum_refuses_an_empty_roster():
 """An empty roster is REFUSED (never a hardcoded count, Law 171)."""
 prog = _program(technique="quorum", rung=5, digit=5)
 v = prog_mod.quorum_vote(prog, {"squads": []})
 assert v["refused"] is True
 assert v["refusal_code"] == prog_mod.R2_QUORUM_NO_ROSTER_REFUSED
 assert v["n_voters"] == 0


def test_the_quorum_seals_the_refusal():
 """The ``seal`` callable is invoked and its receipt is attached."""
 sealed = []
 prog = _program(technique="quorum", rung=5, digit=5)
 v = prog_mod.quorum_vote(prog, {"squads": []},
  seal=lambda code, reason: (sealed.append(code) or {"seq": 7,
   "hash": "b" * 64}))
 assert sealed == [prog_mod.R2_QUORUM_NO_ROSTER_REFUSED]
 assert v["receipt"]["seq"] == 7


def test_the_quorum_carries_the_law203_collective():
 """The vote carries the Law-203 φ-coupling + the Law-2241 collective."""
 prog = _program(technique="quorum", rung=5, digit=5)
 v = prog_mod.quorum_vote(prog, {"squads": []})
 assert "Law 203" in v["law"] and "Law 2241" in v["law"]
 assert "Law 183" in v["law"] and "Law 171" in v["law"]


# -- (d) the seal ----------------------------------------------------------
def test_a_valid_program_seals_and_persists(tmp_path):
 """The seal appends a WAV-bound receipt + persists the sealed record."""
 person = _person()
 prog = _program(person, technique="signature_match", rung=5, digit=5,
  dose_grant=12)
 chain = _tmp_chain(tmp_path)
 out = tmp_path / "nanobot_program.json"
 res = prog_mod.seal_program(prog, chain, out_path=out)
 assert res["refused"] is False
 receipt = res["receipt"]
 assert receipt["seq"] == 1
 assert receipt["hash"]
 assert receipt["schema"] == "phibed/receipt-v1"
 # the receipt is the chain's record
 stored = chain.last()
 assert stored["report"]["kind"] == "nanobot-program"
 assert stored["model"]["physics"] == "classical"
 assert stored["model"]["label"]
 assert stored["report"]["law"]
 assert stored["report"]["program"]["program_id"] == prog["program_id"]
 # the persisted file round-trips
 assert out.exists()
 loaded = json.loads(out.read_text(encoding="utf-8"))
 assert loaded["receipt"]["hash"] == receipt["hash"]
 assert prog_mod.NanobotProgram.from_dict(loaded).program_id == prog["program_id"]


def test_the_receipt_is_wav_bound(tmp_path):
 """The receipt's input binding is the WAV PCM payload hash (gate-4(b))."""
 input_sha = "c" * 64
 chain = _tmp_chain(tmp_path, input_sha256=input_sha)
 prog = _program(technique="ping_listen", rung=2, digit=3)
 res = prog_mod.seal_program(prog, chain)
 stored = chain.last()
 assert stored["input"]["kind"] == "wave"
 assert stored["input"]["sha256"] == input_sha
 v = verify_receipt(stored, expected_input_sha256=input_sha)
 assert v["ok"] is True
 assert chain.verify()["ok"] is True


def test_the_dose_grant_is_minted_through_the_dose_meter(tmp_path):
 """The seal mints the grant through the existing DoseMeter (Law 7)."""
 meter = DoseMeter()
 prog = _program(technique="tag_ferry", rung=6, digit=9, dose_grant=12)
 assert meter.granted == 0
 res = prog_mod.seal_program(prog, _tmp_chain(tmp_path), meter=meter)
 g = res["dose_grant"]
 assert g["cycles"] == 12
 assert g["granted"] == 12 and g["owed"] == 12 and g["served"] == 0
 assert g["balanced"] is True
 assert g["law"] == LEDGER_LAW == "served + owed == granted"
 assert meter.verify()["ok"] is True
 assert meter.balanced is True


def test_an_invalid_program_is_never_sealed(tmp_path):
 """A digit-0 program is REFUSED by the seal (never sealed)."""
 prog = prog_mod.build_program(_person(), technique="signature_match",
  rung=5, digit=0)
 chain = _tmp_chain(tmp_path)
 res = prog_mod.seal_program(prog, chain)
 assert res["refused"] is True
 assert res["refusal_code"] == prog_mod.R2_PROGRAM_DIGIT_RANGE_REFUSED
 assert chain.last() is None
