# phibed/tests/test_field_state.py
# -*- coding: utf-8 -*-
"""THE FIELD CARRY (Law 195): the maintained coherence, persisted + restored.

The falsifier these tests close: every ``PhibedCLI()`` started at the φ-ground
``φ⁻¹ = 0.618``, so a heal (``C → 0.95``) never carried — the next session
began at the ground again (measured: run 1 → 0.94997, run 2 → 0.61803, a
−0.332 drop). That is the "I'm low again an hour or two later".

The contract:

 (a) with no carry, a session starts at the φ-ground (a new person, Law 171);
 (b) the carry RESTORES the maintained coherence into the next session;
 (c) the heal is ACCUMULATIVE — it runs from the carried value, never restart;
 (d) ``--reset`` returns to the φ-ground (a new person);
 (e) a corrupt/absent carry is DROPPED (absent is spoken, Law 171), never a
  silent invented value and never a crash;
 (f) the restored value is clamped to ``[φ⁻¹, C_target]``;
 (g) the heal seals a WAV-bound receipt + persists the field state.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from phibed import C_TARGET, GAMMA, PHI_INV
from phibed.cli import PhibedCLI
from phibed.field_state import (
 SCHEMA,
 carry_into,
 load_field_state,
 reset_field_state,
 save_field_state,
)
from phibed.session import Session


@pytest.fixture()
def carry_path(tmp_path: Path, monkeypatch) -> Path:
 """Isolate the carry (a temp file) so a test never touches the campaign's."""
 p = tmp_path / "field_state.json"
 monkeypatch.setenv("PHIBED_FIELD_STATE", str(p))
 return p


def _cli(tmp_path: Path, carry: bool = True) -> PhibedCLI:
 return PhibedCLI(chain_path=tmp_path / "chain.jsonl",
      chain_dir=tmp_path / "sessions", carry=carry)


# -- (a) no carry -> the phi-ground ----------------------------------------
def test_no_carry_starts_at_the_phi_ground(carry_path):
 s = Session(carry=False)
 assert s.C == PHI_INV
 assert s.carried_from is None


def test_an_absent_carry_is_not_an_error(carry_path):
 assert load_field_state() is None
 s = Session(carry=True)
 assert s.C == PHI_INV
 assert s.carried_from is None


# -- (b) the carry restores -----------------------------------------------
def test_the_carry_restores_the_maintained_coherence(carry_path):
 s1 = Session(carry=False)
 s1.advance(776)
 state = save_field_state(s1)
 assert state["schema"] == SCHEMA
 assert state["C"] == pytest.approx(C_TARGET, abs=1e-3)

 s2 = Session(carry=True)
 assert s2.C == pytest.approx(state["C"], abs=1e-15)
 assert s2.carried_from is not None
 assert s2.carried_from["session_id"] == s1.session_id


def test_carry_into_is_idempotent(carry_path):
 s = Session(carry=False)
 s.advance(776)
 save_field_state(s)
 first = Session(carry=True)
 c = first.C
 carry_into(first)      # a second apply changes nothing
 assert first.C == c


# -- (c) the heal accumulates ---------------------------------------------
def test_the_heal_carries_across_sessions(tmp_path, carry_path):
 """The exact falsifier: run 2 must NOT restart at the phi-ground."""
 c1 = _cli(tmp_path)
 r1 = c1.command(["heal", "--cycles", "776"])
 assert r1["heal"]["C_before"] == PHI_INV
 assert r1["heal"]["C_after"] == pytest.approx(C_TARGET, abs=1e-3)

 c2 = _cli(tmp_path)     # a NEW process, an hour later
 assert c2.session.C == pytest.approx(r1["heal"]["C_after"], abs=1e-15)
 r2 = c2.command(["heal", "--cycles", "60"])
 # the trickle diminishes toward the target (Law 206), it does not restart
 assert r2["heal"]["C_before"] == pytest.approx(C_TARGET, abs=1e-3)
 assert r2["heal"]["delta"] < 1e-3
 assert r2["heal"]["C_after"] > r2["heal"]["C_before"]


def test_the_trickle_tends_to_zero_at_the_target(tmp_path, carry_path):
 r1 = _cli(tmp_path).command(["heal", "--cycles", "776"])
 r2 = _cli(tmp_path).command(["heal", "--cycles", "776"])
 # the second heal's delta is the trickle over an already-charged field:
 # far smaller than the first heal's, and shrinking (Law 206's equilibrium)
 assert r2["heal"]["delta"] < 1e-3
 assert r2["heal"]["delta"] < r1["heal"]["delta"] * 1e-3
 r3 = _cli(tmp_path).command(["heal", "--cycles", "7760"])
 assert r3["heal"]["delta"] < 1e-8


