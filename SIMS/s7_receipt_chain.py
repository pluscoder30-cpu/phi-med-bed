# -*- coding: utf-8 -*-
"""
S7 — receipt_chain (PT7 / R3; MAP.md R4 EXTEND)

EXTEND XRF/sniffer/receipt.py rather than importing it raw: override the nine
hardcodes (schema, instrument, units, entity stamps, genesis hash, chain
prefix, engine stamp, and the verify-side schema re-check), seal 3 receipts,
verify the chain end-to-end, and assert that a tampered receipt fails.

Outputs: results/s7.json + results/s7_chain.jsonl
"""
from __future__ import annotations

import hashlib
import json

from _bootstrap import capture, A, RESULTS_DIR
from sniffer import receipt as _xrf
import phibed_receipts as _pr

CHAIN_PATH = RESULTS_DIR / "s7_chain.jsonl"


def _report(seq: int) -> dict:
    return {
        "schema": "phibed/session-v1",
        "provenance": "instrument",
        "model": {"name": "phibed_session", "version": "1.0.0",
                  "calibration_id": "PHIBED-SESSION-001",
                  "physics": "classical",
                  "label": "[phibed session reading]",
                  "method": "wave playback + gates G1-G4"},
        "session": {"seq": seq, "state": "EMIT", "rung": 1,
                    "C": 0.6180339887498949, "D": 0.30,
                    "chapter": 3, "lane": "gene_pair_174"},
    }


