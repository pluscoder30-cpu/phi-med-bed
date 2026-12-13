# phibed/regen/tests/test_compliance.py
# -*- coding: utf-8 -*-
"""THE COMPLIANCE LOCKS — the medical-standard batteries, green.

 B-STD over every organ: dose ceiling, the φ⁻² dilution law, zero
   thermal ops, gram conservation, alphabet purity.
 A-STD over every organ: the traceability matrix (RQ-1..8 all pass
   against the sealed artefacts + live predicates), the risk register
   (residual index ≤ 0.25), the pre-registered PQ (recovery ≥ C_TARGET,
   the 12/24/48 h bands, the safe-state refusals), the bounded-claim
   labelling.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from phibed.regen import compliance as C
from phibed.regen import organs as O

RESULTS = Path(__file__).resolve().parents[1] / "results"


@pytest.mark.parametrize("spec", O.CATALOG, ids=lambda s: s["key"])
def test_basic_battery(spec):
    b = C.run_basic_battery(spec)
    assert b["all_pass"] is True, [c for c in b["checks"]
                                   if not c["pass"]]


@pytest.mark.parametrize("spec", O.CATALOG, ids=lambda s: s["key"])
def test_advanced_battery(spec):
    fid = None
    fp = RESULTS / "FIDELITY_RESULTS.json"
    if fp.is_file():
        fid = json.loads(fp.read_text(encoding="utf-8"))
        fid = {"sustained": fid.get("heart", {}).get("sustained", []),
               "heritability": fid.get("heart", {}).get(
                   "heritability", {})}
    a = C.run_advanced_battery(spec, fid=fid)
    bad = [c for c in a["traceability"] + a["pq"] + a["labelling"]
           if not c["pass"]] + [r for r in a["risks"] if not r["pass"]]
    assert not bad, bad


def test_master_verdict_and_risk_ceiling():
    fid = None
    fp = RESULTS / "FIDELITY_RESULTS.json"
    if fp.is_file():
        fid = json.loads(fp.read_text(encoding="utf-8"))
        fid = {"sustained": fid.get("heart", {}).get("sustained", []),
               "heritability": fid.get("heart", {}).get(
                   "heritability", {})}
    blk = C.run_full_compliance(fid=fid)
    assert blk["verdict"] == "PASS"
    assert blk["risk_top"] <= C.RISK_ACCEPT_INDEX


def test_traceability_covers_every_requirement():
    rows = C._traceability()
    assert len(rows) == 8
    assert all(r["pass"] for r in rows), rows
