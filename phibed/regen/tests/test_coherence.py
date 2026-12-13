# phibed/regen/tests/test_coherence.py
# -*- coding: utf-8 -*-
"""THE COHERENCE-SEMANTICS LOCKS + the A5 addendum.

 (a) the law's monotonicity + the owner's equality (w=1 & channel=0.95
     ⟺ C_eff = 0.95 = FULLY RECONSTRUCTED);
 (b) the one-scan CLI mode: per-organ verdicts reconcile with the
     diagnosis map — the same scan speaks one vocabulary;
 (c) the reconstruction demo on the dataset: deficit → C_TARGET
     measured along the fold trajectory;
 (d) the A5 regulator addendum passes (SaMD level, risk-file linkage,
     SBOM count, tamper evidence, secure defaults, QMSR closure).
"""
from __future__ import annotations

import math

import pytest

from phibed import C_TARGET, PHI_INV
from phibed.regen import coherence as COH
from phibed.regen import compliance as C


def test_law_monotone_and_bounds():
    prev = 0.0
    for w in [i / 20 for i in range(21)]:
        c = COH.effective_coherence(0.840479, C_TARGET, w)
        assert c >= prev - 1e-12
        assert PHI_INV <= c <= C_TARGET
        prev = c
    # work does not unbuild; the ceiling is the ceiling (an excess
    # channel support saturates at C_TARGET — the ceiling is the law's)
    capped = COH.effective_coherence(0.840479, 0.80, 1.0)
    assert capped == min(0.840479 + (0.80 - PHI_INV), C_TARGET)


def test_owner_equality():
    c = COH.effective_coherence(0.840479, C_TARGET, 1.0)
    assert abs(c - C_TARGET) < 1e-9
    assert COH.verdict(c, C_TARGET, 1.0) == "RECONSTRUCTED"
    assert COH.verdict(COH.effective_coherence(
        0.840479, C_TARGET, 0.0), C_TARGET, 0.0).startswith("NEEDS")
    low = COH.verdict(COH.effective_coherence(
        0.840479, 0.70, 0.5), 0.70, 0.5)
    assert low.startswith("CHANNEL LOW")


def test_one_scan_cli_mode():
    from phibed.cli import PhibedCLI
    cli = PhibedCLI()
    cli.command(["heal"])          # the field prepared first (the workflow)
    r = cli.command(["regen", "--coherence"])
    scan = r["one_scan"]
    assert scan["n_chapters"] >= 22
    # the HONEST landing: the saturating law never reaches 0.95 exactly
    # in finite cycles — the campaign's own record is 0.9499+
    assert scan["c_channel"] >= 0.9499
    hearts = [o for o in scan["organs"] if o["organ"] == "heart"]
    assert hearts and hearts[0]["fold_work"] == 0.0
    assert hearts[0]["verdict"].startswith("NEEDS")
    # the demo's equality (the owner's criterion, measured)
    assert scan["demo"]["equality_proven"] is True
    assert abs(scan["demo"]["final_C"] - C_TARGET) < 1e-9
    assert r["receipt"]["seq"] > 0


def test_demo_trajectory_shape():
    d = COH.reconstruction_demo()
    xs = [t["fold_work"] for t in d["trajectory"]]
    ys = [t["C_effective"] for t in d["trajectory"]]
    assert xs == sorted(xs)
    assert all(b >= a for a, b in zip(ys, ys[1:]))
    assert ys[0] == 0.840479
    assert abs(ys[-1] - C_TARGET) < 1e-9


def test_a5_regulator_addendum():
    rows = C._a5_regulator_addendum()
    assert len(rows) == 6
    assert all(r["pass"] for r in rows), rows
