# phibed/sniffer/presence.py
# -*- coding: utf-8 -*-
"""phibed/sniffer/presence.py — the OCCUPANCY lane (the person in the room).

This is the wideband-native presence instrument: it reads what the machine's
own radio ACTUALLY reports per poll (the ``netsh wlan show interfaces``
observables) and answers the room's occupancy question with an honest
verdict + an honest grade.

WHY THIS LANE EXISTS (the setup fault it repairs): the OS radio exposes THREE
quantized views of the same analog field —

 * ``Rssi`` (the 1-dB integer lane: STEADY on a strong link, effectively DC);
 * ``Signal`` (the percent lane, ~0.5 dB per step: FAST, ticks while the
   RSSI lane sleeps — measured on the Intel Wi-Fi 6E AX210, 2026-11-22);
 * ``Receive/Transmit rate`` (the adaptation ladder: a live, coarse
   room-plus-traffic signature).

The echolocation lane consumes the CSI matrix. On the OS lane the CSI is the
declared wideband-aggregate representation — so unless the REAL observable
motion is carried into that representation, the downstream estimators read
only representation jitter and a person is STRUCTURALLY invisible. This
module does not depend on that representation: it fuses the raw quantizer
residuals directly (inverse-variance weighting: the 1-dB RSSI lane weighted
by ``1/1.0^2``, the 0.5-dB-class Signal lane by ``1/0.5^2``), then reads:

 * the ACTIVITY INDEX — the median windowed std of the fused series (dB);
 * the MOTION EVENTS — the sustained window bursts above the robust
   (MAD) threshold, with a declared quiet floor;
 * the RESPIRATORY BAND — the peak of the detrended Hann spectrum inside
   the declared human respiratory band (8..30 breaths/min =
   0.1333..0.5 Hz), judged against a SHUFFLE SURROGATE null (the
   falsifiability spine: the real band peak must beat the surrogates —
   a rhythm-shaped series passes, a step or a ramp cannot fake it);
 * the BASELINE DIFFERENTIAL (optional ``--baseline``): the live activity
   and band energy against the empty-room reference, with the built
   presence-ratio threshold (``estimators.PRESENCE_RATIO_THRESHOLD``).

The verdict ``PERSON DETECTED`` requires real evidence: a motion event, a
null-beating respiratory peak, or a baseline ratio at/above the built
threshold. A constant link is spoken as NO OCCUPANCY EVIDENCE — never a
made-up person (Law 171). The rates lane is carried as corroboration only
(it mixes traffic with propagation; it is never fused into the propagation
composite).

Every constant below is DECLARED and documented; the respiratory band is
human physiology (the resting adult at rest: 8..30 breaths per minute).
"""
from __future__ import annotations

import hashlib
import zlib

# HOOKUP (Hookup Piece 6, map row H8): this module's numpy is the finished
# converted NumPy (Dec-14 board F1 — RUN, Python layer only, at its label),
# bound by the overlay road in the piece record: the converted tree's Python
# layer overlaid on the upstream wheel build of the same release (2.5.5),
# which is the converted build's own call path.
# The deciding quantities below — the fused quantizer
# residuals (np.median), the windowed activity std (np.std), the motion
# events, and the respiratory-band spectrum with its shuffle-surrogate
# null — run through it and are read back at those sites (see the
# record). The file carries no math.* site: the binding alone hooks its
# whole deciding chain.
import numpy as np

from phibed import C_CRIT

from .estimators import PRESENCE_EPS, PRESENCE_RATIO_THRESHOLD

#: The RSSI quantizer's least significant step (the OS reports whole dBm).
RSSI_LSB_DB = 1.0
#: The Signal-percent quantizer's step in dB (the declared OS scale: 0..100 %
#: spans approximately -100..-50 dBm, so one percent ~= 0.5 dB).
SIGNAL_PCT_LSB_DB = 0.5
#: The fused composite's activity window (seconds) and its hop.
ACTIVITY_WINDOW_S = 2.0
ACTIVITY_HOP_S = 0.5
#: The motion-events gate: a window must exceed this MAD multiple of the
#: window-std distribution (robust), or the declared quiet floor below.
MOTION_MAD_MULT = 3.5
#: The quiet-floor fallback (dB) when the window distribution is flat.
QUIET_FLOOR_DB = 0.30
#: The shortest event, in windows, to count as motion (declared).
EVENT_MIN_WINDOWS = 1
#: The declared human respiratory band (resting adult): 8..30 breaths/min.
BR_LO_HZ = 8.0 / 60.0
BR_HI_HZ = 30.0 / 60.0
#: The shortest analysis window for the respiratory band (Nyquist for
#: 8 breaths/min needs >= 15 s; the declared practical minimum is 30 s).
BREATH_MIN_DURATION_S = 30.0
#: The surrogate-null size (the shuffles that define "luck") and the gate.
SURROGATE_COUNT = 100
SURROGATE_CONFIDENCE_GATE = 0.95
#: The shortest series the analyser accepts (the loaded file's own floor
#: is higher; this is the module's floor).
MIN_SAMPLES = 8


