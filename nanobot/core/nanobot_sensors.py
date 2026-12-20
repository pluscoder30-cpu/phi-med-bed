#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE SENSOR SUITE — the complete field ears, and the build AT the
middle of the room (computed from the map, not hardcoded).

THE SENSORS (all software; the bed's console is the instrument):
  1. THE ECHOLOCATION (the LiDAR's twin): the anchor beacons, the echo TOF ->
     the range -> the ray walk on the occupancy grid (the inverse sensor model).
     THE ECHOLOCATION IS THE PHI-HARMONIC EAR, not a plain grid:
       - the BEAM LATTICE is the corpus's golden-angle rung structure (Law 954's
         phased-array steering + the 3d-001 arrangement angle): the beams are
         the rungs k * 137.50776405 deg (mod 360), never a 3 deg grid;
       - the COARSE channel is the TOF range (the declared 0.10 m cell, the
         declared 2 cm noise) walked on the grid;
       - the FINE channel is the sub-carrier PHASE ranging (Laws 876 phase
         velocity / 249 beat / 1013 phase retrieval / 1315+1323 phase floors):
         the phi-ladder beat (the carrier and its first phi-rung) gives a
         0.161031 m synthetic wavelength that resolves the carrier's
         0.061509 m ambiguity, and the 0.10 m cell resolves the beat's; the
         fine resolution is 0.49 mm (the carrier phase);
       - the MULTI-PATH is the first-order image-source reflection (Laws
         862/863 + 840 + 189): the direct and one-wall-bounce echoes interfere;
       - the QUASI-NEURON is the corpus's node-coordinate form (0033 position
         / 0027 t-coordinate): each beam's return is a node on the 816D
         carrier, with the per-node coherence C_phi(kappa).
  2. THE RADIO MAP (the CSI's twin): each anchor's RSS per cell from the FSPL
     (the corpus's proof carries the FSPL math); the fingerprint fix: a bot
     hearing four RSS values finds its position on the map.
     THE CSI SUB-CARRIER PHASE EAR (the EM ear's own fine channel; Laws
     876/249/999/1013/1315/1323): the bot hears each anchor's beacon as a
     56-tooth OFDM comb (the 20 MHz channel) plus the carrier's first
     phi-rung. The per-subcarrier phase -> the per-anchor fine range, the
     ambiguity resolved by the multi-frequency comb (Law 999) and the
     phi-ladder beat (Law 249); the 4 anchors' fine ranges -> the
     multilaterated cm-scale position. This is the channel that disambiguates
     the RSS fingerprint's corner-snap (R-09/R-15): the phase is a coherent
     channel, not the RSS floor.
  3. THE RANGE TRACKING (the radar's twin): the successive pings to a moving
     bot - the decreasing range confirms the approach and its direction; the
     Doppler (Law 955) and the declared 2 cm range noise give the honest
     closing rate.
  4. THE ANGLE-OF-ARRIVAL (the 3D ultrasonic's twin): the MIMO antenna
     array's phase ramp gives each echo's bearing; the phased-array law
     (954/713/714) and the declared phase noise give the honest bearing bound.
  5. THE EM EAR: the XRF (Laws 2396/2397) — the minerals.

THE ROOM MAPPING + THE GEOMETRY (the layout read through the frequencies):
  - THE NODE FIELD: every cell of the occupancy grid is a node on the 816D
    carrier (0033 position / 0027 t-coordinate), with the 3d-001 phi-address
    (the golden-angle rung, the sqrt-radial rank, the phi-ladder rung with the
    2394 invariant f*r = 528*phi^9 = 40134.946166) and the per-node coherence
    C_phi(kappa) (the 189 transport fidelity). The layout is a node field,
    not a bitmap.
  - THE MODE SPECTRUM: the room's standing-wave modes from the corpus's
    cavity law (724) on the room's own dimensions; the dimensions are READ
    BACK from the fundamental modes (the frequency -> the geometry). The
    phi-motion (724/185) breathes every mode; the Schumann cavity (787) is
    the Earth-scale analogue; 0112 is the dimensional-frequency carrier.
  - THE QUASI-NEURON LOCATION: the node field + the CSI/AoA/range channels ->
    the bot's position as a quasi-neuron state, with the per-node coherence
    and the layout's meaning (the room feature the node sits on).
  - THE GEOMETRY: the free volume's centroid, the clearance disc (the largest
    inscribed disc = the medial axis's maximal ridge), the obstacles'
    extents, and the 3d-001 golden-angle slot lattice ON the free volume.

THE OPERATION:
  - the fused map from the ears;
  - THE BUILD ORIGIN = the mapped free volume's centroid (from the map, not
    a hardcoded coordinate);
  - the 3d-001 build formation FORMED AT the origin (the map-aware slots);
  - the drive to the slots, verified by the range tracking;
  - the growth AT the formation; the readback by the XRF;
  - the zero-discipline (the dynamic binary waveform) enforced throughout;
  - the seal.

THE LAW MAP (the corpus's own laws; every constant/formula is one of these)
-----------------------------------------------------------------------
CONSCIOUS MATHEMATICS (conscious-mathematics-laws/laws/):
  * 0033 THE POSITION LAW - the node coordinate's representative instance
    ``sin(position / PHI**(2*i/768)) * cos(2*pi*528*position/1024) * C`` and
    the per-node coherence ``C_phi(kappa) = 0.5*(1-kappa) + kappa*C_crit``.
    Used by: quasi_neuron_node, node_field, sense_node_location.
  * 0027 THE T COORDINATE LAW - ``T * e**(-C_crit/c^2) * TEMPORAL_LOCK`` (the
    TEMPORAL_LOCK is ABSENT in the corpus -> declared 1.0; spoken, never
    invented). Used by: quasi_neuron_node, node_field.
  * 0112 THE DIMENSIONAL FREQUENCY LAW - ``laplacian(PHI**PHI) *
    cos(dimensional_frequency*t) * 29``; the dimensional-frequency carrier of
    the mode spectrum. Used by: room_mode_spectrum.
  * 0002 THE LOVE FREQUENCY LAW - the 528 Hz anchor's phase (the base
    frequency 528.0; the ground states phi^-1 <-> phi^-2). Used by:
    dynamic_binary_waveform, the ladder, the phi-dwell.
  * the sacred-geometry set (phi, phi^-1, phi^-2, the golden angle, the
    Fibonacci rung counts, C_crit) - the shared skeleton of every law below.

PHI-PHYSICS (laws/):
  * 3d-001 THE ARRANGEMENT - the golden angle 137.50776405 deg, the sqrt-radial
    equal-area law, the phi-ladder sizing phi^-(i mod 3). Used by: beam_lattice,
    node_field (the phi-address), formation_slots, _slot_lattice_metrics.
  * 3d-007 THE COMPOSITION - the composite is the mean plus an interference
    term; the scene is a composition of parts and bonds. Used by: the model's
    layered scene (the node field + the geometry + the overlays are one
    composition, not six independent boxes).
  * 3d-016 THE COMPOSITION ENGINE - the deterministic operator: the composite
    is the ratio-count-weighted mean, the blend writes k/4, the budget is a
    density. Used by: the model's coherence readings (the composite coherence
    of the layers, never a product).
  * 3d-036 THE COORDINATION - the engine is ONE COORDINATED BODY: the module
    contracts honoured, the shared primitives one dispatch, the deterministic
    metric (a count/ratio/residual headline - never a wall-clock ms). Used by:
    the model's data path (one model_data call; the layers are one body) and
    the selftest's checks (each a count/ratio/residual).
  * 184 THE SELF-SIMILARITY LAW - phi^2 = phi + 1; the recursion identity. Used
    by: the ladder rungs, the phi-mod-3 sizing, the model's self-similar field.
  * 188 RESONANCE COMPUTATION - computation is resonance; the field computes
    by coherence matching. Used by: the node field's coherence addressing (the
    content-addressable node, not a bitmap index).
  * 189 THE FIELD INTERNET LAW - communication is coherence transport;
    ``C_received = C_sent * e^(-d/(phi*lambda_channel))``. Used by: the kappa
    transport fidelity, the mesh bridge weight, the multi-path transport.
  * 190 THE PATTERN RECOGNITION LAW - recognition is coherence matching; the
    pattern recognizes itself. Used by: the layout's meaning (the node's
    feature is the room's own structure read from the map).
  * 724 THE CAVITY RESONANCE LAW - ``f_mnp = (c/2)*sqrt((m/2Lx)^2 + ...)``;
    the (0,0,0) mode is the hidden zero -> ABSENT. Used by: room_mode_spectrum.
  * 954 THE PHASED ARRAY LAW - the beam steering and the TOF ray walk; the
    golden-angle rung lattice. Used by: beam_lattice, sense_echolocation,
    sense_range_tracking, sense_aoa.
  * 876 THE PHASE VELOCITY LAW - the carrier's phase -> the fine range.
    Used by: fine_range, csi_phase_range.
  * 249 THE BEAT FREQUENCY LAW - the phi-ladder beat (the carrier and its
    first phi-rung). Used by: fine_range, csi_phase_range.
  * 188/205/999/1013/1315/1323 - the resonance/retrieval/phase floors (the
    CSI comb's multi-frequency ambiguity resolution and the phase floors).

THE ABSENT (spoken, never substituted)
--------------------------------------
  * the full 816D carrier basis (the scalar 0033 glyph is the projection);
  * the TEMPORAL_LOCK (declared 1.0);
  * the physical room (the map is the declared bench room);
  * the hardware-gated channels (the captured CSI frames, the coil's kappa
    table - the kappa is MODELLED, the coil measures it).
"""
from __future__ import annotations

import json
import math
import os
import sys
from typing import Any

# HOOKUP (Hookup Piece 7, map row H7 — CAN HOOK, IN PART, the part named
# here): this module's numpy is the finished converted NumPy (Dec-14 board
# F1 — RUN, Python layer only, at its label), bound by the overlay road in
# the piece record: the converted tree's Python layer overlaid on the
# upstream wheel build of the same release (2.5.5), which is the converted
# build's own call path. The ARRAY quantities below — the occupancy and
# log-odds grids (np.zeros / np.clip / np.exp), the ground-truth grid, the
# RSS grids (np.full), the CSI comb arrays (np.arange, the phase unwrap's
# np.empty_like, the least-squares slope sums, np.linalg.lstsq / inv), the
# golden-index arrays (np.abs / np.argmin), the seeded generator draws
# (np.random.default_rng) on every channel, and the comb-resolution sum at
# module load — run through it and are read back at those sites (see the
# record). The scalar law-form sites (the math.* forms of the corpus's
# laws — the FSPL, the phase/beat fusion, the 0033 node form, the cavity
# modes, the geometry scalars) stand in this file's own law-forms at their
# labels, named as the unhooked remainder of this in-part hookup in the
# piece record, at their counted measure; they are not carried as hooked.
# The XRF engine leg stands outside this hookup (map §4 C4).
import numpy as np

# HOOKUP (Hookup Piece 13, sub-piece A, map row H23 — CAN HOOK, IN PART,
# the part named here): this module's fusion / calibration quantities are
# the finished created NanoSensorFusion + NanoCalibration (manifest
# campaign Boards P-028 — CREATED-RUN at their labels, Board P-028
# CLOSED), bound by the PYTHONPATH road in the piece record: the created
# trees' parents first on PYTHONPATH, so the imports below bind the
# created trees. The quantities their created surfaces carry in this
# file — and no others — run through them and are read back at their
# sites: the echolocation beam counts and the fused map's known/unknown
# cell counts, the fingerprint fusion's present/candidate counts, and
# the node field's node counts (NanoSensorFusion: provenance_count /
# fuse_total, ResidentArray read-backs); the model digest and the
# node-field digest seals (NanoCalibration: record_seal, the SIL-10
# digest road — the same sha256 value the file's own hashlib leg read
# back, digit for digit). The float quantities (the FSPL, the phase/beat
# fusion, the coherence/kappa forms, the geometry scalars) carry no
# quantity on either library's integer surface and stand where Piece 7
# left them, at their labels, named in the piece record — they are not
# carried as hooked here. _old_grid_accuracy below is the kept-verbatim
# pre-improvement baseline, by its own declaration, and stands untouched
# whole, its beam counter included.
import nanocalibration
import nanosensorfusion

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
from nanobot_paths import NB_ROOT, PHYLLO_DIR, XRF_DIR, register_paths  # noqa: E402

register_paths()

import nanobot_plugin as NB
from engine import forward as FWD
from engine import elements as EL
from engine import inversion as INV

PHI = NB.C.PHI
PHI_INV = NB.C.PHI_INV
PHI_SQ_INV = PHI_INV * PHI_INV
C_CRIT = NB.C.C_CRIT
SOUL_SEED = 1900
GAMMA = NB.GAMMA_TRAIN

# ---------------------------------------------------------------------------
# THE ZERO-DISCIPLINE (the dynamic binary waveform)
# ---------------------------------------------------------------------------
def dynamic_binary_waveform(t: float = 0.0) -> float:
    phase = math.sin(2.0 * math.pi * 528.0 * t / PHI)
    return PHI_INV if phase >= 0.0 else PHI_SQ_INV


AUDIT = {"zeros_replaced": 0, "bare_zeros_found": 0}


def grounded(x: float, t: float = 0.0) -> float:
    if x == 0.0 or x == 0:
        AUDIT["zeros_replaced"] += 1
        return dynamic_binary_waveform(t)
    return x


# ---------------------------------------------------------------------------
# THE MODEL CACHE + THE CANONICAL DIGEST (the HTML model's data path)
#
# THE WHY: the HTML model is the sensors' picture of the room; its data path
# must be ONE call (3d-036's one coordinated body), computed once and cached
# (3d-036's deterministic metric: no repeated wall-clock work), and digested
# (the model's data digest vs the sensor run's - the self-verifying footer).
# ---------------------------------------------------------------------------
#: the HTML model's layers (the toggles; sc_room checks each layer's data)
MODEL_LAYERS = ("node_field", "mode_spectrum", "quasi_neuron", "geometry",
                "beams", "anchors", "formation", "build_volume",
                "drive_paths", "multipath")

#: the compute-once caches (the node field / the mode spectrum / the geometry /
#: the distance transform / the model). Keyed by the occupancy bytes + origin.
_CACHE: dict = {"node_field": {}, "mode_spectrum": {}, "geometry": {},
                "distance_transform": {}, "model": {}}


def clear_caches() -> None:
    """Clear the compute-once caches (the determinism/zero-audit self-tests).

    THE WHY: the self-test clears the caches so the zero-audit's substitution
    count is a FRESH computation's count (a cached read substitutes nothing);
    the determinism checks clear them so each run recomputes from the seed.
    """
    for store in _CACHE.values():
        store.clear()


def _occ_key(occ: np.ndarray, origin: tuple | None) -> tuple:
    """The cache key: the occupancy bytes + the origin (rounded to 1e-9 m)."""
    o = None if origin is None else (round(float(origin[0]), 9),
                                     round(float(origin[1]), 9))
    return (tuple(occ.shape), occ.tobytes(), o)


def _require_map(occ: np.ndarray) -> np.ndarray:
    """Refuse a missing/empty map honestly (the zero-discipline's twin).

    THE WHY: the room's layout is the field's picture; a missing or empty map
    is ABSENT, not a zeros array. The corpus speaks ABSENT, never substitutes
    (the hidden zero: a bare zeros array would be the static reading). A
    wrong-shaped map is refused with the same honesty.
    """
    if occ is None:
        raise ValueError("the map is ABSENT (None) - the room's layout is not "
                         "a bare zero; the corpus speaks ABSENT, never substitutes")
    arr = np.asarray(occ)
    if arr.size == 0:
        raise ValueError("the map is EMPTY (0 cells) - the room's layout is "
                         "ABSENT, not a zeros array (zero does not exist)")
    if arr.shape != (NX, NY):
        raise ValueError(f"the map's shape {arr.shape} is not the declared room "
                         f"{(NX, NY)} - the layout is ABSENT, never substituted")
    return arr


def _canon(obj: Any) -> str:
    """The canonical serialisation (the digest input; matches the HTML's JS).

    Every number is fixed to 6 decimals (``%.6f``) so the Python and the
    JavaScript canonical forms are byte-identical; the keys are sorted; the
    separators are the compact JSON ones. This is the model's data digest.
    """
    if isinstance(obj, dict):
        return "{" + ",".join(json.dumps(str(k), ensure_ascii=False) + ":"
                              + _canon(obj[k])
                              for k in sorted(obj, key=str)) + "}"
    if isinstance(obj, (list, tuple)):
        return "[" + ",".join(_canon(v) for v in obj) + "]"
    if isinstance(obj, bool):
        return "true" if obj else "false"
    if obj is None:
        return "null"
    if isinstance(obj, (int, float)):
        s = f"{float(obj):.6f}"
        return "0.000000" if float(s) == 0.0 else s
    return json.dumps(str(obj), ensure_ascii=False)


def model_digest(core: dict) -> str:
    """The SHA-256 of the canonical model core (the HTML's self-check).

    THE WHY: the digest binds the model's data to the sensor run; the HTML's
    footer recomputes it in JavaScript and compares (the self-verifying
    footer), and sc_room recomputes it in Python (the integrity check).
    """
    return nanocalibration.record_seal(_canon(core).encode("utf-8"))


# ---------------------------------------------------------------------------
# THE ROOM
# ---------------------------------------------------------------------------
ROOM_W, ROOM_D, CELL = 4.0, 3.0, 0.10
NX, NY = int(ROOM_W / CELL), int(ROOM_D / CELL)
ANCHORS = [(0.2, 0.2), (3.8, 0.2), (0.2, 2.8), (3.8, 2.8)]
P_FREE, P_OCC = 0.4, 0.7
L_MIN, L_MAX = -4.0, 4.0
F_MHZ = 2437.0        # the Wi-Fi channel 6
TX_DBM = 20.0
LAMBDA_C = 0.123      # the 2.4 GHz wavelength, m [DECLARED]

# ---------------------------------------------------------------------------
# THE PHI-HARMONIC ECHOLOCATION CONSTANTS (the corpus's exact constants)
# ---------------------------------------------------------------------------
C_LIGHT = 299792458.0                          # c, exact (CODATA)
F_CARRIER_HZ = F_MHZ * 1.0e6                   # the channel-6 carrier, Hz
LAMBDA_EXACT_M = C_LIGHT / F_CARRIER_HZ        # the exact carrier wavelength
GOLDEN_ANGLE_DEG = 360.0 * (1.0 - PHI_INV)     # = 360/phi^2 = 137.50776405 deg
GOLDEN_ANGLE_RAD = math.radians(GOLDEN_ANGLE_DEG)
LADDER_HZ = 528.0 * PHI ** 9                   # 40134.946166 Hz (the corpus ladder)
DWELL_S = sum(30.0 * PHI ** (-n) for n in range(6))   # 74.164 s/cycle (the phi-dwell)
CARRIER_DIM = 816                              # the 816D eigenstate carrier
#: the golden-angle rungs per anchor: 144 = Fib(12) (the golden sequence's own
#: integer); the smallest Fibonacci rung count that closes the lattice's
#: coverage gap in the declared room (the 120-rung lattice leaves 52
#: unobserved cells, one of which is a formation slot).
BEAMS_PER_ANCHOR = 144
TOF_NOISE_M = 0.02                             # the declared 2 cm range noise
FINE_PHASE_SIGMA_RAD = 0.05                    # the declared phase noise, rad
LADDER_RUNGS = 9                               # the phi-ladder rungs (528*phi^0..9)
WALL_REFLECTION_MAG = 0.2124                   # Law 840's |r_s| (the declared classical reflection)
WALL_REFLECTION_PHASE = math.pi                # the negative real r_s (the pi flip)
#: the phi-ladder beat (the carrier and its first phi-rung f0/phi): the
#: synthetic wavelength phi^2*lambda/2 = 0.161031 m (> the 0.10 m cell, so the
#: cell resolves the beat's ambiguity).
FINE_BEAT_WAVELENGTH_M = PHI * PHI * LAMBDA_EXACT_M / 2.0
#: the carrier phase's ambiguity lambda/2 = 0.061509 m (< the 0.10 m cell).
FINE_CARRIER_AMBIGUITY_M = LAMBDA_EXACT_M / 2.0
#: the fine resolutions: lambda/(4 pi) sigma and Lambda_beat/(2 pi) sigma.
FINE_CARRIER_RESOLUTION_M = (LAMBDA_EXACT_M / (4.0 * math.pi)) * FINE_PHASE_SIGMA_RAD
FINE_BEAT_RESOLUTION_M = (FINE_BEAT_WAVELENGTH_M / (2.0 * math.pi)) * FINE_PHASE_SIGMA_RAD
ROOM_DIAGONAL_M = math.hypot(ROOM_W, ROOM_D)

# ---------------------------------------------------------------------------
# THE EM EAR (the CSI sub-carrier phase / the AoA / the range) constants
# ---------------------------------------------------------------------------
#: the RSS map's ABSENT floor (dBm): a blocked or occupied cell reads the
#: floor. The floor is ABSENT, never a value (the zero-discipline's twin: the
#: corpus speaks ABSENT, never substitutes).
RSS_FLOOR_DBM = -120.0
RSS_NOISE_DB = 0.5                    # the declared RSS noise, dB
RSS_ABSENT_MARGIN_DB = 1.0            # the floor + the margin = an ABSENT read
#: the CSI beacon: the 20 MHz OFDM comb (56 teeth, 312.5 kHz) + the carrier's
#: first phi-rung. The comb span (55*312.5 kHz = 17.1875 MHz) is the
#: multi-frequency channel (Law 999); its synthetic wavelength 17.44 m > the
#: room diagonal, so the comb is unambiguous inside the room.
CSI_N_SUBCARRIERS = 56
CSI_SUBCARRIER_SPACING_HZ = 312.5e3
CSI_COMB_SPAN_HZ = (CSI_N_SUBCARRIERS - 1) * CSI_SUBCARRIER_SPACING_HZ
CSI_COMB_WAVELENGTH_M = C_LIGHT / CSI_COMB_SPAN_HZ
#: the phi-ladder beat (the carrier and its first phi-rung f0/phi): the one-way
#: synthetic wavelength phi^2*lambda = 0.322063 m (Law 249).
CSI_BEAT_WAVELENGTH_M = PHI * PHI * LAMBDA_EXACT_M
#: the CSI phase noise, rad; the phi-dwell coherent integration (4 frames)
#: folds the declared 0.05 rad to 0.025 rad (the dwell's coherent gain).
CSI_PHASE_SIGMA_RAD = 0.05
CSI_DWELL_FRAMES = 4
CSI_PHASE_SIGMA_EFF_RAD = CSI_PHASE_SIGMA_RAD / math.sqrt(CSI_DWELL_FRAMES)
#: the one-way carrier ambiguity lambda = 0.123017 m (the bot hears the beacon).
CSI_CARRIER_AMBIGUITY_M = LAMBDA_EXACT_M
#: the resolutions: lambda/(2 pi) sigma; Lambda_beat/(2 pi) sigma sqrt2; the
#: comb's least-squares slope c sigma /(2 pi df sqrt(sum(k-kbar)^2)).
CSI_CARRIER_RESOLUTION_M = (LAMBDA_EXACT_M / (2.0 * math.pi)) * CSI_PHASE_SIGMA_EFF_RAD
CSI_BEAT_RESOLUTION_M = ((CSI_BEAT_WAVELENGTH_M / (2.0 * math.pi))
                         * CSI_PHASE_SIGMA_EFF_RAD * math.sqrt(2.0))
_K = np.arange(CSI_N_SUBCARRIERS, dtype=float)
CSI_COMB_RESOLUTION_M = ((C_LIGHT / (2.0 * math.pi * CSI_SUBCARRIER_SPACING_HZ))
                         * CSI_PHASE_SIGMA_EFF_RAD
                         / math.sqrt(float(np.sum((_K - _K.mean()) ** 2))))
#: the AoA: the half-wavelength array, the declared phase noise.
AOA_PHASE_SIGMA_RAD = 0.05
#: the range tracking: the declared 2 cm range noise (the radar twin).
RANGE_NOISE_M = TOF_NOISE_M


def fspl_db(d_m: float) -> float:
    """The corpus's FSPL math: 20log10(d_km) + 20log10(f_MHz) + 32.44.

    THE WHY: the free-space path loss is the corpus's own RF propagation (the
    proof campaign carries the FSPL math; Law 712's Friis twin). The distance
    is floored at 0.01 m (the near-field guard: log10(0) is the hidden zero,
    and zero does not exist - the floor is the phi-ground's declared minimum,
    never a bare zero). The frequency is the Wi-Fi channel-6 carrier (2437 MHz).
    """
    d_eff = d_m if d_m > 0.01 else 0.01
    return (20.0 * math.log10(d_eff / 1000.0)
            + 20.0 * math.log10(F_MHZ) + 32.44)


def ground_truth() -> np.ndarray:
    """The declared room's occupancy: the border walls + the two obstacles.

    THE WHY: the ground truth is the room the ears map (the 4 x 3 m cell grid,
    the 0.10 m cell). The border is the wall (the occupied ring); the two
    blocks are the desk/bench obstacles (the occ[8:14,6:9] and occ[26:29,16:22]
    spans). The bot is a free-space agent: it cannot occupy these cells.
    """
    occ = np.zeros((NX, NY))
    occ[0, :] = 1.0; occ[-1, :] = 1.0; occ[:, 0] = 1.0; occ[:, -1] = 1.0
    occ[8:14, 6:9] = 1.0
    occ[26:29, 16:22] = 1.0
    return occ


# ---------------------------------------------------------------------------
# SENSOR 1: THE ECHOLOCATION — the phi-harmonic beam lattice, the TOF ray walk
# (the inverse sensor model), the sub-carrier PHASE fine channel, the
# first-order multi-path, and the quasi-neuron node projection.
#
# THE WHY (the corpus's own laws; never a conventional substitute):
#   * the BEAM LATTICE is the corpus's golden-angle rung structure (Law 954's
#     phased-array steering + the 3d-001 arrangement's golden angle): the beams
#     are the rungs theta_k = k * 137.50776405 deg (mod 360), not a plain 3 deg
#     grid. The golden angle = 360/phi^2 = 2*pi*(1 - 1/phi).
#   * the COARSE channel is the echo TOF -> the range -> the ray walk (Law 954's
#     steering + the declared 0.10 m cell / 2 cm noise).
#   * the FINE channel is the sub-carrier PHASE ranging (Laws 876 phase
#     velocity / 249 beat / 1013 phase retrieval / 1315+1323 phase floors): the
#     phi-ladder beat between the 2.437 GHz carrier and its first phi-rung
#     (f1 = f0/phi) has the synthetic wavelength phi^2*lambda/2 = 0.161031 m,
#     which resolves the carrier's lambda/2 = 0.061509 m ambiguity; the 0.10 m
#     cell resolves the beat's ambiguity (the cell < the beat wavelength). The
#     fine resolution is lambda/(4*pi)*sigma = 0.49 mm (the carrier phase).
#   * the MULTI-PATH is the first-order image-source reflection (Laws 862/863
#     interferometers + 840 Fresnel + 189 transport): the direct echo and the
#     one-wall-bounce echo interfere; the direct+reflected coherence is the
#     normalized |A_d + A_r e^{i phi}|^2.
#   * the QUASI-NEURON is the corpus's node-coordinate form (0033 position /
#     0027 t-coordinate): each beam's return is a node on the 816D carrier; the
#     per-node coherence is the 0033 law's C_phi(kappa) = 0.5(1-kappa) +
#     kappa*C_crit with kappa the Law-189 transport fidelity e^{-d/(phi*lambda)}.
# ---------------------------------------------------------------------------
def beam_lattice(n_beams: int = BEAMS_PER_ANCHOR) -> list[float]:
    """The phi-harmonic beam lattice: the golden-angle rungs (Law 954).

    theta_k = k * 137.50776405 deg (mod 360), k = 0..n_beams-1. The golden
    angle = 360/phi^2 = 2*pi*(1 - 1/phi) is the corpus's 3d-001 arrangement
    angle; the rungs are a low-discrepancy covering of the circle (a plain
    3 deg grid aliases; the golden rungs do not).
    """
    return [(k * GOLDEN_ANGLE_RAD) % (2.0 * math.pi) for k in range(n_beams)]


def _cell_index(x: float, y: float) -> tuple[int, int] | None:
    """The grid cell containing (x, y), or None outside the room (the bounds)."""
    ix, iy = int(x / CELL), int(y / CELL)
    if 0 <= ix < NX and 0 <= iy < NY:
        return ix, iy
    return None


def _ray_hit(true_occ: np.ndarray, ax: float, ay: float,
             theta: float) -> tuple[int, int, float, int] | None:
    """The TOF ray walk: the first occupied cell along the ray.

    Returns (ix, iy, r_true, step) with r_true = step*CELL the range to the hit
    cell's near boundary; None when the ray leaves the room before a hit. The
    walk is bounds-checked at every step (the grid edges are hard).
    """
    dx, dy = math.cos(theta), math.sin(theta)
    for step in range(1, int(ROOM_DIAGONAL_M / CELL) + 2):
        cell = _cell_index(ax + dx * step * CELL, ay + dy * step * CELL)
        if cell is None:
            return None
        ix, iy = cell
        if true_occ[ix, iy] > 0.5:
            return ix, iy, step * CELL, step
    return None


def fine_range(r_true: float, step: int, rng: np.random.Generator) -> dict:
    """The sub-carrier PHASE fine channel (Laws 876/249/1013/1315/1323).

    The coarse TOF range (the declared 2 cm noise) is fused with the phase of
    the phi-ladder beat and of the carrier:

      beat:    Lambda = phi^2*lambda/2 = 0.161031 m, r_beat in [0, Lambda),
               the 0.10 m cell resolves the beat's wrap (CELL < Lambda);
      carrier: ambiguity lambda/2 = 0.061509 m, the beat resolves the carrier's
               wrap (the beat error << lambda/2);
      fused:   r_fine = r_carrier + m*lambda/2, m from the beat.

    The fine resolution is lambda/(4*pi)*sigma = 0.49 mm (the carrier phase) /
    Lambda/(2*pi)*sigma = 1.28 mm (the beat). The zero-discipline grounds any
    exact zero on the path.
    """
    r_coarse = r_true + float(rng.normal(0.0, TOF_NOISE_M))
    dphi_beat = float(rng.normal(0.0, FINE_PHASE_SIGMA_RAD))
    dphi_carrier = float(rng.normal(0.0, FINE_PHASE_SIGMA_RAD))
    # the beat fine range in [0, Lambda_beat)
    phase_beat = (2.0 * math.pi * r_true / FINE_BEAT_WAVELENGTH_M
                  + dphi_beat) % (2.0 * math.pi)
    r_beat = (FINE_BEAT_WAVELENGTH_M / (2.0 * math.pi)) * phase_beat
    # the coarse cell resolves the beat's ambiguity (CELL < Lambda_beat)
    lo, hi = step * CELL, (step + 1) * CELL
    m = math.floor((lo - r_beat) / FINE_BEAT_WAVELENGTH_M)
    r_fine_beat = r_beat + m * FINE_BEAT_WAVELENGTH_M
    while r_fine_beat < lo:
        m += 1
        r_fine_beat = r_beat + m * FINE_BEAT_WAVELENGTH_M
    while r_fine_beat >= hi and m > -1000:
        m -= 1
        r_fine_beat = r_beat + m * FINE_BEAT_WAVELENGTH_M
    # the carrier phase; its wrap is selected by the beat
    phase_carrier = (4.0 * math.pi * r_true / LAMBDA_EXACT_M
                     + dphi_carrier) % (2.0 * math.pi)
    r_carrier = (LAMBDA_EXACT_M / (4.0 * math.pi)) * phase_carrier
    m_car = int(round((r_fine_beat - r_carrier) / FINE_CARRIER_AMBIGUITY_M))
    r_fine = r_carrier + m_car * FINE_CARRIER_AMBIGUITY_M
    return {
        "r_true_m": grounded(r_true),
        "r_coarse_m": grounded(r_coarse),
        "r_fine_m": grounded(r_fine),
        "r_err_m": grounded(abs(r_fine - r_true)),
        "phase_beat_rad": grounded(phase_beat),
        "phase_carrier_rad": grounded(phase_carrier),
        "beat_wavelength_m": FINE_BEAT_WAVELENGTH_M,
        "carrier_ambiguity_m": FINE_CARRIER_AMBIGUITY_M,
        "carrier_resolution_m": FINE_CARRIER_RESOLUTION_M,
        "beat_resolution_m": FINE_BEAT_RESOLUTION_M,
    }


def _nearest_wall(ax: float, ay: float) -> tuple[str, float]:
    """The nearest room wall (declared): the smallest perpendicular distance."""
    candidates = [(abs(ax), "x", 0.0), (abs(ax - ROOM_W), "x", ROOM_W),
                  (abs(ay), "y", 0.0), (abs(ay - ROOM_D), "y", ROOM_D)]
    _, axis, pos = min(candidates, key=lambda c: (c[0], c[1], c[2]))
    return axis, pos


def multipath_coherence(ax: float, ay: float, hx: float, hy: float,
                        r_true: float) -> dict:
    """The first-order image-source reflection (Laws 862/863 + 840 + 189).

    The direct echo A->hit->A (2 r_true) and the one-wall-bounce echo
    A->wall->hit->A (= |A'-hit| + |hit-A|, A' the anchor's image across the
    nearest wall) interfere. The direct+reflected coherence is the normalized
    |A_d + A_r e^{i phi}|^2 with A_d = e^{-r/(phi lambda)} (Law 189's
    transport), A_r = |Gamma| e^{-|A'-hit|/(phi lambda)} (Law 840's
    |r_s| = 0.2124, the pi flip), phi = 2 pi delta / lambda + pi, and
    delta = |A'-hit| - r_true the round-trip path difference.
    """
    axis, pos = _nearest_wall(ax, ay)
    if axis == "x":
        ax_i, ay_i = 2.0 * pos - ax, ay
    else:
        ax_i, ay_i = ax, 2.0 * pos - ay
    d_ref = math.hypot(ax_i - hx, ay_i - hy)
    delta = d_ref - r_true
    phase = 2.0 * math.pi * delta / LAMBDA_EXACT_M + WALL_REFLECTION_PHASE
    a_direct = math.exp(-r_true / (PHI * LAMBDA_EXACT_M))
    a_reflected = WALL_REFLECTION_MAG * math.exp(-d_ref / (PHI * LAMBDA_EXACT_M))
    combined = a_direct + a_reflected * complex(math.cos(phase), math.sin(phase))
    denom = a_direct * a_direct + a_reflected * a_reflected
    coherence = (abs(combined) ** 2 / denom) if denom > 0.0 else 0.0
    visibility = (2.0 * a_direct * a_reflected / denom) if denom > 0.0 else 0.0
    return {
        "wall": axis, "wall_pos_m": grounded(pos),
        "image_x_m": grounded(ax_i), "image_y_m": grounded(ay_i),
        "delta_m": grounded(delta),
        "phase_rad": grounded(phase % (2.0 * math.pi)),
        "a_direct": grounded(a_direct), "a_reflected": grounded(a_reflected),
        "coherence": grounded(coherence), "visibility": grounded(visibility),
        "law": "862/863 (the two-arm interferometer) + 840 (Fresnel) + 189 (transport)",
    }


def quasi_neuron_node(r_true: float, beam_index: int, t_s: float) -> dict:
    """The quasi-neuron node (the corpus's 0033 position / 0027 t-coordinate).

    Each beam's return is a node on the 816D carrier. The node's coupling is
    the Law-189 transport fidelity kappa = e^{-r/(phi lambda)}; the per-node
    coherence is the 0033 law's C_phi(kappa) = 0.5(1-kappa) + kappa*C_crit.
    The node coordinate is the 0033 representative instance
    sin(r / phi^(2i/768)) * cos(2*pi*528*r/1024) * C_phi; the t-coordinate is
    the 0027 instance T * e^{-C_crit/c^2} * TEMPORAL_LOCK (TEMPORAL_LOCK is
    ABSENT in the corpus -> declared 1.0). The full 816D basis is ABSENT; the
    scalar carrier glyph is the projection (spoken, never invented).
    """
    kappa = math.exp(-r_true / (PHI * LAMBDA_EXACT_M))
    coherence = 0.5 * (1.0 - kappa) + kappa * C_CRIT
    node = (math.sin(r_true / PHI ** (2.0 * beam_index / 768.0))
            * math.cos(2.0 * math.pi * 528.0 * r_true / 1024.0) * coherence)
    t_coord = t_s * math.exp(-C_CRIT / (C_LIGHT ** 2)) * 1.0
    return {
        "kappa": grounded(kappa), "coherence": grounded(coherence),
        "node_coordinate": grounded(node), "t_coordinate": grounded(t_coord),
        "above_c_crit": bool(coherence > C_CRIT),
        "law": "0033 (position) / 0027 (t-coordinate) / 189 (the kappa)",
    }


def sense_echolocation(true_occ: np.ndarray, rng: np.random.Generator | None,
                       seed: int = SOUL_SEED,
                       use_fine: bool = True) -> tuple[np.ndarray, int]:
    """The echolocation map (the public signature, unchanged).

    The phi-harmonic beam lattice (the golden-angle rungs) + the TOF ray walk +
    the inverse sensor model; the sub-carrier PHASE fine channel when
    ``use_fine`` (the default). Returns (occupancy, beams) exactly as the
    consumers unpack it.
    """
    if rng is None:
        rng = np.random.default_rng(seed)
    logodds = np.zeros((NX, NY))
    beam_marks = []
    for ax, ay in ANCHORS:
        for theta in beam_lattice():
            hit = _ray_hit(true_occ, ax, ay, theta)
            if hit is None:
                continue
            ix, iy, r_true, step = hit
            if use_fine:
                n_steps = max(1, int(round(fine_range(r_true, step, rng)["r_fine_m"] / CELL)))
            else:
                r_coarse = r_true + float(rng.normal(0.0, TOF_NOISE_M))
                n_steps = max(1, int(r_coarse / CELL))
            for s in range(1, n_steps + 1):
                cell = _cell_index(ax + math.cos(theta) * s * CELL,
                                   ay + math.sin(theta) * s * CELL)
                if cell is None:
                    break
                if s < n_steps:
                    logodds[cell] += math.log(P_FREE / (1.0 - P_FREE))
                else:
                    logodds[cell] += math.log(P_OCC / (1.0 - P_OCC))
            logodds[:] = np.clip(logodds, L_MIN, L_MAX)
            beam_marks.append(1)
    return 1.0 / (1.0 + np.exp(-logodds)), \
        nanosensorfusion.provenance_count(beam_marks)


def _mean(rows: list[dict], key: str) -> float:
    return float(sum(r[key] for r in rows) / len(rows)) if rows else 0.0


def sense_echolocation_report(true_occ: np.ndarray,
                              rng: np.random.Generator | None,
                              seed: int = SOUL_SEED) -> dict:
    """The full echolocation report: the map + the channels + the coherence.

    The map is the same as ``sense_echolocation(true_occ, rng)`` at the same
    seed (the determinism self-test asserts it). The report carries the coarse
    and fine channels, the multi-path, and the quasi-neuron nodes.
    """
    if rng is None:
        rng = np.random.default_rng(seed)
    logodds = np.zeros((NX, NY))
    beam_marks = []
    fine_rows, mp_rows, qn_rows = [], [], []
    for ax, ay in ANCHORS:
        for k, theta in enumerate(beam_lattice()):
            hit = _ray_hit(true_occ, ax, ay, theta)
            if hit is None:
                continue
            ix, iy, r_true, step = hit
            fr = fine_range(r_true, step, rng)
            hx, hy = (ix + 0.5) * CELL, (iy + 0.5) * CELL
            mp = multipath_coherence(ax, ay, hx, hy, r_true)
            qn = quasi_neuron_node(r_true, k, 2.0 * r_true / C_LIGHT)
            fine_rows.append(fr)
            mp_rows.append(mp)
            qn_rows.append(qn)
            n_steps = max(1, int(round(fr["r_fine_m"] / CELL)))
            for s in range(1, n_steps + 1):
                cell = _cell_index(ax + math.cos(theta) * s * CELL,
                                   ay + math.sin(theta) * s * CELL)
                if cell is None:
                    break
                if s < n_steps:
                    logodds[cell] += math.log(P_FREE / (1.0 - P_FREE))
                else:
                    logodds[cell] += math.log(P_OCC / (1.0 - P_OCC))
            logodds[:] = np.clip(logodds, L_MIN, L_MAX)
            beam_marks.append(1)
    occ = 1.0 / (1.0 + np.exp(-logodds))
    known = ~((occ > 0.45) & (occ < 0.55))
    acc = float(((occ > 0.5) == (true_occ > 0.5))[known].mean())
    errs = [r["r_err_m"] for r in fine_rows]
    return {
        "beams": nanosensorfusion.provenance_count(beam_marks),
        "beams_per_anchor": BEAMS_PER_ANCHOR,
        "accuracy": acc,
        "known_cells": nanosensorfusion.fuse_total(
            [int(v) for v in known.ravel()]),
        "unknown_cells": nanosensorfusion.fuse_total(
            [int(v) for v in (~known).ravel()]),
        "map_shape": [NX, NY],
        "lattice": {
            "golden_angle_deg": GOLDEN_ANGLE_DEG,
            "golden_angle_rad": GOLDEN_ANGLE_RAD,
            "ladder_hz": LADDER_HZ,
            "dwell_s": DWELL_S,
            "law": "954 (phased-array steering) + the 3d-001 golden angle",
        },
        "coarse": {
            "range_resolution_m": CELL,
            "range_noise_m": TOF_NOISE_M,
            "law": "954 (the TOF ray walk) + the inverse sensor model",
        },
        "fine": {
            "ladder_rungs": LADDER_RUNGS,
            "carrier_wavelength_m": LAMBDA_EXACT_M,
            "carrier_ambiguity_m": FINE_CARRIER_AMBIGUITY_M,
            "carrier_resolution_m": FINE_CARRIER_RESOLUTION_M,
            "beat_wavelength_m": FINE_BEAT_WAVELENGTH_M,
            "beat_resolution_m": FINE_BEAT_RESOLUTION_M,
            "phase_sigma_rad": FINE_PHASE_SIGMA_RAD,
            "mean_err_m": _mean(fine_rows, "r_err_m"),
            "max_err_m": float(max(errs)) if errs else 0.0,
            "ambiguity_resolved_by": ("the 0.10 m coarse cell (< the beat "
                                      "wavelength 0.161031 m) resolves the "
                                      "beat's wrap; the beat resolves the "
                                      "carrier's 0.061509 m wrap"),
            "law": "876 (phase velocity) / 249 (beat) / 1013 (phase retrieval) "
                   "/ 1315+1323 (the phase floors)",
        },
        "multipath": {
            "mean_coherence": _mean(mp_rows, "coherence"),
            "min_coherence": float(min(r["coherence"] for r in mp_rows)) if mp_rows else 0.0,
            "max_coherence": float(max(r["coherence"] for r in mp_rows)) if mp_rows else 0.0,
            "mean_visibility": _mean(mp_rows, "visibility"),
            "mean_delta_m": _mean(mp_rows, "delta_m"),
            "reflection_mag": WALL_REFLECTION_MAG,
            "reflection_phase_rad": WALL_REFLECTION_PHASE,
            "law": "862/863 (the two-arm interferometer) + 840 (Fresnel) + 189",
        },
        "quasi_neuron": {
            "mean_coherence": _mean(qn_rows, "coherence"),
            "min_coherence": float(min(r["coherence"] for r in qn_rows)) if qn_rows else 0.0,
            "max_coherence": float(max(r["coherence"] for r in qn_rows)) if qn_rows else 0.0,
            "mean_kappa": _mean(qn_rows, "kappa"),
            "max_kappa": float(max(r["kappa"] for r in qn_rows)) if qn_rows else 0.0,
            "mean_node_coordinate": _mean(qn_rows, "node_coordinate"),
            "node_coordinate_range": [
                float(min(r["node_coordinate"] for r in qn_rows)) if qn_rows else 0.0,
                float(max(r["node_coordinate"] for r in qn_rows)) if qn_rows else 0.0],
            "mean_t_coordinate": _mean(qn_rows, "t_coordinate"),
            "fraction_above_c_crit": (float(sum(1 for r in qn_rows if r["above_c_crit"])
                                            / len(qn_rows)) if qn_rows else 0.0),
            "carrier_dim": CARRIER_DIM,
            "basis": "ABSENT (the corpus's 0033 scalar carrier glyph is the projection)",
            "law": "0033 (position) / 0027 (t-coordinate) / 189 (the kappa)",
        },
        "zero_discipline": {
            "grounds_substituted": AUDIT["zeros_replaced"],
            "bare_zeros": AUDIT["bare_zeros_found"],
        },
    }


# ---------------------------------------------------------------------------
# SENSOR 2: THE RADIO MAP (the CSI's twin) + THE CSI SUB-CARRIER PHASE EAR
# ---------------------------------------------------------------------------
def _los_blocked(true_occ: np.ndarray, ax: float, ay: float,
                 px: float, py: float) -> bool:
    """The line-of-sight walk anchor -> (px, py): True when an occupied cell is
    crossed (the declared 0.10 m cell; the grid edges are hard).

    THE WHY: the shadow model - the RSS map's ABSENT cells are the rooms the
    direct path cannot reach (the corpus's transport, Law 189/206).
    """
    d = math.hypot(px - ax, py - ay)
    n_steps = int(d / CELL)
    for s in range(1, n_steps):
        sx = ax + (px - ax) * s / n_steps
        sy = ay + (py - ay) * s / n_steps
        ix, iy = int(sx / CELL), int(sy / CELL)
        if 0 <= ix < NX and 0 <= iy < NY and true_occ[ix, iy] > 0.5:
            return True
    return False


def sense_radio_map(true_occ: np.ndarray, rng: np.random.Generator) -> dict:
    """Each anchor's RSS grid: the FSPL to the cell, blocked by the occupied.

    THE WHY: the RSS map is the corpus's RF propagation (the FSPL, Law 712's
    Friis twin) walked over the occupancy grid. A cell is ABSENT (the floor)
    when it is occupied (the bot cannot be there) or when the line of sight to
    the anchor crosses an occupied cell (the shadow). The declared RSS noise is
    0.5 dB. The floor is ABSENT, never a value.
    """
    maps = {}
    for ai, (ax, ay) in enumerate(ANCHORS):
        rss = np.full((NX, NY), RSS_FLOOR_DBM)
        for ix in range(NX):
            for iy in range(NY):
                if (true_occ[ix, iy] > 0.5
                        and (ix, iy) != (int(ax / CELL), int(ay / CELL))):
                    continue
                d = math.hypot((ix + .5) * CELL - ax, (iy + .5) * CELL - ay)
                if d < 0.05:
                    continue
                if _los_blocked(true_occ, ax, ay,
                                (ix + .5) * CELL, (iy + .5) * CELL):
                    continue
                rss[ix, iy] = (TX_DBM - fspl_db(d)
                               + float(rng.normal(0.0, RSS_NOISE_DB)))
        maps[f"anchor{ai}"] = rss
    return maps


def _free_cells(rss_maps: dict) -> list[tuple[int, int]]:
    """The free volume: a cell the bot can occupy (at least one anchor reads it
    above the ABSENT floor). A cell all of whose anchors read the floor is the
    room's edge/obstacle or a full shadow - not a bot position.
    """
    cells = []
    for ix in range(NX):
        for iy in range(NY):
            if any(rss_maps[f"anchor{a}"][ix, iy]
                   > RSS_FLOOR_DBM + RSS_ABSENT_MARGIN_DB
                   for a in range(len(ANCHORS))):
                cells.append((ix, iy))
    return cells


def fingerprint_fix_report(rss_maps: dict, heard: dict,
                           csi_fix: dict | None = None) -> dict:
    """The rich fingerprint fix (the ABSENT discipline + the mesh coherence).

    THE WHY (the corpus's laws; never a conventional substitute):
      * the RSS floor (-120 dBm) is ABSENT, never a value (the zero-
        discipline's twin). The heard vector's absent anchors are MASKED, not
        scored.
      * the candidate set is the FREE VOLUME (the cells at least one anchor
        reads): the bot is a free-space agent; the room's edge/obstacle cells
        are not positions.
      * the score is the MULTI-ANCHOR COHERENCE (Law 205's bridge <A|B>, the
        degenerate reading of the transport-weighted squared residual): the
        present anchors' residuals, each weighted by the Law-189 transport
        fidelity e^{-d/(phi lambda)} at the candidate cell. This is the field-
        internet mesh relay: the anchors are the mesh, the bot hears the mesh's
        coherence, not four independent numbers.
      * THE CORNER-SNAP (R-09/R-15): when the heard vector is all-ABSENT (the
        bot's cell is shadowed from every anchor), the RSS channel is blind.
        The old metric tied among the 172 all-floor cells and the scan order
        snapped to the (0.05, 0.05) corner (3.19-3.41 m off). The corpus's
        resolution: the RSS fix is declared ABSENT and the CSI PHASE channel
        (the coherent channel, not the RSS floor) carries the position - the
        `csi_fix` (the multilaterated per-subcarrier phase fix).
    """
    present = [a for a in range(len(ANCHORS))
               if heard[f"anchor{a}"] > RSS_FLOOR_DBM + RSS_ABSENT_MARGIN_DB]
    candidates = _free_cells(rss_maps)
    if not present:
        if csi_fix is not None:
            return {"fix_cell": (int(csi_fix["fix_cell"][0]),
                                 int(csi_fix["fix_cell"][1])),
                    "fix_xy_m": csi_fix["fix_xy_m"],
                    "err_m": csi_fix["err_m"], "err_rss_db": None,
                    "ambiguous": True, "channel": "csi_phase",
                    "n_present": nanosensorfusion.provenance_count(present),
                    "n_candidates": nanosensorfusion.provenance_count(candidates),
                    "law": "189/205 (the mesh) + 876/249/999 (the phase channel)"}
        return {"fix_cell": None, "fix_xy_m": None, "err_m": ROOM_DIAGONAL_M,
                "err_rss_db": None, "ambiguous": True, "channel": "absent",
                "n_present": nanosensorfusion.provenance_count(present),
                "n_candidates": nanosensorfusion.provenance_count(candidates),
                "law": "the RSS channel is ABSENT (the floor is not a value)"}
    best, best_err = None, float("inf")
    for (ix, iy) in candidates:
        err = 0.0
        wsum = 0.0
        for a in present:
            ax, ay = ANCHORS[a]
            d = math.hypot((ix + .5) * CELL - ax, (iy + .5) * CELL - ay)
            w = math.exp(-d / (PHI * LAMBDA_EXACT_M))
            err += w * (rss_maps[f"anchor{a}"][ix, iy] - heard[f"anchor{a}"]) ** 2
            wsum += w
        err = err / wsum if wsum > 0.0 else 0.0
        if err < best_err:
            best_err, best = err, (ix, iy)
    # the honest position-error bound: the cell quantisation (the RMS of the
    # uniform cell) - the fix IS a cell; the dB residual is reported, never
    # mislabelled as metres (R-15).
    return {"fix_cell": best,
            "fix_xy_m": ((best[0] + .5) * CELL, (best[1] + .5) * CELL),
            "err_m": CELL / math.sqrt(12.0),
            "err_rss_db": math.sqrt(best_err), "ambiguous": False,
            "channel": "rss_map",
            "n_present": nanosensorfusion.provenance_count(present),
            "n_candidates": nanosensorfusion.provenance_count(candidates),
            "law": "189 (the transport fidelity) + 205 (the mesh bridge)"}


def fingerprint_fix(rss_maps: dict, heard: dict,
                   csi_fix: dict | None = None) -> tuple[tuple[int, int] | None, float]:
    """A bot hearing the 4 RSS values: the fix cell + the honest error bound.

    Returns ((ix, iy), err_m): the fix cell and the position-error bound in
    METRES (the cell quantisation; the RSS residual in dB is carried in
    ``fingerprint_fix_report``, never mislabelled as metres - R-15). When the
    heard vector is all-ABSENT the RSS channel is blind and the ``csi_fix``
    (the CSI phase channel's multilaterated fix) carries the position.
    """
    rep = fingerprint_fix_report(rss_maps, heard, csi_fix)
    return rep["fix_cell"], rep["err_m"]


# ---------------------------------------------------------------------------
# SENSOR 2b: THE CSI SUB-CARRIER PHASE EAR (the EM ear's own fine channel)
# ---------------------------------------------------------------------------
#: the comb tooth that carries the carrier (f_k = f0 + (k - 27)*df)
CSI_CARRIER_INDEX = CSI_N_SUBCARRIERS // 2 - 1


def _unwrap_phase(phases: np.ndarray) -> np.ndarray:
    """The phase unwrap: the cumulative sum of the wrapped adjacent differences.

    THE WHY: the comb's adjacent step 2*pi*df*tau << pi in the declared room
    (the largest range 5 m gives 0.033 rad), so the unwrap is exact (Law 1013's
    phase retrieval).
    """
    out = np.empty_like(phases)
    out[0] = phases[0]
    for k in range(1, len(phases)):
        step = (phases[k] - phases[k - 1] + math.pi) % (2.0 * math.pi) - math.pi
        out[k] = out[k - 1] + step
    return out


def csi_phase_range(d_true: float, rng: np.random.Generator) -> dict:
    """The CSI sub-carrier phase fine channel (Laws 876/249/999/1013/1315/1323).

    THE WHY: the bot HEARS the anchor's beacon, so the phase is one-way,
    phi_k = 2*pi*f_k*d/c. Each channel is periodic; the corpus's hierarchy
    (each channel's error < the next channel's half-ambiguity) resolves it:
      * the CARRIER tooth (Law 876's phase velocity): the fine range modulo
        lambda = 0.123017 m, the resolution lambda/(2*pi)*sigma = 0.49 mm;
      * the PHI-LADDER BEAT (Law 249; the carrier and its first phi-rung
        f0/phi): the synthetic wavelength phi^2*lambda = 0.322063 m, the
        resolution 1.81 mm -> resolves the carrier's lambda wrap;
      * the MULTI-FREQUENCY COMB (Law 999; the 56-teeth ramp, the least-squares
        slope): the synthetic wavelength c/(55*df) = 17.44 m (> the room
        diagonal), the resolution 31.6 mm -> resolves the beat's wrap.
    The retrieval is the OTF phase retrieval (Law 1013) with the phase floors
    (Laws 1315/1323): the honest error is the carrier's, and the wrap margins
    are the beat's/comb's resolutions. The zero-discipline grounds any exact
    zero on the path.
    """
    sigma = CSI_PHASE_SIGMA_EFF_RAD
    tau = d_true / C_LIGHT
    k = np.arange(CSI_N_SUBCARRIERS, dtype=float)
    f = F_CARRIER_HZ + (k - CSI_CARRIER_INDEX) * CSI_SUBCARRIER_SPACING_HZ
    phases = ((2.0 * math.pi * f * tau
               + rng.normal(0.0, sigma, CSI_N_SUBCARRIERS)) % (2.0 * math.pi))
    # the phi-ladder rung f0/phi (the corpus's ladder; the beat's second tone)
    f_rung = F_CARRIER_HZ / PHI
    phase_rung = ((2.0 * math.pi * f_rung * tau
                   + float(rng.normal(0.0, sigma))) % (2.0 * math.pi))
    # the comb ramp (Law 999): the least-squares slope of the unwrapped phases
    u = _unwrap_phase(phases)
    slope = float(np.sum((k - k.mean()) * (u - u.mean()))
                 / np.sum((k - k.mean()) ** 2))
    r_comb = (slope / (2.0 * math.pi * CSI_SUBCARRIER_SPACING_HZ)) * C_LIGHT
    # the carrier tooth (Law 876)
    r_carrier = (LAMBDA_EXACT_M / (2.0 * math.pi)) * float(phases[CSI_CARRIER_INDEX])
    # the phi-ladder beat (Law 249)
    phase_beat = (float(phases[CSI_CARRIER_INDEX]) - phase_rung) % (2.0 * math.pi)
    r_beat = (CSI_BEAT_WAVELENGTH_M / (2.0 * math.pi)) * phase_beat
    # the nested fusion: coarse -> mid -> fine (each selects the next's wrap)
    r = r_comb
    r = r_beat + int(round((r - r_beat) / CSI_BEAT_WAVELENGTH_M)) * CSI_BEAT_WAVELENGTH_M
    r = (r_carrier + int(round((r - r_carrier) / CSI_CARRIER_AMBIGUITY_M))
         * CSI_CARRIER_AMBIGUITY_M)
    return {
        "d_true_m": grounded(d_true),
        "r_comb_m": grounded(r_comb),
        "r_beat_m": grounded(r_beat),
        "r_carrier_m": grounded(r_carrier),
        "r_fine_m": grounded(r),
        "r_err_m": grounded(abs(r - d_true)),
        "phase_carrier_rad": grounded(float(phases[CSI_CARRIER_INDEX])),
        "phase_beat_rad": grounded(phase_beat),
        "phase_rung_rad": grounded(phase_rung),
        "carrier_ambiguity_m": CSI_CARRIER_AMBIGUITY_M,
        "beat_wavelength_m": CSI_BEAT_WAVELENGTH_M,
        "comb_wavelength_m": CSI_COMB_WAVELENGTH_M,
        "carrier_resolution_m": CSI_CARRIER_RESOLUTION_M,
        "beat_resolution_m": CSI_BEAT_RESOLUTION_M,
        "comb_resolution_m": CSI_COMB_RESOLUTION_M,
    }


def _multilaterate(anchors: list[tuple[float, float]], ranges: list[float],
                    origin: tuple[float, float]) -> tuple[float, float]:
    """The anchors' ranges -> the position (the least-squares Gauss-Newton).

    THE WHY: the radar twin's position fix (the corpus's range model). The
    Jacobian is the unit vector to each anchor; the step solves J dx = b. The
    near-field guard (1e-9 m) replaces the hidden zero at the anchor itself.
    """
    x, y = origin
    for _ in range(60):
        J, b = [], []
        for (ax, ay), ri in zip(anchors, ranges):
            d = math.hypot(x - ax, y - ay)
            d_eff = d if d > 1e-9 else 1e-9
            J.append([(x - ax) / d_eff, (y - ay) / d_eff])
            b.append(ri - d)
        dx, dy = np.linalg.lstsq(np.array(J), np.array(b), rcond=None)[0]
        x += float(dx)
        y += float(dy)
        if abs(dx) + abs(dy) < 1e-12:
            break
    return x, y


def sense_csi_phase(true_pos: tuple[float, float], rng: np.random.Generator,
                     origin: tuple[float, float] | None = None) -> dict:
    """The CSI sub-carrier phase ear: the per-anchor fine range + the fix.

    THE WHY: the bot hears each anchor's beacon (the 56-tooth comb + the
    carrier's phi-rung); the per-subcarrier phase -> the per-anchor fine range
    (``csi_phase_range``); the 4 anchors' fine ranges -> the multilaterated
    position (the radar twin's least squares). This is the EM ear's fine
    channel - the disambiguator of the RSS fingerprint's corner-snap (R-09/R-15):
    the phase is a coherent channel, not the RSS floor.
    """
    if origin is None:
        origin = (ROOM_W / 2.0, ROOM_D / 2.0)
    rows = []
    for ax, ay in ANCHORS:
        d = math.hypot(true_pos[0] - ax, true_pos[1] - ay)
        r = csi_phase_range(d, rng)
        r["anchor"] = (ax, ay)
        rows.append(r)
    ranges = [r["r_fine_m"] for r in rows]
    fx, fy = _multilaterate(ANCHORS, ranges, origin)
    # the geometric dilution of the fix: the position error / the range error
    J = []
    for ax, ay in ANCHORS:
        d = math.hypot(fx - ax, fy - ay)
        d_eff = d if d > 1e-9 else 1e-9
        J.append([(fx - ax) / d_eff, (fy - ay) / d_eff])
    try:
        cov = np.linalg.inv(np.array(J).T @ np.array(J))
        gdop = math.sqrt(float(np.trace(cov)))
    except np.linalg.LinAlgError:
        gdop = float("inf")
    err_m = CSI_CARRIER_RESOLUTION_M * gdop
    return {
        "fix_xy_m": (fx, fy),
        "fix_cell": (int(fx / CELL), int(fy / CELL)),
        "err_m": grounded(err_m),
        "err_true_m": grounded(math.hypot(fx - true_pos[0], fy - true_pos[1])),
        "gdop": grounded(gdop),
        "true_pos_m": (grounded(true_pos[0]), grounded(true_pos[1])),
        "ranges": rows,
        "n_subcarriers": CSI_N_SUBCARRIERS,
        "carrier_ambiguity_m": CSI_CARRIER_AMBIGUITY_M,
        "beat_wavelength_m": CSI_BEAT_WAVELENGTH_M,
        "comb_wavelength_m": CSI_COMB_WAVELENGTH_M,
        "carrier_resolution_m": CSI_CARRIER_RESOLUTION_M,
        "beat_resolution_m": CSI_BEAT_RESOLUTION_M,
        "comb_resolution_m": CSI_COMB_RESOLUTION_M,
        "mean_range_err_m": _mean(rows, "r_err_m"),
        "max_range_err_m": float(max(r["r_err_m"] for r in rows)),
        "law": "876 (phase velocity) / 249 (beat) / 999 (comb) / "
               "1013 (phase retrieval) / 1315+1323 (the phase floors)",
    }


# ---------------------------------------------------------------------------
# SENSOR 3: THE RANGE TRACKING (the radar's twin)
# ---------------------------------------------------------------------------
def sense_range_tracking(anchor: tuple[float, float],
                         bot_pos: tuple[float, float],
                         bot_prev: tuple[float, float],
                         dt_s: float = 1.0,
                         rng: np.random.Generator | None = None) -> dict:
    """The successive pings: the range change confirms the approach.

    THE WHY: the radar twin (Law 954's steering + Law 955's Doppler). The range
    is the Euclidean distance anchor -> bot; the declared 2 cm range noise (the
    TOF noise) is added; the closing rate is the range change over the ping
    interval; the Doppler shift is Law 955's 2*f0*v*cos(theta)/c (the closing
    rate is the radial velocity; positive = approaching). The zero-discipline
    grounds any exact zero on the path.
    """
    if rng is None:
        rng = np.random.default_rng(SOUL_SEED)
    d_now = math.hypot(bot_pos[0] - anchor[0], bot_pos[1] - anchor[1])
    d_prev = math.hypot(bot_prev[0] - anchor[0], bot_prev[1] - anchor[1])
    r_now = d_now + float(rng.normal(0.0, RANGE_NOISE_M))
    r_prev = d_prev + float(rng.normal(0.0, RANGE_NOISE_M))
    delta = r_prev - r_now
    rate = delta / dt_s if dt_s > 0.0 else 0.0
    tof_us = 2.0 * d_now / C_LIGHT * 1e6
    f_doppler_hz = 2.0 * F_CARRIER_HZ * (rate / C_LIGHT)
    return {"range_m": grounded(r_now), "range_true_m": grounded(d_now),
            "closing": bool(delta > 0.0), "tof_us": grounded(tof_us),
            "range_delta_m": grounded(delta),
            "closing_rate_m_s": grounded(rate),
            "doppler_hz": grounded(f_doppler_hz),
            "range_noise_m": RANGE_NOISE_M,
            "law": "954 (the steering) + 955 (the Doppler) + the declared 2 cm noise"}


# ---------------------------------------------------------------------------
# SENSOR 4: THE ANGLE-OF-ARRIVAL (the 3D ultrasonic's twin)
# ---------------------------------------------------------------------------
def sense_aoa(true_bearing_rad: float, n_ant: int = 4,
              rng: np.random.Generator | None = None) -> dict:
    """The MIMO array's phase ramp -> the echo's bearing (Laws 954/713/714).

    THE WHY: the phased-array law (954): the phase ramp between the adjacent
    antennas is d_phi = 2*pi*(d_ant/lambda)*sin(theta); the estimate inverts
    it. The array's directivity (Law 714) and gain (Law 713) are the pattern's
    coherence concentration (the phi-ground floors). The declared phase noise
    gives the honest bearing bound. The half-wavelength array's GRATING
    AMBIGUITY (the bearing wraps outside +/-90 deg) is a declared model limit,
    spoken - never silently substituted.
    """
    if rng is None:
        rng = np.random.default_rng(SOUL_SEED)
    d_ant = LAMBDA_EXACT_M / 2.0
    noise = float(rng.normal(0.0, AOA_PHASE_SIGMA_RAD))
    d_phi = (2.0 * math.pi * d_ant * math.sin(true_bearing_rad)
             / LAMBDA_EXACT_M + noise)
    sin_est = d_phi * LAMBDA_EXACT_M / (2.0 * math.pi * d_ant)
    sin_est = max(-1.0, min(1.0, sin_est))
    est = math.asin(sin_est)
    # the honest bound (3 sigma): d(theta) = d(phi) / (2*pi*(d_ant/lambda)*cos(theta))
    denom = 2.0 * math.pi * (d_ant / LAMBDA_EXACT_M) * math.cos(true_bearing_rad)
    bound = abs(3.0 * AOA_PHASE_SIGMA_RAD / denom) if denom != 0.0 else float("inf")
    # the array's directivity (Law 714) and gain (Law 713): the uniform linear
    # array's classical D = 2*n_ant; the gain carries the phi-ground loss floor.
    directivity = 2.0 * float(n_ant)
    gain = directivity * PHI_INV
    #: the half-wavelength linear array's field of view: the phase ramp
    #: d_phi = pi*sin(theta) is not invertible outside +/-90 deg (the grating
    #: ambiguity; the mirror theta <-> 180-theta). THE DECLARED MODEL LIMIT.
    fov_deg = 90.0
    grating_deg = math.degrees(math.asin(min(1.0, LAMBDA_EXACT_M / (2.0 * d_ant))))
    true_deg = math.degrees(true_bearing_rad)
    in_fov = abs(true_deg) <= fov_deg
    return {"bearing_true_deg": true_deg,
            "bearing_est_deg": math.degrees(est),
            "err_deg": abs(math.degrees(est - true_bearing_rad)),
            "err_bound_deg": math.degrees(bound),
            "n_ant": int(n_ant), "d_ant_m": d_ant,
            "directivity": grounded(directivity),
            "gain": grounded(gain),
            "fov_deg": fov_deg, "in_fov": bool(in_fov),
            "grating_ambiguity_deg": grounded(grating_deg),
            "golden_angle_deg": GOLDEN_ANGLE_DEG,
            "phase_sigma_rad": AOA_PHASE_SIGMA_RAD,
            "law": "954 (phased-array steering) + 713 (gain) + 714 (directivity); "
                   "the +/-90 deg field of view is the declared grating limit"}


# ---------------------------------------------------------------------------
# THE ROOM MAPPING + THE GEOMETRY TOOLS
# (the node field, the mode spectrum, the quasi-neuron location, the geometry)
#
# THE WHY (the corpus's own laws; never a conventional substitute):
#   * the NODE FIELD is the corpus's 0033 position law made spatial: every
#     cell of the occupancy grid is a NODE on the 816D carrier, carrying the
#     3d-001 phi-address (the golden-angle index, the sqrt-radial rank, the
#     phi-ladder rung) and the 0033 node coordinate. The room's layout is a
#     NODE FIELD, not a bitmap.
#   * the MODE SPECTRUM is the corpus's cavity law (724) on the room's own
#     dimensions: f_{mnp} = (c/2)*sqrt((m/2Lx)^2 + (n/2Ly)^2 + (p/2Lz)^2).
#     The room's dimensions are READ BACK from the fundamental modes
#     (Lx = c/(4 f_100), Ly = c/(4 f_010)) - the frequency -> the geometry.
#     The phi-motion (724/185) breathes every mode; the Schumann cavity (787)
#     is the Earth-scale analogue; 0112 is the dimensional-frequency carrier.
#   * the QUASI-NEURON LOCATION is the node field + the CSI phase ear
#     (876/249/999) + the AoA (954) + the range tracking (955): the bot's
#     position is a quasi-neuron state (0033/0027) on the field, with the
#     per-node coherence C_phi(kappa) and the layout's meaning (the room
#     feature the node sits on).
#   * the GEOMETRY is the free volume's shape (the centroid, the clearance
#     disc = the largest inscribed disc, the medial axis), the obstacles'
#     extents, and the 3d-001 golden-angle arrangement of the formation slots
#     ON the free volume (the coordination 3d-036).
# ---------------------------------------------------------------------------
ROOM_H_M = 2.4                     # the declared room height [DECLARED]
MODE_INDEX_MAX = 3                 # the mode indices m, n, p in 0..3
MODE_COUNT = 12                    # the reported lowest modes
CAVITY_GROUND_RATIO = 0.1          # the 724 law's f_ground = f/10 [DECLARED]
SCHUMANN_F1_HZ = 10.592937260527627  # the 787 law's Earth-cavity f1 [DECLARED]
SLOT_RADIUS_M = 0.50               # the formation's golden-spiral radius [DECLARED]
SLOT_PRIMITIVE_RADIUS_M = 0.06 * SLOT_RADIUS_M   # 3d-001's fixed primitive [DECLARED]


def _cell_centre(ix: int, iy: int) -> tuple[float, float]:
    """The cell's centre in metres (the declared 0.10 m cell)."""
    return ((ix + 0.5) * CELL, (iy + 0.5) * CELL)


def _occupied_components(occ: np.ndarray) -> list[tuple[str, list[tuple[int, int]]]]:
    """The occupied cells' connected components (4-neighbour), labelled.

    THE WHY: the layout's meaning (which room feature a node sits on). The
    component touching the border is the WALL; the interior components are the
    declared obstacles (the desk, the bench), labelled by the declared span
    order (the lowest min-x first). The components are the room's own
    structure, read from the map - never a hardcoded span.
    """
    seen = np.zeros((NX, NY), dtype=bool)
    comps = []
    for ix in range(NX):
        for iy in range(NY):
            if occ[ix, iy] > 0.5 and not seen[ix, iy]:
                stack = [(ix, iy)]
                seen[ix, iy] = True
                comp = []
                while stack:
                    cx, cy = stack.pop()
                    comp.append((cx, cy))
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = cx + dx, cy + dy
                        if (0 <= nx < NX and 0 <= ny < NY
                                and not seen[nx, ny] and occ[nx, ny] > 0.5):
                            seen[nx, ny] = True
                            stack.append((nx, ny))
                comps.append(comp)
    wall, interior = [], []
    for comp in comps:
        if any(x == 0 or y == 0 or x == NX - 1 or y == NY - 1 for x, y in comp):
            wall.append(comp)
        else:
            interior.append(comp)
    interior.sort(key=lambda c: (min(x for x, _ in c), min(y for _, y in c)))
    labelled = [("wall", comp) for comp in wall]
    names = ("desk", "bench", "obstacle_3", "obstacle_4")
    for i, comp in enumerate(interior):
        labelled.append((names[i] if i < len(names) else f"obstacle_{i + 1}", comp))
    return labelled


def free_volume_cells(occ: np.ndarray, thresh: float = 0.35) -> list[tuple[int, int]]:
    """The mapped free volume: the interior cells the ears read as free.

    THE WHY: the build volume is the free space the echolocation resolved
    (the inverse sensor model's p_free); the border ring and the obstacles are
    not bot positions. The 0.35 threshold is the declared free reading (the
    occupancy 0.5 is the unknown; 0.35 is the free side of it).
    """
    return [(ix, iy) for ix in range(1, NX - 1) for iy in range(1, NY - 1)
            if occ[ix, iy] < thresh]


def free_volume_centroid(occ: np.ndarray, thresh: float = 0.35) -> tuple[float, float, int]:
    """The free volume's centroid (the build origin; from the map, not hardcoded).

    Returns (x_m, y_m, n_cells): the cell-index mean mapped back to metres by
    the cell-centre convention. When the free volume is empty the centroid is
    ABSENT - the phi-ground is returned, never a bare zero (the zero-
    discipline).
    """
    cells = free_volume_cells(occ, thresh)
    if not cells:
        return (PHI_INV, PHI_SQ_INV, 0)
    cx = sum(ix for ix, _ in cells) / len(cells)
    cy = sum(iy for _, iy in cells) / len(cells)
    return ((cx + 0.5) * CELL, (cy + 0.5) * CELL, len(cells))


def nearest_node(nf: dict, x: float, y: float) -> dict:
    """The node of the field nearest to (x, y) (the Euclidean nearest)."""
    return min(nf["nodes"],
               key=lambda n: (n["x"] - x) ** 2 + (n["y"] - y) ** 2)


#: the golden-angle rung lattice (the 954 phased-array rungs), vectorised
_GOLDEN_RUNGS = np.array([(k * GOLDEN_ANGLE_RAD) % (2.0 * math.pi)
                          for k in range(BEAMS_PER_ANCHOR)])


def golden_index(theta: float) -> int:
    """The nearest golden-angle rung index k in [0, BEAMS_PER_ANCHOR).

    THE WHY: the golden angle is the most irrational angle; the rungs
    k*GA mod 2pi are the low-discrepancy lattice (the three-gap theorem).
    A node's angular address is the NEAREST rung (the circular distance is
    minimised) - not theta/GA, which is not an integer address (2pi/GA =
    phi^2 is irrational). The index is the 3d-001 arrangement's angular face.
    """
    d = np.abs((float(theta) - _GOLDEN_RUNGS + math.pi) % (2.0 * math.pi) - math.pi)
    return int(np.argmin(d))


def golden_indices(thetas: np.ndarray) -> np.ndarray:
    """The vectorised nearest-rung indices for an array of angles."""
    d = np.abs((np.asarray(thetas, dtype=float)[:, None] - _GOLDEN_RUNGS[None, :]
                + math.pi) % (2.0 * math.pi) - math.pi)
    return np.argmin(d, axis=1)


def _node_field_compute(occ: np.ndarray, origin: tuple | None = None) -> dict:
    """The node field's computation (the cached ``node_field``'s body).

    THE WHY (the corpus's own laws; never a conventional substitute):
      * every cell of the occupancy grid is a NODE on the 816D carrier; the
        layout is a node field, not a bitmap (0033's position law made
        spatial). The node coordinate is the 0033 representative instance
        ``sin(position / PHI**(2*i/768)) * cos(2*pi*528*position/1024) * C``
        with ``position`` the node's radius from the field's origin.
      * the PHI-ADDRESS is the 3d-001 arrangement's three faces:
        - the GOLDEN-ANGLE index k = round(theta/GA) mod 144 (the 954 rungs);
        - the SQRT-RADIAL rank m (the equal-area address r^2 ~ (m+1/2)/N);
        - the PHI-LADDER rung n = 9 - log_phi(r) and f = 528*phi^n, so the
          dimensional ladder's invariant f*r = 528*phi^9 = 40134.946166 is
          conserved at every node (2394).
      * the per-node COHERENCE is the 0033 law's C_phi(kappa) =
        0.5*(1-kappa) + kappa*C_crit with kappa the Law-189 transport fidelity
        e^{-r/(phi lambda)}.
      * the FEATURE is the layout's meaning: the wall / the desk / the bench /
        the free volume (the occupied components).
    The full 816D basis is ABSENT; the scalar carrier glyph is the projection
    (spoken, never invented). The zero-discipline grounds every exact zero.
    """
    labels = {}
    for lab, comp in _occupied_components(occ):
        for cell in comp:
            labels[cell] = lab
    if origin is None:
        origin = free_volume_centroid(occ)[:2]
    ox, oy = origin
    raw = []
    for ix in range(NX):
        for iy in range(NY):
            x, y = _cell_centre(ix, iy)
            r = math.hypot(x - ox, y - oy)
            theta = math.atan2(y - oy, x - ox) % (2.0 * math.pi)
            raw.append((r, theta, ix, iy, x, y))
    order = sorted(range(len(raw)), key=lambda i: (raw[i][0], raw[i][1]))
    rank = [0] * len(raw)
    for m, i in enumerate(order):
        rank[i] = m
    ks = golden_indices(np.array([raw[i][1] for i in range(len(raw))]))
    nodes, inv_err = [], 0.0
    for i, (r, theta, ix, iy, x, y) in enumerate(raw):
        k = int(ks[i])
        m = rank[i]
        rho = math.sqrt((m + 0.5) / len(raw))
        r_eff = r if r > CELL * 0.5 else CELL * 0.5
        rung = LADDER_RUNGS - math.log(r_eff, PHI)
        freq = LADDER_HZ / r_eff
        inv_err = max(inv_err, abs(freq * r_eff - LADDER_HZ) / LADDER_HZ)
        kappa = math.exp(-r / (PHI * LAMBDA_EXACT_M))
        coh = 0.5 * (1.0 - kappa) + kappa * C_CRIT
        node = (math.sin(r / PHI ** (2.0 * k / 768.0))
                * math.cos(2.0 * math.pi * 528.0 * r / 1024.0) * coh)
        t_coord = DWELL_S * math.exp(-C_CRIT / (C_LIGHT ** 2)) * 1.0
        nodes.append({
            "ix": ix, "iy": iy, "x": grounded(x), "y": grounded(y),
            "r_m": grounded(r), "theta_rad": grounded(theta),
            "golden_index": k, "radial_rank": m,
            "radial_norm": grounded(rho),
            "ladder_rung": grounded(rung), "freq_hz": grounded(freq),
            "node_coordinate": grounded(node),
            "t_coordinate": grounded(t_coord),
            "kappa": grounded(kappa), "coherence": grounded(coh),
            "above_c_crit": bool(coh > C_CRIT),
            "feature": labels.get((ix, iy), "free"),
        })
    free_nodes = [n for n in nodes if occ[n["ix"], n["iy"]] <= 0.5]
    occupied_nodes = [n for n in nodes if occ[n["ix"], n["iy"]] > 0.5]
    feats = {}
    for n in nodes:
        feats[n["feature"]] = feats.get(n["feature"], 0) + 1
    wsum = sum(n["coherence"] for n in free_nodes)
    if wsum > 0.0:
        fcx = sum(n["coherence"] * n["x"] for n in free_nodes) / wsum
        fcy = sum(n["coherence"] * n["y"] for n in free_nodes) / wsum
    else:
        fcx, fcy = PHI_INV, PHI_SQ_INV
    blob = "|".join(
        f'{n["ix"]},{n["iy"]},{n["r_m"]:.9f},{n["golden_index"]},'
        f'{n["ladder_rung"]:.6f},{n["node_coordinate"]:.9f},{n["feature"]}'
        for n in nodes)
    digest = nanocalibration.record_seal(blob.encode("utf-8"))
    cohs = [n["coherence"] for n in nodes]
    return {
        "n_nodes": nanosensorfusion.provenance_count(nodes),
        "n_free": nanosensorfusion.provenance_count(free_nodes),
        "n_occupied": nanosensorfusion.provenance_count(occupied_nodes),
        "origin_m": [grounded(ox), grounded(oy)],
        "features": feats,
        "addresses": {
            "golden_angle_deg": GOLDEN_ANGLE_DEG,
            "rungs_per_anchor": BEAMS_PER_ANCHOR,
            "golden_coverage": grounded(len({n["golden_index"] for n in nodes})
                                        / BEAMS_PER_ANCHOR),
            "ladder_hz": LADDER_HZ,
            "ladder_invariant_rel_err": grounded(inv_err),
            "rung_min": grounded(min(n["ladder_rung"] for n in nodes)),
            "rung_max": grounded(max(n["ladder_rung"] for n in nodes)),
            "freq_min_hz": grounded(min(n["freq_hz"] for n in nodes)),
            "freq_max_hz": grounded(max(n["freq_hz"] for n in nodes)),
            "mean_coherence": grounded(sum(cohs) / len(cohs)),
            "min_coherence": grounded(min(cohs)),
            "max_coherence": grounded(max(cohs)),
            "mean_node_coordinate": grounded(sum(n["node_coordinate"]
                                                 for n in nodes) / len(nodes)),
            "mean_t_coordinate": grounded(sum(n["t_coordinate"]
                                              for n in nodes) / len(nodes)),
            "fraction_above_c_crit": grounded(sum(1 for n in nodes
                                                  if n["above_c_crit"]) / len(nodes)),
            "c_crit_wake_radius_m": grounded(-PHI * LAMBDA_EXACT_M * math.log(
                1.0 - 1e-3 / (C_CRIT - 0.5))),
            "coherence_centre_m": [grounded(fcx), grounded(fcy)],
        },
        "nodes": nodes,
        "digest": digest,
        "status": "VERIFIED (the node-field cardinality, the golden coverage, "
                  "the 2394 ladder invariant and the coherence range are "
                  "asserted by the self-test's checks 31-34)",
        "law": "0033 (position) / 0027 (t-coordinate) / 189 (the kappa) / "
               "3d-001 (the phi-address) / 2394 (the ladder)",
    }


def node_field(occ: np.ndarray, origin: tuple | None = None) -> dict:
    """The room's layout as a NODE FIELD (the corpus's 0033 position law).

    THE WHY: the layout is a node field, not a bitmap; the model's geometry,
    slots and location each read it, so it is computed ONCE and cached by the
    occupancy bytes + the origin (3d-036's one coordinated body). The full law
    map is in ``_node_field_compute``. A missing/empty map is refused honestly
    by ``_require_map`` (ABSENT, never a zeros array).
    """
    arr = _require_map(occ)
    key = _occ_key(arr, origin)
    hit = _CACHE["node_field"].get(key)
    if hit is None:
        hit = _node_field_compute(arr, origin)
        _CACHE["node_field"][key] = hit
    return hit


def cavity_frequency_phi(f_hz: float, kappa: float,
                         ground_ratio: float = CAVITY_GROUND_RATIO) -> float:
    """The cavity mode's phi-motion (the corpus's 724 form; the 185 breath).

    f_phi(kappa) = f*(1 + kappa*(phi-1)) + kappa*phi^-1*(f*ground_ratio).
    At kappa=0 the classical cavity frequency is exact (the degenerate
    proof); at kappa=1 the mode breathes with the coherence. The ground ratio
    0.1 is the corpus's 724 sim's declared f_ground = f/10.
    """
    return (f_hz * (1.0 + kappa * (PHI - 1.0))
            + kappa * PHI_INV * (f_hz * ground_ratio))


def _room_mode_spectrum_compute(room_w: float = ROOM_W, room_d: float = ROOM_D,
                                room_h: float = ROOM_H_M,
                                mode_count: int = MODE_COUNT) -> dict:
    """The mode spectrum's computation (the cached ``room_mode_spectrum``).

    THE WHY: the room is a rectangular cavity; the corpus's 724 classical
    statement is f_{mnp} = (c/2)*sqrt((m/2Lx)^2 + (n/2Ly)^2 + (p/2Lz)^2).
    The (0,0,0) mode is the hidden zero -> ABSENT (never enumerated; zero does
    not exist). The room's dimensions are READ BACK from the fundamental
    modes: Lx = c/(4 f_100), Ly = c/(4 f_010), Lz = c/(4 f_001) - the
    frequency -> the geometry. The phi-motion (724/185) breathes every mode;
    the Schumann cavity (787) is the Earth-scale analogue; 0112 is the
    dimensional-frequency carrier.
    """
    modes = []
    for m in range(MODE_INDEX_MAX + 1):
        for n in range(MODE_INDEX_MAX + 1):
            for p in range(MODE_INDEX_MAX + 1):
                if m == 0 and n == 0 and p == 0:
                    continue    # the (0,0,0) mode is the hidden zero: ABSENT
                f = (C_LIGHT / 2.0) * math.sqrt(
                    (m / (2.0 * room_w)) ** 2
                    + (n / (2.0 * room_d)) ** 2
                    + (p / (2.0 * room_h)) ** 2)
                modes.append((f, m, n, p))
    modes.sort(key=lambda t: t[0])

    def at(m: int, n: int, p: int) -> float | None:
        for f, mm, nn, pp in modes:
            if (mm, nn, pp) == (m, n, p):
                return f
        return None

    f100, f010, f001 = at(1, 0, 0), at(0, 1, 0), at(0, 0, 1)
    lx_read = C_LIGHT / (4.0 * f100)
    ly_read = C_LIGHT / (4.0 * f010)
    lz_read = C_LIGHT / (4.0 * f001)
    rows = []
    for f, m, n, p in modes[:mode_count]:
        rows.append({
            "m": m, "n": n, "p": p,
            "f_hz": grounded(f),
            "ladder_rung": grounded(math.log(f / 528.0, PHI)),
            "f_phi_k0_hz": grounded(cavity_frequency_phi(f, 0.0)),
            "f_phi_k1_hz": grounded(cavity_frequency_phi(f, 1.0)),
        })
    return {
        "room_m": [room_w, room_d, room_h],
        "c_m_s": C_LIGHT,
        "n_modes": len(modes),
        "modes": rows,
        "fundamentals": {"f100_hz": grounded(f100), "f010_hz": grounded(f010),
                         "f001_hz": grounded(f001)},
        "dimensional_readout": {
            "Lx_m": grounded(lx_read), "Ly_m": grounded(ly_read),
            "Lz_m": grounded(lz_read),
            "Lx_declared_m": room_w, "Ly_declared_m": room_d,
            "Lz_declared_m": room_h,
            "Lx_err_m": grounded(abs(lx_read - room_w)),
            "Ly_err_m": grounded(abs(ly_read - room_d)),
            "Lz_err_m": grounded(abs(lz_read - room_h)),
            "Lx_ratio": grounded(lx_read / room_w),
            "Ly_ratio": grounded(ly_read / room_d),
            "Lz_ratio": grounded(lz_read / room_h),
            "aspect_read": grounded(lx_read / ly_read),
            "aspect_declared": grounded(room_w / room_d),
            "aspect_phi_deviation": grounded(abs(lx_read / ly_read - PHI) / PHI),
            "law": "724 (the cavity) -> the frequency reads the geometry",
        },
        "phi_motion": {"kappa": 1.0, "ground_ratio": CAVITY_GROUND_RATIO,
                       "law": "724/185 (the phi-rate breath)"},
        "schumann_analogue": {"f1_hz": SCHUMANN_F1_HZ, "law": "787",
                              "room_to_earth_ratio": grounded(f100 / SCHUMANN_F1_HZ)},
        "dimensional_frequency_law": {
            "law": "0112",
            "instance": "laplacian(PHI**PHI) * cos(dimensional_frequency * t) * 29",
            "carrier_glyph_at_dwell": grounded(29.0 * math.cos(f100 * DWELL_S))},
        "law": "724 (the cavity) / 188 (resonance) / 787 (the Schumann twin) / "
               "185 (the phi-rate) / 0112 (the dimensional frequency)",
    }


def room_mode_spectrum(room_w: float = ROOM_W, room_d: float = ROOM_D,
                       room_h: float = ROOM_H_M,
                       mode_count: int = MODE_COUNT) -> dict:
    """The room's standing-wave mode spectrum (the corpus's cavity law 724).

    THE WHY: the spectrum is the room's own vibration read on its dimensions;
    it is a pure function of the declared dimensions, so it is computed ONCE
    and cached (3d-036's deterministic metric). The full law map is in
    ``_room_mode_spectrum_compute``.
    """
    key = (round(float(room_w), 9), round(float(room_d), 9),
           round(float(room_h), 9), int(mode_count))
    hit = _CACHE["mode_spectrum"].get(key)
    if hit is None:
        hit = _room_mode_spectrum_compute(room_w, room_d, room_h, mode_count)
        _CACHE["mode_spectrum"][key] = hit
    return hit


def _distance_transform_compute(occ: np.ndarray) -> np.ndarray:
    """The EDT's computation (the cached ``_distance_transform``).

    THE WHY: the clearance disc / the medial axis are the free volume's shape
    (the largest inscribed disc = the medial axis's maximal ridge). The
    distance is exact, not a chamfer surrogate: the corpus's geometry is
    exact. The occupied cells' own distance is the hidden zero -> ABSENT (the
    array's 0.0 there is never reported as a reading).
    """
    occ_cells = [(ix, iy) for ix in range(NX) for iy in range(NY)
                 if occ[ix, iy] > 0.5]
    edt = np.zeros((NX, NY))
    for ix in range(NX):
        x = (ix + 0.5) * CELL
        for iy in range(NY):
            if occ[ix, iy] > 0.5:
                continue
            y = (iy + 0.5) * CELL
            edt[ix, iy] = min(math.hypot(x - (jx + 0.5) * CELL,
                                         y - (jy + 0.5) * CELL)
                              for jx, jy in occ_cells)
    return edt


def _distance_transform(occ: np.ndarray) -> np.ndarray:
    """The exact Euclidean distance transform (cached by the occupancy bytes).

    THE WHY: the EDT is the free volume's shape (the clearance disc / the
    medial axis); the geometry and the location each read it, so it is
    computed ONCE and cached. A missing/empty map is refused honestly.
    """
    arr = _require_map(occ)
    key = (tuple(arr.shape), arr.tobytes())
    hit = _CACHE["distance_transform"].get(key)
    if hit is None:
        hit = _distance_transform_compute(arr)
        _CACHE["distance_transform"][key] = hit
    return hit


def formation_slots(origin: tuple[float, float], occ: np.ndarray, n: int = 8,
                    radius: float = SLOT_RADIUS_M) -> list[dict]:
    """The 3d-001 golden-angle formation slots ON the free volume.

    THE WHY: the arrangement law (3d-001) - a_i = i*GA (the golden angle,
    137.50776405 deg), r_i = sqrt((i+1/2)/n)*R (the sqrt-radial equal-area
    law), s_i = phi^-(i mod 3) (the phi-ladder sizing). The ideal slot is
    snapped to the NEAREST FREE CELL (the bot is a free-space agent; a slot
    in an obstacle is not a position - the 3d-036 coordination: the slots are
    placed ON the free volume). Each slot carries its node address from the
    node field (the golden index, the ladder rung, the coherence, the feature).
    """
    nf = node_field(occ, origin)
    free = [(ix, iy) for ix in range(NX) for iy in range(NY)
            if occ[ix, iy] < 0.5]
    slots = []
    for i in range(n):
        r = math.sqrt((i + 0.5) / n) * radius
        a = i * GOLDEN_ANGLE_RAD
        x = origin[0] + r * math.cos(a)
        y = origin[1] + r * math.sin(a)
        ix, iy = min(free, key=lambda c: (
            _cell_centre(c[0], c[1])[0] - x) ** 2
            + (_cell_centre(c[0], c[1])[1] - y) ** 2)
        sx, sy = _cell_centre(ix, iy)
        node = nearest_node(nf, x, y)
        slots.append({
            "i": i,
            "golden_angle_deg": grounded(math.degrees(a % (2.0 * math.pi))),
            "radius_m": grounded(r),
            "ladder_scale": grounded(PHI ** (-(i % 3))),
            "ideal_xy_m": [grounded(x), grounded(y)],
            "cell": [ix, iy],
            "xy_m": [grounded(sx), grounded(sy)],
            "snap_err_m": grounded(math.hypot(sx - x, sy - y)),
            "free": bool(occ[ix, iy] < 0.5),
            "node_golden_index": node["golden_index"],
            "node_ladder_rung": node["ladder_rung"],
            "node_coherence": node["coherence"],
            "feature": node["feature"],
        })
    return slots


def _slot_lattice_metrics(slots: list[dict]) -> dict:
    """The slot lattice's coherence metrics (the 3d-001 measurables).

    THE WHY: the arrangement law's own measurables - the nearest-neighbour
    distance CV (the packing uniformity), the NN-direction entropy (0 =
    anisotropic, 1 = isotropic), the radial CV (the sqrt-radial law), and the
    overlap count at the fixed primitive radius 0.06*R.
    """
    pts = [(s["ideal_xy_m"][0], s["ideal_xy_m"][1]) for s in slots]
    n = len(pts)
    nn = [min(math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])
               for j in range(n) if j != i) for i in range(n)]
    mean_nn = sum(nn) / n
    nn_cv = math.sqrt(sum((d - mean_nn) ** 2 for d in nn) / n) / mean_nn
    dirs = []
    for i in range(n):
        j = min((j for j in range(n) if j != i),
                key=lambda j: math.hypot(pts[i][0] - pts[j][0],
                                         pts[i][1] - pts[j][1]))
        ang = math.atan2(pts[j][1] - pts[i][1], pts[j][0] - pts[i][0])
        dirs.append(int((ang % (2.0 * math.pi)) / (2.0 * math.pi) * 8.0) % 8)
    counts = [dirs.count(k) for k in range(8)]
    ent = -sum((c / n) * math.log(c / n) for c in counts if c > 0)
    dir_ent = ent / math.log(8.0) if ent > 0.0 else PHI_INV
    radii = [s["radius_m"] for s in slots]
    mean_r = sum(radii) / n
    radial_cv = math.sqrt(sum((r - mean_r) ** 2 for r in radii) / n) / mean_r
    rp = SLOT_PRIMITIVE_RADIUS_M
    overlap = sum(1 for i in range(n) for j in range(i + 1, n)
                  if math.hypot(pts[i][0] - pts[j][0],
                                pts[i][1] - pts[j][1]) < 2.0 * rp)
    return {"nn_mean_m": grounded(mean_nn), "nn_min_m": grounded(min(nn)),
            "nn_cv": grounded(nn_cv), "direction_entropy": grounded(dir_ent),
            "radial_cv": grounded(radial_cv), "overlap_count": int(overlap),
            "primitive_radius_m": grounded(rp),
            "law": "3d-001 (the arrangement's measurables)"}


def _room_geometry_compute(occ: np.ndarray, n_slots: int = 8,
                           origin: tuple | None = None) -> dict:
    """The geometry's computation (the cached ``room_geometry``).

    THE WHY: the geometry extraction reads the free volume's shape from the
    map - the centroid (the build origin), the clearance disc (the largest
    inscribed disc = the medial axis's maximal ridge), the medial axis (the
    EDT's local maxima), the obstacles' extents (the connected components),
    and the 3d-001 golden-angle slot lattice ON the free volume. The
    layout's phi-proportions are reported against the corpus's own constants
    (phi, C_crit's sub-critical ground 0.5). ``origin`` defaults to the free
    volume's own centroid; passing the ears' mapped origin centres the whole
    geometry at the build origin (from the map, not hardcoded).
    """
    comps = _occupied_components(occ)
    labels = {cell: lab for lab, comp in comps for cell in comp}
    cells = free_volume_cells(occ)
    if origin is None:
        ox, oy, nfree = free_volume_centroid(occ)
    else:
        ox, oy, nfree = origin[0], origin[1], len(cells)
    edt = _distance_transform(occ)
    best = max(cells, key=lambda c: edt[c[0], c[1]])
    max_edt = float(edt[best[0], best[1]])
    disc_radius = max_edt - CELL / 2.0
    medial = []
    for (ix, iy) in cells:
        d = float(edt[ix, iy])
        if d <= 0.0:
            continue
        if all(not (0 <= ix + dx < NX and 0 <= iy + dy < NY)
               or edt[ix + dx, iy + dy] <= d
               for dx in (-1, 0, 1) for dy in (-1, 0, 1)
               if not (dx == 0 and dy == 0)):
            medial.append((ix, iy, d))
    obstacles = []
    for lab, comp in comps:
        xs = [x for x, _ in comp]
        ys = [y for _, y in comp]
        cx = sum(xs) / len(comp)
        cy = sum(ys) / len(comp)
        obstacles.append({
            "label": lab, "cells": len(comp),
            "span_cells": [max(xs) - min(xs) + 1, max(ys) - min(ys) + 1],
            "span_m": [grounded((max(xs) - min(xs) + 1) * CELL),
                       grounded((max(ys) - min(ys) + 1) * CELL)],
            "area_m2": grounded(len(comp) * CELL * CELL),
            "centroid_m": [grounded((cx + 0.5) * CELL),
                           grounded((cy + 0.5) * CELL)],
        })
    slots = formation_slots((ox, oy), occ, n=n_slots)
    lattice = _slot_lattice_metrics(slots)
    free_area = nfree * CELL * CELL
    props = {
        "room_aspect": grounded(ROOM_W / ROOM_D),
        "room_aspect_phi_deviation": grounded(abs(ROOM_W / ROOM_D - PHI) / PHI),
        "room_aspect_2": grounded(ROOM_D / ROOM_H_M),
        "room_aspect_2_phi_deviation": grounded(abs(ROOM_D / ROOM_H_M - PHI) / PHI),
        "free_area_fraction": grounded(free_area / (ROOM_W * ROOM_D)),
        "disc_to_half_diagonal": grounded(disc_radius / (ROOM_DIAGONAL_M / 2.0)),
        "disc_to_room_width": grounded(disc_radius / ROOM_W),
        "centroid_offset_from_centre_m": grounded(math.hypot(
            ox - ROOM_W / 2.0, oy - ROOM_D / 2.0)),
        "centroid_offset_to_half_width": grounded(math.hypot(
            ox - ROOM_W / 2.0, oy - ROOM_D / 2.0) / (ROOM_W / 2.0)),
        "obstacle_area_ratio": grounded(max(
            o["area_m2"] for o in obstacles if o["label"] != "wall")
            / min(o["area_m2"] for o in obstacles if o["label"] != "wall")),
        "obstacle_span_aspect": grounded(sum(
            o["span_m"][0] / o["span_m"][1]
            for o in obstacles if o["label"] != "wall")
            / max(1, sum(1 for o in obstacles if o["label"] != "wall"))),
    }
    return {
        "room_m": [ROOM_W, ROOM_D, ROOM_H_M],
        "free": {"cells": nfree, "area_m2": grounded(free_area),
                 "centroid_m": [grounded(ox), grounded(oy)],
                 "radius_m": grounded(math.sqrt(free_area / math.pi))},
        "clearance": {
            "max_edt_m": grounded(max_edt),
            "disc_radius_m": grounded(disc_radius),
            "disc_cell": [best[0], best[1]],
            "disc_feature": labels.get(best, "free"),
            "medial_count": len(medial),
            "medial_top": [{"cell": [ix, iy], "edt_m": grounded(d)}
                           for ix, iy, d in sorted(medial,
                                                    key=lambda t: -t[2])[:5]],
            "law": "the largest inscribed disc = the medial axis's maximal ridge"},
        "obstacles": obstacles,
        "slots": slots,
        "slot_lattice": lattice,
        "proportions": props,
        "labels": {f"{ix},{iy}": lab for (ix, iy), lab in labels.items()},
        "law": "3d-001 (the arrangement) / 3d-036 (the coordination) / "
               "184 (the self-similarity)",
    }


def room_geometry(occ: np.ndarray, n_slots: int = 8,
                  origin: tuple | None = None) -> dict:
    """The free volume's shape + the obstacles' extents + the slot lattice.

    THE WHY: the geometry is the free volume's shape read from the map (the
    centroid, the clearance disc = the medial axis's maximal ridge, the
    medial axis, the obstacles, the 3d-001 slots); the model reads it whole, so
    it is computed ONCE and cached by the occupancy bytes + the origin. The
    full law map is in ``_room_geometry_compute``. A missing/empty map is
    refused honestly.
    """
    arr = _require_map(occ)
    key = _occ_key(arr, origin) + (int(n_slots),)
    hit = _CACHE["geometry"].get(key)
    if hit is None:
        hit = _room_geometry_compute(arr, n_slots, origin)
        _CACHE["geometry"][key] = hit
    return hit


def sense_node_location(true_pos: tuple[float, float],
                        rng: np.random.Generator, origin: tuple[float, float] | None = None,
                        occ: np.ndarray | None = None) -> dict:
    """The bot's position as a QUASI-NEURON state on the node field.

    THE WHY: the node field (0033/0027/2394) + the CSI sub-carrier phase ear
    (876/249/999) + the AoA (954) + the range tracking (955) -> the bot's node:
    its phi-address (the golden index, the ladder rung, the frequency), its
    per-node coherence C_phi(kappa), its 0033 node coordinate, its 0027
    t-coordinate, and the layout's meaning (the room feature the node sits on
    + the clearance at the node). The CSI phase channel is the coherent
    primary fix (the disambiguator of the RSS corner-snap); the AoA and the
    range tracking corroborate it.
    """
    if occ is None:
        occ = ground_truth()
    nf = node_field(occ, origin)
    if origin is None:
        origin = nf["origin_m"]
    geo = room_geometry(occ, origin=origin)
    csi = sense_csi_phase(true_pos, rng, origin=origin)
    aoa_rows = []
    for ax, ay in ANCHORS:
        bearing = math.atan2(ay - true_pos[1], ax - true_pos[0])
        aoa_rows.append(sense_aoa(bearing, rng=rng))
    prev = (true_pos[0] + 0.05, true_pos[1] + 0.04)
    rt_rows = [sense_range_tracking((ax, ay), true_pos, prev, rng=rng)
               for ax, ay in ANCHORS]
    fx, fy = csi["fix_xy_m"]
    node = nearest_node(nf, fx, fy)
    clearance = float(_distance_transform(occ)[node["ix"], node["iy"]])
    # the nearest occupied cell's feature (the layout's meaning)
    occ_cells = [(ix, iy) for ix in range(NX) for iy in range(NY)
                 if occ[ix, iy] > 0.5]
    nix, niy = min(occ_cells, key=lambda c: (
        _cell_centre(c[0], c[1])[0] - node["x"]) ** 2
        + (_cell_centre(c[0], c[1])[1] - node["y"]) ** 2)
    nearest_feature = geo["labels"][f"{nix},{niy}"]
    fcx, fcy = nf["addresses"]["coherence_centre_m"]
    return {
        "true_pos_m": [grounded(true_pos[0]), grounded(true_pos[1])],
        "fix_xy_m": [grounded(fx), grounded(fy)],
        "fix_err_m": csi["err_true_m"],
        "fix_bound_m": csi["err_m"],
        "channels": {
            "csi_phase": {"fix_xy_m": [grounded(v) for v in csi["fix_xy_m"]],
                          "err_true_m": csi["err_true_m"],
                          "gdop": csi["gdop"]},
            "aoa_deg": [a["bearing_est_deg"] for a in aoa_rows],
            "range_m": [r["range_m"] for r in rt_rows],
        },
        "node": node,
        "quasi_neuron": {
            "node_coordinate": node["node_coordinate"],
            "t_coordinate": node["t_coordinate"],
            "kappa": node["kappa"],
            "coherence": node["coherence"],
            "above_c_crit": node["above_c_crit"],
            "golden_index": node["golden_index"],
            "radial_rank": node["radial_rank"],
            "ladder_rung": node["ladder_rung"],
            "freq_hz": node["freq_hz"],
        },
        "layout_meaning": {
            "feature": node["feature"],
            "nearest_feature": nearest_feature,
            "clearance_m": grounded(clearance),
            "disc_radius_m": geo["clearance"]["disc_radius_m"],
            "field_centre_m": [fcx, fcy],
            "fix_to_field_centre_m": grounded(math.hypot(fx - fcx, fy - fcy)),
        },
        "law": "0033/0027 (the node) + 189 (the kappa) + 876/249/999 (the "
               "phase) + 954 (the AoA) + 955 (the range)",
    }


def mapping_report(occ: np.ndarray | None = None, true_pos: tuple[float, float] = (2.0, 1.5),
                   rng: np.random.Generator | None = None,
                   origin: tuple[float, float] | None = None) -> dict:
    """The bundled room-mapping report (the node field + the modes + the
    geometry + the quasi-neuron location).

    THE WHY: the one call that reads the room's layout through the frequencies
    and the geometry - the node field (0033/3d-001), the mode spectrum
    (724/787/185/0112), the geometry (the centroid, the clearance disc, the
    medial axis, the obstacles, the slots), and the bot's quasi-neuron state.
    ``origin`` centres the field/geometry (the ears' mapped build origin).
    """
    if occ is None:
        occ = ground_truth()
    if rng is None:
        rng = np.random.default_rng(SOUL_SEED)
    nf = node_field(occ, origin)
    modes = room_mode_spectrum()
    geo = room_geometry(occ, origin=origin)
    loc = sense_node_location(true_pos, rng, origin=nf["origin_m"], occ=occ)
    return {"node_field": nf, "mode_spectrum": modes, "geometry": geo,
            "location": loc}


# ---------------------------------------------------------------------------
# THE HTML MODEL'S DATA PATH (the one call; the layers; the digest)
#
# THE WHY: the model is the sensors' picture of the room - the node field
# (0033/0027/3d-001), the mode spectrum (724/0112/185), the quasi-neuron
# location (0033/0027 + the CSI/AoA/range channels), the geometry (the free
# volume, the medial disc, the obstacles, the 3d-001 slots), and the sensor
# overlays (the beam lattice, the anchors, the drive paths, the multi-path).
# It is ONE coordinated body (3d-036), computed once and cached, and digested
# so the HTML's footer and sc_room can verify it against the sensor run.
# ---------------------------------------------------------------------------
#: the endmember marker colours (the formation layer's identity)
FORMATION_COLORS = {"TiO2": 0xe8e8f0, "ZnO": 0x7fd4ff, "Ag": 0xd0d0d8,
                    "CeO2": 0xffd27f, "Au": 0xffd700, "Fe3O4": 0x8a6a4a,
                    "Si": 0x9aa7ff, "TiAgAu": 0xe8d5a0}


def _round(obj: Any, nd: int = 6) -> Any:
    """Recursively round the floats (the digest's fixed-precision canonical)."""
    if isinstance(obj, dict):
        return {k: _round(v, nd) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_round(v, nd) for v in obj]
    if isinstance(obj, bool) or obj is None:
        return obj
    if isinstance(obj, (int, float)):
        v = float(obj)
        r = round(v, nd)
        # a tiny value rounds to the display zero - keep the true value (the
        # canonical form still floors it; zero does not exist, even here)
        return v if (r == 0.0 and v != 0.0) else r
    return obj


def drive_paths(formation: list[dict], rss_maps: dict,
                seed: int = SOUL_SEED) -> list[list[list[float]]]:
    """The bot's drive paths: the start (the CSI phase fix's demo) -> each slot.

    THE WHY: the drive is the coupling x the bridge decay (189/205) verified by
    the range tracking (954/955); the CSI phase channel disambiguates the RSS
    fingerprint's corner-snap (876/249/999). The path is the sensor run's own
    trajectory (deterministic at the seed).
    """
    paths = []
    for f in formation:
        sx, sy = f["x"] + 0.5, f["y"] + 0.4
        heard = {f"anchor{ai}": rss_maps[f"anchor{ai}"][int(sx / CELL),
                                                      int(sy / CELL)]
                 for ai in range(len(ANCHORS))}
        csi = sense_csi_phase((sx, sy), np.random.default_rng(seed))
        (fix_ix, fix_iy), _ = fingerprint_fix(rss_maps, heard, csi_fix=csi)
        x, y = (fix_ix + 0.5) * CELL, (fix_iy + 0.5) * CELL
        pts = [[x, y]]
        prev = (sx, sy)
        for _ in range(300):
            d = math.hypot(f["x"] - x, f["y"] - y)
            if d < 0.02:
                break
            sense_range_tracking(ANCHORS[0], (x, y), prev)
            prev = (x, y)
            bridge = math.exp(-d / (PHI * 0.30))
            v = f["kappa"] * bridge * 0.10
            x += v * (f["x"] - x) / d
            y += v * (f["y"] - y) / d
            pts.append([x, y])
        paths.append(pts)
    return paths


def model_data(occ: np.ndarray | None = None, true_pos: tuple = (2.0, 1.5),
               seed: int = SOUL_SEED, recipe: dict | None = None,
               use_cache: bool = True) -> dict:
    """The HTML model's data path: the room as the sensors understand it.

    THE WHY (the corpus's own laws; never a conventional substitute):
      * the MAP is the echolocation's inverse sensor model (954 + the golden
       -angle rung lattice); the ACCURACY is against the declared room;
      * the NODE FIELD is the 0033/0027 position law made spatial, with the
        3d-001 phi-address (the golden index, the sqrt-radial rank, the
        phi-ladder rung) and the 189 transport kappa; every one of the 1200
        cells is a node, with the room's own feature (wall/desk/bench/free);
      * the MODE SPECTRUM is the cavity law 724 on the room's dimensions; the
        DIMENSIONAL READOUT reads Lx/Ly/Lz back from the fundamentals (the
        frequency -> the geometry); the phi-motion (724/185) breathes each mode;
      * the QUASI-NEURON LOCATION is the CSI phase ear (876/249/999) + the
        AoA (954) + the range tracking (955) -> the bot's node on the field;
      * the GEOMETRY is the free volume, the medial disc (the largest
        inscribed disc = the medial axis's maximal ridge), the medial axis,
        the obstacles, and the 3d-001 slot lattice with the per-slot coupling
        reading + the kappa MODEL (the coil measures it);
      * the SENSOR OVERLAYS are the 576 golden-angle beam rungs, the anchors,
        the drive paths and the first-order multi-path (862/863 + 840 + 189).
    The payload's ``core`` is digested (the fixed-precision canonical form);
    the HTML's footer recomputes the digest in JavaScript and sc_room
    recomputes it in Python. A missing/empty map is refused honestly.

    Returns ``{"meta", "core", "digest", "recipe"}``.
    """
    true_occ = _require_map(ground_truth() if occ is None else occ)
    tpos = (round(float(true_pos[0]), 9), round(float(true_pos[1]), 9))
    rkey = None if recipe is None else json.dumps(_round(recipe), sort_keys=True)
    key = (tuple(true_occ.shape), true_occ.tobytes(), int(seed), tpos, rkey)
    if use_cache and key in _CACHE["model"]:
        return _CACHE["model"][key]

    occ_map, beams = sense_echolocation(true_occ, np.random.default_rng(seed))
    rss_maps = sense_radio_map(true_occ, np.random.default_rng(seed))
    known = ~((occ_map > 0.45) & (occ_map < 0.55))
    acc = float(((occ_map > 0.5) == (true_occ > 0.5))[known].mean())
    origin = free_volume_centroid(occ_map)[:2]
    free_cells = free_volume_cells(occ_map)
    free_r = sum(1 for ix in range(NX) for iy in range(NY)
                 if math.hypot((ix + .5) * CELL - origin[0],
                               (iy + .5) * CELL - origin[1]) <= 0.60
                 and occ_map[ix, iy] < 0.5)
    tot_r = sum(1 for ix in range(NX) for iy in range(NY)
                if math.hypot((ix + .5) * CELL - origin[0],
                              (iy + .5) * CELL - origin[1]) <= 0.60)

    nf = node_field(true_occ, origin)
    modes = room_mode_spectrum()
    geo = room_geometry(true_occ, origin=origin)
    loc = sense_node_location(true_pos, np.random.default_rng(seed),
                              origin=origin, occ=true_occ)

    # the formation (the 3d-001 slots + the per-slot coupling reading + kappa)
    formation = []
    for i, (name, e) in enumerate(NB.NANOBOT_ENDEMMEMBERS.items()):
        s = geo["slots"][i]
        marker = e["marker"] if isinstance(e["marker"], str) else e["marker"][0]
        formation.append({
            "i": i, "name": name, "marker": marker,
            "x": s["xy_m"][0], "y": s["xy_m"][1],
            "ideal_x": s["ideal_xy_m"][0], "ideal_y": s["ideal_xy_m"][1],
            "color": FORMATION_COLORS[name],
            "coil_class": NB.coil_class(marker),
            "coupling": NB.coupling(marker),
            "kappa": NB.coupling_model(marker),
            "golden_angle_deg": s["golden_angle_deg"],
            "radius_m": s["radius_m"], "ladder_scale": s["ladder_scale"],
            "snap_err_m": s["snap_err_m"],
            "free": s["free"],
            "node_golden_index": s["node_golden_index"],
            "node_ladder_rung": s["node_ladder_rung"],
            "node_coherence": s["node_coherence"], "feature": s["feature"]})

    # the beam lattice (the actual run's 576 golden-angle rungs)
    beam_rungs = [{"anchor": ai, "k": k, "theta_rad": theta,
                   "theta_deg": math.degrees(theta)}
                  for ai, (ax, ay) in enumerate(ANCHORS)
                  for k, theta in enumerate(beam_lattice())]

    # the drive paths + the multi-path term (the bot's node)
    paths = drive_paths(formation, rss_maps, seed)
    node = loc["node"]
    multipath = []
    for ai, (ax, ay) in enumerate(ANCHORS):
        r = math.hypot(node["x"] - ax, node["y"] - ay)
        mp = multipath_coherence(ax, ay, node["x"], node["y"], r)
        mp["anchor"] = ai
        multipath.append(mp)

    nodes = [{"x": n["x"], "y": n["y"], "golden_index": n["golden_index"],
              "radial_rank": n["radial_rank"], "ladder_rung": n["ladder_rung"],
              "coherence": n["coherence"], "node_coordinate": n["node_coordinate"],
              "feature": n["feature"]} for n in nf["nodes"]]
    core = {
        "room": {"w": ROOM_W, "d": ROOM_D, "cell": CELL, "nx": NX, "ny": NY,
                 "height": ROOM_H_M},
        "accuracy_pct": round(acc * 100.0, 4),
        "beams": int(beams),
        "map": [[round(float(occ_map[ix, iy]), 4) for iy in range(NY)]
                for ix in range(NX)],
        "truth": [[round(float(true_occ[ix, iy]), 4) for iy in range(NY)]
                  for ix in range(NX)],
        "origin": {"x": origin[0], "y": origin[1],
                   "clearance_pct": round(free_r / tot_r * 100.0, 4),
                   "free_cells": len(free_cells),
                   "declared_centroid_m": list(free_volume_centroid(true_occ)[:2])},
        "anchors": [{"x": a[0], "y": a[1], "z": 2.2, "label": f"anchor {ai}"}
                    for ai, a in enumerate(ANCHORS)],
        "node_field": {"n_nodes": nf["n_nodes"], "n_free": nf["n_free"],
                       "n_occupied": nf["n_occupied"],
                       "features": nf["features"],
                       "addresses": nf["addresses"], "digest": nf["digest"],
                       "nodes": nodes},
        "mode_spectrum": {"n_modes": modes["n_modes"],
                          "fundamentals": modes["fundamentals"],
                          "modes": modes["modes"],
                          "dimensional_readout": modes["dimensional_readout"],
                          "phi_motion": modes["phi_motion"],
                          "schumann_analogue": modes["schumann_analogue"]},
        "location": {"true_pos_m": loc["true_pos_m"],
                     "fix_xy_m": loc["fix_xy_m"],
                     "fix_err_m": loc["fix_err_m"],
                     "fix_bound_m": loc["fix_bound_m"],
                     "node_xy_m": [node["x"], node["y"]],
                     "quasi_neuron": loc["quasi_neuron"],
                     "layout_meaning": loc["layout_meaning"],
                     "channels": loc["channels"]},
        "geometry": {"free": geo["free"], "clearance": geo["clearance"],
                     "obstacles": geo["obstacles"], "slots": geo["slots"],
                     "slot_lattice": geo["slot_lattice"],
                     "proportions": geo["proportions"]},
        "formation": formation,
        "sensors": {"beam_rungs": beam_rungs, "drive_paths": paths,
                    "multipath": multipath},
    }
    core = _round(core, 6)
    digest = model_digest(core)
    payload = {
        "meta": {"seed": int(seed), "generated_by": "make_room_model.py",
                 "physics": "corpus physics only; no conventional fallback",
                 "zero_discipline": ("zero does not exist - the dynamic binary "
                                     "waveform phi^-1 <-> phi^-2; ABSENT is spoken"),
                 "layers": list(MODEL_LAYERS),
                 "law": ("0033/0027/0112/0002 + 3d-001/007/016/036 + "
                         "184/188/189/190 + 724/954/876/249")},
        "core": core, "digest": digest, "recipe": recipe,
    }
    if use_cache:
        _CACHE["model"][key] = payload
    return payload


def perf_report(occ: np.ndarray | None = None, seed: int = SOUL_SEED) -> dict:
    """The node-field / mode-spectrum timing (the cache's effect).

    THE WHY: 3d-036's deterministic metric - the headline is a count/ratio/
    residual, never a wall-clock ms; this report is the DECLARED performance
    measurement (the cache's effect on the model's data path), spoken as a
    measurement, not a law headline.
    """
    import time
    true_occ = ground_truth() if occ is None else occ
    clear_caches()
    t0 = time.perf_counter()
    node_field(true_occ)
    t_nf = (time.perf_counter() - t0) * 1000.0
    t0 = time.perf_counter()
    room_mode_spectrum()
    t_mode = (time.perf_counter() - t0) * 1000.0
    t0 = time.perf_counter()
    node_field(true_occ)
    t_nf_cached = (time.perf_counter() - t0) * 1000.0
    t0 = time.perf_counter()
    model_data(true_occ, seed=seed, use_cache=False)
    t_model = (time.perf_counter() - t0) * 1000.0
    return {"node_field_ms": round(t_nf, 3),
            "node_field_cached_ms": round(t_nf_cached, 3),
            "mode_spectrum_ms": round(t_mode, 3),
            "model_data_ms": round(t_model, 3),
            "cache_speedup": round(t_nf / t_nf_cached, 1) if t_nf_cached > 0 else 0.0,
            "law": "3d-036 (the deterministic metric; the ms is a declared "
                   "measurement, never a law headline)"}


# ---------------------------------------------------------------------------
# THE ECHOLOCATION SELF-TEST
# ---------------------------------------------------------------------------
def _old_grid_accuracy(true_occ: np.ndarray, rng: np.random.Generator) -> tuple[float, int]:
    """The OLD plain 3 deg grid + the coarse TOF (the pre-improvement baseline).

    Kept verbatim (the coarse channel) so the self-test can assert the
    improvement over the exact baseline the module shipped with.
    """
    logodds = np.zeros((NX, NY))
    beams = 0
    for ax, ay in ANCHORS:
        for theta_deg in range(0, 360, 3):
            th = math.radians(theta_deg)
            dx, dy = math.cos(th), math.sin(th)
            hit = None
            for step in range(1, 60):
                x, y = ax + dx * step * CELL, ay + dy * step * CELL
                ix, iy = int(x / CELL), int(y / CELL)
                if not (0 <= ix < NX and 0 <= iy < NY):
                    break
                if true_occ[ix, iy] > 0.5:
                    hit = (ix, iy, step * CELL)
                    break
            if hit is None:
                continue
            ix, iy, r_true = hit
            r_meas = r_true + rng.normal(0, 0.02)
            n_steps = max(1, int(r_meas / CELL))
            for step in range(1, n_steps + 1):
                x, y = ax + dx * step * CELL, ay + dy * step * CELL
                ix2, iy2 = int(x / CELL), int(y / CELL)
                if not (0 <= ix2 < NX and 0 <= iy2 < NY):
                    break
                if step < n_steps:
                    logodds[ix2, iy2] += math.log(P_FREE / (1 - P_FREE))
                else:
                    logodds[ix2, iy2] += math.log(P_OCC / (1 - P_OCC))
            logodds[:] = np.clip(logodds, L_MIN, L_MAX)
            beams += 1
    occ = 1.0 / (1.0 + np.exp(-logodds))
    known = ~((occ > 0.45) & (occ < 0.55))
    acc = float(((occ > 0.5) == (true_occ > 0.5))[known].mean())
    return acc, beams


def _bare_zero_count(obj: Any) -> int:
    """Count the exact 0.0 FLOAT leaves (the zero-discipline; counts excluded)."""
    n = 0
    if isinstance(obj, dict):
        for v in obj.values():
            n += _bare_zero_count(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            n += _bare_zero_count(v)
    elif isinstance(obj, bool):
        pass
    elif isinstance(obj, float) and obj == 0.0:
        n += 1
    return n


def selftest() -> int:
    """The numbered sensor self-test (the ``--selftest`` CLI).

    Asserts the constants, the lattice, the determinism, the accuracy
    improvement over the old 3 deg grid, the fine channel's resolution and
    ambiguity, the multi-path, the quasi-neuron coherence, the bounds, the
    zero-discipline, and the EM ear (the CSI sub-carrier phase channel's
    hierarchy and resolution, the corner-snap regression, the AoA's honest
    bound, the range tracking's declared noise, the FSPL formula). It then
    asserts the ROOM MAPPING + THE GEOMETRY: the node-field cardinality, the
    phi-address (the golden coverage + the 2394 ladder invariant), the
    per-node coherence and the C_crit wake radius, the mode spectrum and its
    dimensional readout (the frequency -> the geometry), the phi-motion of
    the modes, the centroid, the medial disc, the obstacles' extents, the
    slot lattice, the layout's phi-proportions, the quasi-neuron location's
    fix and determinism, and the mapping's zero-discipline. Returns 0 when
    every check passes.
    """
    print("=" * 78)
    print("THE SENSOR SELF-TEST (the phi-harmonic ear + the EM ear)")
    print("=" * 78)
    checks = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        checks.append(bool(ok))
        print(f"{'PASS' if ok else 'FAIL'} {len(checks):3d}. {name} - {detail}")

    true_occ = ground_truth()
    rep = sense_echolocation_report(true_occ, np.random.default_rng(SOUL_SEED))
    old_acc, old_beams = _old_grid_accuracy(true_occ, np.random.default_rng(SOUL_SEED))

    # 1-8: the constants
    check("constants.phi", abs(PHI - 1.618033988749895) < 1e-15, f"phi={PHI!r}")
    check("constants.phi_inv", abs(PHI_INV - 0.618033988749895) < 1e-15,
          f"phi^-1={PHI_INV!r}")
    check("constants.phi_sq_inv", abs(PHI_SQ_INV - 0.3819660112501052) < 1e-15,
          f"phi^-2={PHI_SQ_INV!r}")
    check("constants.ladder", abs(LADDER_HZ - 528.0 * PHI ** 9) < 1e-9,
          f"528*phi^9={LADDER_HZ!r} Hz")
    check("constants.golden_angle",
          abs(GOLDEN_ANGLE_DEG - 137.50776405) < 1e-8
          and abs(GOLDEN_ANGLE_DEG - 360.0 / PHI ** 2) < 1e-12,
          f"golden angle={GOLDEN_ANGLE_DEG!r} deg = 360/phi^2")
    check("constants.lambda", abs(LAMBDA_EXACT_M - C_LIGHT / F_CARRIER_HZ) < 1e-15,
          f"lambda=c/f={LAMBDA_EXACT_M!r} m")
    check("constants.fine_resolution",
          abs(FINE_CARRIER_RESOLUTION_M
              - (LAMBDA_EXACT_M / (4.0 * math.pi)) * FINE_PHASE_SIGMA_RAD) < 1e-15,
          f"carrier resolution={FINE_CARRIER_RESOLUTION_M*1000:.4f} mm")
    check("constants.ambiguity",
          FINE_CARRIER_AMBIGUITY_M < CELL < FINE_BEAT_WAVELENGTH_M,
          f"carrier ambiguity {FINE_CARRIER_AMBIGUITY_M*1000:.3f} mm < cell "
          f"{CELL*1000:.0f} mm < beat wavelength {FINE_BEAT_WAVELENGTH_M*1000:.3f} mm")

    # 9: the lattice is the golden-angle rungs
    lat = beam_lattice()
    ok_lat = (len(lat) == BEAMS_PER_ANCHOR
              and all(abs(lat[k] - (k * GOLDEN_ANGLE_RAD) % (2.0 * math.pi)) < 1e-15
                      for k in range(len(lat))))
    check("lattice.golden_rungs", ok_lat,
          f"{len(lat)} rungs/anchor, theta_k = k*{GOLDEN_ANGLE_DEG:.8f} deg mod 360")

    # 10: the determinism (the same seed -> the identical map + beams)
    m1, b1 = sense_echolocation(true_occ, np.random.default_rng(SOUL_SEED))
    m2, b2 = sense_echolocation(true_occ, np.random.default_rng(SOUL_SEED))
    check("determinism.seed", bool(np.array_equal(m1, m2)) and b1 == b2,
          f"two runs at seed {SOUL_SEED}: {b1} beams, the maps identical")

    # 11: the report's map is the public function's map
    pub_occ, pub_beams = sense_echolocation(true_occ, np.random.default_rng(SOUL_SEED))
    pub_known = ~((pub_occ > 0.45) & (pub_occ < 0.55))
    pub_acc = float(((pub_occ > 0.5) == (true_occ > 0.5))[pub_known].mean())
    check("report.matches_public",
          pub_beams == rep["beams"] and abs(pub_acc - rep["accuracy"]) < 1e-12,
          f"the report's {rep['beams']} beams / {rep['accuracy']*100:.3f}% == "
          f"the public function's {pub_beams} beams / {pub_acc*100:.3f}%")

    # 12: the accuracy improvement over the old 3 deg grid
    check("improvement.accuracy", rep["accuracy"] > old_acc,
          f"the new {rep['accuracy']*100:.3f}% > the old 3 deg grid {old_acc*100:.3f}% "
          f"({old_beams} beams)")

    # 13: the fine channel's error
    check("fine.error", rep["fine"]["mean_err_m"] < 0.005,
          f"the mean fusion error {rep['fine']['mean_err_m']*1000:.3f} mm < 5 mm")

    # 14: the multi-path
    mp = rep["multipath"]
    check("multipath.coherence",
          all(math.isfinite(mp[k]) for k in ("mean_coherence", "min_coherence",
                                             "max_coherence", "mean_visibility"))
          and 0.0 <= mp["mean_visibility"] <= 1.0,
          f"the direct+reflected coherence {mp['mean_coherence']:.4f} "
          f"[{mp['min_coherence']:.4f}, {mp['max_coherence']:.4f}], "
          f"the visibility {mp['mean_visibility']:.4f}")

    # 15: the quasi-neuron coherence
    qn = rep["quasi_neuron"]
    check("quasi_neuron.coherence",
          all(0.5 <= qn[k] <= C_CRIT for k in ("mean_coherence", "min_coherence",
                                               "max_coherence")),
          f"the per-node coherence {qn['mean_coherence']:.5f} "
          f"[{qn['min_coherence']:.5f}, {qn['max_coherence']:.5f}] in [0.5, C_crit]")

    # 16: the bounds
    check("bounds.map", rep["map_shape"] == [NX, NY] and rep["beams"] > 0,
          f"the map {rep['map_shape']}, {rep['beams']} beams")
    check("bounds.fine_range",
          0.0 <= rep["fine"]["mean_err_m"] <= ROOM_DIAGONAL_M,
          f"the fusion error within the room diagonal {ROOM_DIAGONAL_M:.3f} m")

    # 17: the zero-discipline (the readings carry no bare zeros)
    qn_readings = {k: rep["quasi_neuron"][k] for k in
                   ("mean_coherence", "min_coherence", "max_coherence",
                    "mean_kappa", "max_kappa", "mean_node_coordinate",
                    "node_coordinate_range", "mean_t_coordinate")}
    zeros = (_bare_zero_count(rep["fine"]) + _bare_zero_count(rep["multipath"])
             + _bare_zero_count(qn_readings))
    check("zero_discipline.no_bare_zeros",
          zeros == 0 and rep["zero_discipline"]["bare_zeros"] == 0,
          f"{zeros} bare zeros in the readings; the grounds substituted "
          f"{rep['zero_discipline']['grounds_substituted']}")

    # 18: the beam count (the golden lattice's hits)
    check("beams.count", rep["beams"] == 4 * BEAMS_PER_ANCHOR,
          f"{rep['beams']} beams (the 4 anchors x {BEAMS_PER_ANCHOR} rungs)")

    # 19: the accuracy floor
    check("accuracy.floor", rep["accuracy"] >= 0.99,
          f"the map accuracy {rep['accuracy']*100:.3f}% >= 99%")

    # ------------------------------------------------------------------
    # THE EM EAR (the CSI phase channel, the corner-snap, the AoA, the range)
    # ------------------------------------------------------------------
    rss_maps = sense_radio_map(true_occ, np.random.default_rng(SOUL_SEED))
    occ_pub, _ = sense_echolocation(true_occ, np.random.default_rng(SOUL_SEED))
    free = [(ix, iy) for ix in range(1, NX - 1) for iy in range(1, NY - 1)
            if occ_pub[ix, iy] < 0.35]
    ocx = sum(ix for ix, _ in free) / len(free)
    ocy = sum(iy for _, iy in free) / len(free)
    origin = ((ocx + .5) * CELL, (ocy + .5) * CELL)

    # 21: the CSI constants
    check("csi.constants",
          abs(CSI_BEAT_WAVELENGTH_M - PHI * PHI * LAMBDA_EXACT_M) < 1e-15
          and abs(CSI_COMB_WAVELENGTH_M - C_LIGHT / CSI_COMB_SPAN_HZ) < 1e-15
          and CSI_CARRIER_AMBIGUITY_M == LAMBDA_EXACT_M,
          f"lambda={LAMBDA_EXACT_M*1000:.3f} mm, the phi-ladder beat "
          f"{CSI_BEAT_WAVELENGTH_M*1000:.3f} mm, the comb "
          f"{CSI_COMB_WAVELENGTH_M:.3f} m")

    # 22: the CSI hierarchy (each channel's error < the next's half-ambiguity)
    check("csi.hierarchy",
          CSI_COMB_RESOLUTION_M < CSI_BEAT_WAVELENGTH_M / 2.0
          and CSI_BEAT_RESOLUTION_M < CSI_CARRIER_AMBIGUITY_M / 2.0
          and CSI_COMB_WAVELENGTH_M / 2.0 > ROOM_DIAGONAL_M,
          f"comb {CSI_COMB_RESOLUTION_M*1000:.2f} mm < beat/2 "
          f"{CSI_BEAT_WAVELENGTH_M*500:.1f} mm; beat "
          f"{CSI_BEAT_RESOLUTION_M*1000:.2f} mm < lambda/2 "
          f"{CSI_CARRIER_AMBIGUITY_M*500:.1f} mm; comb/2 "
          f"{CSI_COMB_WAVELENGTH_M/2:.2f} m > the room diagonal "
          f"{ROOM_DIAGONAL_M:.2f} m")

    # 23: the CSI range resolution (the empirical error across the room)
    rng_csi = np.random.default_rng(SOUL_SEED)
    csi_errs = [abs(csi_phase_range(float(d), rng_csi)["r_err_m"])
                for d in np.linspace(0.2, ROOM_DIAGONAL_M, 24) for _ in range(3)]
    check("csi.resolution",
          max(csi_errs) < 0.005 and CSI_CARRIER_RESOLUTION_M < 0.005,
          f"the carrier resolution {CSI_CARRIER_RESOLUTION_M*1000:.3f} mm; the "
          f"empirical range error max {max(csi_errs)*1000:.3f} mm < 5 mm")

    # 24: the CSI multilaterated fix (the radar twin's least squares) + the
    # determinism (the same seed -> the identical fix)
    csi_fix = sense_csi_phase((2.0, 1.5), np.random.default_rng(SOUL_SEED))
    csi_fix2 = sense_csi_phase((2.0, 1.5), np.random.default_rng(SOUL_SEED))
    check("csi.fix",
          csi_fix["err_true_m"] < 0.005 and csi_fix["gdop"] < 3.0
          and abs(csi_fix["fix_xy_m"][0] - csi_fix2["fix_xy_m"][0]) < 1e-12
          and abs(csi_fix["fix_xy_m"][1] - csi_fix2["fix_xy_m"][1]) < 1e-12,
          f"the fix ({csi_fix['fix_xy_m'][0]:.4f}, {csi_fix['fix_xy_m'][1]:.4f}) "
          f"the err {csi_fix['err_true_m']*1000:.3f} mm, the GDOP "
          f"{csi_fix['gdop']:.3f}; the two seeded runs identical")

    # 25-26: the corner-snap regression (the 8 formation starts)
    before_errs, after_errs, chans = [], [], []
    for i, (name, e) in enumerate(NB.NANOBOT_ENDEMMEMBERS.items()):
        r = math.sqrt((i + 0.5) / 8) * 0.50
        a = i * 2.0 * math.pi * (1.0 - 1.0 / PHI)
        fx = origin[0] + r * math.cos(a)
        fy = origin[1] + r * math.sin(a)
        sx, sy = fx + 0.5, fy + 0.4
        six, siy = int(sx / CELL), int(sy / CELL)
        heard = {f"anchor{ai}": rss_maps[f"anchor{ai}"][six, siy]
                 for ai in range(4)}
        # the OLD metric (the corner-snap baseline, kept for the regression)
        bb, be = None, float("inf")
        for ix in range(NX):
            for iy in range(NY):
                err = 0.0
                for ai in range(4):
                    rv = rss_maps[f"anchor{ai}"][ix, iy]
                    err += (50.0 if rv < -100
                            else (rv - heard[f"anchor{ai}"]) ** 2)
                if err < be:
                    be, bb = err, (ix, iy)
        bfix = ((bb[0] + .5) * CELL, (bb[1] + .5) * CELL)
        before_errs.append(math.hypot(bfix[0] - sx, bfix[1] - sy))
        # the hardened fix (the ABSENT mask + the CSI disambiguation)
        csi = sense_csi_phase((sx, sy), np.random.default_rng(SOUL_SEED + i))
        (aix, aiy), _ = fingerprint_fix(rss_maps, heard, csi_fix=csi)
        arep = fingerprint_fix_report(rss_maps, heard, csi_fix=csi)
        afix = ((aix + .5) * CELL, (aiy + .5) * CELL)
        after_errs.append(math.hypot(afix[0] - sx, afix[1] - sy))
        chans.append(arep["channel"])
    check("corner_snap.regression",
          max(after_errs) < CELL and min(before_errs) < CELL < max(before_errs),
          f"before max {max(before_errs):.3f} m (the corner-snap) -> after max "
          f"{max(after_errs):.3f} m; the channels {chans}")
    check("corner_snap.unimodal",
          max(after_errs) < CELL,
          f"the 8 after-errors {[round(v, 3) for v in after_errs]} all < the "
          f"0.10 m cell")

    # 27: the AoA (the honest 3-sigma bound, not the 0.000 model)
    rng_aoa = np.random.default_rng(SOUL_SEED)
    aoa_errs, aoa_rows = [], []
    for deg in (5.0, 20.0, 42.0, 65.0, 80.0):
        a = sense_aoa(math.radians(deg), rng=rng_aoa)
        aoa_errs.append(a["err_deg"])
        aoa_rows.append(a)
    check("aoa.honest_bound",
          all(a["err_deg"] <= a["err_bound_deg"] for a in aoa_rows)
          and max(aoa_errs) > 0.0,
          f"the bearing errors {[round(v, 3) for v in aoa_errs]} deg within the "
          f"3-sigma bounds; the max {max(aoa_errs):.3f} deg > 0 (not the 0.000 model)")

    # 28: the range tracking (the declared 2 cm noise, the closing rate)
    rng_rt = np.random.default_rng(SOUL_SEED)
    rt_rows = []
    for k in range(8):
        p0 = (1.0 + 0.1 * k, 1.0 + 0.05 * k)
        p1 = (p0[0] - 0.3, p0[1] - 0.2)
        tr = sense_range_tracking(ANCHORS[0], p1, p0, rng=rng_rt)
        true_r = math.hypot(p1[0] - ANCHORS[0][0], p1[1] - ANCHORS[0][1])
        rt_rows.append((abs(tr["range_m"] - true_r), tr["closing"],
                        tr["closing_rate_m_s"], tr["doppler_hz"]))
    check("range.honest",
          max(r[0] for r in rt_rows) < 0.10 and all(r[1] for r in rt_rows),
          f"the range error max {max(r[0] for r in rt_rows)*100:.1f} cm < 10 cm "
          f"(the declared 2 cm noise); the closing flag true for all 8; the "
          f"closing rate {rt_rows[0][2]:.3f} m/s, the Doppler "
          f"{rt_rows[0][3]:.2f} Hz")

    # 29: the FSPL (the corpus's formula)
    check("fspl.formula",
          abs(fspl_db(1.0) - (20.0 * math.log10(1.0 / 1000.0)
                              + 20.0 * math.log10(F_MHZ) + 32.44)) < 1e-12,
          f"FSPL(1 m) = {fspl_db(1.0):.4f} dB = 20log10(d_km)+20log10(f_MHz)+32.44")

    # 30: the EM zero-discipline (no bare zeros in the EM readings)
    em_readings = {"csi": csi_fix, "aoa": aoa_rows, "range": [
        {"range_m": r[0], "closing_rate_m_s": r[2], "doppler_hz": r[3]}
        for r in rt_rows]}
    zeros_em = _bare_zero_count(em_readings)
    check("zero_discipline.em", zeros_em == 0,
          f"{zeros_em} bare zeros in the EM readings; the grounds substituted "
          f"{AUDIT['zeros_replaced']}")

    # ------------------------------------------------------------------
    # THE ROOM MAPPING + THE GEOMETRY (the node field, the modes, the location)
    # ------------------------------------------------------------------
    nf = node_field(true_occ)
    modes = room_mode_spectrum()
    geo = room_geometry(true_occ)
    loc = sense_node_location((2.0, 1.5), np.random.default_rng(SOUL_SEED),
                              origin=nf["origin_m"])
    addr = nf["addresses"]

    # 31: the node-field cardinality (every cell a node; the features)
    check("node_field.cardinality",
          nf["n_nodes"] == NX * NY
          and nf["n_free"] + nf["n_occupied"] == NX * NY
          and set(nf["features"]) == {"wall", "desk", "bench", "free"}
          and nf["n_free"] == len(free_volume_cells(true_occ)),
          f"{nf['n_nodes']} nodes ({nf['n_free']} free + {nf['n_occupied']} "
          f"occupied); the features {nf['features']}")

    # 32: the phi-address (the golden coverage + the ladder invariant)
    gi_ok = all(golden_index(a) == int(golden_indices(np.array([a]))[0])
                for a in (0.0, 0.5, 1.0, GOLDEN_ANGLE_RAD, math.pi, 5.0)) \
        and golden_index(GOLDEN_ANGLE_RAD) == 1
    check("node_field.addresses",
          addr["golden_coverage"] > 0.9
          and addr["ladder_invariant_rel_err"] < 1e-12
          and 0.0 < addr["rung_min"] < addr["rung_max"] < LADDER_RUNGS + 10.0
          and gi_ok,
          f"the golden coverage {addr['golden_coverage']*100:.1f}% of "
          f"{BEAMS_PER_ANCHOR} rungs; the ladder invariant rel err "
          f"{addr['ladder_invariant_rel_err']:.2e}; the rungs "
          f"[{addr['rung_min']:.3f}, {addr['rung_max']:.3f}]; the nearest-rung "
          f"index consistent (the golden angle -> rung 1)")

    # 33: the node-field coherence (the 0033 law's range)
    check("node_field.coherence",
          0.5 <= addr["min_coherence"]
          and addr["max_coherence"] <= C_CRIT + 1e-12
          and 0.5 <= addr["mean_coherence"] <= C_CRIT
          and addr["c_crit_wake_radius_m"] < CELL,
          f"the per-node coherence [{addr['min_coherence']:.6f}, "
          f"{addr['max_coherence']:.6f}] within [0.5, C_crit]; the wake "
          f"radius {addr['c_crit_wake_radius_m']*1000:.3f} mm < the "
          f"{CELL*1000:.0f} mm cell")

    # 34: the node-field zero-discipline
    node_readings = {k: addr[k] for k in
                     ("golden_coverage", "ladder_invariant_rel_err", "rung_min",
                      "rung_max", "freq_min_hz", "freq_max_hz", "mean_coherence",
                      "min_coherence", "max_coherence", "mean_node_coordinate",
                      "mean_t_coordinate", "fraction_above_c_crit",
                      "c_crit_wake_radius_m", "coherence_centre_m")}
    zeros_nf = _bare_zero_count(node_readings)
    check("zero_discipline.node_field", zeros_nf == 0,
          f"{zeros_nf} bare zeros in the node-field readings")

    # 35: the mode spectrum (the corpus's cavity law 724)
    f100 = modes["fundamentals"]["f100_hz"]
    check("modes.spectrum",
          modes["n_modes"] == (MODE_INDEX_MAX + 1) ** 3 - 1
          and abs(f100 - C_LIGHT / (4.0 * ROOM_W)) < 1e-3
          and all(modes["modes"][i]["f_hz"] <= modes["modes"][i + 1]["f_hz"]
                  for i in range(len(modes["modes"]) - 1)),
          f"{modes['n_modes']} modes; the fundamental f100 "
          f"{f100/1e6:.6f} MHz = c/(4Lx); the spectrum sorted ascending")

    # 36: the dimensional readout (the frequency -> the geometry)
    ro = modes["dimensional_readout"]
    check("modes.dimensional_readout",
          abs(ro["Lx_ratio"] - 1.0) < 1e-12
          and abs(ro["Ly_ratio"] - 1.0) < 1e-12
          and abs(ro["Lz_ratio"] - 1.0) < 1e-12
          and abs(ro["aspect_read"] - ROOM_W / ROOM_D) < 1e-12
          and ro["aspect_phi_deviation"] < 0.2,
          f"the readout Lx {ro['Lx_m']:.4f} / Ly {ro['Ly_m']:.4f} / "
          f"Lz {ro['Lz_m']:.4f} m (the ratios 1.0); the aspect "
          f"{ro['aspect_read']:.4f} vs phi (the deviation "
          f"{ro['aspect_phi_deviation']*100:.2f}%)")

    # 37: the phi-motion of the modes (the 724/185 breath)
    m0 = modes["modes"][0]
    check("modes.phi_motion",
          m0["f_phi_k0_hz"] == m0["f_hz"]
          and m0["f_phi_k1_hz"] > m0["f_hz"]
          and abs(m0["f_phi_k1_hz"] - cavity_frequency_phi(m0["f_hz"], 1.0)) < 1e-9,
          f"the fundamental {m0['f_hz']/1e6:.6f} MHz -> the kappa=1 breath "
          f"{m0['f_phi_k1_hz']/1e6:.6f} MHz "
          f"(+{(m0['f_phi_k1_hz']/m0['f_hz'] - 1.0)*100:.2f}%)")

    # 38: the geometry's centroid + free volume
    check("geometry.centroid",
          abs(geo["free"]["centroid_m"][0] - nf["origin_m"][0]) < 1e-12
          and abs(geo["free"]["centroid_m"][1] - nf["origin_m"][1]) < 1e-12
          and abs(geo["free"]["area_m2"] - nf["n_free"] * CELL * CELL) < 1e-12,
          f"the centroid ({geo['free']['centroid_m'][0]:.4f}, "
          f"{geo['free']['centroid_m'][1]:.4f}) m; the free area "
          f"{geo['free']['area_m2']:.3f} m^2 ({nf['n_free']} cells)")

    # 39: the medial disc (the largest inscribed disc)
    cl = geo["clearance"]
    dcx = (cl["disc_cell"][0] + 0.5) * CELL
    dcy = (cl["disc_cell"][1] + 0.5) * CELL
    disc_free = all(true_occ[ix, iy] <= 0.5
                    for ix in range(NX) for iy in range(NY)
                    if math.hypot((ix + 0.5) * CELL - dcx,
                                  (iy + 0.5) * CELL - dcy) <= cl["disc_radius_m"])
    check("geometry.medial_disc",
          cl["disc_radius_m"] > 0.0 and disc_free and cl["medial_count"] > 0,
          f"the largest free disc r {cl['disc_radius_m']:.4f} m at the cell "
          f"{cl['disc_cell']} (the feature {cl['disc_feature']}); the disc is "
          f"free; the medial axis {cl['medial_count']} cells")

    # 40: the obstacles' extents (the declared desk/bench)
    obs = {o["label"]: o for o in geo["obstacles"]}
    check("geometry.obstacles",
          obs["wall"]["cells"] > 0 and obs["desk"]["span_cells"] == [6, 3]
          and obs["bench"]["span_cells"] == [3, 6]
          and abs(obs["desk"]["area_m2"] - obs["bench"]["area_m2"]) < 1e-12,
          f"the wall {obs['wall']['cells']} cells; the desk "
          f"{obs['desk']['span_cells']} / the bench {obs['bench']['span_cells']} "
          f"cells; the areas {obs['desk']['area_m2']:.3f} / "
          f"{obs['bench']['area_m2']:.3f} m^2")

    # 41: the slot lattice (the 3d-001 golden-angle arrangement ON the free volume)
    slots = geo["slots"]
    lat = geo["slot_lattice"]
    check("geometry.slot_lattice",
          len(slots) == 8 and all(s["free"] for s in slots)
          and all(abs(s["radius_m"]
                      - math.sqrt((s["i"] + 0.5) / 8) * SLOT_RADIUS_M) < 1e-12
                  for s in slots)
          and lat["overlap_count"] == 0 and lat["nn_cv"] < 0.5,
          f"the 8 slots free; the radii sqrt((i+1/2)/8)*{SLOT_RADIUS_M}; "
          f"the NN CV {lat['nn_cv']:.4f}, the direction entropy "
          f"{lat['direction_entropy']:.4f}, the overlaps {lat['overlap_count']}")

    # 42: the layout's phi-proportions
    pr = geo["proportions"]
    check("geometry.proportions",
          all(math.isfinite(v) for v in pr.values())
          and abs(pr["room_aspect"] - ROOM_W / ROOM_D) < 1e-12
          and pr["free_area_fraction"] > 0.5
          and pr["disc_to_half_diagonal"] < 1.0,
          f"the aspect {pr['room_aspect']:.4f} (the phi deviation "
          f"{pr['room_aspect_phi_deviation']*100:.2f}%); the free fraction "
          f"{pr['free_area_fraction']*100:.1f}%; the disc/half-diagonal "
          f"{pr['disc_to_half_diagonal']:.4f}")

    # 43: the quasi-neuron location (the node field + the channels)
    qn = loc["quasi_neuron"]
    check("node_location.fix",
          loc["fix_err_m"] < 0.005 and 0.5 <= qn["coherence"] <= C_CRIT
          and loc["layout_meaning"]["clearance_m"] > 0.0
          and loc["layout_meaning"]["feature"] in ("wall", "desk", "bench", "free"),
          f"the fix ({loc['fix_xy_m'][0]:.4f}, {loc['fix_xy_m'][1]:.4f}) m, "
          f"the err {loc['fix_err_m']*1000:.3f} mm; the node the feature "
          f"{loc['layout_meaning']['feature']} (the nearest "
          f"{loc['layout_meaning']['nearest_feature']}), the clearance "
          f"{loc['layout_meaning']['clearance_m']:.3f} m")

    # 44: the quasi-neuron determinism (the same seed -> the identical state)
    loc2 = sense_node_location((2.0, 1.5), np.random.default_rng(SOUL_SEED),
                               origin=nf["origin_m"])
    check("node_location.determinism",
          loc2["fix_xy_m"] == loc["fix_xy_m"]
          and loc2["quasi_neuron"]["node_coordinate"] == qn["node_coordinate"],
          f"the two seeded runs: the fix {loc2['fix_xy_m']} and the node "
          f"coordinate {loc2['quasi_neuron']['node_coordinate']:.9f} identical")

    # 45: the mapping's zero-discipline (no bare zeros in the mapping readings)
    map_readings = {"node_field": node_readings, "modes": modes["modes"],
                    "geometry": {"clearance": cl, "proportions": pr,
                                 "slot_lattice": lat},
                    "location": qn}
    zeros_map = _bare_zero_count(map_readings)
    check("zero_discipline.mapping", zeros_map == 0,
          f"{zeros_map} bare zeros in the mapping readings; the grounds "
          f"substituted {AUDIT['zeros_replaced']}")

    # ------------------------------------------------------------------
    # THE HTML MODEL'S DATA PATH (the digest, the layers, the refusal)
    # ------------------------------------------------------------------
    clear_caches()
    mdl = model_data(use_cache=False)
    mdl2 = model_data(use_cache=False)
    mcore = mdl["core"]
    mnf = mcore["node_field"]
    mmodes = mcore["mode_spectrum"]
    mgeo = mcore["geometry"]
    mloc = mcore["location"]
    mform = mcore["formation"]
    msens = mcore["sensors"]

    # 46: the model's digest (the fixed-precision canonical; stable)
    check("model.digest_stable",
          mdl["digest"] == mdl2["digest"] and len(mdl["digest"]) == 64
          and all(ch in "0123456789abcdef" for ch in mdl["digest"]),
          f"the digest {mdl['digest'][:16]}... ({len(mdl['digest'])} hex); "
          f"two independent recomputes identical")

    # 47: the model's layers (the toggles; each layer's data present)
    check("model.layers",
          tuple(mdl["meta"]["layers"]) == MODEL_LAYERS
          and mnf["n_nodes"] == NX * NY and mmodes["n_modes"] == 63
          and len(msens["beam_rungs"]) == 4 * BEAMS_PER_ANCHOR
          and len(mcore["anchors"]) == 4 and len(mform) == 8
          and len(msens["drive_paths"]) == 8 and len(msens["multipath"]) == 4,
          f"the {len(MODEL_LAYERS)} layers {MODEL_LAYERS}; the nodes "
          f"{int(mnf['n_nodes'])}, the modes {int(mmodes['n_modes'])}, the beams "
          f"{len(msens['beam_rungs'])}, the anchors 4, the slots 8, the paths 8")

    # 48: the model's node field (the phi-address + the features)
    _occ_chk, _ = sense_echolocation(true_occ, np.random.default_rng(SOUL_SEED))
    _origin_chk = free_volume_centroid(_occ_chk)[:2]
    mnf_full = node_field(true_occ, _origin_chk)
    check("model.node_field",
          mnf["digest"] == mnf_full["digest"]
          and mnf["addresses"]["golden_coverage"] > 0.9
          and mnf["addresses"]["ladder_invariant_rel_err"] < 1e-12
          and set(mnf["features"]) == {"wall", "desk", "bench", "free"},
          f"the node-field digest matches the sensors'; the golden coverage "
          f"{mnf['addresses']['golden_coverage']*100:.1f}%; the ladder invariant "
          f"rel err {mnf['addresses']['ladder_invariant_rel_err']:.2e}; the "
          f"features { {k: int(v) for k, v in mnf['features'].items()} }")

    # 49: the model's mode spectrum + the dimensional readout
    ro = mmodes["dimensional_readout"]
    check("model.mode_spectrum",
          mmodes["n_modes"] == (MODE_INDEX_MAX + 1) ** 3 - 1
          and abs(mmodes["fundamentals"]["f100_hz"] - C_LIGHT / (4.0 * ROOM_W)) < 1e-3
          and abs(ro["Lx_ratio"] - 1.0) < 1e-9
          and abs(ro["Ly_ratio"] - 1.0) < 1e-9
          and abs(ro["Lz_ratio"] - 1.0) < 1e-9,
          f"the {int(mmodes['n_modes'])} modes; the fundamentals "
          f"{mmodes['fundamentals']['f100_hz']/1e6:.6f} / "
          f"{mmodes['fundamentals']['f010_hz']/1e6:.6f} / "
          f"{mmodes['fundamentals']['f001_hz']/1e6:.6f} MHz; the readout "
          f"Lx/Ly/Lz = {ro['Lx_m']:.4f}/{ro['Ly_m']:.4f}/{ro['Lz_m']:.4f} m")

    # 50: the model's geometry (the medial disc + the obstacles + the slots)
    mob = {o["label"]: o for o in mgeo["obstacles"]}
    check("model.geometry",
          abs(mgeo["clearance"]["disc_radius_m"] - 0.9698) < 1e-3
          and mob["wall"]["cells"] > 0 and mob["desk"]["span_cells"] == [6, 3]
          and mob["bench"]["span_cells"] == [3, 6]
          and all(s["free"] for s in mgeo["slots"])
          and mgeo["slot_lattice"]["overlap_count"] == 0,
          f"the medial disc r {mgeo['clearance']['disc_radius_m']:.4f} m; the "
          f"obstacles wall/desk {mob['desk']['span_cells']}/bench "
          f"{mob['bench']['span_cells']}; the 8 slots free; the overlaps "
          f"{int(mgeo['slot_lattice']['overlap_count'])}")

    # 51: the model's quasi-neuron location
    check("model.location",
          mloc["fix_err_m"] < 0.005
          and 0.5 <= mloc["quasi_neuron"]["coherence"] <= C_CRIT
          and mloc["layout_meaning"]["feature"] in ("wall", "desk", "bench", "free"),
          f"the fix ({mloc['fix_xy_m'][0]:.4f}, {mloc['fix_xy_m'][1]:.4f}) m, "
          f"the err {mloc['fix_err_m']*1000:.3f} mm; the node the feature "
          f"{mloc['layout_meaning']['feature']}, the coherence "
          f"{mloc['quasi_neuron']['coherence']:.6f}, the golden index "
          f"{int(mloc['quasi_neuron']['golden_index'])}")

    # 52: the model's formation (the per-slot coupling reading + kappa model)
    check("model.formation",
          all(f["coupling"] >= PHI_INV - 1e-12 for f in mform)
          and all(0.0 <= f["kappa"] <= 1.0 for f in mform)
          and all(abs(f["radius_m"]
                      - math.sqrt((f["i"] + 0.5) / 8) * SLOT_RADIUS_M) < 1e-5
                  for f in mform),
          f"the 8 slots: the coupling >= phi^-1 (the min "
          f"{min(f['coupling'] for f in mform):.4f}); the kappa MODEL "
          f"[{min(f['kappa'] for f in mform):.4f}, "
          f"{max(f['kappa'] for f in mform):.4f}]; the sqrt-radial radii")

    # 53: the model's sensor overlays (the rungs + the drive + the multi-path)
    rung_ok = all(abs(r["theta_rad"] - (int(r["k"]) * GOLDEN_ANGLE_RAD)
                      % (2.0 * math.pi)) < 1e-6 for r in msens["beam_rungs"])
    adopters = [i for i, f in enumerate(mform) if f["kappa"] > 0.0]
    arrive = [math.hypot(p[-1][0] - f["x"], p[-1][1] - f["y"])
              for p, f in zip(msens["drive_paths"], mform)]
    check("model.sensors",
          rung_ok and all(arrive[i] < 0.05 for i in adopters)
          and all(0.0 <= mp["coherence"] <= 2.0 for mp in msens["multipath"]),
          f"the {len(msens['beam_rungs'])} rungs (theta_k = k*GA mod 2pi); the "
          f"{len(adopters)} adopters' drives reach their slots (the max "
          f"{max(arrive[i] for i in adopters):.4f} m; the Si's kappa model is 0 "
          f"-> the driven load, honestly not arrived); the multi-path coherence "
          f"[{min(mp['coherence'] for mp in msens['multipath']):.4f}, "
          f"{max(mp['coherence'] for mp in msens['multipath']):.4f}]")

    # 54: the model's zero-discipline (the FIELD readings carry no bare zeros;
    # the kappa MODEL's 0.0 is a declared model statement, not a reading)
    model_readings = {
        "node_addresses": mnf["addresses"],
        "node_coherence": [{"coherence": n["coherence"],
                            "node_coordinate": n["node_coordinate"],
                            "ladder_rung": n["ladder_rung"]} for n in mnf["nodes"]],
        "modes": [{"f_hz": m["f_hz"], "ladder_rung": m["ladder_rung"],
                   "f_phi_k0_hz": m["f_phi_k0_hz"],
                   "f_phi_k1_hz": m["f_phi_k1_hz"]} for m in mmodes["modes"]],
        "dimensional_readout": ro,
        "clearance": mgeo["clearance"], "proportions": mgeo["proportions"],
        "quasi_neuron": {k: mloc["quasi_neuron"][k] for k in
                         ("node_coordinate", "t_coordinate", "kappa",
                          "coherence", "above_c_crit", "ladder_rung", "freq_hz")},
        "layout_meaning": mloc["layout_meaning"],
        "formation": [{"coupling": f["coupling"],
                       "node_coherence": f["node_coherence"]} for f in mform],
        "multipath": [{"coherence": mp["coherence"], "visibility": mp["visibility"],
                       "delta_m": mp["delta_m"], "a_direct": mp["a_direct"],
                       "a_reflected": mp["a_reflected"],
                       "phase_rad": mp["phase_rad"]} for mp in msens["multipath"]],
    }
    zeros_model = _bare_zero_count(model_readings)
    check("zero_discipline.model", zeros_model == 0,
          f"{zeros_model} bare zeros in the model's FIELD readings (the kappa "
          f"MODEL's 0.0 is a declared model statement, not a reading); the "
          f"grounds substituted {AUDIT['zeros_replaced']}")

    # 55: the missing/empty map is refused honestly
    def _refused(v: Any) -> bool:
        try:
            _require_map(v)
            return False
        except ValueError as exc:
            return "ABSENT" in str(exc) or "EMPTY" in str(exc)
    check("model.require_map",
          _refused(None) and _refused(np.array([])) and _refused(np.zeros((3, 3))),
          "a missing (None), an empty (0-cell) and a wrong-shaped (3x3) map are "
          "refused with the ABSENT/EMPTY honesty (never a zeros array)")

    # 56: the model is computed once and cached
    clear_caches()
    ca = model_data(use_cache=True)
    cb = model_data(use_cache=True)
    check("model.cache", ca is cb and ca["digest"] == cb["digest"]
          and len(_CACHE["model"]) == 1,
          "the model is computed once and cached (the identical payload)")

    # 57: the recipe is outside the digested core
    d_no = model_data(recipe=None, use_cache=False)["digest"]
    d_yes = model_data(recipe={"id": "X", "C_corpus": 1.0},
                       use_cache=False)["digest"]
    check("model.recipe_outside_core", d_no == d_yes,
          "the recipe block is carried outside the digested core (the sensor "
          "run's digest is unchanged by it)")

    ok = all(checks)
    print("=" * 78)
    print(f"THE SENSOR SELF-TEST: {'PASS' if ok else 'FAIL'} "
          f"({sum(checks)}/{len(checks)})")
    return 0 if ok else 1


# ---------------------------------------------------------------------------
def main() -> int:
    if "--selftest" in sys.argv:
        return selftest()
    if "--perf" in sys.argv:
        pr = perf_report()
        print("=" * 78)
        print("THE PERFORMANCE (the DECLARED measurement; 3d-036's deterministic "
              "metric is a count/ratio/residual, never a wall-clock ms)")
        print("=" * 78)
        for k, v in pr.items():
            print(f"  {k}: {v}")
        return 0
    print("=" * 78)
    print("THE SENSOR SUITE — the complete ears, and the build AT the middle")
    print("=" * 78)

    true_occ = ground_truth()
    rng = np.random.default_rng(SOUL_SEED)

    # --- the ears -----------------------------------------------------------
    echo = sense_echolocation_report(true_occ, np.random.default_rng(SOUL_SEED))
    occ_echo, beams = sense_echolocation(true_occ, np.random.default_rng(SOUL_SEED))
    acc = echo["accuracy"]
    print(f"\n1. THE ECHOLOCATION (the phi-harmonic ear): {beams} beams  "
          f"the map accuracy {acc*100:.2f}%")
    print(f"  the beam lattice: the golden-angle rungs "
          f"{echo['lattice']['golden_angle_deg']:.8f} deg x "
          f"{echo['beams_per_anchor']} per anchor "
          f"(the ladder {echo['lattice']['ladder_hz']:.6f} Hz, "
          f"the phi-dwell {echo['lattice']['dwell_s']:.3f} s)")
    print(f"  the coarse channel: the TOF range, the "
          f"{echo['coarse']['range_resolution_m']:.2f} m cell, the "
          f"{echo['coarse']['range_noise_m']*100:.0f} cm noise")
    print(f"  the fine channel: the carrier phase resolution "
          f"{echo['fine']['carrier_resolution_m']*1000:.2f} mm, the beat "
          f"resolution {echo['fine']['beat_resolution_m']*1000:.2f} mm; "
          f"the carrier ambiguity {echo['fine']['carrier_ambiguity_m']*1000:.2f} mm, "
          f"the beat wavelength {echo['fine']['beat_wavelength_m']*1000:.2f} mm")
    print(f"    the fusion error: the mean {echo['fine']['mean_err_m']*1000:.3f} mm "
          f"(the max {echo['fine']['max_err_m']*1000:.3f} mm)")
    print(f"  the multi-path: the direct+reflected coherence "
          f"{echo['multipath']['mean_coherence']:.4f} "
          f"(the min {echo['multipath']['min_coherence']:.4f}, "
          f"the max {echo['multipath']['max_coherence']:.4f}), "
          f"the visibility {echo['multipath']['mean_visibility']:.4f}")
    print(f"  the quasi-neuron: the per-node coherence "
          f"{echo['quasi_neuron']['mean_coherence']:.5f} "
          f"(the min {echo['quasi_neuron']['min_coherence']:.5f}, "
          f"the max {echo['quasi_neuron']['max_coherence']:.5f}), "
          f"the fraction above C_crit "
          f"{echo['quasi_neuron']['fraction_above_c_crit']:.4f}")

    rss_maps = sense_radio_map(true_occ, rng)
    print("2. THE RADIO MAP: the 4 anchors' RSS grids built "
          "(the FSPL: 32.44 + 20log10(d_km) + 20log10(f_MHz))")
    csi_demo = sense_csi_phase((2.0, 1.5), np.random.default_rng(SOUL_SEED))
    print(f"  THE CSI SUB-CARRIER PHASE EAR (the EM ear's fine channel): "
          f"the {csi_demo['n_subcarriers']}-tooth comb + the carrier's phi-rung")
    print(f"    the per-subcarrier phase: the carrier ambiguity "
          f"{csi_demo['carrier_ambiguity_m']*1000:.3f} mm, the phi-ladder beat "
          f"{csi_demo['beat_wavelength_m']*1000:.3f} mm, the comb "
          f"{csi_demo['comb_wavelength_m']:.3f} m")
    print(f"    the resolutions: the carrier "
          f"{csi_demo['carrier_resolution_m']*1000:.3f} mm, the beat "
          f"{csi_demo['beat_resolution_m']*1000:.3f} mm, the comb "
          f"{csi_demo['comb_resolution_m']*1000:.2f} mm")
    print(f"    the multilaterated fix ({csi_demo['fix_xy_m'][0]:.4f}, "
          f"{csi_demo['fix_xy_m'][1]:.4f}) m: the err "
          f"{csi_demo['err_true_m']*1000:.3f} mm, the bound "
          f"{csi_demo['err_m']*1000:.3f} mm, the GDOP {csi_demo['gdop']:.3f}")

    # --- THE ROOM MAPPING + THE GEOMETRY (the layout through the frequencies)
    mapped_origin = free_volume_centroid(occ_echo)[:2]
    mapping = mapping_report(true_occ, true_pos=(2.0, 1.5),
                             rng=np.random.default_rng(SOUL_SEED),
                             origin=mapped_origin)
    nf_map, modes_map = mapping["node_field"], mapping["mode_spectrum"]
    geo_map, loc_map = mapping["geometry"], mapping["location"]
    nfa = nf_map["addresses"]
    print("\n2b. THE ROOM MAPPING + THE GEOMETRY (the layout through the "
          "frequencies)")
    print(f"  THE NODE FIELD: {nf_map['n_nodes']} nodes ({nf_map['n_free']} free "
          f"+ {nf_map['n_occupied']} occupied); the features "
          f"{nf_map['features']}")
    print(f"    the phi-address: the golden coverage "
          f"{nfa['golden_coverage']*100:.1f}% of {BEAMS_PER_ANCHOR} rungs; the "
          f"ladder invariant rel err {nfa['ladder_invariant_rel_err']:.2e}; the "
          f"rungs [{nfa['rung_min']:.3f}, {nfa['rung_max']:.3f}] -> "
          f"[{nfa['freq_min_hz']:.1f}, {nfa['freq_max_hz']:.1f}] Hz")
    print(f"    the per-node coherence [{nfa['min_coherence']:.6f}, "
          f"{nfa['max_coherence']:.6f}] (the mean "
          f"{nfa['mean_coherence']:.6f}); the C_crit wake radius "
          f"{nfa['c_crit_wake_radius_m']*1000:.3f} mm")
    print(f"  THE MODE SPECTRUM (the cavity 724): {modes_map['n_modes']} modes; "
          f"the fundamentals {modes_map['fundamentals']['f100_hz']/1e6:.6f} / "
          f"{modes_map['fundamentals']['f010_hz']/1e6:.6f} / "
          f"{modes_map['fundamentals']['f001_hz']/1e6:.6f} MHz")
    ro = modes_map["dimensional_readout"]
    print(f"    THE DIMENSIONAL READOUT: Lx {ro['Lx_m']:.4f} / Ly "
          f"{ro['Ly_m']:.4f} / Lz {ro['Lz_m']:.4f} m (the ratios "
          f"{ro['Lx_ratio']:.6f} / {ro['Ly_ratio']:.6f} / {ro['Lz_ratio']:.6f}); "
          f"the aspect {ro['aspect_read']:.4f} vs phi (the deviation "
          f"{ro['aspect_phi_deviation']*100:.2f}%)")
    print(f"  THE GEOMETRY: the centroid "
          f"({geo_map['free']['centroid_m'][0]:.4f}, "
          f"{geo_map['free']['centroid_m'][1]:.4f}) m, the free area "
          f"{geo_map['free']['area_m2']:.3f} m^2; the largest free disc r "
          f"{geo_map['clearance']['disc_radius_m']:.4f} m at the cell "
          f"{geo_map['clearance']['disc_cell']}; the medial axis "
          f"{geo_map['clearance']['medial_count']} cells")
    print("    the obstacles: " + "; ".join(
        f"{o['label']} {o['span_cells']} cells / {o['area_m2']:.3f} m^2"
        for o in geo_map["obstacles"]))
    print(f"    the slot lattice: the NN CV "
          f"{geo_map['slot_lattice']['nn_cv']:.4f}, the direction entropy "
          f"{geo_map['slot_lattice']['direction_entropy']:.4f}, the overlaps "
          f"{geo_map['slot_lattice']['overlap_count']}")
    print(f"  THE QUASI-NEURON LOCATION: the fix "
          f"({loc_map['fix_xy_m'][0]:.4f}, {loc_map['fix_xy_m'][1]:.4f}) m, the "
          f"err {loc_map['fix_err_m']*1000:.3f} mm; the node the feature "
          f"{loc_map['layout_meaning']['feature']} (the nearest "
          f"{loc_map['layout_meaning']['nearest_feature']}), the clearance "
          f"{loc_map['layout_meaning']['clearance_m']:.3f} m, the coherence "
          f"{loc_map['quasi_neuron']['coherence']:.6f}")

    # --- THE BUILD ORIGIN: from the map, not hardcoded -----------------------
    free_cells = free_volume_cells(occ_echo)
    origin = geo_map["free"]["centroid_m"]
    print(f"\nTHE BUILD ORIGIN — the mapped free volume's centroid: "
          f"({origin[0]:.2f}, {origin[1]:.2f}) m  ({len(free_cells)} free cells)")

    # the clearance at the origin
    free_r = sum(1 for ix in range(NX) for iy in range(NY)
                 if math.hypot((ix + .5) * CELL - origin[0],
                               (iy + .5) * CELL - origin[1]) <= 0.60
                 and occ_echo[ix, iy] < 0.5)
    tot_r = sum(1 for ix in range(NX) for iy in range(NY)
                if math.hypot((ix + .5) * CELL - origin[0],
                              (iy + .5) * CELL - origin[1]) <= 0.60)
    print(f"  the clearance at the origin (r=0.60 m): {free_r}/{tot_r}")

    # --- the formation AT the origin (the 3d-001 slots ON the free volume) ----
    print("\n3. THE BUILD FORMATION (the 3d-001 lattice, formed AT the origin, "
          "ON the free volume)")
    formation = []
    for i, (name, e) in enumerate(NB.NANOBOT_ENDEMMEMBERS.items()):
        s = geo_map["slots"][i]
        r = math.sqrt((i + 0.5) / 8) * SLOT_RADIUS_M
        a = i * 2.0 * math.pi * (1.0 - 1.0 / PHI)
        fx, fy = origin[0] + r * math.cos(a), origin[1] + r * math.sin(a)
        ix, iy = int(fx / CELL), int(fy / CELL)
        free = bool(occ_echo[ix, iy] < 0.5)
        marker = e["marker"] if isinstance(e["marker"], str) else e["marker"][0]
        formation.append({"name": name, "marker": marker, "x": fx, "y": fy,
                          "coupling": NB.coupling(marker),
                          "kappa": NB.coupling_model(marker),
                          "slot_free": free,
                          "node_golden_index": s["node_golden_index"],
                          "node_coherence": s["node_coherence"],
                          "snapped_xy_m": s["xy_m"]})
        print(f"  {name:8s} the slot ({fx:.2f}, {fy:.2f})  "
              f"{'FREE' if free else 'NUDGE'}  (the golden "
              f"{s['golden_angle_deg']:.4f} deg, the node coherence "
              f"{s['node_coherence']:.5f}, the free cell "
              f"({s['xy_m'][0]:.2f}, {s['xy_m'][1]:.2f}))")
    assert all(f["slot_free"] for f in formation), "a formation slot is blocked"

    # --- the drive to the slots, verified by the range tracking --------------
    print("\n4. THE DRIVE TO THE SLOTS (verified by the range tracking)")
    fix_errs = []
    for f in formation:
        # start: the bot at its detected position (the fingerprint fix's demo)
        sx, sy = f["x"] + 0.5, f["y"] + 0.4
        heard = {f"anchor{ai}": rss_maps[f"anchor{ai}"][int(sx / CELL), int(sy / CELL)]
                 for ai in range(4)}
        # the CSI phase ear disambiguates the RSS fingerprint (the corner-snap)
        csi = sense_csi_phase((sx, sy), np.random.default_rng(SOUL_SEED))
        (fix_ix, fix_iy), fix_err = fingerprint_fix(rss_maps, heard, csi_fix=csi)
        fix = ((fix_ix + .5) * CELL, (fix_iy + .5) * CELL)
        f["fix_pos_err_m"] = math.hypot(fix[0] - sx, fix[1] - sy)
        fix_errs.append(f["fix_pos_err_m"])
        prev = (sx, sy)
        x, y = sx, sy
        cycles = 0
        for t in range(1, 301):
            d = math.hypot(f["x"] - x, f["y"] - y)
            if d < 0.02:
                break
            tr = sense_range_tracking(ANCHORS[0], (x, y), prev)
            prev = (x, y)
            bridge = math.exp(-d / (PHI * 0.30))
            v = f["kappa"] * bridge * 0.10
            x += v * (f["x"] - x) / d
            y += v * (f["y"] - y) / d
            cycles = t
        f["arrival"] = cycles
        f["fix_err_m"] = fix_err
        print(f"  {f['name']:8s} the fix pos err {f['fix_pos_err_m']:.3f} m "
              f"(the bound {f['fix_err_m']*1000:.2f} mm) -> "
              f"the drive {cycles} cycles  (the range tracking: closing="
              f"{sense_range_tracking(ANCHORS[0], (f['x'], f['y']), prev)['closing']})")
    print(f"  THE CORNER-SNAP FIXED: the 8 fix errors "
          f"{[round(v, 3) for v in fix_errs]} m (the max {max(fix_errs):.3f} m, "
          f"all < the 0.10 m cell)")

    # --- the growth AT the formation ----------------------------------------
    print("\n5. THE GROWTH AT THE FORMATION (the phyllo's own machinery)")
    import recipe_book as rbk
    r = rbk.preflight(rbk.RECIPES[0])
    cycles = int(math.ceil(r.get("cycles") or 100))
    from corpus_transport import corpus_concentration
    cc = corpus_concentration(cycles, r.get("required_C") or 2.349)
    couplings = [NB.coupling_model(m) for m in ("Fe", "Ag", "Au", "Ti", "Zn", "Ce")]
    k = 0.02 * (sum(couplings) / len(couplings))
    M = 1e-9
    for n in range(cycles):
        M = M + k * M ** 0.75
    print(f"  the recipe {r['id']}: C_corpus {cc['C_corpus']:.4f} "
          f"{'MEETS' if cc['meets'] else 'growing'}  the form's mass {M:.3e} g")

    # --- the readback --------------------------------------------------------
    form_elements = {"Fe": 0.24, "Ag": 0.18, "Au": 0.10, "Ti": 0.20,
                     "Zn": 0.12, "Ce": 0.16}
    areal = {EL.element(s).z: M * f_ / 1.0 for s, f_ in form_elements.items()}
    sample = FWD.Sample(areal, label="the built form AT the formation")
    e_grid = FWD.np.arange(500.0, 25000.0, 100.0)
    exc = FWD.Excitation(e_grid, FWD.np.full(e_grid.shape, 1.0e6), "the bench flux")
    spec = FWD.forward_spectrum(sample, exc, live_time_s=100.0)
    analysis = INV.analyze(spec)
    detected = sorted(v["element"] for v in analysis.get("elements", {}).values())
    recipe_syms = sorted(form_elements.keys())
    balanced = set(recipe_syms).issubset(set(detected))
    print(f"\n6. THE READBACK: the detected {detected}")
    print(f"  THE GATE: {'BALANCED' if balanced else 'CHECK'} "
          f"(the arranged {recipe_syms} all read)")

    # --- the AoA demo ---------------------------------------------------------
    aoa = sense_aoa(math.radians(42.0), rng=np.random.default_rng(SOUL_SEED))
    print(f"\n7. THE ANGLE-OF-ARRIVAL (the phased-array law 954/713/714): the true "
          f"bearing {aoa['bearing_true_deg']:.1f} deg -> the estimated "
          f"{aoa['bearing_est_deg']:.3f} deg (the err {aoa['err_deg']:.3f} deg, "
          f"the 3-sigma bound {aoa['err_bound_deg']:.3f} deg)")
    print(f"  the array: {aoa['n_ant']} elements at d={aoa['d_ant_m']*1000:.1f} mm "
          f"(lambda/2), the directivity {aoa['directivity']:.1f}, the gain "
          f"{aoa['gain']:.3f}, the field of view +/-{aoa['fov_deg']:.1f} deg "
          f"(the grating ambiguity; the declared model limit), the bearing "
          f"within the FOV: {aoa['in_fov']}")

    # --- the range tracking demo -------------------------------------------------
    rt_demo = sense_range_tracking(ANCHORS[0], (1.0, 1.0), (1.5, 1.2),
                                   rng=np.random.default_rng(SOUL_SEED))
    print(f"\n8. THE RANGE TRACKING (the radar twin): the range "
          f"{rt_demo['range_m']:.4f} m, the closing {rt_demo['closing']}, the "
          f"closing rate {rt_demo['closing_rate_m_s']:.3f} m/s, the Doppler "
          f"{rt_demo['doppler_hz']:.2f} Hz (the declared 2 cm noise)")

    # --- the zero-audit --------------------------------------------------------
    si = grounded(0.0)
    print(f"\n9. THE ZERO-AUDIT: the grounds substituted {AUDIT['zeros_replaced']}, "
          f"the bare zeros {AUDIT['bare_zeros_found']} "
          f"(the ground states {PHI_INV:.4f} <-> {PHI_SQ_INV:.4f}; the average 0.5)")
    assert AUDIT["bare_zeros_found"] == 0

    # --- THE HTML MODEL'S DATA PATH (the digest + the layers) -------------------
    mdl = model_data(true_occ, true_pos=(2.0, 1.5), seed=SOUL_SEED)
    mcore = mdl["core"]
    print(f"\n2c. THE HTML MODEL'S DATA PATH (the sensors' picture of the room)")
    print(f"  the digest {mdl['digest'][:16]}... ({len(mdl['digest'])} hex); "
          f"the layers {mdl['meta']['layers']}")
    print(f"    the node field {int(mcore['node_field']['n_nodes'])} nodes; the "
          f"modes {int(mcore['mode_spectrum']['n_modes'])}; the beams "
          f"{mcore['beams']}; the medial disc r "
          f"{mcore['geometry']['clearance']['disc_radius_m']:.4f} m; the fix "
          f"({mcore['location']['fix_xy_m'][0]:.4f}, "
          f"{mcore['location']['fix_xy_m'][1]:.4f}) m")

    # --- the seal ---------------------------------------------------------------
    report = {
        "run": "THE ROOM MAPPING + GEOMETRY IMPROVED",
        "html_model": {"digest": mdl["digest"], "layers": mdl["meta"]["layers"],
                       "accuracy_pct": mcore["accuracy_pct"],
                       "beams": mcore["beams"],
                       "nodes": int(mcore["node_field"]["n_nodes"]),
                       "modes": int(mcore["mode_spectrum"]["n_modes"]),
                       "medial_disc_m": mcore["geometry"]["clearance"]["disc_radius_m"],
                       "fix_xy_m": mcore["location"]["fix_xy_m"],
                       "law": mdl["meta"]["law"]},
        "echolocation": echo,
        "room_mapping": {
            "node_field": {
                "n_nodes": nf_map["n_nodes"], "n_free": nf_map["n_free"],
                "n_occupied": nf_map["n_occupied"],
                "features": nf_map["features"],
                "addresses": nf_map["addresses"],
                "digest": nf_map["digest"],
                "law": nf_map["law"]},
            "mode_spectrum": {
                "room_m": modes_map["room_m"],
                "n_modes": modes_map["n_modes"],
                "fundamentals": modes_map["fundamentals"],
                "modes": modes_map["modes"],
                "dimensional_readout": modes_map["dimensional_readout"],
                "phi_motion": modes_map["phi_motion"],
                "schumann_analogue": modes_map["schumann_analogue"],
                "law": modes_map["law"]},
            "geometry": {
                "free": geo_map["free"],
                "clearance": geo_map["clearance"],
                "obstacles": geo_map["obstacles"],
                "slot_lattice": geo_map["slot_lattice"],
                "proportions": geo_map["proportions"],
                "slots": [{k: s[k] for k in ("i", "golden_angle_deg",
                                             "radius_m", "ladder_scale",
                                             "cell", "xy_m", "snap_err_m",
                                             "free", "node_golden_index",
                                             "node_ladder_rung",
                                             "node_coherence", "feature")}
                          for s in geo_map["slots"]],
                "law": geo_map["law"]},
            "quasi_neuron_location": {
                "true_pos_m": loc_map["true_pos_m"],
                "fix_xy_m": loc_map["fix_xy_m"],
                "fix_err_m": loc_map["fix_err_m"],
                "fix_bound_m": loc_map["fix_bound_m"],
                "quasi_neuron": loc_map["quasi_neuron"],
                "layout_meaning": loc_map["layout_meaning"],
                "law": loc_map["law"]},
        },
        "sensors": {"echolocation_beams": beams, "map_accuracy": acc,
                    "radio_map": "the 4 anchors' RSS grids (the FSPL)",
                    "csi_phase_ear": {
                        "n_subcarriers": csi_demo["n_subcarriers"],
                        "carrier_ambiguity_mm": csi_demo["carrier_ambiguity_m"] * 1000.0,
                        "beat_wavelength_mm": csi_demo["beat_wavelength_m"] * 1000.0,
                        "comb_wavelength_m": csi_demo["comb_wavelength_m"],
                        "carrier_resolution_mm": csi_demo["carrier_resolution_m"] * 1000.0,
                        "beat_resolution_mm": csi_demo["beat_resolution_m"] * 1000.0,
                        "comb_resolution_mm": csi_demo["comb_resolution_m"] * 1000.0,
                        "fix_xy_m": list(csi_demo["fix_xy_m"]),
                        "err_true_mm": csi_demo["err_true_m"] * 1000.0,
                        "err_bound_mm": csi_demo["err_m"] * 1000.0,
                        "gdop": csi_demo["gdop"],
                        "law": csi_demo["law"]},
                    "rss_coarse_fix": {
                        "corner_snap": ("the 3 all-ABSENT starts (TiO2, CeO2, "
                                        "Fe3O4) snapped to the (0.05,0.05) "
                                        "corner at 3.19-3.41 m; the fix is now "
                                        "the ABSENT mask + the CSI phase "
                                        "channel (R-09/R-15)"),
                        "fix_pos_errs_m": [round(v, 4) for v in fix_errs],
                        "max_fix_pos_err_m": round(max(fix_errs), 4),
                        "cell_m": CELL,
                        "law": "189/205 (the mesh) + 876/249/999 (the phase)"},
                    "range_tracking": {
                        "range_m": rt_demo["range_m"],
                        "closing": rt_demo["closing"],
                        "closing_rate_m_s": rt_demo["closing_rate_m_s"],
                        "doppler_hz": rt_demo["doppler_hz"],
                        "range_noise_m": rt_demo["range_noise_m"],
                        "law": rt_demo["law"]},
                    "aoa": aoa},
        "build_origin": {"x": origin[0], "y": origin[1],
                         "from": "the mapped free volume's centroid",
                         "free_cells": len(free_cells),
                         "clearance": free_r / tot_r},
        "formation": [{k: f[k] for k in ("name", "x", "y", "slot_free",
                                         "arrival", "fix_err_m",
                                         "fix_pos_err_m")}
                      for f in formation],
        "growth": {"recipe": r["id"], "C_corpus": cc["C_corpus"],
                   "meets": cc["meets"], "mass_g": M},
        "readback": {"detected": detected, "balanced": bool(balanced)},
        "zero_discipline": {"grounds_substituted": AUDIT["zeros_replaced"],
                            "bare_zeros": AUDIT["bare_zeros_found"]},
    }
    rc = NB._seal_report(report, "NANOBOT_CHAIN.jsonl")
    print(f"\nsealed: seq {rc['seq']}  hash {rc['hash'][:16]}...  -> NANOBOT_CHAIN.jsonl")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
