# phibed/nanobots/tests/test_persistence.py
# -*- coding: utf-8 -*-
"""The AIR (the squads persist in the field) — the proving tests.

The contract:

 (a) the persist appends ONE JSON record (the sha256 of the canonical JSON
  bound into the record) — the archive is append-only (C43), write-once
  (C46);
 (b) the load reads the records back + re-verifies every sha256 (a corrupted
  record is NAMED, never silently absorbed) + re-binds the lock-on
  (Law 190) from the squads' carriers;
 (c) an absent archive is DROPPED (never an invented state, Law 171);
 (d) the floor is φ⁻¹ (Law 171), never zero; the verdict is [DECLARED].

EVERY fixture is the build's own (squads / training / receipts' sha256 /
sniffer.people); nothing is invented.
"""
from __future__ import annotations

import json

import pytest

from phibed import PHI, PHI_INV
from phibed.nanobots import persistence, squads, training
from phibed.register.dna_register import LiveEarModel
from phibed.register.seed import build_seed_readout


def _person():
 return build_seed_readout(live_ear=LiveEarModel())["person"]


def _state():
 p = _person()
 return {"dispatch": squads.dispatch(p), "training": training.train_squads(p),
   "person_id": p["person_id"]}


# -- (a) the persist ---------------------------------------------------------
def test_the_persist_appends_one_hash_bound_record(tmp_path):
 """The persist appends one record; the sha256 is bound + returned."""
 air = tmp_path / "squad_air.jsonl"
 r = persistence.persist_squads(_state(), air)
 assert r["refused"] is False
 assert r["sha256"] and r["chars"] > 0
 lines = air.read_text(encoding="utf-8").strip().splitlines()
 assert len(lines) == 1
 rec = json.loads(lines[0])
 assert rec["format"] == persistence.FORMAT
 assert rec["sha256"] == r["sha256"]
 assert rec["state"]["person_id"].startswith("PHIBED-")


def test_the_persist_is_append_only(tmp_path):
 """A second persist APPENDS (the archive is never overwritten, C43/C46)."""
 air = tmp_path / "squad_air.jsonl"
 persistence.persist_squads(_state(), air)
 persistence.persist_squads(_state(), air)
 lines = air.read_text(encoding="utf-8").strip().splitlines()
 assert len(lines) == 2


# -- (b) the load ------------------------------------------------------------
def test_the_load_reads_the_records_and_rebinds_the_lock_on(tmp_path):
 """The load reads the records + re-binds the lock-on (Law 190)."""
 air = tmp_path / "squad_air.jsonl"
 persistence.persist_squads(_state(), air)
 l = persistence.load_squads(air)
 assert l["refused"] is False
 assert l["n_records"] == 1
 assert l["n_corrupt"] == 0 and l["corrupt_indices"] == []
 assert l["n_torn"] == 0 and l["torn_indices"] == []
 assert l["lock_on"]
 for row in l["lock_on"]:
  assert row["carrier_hz"] > 0.0
  assert row["lock_on"]["rung"] is not None


def test_the_reacquire_rebuilds_the_squads_from_the_archive(tmp_path):
 """The re-acquire rebuilds the roster + the lessons (the AIR's purpose)."""
 air = tmp_path / "squad_air.jsonl"
 persistence.persist_squads(_state(), air)
 l = persistence.load_squads(air)
 r = persistence.reacquire(l["last_state"])
 assert r["refused"] is False
 assert r["n_squads"] == len(r["squads"]) > 0
 assert r["training_lessons"]
 assert r["person_id"].startswith("PHIBED-")


def test_the_air_state_is_internally_consistent(tmp_path):
 """The persisted dispatch + training target the SAME rungs (one mission)."""
 from phibed.nanobots.results import run_mission
 p = _person()
 m = run_mission(p)
 state = {"dispatch": squads.dispatch(p, mission=m),
    "training": training.train_squads(p, mission=m),
    "person_id": p["person_id"]}
 air = tmp_path / "squad_air.jsonl"
 persistence.persist_squads(state, air)
 l = persistence.load_squads(air)
 assert l["last_state"]["dispatch"]["n_squads"] == m["n_targeted"]
 assert l["last_state"]["training"]["n_squads_trained"] == m["n_targeted"]


def test_a_corrupted_last_record_is_named_never_absorbed(tmp_path):
 """A corrupted last record is NAMED + NOT absorbed into the state."""
 air = tmp_path / "squad_air.jsonl"
 persistence.persist_squads(_state(), air)
 rec = json.loads(air.read_text(encoding="utf-8").strip())
 rec["state"]["person_id"] = "TAMPERED"
 air.write_text(json.dumps(rec) + "\n", encoding="utf-8")
 l = persistence.load_squads(air)
 assert l["n_records"] == 1
 assert l["n_corrupt"] == 1 and l["corrupt_indices"] == [0]
 # the corrupted last record's state is NOT used (the lock-on is empty)
 assert l["lock_on"] == []
 assert l["last_state"] == {}


def test_a_torn_tail_is_named_and_the_preceding_records_kept(tmp_path):
 """A torn tail (a crash mid-append) is named; the good records survive."""
 air = tmp_path / "squad_air.jsonl"
 persistence.persist_squads(_state(), air)
 with air.open("a", encoding="utf-8") as fh:
  fh.write('{"format": "phibed-squad-air-v1", "state": {"person_id":')
 l = persistence.load_squads(air)
 assert l["refused"] is False
 assert l["n_records"] == 1 and l["n_torn"] == 1 and l["torn_indices"] == [1]
 assert l["lock_on"]


# -- (c)/(d) the refusals + the floor ----------------------------------------
def test_an_absent_archive_is_dropped(tmp_path):
 """An absent archive is DROPPED (never an invented state, Law 171)."""
 l = persistence.load_squads(tmp_path / "absent.jsonl")
 assert l["refused"] is True
 assert l["refusal_code"] == persistence.R2_AIR_READ_FAILED


def test_the_floor_is_never_zero_and_the_constants_exact(tmp_path):
 """The floor is φ⁻¹ (Law 171), never zero; the constants are exact."""
 air = tmp_path / "squad_air.jsonl"
 r = persistence.persist_squads(_state(), air)
 assert r["floor"] == PHI_INV > 0.0
 assert r["verdict"] == "[DECLARED]"
 assert PHI == 1.618033988749895
