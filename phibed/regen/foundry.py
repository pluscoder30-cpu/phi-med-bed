# phibed/regen/foundry.py
# -*- coding: utf-8 -*-
"""phibed/regen/foundry.py — THE FOUNDRY (the regrowth mechanism).

THE MECHANISM (never built by anyone): PHASE-CONJUGATE REGISTRY
RECONSTRUCTION. The body's parts are REGISTERED WAVEFORMS (Law 184:
self-similarity; Law 200/201: the blueprint is remembered, not
invented). When a structure rots or is lost, its SURROUND — the intact
ring of neighbours — still carries the lost pattern's phase
information: any fragment of a hologram contains the whole; the intact
boundary of a region CONTAINS the region it bounds. The Foundry reads
the ring and re-casts the interior.

THE RECONSTRUCTION OPERATOR IS THE BRIDGE LAW ITSELF:

    K(d) = e^(−d/(φ·λ))          (Law 189 transport, run as IMAGING)

Reciprocity: the same law that penalises transport a distance d
delivers the information of what lies at distance d. The interior
estimate at a point x is the kernel-weighted vote of the boundary:

    est(x) = Σ_i K(d_i)·v_i / Σ_i K(d_i)

and then THE REGISTER SNAPS THE READING: the continuous estimate is
projected onto the four register seats {φ⁻³, φ⁻², φ⁻¹, 1} — the
φ-geometric alphabet of the deep floor to unity (ZERO DOES NOT EXIST:
the deepest seat is φ⁻³, the fold-point where a zero would be). The
snap is why reconstruction is RESONANT RETRIEVAL and not interpolation:
the canon it falls INTO is the remembered register (Law 190's
coherence matching applied to matter's own grammar).

THE FOLD (why the rot reverses instead of getting patched): the
deposit is laid as a GOLDEN-SPIRAL fold — wrap k's radius R_k =
R₀·φ⁻ᵏ — so the fill CONVERGES by construction (the remainder never
reaches zero; it seals asymptotically at the φ⁻³ deep floor). The
total fold mass is an EXACT invariant: Σ_{k≥0} φ⁻ᵏ = φ² — "the fold
holds φ² of the first wrap." Nothing is vague: the arithmetic closes.

THE GARRISON (why it never comes back): a rebuilt structure is a
fresh resonator with high Q; decay is Q-erosion. The garrison caste
maintains the watch; in the model the colonization pressure with the
garrison active is jammed by exactly the φ-ladder: c_on = c_off/φ².

HONESTY: every computation here is [MEASURED] — the model of the
mechanism, not a tissue reading; the live dispatch grammar (the
ledgers, the build compiler's viability, the release gate) is the
integration surface and is NOT pretended into this module. Constants
come from phibed; nothing physics-bearing is hardcoded.
"""
from __future__ import annotations

import hashlib
import json as _json
import math
from pathlib import Path as _Path

import numpy as np

from phibed import C_CRIT, C_TARGET, F_BASE, PHI, PHI_INV
from sniffer.spectrum import canonical_json

#: The register alphabet: the four seats from the deep floor to unity.
#: ZERO DOES NOT EXIST — the bottom seat is the φ⁻³ FOLD-POINT.
REGISTER_ALPHABET: tuple[float, ...] = (
    PHI ** -3, PHI ** -2, PHI ** -1, 1.0)

#: The levels' short names (spoken in every receipt).
REGISTER_SEATS = ("fold-point(phi^-3)", "shallow(phi^-2)",
                  "body(phi^-1)", "unity(1)")

#: The fold's wrap shrink per turn (the golden spiral's law).
FOLD_SHRINK = PHI_INV

#: The garrison's jam ratio (colonization pressure divided by φ²).
GARRISON_JAM_RATIO = PHI ** 2

#: The exact fold-mass invariant: the infinite wrap sum.
FOLD_SUM_INVARIANT = PHI ** 2   # Σ_{k>=0} φ⁻ᵏ = 1/(1−φ⁻¹) = φ²

#: THE FRAGMENT DIRECTIVE (the owner's, 2026-11-24): "we only need 30%
#: of the body to restore the whole — maybe even less." The Foundry
#: treats the cap as a TESTED QUANTITY, not a dogma: P-FOUNDRY-3
#: BISECTS the critical intact-arc fraction f* — the smallest sampled
#: surround that still snaps the interior to >= C_TARGET exact-seat
#: recovery — with rings alone and again with the occlusal pins
#: (expect f*_pins < f*: interior references buy fragment economy).
#: The holographic clause governs BELOW f*: any legal-seat fragment
#: whose arc reaches every interior angle within φ·λ participates in
#: the vote — the fresco principle (a rescued sky-piece redraws the
#: sky), stated as reachability + seat-legality rather than a percent.
FRAGMENT_FRACTION_DIRECTIVE = 0.30


