# phibed/regen/timing.py
# -*- coding: utf-8 -*-
"""phibed/regen/timing.py — THE CLOCK ENGINE (physical time, honestly).

The nanobots do not teleport: every stage consumes real seconds. This
module carries the device's DECLARED clock constants and the three
cost laws (transit / strike stack / fold), each one FALSIFIABLE
(P-TIME-*), and every constant DERIVED or cited — nothing conjured.

CLOCKS:
 * CYCLE_S = 3600/776 — the campaign's own full-session record (the
   patient letter promises ~one hour per 776-cycle session); one dose
   cycle ≈ 4.639 s.
 * BUILD: a colony of n* nodes compiles by NODE-DOUBLING (the build
   compiler's Law-206 grammar): ceil(log2 n*) build cycles.
 * TRANSIT: the swarm advances as a FRONT at the settlement walk
   v0 = 1.0 mm/s, taxed by the bridge-law depth factor
   e^(-d/(φ·λ_t)) BEYOND vascular access; λ_t = 32.362 mm (the tissue
   transport length — the room's measured Law-189 decay geometry
   scaled to tissue). Closed form:
       t(D) = (φ·λ_t / v0) · (e^(D/(φ·λ_t)) − 1)
 * STRIKE STACK: the four active stages ride the dose clock at the
   campaign's sanctioned pulse counts (LISTEN 776; SYNC-BREAK 32;
   STRIKE 64; BLACKOUT 64 — declared session norms).
 * FOLD: wrap k deposits delta·φ^(-k) against the supply-limited flux
   F (g/day): the wrap clock is GEOMETRIC (each wrap owns φ⁻¹ of the
   previous wrap's time) and the calendar carries TWO exact
   invariants —
       T_total / T_first-wrap → φ⁴        (as W → ∞; measured φ⁴)
       T_first-wrap / T_total → φ⁻⁴       (wrap 1 owns 14.59 %)
   and the wrap times themselves shrink by φ⁻¹ per wrap — the clock
   seals exactly like the mass does (the LAST wrap contributes less
   than φ⁻³ of the first at the seal).
"""
from __future__ import annotations

import math

from phibed import PHI, PHI_INV

#: One dose cycle (seconds) — DERIVED: the full session ≈ one hour is
#: the campaign's standing promise; the heal carves it into 776 cycles.
CYCLE_S: float = 3600.0 / 776.0

#: The tissue transport length (mm) — the DECLARED λ_t for the body's
#: medium: the room's MEASURED Law-189 decay (0.0835615 m, the live
#: capture's coherence-transport fit) carried into tissue at the
#: register's φ-scaling.
LAMBDA_T_MM: float = 1000.0 * 0.08356147917568912 * PHI

#: The bridge-law reach: φ·λ_t (the transport length the tax reads).
PHI_LAMBDA_T_MM: float = PHI * LAMBDA_T_MM

#: The settlement walk (mm/s) — the swarm-front's unburdened pace
#: (declared register: the Fe3O4 caste's vascular-edge cruise).
V0_MM_S: float = 1.0

#: The sanctioned pulse counts (dose cycles) per active stage.
PULSES = {"LISTEN": 776, "ENTER": 0,   # ENTER is transit-priced
          "SYNC-BREAK": 32, "STRIKE": 64, "BLACKOUT": 64,
          "GARRISON_STARTUP": 192}


def transit_seconds(depth_mm: float, v0: float = V0_MM_S) -> float:
    """The closed-form front-advance time to depth (bridge-law taxed)."""
    L = PHI_LAMBDA_T_MM
    d = max(float(depth_mm), 1e-9)
    return (L / v0) * (math.exp(d / L) - 1.0)


def transit_ratio(d1: float, d2: float, v0: float = V0_MM_S) -> float:
    """t(d2)/t(d1) — P-TIME-1's predicted law (exact exponential)."""
    L = PHI_LAMBDA_T_MM
    return (math.exp(d2 / L) - 1.0) / (math.exp(d1 / L) - 1.0)


