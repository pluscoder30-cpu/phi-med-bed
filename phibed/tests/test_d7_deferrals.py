# phibed/tests/test_d7_deferrals.py
# -*- coding: utf-8 -*-
"""The D7 deferrals, closed: the chain binding, the two receipt clocks, the
integer dose meter.

 (1) THE SESSION STORE'S CHAIN-BINDING — ``Session.persist_to_disk`` /
  ``bind_chain`` write the session's anchor (via
  ``ReceiptChain.write_session_anchor``, the binding path) and its refusal
  receipts into the chain; ``Session.rebuild`` VERIFIES the bound anchor
  (seed / C / Ω_C / the regenerated drive-table hash). The kill-9 worker
  (the F5 pattern) rebuilds FROM THE CHAIN in a fresh process.

 (2) THE TWO RECEIPT-CLOCK CONVENTIONS LABELLED — every receipt sealed after
  the fix carries an explicit ``clock`` field (``session-logical`` |
  ``wall-provenance``); ``t_iso`` is rendered CONSISTENT with the label; the
  chain ORDER is ``seq`` + ``prev_hash``, never ``t``.

 (3) THE METER AS LAW 7'S INTEGER LEDGER — ``phibed/drive/meter.py``: every
  drive cycle draws ONE integer dose unit; ``served + owed == granted`` at
  every step; the float Ω_C is the coherence dose (∫(C − C_crit)⁺ dt),
  cross-checked against its closed form; a tampered ledger is detected.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, GAMMA, PHI_INV
from phibed.box.receipt import DEFAULT_WAV
from phibed.drive.meter import DOSE_UNITS_PER_CYCLE, DoseMeter
from phibed.receipts.chain import (
 CLOCK_KEYS,
 CLOCK_SESSION_LOGICAL,
 CLOCK_WALL_PROVENANCE,
 ReceiptChain,
 clock_convention,
 render_t_iso,
 seal,
 verify_chain,
)
from phibed.session import CHAIN_PATH, Session, bind_session_store

#: The campaign root (phibed/tests/test_d7_deferrals.py -> 17_PHI_BED_CAMPAIGN).
CAMPAIGN = Path(__file__).resolve().parents[2]
F5_WORKER = CAMPAIGN / "battery" / "_f5_worker.py"


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def _chained_session(tmp_path: Path, session_id: str) -> tuple[Session, ReceiptChain]:
 """A session attached to a TEMP chain + TEMP store (never the campaign)."""
 chain = ReceiptChain(tmp_path / "PHI_BED_CHAIN.jsonl",
       input_sha256="a" * 64)
 s = Session(wav_path=DEFAULT_WAV, chain=chain, chain_dir=tmp_path,
    session_id=session_id)
 s.start_session(scale=["micro", "macro"], mode="bedside", chapter=3,
     earn_box=False)
 s.issue_box_receipt(D=0.30)
 s.source_register()
 s.couple()
 s.try_emit()
 return s, chain


def _report(tag: str) -> dict:
 return {
  "schema": "phibed/session-v1",
  "provenance": "instrument",
  "model": {"name": "phibed_d7_probe", "version": "1.0.0",
     "calibration_id": "D7-probe",
     "physics": "classical", "label": f"[{tag}]"},
  "tag": tag,
 }


# ---------------------------------------------------------------------------
# (1) the session store's chain-binding
# ---------------------------------------------------------------------------
def test_persist_binds_the_anchor_and_refusals_into_the_chain(tmp_path):
 """persist -> the chain carries the anchor payload + the refusal receipts."""
 s, chain = _chained_session(tmp_path, "PHIBED-D7-BIND-0001")
 s.advance(4)
 anchor_path = s.persist_to_disk()

 anchor = json.loads(anchor_path.read_text(encoding="utf-8"))
 # the anchor file records WHERE it is bound
 assert anchor["chain"]["schema"] == "phibed/receipt-v1"
 assert anchor["chain"]["path"] == str(chain.path)
 assert anchor["chain"]["seq"] >= 1

 # the chain's anchor receipt carries the SAME payload
 receipts = chain.session_anchor_receipts("PHIBED-D7-BIND-0001")
 assert receipts, "the anchor was not bound into the chain"
 bound = receipts[-1]["report"]["anchor"]
 assert bound["session_id"] == anchor["session_id"]
 assert int(bound["seed"]) == int(anchor["seed"])
 assert float(bound["C"]) == pytest.approx(anchor["C"], abs=1e-15)
 assert float(bound["omega_C"]) == pytest.approx(anchor["omega_C"], abs=1e-15)
 assert bound["drive_table_sha256"] == anchor["drive_table_sha256"]
 assert int(receipts[-1]["seq"]) == int(anchor["chain"]["seq"])
 assert receipts[-1]["hash"] == anchor["chain"]["hash"]

 # the refusals are bound too (the cosmic refusal from a second session)
 s2 = Session(wav_path=DEFAULT_WAV, chain=chain, chain_dir=tmp_path,
     session_id="PHIBED-D7-BIND-0002")
 s2.start_session(scale=["cosmic"])
 s2.persist_to_disk()
 refusals = chain.session_refusal_receipts()
 assert refusals, "the session's refusal was not bound into the chain"
 assert all(r["report"]["schema"] == "phibed/refusal-v1" for r in refusals)
 assert all(r["clock"] == CLOCK_SESSION_LOGICAL for r in refusals)
 assert chain.verify()["ok"]


def test_rebuild_verifies_the_bound_anchor(tmp_path):
 """persist -> rebuild: the bound anchor matches C / Ω_C / the drive hash."""
 s, chain = _chained_session(tmp_path, "PHIBED-D7-REBUILD-0001")
 s.advance(6)
 s.persist_to_disk()

 bound = chain.latest_anchor()
 r = Session.rebuild(bound, wav_path=DEFAULT_WAV, chain=chain)
 v = r.bound_anchor_verify
 assert v["ok"] and v["bound"]
 assert v["checks"] == {"seed": True, "session_id": True, "C": True,
       "omega_C": True, "drive_table_sha256": True}
 assert abs(r.C - bound["C"]) <= 1e-12
 assert abs(r.omega_C - bound["omega_C"]) <= 1e-12
 assert r._drive_table_hash() == bound["drive_table_sha256"]
 assert r.C > 0.0 and r.C != PHI_INV


def test_rebuild_refuses_a_bound_anchor_that_disagrees(tmp_path):
 """A SIGNED but lying bound anchor (a payload that disagrees with its own
 seed) is REFUSED by the rebuild — the rebuild is honest, the binding is
 checked, never assumed."""
 s, chain = _chained_session(tmp_path, "PHIBED-D7-TAMPER-0001")
 s.advance(3)
 s.persist_to_disk()
 bound = chain.latest_anchor()
 forged = dict(bound)
 forged["C"] = float(bound["C"]) + 0.25   # a lying coherence
 forged["drive_table_sha256"] = "0" * 64   # a lying drive table
 chain.write_session_anchor(forged)    # signed, but inconsistent
 r = Session.rebuild(forged, wav_path=DEFAULT_WAV, chain=chain)
 v = r.bound_anchor_verify
 assert v["ok"] is False
 assert v["checks"]["C"] is False
 assert v["checks"]["drive_table_sha256"] is False
 # the rebuild itself is honest: it recomputes C from the seed
 assert r.C == pytest.approx(float(bound["C"]), abs=1e-12)
 assert r._drive_table_hash() == bound["drive_table_sha256"]


def test_rebuild_from_the_chain_without_a_binding_record(tmp_path):
 """The rebuild finds the session's bound anchor by session_id when the
 anchor file carries no ``chain`` block (the legacy anchors)."""
 s, chain = _chained_session(tmp_path, "PHIBED-D7-LEGACY-0001")
 s.advance(2)
 s.persist_to_disk()
 bound = chain.latest_anchor()
 legacy = {k: v for k, v in bound.items() if k != "chain"}
 r = Session.rebuild(legacy, wav_path=DEFAULT_WAV, chain=chain)
 assert r.bound_anchor_verify["ok"] and r.bound_anchor_verify["bound"]


def test_kill9_rebuild_from_the_chain(tmp_path):
 """THE F5 PATTERN: a hard kill -9 mid-emit, then a FRESH process rebuilds
 the session FROM THE CHAIN (ΔC = 0, ΔΩ = 0, the drive hash matches)."""
 work = tmp_path / "f5_chain_work"
 work.mkdir(parents=True, exist_ok=True)
 env = dict(os.environ)
 p = subprocess.Popen([sys.executable, str(F5_WORKER), "write-chain",
       str(work)], stdout=subprocess.PIPE,
       stderr=subprocess.PIPE, env=env, cwd=str(CAMPAIGN))
 alive = work / "alive.json"
 deadline = time.time() + 30.0
 while time.time() < deadline and not alive.exists():
  if p.poll() is not None:
   break
  time.sleep(0.05)
 assert alive.exists(), "the chained write worker did not reach the alive marker"
 rc_before = p.poll()
 try:
  os.kill(p.pid, 9)  # a real kill -9
 except OSError:
  pass
 p.wait(timeout=10)
 assert rc_before is None, "the worker exited before the kill"

 p2 = subprocess.Popen([sys.executable, str(F5_WORKER), "verify-chain",
       str(work)], stdout=subprocess.PIPE,
       stderr=subprocess.PIPE, env=env, cwd=str(CAMPAIGN))
 out, err = p2.communicate(timeout=60)
 assert p2.returncode == 0, (out.decode()[-800:], err.decode()[-800:])
 res = json.loads((work / "verify_chain_result.json").read_text(encoding="utf-8"))
 assert res["anchor_from_chain"] is True
 assert res["dC"] == 0.0 and res["dOmega"] == 0.0
 assert res["drive_table_matches"] is True
 assert res["bound_anchor_ok"] is True
 assert res["chain_verify_ok"] is True
 assert res["dose_ledger_verify"]["ok"] is True
 assert res["omega_C_cross_check"]["ok"] is True


def test_bind_session_store_is_append_only_and_idempotent(tmp_path):
 """The store -> chain backfill binds the anchors + refusals once."""
 store = tmp_path / "store"
 store.mkdir(parents=True, exist_ok=True)
 s = Session(wav_path=DEFAULT_WAV, chain=None, chain_dir=store,
    session_id="PHIBED-D7-STORE-0001")
 s.start_session(scale=["cosmic"])
 s.advance(2)
 s.persist_to_disk()

 chain = ReceiptChain(tmp_path / "backfill.jsonl", input_sha256="b" * 64)
 first = bind_session_store(chain, store)
 assert first["anchors_bound"] == 1 and first["refusals_bound"] == 1
 assert first["chain_verify_ok"] is True
 n_after_first = chain.verify()["n"]

 second = bind_session_store(chain, store)
 assert second["anchors_bound"] == 0 and second["refusals_bound"] == 0
 assert second["anchors_skipped"] == 1 and second["refusals_skipped"] == 1
 assert chain.verify()["n"] == n_after_first, "the backfill is not idempotent"
 assert chain.verify()["ok"]


# ---------------------------------------------------------------------------
# (2) the two receipt-clock conventions labelled
# ---------------------------------------------------------------------------
def test_every_new_receipt_carries_an_explicit_clock_label():
 """The session seal is ``session-logical``; the default is wall-provenance."""
 logical = seal(_report("logical"), timestamp=1700000000.0,
     input_sha256="a" * 64, clock=CLOCK_SESSION_LOGICAL)
 wall = seal(_report("wall"), timestamp=1794793049.5,
    input_sha256="a" * 64)
 assert logical["clock"] == CLOCK_SESSION_LOGICAL
 assert wall["clock"] == CLOCK_WALL_PROVENANCE
 # t_iso is CONSISTENT with the label: the logical counter is never rendered
 # as a fake wall instant.
 assert logical["t_iso"] == "session-logical:1700000000"
 assert wall["t_iso"].startswith("2026-") or "T" in wall["t_iso"]
 assert wall["t_iso"] == render_t_iso(wall["t"], CLOCK_WALL_PROVENANCE)
 assert logical["t_iso"] == render_t_iso(logical["t"], CLOCK_SESSION_LOGICAL)
 # both verify (the labelled t_iso is re-derived)
 assert verify_chain([logical])["ok"]
 assert verify_chain([wall])["ok"]


def test_the_session_seal_path_labels_its_receipts(tmp_path):
 """Every receipt a Session seals is on the session-logical clock; the
 anchor BINDING receipt is a wall-provenance event (it is bound after the
 fact)."""
 s, chain = _chained_session(tmp_path, "PHIBED-D7-CLOCK-0001")
 s.advance(1)
 s._seal(_report("session"))
 assert s.receipts
 for r in s.receipts:
  assert r["clock"] == CLOCK_SESSION_LOGICAL
  assert r["t_iso"] == render_t_iso(r["t"], CLOCK_SESSION_LOGICAL)
 items = chain._receipts()
 assert items
 anchors = chain.session_anchor_receipts()
 assert anchors and all(r["clock"] == CLOCK_WALL_PROVENANCE for r in anchors)
 # every receipt in the chain is labelled, explicitly
 for r in items:
  assert r["clock"] in CLOCK_KEYS
 assert chain.verify()["ok"]


def test_the_chain_order_is_seq_based_never_t(tmp_path):
 """A backwards ``t`` with intact seq/prev_hash still verifies; a broken
 seq does not. The order is NEVER the clock."""
 chain = ReceiptChain(tmp_path / "order.jsonl", input_sha256="a" * 64)
 chain.append(_report("first"), timestamp=1700000009.0,
     clock=CLOCK_SESSION_LOGICAL)
 chain.append(_report("second (an earlier counter)"), timestamp=1700000002.0,
     clock=CLOCK_SESSION_LOGICAL)
 v = chain.verify()
 assert v["ok"], v["errors"]
 assert [r["seq"] for r in v["results"]] == [1, 2]
 assert v["results"][1]["checks"]["seq"]["ok"]

 # a broken seq is refused
 items = [json.loads(line) for line in
    chain.path.read_text(encoding="utf-8").splitlines() if line.strip()]
 broken = [items[0], dict(items[1], seq=7)]
 bad = verify_chain(broken)
 assert bad["ok"] is False
 assert any("seq" in e for e in bad["errors"])


def test_an_unlabelled_clock_is_refused_at_seal_time():
 """Honesty: a receipt cannot be sealed with an unknown clock convention."""
 with pytest.raises(ValueError, match="clock"):
  seal(_report("nope"), timestamp=1.0, input_sha256="a" * 64,
    clock="sidereal")


def test_the_campaign_chain_conventions_are_labelled():
 """Every campaign-chain receipt carries a label (explicit, or the declared
 legacy derivation); the explicit labels partition into the two keys; the
 labelled t_iso re-derives."""
 if not CHAIN_PATH.exists():
  pytest.skip("the campaign chain is absent")
 items = [json.loads(line) for line in
    CHAIN_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
 assert items, "the campaign chain is empty"
 labels = Counter(clock_convention(r) for r in items)
 assert set(labels) <= set(CLOCK_KEYS)
 assert labels[CLOCK_SESSION_LOGICAL] > 0
 assert labels[CLOCK_WALL_PROVENANCE] > 0
 for r in items:
  if "clock" in r:
   assert r["clock"] in CLOCK_KEYS
   assert r["t_iso"] == render_t_iso(r["t"], r["clock"])
 # the chain still verifies end-to-end
 v = verify_chain(CHAIN_PATH)
 assert v["ok"], v["errors"][:3]


# ---------------------------------------------------------------------------
# (3) the meter as Law 7's integer ledger
# ---------------------------------------------------------------------------
def test_the_meter_is_an_integer_ledger_that_balances_every_step():
 """Every drive cycle draws ONE integer unit; served + owed == granted."""
 m = DoseMeter()
 assert DOSE_UNITS_PER_CYCLE == 1
 m.grant(5)
 assert (m.granted, m.served, m.owed) == (5, 0, 5)
 for cycle in range(1, 6):
  assert m.draw(1) == 1
  assert m.cycles == cycle
  assert m.served + m.owed == m.granted
  assert m.verify()["ok"]
 assert (m.granted, m.served, m.owed) == (5, 5, 0)
 v = m.verify()
 assert v["ok"] and v["law"] == "served + owed == granted"
 # a draw can never serve more than is owed (the exact burn)
 assert m.draw(3) == 0


def test_the_float_omega_C_is_the_coherence_dose(tmp_path):
 """Ω_C = Σ_n max(C_n − C_crit, 0) — the corpus's coherence dose
 (``∫(C(t) − C_crit)⁺ dt``), cross-checked against its closed form."""
 s, _ = _chained_session(tmp_path, "PHIBED-D7-DOSE-0001")
 s.advance(60)
 expected = s.coherence_dose_expected()
 cc = s.meter.cross_check_float(s.omega_C, expected)
 assert cc["ok"] and cc["delta"] <= 1e-12
 assert "coherence dose" in cc["relationship"]
 assert s.meter.cross_check_float(0.5, expected)["ok"] is False


def test_a_tampered_ledger_is_detected():
 """A served count raised without a grant breaks the law -> detected."""
 m = DoseMeter()
 m.grant(4)
 m.draw(2)
 assert m.verify()["ok"]
 m.served += 1      # the tamper
 v = m.verify()
 assert v["ok"] is False
 assert v["checks"]["balance"] is False
 assert v["checks"]["served_le_granted"] is True
 # a non-integer quantity is detected too
 m2 = DoseMeter()
 m2.grant(2)
 m2.draw(1)
 m2.served = 1.5
 assert m2.verify()["ok"] is False
 assert m2.verify()["checks"]["integer"] is False


def test_the_meter_is_wired_into_the_session_and_its_anchor(tmp_path):
 """The session's advance drives the ledger; the anchor carries it; the
 rebuild restores it."""
 s, _ = _chained_session(tmp_path, "PHIBED-D7-METER-0001")
 s.advance(7)
 snap = s.meter.snapshot()
 assert (snap["granted"], snap["served"], snap["owed"], snap["cycles"]) == (7, 7, 0, 7)
 assert snap["balanced"] is True
 assert s.meter_cross_check["ok"]
 assert abs(s.omega_C - s.coherence_dose_expected()) <= 1e-12
 anchor = s.persist()
 assert anchor["dose_ledger"] == snap
 assert anchor["omega_C_cross_check"]["ok"]
 assert s.stats()["dose_ledger"]["law"] == "served + owed == granted"

 r = Session.rebuild(anchor, wav_path=DEFAULT_WAV)
 assert r.meter.snapshot() == snap
 assert r.meter.verify()["ok"]


def test_a_legacy_anchor_replays_the_ledger_from_its_cycle_count(tmp_path):
 """An anchor with no ledger block (a pre-D7 anchor) is replayed from
 n_cycles — the rebuild never invents a ledger."""
 s, _ = _chained_session(tmp_path, "PHIBED-D7-METER-LEGACY-0001")
 s.advance(3)
 anchor = {k: v for k, v in s.persist().items() if k != "dose_ledger"}
 r = Session.rebuild(anchor, wav_path=DEFAULT_WAV)
 assert r.meter.snapshot()["served"] == 3
 assert r.meter.verify()["ok"]