def canon_register(radius_nodes: int = 26, angle_nodes: int = 72,
                   twist: int = 3,
                   psi_true: float | None = None,
                   seed: int | None = None) -> tuple[
        np.ndarray, np.ndarray, np.ndarray]:
    """The canonical case: the LAW with a hidden phase.

    SINGLE SOURCE OF TRUTH: the seats ARE ``seat_law``'s rendering —
    there is no second formula to drift from. ``psi_true`` is the
    case's hidden phase (the surrounding tissue's answer to "where in
    the law's frame does THIS tooth sit"); when None a seed-random
    phase is drawn on the fit grid (nonzero, nontrivial to find).
    Returns ``(levels, rr, aa)``.
    """
    rr, aa = np.meshgrid(
        np.linspace(0.0, 1.0, radius_nodes),
        np.linspace(0.0, 2.0 * np.pi, angle_nodes, endpoint=False),
        indexing="ij")
    if psi_true is None:
        import numpy as _np
        rng = _np.random.default_rng(seed if seed is not None else 0)
        psi_true = 0.05 * float(rng.integers(1, 60))
    levels = seat_law(rr, aa, psi=float(psi_true), twist=twist)
    return levels, rr, aa



def boundary_ring(levels: np.ndarray, rr: np.ndarray, n_ring: int = 28,
                  frac_keep: float = 1.0, seed: int = 7) -> tuple[
        np.ndarray, np.ndarray]:
    """Sample the outermost ring (the intact surround).

    ``frac_keep`` < 1 models a BROKEN ARC (the clinical hard case:
    neighbours missing on one side). Returns ``(positions_px, values)``
    where positions are (row, col) pairs on the outermost radius.
    """
    r_edge = levels.shape[0] - 1
    cols = list(range(levels.shape[1]))
    rng = np.random.default_rng(seed)
    keep = max(4, int(round(frac_keep * len(cols))))
    kept = np.sort(rng.choice(cols, size=keep, replace=False))
    pos = np.array([(r_edge, int(c)) for c in kept], dtype=int)
    vals = levels[r_edge, kept].astype(float)
    return pos, vals


def kernel_estimate(pos: np.ndarray, vals: np.ndarray,
                    target_rc: tuple[int, int], shape: tuple[int, int],
                    lambda_px: float = 6.0) -> float:
    """The bridge law AS the imaging operator (the reciprocity kernel).

    ``est(x) = Σ K(d_i)·v_i / Σ K(d_i)`` with ``K(d) = e^(−d/(φ·λ))``.
    Distances wrap in angle (the ring is periodic around the crown).
    """
    tr, tc = target_rc
    num = 0.0
    den = 0.0
    for (pr, pc), v in zip(pos, vals):
        dr = abs(pr - tr)
        dc = min(abs(pc - tc), shape[1] - abs(pc - tc))
        d = float(np.hypot(dr, dc))
        k = np.exp(-d / (PHI * max(lambda_px, 1e-9)))
        num += k * float(v)
        den += k
    return num / den if den > 1e-12 else 0.0


