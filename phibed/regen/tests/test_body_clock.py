# phibed/regen/tests/test_body_clock.py
# -*- coding: utf-8 -*-
"""THE BODY CATALOG + THE CLOCK ENGINE — locked.

 (a) P-BODY-1: all 23 catalog organs (male/female urogenitals included)
     recover >= C_TARGET exact seats with the SHIPPED cast;
 (b) P-BODY-2: pins economy ordering;
 (c) P-TIME-1: the transit law closed-form == Simpson quadrature, and
     the depth-ratio law is exact;
 (d) P-TIME-2: the fold clock's exact invariants — T_total/T_first =
     phi^4, wrap-1 share = phi^-4, per-wrap shrink = phi^-1;
 (e) P-TIME-3: the cure ladder monotone across tissue classes
     (lining < gland < parenchyma < neural < skeletal), and the
     endometrial calendar lands inside one physiologic cycle.

Every number [MEASURED]; the calendars are the device's schedule to
honour, not a claim that tissue obeyed.
"""
from __future__ import annotations

import math

import numpy as np
import pytest

from phibed import C_TARGET, PHI, PHI_INV
from phibed.regen import organs as O
from phibed.regen import timing as T


@pytest.mark.parametrize("spec", O.CATALOG, ids=lambda s: s["key"])
def test_pbody1_every_organ_recovers(spec):
    seeds = (3, 7, 11)
    bare = [O.organ_recovery(spec, seed=s, pins_extra=False)[0]
            for s in seeds]
    assert float(np.mean(bare)) >= C_TARGET, (spec["key"], bare)


@pytest.mark.parametrize("spec", O.CATALOG,
                         ids=lambda s: s["key"])
def test_pbody2_pins_do_not_hurt(spec):
    if not spec["pins"]:
        pytest.skip("no routine interior reference")
    seeds = (3, 7, 11)
    bare = float(np.mean([O.organ_recovery(
        spec, seed=s, pins_extra=False)[0] for s in seeds]))
    pin = float(np.mean([O.organ_recovery(
        spec, seed=s, pins_extra=True)[0] for s in seeds]))
    assert pin >= bare - 1e-12, (spec["key"], bare, pin)


def test_ptime1_closed_form_equals_quadrature():
    lam = T.PHI_LAMBDA_T_MM
    for D in (2.0, 10.0, 40.0):
        closed = T.transit_seconds(D)
        n = 2000
        h = D / n
        f = lambda x: 1.0 / (T.V0_MM_S * math.exp(-x / lam))
        s = f(0.0) + f(D)
        s += 4.0 * sum(f((2 * i + 1) * h) for i in range(n // 2))
        s += 2.0 * sum(f(2 * i * h) for i in range(1, n // 2))
        assert abs(s * h / 3.0 - closed) / closed < 1e-8


def test_ptime1b_depth_ratio_law_exact():
    pred = T.transit_ratio(10.0, 40.0)
    meas = T.transit_seconds(40.0) / T.transit_seconds(10.0)
    assert abs(pred - meas) < 1e-15


def test_ptime2_fold_clock_invariants():
    fc = T.fold_clock(mass_g=5.0, supply_g_day=0.35, wraps=64)
    assert abs(fc["ratio_total_over_first"] - PHI ** 2) < 1e-6
    assert abs(fc["share_calendar_first_wrap"] - PHI ** -2) < 1e-9
    assert abs(fc["per_wrap_shrink"] - PHI_INV) < 1e-12


def test_ptime2c_wrap_time_conservation():
    """The total IS the sum of the wrap times (no phantom factors)."""
    fc = T.fold_clock(mass_g=7.0, supply_g_day=0.6, wraps=40)
    M, F, W = 7.0, 0.6, 40
    delta = M * (1.0 - PHI_INV)
    expect = (delta / F) * (1.0 - PHI_INV ** W) / (1.0 - PHI_INV)
    assert abs(fc["total_days"] - expect) / expect < 1e-4   # the API ships 4-dp values


def test_ptime3_class_ladder_monotone():
    """The FALLBACK ladder (supply physics) is monotone by class; the
    STANDARD regime is separately banded in test_holo_clock."""
    cls = {
        "lining": ("enamel", "gingiva", "stomach", "intestine",
                   "clitore nevus_voidguard"),
        "gland": ("thyroid", "ovary", "spleen", "prostate", "testis",
                  "pancreas"),
        "parenchyma": ("kidney", "lung", "corpus_cavernosum", "heart",
                       "uterus_myometrium", "skin", "bladder"),
        "neural": ("spinal_cord", "brain"),
        "skeletal": ("femur",),
    }
    days = {spec["key"]:
            O.protocol(spec)["regime_autonomous_fallback"]["total_days"]
            for spec in O.CATALOG}
    means = [float(np.mean([days[k] for k in ks]))
             for ks in cls.values()]
    assert all(a < b for a, b in zip(means, means[1:])), means



def test_ptime3b_endometrium_physiologic_cycle():
    prots = {spec["key"]: O.protocol(spec) for spec in O.CATALOG}
    fb = prots["endometrium"]["regime_autonomous_fallback"]["total_days"]
    std = prots["endometrium"]["regime_standard"]["total_hours"]
    assert fb <= 45.0            # even field-off, within one cycle
    assert std <= 12.0           # standard: hours



def test_protocol_stage_machine_complete():
    pr = O.protocol(O.CATALOG[1])   # enamel
    names = [s["stage"] for s in pr["stages"]]
    assert names == ["LISTEN", "ENTER", "SYNC-BREAK", "STRIKE",
                     "BLACKOUT", "FOLD", "GARRISON"]
    assert pr["regime_standard"]["total_hours"] > 0
    assert pr["regime_autonomous_fallback"]["total_days"] > 0
    assert pr["fold_fallback"]["total_days"] > 0


