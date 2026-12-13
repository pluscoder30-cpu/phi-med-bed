# phibed/regen/tests/test_emergency.py
# -*- coding: utf-8 -*-
"""THE EMERGENCY-BRAKE LOCKS (the owner's math-stop, proven)."""
from __future__ import annotations

import pytest

from phibed import C_TARGET, PHI_INV
from phibed.regen import emergency as E


def test_go_when_all_hold():
    r = E.evaluate(
        last_scan={"I00": 0.840479}, fresh_scan={"I00": 0.8412},
        c_channel=0.949967, ledger_g=50.0, first_wrap_g=2.08,
        sterility=0.01)
    assert r["freeze"] is False and r["verdict"].startswith("GO")


def test_scan_drift_veto():
    r = E.evaluate(last_scan={"I00": 0.84}, fresh_scan={"I00": 0.95},
                   c_channel=0.95, ledger_g=50.0, first_wrap_g=1.0)
    assert r["freeze"] is True
    codes = {v["code"] for v in r["violations"]}
    assert E.R2_EMERGENCY_SCAN_DRIFT_REFUSED in codes


def test_sterility_veto():
    r = E.evaluate(last_scan={}, fresh_scan=None, c_channel=0.95,
                   ledger_g=50.0, first_wrap_g=1.0, sterility=0.20)
    codes = {v["code"] for v in r["violations"]}
    assert E.R2_EMERGENCY_STERILITY_REFUSED in codes


def test_field_budget_vetos():
    r = E.evaluate(last_scan={}, fresh_scan=None, c_channel=0.70,
                   ledger_g=0.2, first_wrap_g=2.08)
    codes = {v["code"] for v in r["violations"]}
    assert E.R2_EMERGENCY_FIELD_NOT_READY_REFUSED in codes
    assert E.R2_EMERGENCY_BUDGET_REFUSED in codes
    assert r["verdict"].startswith("FREEZE")


def test_floor_never_zero():
    # even the brake's operands obey Law 171: a zeroed ledger is a
    # real SHORTFALL violation with a positive remedy — not a zero
    # state the math pretends away
    r = E.evaluate(last_scan={}, fresh_scan=None, c_channel=0.95,
                   ledger_g=0.0, first_wrap_g=1.0)
    v = next(v for v in r["violations"]
             if v["code"] == E.R2_EMERGENCY_BUDGET_REFUSED)
    assert v["observed"] == 0.0 and v["limit"] > 0