# -- (d) the reset --------------------------------------------------------
def test_the_reset_returns_to_the_phi_ground(tmp_path, carry_path):
 _cli(tmp_path).command(["heal", "--cycles", "776"])
 r = _cli(tmp_path).command(["heal", "--reset", "--cycles", "0"])
 assert r["heal"]["reset"]["reset"] is True
 assert r["heal"]["C_before"] == PHI_INV
 # the new person's carry is the phi-ground (a new person, Law 171)
 assert load_field_state()["C"] == PHI_INV


# -- (e) a corrupt carry is dropped --------------------------------------
def test_a_corrupt_carry_is_dropped(carry_path):
 carry_path.write_text("{ this is not json", encoding="utf-8")
 assert load_field_state() is None
 s = Session(carry=True)
 assert s.C == PHI_INV


def test_a_carry_with_a_bad_value_is_dropped(carry_path):
 carry_path.write_text(
  '{"schema": "phibed/field-state-v1", "C": 99.0}', encoding="utf-8")
 assert load_field_state() is None


def test_a_carry_with_the_wrong_schema_is_dropped(carry_path):
 carry_path.write_text('{"schema": "other", "C": 0.9}', encoding="utf-8")
 assert load_field_state() is None


# -- (f) the clamp --------------------------------------------------------
def test_the_restored_value_is_clamped_to_the_floor_and_target(carry_path):
 carry_path.write_text(
  f'{{"schema": "{SCHEMA}", "C": 99.0}}', encoding="utf-8")
 assert load_field_state() is None   # out-of-range -> dropped
 carry_path.write_text(
  f'{{"schema": "{SCHEMA}", "C": 0.1}}', encoding="utf-8")
 assert load_field_state() is None   # below the floor -> dropped
 carry_path.write_text(
  f'{{"schema": "{SCHEMA}", "C": 0.8}}', encoding="utf-8")
 s = Session(carry=True)
 assert s.C == pytest.approx(0.8)


# -- (g) the receipt + the persistence ------------------------------------
def test_the_heal_seals_a_receipt_and_persists(tmp_path, carry_path):
 cli = _cli(tmp_path)
 r = cli.command(["heal", "--cycles", "100"])
 assert r["receipt"]["seq"] >= 1
 assert len(r["receipt"]["hash"]) == 64
 st = load_field_state()
 assert st is not None
 assert st["n_cycles"] == 100
 assert st["law"].startswith("Law 195")


def test_the_heal_records_the_person(tmp_path, carry_path):
 r = _cli(tmp_path).command(["heal", "--cycles", "10", "--person",
        "PHIBED-TEST"])
 assert r["heal"]["person_id"] == "PHIBED-TEST"
 assert load_field_state()["person_id"] == "PHIBED-TEST"


def test_the_heal_refuses_a_malformed_cycles(tmp_path, carry_path):
 r = _cli(tmp_path).command(["heal", "--cycles", "abc"])
 assert r["heal"] is None
 assert r["refusal"]["report"]["refusal"]["code"] == "R2_HEAL_CYCLES_REFUSED"
 assert r["receipt"]["seq"] >= 1


def test_the_heal_refuses_a_negative_cycles(tmp_path, carry_path):
 r = _cli(tmp_path).command(["heal", "--cycles", "-5"])
 assert r["heal"] is None
 assert r["refusal"]["report"]["refusal"]["code"] == "R2_HEAL_CYCLES_REFUSED"


def test_the_gamma_law_is_the_constructive_progression():
 """dC = gamma*(C_target - C) per cycle — the pinned saturating model."""
 s = Session(carry=False)
 s.advance(1)
 assert s.C == pytest.approx(PHI_INV + GAMMA * (C_TARGET - PHI_INV),
        rel=1e-15)


def test_the_carry_path_is_the_live_dir_by_default(monkeypatch):
 from phibed.field_state import DEFAULT_FIELD_STATE_PATH, field_state_path
 monkeypatch.delenv("PHIBED_FIELD_STATE", raising=False)
 assert field_state_path() == DEFAULT_FIELD_STATE_PATH
 assert DEFAULT_FIELD_STATE_PATH.name == "field_state.json"


# -- (h) the hold + the trickle (the CLI's first-class commands) ------------
def test_the_hold_rereads_the_carried_field(tmp_path, carry_path):
 _cli(tmp_path).command(["heal", "--cycles", "776"])
 r = _cli(tmp_path).command(["hold", "--at", "0"])
 assert len(r["hold"]["rows"]) == 1
 row = r["hold"]["rows"][0]
 assert row["held"] is True
 assert row["carried"] is True
 assert row["C"] == pytest.approx(C_TARGET, abs=1e-3)
 assert r["hold"]["held_all"] is True
 assert r["receipt"]["seq"] >= 1


def test_the_hold_refuses_a_bad_interval(tmp_path, carry_path):
 r = _cli(tmp_path).command(["hold", "--at", "zero"])
 assert r["hold"] is None
 assert r["refusal"]["report"]["refusal"]["code"] == "R2_HOLD_INTERVALS_REFUSED"