def _fuse_residuals(rssi: np.ndarray, sig: np.ndarray | None) -> np.ndarray:
    """The fused residual series (dB): the inverse-variance quantizer blend.

    ``x_i = (w_r*(rssi_i - med_rssi) + w_s*(sig_i - med_sig)) / (w_r + w_s)``
    with ``w = 1/LSB^2`` per quantizer. When the Signal lane is absent the
    weights collapse to the RSSI lane alone (the built residual — the
    degenerate parity with the rssi-only capture).
    """
    r = np.asarray(rssi, dtype=float)
    dr = r - float(np.median(r))
    if sig is None or len(sig) != len(r) or np.all(~np.isfinite(sig)):
        return dr
    s = np.asarray(sig, dtype=float)
    ds = s - float(np.median(s))
    w_r = 1.0 / (RSSI_LSB_DB ** 2)
    w_s = 1.0 / (SIGNAL_PCT_LSB_DB ** 2)
    return (w_r * dr + w_s * ds) / (w_r + w_s)


def _windows_std(x: np.ndarray, dt: float) -> tuple[np.ndarray, np.ndarray]:
    """The windowed std (the activity trace) + the windows' centers (s)."""
    n_win = max(1, int(round(ACTIVITY_WINDOW_S / max(dt, 1e-6))))
    hop = max(1, int(round(ACTIVITY_HOP_S / max(dt, 1e-6))))
    stds, centers = [], []
    for start in range(0, max(1, len(x) - n_win + 1), hop):
        chunk = x[start:start + n_win]
        if len(chunk) < 2:
            continue
        stds.append(float(np.std(chunk)))
        centers.append(start * dt)
    return np.asarray(stds, dtype=float), np.asarray(centers, dtype=float)


def _motion_events(win_std: np.ndarray, centers: np.ndarray) -> list[dict]:
    """The sustained bursts above the robust threshold (the motion events)."""
    if len(win_std) == 0:
        return []
    med = float(np.median(win_std))
    mad = float(np.median(np.abs(win_std - med)))
    thr = max(QUIET_FLOOR_DB, med + MOTION_MAD_MULT * mad)
    events = []
    run: list[int] = []
    for i, v in enumerate(win_std):
        if v >= thr:
            run.append(i)
        elif run:
            if len(run) >= EVENT_MIN_WINDOWS:
                seg = win_std[run[0]:run[-1] + 1]
                events.append({
                    "t_start_s": float(centers[run[0]]),
                    "t_end_s": float(centers[run[-1]]),
                    "peak_db": float(np.max(seg)),
                    "threshold_db": float(thr),
                })
            run = []
    if len(run) >= EVENT_MIN_WINDOWS:
        seg = win_std[run[0]:run[-1] + 1]
        events.append({
            "t_start_s": float(centers[run[0]]),
            "t_end_s": float(centers[run[-1]]),
            "peak_db": float(np.max(seg)),
            "threshold_db": float(thr),
        })
    return events


def _seed_of(*parts: np.ndarray) -> int:
    """The replayable seed: a digest of the analysed observations."""
    h = hashlib.sha256()
    for p in parts:
        h.update(np.ascontiguousarray(p, dtype=np.float64).tobytes())
    return int.from_bytes(h.digest()[:4], "big")


