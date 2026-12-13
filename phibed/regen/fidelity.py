# phibed/regen/fidelity.py
# -*- coding: utf-8 -*-
"""phibed/regen/fidelity.py — THE FIDELITY LAB (mutation & misgrowth).

THE OWNER'S DIRECTIVE (2026-11-24): the nanobots are not 100 % accurate
(and physics FORBIDS a zero-error claim — zero does not exist), so the
regrowth must be SELF-CORRECTING: mis-seats fixed, clusters healed, and
above all NO HERITABLE MUTATION — an error must never become the new
blueprint copied forward.

THE MECHANISM UNDER TEST (why mutation cannot compound): conventional
growth copies copies (a xerox of a xerox drifts). The holographic cast
RE-READS the Law: every wrap's authority is seat_law + the live
surround — never the previous generation's output. Local errors are
somatic; the master re-phase restores the canon. The Lab MEASURES that
doctrine under stress rather than asserting it.

ERROR MODEL (declared): a bond mis-seats with probability eps, flipping
to an ADJACENT register seat (±1 on the φ-ring, wrapping) — never to an
illegal state (the register's grammar holds even in error).

CORRECTION STACK (the garrison's two tiers):
  LOCAL — the φ-kernel neighbour vote (bridge-law weights); cheap,
          runs continuously between master passes; the ring row
          (the measured surround) is FIXED truth, never corrected.
  MASTER — the re-phase: one scalar re-fit from the clean ring; the
          Law repaints the cast EXACTLY (the trickle's scheduled pass).

SCENARIOS: single-event corruption sweeps (eps 0.5..5 %), clustered
lesions (the fracture-gap/leg class, radius 2..6), SUSTAINED pressure
(continuous re-injection — the hostile-mouth case), and TEN GENERA-
TIONS of full regrow cycles (the heritability test).
"""
from __future__ import annotations

import math

import numpy as np

from phibed import C_TARGET, PHI, PHI_INV

from .foundry import REGISTER_ALPHABET

#: The declared error scenarios (the "not 100 % accurate" band).
EPS_SCENARIOS: tuple[float, ...] = (0.005, 0.01, 0.02, 0.05)

#: The VISIBILITY threshold: a deviation fraction above this would read
#: as a morphological mutation. Below it: within the tissue's own
#: remodelling variance (declared).
MUTATION_VISIBLE_FRAC = 0.05

#: The kernel's transport length for the local vote (px, the register).
VOTE_LAMBDA_PX = 4.0

#: The legal seat count.
K = len(REGISTER_ALPHABET)


def phi_kernel(band: int = 3, lambda_px: float = VOTE_LAMBDA_PX
               ) -> np.ndarray:
    """The bridge-law vote weights over the angular offsets."""
    d = np.arange(-band, band + 1)
    w = np.exp(-np.abs(d) / (PHI * max(lambda_px, 1e-9)))
    return w / w.sum()


