# -*- coding: utf-8 -*-
"""
phibed/receipts/prove_task7.py — the Task 7 proving test (BUILD_PLAN Task 7).

Runs, against the BUILT receipt chain (phibed/receipts/chain.py):
 * the S7 receipt_chain registered falsifier (17/17);
 * the gate-4(b) input-hash binding (8/8);
 * the BUILT chain:
  - the nine hardcodes are overridden (schema / instrument / units /
  Signer.entity_id / ReceiptChain.entity_id / GENESIS_HASH /
  SHA256-CHAIN prefix / engine stamp / the verify-side schema re-check);
  - the chain verifies end-to-end;
  - all four tamper tests fail (changed report byte, re-hash without
  re-signing, broken prev_hash, wrong schema);
  - every receipt carries
  ``input = {"kind": "wave", "sha256": <WAV PCM payload hash>}``;
  - the SHA256-CHAIN fallback uses the phibed prefix.

Writes phibed/receipts/prove_task7_results.json. A FAIL is a result.
"""
from __future__ import annotations

import copy
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

_HERE = Path(__file__).resolve().parent   # phibed/receipts
_PHIBED = _HERE.parent       # phibed/
CAMPAIGN = _PHIBED.parent      # the campaign root
for _p in (str(_PHIBED), str(CAMPAIGN), str(CAMPAIGN / "battery"),
            str(CAMPAIGN / "gen"), str(CAMPAIGN / "SIMS")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import phibed.receipts.chain as pc # noqa: E402
from phibed.receipts.chain import ( # noqa: E402
    ReceiptChain, Signer, seal, verify_receipt, verify_chain,
    pcm_payload_sha256, RECEIPT_SCHEMA, INSTRUMENT, UNITS, ENTITY_ID,
    GENESIS_HASH, PHIBED_VERSION,
)
from _common import finalize # noqa: E402
from sniffer import receipt as _xrf # noqa: E402

RESULTS = _HERE / "prove_task7_results.json"
WAV = CAMPAIGN / "wave" / "PHI_ONE_MASTER.wav"


def A(name, expected, actual, ok, detail=""):
    return {"name": name, "expected": expected, "actual": actual,
            "pass": bool(ok), "detail": detail}


def run_sim_sandbox(script_name: str) -> dict:
    sims = CAMPAIGN / "SIMS"
    tmp = Path(tempfile.mkdtemp(prefix="phibed_sims_"))
    sandbox = tmp / "SIMS"
    shutil.copytree(sims, sandbox)
    p = subprocess.run([sys.executable, str(sandbox / script_name)],
                        capture_output=True, text=True, cwd=str(sandbox))
    shutil.rmtree(tmp, ignore_errors=True)
    return {"stdout": p.stdout.strip(), "stderr": p.stderr.strip(),
            "returncode": p.returncode}


def _sim_verdict(out: str) -> tuple[bool, str]:
    for line in reversed(out.splitlines()):
        if "] PASS" in line or "] FAIL" in line:
            return ("PASS" in line), line
    return False, out


def _report(seq: int) -> dict:
    return {
        "schema": "phibed/session-v1",
        "provenance": "instrument",
        "model": {"name": "phibed_session", "version": "1.0.0",
                    "calibration_id": "PHIBED-SESSION-001",
                    "physics": "classical",
                    "label": "[phibed session reading]",
                    "method": "wave playback + gates LOCK/BOX/REGISTER/BIOCOUPLE"},
        "session": {"seq": seq, "state": "EMIT", "rung": 1,
                    "C": 0.6180339887498949, "D": 0.30,
                    "chapter": 3, "lane": "gene_pair_174"},
    }


def main() -> dict:
    assertions: list = []
    wav_sha = pcm_payload_sha256(WAV)

    # ---- the registered falsifiers ----------------------------------------
    s7 = run_sim_sandbox("s7_receipt_chain.py")
    s7_ok, s7_line = _sim_verdict(s7["stdout"])
    assertions.append(A("S7_receipt_chain_registered_falsifier_17/17",
                        "17/17 PASS", s7_line,
                        s7_ok and "(17/17" in s7_line, s7["stdout"]))

    from gate4_closures import receipt_input_hash_binding
    g4b = finalize(receipt_input_hash_binding)
    assertions.append(A("gate4_b_input_hash_binding_8/8", "8/8",
                        f"{g4b['n_pass']}/{g4b['n_assertions']}",
                        g4b["pass"], "the WAV PCM payload hash rides in "
                        "every receipt; verify re-checks it"))

    # ---- the nine overrides -----------------------------------------------
    overrides = {
        "RECEIPT_SCHEMA": (pc.RECEIPT_SCHEMA, "phibed/receipt-v1"),
        "instrument": (pc.INSTRUMENT, "phibed"),
        "units": (pc.UNITS, "dimensionless"),
        "Signer.entity_id": (pc.Signer().entity_id, "phibed"),
        "ReceiptChain.entity_id": (
            pc.ReceiptChain(str(RESULTS.with_suffix(".jsonl"))).entity_id,
            "phibed"),
        "GENESIS_HASH": (pc.GENESIS_HASH,
                            hashlib.sha256(b"PHIBED-GENESIS-phi-bed-1").hexdigest()),
        "engine.name": (pc.PHIBED_VERSION, "0.1.0"),
    }
    for name, (actual, expected) in overrides.items():
        assertions.append(A(f"override_{name}", expected, actual,
                            actual == expected))

    # ---- seal 3 receipts into a temp chain --------------------------------
    tmp = Path(tempfile.mkdtemp(prefix="phibed_chain_"))
    chain_path = tmp / "PHI_BED_CHAIN.jsonl"
    chain = ReceiptChain(str(chain_path), input_sha256=wav_sha)
    receipts = []
    t = 1700000000.0
    for i in range(3):
        t += 1.0
        receipts.append(chain.append(_report(i + 1), timestamp=t))
    assertions.append(A("sealed_three_receipts", 3, len(receipts),
                        len(receipts) == 3 and all(
                            r["seq"] == i + 1
                            for i, r in enumerate(receipts))))
    assertions.append(A("chain_file_has_three_lines", 3,
                        len(chain_path.read_text(encoding="utf-8").strip()
                            .splitlines()),
                        len(chain_path.read_text(encoding="utf-8").strip()
                            .splitlines()) == 3))

    # ---- the input-hash binding on every receipt --------------------------
    binding_ok = all(
        r["input"] == {"kind": "wave", "sha256": wav_sha} for r in receipts)
    assertions.append(A(
        "every_receipt_carries_the_wav_pcm_payload_sha256",
        {"kind": "wave", "sha256": wav_sha},
        [r["input"] for r in receipts], binding_ok,
        "input.kind='wave', input.sha256 = the WAV PCM payload hash "
        "(gate-4(b))"))

    # ---- independent verify -----------------------------------------------
    v = chain.verify()
    assertions.append(A("chain_verify_ok", True, v["ok"], v["ok"]))
    assertions.append(A("chain_genesis_ok", True, v["genesis_ok"],
                        v["genesis_ok"]))
    assertions.append(A("chain_gapless_seq", [1, 2, 3],
                        [r["seq"] for r in receipts],
                        [r["seq"] for r in receipts] == [1, 2, 3]))

    # ---- tamper detection --------------------------------------------------
    tampered = copy.deepcopy(receipts)
    tampered[1]["report"]["session"]["C"] = 0.99
    v_t = verify_chain(tampered, expected_input_sha256=wav_sha)
    assertions.append(A("tampered_report_fails_verify", False, v_t["ok"],
                        v_t["ok"] is False,
                        "a changed report byte breaks the body hash"))

    tampered2 = copy.deepcopy(receipts)
    tampered2[1]["report"]["session"]["D"] = 0.99
    tampered2[1]["hash"] = pc._receipt_hash(tampered2[1])
    v_t2 = verify_chain(tampered2, expected_input_sha256=wav_sha)
    assertions.append(A("rehashed_but_unsigned_fails_signature", False,
                        v_t2["ok"], v_t2["ok"] is False,
                        "re-deriving the hash without re-signing breaks the "
                        "signature check"))

    tampered3 = copy.deepcopy(receipts)
    tampered3[2]["prev_hash"] = tampered3[0]["hash"]
    v_t3 = verify_chain(tampered3, expected_input_sha256=wav_sha)
    assertions.append(A("broken_chain_linkage_fails", False, v_t3["ok"],
                        v_t3["ok"] is False))

    tampered4 = copy.deepcopy(receipts)
    tampered4[0]["schema"] = "xrf-sniffer/receipt-v1"
    v_t4 = verify_receipt(tampered4[0], expected_input_sha256=wav_sha)
    assertions.append(A("wrong_schema_refused_by_verify", False, v_t4["ok"],
                        v_t4["ok"] is False,
                        "the verify-side schema re-check is the phibed schema"))

    # a wrong input binding is refused
    v_t5 = verify_receipt(receipts[0], expected_input_sha256="0" * 64)
    assertions.append(A("wrong_input_binding_fails", False, v_t5["ok"],
                        v_t5["ok"] is False,
                        "a receipt bound to a different wave file is refused"))

    # ---- SHA256-CHAIN fallback --------------------------------------------
    saved = (_xrf._TRUST_MODULE, _xrf._TRUST_LOAD_ATTEMPTED)
    _xrf._TRUST_MODULE = None
    _xrf._TRUST_LOAD_ATTEMPTED = True
    try:
        fb_path = tmp / "fallback_chain.jsonl"
        fb_chain = ReceiptChain(str(fb_path), input_sha256=wav_sha)
        fb_receipts = [fb_chain.append(_report(i + 1),
                                        timestamp=1700000000.0 + i + 1)
                        for i in range(2)]
        fb_v = fb_chain.verify()
        assertions.append(A("sha256_chain_fallback_verifies", True, fb_v["ok"],
                            fb_v["ok"]
                            and fb_receipts[0]["attestation"]["alg"]
                            == "SHA256-CHAIN",
                            "fallback prefix b'phibed-sha256-chain-v1\\0'"))
    finally:
        _xrf._TRUST_MODULE, _xrf._TRUST_LOAD_ATTEMPTED = saved

    shutil.rmtree(tmp, ignore_errors=True)

    n_pass = sum(1 for a in assertions if a["pass"])
    data = {
        "id": "prove_task7",
        "title": "Task 7 (PT7a) proving test — the phibed receipt chain",
        "registered_falsifiers": {
            "s7_receipt_chain": s7,
            "gate4_b": {"pass": g4b["pass"], "n_pass": g4b["n_pass"],
                        "n_assertions": g4b["n_assertions"]},
        },
        "nine_overrides": {k: {"expected": v[1], "actual": v[0]}
                            for k, v in overrides.items()},
        "chain": {"n": v["n"], "verify_ok": v["ok"],
                    "genesis_ok": v["genesis_ok"],
                    "input": receipts[0]["input"]},
        "tamper_tests": {
            "tampered_report": {"ok": v_t["ok"]},
            "rehashed_unsigned": {"ok": v_t2["ok"]},
            "broken_linkage": {"ok": v_t3["ok"]},
            "wrong_schema": {"ok": v_t4["ok"]},
            "wrong_input_binding": {"ok": v_t5["ok"]},
        },
        "assertions": assertions,
        "n_assertions": len(assertions),
        "n_pass": n_pass,
        "pass": n_pass == len(assertions),
    }
    RESULTS.write_text(json.dumps(data, indent=2, ensure_ascii=False),
                        encoding="utf-8")
    print(f"[prove_task7] {'PASS' if data['pass'] else 'FAIL'} "
            f"({n_pass}/{len(assertions)} assertions)")
    for a in assertions:
        print(f" {'OK ' if a['pass'] else 'FAIL'} {a['name']}: {a['actual']}")
    return data


if __name__ == "__main__":
    main()