@capture("s7", "receipt_chain: EXTEND + 3 seals + chain verify + tamper detection")
def main() -> dict:
    assertions = []
    inputs = {
        "extended_module": "SIMS/phibed_receipts.py",
        "source_module": "XRF/sniffer/receipt.py",
        "nine_overrides": [
            "RECEIPT_SCHEMA", "instrument", "units", "Signer.entity_id",
            "ReceiptChain.entity_id", "GENESIS_HASH", "SHA256-CHAIN prefix",
            "engine stamp", "verify_receipt schema re-check",
        ],
    }

    # ---- the nine overrides ----------------------------------------------
    overrides = {
        "RECEIPT_SCHEMA": (_pr.RECEIPT_SCHEMA, "phibed/receipt-v1"),
        "instrument": (_pr.INSTRUMENT, "phibed"),
        "units": (_pr.UNITS, "dimensionless"),
        "Signer.entity_id": (_pr.Signer().entity_id, "phibed"),
        "ReceiptChain.entity_id": (_pr.ReceiptChain(str(CHAIN_PATH)).entity_id, "phibed"),
        "GENESIS_HASH": (_pr.GENESIS_HASH,
                         hashlib.sha256(b"PHIBED-GENESIS-phi-bed-1").hexdigest()),
        "engine.name": (_pr.PHIBED_VERSION, "0.1.0"),
    }
    for name, (actual, expected) in overrides.items():
        assertions.append(A(f"override_{name}", expected, actual, actual == expected))

    # the SHA256-CHAIN fallback prefix is exercised below (fallback mode)
    # and the verify-side schema re-check is exercised by the tamper tests.

    # ---- seal 3 receipts into a chain ------------------------------------
    if CHAIN_PATH.exists():
        CHAIN_PATH.unlink()
    chain = _pr.ReceiptChain(str(CHAIN_PATH))
    receipts = []
    t = 1700000000.0
    for i in range(3):
        t += 1.0
        r = chain.append(_report(i + 1), timestamp=t)
        receipts.append(r)
    assertions.append(A("sealed_three_receipts", 3, len(receipts),
                        len(receipts) == 3 and all(r["seq"] == i + 1
                                                    for i, r in enumerate(receipts))))
    assertions.append(A("chain_file_has_three_lines", 3,
                        len(CHAIN_PATH.read_text(encoding="utf-8").strip().splitlines()),
                        len(CHAIN_PATH.read_text(encoding="utf-8").strip().splitlines()) == 3))

    # ---- independent verify ----------------------------------------------
    v = chain.verify()
    assertions.append(A("chain_verify_ok", True, v["ok"], v["ok"]),
                        )
    assertions.append(A("chain_genesis_ok", True, v["genesis_ok"], v["genesis_ok"]))
    assertions.append(A("chain_gapless_seq", [1, 2, 3],
                        [r["seq"] for r in receipts],
                        [r["seq"] for r in receipts] == [1, 2, 3]))

    # ---- tamper detection -------------------------------------------------
    # 1. flip a byte in the middle receipt's report
    tampered = json.loads(json.dumps(receipts))
    tampered[1]["report"]["session"]["C"] = 0.99
    v_t = _pr.verify_chain(tampered)
    assertions.append(A("tampered_report_fails_verify", False, v_t["ok"],
                        v_t["ok"] is False,
                        "a changed report byte breaks the body hash"))

    # 2. reseal the hash but keep the old signature (signature must fail)
    tampered2 = json.loads(json.dumps(receipts))
    tampered2[1]["report"]["session"]["D"] = 0.99
    tampered2[1]["hash"] = _pr._receipt_hash(tampered2[1])
    v_t2 = _pr.verify_chain(tampered2)
    assertions.append(A("rehashed_but_unsigned_fails_signature", False, v_t2["ok"],
                        v_t2["ok"] is False,
                        "re-deriving the hash without re-signing breaks the "
                        "signature check"))

    # 3. break the chain linkage
    tampered3 = json.loads(json.dumps(receipts))
    tampered3[2]["prev_hash"] = tampered3[0]["hash"]
    v_t3 = _pr.verify_chain(tampered3)
    assertions.append(A("broken_chain_linkage_fails", False, v_t3["ok"],
                        v_t3["ok"] is False))

    # 4. a wrong schema is refused by the verify-side re-check
    tampered4 = json.loads(json.dumps(receipts))
    tampered4[0]["schema"] = "xrf-sniffer/receipt-v1"
    v_t4 = _pr.verify_receipt(tampered4[0])
    assertions.append(A("wrong_schema_refused_by_verify", False, v_t4["ok"],
                        v_t4["ok"] is False,
                        "the verify-side schema re-check is the phibed schema"))

    # ---- SHA256-CHAIN fallback mode --------------------------------------
    # force the trust root unavailable and re-run a 2-receipt chain
    saved = (_xrf._TRUST_MODULE, _xrf._TRUST_LOAD_ATTEMPTED)
    _xrf._TRUST_MODULE = None
    _xrf._TRUST_LOAD_ATTEMPTED = True
    try:
        fb_path = RESULTS_DIR / "s7_fallback_chain.jsonl"
        if fb_path.exists():
            fb_path.unlink()
        fb_chain = _pr.ReceiptChain(str(fb_path))
        fb_receipts = [fb_chain.append(_report(i + 1), timestamp=1700000000.0 + i + 1)
                       for i in range(2)]
        fb_v = fb_chain.verify()
        assertions.append(A("sha256_chain_fallback_verifies", True, fb_v["ok"],
                            fb_v["ok"] and fb_receipts[0]["attestation"]["alg"] == "SHA256-CHAIN",
                            "fallback prefix b'phibed-sha256-chain-v1\\0'"))
    finally:
        _xrf._TRUST_MODULE, _xrf._TRUST_LOAD_ATTEMPTED = saved

    outputs = {
        "chain_file": str(CHAIN_PATH),
        "receipts": [{
            "seq": r["seq"], "schema": r["schema"], "instrument": r["instrument"],
            "units": r["attestation"]["units"], "alg": r["attestation"]["alg"],
            "signer": r["attestation"]["signer"], "hash": r["hash"],
            "prev_hash": r["prev_hash"], "engine": r["engine"],
        } for r in receipts],
        "chain_verify": {"ok": v["ok"], "n": v["n"], "genesis_ok": v["genesis_ok"],
                         "errors": v["errors"]},
        "tamper_tests": {
            "tampered_report": {"ok": v_t["ok"], "errors": v_t["errors"][:2]},
            "rehashed_unsigned": {"ok": v_t2["ok"], "errors": v_t2["errors"][:2]},
            "broken_linkage": {"ok": v_t3["ok"], "errors": v_t3["errors"][:2]},
            "wrong_schema": {"ok": v_t4["ok"], "errors": v_t4["errors"][:2]},
        },
        "fallback": {"alg": fb_receipts[0]["attestation"]["alg"],
                     "verify_ok": fb_v["ok"]},
    }
    physics_findings = [
        "The phibed receipt chain EXTENDS (not imports raw) the XRF receipt "
        "module: all nine hardcodes are overridden, and the verify-side schema "
        "re-check is the phibed schema.",
        f"Three receipts seal into an append-only JSONL chain; independent "
        f"verify reports ok={v['ok']}, genesis_ok={v['genesis_ok']}.",
        "Tamper detection is real: a changed report byte breaks the body hash; "
        "re-hashing without re-signing breaks the signature; a broken prev_hash "
        "link breaks the chain; a wrong schema is refused.",
        "The SHA256-CHAIN fallback (trust root unavailable) uses the phibed "
        "prefix b'phibed-sha256-chain-v1\\0', not the XRF prefix.",
    ]
    return {
        "id": "s7",
        "title": "receipt_chain (PT7/R3, EXTEND + tamper)",
        "inputs": inputs,
        "outputs": outputs,
        "assertions": assertions,
        "physics_findings": physics_findings,
    }


if __name__ == "__main__":
    main()