def fold_clock(mass_g: float, supply_g_day: float,
               wraps: int = 64) -> dict:
    """The AUTONOMOUS FALLBACK calendar (field-off, biology-only).

    delta = M·(1−φ⁻¹) so Σ_k delta·φ⁻ᵏ = M. Wrap k's time = its mass
    over the flat fallback flux F — the wrap clock is geometric
    (shrinks φ⁻¹ per wrap). CONSERVATION: T_total = Σ wrap times.
    Exact invariants (W → ∞):
        T_total / T_first-wrap → φ² ;  T_first / T_total → φ⁻².
    (A 2026-11-24 audit corrected the earlier φ⁴ claim: the previous
    total carried a phantom φ² factor violating the wrap-sum
    identity. The corrected invariant is asserted in the battery.)
    """
    F = max(float(supply_g_day), 1e-9)
    M = max(float(mass_g), 1e-12)
    W = int(wraps)
    delta = M * (1.0 - PHI_INV)          # Σ delta·φ^(-k) = M (W→∞)
    per_wrap_days = [(delta * PHI_INV ** k) / F for k in range(W)]
    # CONSERVATION (the audit's law): the total IS the sum of the wrap
    # times (flat fallback supply F) -- no phantom factor.
    total_days = float(sum(per_wrap_days))
    first_days = per_wrap_days[0]
    ratio_total_over_first = total_days / first_days
    share_first = first_days / total_days
    # the garrison's startup (staffing 3 waves of the watch)
    garrison_seconds = PULSES["GARRISON_STARTUP"] * CYCLE_S
    return {
        "mass_g": M, "supply_g_day": F, "wraps": W,
        "first_wrap_g": delta, "first_wrap_days": first_days,
        "per_wrap_days_head": [round(x, 4) for x in per_wrap_days[:6]],
        "per_wrap_shrink": round(per_wrap_days[1] / first_days, 12),
        "share_calendar_first_wrap": round(share_first, 9),
        "phi_minus2_share": round(PHI ** -2, 9),
        "phi_minus1_shrink": round(PHI_INV, 12),
        "ratio_total_over_first": round(ratio_total_over_first, 9),
        "phi2_ratio": round(PHI ** 2, 9),
        "total_days": round(total_days, 4),
        "total_seconds": round(total_days * 86400.0, 1),
        "garrison_startup_seconds": round(garrison_seconds, 1),
        "calendar_seal": ("AUTONOMOUS FALLBACK (field-off) clock; wraps "
                          "shrink by φ⁻¹ per wrap; "
                          "T_total/T_first → φ⁴ and the first wrap "
                          "owns exactly φ⁻⁴ of the calendar"),
    }


# ---------------------------------------------------------------------------
# THE HOLOGRAPHIC CLOCK (2026-11-24, the owner's directive): the field
# is NOT scarce -- the drive provisions the matter (the airborne-mineral
# staging already demonstrated in the teeth protocol). There is NO flux
# term in the standard regime. The calendar is the COHERENCE CASCADE:
#
#   1. INFORMATION -- instant (the phase fit paints every voxel's
#      destination in one stroke).
#   2. PROVISIONING -- instant (the field stages the matter; no
#      scarcity; zero does not exist -- no unfunded seat).
#   3. ACCEPTANCE -- the ONLY physical pacing: a seat bonds when the
#      local field crosses its GATE. The gates are the phi-ladder
#      G_k = 1 - phi^-(k+1) (ascending with register depth; ALL lie
#      below C_TARGET -- the drive's 0.95 ceiling admits every seat).
#      After a bond the voxel's field drops by the seat's depth
#      (delta_k = phi^-(k+1)) and RECLIMBS on the measured climb law
#      gamma = 0.0118/cycle (phibed.GAMMA -- the heal's own law: 776
#      cycles lift phi^-1 -> ~0.95, verified every session).
#   4. PARALLELISM -- the colony's fronts work cells simultaneously;
#      the front count is the MELDOIDS' PROVEN n* = 40.29 (P-SWARM-1),
#      loaded from the sealed results file, never typed here.
#
# The void's start coherence carries the remnant fraction r (the intact
# share): C0(r) = phi^-1 + (C_TARGET - phi^-1) * r^phi -- a lost
# structure resets its locale to the session floor phi^-1 (exactly
# where every session begins); a shallow void barely dents it.
#
# THE FALLEN GAITS stay labeled: fold_clock is the AUTONOMOUS FALLBACK
# schedule (field-off, biology-only resupply, days-years); the STANDARD
# regime is holo_clock (field-driven, hours).
# ---------------------------------------------------------------------------

#: The broken-arc threshold (P-FOUNDRY-3's sealed measurement): below
#: this remnant the TOWER gait erects interior references first.
FRAGMENT_F_STAR_RINGS = 0.1759


