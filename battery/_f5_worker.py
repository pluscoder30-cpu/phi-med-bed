# -*- coding: utf-8 -*-
"""
battery/_f5_worker.py — the F5 reboot-from-floor worker process.

THIS IS A REAL DISK/RESTART FALSIFIER WITH A REAL SEED REBUILD, not the S3
in-memory state machine and not a read-back of the anchor.

  write  <workdir>   build a ``phibed.session.Session``, earn the gates, emit,
                     advance the coherence, write the anchor to
                     <workdir>/anchor.json (the SEED + the cycle count + the
                     WAV SHA-256 binding), drop <workdir>/alive.json, then
                     sleep until the parent kill -9's this process.
  verify <workdir>   load <workdir>/anchor.json, REBUILD the session from the
                     persisted seed (the coherence is replayed from the
                     phi-ground under the pinned saturating model; the drive
                     table is REGENERATED from the seed), assert the resumed
                     C / Omega_C equal the persisted values within 1e-9, that
                     the regenerated drive table's hash equals the persisted
                     hash, and that C is never zero; write verify_result.json.

The parent (f_tests.f5_reboot_from_floor) launches `write`, waits for the alive
marker, kill -9's the worker, then launches `verify` in a FRESH process.  The
anchor therefore crosses a process boundary and a hard kill — and the resumed
session is REBUILT from the persisted seed, not read back.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import PHI_INV, GAMMA, S1_WAV, pcm_payload_sha256  # noqa: E402
from phibed.receipts.chain import ReceiptChain  # noqa: E402
from phibed.session import Session  # noqa: E402

ANCHOR_SCHEMA = "phibed/session-anchor-v1"


def _build_session(wav_path: Path) -> Session:
    """Build a session, earn the four gates, and emit a drive table."""
    s = Session(wav_path=wav_path, chain=None)
    s.start_session(scale=["micro", "macro"], mode="bedside", chapter=3,
                    earn_box=False)
    s.issue_box_receipt(D=0.30)          # the declared D-cap (the G2 gate)
    s.source_register()                  # the G3 gate
    s.couple()                           # the G4 gate
    s.try_emit()                         # the drive table
    return s


def cmd_write(workdir: str) -> int:
    workdir = Path(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    session = _build_session(S1_WAV)
    session.advance(5)
    (workdir / "anchor.json").write_text(
        json.dumps(session.persist(), indent=2), encoding="utf-8")
    (workdir / "alive.json").write_text(
        json.dumps({"pid": "alive", "seq": session.seq}), encoding="utf-8")
    # mid-emit: sleep until the parent kill -9's this process
    while True:
        time.sleep(0.2)


def cmd_verify(workdir: str) -> int:
    workdir = Path(workdir)
    anchor = json.loads((workdir / "anchor.json").read_text(encoding="utf-8"))
    # THE REBUILD: reconstruct the session from the persisted seed.
    session = Session.rebuild(anchor, wav_path=S1_WAV)
    dC = abs(session.C - anchor["C"])
    dO = abs(session.omega_C - anchor["omega_C"])
    rebuilt_hash = session._drive_table_hash()
    drive_matches = (rebuilt_hash == anchor.get("drive_table_sha256"))
    expected_sha = pcm_payload_sha256(S1_WAV)
    result = {
        "schema": "phibed/f5-verify-v1",
        "dC": dC,
        "dOmega": dO,
        "C": session.C,
        "omega_C": session.omega_C,
        "seq": session.seq,
        "C_gt_zero": session.C > 0.0,
        "C_is_phi_ground": abs(session.C - PHI_INV) > 0.0,
        "n_drive_rows_rebuilt": len(session.drive_table),
        "drive_table_sha256": rebuilt_hash,
        "drive_table_matches": drive_matches,
        "rebuilt_from_seed": session.seed == int(anchor["seed"]),
        "wav_sha256": anchor["input"]["sha256"],
        "wav_sha256_matches": anchor["input"]["sha256"] == expected_sha,
        "anchor_on_disk": (workdir / "anchor.json").exists(),
        "pass": (dC <= 1e-9 and dO <= 1e-9 and session.C > 0.0
                 and drive_matches
                 and anchor["input"]["sha256"] == expected_sha),
    }
    (workdir / "verify_result.json").write_text(
        json.dumps(result, indent=2), encoding="utf-8")
    return 0 if result["pass"] else 1


# ---------------------------------------------------------------------------
# THE D7 CHAIN VARIANT: the anchor + the refusals are BOUND into a chain; the
# fresh process REBUILDS FROM THE CHAIN (not from the anchor file).
# ---------------------------------------------------------------------------
def _build_chained_session(workdir: Path) -> Session:
    """Build a session attached to a chain in ``workdir`` (the D7 binding)."""
    chain = ReceiptChain(workdir / "PHI_BED_CHAIN.jsonl",
                         input_sha256=pcm_payload_sha256(S1_WAV))
    s = Session(wav_path=S1_WAV, chain=chain, chain_dir=workdir)
    s.start_session(scale=["micro", "macro"], mode="bedside", chapter=3,
                    earn_box=False)
    s.issue_box_receipt(D=0.30)
    s.source_register()
    s.couple()
    s.try_emit()
    return s


def cmd_write_chain(workdir: str) -> int:
    workdir = Path(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    session = _build_chained_session(workdir)
    session.advance(5)
    # the D7 binding: the anchor + the refusals go into the chain; the anchor
    # file records WHERE it is bound.
    session.persist_to_disk()
    (workdir / "alive.json").write_text(
        json.dumps({"pid": "alive", "seq": session.seq}), encoding="utf-8")
    while True:
        time.sleep(0.2)


def cmd_verify_chain(workdir: str) -> int:
    workdir = Path(workdir)
    chain = ReceiptChain(workdir / "PHI_BED_CHAIN.jsonl",
                         input_sha256=pcm_payload_sha256(S1_WAV))
    # THE REBUILD FROM THE CHAIN: the anchor payload is read out of the chain,
    # NOT out of the anchor file.
    anchor = chain.latest_anchor()
    anchor_files = sorted((workdir).glob("*_anchor.json"))
    anchor_file = (json.loads(anchor_files[0].read_text(encoding="utf-8"))
                   if anchor_files else {})
    session = Session.rebuild(anchor, wav_path=S1_WAV, chain=chain)
    dC = abs(session.C - anchor["C"])
    dO = abs(session.omega_C - anchor["omega_C"])
    rebuilt_hash = session._drive_table_hash()
    drive_matches = (rebuilt_hash == anchor.get("drive_table_sha256"))
    bound = session.bound_anchor_verify
    v = chain.verify()
    result = {
        "schema": "phibed/f5-chain-verify-v1",
        "anchor_from_chain": True,
        "chain_anchor_seq": chain.session_anchor_receipts()[-1]["seq"],
        "anchor_file_matches_chain": (
            anchor_file.get("drive_table_sha256")
            == anchor.get("drive_table_sha256")),
        "dC": dC, "dOmega": dO, "C": session.C, "omega_C": session.omega_C,
        "drive_table_sha256": rebuilt_hash,
        "drive_table_matches": drive_matches,
        "bound_anchor_verify": bound,
        "bound_anchor_ok": bool(bound.get("ok")),
        "chain_verify_ok": v["ok"],
        "dose_ledger": session.meter.snapshot(),
        "dose_ledger_verify": session.meter.verify(),
        "omega_C_cross_check": session.meter_cross_check,
        "pass": (dC <= 1e-9 and dO <= 1e-9 and drive_matches
                 and bound.get("ok") and v["ok"]
                 and session.meter.verify()["ok"]
                 and session.meter_cross_check["ok"]),
    }
    (workdir / "verify_chain_result.json").write_text(
        json.dumps(result, indent=2), encoding="utf-8")
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in (
            "write", "verify", "write-chain", "verify-chain"):
        print("usage: _f5_worker.py {write|verify|write-chain|verify-chain} "
              "<workdir>")
        raise SystemExit(2)
    mode, workdir = sys.argv[1], sys.argv[2]
    if mode == "write":
        cmd_write(workdir)
    elif mode == "verify":
        raise SystemExit(cmd_verify(workdir))
    elif mode == "write-chain":
        cmd_write_chain(workdir)
    else:
        raise SystemExit(cmd_verify_chain(workdir))
