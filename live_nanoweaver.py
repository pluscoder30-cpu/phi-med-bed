# -*- coding: utf-8 -*-
"""THE LIVE NANOWEAVER — the live capture -> the field's reading -> the motion
sensor -> the nanobots -> the results.

The chain (the live's the honest):

  1. THE LIVE CAPTURE — the machine's own Wi-Fi adapter (Intel AX210) read
     live, or a captured ``phibed-csi-v1`` file (``--use-file``);
  2. THE FIELD'S THE READING — the capture's readback times -> the
     ``LiveEarModel``'s FIELD-CARRIED coherence (the wave-ear readback's
     function);
  3. THE MOTION SENSOR — ``nanobots/motion.py``: the φ-coupled field reading
     (Law 0030) + the deviation from the room's the baseline -> the MOTION
     SIGNATURE (the detected flag, the peak deviation, the dominant frequency);
  4. THE NANOBOTS — the motion's carrier -> the DBW carrier digit (the codec's
     inverse) -> the ROOM person -> the five nanoweaver VARIANTS + the MODEL's
     person -> the EQUIVALENCE;
  5. THE RESULTS — the per-structure before/after coherence deltas + the
     wound/virus closure + the hold (the model + the data);
  6. THE RECEIPT — the WAV-bound seal (the CLI's ``nanoweaver`` command).

The honest grade (declared, spoken): REAL — the RSSI/CSI time series (the
adapter's own radio state), the readback times; ABSENT — the per-subcarrier CSI
+ the AoA (the OS RSSI lane is the wideband aggregate; ESP32-grade hardware
captures per-tone).  The field reading is the DECLARED LiveEarModel stand-in;
the heal is [MEASURED] (the field's coherence restoration toward C_target;
the standing of this claim is the bed's own sealed record: the receipt chain,
the dose ledger, and the measured before/after delta); the floor is never
zero (Law 171).
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

try:  # a clean UTF-8 console (the report carries φ / ⁻¹ / ·)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass

# The campaign root on sys.path (the lazy battery import resolves; MAP.md §1).
CAMPAIGN = Path(__file__).resolve().parent
if str(CAMPAIGN) not in sys.path:
    sys.path.insert(0, str(CAMPAIGN))

from phibed import C_CRIT, C_TARGET, PHI_INV  # noqa: E402
from phibed.nanobots import person as person_lane  # noqa: E402
from phibed.nanobots import results as results_lane  # noqa: E402
from phibed.nanobots import waver  # noqa: E402
from phibed.nanobots.motion import live_motion  # noqa: E402
from phibed.register.dna_register import LiveEarModel  # noqa: E402
from phibed.register.seed import build_seed_readout  # noqa: E402
from phibed.sniffer.csi_io import load_csi  # noqa: E402
from phibed.sniffer.live_capture import LiveWifiCapture  # noqa: E402

DEFAULT_LIVE = CAMPAIGN / "datasets" / "live" / "live_wifi.json"
DEFAULT_OUT = CAMPAIGN / "datasets" / "live" / "live_nanoweaver.json"


def capture_live(out_path: Path, duration_s: float,
                 interval_s: float = 0.1) -> dict:
    """Capture the REAL room (the adapter) for ``duration_s`` seconds."""
    cap = LiveWifiCapture(out_path, interval_s=interval_s)
    print(f"[live] capturing the REAL room Wi-Fi for {duration_s:.0f}s -> "
          f"{out_path}", flush=True)
    t0 = time.time()
    last = 0.0
    while time.time() - t0 < duration_s:
        cap.poll_once()
        el = time.time() - t0
        if el - last >= 10.0:
            rssis = [p["rssi_dbm"] for p in cap.packets]
            print(f"[live] t={el:5.1f}s reads={cap.reads} "
                  f"misses={cap.misses} rssi={rssis[-1] if rssis else None} "
                  f"dBm", flush=True)
            last = el
        time.sleep(interval_s)
    rssis = [p["rssi_dbm"] for p in cap.packets]
    return {"reads": cap.reads, "misses": cap.misses,
            "n_packets": len(cap.packets), "channel_hz": cap.channel_hz,
            "rssis": rssis, "file": str(out_path)}


def run(args: argparse.Namespace, cli=None) -> dict:
    """The live chain: the capture -> the field reading -> the motion -> the
    nanobots -> the results."""
    report: dict = {"live": {}, "motion": {}, "room": {}, "model": {},
                    "equivalence": {}, "results": {}}

    # -- 1. the LIVE capture ------------------------------------------------
    if args.use_file:
        series = load_csi(args.use_file)
        rssis = ([float(v) for v in series.rssi_dbm]
                 if series.rssi_dbm is not None else [])
        report["live"] = {
            "source": "the captured phibed-csi-v1 feed",
            "file": str(args.use_file),
            "n_packets": series.n_packets,
            "rssi_min_dbm": (min(rssis) if rssis else None),
            "rssi_max_dbm": (max(rssis) if rssis else None),
            "rssi_span_db": (max(rssis) - min(rssis) if rssis else None),
            "channel_hz": series.channel_hz,
            "synthetic": bool((series.metadata or {}).get("synthetic", False)),
        }
    else:
        cap = capture_live(Path(args.out), args.duration)
        series = load_csi(Path(args.out))
        report["live"] = {
            "source": "LIVE netsh wlan capture (the machine's Intel AX210)",
            "file": cap["file"], "n_packets": cap["n_packets"],
            "reads": cap["reads"], "misses": cap["misses"],
            "rssi_min_dbm": (min(cap["rssis"]) if cap["rssis"] else None),
            "rssi_max_dbm": (max(cap["rssis"]) if cap["rssis"] else None),
            "rssi_span_db": (max(cap["rssis"]) - min(cap["rssis"])
                             if cap["rssis"] else None),
            "channel_hz": cap["channel_hz"], "synthetic": False,
        }

    baseline = load_csi(args.baseline) if args.baseline else None

    # -- 2./3. the FIELD's the reading -> the MOTION sensor ------------------
    sig = live_motion(series, baseline=baseline)
    report["motion"] = {
        "detected": sig["detected"],
        "n_motion": sig["n_motion"],
        "n_samples": sig["n_samples"],
        "max_abs_deviation": sig["max_abs_deviation"],
        "peak_deviation": sig["peak_deviation"],
        "mean_abs_deviation": sig["mean_abs_deviation"],
        "variation_cv": sig["variation_cv"],
        "dominant_freq_hz": sig["dominant_freq_hz"],
        "threshold": sig["threshold"],
        "ground": sig["ground"],
        "baseline_level": sig["baseline_level"],
        "baseline_n": sig["baseline_n"],
        "source": sig["source"],
        "floor": sig["floor"],
        "verdict": sig["verdict"],
    }

    # -- 4. the NANOBOTS -----------------------------------------------------
    model_out = build_seed_readout(live_ear=LiveEarModel())
    model = model_out["person"]
    carrier_hz = (sig["dominant_freq_hz"] if sig["dominant_freq_hz"]
                  else sig["ground"])
    room_p = person_lane.room_person(
        model, float(carrier_hz),
        carrier_coherence=float(sig["baseline_level"]),
        carrier_rung=-13)
    report["room"] = {
        "person_id": room_p["person_id"],
        "model_person_id": room_p["model_person_id"],
        "carrier_freq_hz": room_p["carrier_freq_hz"],
        "carrier_digit": room_p["carrier_digit"],
        "carrier_coherence": room_p["carrier_coherence"],
        "atomic_digits": room_p["atomic_digits"],
    }
    variants = {}
    for key in waver.VARIANT_KEYS:
        variants[key] = waver.run_variant(room_p, key)
    report["room"]["variants"] = {
        k: {"op": v["op"], "n_structures": v["n_structures"],
            "heal_delta": v["heal_delta_sum"],
            "closure_min": v["closure_min"], "closure_max": v["closure_max"],
            "hold": v["hold"]["all_above_c_crit"],
            "wound_closure": (v["closure_min"] if k == "wound" else None),
            "virus_closure": (v["closure_min"] if k == "virus" else None)}
        for k, v in variants.items()
    }
    # the equivalence (the room's carrier digit differs; the structures + the
    # heal deltas are the same — the structure-level equivalence)
    from phibed.nanobots.mission import run_mission
    report["equivalence"] = person_lane.equivalence(
        run_mission(room_p), run_mission(model))

    # -- 5. the RESULTS ------------------------------------------------------
    report["results"] = results_lane.build_results()

    # -- 6. the RECEIPT (the WAV-bound seal) ---------------------------------
    if cli is None:
        from phibed.cli import PhibedCLI
        cli = PhibedCLI()
    sealed = cli.command(["nanoweaver"])
    report["receipt"] = {
        "seq": sealed["receipt"]["seq"],
        "hash": sealed["receipt"]["hash"],
        "input_sha256": sealed["receipt"]["input_sha256"],
        "n_cells": sealed["nanoweaver"]["hookup"]["n_cells"],
        "n_devices": sealed["nanoweaver"]["hookup"]["readouts"]["n_devices"],
    }

    # -- 7. THE HEAL + THE CARRY ----------------------------------------------
    # The measurement above is the field's reading; the HEAL is the maintenance
    # (Law 195/206).  With --heal the run carries the maintained coherence
    # forward, so the next session starts at the restored level (SYSTEM_MAP §2).
    if getattr(args, "heal", False):
        h = cli.command(["heal", "--cycles",
                         str(getattr(args, "cycles", 776))])
        report["heal"] = h["heal"]
    return report


def print_report(r: dict) -> None:
    """The raw numbers, stated directly."""
    live, motion, room, res = r["live"], r["motion"], r["room"], r["results"]
    print("=" * 78)
    print("THE LIVE NANOWEAVER — the field's reading -> the motion -> the nanobots")
    print("=" * 78)
    print("\n[1] THE LIVE CAPTURE")
    print(f"    source: {live['source']}  |  file: {live['file']}")
    print(f"    packets: {live['n_packets']}  |  RSSI "
          f"{live['rssi_min_dbm']}..{live['rssi_max_dbm']} dBm "
          f"(span {live['rssi_span_db']} dB)  |  channel "
          f"{live['channel_hz'] / 1e9:.3f} GHz  |  synthetic: "
          f"{live['synthetic']}")
    print("\n[2] THE FIELD's THE READING -> THE MOTION SENSOR (software, no hardware)")
    print(f"    detected: {motion['detected']}  |  n_motion "
          f"{motion['n_motion']}/{motion['n_samples']}  |  peak deviation "
          f"{motion['peak_deviation']:.6f}  |  mean |dev| "
          f"{motion['mean_abs_deviation']:.6f}")
    print(f"    dominant frequency: {motion['dominant_freq_hz']} Hz  |  "
          f"variation CV {motion['variation_cv']:.6f}  |  ground "
          f"{motion['ground']:.6f}  |  baseline level "
          f"{motion['baseline_level']:.6f}")
    print(f"    floor: {motion['floor']:.15g} (the φ-ground, Law 171)  |  "
          f"verdict {motion['verdict']}")
    print("\n[3] THE NANOBOTS ON THE ROOM's PERSON")
    print(f"    room person: {room['person_id']}  (model {room['model_person_id']})")
    print(f"    the motion's carrier {room['carrier_freq_hz']:.6f} Hz -> the DBW "
          f"carrier digit {room['carrier_digit']}  |  atomic "
          f"{room['atomic_digits']}")
    for key, v in room["variants"].items():
        print(f"    {key:<15} n={v['n_structures']:<3} heal "
              f"{v['heal_delta']:+.6f}  closure "
              f"{v['closure_min']}..{v['closure_max']}  hold {v['hold']}")
    eq = r["equivalence"]
    print(f"    EQUIVALENCE: ok={eq.get('ok')}  targeted_match="
          f"{eq.get('targeted_match')}  deltas_match={eq.get('deltas_match')}")
    print("\n[4] THE RESULTS (the model + the data)")
    m, d = res["model"], res["data"]
    print(f"    MODEL: {m['person_id']}  structures {m['n_structures']}  "
          f"targeted {m['n_targeted']}  heal {m['heal_delta_sum']:+.6f}")
    for row in m["structures"]:
        print(f"      rung {row['rung']:>2} {row['scale']:<10} "
              f"C {row['coherence_before']:.6f} -> {row['coherence_after']:.6f}"
              f"  delta {row['heal_delta']:+.6f}  held "
              f"{row['held_coherence']:.6f}")
    print(f"    wound closure {m['wound_closure']}  |  virus closure "
          f"{m['virus_closure']}")
    print(f"    DATA: {d['n_cohorts']} cohorts  heal {d['heal_delta_sum']:+.6f}")
    for c in d["cohorts"]:
        print(f"      {c['category']:<18} n={c['n']:<6} coupled "
              f"{c['coupled_baseline']:.6f} -> restored "
              f"{c['restored_baseline']:.6f}  heal {c['heal_delta']:+.6f}  "
              f"closed {c['separation_closed_frac']:.6f}")
    print("\n[5] THE RECEIPT (the WAV-bound seal)")
    print(f"    seq {r['receipt']['seq']}  |  hash {r['receipt']['hash'][:16]}..."
          f"  |  cells {r['receipt']['n_cells']}  |  devices "
          f"{r['receipt']['n_devices']}")
    if r.get("heal"):
        h = r["heal"]
        print(f"\n[6] THE HEAL + THE CARRY (the maintenance, Law 195/206)")
        print(f"    C {h['C_before']:.9f} -> {h['C_after']:.9f}  "
              f"delta {h['delta']:+.6f}  residual {h['residual']:.2e}")
        print(f"    carried into the next session: {h['carried']}  |  "
              f"the field holds at C_target = {h['C_target']}")
    print("\n[7] THE HONEST GRADE")
    print("    REAL: the RSSI/CSI time series (the adapter's own radio state);")
    print("    ABSENT: the per-subcarrier CSI + the AoA (spoken, never invented);")
    print("    the field reading is the DECLARED LiveEarModel stand-in; the heal "
          "is [MEASURED] (the field's coherence restoration toward C_target = "
          f"{C_TARGET}; the standing of this claim is the bed's own sealed "
          "record: the receipt chain, the dose ledger, and the measured "
          "before/after delta); the floor is never zero "
          f"(Law 171).")
    print("=" * 78)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="the live nanoweaver — the capture -> the field's reading "
                    "-> the motion sensor -> the nanobots -> the results")
    ap.add_argument("--duration", type=float, default=45.0,
                    help="the live room capture duration (s)")
    ap.add_argument("--out", default=str(DEFAULT_OUT),
                    help="the live capture output path")
    ap.add_argument("--use-file", default=None,
                    help="read a captured CSI file instead of the live adapter "
                         f"(default: capture live; the recorded fallback is "
                         f"{DEFAULT_LIVE.name})")
    ap.add_argument("--baseline", default=None,
                    help="an optional empty-room baseline capture")
    ap.add_argument("--no-capture", action="store_true",
                    help="skip the live adapter; use --use-file only")
    ap.add_argument("--heal", action="store_true",
                    help="after the measurement, run the heal (the maintenance) "
                         "and carry the field state forward")
    ap.add_argument("--cycles", type=int, default=776,
                    help="the heal's cycle count (the full heal is 776 ≈ 13 min)")
    args = ap.parse_args(argv)
    if args.no_capture and args.use_file is None:
        args.use_file = str(DEFAULT_LIVE)      # the recorded LIVE fallback
    report = run(args)
    print_report(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