def _breath_band(x: np.ndarray, dt: float, seed: int,
                 n_surrogates: int = SURROGATE_COUNT) -> dict:
    """The respiratory-band readout with the shuffle-surrogate null.

    The real series' Hann spectrum peak inside the declared band is judged
    against ``SURROGATE_COUNT`` shuffled copies (order destroyed, histogram
    kept). ``confidence`` = the fraction of surrogates the real peak beats;
    detection at/above ``SURROGATE_CONFIDENCE_GATE``. Replayable: the
    surrogate draw is seeded from the series itself.
    """
    out = {
        "analyzed": False,
        "detected": False,
        "freq_hz": None,
        "within_declared_band": False,
        "confidence": 0.0,
        "peak_ratio_vs_neighbor": None,
        "surrogates": int(n_surrogates),
        "gate": SURROGATE_CONFIDENCE_GATE,
        "band_hz": [float(BR_LO_HZ), float(BR_HI_HZ)],
    }
    n = len(x)
    if n < max(MIN_SAMPLES, int(BREATH_MIN_DURATION_S / max(dt, 1e-6))):
        return out
    duration = n * dt
    xc = x - np.polyval(np.polyfit(np.arange(n), x, 1), np.arange(n))
    xc = np.asarray(xc, dtype=float)
    w = np.hanning(n)
    spec = np.abs(np.fft.rfft(xc * w))
    freqs = np.fft.rfftfreq(n, d=dt)
    nyq = float(freqs[-1]) if len(freqs) else 0.0
    if nyq <= BR_LO_HZ:
        return out
    band = (freqs >= BR_LO_HZ) & (freqs <= BR_HI_HZ)
    if not band.any():
        return out
    mag = float(np.max(spec[band]))
    fb = float(freqs[band][int(np.argmax(spec[band]))])
    # the surrogate null: shuffled copies, same draw budget, seeded
    rng = np.random.default_rng(seed)
    wins = 0
    for _ in range(n_surrogates):
        sh = xc[rng.permutation(n)]
        s_spec = np.abs(np.fft.rfft(sh * w))
        s_mag = float(np.max(s_spec[band]))
        if mag > s_mag:
            wins += 1
    conf = wins / float(n_surrogates)
    # the neighbor-band comparison (the same-width band above the declared
    # one — a broadband rumble fills both; a rhythm fills the band, not the
    # neighbor)
    nbr_lo, nbr_hi = BR_HI_HZ, min(BR_HI_HZ + (BR_HI_HZ - BR_LO_HZ), nyq)
    nbr = (freqs >= nbr_lo) & (freqs <= nbr_hi)
    nbr_mag = float(np.max(spec[nbr])) if nbr.any() else 0.0
    ratio = (mag / nbr_mag) if nbr_mag > PRESENCE_EPS else None
    out.update({
        "analyzed": True,
        "detected": bool(conf >= SURROGATE_CONFIDENCE_GATE),
        "freq_hz": fb,
        "within_declared_band": bool(BR_LO_HZ <= fb <= BR_HI_HZ),
        "confidence": float(conf),
        "peak_ratio_vs_neighbor": None if ratio is None else float(ratio),
        "duration_s": float(duration),
    })
    return out


def _packet_fields(packets: list) -> tuple[np.ndarray, np.ndarray | None,
                                            np.ndarray]:
    """Extract (timestamps, rssi, signal_pct) from the packet dicts.

    Absent fields stay absent (Law 171): a packet without ``rssi_dbm``
    contributes NaN and is masked out; a file with fewer than
    ``MIN_SAMPLES`` finite samples refuses the analysis.
    """
    t, r, s = [], [], []
    for p in packets:
        if not isinstance(p, dict):
            continue
        rv = p.get("rssi_dbm")
        if rv is None:
            continue
        t.append(float(p.get("timestamp", 0.0)))
        r.append(float(rv))
        sv = p.get("signal_pct")
        s.append(float(sv) if sv is not None else np.nan)
    return (np.asarray(t, dtype=float), np.asarray(r, dtype=float),
            np.asarray(s, dtype=float) if s else None)