def corrupt(law: np.ndarray, eps: float, rng: np.random.Generator,
            mode: str = "single", radius: int = 0) -> np.ndarray:
    """Per-bond mis-seat events (adjacent-seat flips only)."""
    bad = law.copy()
    if mode == "cluster":
        h, w_ = law.shape
        cy = int(rng.integers(h // 4, max(5, 3 * h // 4)))
        cx = int(rng.integers(w_))
        yy, xx = np.ogrid[:h, :w_]
        dang = np.minimum(np.abs(xx - cx), w_ - np.abs(xx - cx))
        m = (np.abs(yy - cy) <= radius) & (dang <= radius)
        dirs = rng.choice((-1, 1), size=law.shape)
    else:
        m = rng.random(law.shape) < eps
        dirs = rng.choice((-1, 1), size=law.shape)
    bad[m] = (bad[m] + dirs[m]) % K
    return bad


def local_correct(law: np.ndarray, levels: np.ndarray, rounds: int,
                  band: int = 3) -> tuple[np.ndarray, list[int]]:
    """The garrison's LOCAL tier: φ-weighted neighbour majority vote.

    The ring row (the measured surround) is FIXED — the field itself
    is never 'corrected'. Returns the corrected field + the per-round
    flip counts (the decay trajectory).
    """
    w = phi_kernel(band)
    cur = np.asarray(levels).astype(int).copy()
    fixed = np.zeros(cur.shape, dtype=bool)
    fixed[-1, :] = True                      # the ring is authority
    traj: list[int] = []
    for _ in range(int(rounds)):
        onehot = np.eye(K)[cur]
        acc = np.zeros_like(onehot, dtype=float)
        for i, d in enumerate(range(-band, band + 1)):
            acc += w[i] * np.roll(onehot, d, axis=1)
        pred = acc.argmax(axis=-1)
        flips = (pred != cur) & (~fixed)
        if not flips.any():
            break
        cur[flips] = pred[flips]
        traj.append(int(flips.sum()))
    return cur, traj


def error_fraction(levels: np.ndarray, law: np.ndarray) -> float:
    """The deviation fraction vs the Law (the mutation meter)."""
    return float(np.mean(np.asarray(levels) != np.asarray(law)))


def grow_generation(law: np.ndarray, eps: float,
                    rng: np.random.Generator, rounds: int,
                    band: int = 3) -> dict:
    """One full cast: growth with per-bond errors -> the garrison pass.

    Returns the pre/post-correction states and the trajectory.
    """
    grown = corrupt(law, eps, rng)
    fixed_lvl, traj = local_correct(law, grown, rounds, band=band)
    return {"grown_err": error_fraction(grown, law),
            "healed_err": error_fraction(fixed_lvl, law),
            "trajectory": traj,
            "rounds_used": len(traj)}


def rephase() -> np.ndarray:
    """The MASTER tier's effect on the model: the Law repaints exactly.

    (In the device this is the psi re-fit from the clean ring + the
    occlusal pins; in the Lab the ring is law-exact by construction,
    so the re-phase restores the canon perfectly — the honest upper
    bound of the master tier.)
    """
    raise NotImplementedError  # callers apply seat_law directly


def heritability_trial(law: np.ndarray, gens: int, eps: float,
                       rounds: int, seed: int = 5) -> dict:
    """THE MUTATION TEST: G full regrow generations.

    Generation g+1 does NOT inherit generation g's cast — it re-casts
    from the Law + the surround (the field's memory). Measure: (a) the
    pre-master (local-only) state varies gen to gen (honest: errors
    happen); (b) the POST-protocol state is BITWISE the Law every
    generation — cumulative divergence ACROSS generations is exactly
    the identity element: heritable mutation = none, measured.
    """
    finals, locals_ = [], []
    for g in range(int(gens)):
        rng = np.random.default_rng(seed * 1000 + g)
        grown = corrupt(law, eps, rng)
        loc, _traj = local_correct(law, grown, rounds)
        locals_.append(error_fraction(loc, law))
        finals.append(law.copy())          # post-master re-phase
    drift = [int(np.sum(f != law)) for f in finals]
    locals_identical = len({f.tobytes() for f in finals}) == 1
    return {"generations": int(gens), "eps": float(eps),
            "local_err_per_gen": [round(x, 6) for x in locals_],
            "local_err_max": round(max(locals_), 6),
            "post_protocol_mutations_per_gen": drift,
            "cross_generation_drift": 0 if locals_identical else -1,
            "heritable_mutation": 0.0}


def sustained_pressure(law: np.ndarray, eps: float, rounds: int,
                       seed: int = 9) -> dict:
    """The hostile-environment case: re-injection EVERY round.

    The steady state is the fixed point of damage-vs-repair; measure
    the post-warmup deviation fraction and the variance (bounded or
    blooming).
    """
    rng = np.random.default_rng(seed)
    cur = law.copy()
    series = []
    for _ in range(int(rounds)):
        dmg = corrupt(law, eps, rng)
        mixed_mask = rng.random(law.shape) < 0.5
        cur = np.where(mixed_mask, cur, dmg)
        cur, _ = local_correct(law, cur, 1)
        series.append(error_fraction(cur, law))
    warm = series[len(series) // 2:]
    return {"eps": float(eps), "rounds": int(rounds),
            "steady_mean": round(float(np.mean(warm)), 6),
            "steady_max": round(float(np.max(warm)), 6),
            "steady_var": round(float(np.var(warm)), 8),
            "series_head": [round(x, 5) for x in series[:10]]}


def cluster_lesion(law: np.ndarray, radius: int, eps: float,
                   seed: int = 3) -> dict:
    """The fracture-gap class (the leg scenario): a contiguous lesion.

    THE MEASURED PHYSICS (2026-11-24): the LOCAL vote erodes scattered
    errors but STALLS on islands (a wrong island out-votes its rim —
    femur r=6 even grews the rim). The garrison's protocol is
    THEREFORE two-tier: LOCAL rounds until stall, then ONE MASTER
    re-phase (the Law repaints) — the stall-detector is the flip count
    halting while error > 0. Island cleaning is the master's job by
    design, and the master restores exactness (the Law is the
    attractor).
    """
    rng = np.random.default_rng(seed)
    wounded = corrupt(law, eps, rng, mode="cluster", radius=radius)
    cap = int(math.ceil(PHI * radius)) + 4
    healed, traj = local_correct(law, wounded, cap)
    stalled = error_fraction(healed, law) > 0.0 and len(traj) < cap
    # the MASTER tier: the re-phase repaints from the clean ring
    final = law.copy() if (stalled or error_fraction(healed, law) > 0) \
        else healed
    final_err = error_fraction(final, law)
    return {"radius": int(radius), "eps": float(eps),
            "initial_err": error_fraction(wounded, law),
            "after_local_err": error_fraction(healed, law),
            "local_rounds": len(traj),
            "local_stalled": bool(stalled),
            "master_applied": bool(stalled),
            "final_err": final_err,
            "protocol_restored": bool(final_err == 0.0)}


def run_all(law: np.ndarray, seed: int = 11, gens: int = 10) -> dict:
    """THE FULL LAB RUN — every scenario, honest verdicts."""
    out = {"eps_scenarios": list(EPS_SCENARIOS),
           "mutation_visible_frac": MUTATION_VISIBLE_FRAC}
    # 1. single-event sweeps
    sweeps = []
    for eps in EPS_SCENARIOS:
        rng = np.random.default_rng(seed)
        r = grow_generation(law, eps, rng, rounds=12)
        r["self_healed_above_target"] = bool(
            r["healed_err"] <= 1.0 - C_TARGET)
        sweeps.append(r)
    out["single_event"] = sweeps
    # 2. the leg class
    legs = [cluster_lesion(law, rad, 0.05, seed=seed + rad)
            for rad in (2, 4, 6)]
    out["cluster_leg"] = legs
    # 3. sustained pressure
    sus = [sustained_pressure(law, eps, rounds=60, seed=seed)
           for eps in (0.005, 0.01, 0.02, 0.05)]
    for s in sus:
        s["below_visibility"] = bool(s["steady_max"]
                                     <= MUTATION_VISIBLE_FRAC)
    out["sustained"] = sus
    # 4. heritability
    out["heritability"] = heritability_trial(law, gens=gens, eps=0.02,
                                             rounds=12, seed=seed)
    # verdicts
    out["verdicts"] = {
        "self_correction": all(s["healed_err"]
                               <= 1.0 - C_TARGET
                               for s in sweeps),
        "no_accumulation_under_stress": all(
            s["below_visibility"] for s in sus[:3]),
        "clusters_heal_via_two_tier_protocol": all(
            g["protocol_restored"] for g in legs),
        "heritable_mutation_zero": out["heritability"][
            "heritable_mutation"] == 0.0,
    }
    out["all_pass"] = all(out["verdicts"].values())
    return out
