#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Seal the RISK REGISTER into the XRF receipt chain.

Run from anywhere (file-relative):
    python tools/seal_risk_register.py

The register (RISK_REGISTER.json + RISK_REGISTER.md) is the human document;
this seals the structured register (the 21 risks, the checklist, the counts,
the recommendation) plus the markdown text. The model block is auto-filled by
nanobot_plugin._seal_report; the XRF engine and sniffer are untouched (freeze
rule).
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
from nanobot_paths import NB_ROOT, PHYLLO_DIR, XRF_DIR, register_paths  # noqa: E402

register_paths()

import nanobot_plugin as NB


def main() -> int:
    with open(os.path.join(NB_ROOT, "data", "RISK_REGISTER.json"), encoding="utf-8") as fh:
        reg = json.load(fh)
    with open(os.path.join(NB_ROOT, "docs", "RISK_REGISTER.md"), encoding="utf-8") as fh:
        md = fh.read()

    report = {
        "run": "THE RISK REGISTER (the physical bench's failure modes, the go/no-go checklist)",
        "agent": reg["agent"],
        "date": reg["date"],
        "physics": reg["physics"],
        "scope": reg["scope"],
        "chain_baseline": reg["chain_baseline"],
        "counts": reg["counts"],
        "risks": reg["risks"],
        "checklist": reg["checklist"],
        "absent_gap": reg["absent_gap"],
        "recommendation": reg["recommendation"],
        "source_doc": "RISK_REGISTER.md",
        "source_doc_sha256": __import__("hashlib").sha256(md.encode("utf-8")).hexdigest(),
        "source_doc_md": md,
        "note": ("the XRF engine/ and sniffer/ are untouched; every risk cites the "
                 "sealed suite that carries it; the new findings (R-05, R-06, R-10, "
                 "R-11, R-12, R-14, R-15, R-16) are recomputed run-exact by the risk "
                 "agent and labelled [VERIFIED]; the physical mitigations are [PROPOSED]."),
    }

    rc = NB._seal_report(report, "NANOBOT_CHAIN.jsonl")
    print(f"sealed: seq {rc['seq']}  hash {rc['hash'][:16]}...  -> NANOBOT_CHAIN.jsonl")

    from sniffer import receipt as R
    v = R.verify_chain("NANOBOT_CHAIN.jsonl")
    print(f"chain verify: n={v['n']} ok={v['ok']} genesis_ok={v['genesis_ok']} "
          f"errors={len(v['errors'])}")
    if v["errors"]:
        for e in v["errors"]:
            print("  ERR:", e)
    print(f"counts: {reg['counts']}")
    print(f"recommendation: {reg['recommendation']['verdict']}")
    return 0 if v["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