def analyze_presence(packets: list,
                     baseline_packets: list | None = None,
                     n_surrogates: int | None = None,
                     seed: int | None = None) -> dict:
    """The occupancy verdict from the real per-poll radio observables.

    ``packets``: the live file's packet dicts (the live feed). ``baseline
    _packets``: the optional empty-room feed — when present, the live
    activity and band energy are also judged DIFFERENTIALLY against it
    (the built presence-ratio threshold). The verdict's honest grade is
    spoken; a constant link reads as no-occupancy-evidence, never a made
    -up person (Law 171).
    """
    n_surr = (SURROGATE_COUNT if n_surrogates is None
              else int(n_surrogates))
    ts, rssi, sig = _packet_fields(packets)
    n = len(rssi)
    if n < MIN_SAMPLES:
        return {
            "law": "Law 171 (the field never invents; absent is spoken)",
            "occupancy": "INSUFFICIENT FEED",
            "grade": "ABSENT",
            "n_samples": n,
            "min_samples": MIN_SAMPLES,
            "declaration": ("fewer than the minimum finite samples; the "
                            "occupancy verdict is DROPPED (never a "
                            "partial reading)"),
        }
    dt = float(np.median(np.diff(ts))) if n > 1 and np.all(np.diff(ts) > 0) \
        else 0.0
    finite_sig = sig if (sig is not None and np.any(np.isfinite(sig))) else None
    x = _fuse_residuals(rssi, finite_sig)
    seed_parts = [ts, rssi]
    if finite_sig is not None:
        seed_parts.append(finite_sig)
    s_seed = seed if seed is not None else _seed_of(*seed_parts)
    win_std, centers = _windows_std(x, dt)
    events = _motion_events(win_std, centers) if len(win_std) else []
    activity = float(np.median(win_std)) if len(win_std) else 0.0
    duration = float(ts[-1] - ts[0]) if n > 1 else 0.0
    breath = _breath_band(x, dt if dt > 0 else 0.1, s_seed,
                          n_surrogates=n_surr)

    # the baseline differential (the empty-room reference): MULTI-STATISTIC.
    # A single statistic (the median windowed std) reads 0.0 on sparse
    # quantizer feeds (long flat stretches punctuated by real steps), so
    # the differential compares FOUR statistics — the median windowed
    # std, the mean windowed std, the total-variation RATE (dB per
    # second, the step-density view), and the motion-event RATE (events
    # per minute) — with the band-peak magnitude when both sides have
    # theirs. A statistic whose BASELINE denominator is 0 is ABSENT
    # (spoken, never zero-filled); the differential passes when ANY
    # present statistic reaches the built presence-ratio threshold.
    diff = None
    if baseline_packets:
        b_ts, b_rssi, b_sig = _packet_fields(baseline_packets)
        if len(b_rssi) >= MIN_SAMPLES:
            bx = _fuse_residuals(
                b_rssi, b_sig if (b_sig is not None
                                  and np.any(np.isfinite(b_sig))) else None)
            b_dt = (float(np.median(np.diff(b_ts)))
                    if len(b_ts) > 1 and np.all(np.diff(b_ts) > 0) else 0.0)
            b_eff = b_dt if b_dt > 0 else dt or 0.1
            b_std, _ = _windows_std(bx, b_eff)
            b_act_med = (float(np.median(b_std)) if len(b_std) else 0.0)
            b_act_mean = (float(np.mean(b_std)) if len(b_std) else 0.0)
            b_ev = _motion_events(b_std, np.zeros_like(b_std)) \
                if len(b_std) else []
            b_dur = (float(b_ts[-1] - b_ts[0])
                     if len(b_ts) > 1 else 0.0)
            b_tv = (float(np.mean(np.abs(np.diff(bx)))) / max(b_eff, 1e-6)
                    if len(bx) > 1 else 0.0)
            live_act_mean = (float(np.mean(win_std)) if len(win_std)
                             else 0.0)
            live_tv = (float(np.mean(np.abs(np.diff(x)))) / max(dt, 1e-6)
                       if len(x) > 1 else 0.0)
            live_ev_rate = (len(events) / max(duration / 60.0, 1e-6)
                            if duration > 0 else 0.0)
            b_ev_rate = (len(b_ev) / max(b_dur / 60.0, 1e-6)
                         if b_dur > 0 else 0.0)
            stats = []

            def _stat(name, lv, bv):
                ratio = (lv / bv) if bv > PRESENCE_EPS else None
                stats.append({
                    "stat": name,
                    "live": lv,
                    "baseline": bv,
                    "ratio": (None if ratio is None else float(ratio)),
                    "pass": bool(ratio is not None
                                 and ratio >= PRESENCE_RATIO_THRESHOLD),
                    "absent": bool(bv <= PRESENCE_EPS),
                })

            _stat("window_std_median_db", activity, b_act_med)
            _stat("window_std_mean_db", live_act_mean, b_act_mean)
            _stat("tv_rate_db_per_s", live_tv, b_tv)
            _stat("event_rate_per_min", live_ev_rate, b_ev_rate)
            # the band magnitudes are judged inside _breath_band's
            # surrogate null — STRICTER than a ratio test, so no band
            # statistic rides here
            any_pass = any(s["pass"] for s in stats)
            absent = [s["stat"] for s in stats if s["absent"]]
            diff = {
                "stats": stats,
                "baseline_activity_db": b_act_med,
                "activity_ratio": (stats[0]["ratio"]
                                   if stats and stats[0]["ratio"] is not None
                                   else None),
                "ratio_threshold": float(PRESENCE_RATIO_THRESHOLD),
                "ratio_pass": any_pass,
                "absent_stats": absent,
                "method": ("the MULTI-STATISTIC differential against the "
                           "empty-room reference: median/mean windowed "
                           "std, total-variation rate, event rate — the "
                           "built presence ratio at/above any one passes; "
                           "a statistic with a zero baseline denominator "
                           "is ABSENT (spoken, never zero-filled)"),
            }

    detected_motion = len(events) > 0
    detected_breath = bool(breath.get("detected"))
    ratio_pass = bool(diff and diff["ratio_pass"])
    person = bool(detected_motion or detected_breath or ratio_pass)

    evid = []
    if detected_motion:
        evid.append(f"{len(events)} motion event(s)")
    if detected_breath:
        evid.append(
            f"a respiratory-band peak at {breath['freq_hz']:.4f} Hz beating "
            f"{breath['confidence']:.0%} of the surrogates")
    if ratio_pass:
        passing = [s["stat"] for s in diff["stats"] if s["pass"]]
        evid.append("the differential at/above the built threshold "
                    f"{PRESENCE_RATIO_THRESHOLD} on "
                    + ", ".join(passing))
    if person:
        verdict = "PERSON DETECTED"
        decl = ("the occupancy verdict is the fused wideband evidence: "
                + " + ".join(evid)
                + "; the verdict uses the built presence threshold(s) and "
                "the shuffle-surrogate null — a constant link reads as no "
                "evidence, never a made-up person (Law 171)")
    else:
        verdict = "NO OCCUPANCY EVIDENCE"
        decl = ("the link sat inside its quantizer noise (no motion event, "
                "no null-beating respiratory peak"
                + ("" if diff is None else
                   ", the activity ratio below the built threshold")
                + "); the person is NOT claimed (absent is spoken, "
                "Law 171)")

    return {
        "law": ("the occupancy lane: the fused quantizer residuals "
                "(RSSI 1-dB + Signal-percent ~0.5-dB, inverse-variance "
                "weights) — the activity index, the motion events, the "
                f"respiratory band ({BR_LO_HZ:.4f}..{BR_HI_HZ:.4f} Hz) "
                "judged against the shuffle-surrogate null; the "
                "differential uses the built presence-ratio threshold"),
        "occupancy": verdict,
        "grade": "[REAL] (the radio's own per-poll reads)",
        "n_samples": n,
        "duration_s": duration,
        "dt_s": dt,
        "signal_lane_present": bool(finite_sig is not None),
        "fusion_weights": {
            "rssi": 1.0 / RSSI_LSB_DB ** 2,
            "signal_pct": (None if finite_sig is None
                           else 1.0 / SIGNAL_PCT_LSB_DB ** 2)},
        "activity_index_db": activity,
        "n_motion_events": len(events),
        "motion_events": events,
        "breathing": breath,
        "baseline_differential": diff,
        "confidence": (max((breath.get("confidence") or 0.0),
                           1.0 if person and detected_breath else 0.0)
                       if person else 0.0),
        "c_crit": float(C_CRIT),
        "declaration": decl,
        "seed": int(s_seed),
    }


def load_packet_list(path) -> list:
    """The packet dicts of a recorded feed (for the presence lane).

    Raises ``ValueError`` when the file is not a packet feed — the caller
    speaks the refusal (never a partial reading).
    """
    import json
    from pathlib import Path
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    pk = doc.get("packets") if isinstance(doc, dict) else None
    if not isinstance(pk, list):
        raise ValueError("the feed carries no packet list")
    return pk
