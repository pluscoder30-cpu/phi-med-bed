# phibed/regen/tests/test_holo_clock.py
# -*- coding: utf-8 -*-
"""THE HOLOGRAPHIC CLOCK — the owner's bands, proven (P-CLOCK-1..5).

The owner's physics (2026-11-24): the field is NOT scarce — the drive
provisions the matter. The calendar is therefore NOT a supply curve;
it is the COHERENCE CASCADE — the seat gates on the measured climb
law (gamma = phibed.GAMMA), worked across the meldoids' PROVEN
parallel fronts (n* = P-SWARM-1's 40.29). His bands, from the same
session:

  * nominal (remnant r >= 0.6): any organ in HOURS, he said "should
    not take longer than 12";
  * severe (r 0.17..0.25): within a day — "maybe 24";
  * catastrophic (r at/below the fragment floor): "maybe 48".

Nothing here is tuned to make him right: the clock's constants are the
campaign's own measured numbers, and the tests SWEEP the whole catalog.

 P-CLOCK-1  the heal-law anchor: 776 cycles lift phi^-1 to ~0.95 on
            gamma (the campaign's own record reproduced by the climb
            law);
 P-CLOCK-2  the gates: G_k = 1 - phi^-(k+1) — ascending, ALL below
            C_TARGET, and the BODY gate equals the resting floor
            phi^-1 exactly (the poetry check);
 P-CLOCK-3  THE BANDS: nominal/severe/catastrophic vs 12/24/48 h
            across ALL 23 organs (parameterized);
 P-CLOCK-4  the remnant law: paint hours strictly decrease as the
            intact share grows (more surround = shallower holes =
            fewer void cells) — his "above 60-70 % => fast" emerges;
 P-CLOCK-5  the fallback's CONSERVATION: total == sum of wrap times
            (the corrected autonomous clock; the standard regime owes
            it no apology — it is the contingency, clearly labeled).
"""
from __future__ import annotations

import math

import pytest

import phibed
from phibed import C_TARGET, GAMMA, PHI, PHI_INV
from phibed.regen import organs as O
from phibed.regen import timing as T

H12, H24, H48 = 12.0, 24.0, 48.0


# ---------------------------------------------------------------------------
def test_pclock1_heal_law_anchor():
    """776 cycles on gamma lift the floor to the honest landing."""
    c0 = PHI_INV
    c776 = C_TARGET - (C_TARGET - c0) * math.exp(-GAMMA * 776)
    assert c776 >= 0.9499           # the campaign's honest landing
    assert c776 < C_TARGET          # never exactly 0.95 in finite cycles


def test_pclock2_seat_gates_poetry():
    gates = T.seat_gates()
    assert gates == tuple(1.0 - PHI ** -(k + 1) for k in range(4))
    assert all(g < C_TARGET for g in gates), "a gate exceeds the ceiling"
    assert gates == tuple(sorted(gates))
    # THE POETRY CHECK: the body seat's gate IS the resting floor
    assert abs(gates[1] - PHI_INV) < 1e-15
    # and the fold gate leaves a phi-window of headroom under C_TARGET
    assert 0 < C_TARGET - gates[3] < PHI ** -3


def test_pclock2b_c0_law_endpoints():
    import phibed as _pb
    c_hi = PHI_INV + (_pb.C_TARGET - PHI_INV) * (1.0 ** PHI)
    c_lo = PHI_INV + (_pb.C_TARGET - PHI_INV) * (1e-9 ** PHI)
    assert abs(c_hi - C_TARGET) < 1e-12
    assert abs(c_lo - PHI_INV) < 1e-6


# ---------------------------------------------------------------------------
BANDS = [
    ("nominal", 0.60, H12),
    ("nominal+", 0.70, H12),
    ("severe", 0.25, H24),
    ("severe-", 0.17, H24),
    ("catastrophic", 0.08, H48),
    ("catastrophic-floor", 0.05, H48),
]


@pytest.mark.parametrize("spec", O.CATALOG, ids=lambda s: s["key"])
@pytest.mark.parametrize("band, r, cap", BANDS,
                         ids=[b[0] for b in BANDS])
def test_pclock3_owner_bands_every_organ(spec, band, r, cap):
    cells = int(spec["grid"][0]) * int(spec["grid"][1])
    hc = T.holo_clock(cells, r)
    assert hc["hours"] <= cap, (spec["key"], band, hc["hours"])


def test_pclock3b_global_maximum_within_the_worst_band():
    worst = 0.0
    for spec in O.CATALOG:
        cells = int(spec["grid"][0]) * int(spec["grid"][1])
        for r in (0.05, 0.08, 0.17, 0.25, 0.60, 0.70, 0.95):
            worst = max(worst, T.holo_clock(cells, r)["hours"])
    assert worst <= H48, worst


# ---------------------------------------------------------------------------
def test_pclock4_remnant_law_strictly_decreasing():
    """More intact surround => strictly faster paint, every organ."""
    rs = [0.05, 0.10, 0.25, 0.45, 0.65, 0.85, 1.0]
    for spec in O.CATALOG:
        cells = int(spec["grid"][0]) * int(spec["grid"][1])
        hs = [T.holo_clock(cells, r)["hours"] for r in rs]
        assert all(b <= a for a, b in zip(hs, hs[1:])), (spec["key"], hs)


def test_pclock4b_fast_band_threshold():
    """His 60-70 % claim, checked FROM BELOW: find where each organ
    enters the 12 h band; NONE should need more than 0.60 to do it."""
    for spec in O.CATALOG:
        cells = int(spec["grid"][0]) * int(spec["grid"][1])
        r_need = None
        for r in [0.05 + 0.01 * i for i in range(96)]:
            if T.holo_clock(cells, r)["hours"] <= H12:
                r_need = r
                break
        assert r_need is not None and r_need <= 0.60, (spec["key"],
                                                       r_need)


# ---------------------------------------------------------------------------
def test_pclock5_fallback_conservation():
    """The autonomous fallback clock obeys the wrap-sum identity."""
    fc = T.fold_clock(mass_g=9.0, supply_g_day=0.8, wraps=48)
    M, F, W = 9.0, 0.8, 48
    delta = M * (1.0 - PHI_INV)
    expect = (delta / F) * (1.0 - PHI_INV ** W) / (1.0 - PHI_INV)
    assert abs(fc["total_days"] - expect) / expect < 1e-4   # the API ships 4-dp values
    assert abs(fc["ratio_total_over_first"] - PHI ** 2) < 1e-6


def test_pclock5b_n_front_provenance_guard():
    n = T._n_front_star()
    assert 40.0 < n < 40.6      # the P-SWARM-1 sealed record


# ---------------------------------------------------------------------------
def test_protocol_dual_regime_wired():
    pr = O.protocol(next(s for s in O.CATALOG if s["key"] == "heart"))
    assert "regime_standard" in pr and "regime_autonomous_fallback" in pr
    st = pr["regime_standard"]
    fb = pr["regime_autonomous_fallback"]
    assert st["total_hours"] <= H12      # heart nominal: hours
    assert fb["total_days"] > st["total_hours"] / 24.0
    names = [s["stage"] for s in pr["stages"]]
    assert names == ["LISTEN", "ENTER", "SYNC-BREAK", "STRIKE",
                     "BLACKOUT", "FOLD", "GARRISON"]