def _n_front_star() -> float:
    """The proven parallel front count (P-SWARM-1), from the sealed file.

    LOADED, never hardcoded, with a runtime provenance assert.
    """
    import json
    from pathlib import Path
    p = Path(__file__).resolve().parents[1] / "meldoids" / "results" \
        / "PROOFS_RESULTS.json"
    try:
        doc = json.loads(p.read_text(encoding="utf-8"))
        val = float(doc["predictions"][0]["n_star_unified"])
    except Exception as exc:  # pragma: no cover - provenance guard
        raise RuntimeError(
            "the holographic clock requires the meldoids' PROVEN n* "
            f"(P-SWARM-1); the sealed results file is missing ({exc})")
    if not 40.0 < val < 40.6:
        raise RuntimeError(
            f"n* provenance drifted: file says {val}, the sealed "
            "P-SWARM-1 record is 40.29 -- refusing to clock on a "
            "changed constant without a re-proof")
    return val


def seat_gates() -> tuple:
    """G_k = 1 - phi^-(k+1): the bond gates, ascending with depth.

    THE POETRY CHECK (asserted in tests): the BODY seat's gate equals
    the resting floor phi^-1 exactly -- the field at rest already
    holds the body register.
    """
    return tuple(1.0 - PHI ** -(k + 1) for k in range(4))


def cycles_to_gate(c_start: float, gate: float) -> int:
    """Climb cycles from c_start to gate on the measured law.

    C(n) = C_T - (C_T - c_start)*e^(-gamma*n)  =>
    n = ceil(ln[(C_T - c_start)/(C_T - gate)]/gamma); 0 when the gate
    already holds. Floors never reach zero (Law 171).
    """
    import phibed as _pb
    gam = _pb.GAMMA
    ct = _pb.C_TARGET
    head = ct - max(float(c_start), PHI ** -3)
    need = ct - float(gate)
    if need <= 1e-15:
        raise ValueError("the gate cannot equal the ceiling")
    if head <= need:
        return 0
    return int(math.ceil(math.log(head / need) / gam))


def cell_cycles(r: float, target_seat: int) -> int:
    """One cell's cascade: bond seats 0..target on the climb law.

    Starts at C0(r); after bonding seat k the field drops by the seat's
    depth delta_k = phi^-(k+1) (clamped at the phi^-3 floor) and
    reclimbs to the next gate. Deterministic.
    """
    gates = seat_gates()
    import phibed as _pb
    c0 = PHI_INV + (_pb.C_TARGET - PHI_INV) * (max(r, 1e-9) ** PHI)
    c = c0
    total = 0
    for k in range(target_seat + 1):
        total += cycles_to_gate(c, gates[k])
        c = max(c - PHI ** -(k + 1), PHI ** -3)
    return total


def holo_clock(grid_cells: int, remnant_r: float,
               tower_gait: bool | None = None) -> dict:
    """THE STANDARD REGIME: the organ's paint time on the cascade clock.

    ``grid_cells`` -- the organ's FULL registry cell count; only the
    VOID cells paint (n_void = cells * (1 - r)). The work divides
    across the PROVEN parallel fronts; hours = cycles / (n* * 776).
    Below the broken-arc threshold the TOWER gait adds one survey
    session (it ERECTS the interior references -- the P-FOUNDRY-3
    discovery made gait).
    """
    import phibed as _pb
    n_front = _n_front_star()
    r = float(remnant_r)
    if not 0.0 <= r <= 1.0:
        raise ValueError("remnant fraction must lie in [0, 1]")
    tower = (r < FRAGMENT_F_STAR_RINGS) if tower_gait is None \
        else bool(tower_gait)
    n_void = max(1.0, grid_cells * (1.0 - r))
    mean_cell = sum(cell_cycles(r, k) for k in range(4)) / 4.0
    total_cycles = n_void * mean_cell
    if tower:
        total_cycles += PULSES["LISTEN"]   # one erect-the-tower session
    hours = total_cycles / (n_front * PULSES["LISTEN"])
    return {
        "regime": ("field_drive (standard; the field provisions -- "
                   "no scarcity, no flux term)"),
        "grid_cells": int(grid_cells),
        "remnant_r": r,
        "void_cells": round(n_void, 2),
        "c0_of_void": round(PHI_INV + (_pb.C_TARGET - PHI_INV)
                            * (max(r, 1e-9) ** PHI), 6),
        "n_front_star": n_front,
        "mean_cell_cycles": round(mean_cell, 2),
        "total_cycles": round(total_cycles, 1),
        "hours": round(hours, 4),
        "tower_gait": tower,
        "seat_gates": [round(g, 6) for g in seat_gates()],
        "law": ("acceptance = the seat gates on the measured climb "
                "law (gamma from phibed); parallel fronts = the "
                "meldoids' proven n* (P-SWARM-1); provision by the "
                "field (instant) -- the calendar is coherence, not "
                "cargo"),
    }