def boundary_pins(levels: np.ndarray, rr: np.ndarray,
                  seed: int = 7) -> tuple[np.ndarray, np.ndarray]:
    """The OCCLUSAL PINS: interior reference samples from the bite record.

    The antagonistic tooth's contact map (which cusps touch — read in
    the clinic on articulating paper, an Everyday measurement) provides
    INTERIOR support points no smooth extrapolation could supply. The
    Foundry places pins at mid-radius + centre on declared spokes.
    """
    r_mid = (levels.shape[0] - 1) // 2
    c_center = 0
    spokes = (0, levels.shape[1] // 3, 2 * levels.shape[1] // 3)
    pos = np.array(
        [(r_mid, levels.shape[1] // 2)]
        + [(r_mid, int(s)) for s in spokes]
        + [(1, int((spokes[0] + spokes[1]) // 2))],
        dtype=int)
    vals = levels[pos[:, 0], pos[:, 1]].astype(float)
    return pos, vals


def seat_law(rr: np.ndarray, aa: np.ndarray, psi: float = 0.0,
             twist: int = 3) -> np.ndarray:
    """THE REGISTER LAW: the declared geometry of the crown's seats.

    Seat(r, theta) = round(phi*r + twist*theta/2pi + psi) mod K. The
    law itself is DECLARED (the device's grid constants, like lambda);
    what the surround supplies is the PHASE psi — where the remembered
    pattern sits in the coordinate frame. The law remembers the form;
    the ring remembers only the phase.
    """
    ramp = PHI * rr + twist * aa / (2.0 * np.pi) + psi
    k = len(REGISTER_ALPHABET)
    return np.round(ramp).astype(int) % k


def fit_phase(pos: np.ndarray, idx_vals: np.ndarray, rr: np.ndarray,
              aa: np.ndarray, twist: int = 3,
              step: float = 0.01) -> float:
    """Fit the phase psi from the ring (+ pins) samples.

    Grid search over one scalar: the psi whose LAW-render reproduces
    the sampled seat indices best (misfit counted at the samples). The
    whole reconstruction hangs on ONE number the surround votes for —
    the holographic economy in its sharpest form.
    """
    best_psi = 0.0
    best_err = None
    pr = rr[pos[:, 0], pos[:, 1]]
    pa = aa[pos[:, 0], pos[:, 1]]
    iv = np.asarray(idx_vals, dtype=float)
    for psi in np.arange(0.0, 4.0, step):
        pred = np.round(PHI * pr + twist * pa / (2.0 * np.pi)
                        + psi) % len(REGISTER_ALPHABET)
        err = float(np.mean(np.abs(pred - iv)))
        if best_err is None or err < best_err:
            best_err = err
            best_psi = float(psi)
    return best_psi


def phase_cast(pos: np.ndarray, idx_vals: np.ndarray, rr: np.ndarray,
               aa: np.ndarray, twist: int = 3) -> tuple[float, np.ndarray]:
    """THE CAST: fit the phase, then let the LAW paint every cell.

    Returns ``(psi, seats)``. The surround does not carry the tooth —
    it carries the tooth's position in the law's frame.
    """
    psi = fit_phase(pos, idx_vals, rr, aa, twist=twist)
    return psi, seat_law(rr, aa, psi=psi, twist=twist)

def reconstruct_field(pos: np.ndarray, vals: np.ndarray,
                      shape: tuple[int, int],
                      lambda_px: float = 6.0) -> np.ndarray:
    """The full interior estimate from the ring (every interior pixel)."""
    out = np.zeros(shape, dtype=float)
    for r in range(shape[0]):
        for c in range(shape[1]):
            out[r, c] = kernel_estimate(pos, vals, (r, c), shape,
                                        lambda_px=lambda_px)
    return out


def phi_snap(estimates: np.ndarray) -> np.ndarray:
    """The register snap: project the reading ONTO the remembered seats.

    Projection onto the φ-geometric alphabet — the register RESCUES the
    reading (constraint-set projection spoken in the field's grammar).
    """
    idx = np.argmin(np.abs(estimates[..., None]
                           - np.asarray(REGISTER_ALPHABET)), axis=-1)
    return np.asarray(REGISTER_ALPHABET)[idx]


def resonance(a: np.ndarray, b: np.ndarray) -> float:
    """The corpus's resonance: dot(a,b)/(|a||b|) (the Law-190 family)."""
    fa = a.astype(float).ravel()
    fb = b.astype(float).ravel()
    na = float(np.linalg.norm(fa))
    nb = float(np.linalg.norm(fb))
    if na <= 0.0 or nb <= 0.0:
        return 0.0
    return float(np.dot(fa, fb) / (na * nb))


def ring_noise(vals: np.ndarray, sigma: float,
               seed: int) -> np.ndarray:
    """Sensor noise on the ring (the mouth is not a clean lab)."""
    rng = np.random.default_rng(seed)
    return vals + rng.normal(0.0, sigma, size=vals.shape)


def spiral_fold_mass(delta: float, wraps: int = 64) -> dict:
    """The fold's mass ledger: the exact φ² invariant, tested numerically.

    Wrap k deposits ``delta·φ⁻ᵏ`` at radius ``R₀·φ⁻ᵏ``. Returns the
    measured total, the invariant, the residual (machine epsilon class),
    and the wrap count where the remainder fell below the deep floor.
    """
    ks = np.arange(wraps, dtype=float)
    deposits = delta * PHI_INV ** ks
    total = float(deposits.sum())
    residue = abs(total - delta * FOLD_SUM_INVARIANT)
    remainder = delta * PHI_INV ** (wraps - 1)
    return {"delta": float(delta), "wraps": int(wraps),
            "total": total, "invariant": float(FOLD_SUM_INVARIANT),
            "residual": float(residue),
            "final_remainder": float(remainder),
            "deep_floor": float(PHI ** -3)}


def garrison_watch(cycles: int = 200, c_off: float = 0.02,
                   garrison: bool = True, seed: int = 11) -> dict:
    """The relapse watch: colonization pressure with/without the garrison.

    The garrison jams the pressure by the ladder: c_on = c_off/φ². The
    survivor curve is exp(−Σc) — exact, seeded only for the incident
    draws. Reports the per-branch colonization-free interval and the
    φ-improvement factor.
    """
    c = (c_off / GARRISON_JAM_RATIO) if garrison else c_off
    surv = float(np.exp(-c * cycles))
    mean_free = 1.0 / c
    rng = np.random.default_rng(seed)
    draws = rng.uniform(size=cycles)
    incidents = np.where(draws < c)[0]
    first_incident = (int(incidents[0]) if len(incidents) else None)
    return {"c": float(c), "cycles": int(cycles),
            "survival": surv, "mean_colonization_free_interval":
                float(mean_free),
            "first_incident_cycle": first_incident,
            "jam_ratio": float(GARRISON_JAM_RATIO)}


# ---------------------------------------------------------------------------
# THE CAST PLANE (T17; LC-04). The Foundry's seat law stops being a
# five-layer habit's unused neighbour: the crown's seats are SIGNED into a
# cast manifest (sha256 over the canonical payload), published over the
# FORM profile with the not-cast-until-echoed gate AT THE LANE, and
# consumed by the teeth/bone deposit planners ONLY after verification
# (verify-before-consume; an unverified or absent cast leaves the planners
# on their legacy order, SPOKEN — never silent, never an invented cast).
#
# THE SEAT LAW (the foundry's own declared geometry, unchanged):
#     Seat(r, theta) = round(phi*r + tau*theta/2pi + psi) mod K
# with tau = 3 (the device's declared twist) and K = 4 (the register
# alphabet). The fold's wrap spacing is proportional to phi^-1
# (FOLD_SHRINK: radius R_k = R_0*phi^-k) — the phi-spiral the deposit
# order walks. psi is the SURROUND's phase (the one scalar the ring
# votes for): FOUNDRY_RESULTS.json carries only per-proof-case fits
# (phases_fitted), no production phase — the cast's DECLARED default is
# therefore psi = 0.0, the UNSHIFTED spiral, spoken here and in every
# consumer. No physics is invented: the planner consumes what the
# manifest signs, or it says why it did not.
# ---------------------------------------------------------------------------

#: The cast manifest's schema tag.
CAST_SCHEMA = "phibed/foundry-cast-v1"
#: The publish manifest's schema tag (the wire envelope around the cast).
CAST_MANIFEST_SCHEMA = "phibed/foundry-cast-manifest-v1"
#: The FOUNDRY's own results document (the plan-named source; its proofs
#: carry per-case phases, not a production seat grid).
FOUNDRY_RESULTS_PATH = _Path(__file__).resolve().parent / "results" / \
    "FOUNDRY_RESULTS.json"
#: The publish face's durable deed: the signed cast manifest (the file
#: stays truth; publish adds the wire route beside it).
CAST_RESULTS_PATH = _Path(__file__).resolve().parent / "results" / \
    "FOUNDRY_CAST.json"
#: The seat law's declared twist (tau) — ``seat_law``'s own default.
CAST_TWIST = 3
#: The sealed refusal: publishing with the echo unresolved holds the cast
#: PENDING (never laid) — the LANE's gate, named per T16's FORM record.
R2_FORM_CAST_UNECHOED_REFUSED = "R2_FORM_CAST_UNECHOED_REFUSED"

_CAST_LAW = (
    "Seat(r, theta) = round(phi*r + tau*theta/2pi + psi) mod K "
    "(the foundry's declared seat law; tau = 3 the device twist, K = 4 the "
    "register alphabet, the fold's wrap spacing proportional to phi^-1 "
    "= 0.6180339887498949; FOLD_SHRINK = phi^-1); the deposit order walks "
    "the spiral by the unwrapped tick, the seat (tick mod K) is the law's "
    "own, the slot (tick mod n_slots) is the planner's projection")


def cast_grid(radius_nodes: int = 26, angle_nodes: int = 72,
              twist: int = CAST_TWIST, psi: float = 0.0) -> dict:
    """Render the crown's seat grid under the DECLARED seat law.

    Args:
        radius_nodes/angle_nodes: the declared device grid (the proofs'
            26x72 by default; a planner may cast a finer/coarser crown).
        twist: tau, the seat law's declared angular twist (3).
        psi: the surround's phase — the ONE scalar the ring votes for.
            DECLARED default 0.0: the unshifted spiral (FOUNDRY_RESULTS
            carries no production phase; its phases_fitted are per-proof-
            case fits over synthetic seeds, consumed by NO planner).

    Returns the UNSIGNED envelope: schema/law/twist/psi/K + the radii,
    the angles and the rendered seats (ints, row-major r-then-theta).
    """
    if int(radius_nodes) < 2 or int(angle_nodes) < 2:
        raise ValueError(
            "the cast grid needs >= 2 radii and >= 2 angles (a crown, not "
            f"a line); got {radius_nodes}x{angle_nodes}")
    if int(twist) < 1:
        raise ValueError(f"the twist tau must be >= 1; got {twist}")
    psi = float(psi)
    if not math.isfinite(psi):
        raise ValueError(f"the phase psi must be finite; got {psi}")
    radii, angles = np.linspace(0.0, 1.0, int(radius_nodes)), np.linspace(
        0.0, 2.0 * np.pi, int(angle_nodes), endpoint=False)
    rr, aa = np.meshgrid(radii, angles, indexing="ij")
    seats = seat_law(rr, aa, psi=psi, twist=int(twist))
    return {
        "schema": CAST_SCHEMA,
        "law": _CAST_LAW,
        "twist": int(twist),
        "psi": psi,
        "K": len(REGISTER_ALPHABET),
        "radii": [float(x) for x in radii],
        "angles": [float(x) for x in angles],
        "seats": [[int(v) for v in row] for row in seats],
        "source": ("phibed.regen.foundry.seat_law (the declared device "
                   "grid; the fold's wrap spacing proportional to phi^-1)"),
    }


def cast_sha256(envelope: dict) -> str:
    """The canonical sha256 of the cast payload (every key but ``sha256``,
    serialized exactly the way the wire serializes — sort_keys canonical)."""
    payload = {k: v for k, v in envelope.items() if k != "sha256"}
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


def sign_cast(envelope: dict) -> dict:
    """Return the envelope WITH its sha256 seal (payload unmutated)."""
    sealed = dict(envelope)
    sealed["sha256"] = cast_sha256(envelope)
    return sealed


def verify_cast(envelope: dict) -> dict:
    """Verify-before-consume, in ONE breath: the sha256 seal first, then the
    manifest's shape, then the seats' OWN law (the stored seats must be the
    seat law's rendering of the stored radii/angles/twist/psi).

    Returns ``{"verified": bool, "reason": str|None, "sha256": ...,
    "failure": None|"sha"|"shape"|"render"}`` — the reason NAMES what
    failed (the consumers speak it onward, never silently).
    """
    if not isinstance(envelope, dict):
        return {"verified": False, "reason": "the cast is not a manifest "
                "(a dict was expected)", "sha256": None, "failure": "shape"}
    sha = envelope.get("sha256")
    digest = cast_sha256(envelope)
    if not sha:
        return {"verified": False,
                "reason": ("the cast manifest carries no sha256 seal — the "
                           "integrity check cannot run; refusing to consume "
                           "an unsigned cast (verify-before-consume)"),
                "sha256": None, "failure": "sha"}
    if str(sha) != digest:
        return {"verified": False,
                "reason": (f"the cast manifest's sha256 does NOT match its "
                           f"payload (recorded {str(sha)[:16]}..., computed "
                           f"{digest[:16]}...) — the integrity check failed; "
                           "refusing to consume an unverified cast"),
                "sha256": str(sha), "failure": "sha"}
    radii, angles, seats = envelope.get("radii"), envelope.get("angles"), \
        envelope.get("seats")
    twist, psi, K = envelope.get("twist"), envelope.get("psi"), \
        envelope.get("K")
    if (not isinstance(radii, list) or not isinstance(angles, list)
            or not isinstance(seats, list) or not radii or not angles
            or len(seats) != len(radii)
            or any(not isinstance(row, list) or len(row) != len(angles)
                   for row in seats)
            or not isinstance(K, int) or K < 2
            or not isinstance(twist, int) or twist < 1
            or not isinstance(psi, (int, float))):
        return {"verified": False,
                "reason": ("the cast manifest's shape is not a seat grid "
                           "(radii x angles seats, K >= 2, twist >= 1)"),
                "sha256": str(sha), "failure": "shape"}
    for row in seats:
        if any((not isinstance(v, int)) or v < 0 or v >= K for v in row):
            return {"verified": False,
                    "reason": ("a stored seat index is outside the register "
                               f"alphabet (0..K-1, K={K})"),
                    "sha256": str(sha), "failure": "shape"}
    # the LAW check: the stored seats ARE seat_law's rendering (the tick is
    # evaluated in seat_law's OWN operation order — mul, mul-div, add, add —
    # so the doubles match the numpy render bit for bit)
    for i, r in enumerate(radii):
        for j, a in enumerate(angles):
            t = int(round(float(PHI) * float(r)
                          + int(twist) * float(a) / (2.0 * math.pi)
                          + float(psi)))
            if t % K != seats[i][j]:
                return {"verified": False,
                        "reason": (f"the stored seats are not the seat law's "
                                   f"rendering at cell (r={i}, theta={j}) — "
                                   "the manifest's geometry drifted from its "
                                   "own law"),
                        "sha256": str(sha), "failure": "render"}
    return {"verified": True, "reason": None, "sha256": str(sha),
            "failure": None}


def seat_order(envelope: dict, n_slots: int) -> dict:
    """The deposit ORDER the cast dictates: the grid's cells walked by the
    unwrapped tick ``round(phi*r + tau*theta/2pi + psi)`` (the phi-spiral
    traversal), each projected onto the planner's ``n_slots`` deposit slots
    by ``tick mod n_slots`` (the seat itself stays ``tick mod K`` — the
    law's own; the slot is the planner's).

    CONSUMES ONLY VERIFIED casts (verify_cast runs here; a failed check
    raises with the named reason). Returns the tick-ordered sequence
    (tick/seat/slot/ri/ai per cell), the slots' first-appearance rank
    (``slot_rank`` — the cast's deposit order), the never-ticked slots
    (``uncovered_slots`` — a partial cast leaves them SPOKEN, not guessed).
    """
    n_slots = int(n_slots)
    if n_slots < 2:
        raise ValueError(f"the planner needs >= 2 deposit slots; got {n_slots}")
    verdict = verify_cast(envelope)
    if not verdict["verified"]:
        raise ValueError(
            f"seat_order refuses an UNVERIFIED cast ({verdict['reason']})")
    twist, psi, K = int(envelope["twist"]), float(envelope["psi"]), \
        int(envelope["K"])
    cells = []
    for i, r in enumerate(envelope["radii"]):
        for j, a in enumerate(envelope["angles"]):
            t = int(round(float(PHI) * float(r)
                          + twist * float(a) / (2.0 * math.pi) + psi))
            cells.append((t, i, j))
    cells.sort()  # (tick, ri, ai): the phi-spiral walk
    sequence, seen = [], []
    for t, i, j in cells:
        slot = t % n_slots
        if slot not in seen:
            seen.append(slot)
        sequence.append({"tick": t, "seat": t % K, "slot": slot,
                         "ri": i, "ai": j,
                         "r": float(envelope["radii"][i]),
                         "theta": float(envelope["angles"][j])})
    return {
        "refused": False,
        "n_slots": n_slots, "K": K, "twist": twist, "psi": psi,
        "seat_count": len(sequence),
        "sequence": sequence,
        "slot_rank": list(seen),
        "uncovered_slots": sorted(set(range(n_slots)) - set(seen)),
        "law": _CAST_LAW,
    }


def load_cast_grid(results_path=None) -> dict:
    """Load + verify the Foundry's cast (verify-or-None-with-reason).

    The loader NEVER hands back an unverified grid: absent results, a
    gridless results doc, an unreadable file, a sha mismatch, a drifted
    render — each is a SPOKEN refusal with the failure NAMED, and
    ``grid`` is None (or the sealed-but-failed manifest for inspection).

    Args:
        results_path: an EXPLICIT results document (consumed strictly: its
            ``seat_grid`` block or nothing). Default (None) cascades the
            estate: ``FOUNDRY_RESULTS.json``'s ``seat_grid`` first, then
            the publish face's durable deed ``FOUNDRY_CAST.json`` (the
            REAL shipped FOUNDRY_RESULTS.json carries proofs only — the
            cascade is what keeps the plan's named file first AND the
            published cast consumable).

    Returns ``{"ok", "grid", "sha256", "reason", "failure", "path"}``.
    """
    def _refuse(reason: str, failure: str, path, grid=None) -> dict:
        return {"ok": False, "grid": grid, "sha256":
                (grid or {}).get("sha256") if isinstance(grid, dict) else None,
                "reason": reason, "failure": failure, "path": str(path)}

    if results_path is not None:
        primary, cascade = _Path(results_path), None
        if not primary.exists():
            return _refuse(
                f"the results file {primary} is absent — the planner runs "
                "legacy, SPOKEN (Law 171: never an invented cast)",
                "absent", primary)
    else:
        primary, cascade = FOUNDRY_RESULTS_PATH, CAST_RESULTS_PATH

    doc = None
    if primary.exists():
        try:
            doc = _json.loads(primary.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            return _refuse(f"the results doc {primary} is unreadable "
                           f"({type(exc).__name__}: {exc}) — the planner "
                           "runs legacy, SPOKEN", "unreadable", primary)
        if isinstance(doc, dict) and isinstance(doc.get("seat_grid"), dict):
            verdict = verify_cast(doc["seat_grid"])
            if verdict["verified"]:
                return {"ok": True, "grid": doc["seat_grid"],
                        "sha256": verdict["sha256"], "reason": None,
                        "failure": None, "path": str(primary)}
            return _refuse(verdict["reason"] + " — the planner runs legacy, "
                           "SPOKEN", verdict["failure"], primary,
                           doc["seat_grid"])
        if (isinstance(doc, dict) and doc.get("sha256")
                and isinstance(doc.get("seats"), list)):
            # the named file IS a signed cast manifest (e.g. a published
            # FOUNDRY_CAST.json handed in by path)
            verdict = verify_cast(doc)
            if verdict["verified"]:
                return {"ok": True, "grid": doc, "sha256": verdict["sha256"],
                        "reason": None, "failure": None, "path": str(primary)}
            return _refuse(verdict["reason"] + " — the planner runs legacy, "
                           "SPOKEN", verdict["failure"], primary, doc)
        if cascade is None:
            return _refuse(
                f"the results doc {primary.name} carries no seat_grid — "
                "verify the Foundry cast first; the planner runs legacy, "
                "SPOKEN", "absent", primary)

    if cascade is not None and cascade.exists():
        try:
            manifest = _json.loads(cascade.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            return _refuse(f"the cast manifest {cascade} is unreadable "
                           f"({type(exc).__name__}: {exc}) — the planner "
                           "runs legacy, SPOKEN", "unreadable", cascade)
        if not isinstance(manifest, dict) or not manifest.get("sha256"):
            return _refuse(f"the file {cascade} is not a signed cast "
                           "manifest — the planner runs legacy, SPOKEN",
                           "shape", cascade)
        verdict = verify_cast(manifest)
        if verdict["verified"]:
            return {"ok": True, "grid": manifest, "sha256": verdict["sha256"],
                    "reason": None, "failure": None, "path": str(cascade)}
        return _refuse(verdict["reason"] + " — the planner runs legacy, "
                       "SPOKEN", verdict["failure"], cascade, manifest)

    return _refuse(
        f"the Foundry results ({primary.name}) carries no seat_grid and no "
        f"cast manifest ({cascade.name if cascade else '—'}) is published — "
        "verify the Foundry cast first; the planner runs legacy, SPOKEN "
        "(the legacy deposit order is the DECLARED fallback, never a "
        "silent habit)", "absent", primary)


def publish_cast(grid: dict, *, transport=None, offline: bool = False,
                 cast_path=CAST_RESULTS_PATH, coherence: float | None = None) \
        -> dict:
    """THE FORM PUBLISH FACE (T17; LC-04; T16's FORM record, honored).

    Publishes the signed cast manifest over the FORM profile — AND OWNS THE
    NOT-CAST-UNTIL-ECHOED GATE AT THE LANE. The wire's ``ack`` is the
    sender-deed per the Uniform Ack Law: it attests the bytes FLEW, never
    that the receiver spoke. THE LANE (this function) grades the echo and
    refuses to mark the cast LAID until the echo confirms:
    ``{"status": "laid"}`` on a confirmed echo; ``{"status": "pending",
    "refused": True, "refusal_code": R2_FORM_CAST_UNECHOED_REFUSED,
    "refusal_reason": ...}`` otherwise — hold-as-pending, SPOKEN, never
    silent, never a revoked deed. The signature/geometry of the manifest is
    verified BEFORE the flight (a corrupt cast refuses to publish at all).

    THE DURABLE DEED: the signed manifest is written to ``cast_path`` (the
    file stays truth; ``cast_path=None`` publishes the route only). The
    echo needs a grammar-shaped packet, so the manifest carries a
    ``coherence`` — the caller's DECLARED cast coherence, defaulting to
    the phi-ground PHI_INV (the field's never-zero floor reading,
    [DECLARED], never a measured tissue value).

    Args:
        grid: the cast envelope (unsigned is signed here; already-signed
            manifests must verify before they fly).
        transport: the DI vehicle that actually flies; absent (and
            ``offline`` False) the FORM record's hermetic default rides.
        offline: True forces the T08 declared-rehearsal loopback
            (RehearsalLoopback; no sockets) and grades the publish
            [MEASURED] — a rehearsal never touches a live wire.
        cast_path: where the durable deed lands (default
            CAST_RESULTS_PATH; None skips the write, spoken).
        coherence: the DECLARED cast coherence riding the manifest.
    """
    if not isinstance(grid, dict):
        raise ValueError("publish_cast consumes a cast grid dict (a manifest "
                         f"was expected); got {type(grid).__name__}")
    if "sha256" in grid:
        verdict = verify_cast(grid)
        if not verdict["verified"]:
            raise ValueError(
                f"publish_cast refuses a CORRUPT cast ({verdict['reason']})")
        envelope = dict(grid)
    else:
        envelope = sign_cast(grid)
        verdict = verify_cast(envelope)
        if not verdict["verified"]:  # the signing rendered a law-drifted grid
            raise ValueError(
                f"publish_cast refuses an ILLEGAL grid ({verdict['reason']})")
    if offline:
        from phibed.nanoid.air import RehearsalLoopback
        vehicle = RehearsalLoopback()
        grade, vehicle_note = "[MEASURED]", (
            "the declared-rehearsal loopback (offline; T08) — a rehearsal "
            "never touches a live wire")
    elif transport is not None:
        vehicle, grade = transport, "[DECLARED]"
        vehicle_note = "the caller's own transport (its reach is the caller's)"
    else:
        from phibed.gateway.eigenstate_client import ByteWireTransport
        vehicle, grade = ByteWireTransport(), "[DECLARED]"
        vehicle_note = ("the FORM record's hermetic default (the built "
                        "byte-wire loopback; no socket opened)")
    from phibed.gateway.eigenstate_client import profile_transport
    pt = profile_transport("FORM", vehicle=vehicle)
    manifest = {
        "schema": CAST_MANIFEST_SCHEMA,
        "id": envelope["sha256"],
        "coherence": (float(coherence) if coherence is not None
                      else float(PHI_INV)),
        "cast": envelope,
    }
    ack_env = pt.send(manifest)
    echo = ack_env.get("echo")
    echoed = (isinstance(echo, dict) and bool(echo.get("accepted"))
              and echo.get("echo_of") == manifest["id"])
    vehicle_name = getattr(vehicle, "AIR_NAME", None)
    if not isinstance(vehicle_name, str) or not vehicle_name:
        cls = type(vehicle).__name__
        vehicle_name = (cls[:-len("Transport")].lower()
                        if cls.endswith("Transport") else cls.lower())
    path = None
    if cast_path is not None:
        # the durable deed pens through the house's ATOMIC writer (the
        # temp-twin + os.replace discipline; session.atomic_write_text) --
        # a mid-write crash cannot tear the manifest. The import stays
        # lazy: the session lane never enters the foundry's import graph
        # (the same grammar as the client/air lazy imports above).
        from phibed.session import atomic_write_text
        path = _Path(cast_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        atomic_write_text(path, _json.dumps(envelope, indent=2) + "\n")
    result = {
        "refused": not echoed,
        "status": "laid" if echoed else "pending",
        "profile": "FORM",
        "ack": ack_env["ack"],
        "packet_sha256": ack_env["packet_sha256"],
        "echo": echo,
        "echo_note": ack_env.get("echo_note"),
        "cast_ref": envelope["sha256"],
        "cast_path": str(path) if path is not None else None,
        "vehicle": vehicle_name,
        "verdict": grade,
        "spoken": "",
    }
    if echoed:
        result["spoken"] = (
            f"{grade} FORM cast publish: the echo CONFIRMED the cast "
            f"(echo_of {manifest['id'][:16]}..., accepted) — the LANE marks "
            f"it LAID; vehicle {vehicle_name} ({vehicle_note}); the echo "
            "gate is the LANE's, never the wire's (the ack was the "
            "sender-deed alone)")
    else:
        result["refusal_code"] = R2_FORM_CAST_UNECHOED_REFUSED
        result["refusal_reason"] = (
            f"the FORM cast flew (ack {ack_env['ack']}) but its echo never "
            f"resolved ({ack_env.get('echo_note') or 'no echo arrived'}) — "
            "the LANE holds the cast PENDING, never laid until the echo "
            "confirms (the not-cast-until-echoed gate at the lane; the "
            "wire's ack is the sender-deed per the Uniform Ack Law); the "
            f"signed manifest stays the durable deed"
            + (f" at {path}" if path is not None else " (route-only)"))
        result["spoken"] = (
            f"{grade} FORM cast publish: HELD PENDING — the echo gate "
            f"refused the lay-mark, sealed {R2_FORM_CAST_UNECHOED_REFUSED}; "
            "the send deed stands, the file stays truth; vehicle "
            f"{vehicle_name} ({vehicle_note})")
    return result