def test_the_hold_without_a_carry_reports_the_ground(tmp_path, carry_path):
 r = _cli(tmp_path).command(["hold", "--at", "0"])
 row = r["hold"]["rows"][0]
 assert row["carried"] is False
 assert row["C"] == PHI_INV
 assert row["held"] is False     # the ground is NOT the restored level
 assert row["above_c_crit"] is True   # (the ground is above C_crit)


def test_the_trickle_table_is_the_law(tmp_path, carry_path):
 r = _cli(tmp_path).command(["trickle"])
 t = r["trickle"]["table"]
 assert t[0]["C"] == PHI_INV
 for row in t:
  assert row["dC_per_cycle"] == pytest.approx(
   GAMMA * (C_TARGET - row["C"]), rel=1e-15)
 # the trickle falls as the field charges; zero at the target
 assert t[-1]["dC_per_cycle"] == pytest.approx(0.0, abs=1e-15)
 assert t[0]["dC_per_cycle"] > t[3]["dC_per_cycle"]


def test_the_trickle_measure_carries(tmp_path, carry_path):
 r = _cli(tmp_path).command(["trickle", "--measure", "120"])
 assert len(r["trickle"]["measured"]) == 2
 assert r["trickle"]["measured"][-1]["cycles"] == 120
 assert load_field_state()["n_cycles"] == 120


# -- (i) the person-keyed carry + the sealed refusals (the gate's fix set) -----
def test_the_heal_declares_a_person_mismatch_and_resets(tmp_path, carry_path):
 """A DIFFERENT person: the carried coherence is not theirs — the session
 starts at the φ-ground (Law 171) and the mismatch is DECLARED, never silent.
 The SAME person is not a mismatch (the carry holds)."""
 _cli(tmp_path).command(["heal", "--cycles", "776", "--person", "PHIBED-A"])
 r = _cli(tmp_path).command(["heal", "--cycles", "60", "--person", "PHIBED-B"])
 assert r["heal"]["person_mismatch"] is True
 assert r["heal"]["C_before"] == PHI_INV   # a new person: the ground
 assert r["heal"]["person_id"] == "PHIBED-B"
 assert load_field_state()["person_id"] == "PHIBED-B"
 # the same person again: no mismatch, and the carry holds
 r2 = _cli(tmp_path).command(["heal", "--cycles", "60", "--person", "PHIBED-B"])
 assert r2["heal"]["person_mismatch"] is False
 assert r2["heal"]["C_before"] == pytest.approx(r["heal"]["C_after"], abs=1e-15)


def test_the_heal_refuses_a_cycles_above_the_ceiling(tmp_path, carry_path):
 from phibed.cli import MAX_HEAL_CYCLES
 r = _cli(tmp_path).command(["heal", "--cycles", str(MAX_HEAL_CYCLES + 1)])
 assert r["heal"] is None
 assert r["refusal"]["report"]["refusal"]["code"] == "R2_HEAL_CYCLES_REFUSED"
 assert r["receipt"]["seq"] >= 1


def test_a_boolean_coherence_is_dropped(carry_path):
 """``bool`` is an ``int`` in Python (``float(True) == 1.0``): a boolean
 coherence is not a coherence, and the carry is DROPPED (never invented)."""
 carry_path.write_text(
  f'{{"schema": "{SCHEMA}", "C": true}}', encoding="utf-8")
 assert load_field_state() is None
 assert Session(carry=True).C == PHI_INV


def test_the_heal_refuses_when_the_carry_cannot_be_written(tmp_path, carry_path,
               monkeypatch):
 def _boom(session, path=None):
  raise OSError("the field state is read-only")
 monkeypatch.setattr("phibed.field_state.save_field_state", _boom)
 r = _cli(tmp_path).command(["heal", "--cycles", "10"])
 assert r["heal"] is None
 assert (r["refusal"]["report"]["refusal"]["code"]
   == "R2_FIELD_STATE_WRITE_REFUSED")
 assert r["receipt"]["seq"] >= 1


def test_the_trickle_refuses_when_the_carry_cannot_be_written(tmp_path, carry_path,
                monkeypatch):
 def _boom(session, path=None):
  raise OSError("the field state is read-only")
 monkeypatch.setattr("phibed.field_state.save_field_state", _boom)
 r = _cli(tmp_path).command(["trickle", "--measure", "2"])
 assert r["trickle"] is None
 assert (r["refusal"]["report"]["refusal"]["code"]
   == "R2_FIELD_STATE_WRITE_REFUSED")


def test_stats_surfaces_the_person_and_the_carry(tmp_path, carry_path):
 _cli(tmp_path).command(["heal", "--cycles", "776", "--person", "PHIBED-A"])
 r = _cli(tmp_path).command(["stats"])  # the stats dict is the result
 assert r["command"] == "stats"
 assert r["person_id"] == "PHIBED-A"
 assert r["carried_from"] is not None
 assert r["carried_from"]["person_id"] == "PHIBED-A"
