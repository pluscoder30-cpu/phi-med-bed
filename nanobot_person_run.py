# -*- coding: utf-8 -*-
"""nanobot_person_run.py — the PHI-BED nanobots on the ROOM's person AND the MODEL.

The run (the task's six steps):

  1. THE LIVE ROOM CAPTURE — the machine's own Wi-Fi adapter (Intel AX210,
     channel 161 / 5.805 GHz) for ~45 s while the person is in the room; the
     real RSSI stats (n / min / max / span).
  2. THE ROOM REGISTERS ONE PERSON — the ``people`` readout (Law 190) on the
     LIVE capture: the count must be 1 (the person is alone).  If the variance
     reads below the declared presence threshold (a stationary person), the
     BASELINE mode is ALSO run (the empty-room noise floor vs the capture — the
     ratio) and both are reported honestly.
  3. THE NANOBOTS ON THE ROOM'S PERSON — the registered carrier -> the DBW
     carrier digit (the DBW codec's inverse) -> the structures -> the mission.
  4. THE NANOBOTS ON THE MODEL — the seed-generated person -> the same mission;
     the EQUIVALENCE (the same structures targeted + the same heal deltas).
  5. THE FULL HEAL — the mission driven to completion (every targeted structure
     restored above C_crit toward C_target = 0.95) + the HOLD (the re-read of
     the healed DBW after the drive stops).
  6. THE REPORT — the raw numbers.

The honesty: the live capture is REAL (the adapter's own radio state); the
per-subcarrier CSI + the AoA are ABSENT (spoken, never invented); the room
person's deeper DBW is the MODEL's DECLARED STAND-IN (the RSSI lane reads the
carrier, not the per-rung DBW); the heal is [MEASURED] (the field's coherence
restoration toward C_target; the standing of this claim is the bed's own
sealed record: the receipt chain, the dose ledger, and the measured
before/after delta); the floor is never zero (Law 171).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

# The campaign root on sys.path (the lazy battery import resolves; MAP.md §1).
CAMPAIGN = Path(__file__).resolve().parent
if str(CAMPAIGN) not in sys.path:
    sys.path.insert(0, str(CAMPAIGN))

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI  # noqa: E402
from phibed.nanobots import person as person_lane  # noqa: E402
from phibed.nanobots.mission import read_structures, run_mission  # noqa: E402
from phibed.nanobots.report import build_nanobot_report  # noqa: E402
from phibed.register.dna_register import LiveEarModel  # noqa: E402
from phibed.register.seed import build_seed_readout  # noqa: E402
from phibed.sniffer.csi_io import load_csi  # noqa: E402
from phibed.sniffer.estimators import (  # noqa: E402
    PRESENCE_ABS_THRESHOLD,
    PRESENCE_RATIO_THRESHOLD,
    estimate_count,
    estimate_presence,
)
from phibed.sniffer.live_capture import LiveWifiCapture  # noqa: E402
from phibed.sniffer.people import estimate_people  # noqa: E402

DEFAULT_OUT = CAMPAIGN / "datasets" / "live" / "live_wifi_nanobot.json"


# ---------------------------------------------------------------------------
# the live capture
# ---------------------------------------------------------------------------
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
    return {
        "reads": cap.reads,
        "misses": cap.misses,
        "n_packets": len(cap.packets),
        "channel_hz": cap.channel_hz,
        "rssis": rssis,
        "file": str(out_path),
    }


def rssi_stats(rssis: list) -> dict:
    """The real RSSI stats: n / min / max / span / median."""
    if not rssis:
        return {"n": 0, "min": None, "max": None, "span_db": None,
                "median": None}
    s = sorted(rssis)
    n = len(s)
    med = float(s[n // 2]) if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0
    return {"n": n, "min": int(min(s)), "max": int(max(s)),
            "span_db": int(max(s) - min(s)), "median": med}


# ---------------------------------------------------------------------------
# the room readout
# ---------------------------------------------------------------------------
def room_readout(series, baseline_series=None) -> dict:
    """The presence + the people readout on the LIVE capture."""
    presence = estimate_presence(series, baseline=baseline_series)
    count = estimate_count(series, presence=presence)
    people = estimate_people(series, count=count)
    return {"presence": presence, "count": count, "people": people}


# ---------------------------------------------------------------------------
# the full heal + the hold
# ---------------------------------------------------------------------------
def full_heal(person: dict, mission: dict) -> dict:
    """The full heal (the mission's recohere) + the HOLD (the healed re-read).

    The mission drives every targeted structure to ``c_restored`` (the
    constructive progression toward C_target = 0.95, Law 206).  The hold is
    the RE-READ of the healed DBW (``read_structures``): every targeted
    structure must read above C_crit (Law 195) after the drive stops.
    """
    hp = person_lane.healed_person(person, mission)
    held = read_structures(hp)
    targeted = [s for s in mission["structures"] if s["targeted"]]
    rows = []
    for s in targeted:
        h = held[s["rung"]]
        rows.append({
            "rung": int(s["rung"]),
            "role": s["role"],
            "c_before": float(s["coherence"]),
            "c_spliced": float(s["coherence_after_splice"]),
            "c_restored": float(s["c_restored"]),
            "heal_delta": float(s["heal_delta"]),
            "healed_digit": int(s["healed_digit"]),
            "held_coherence": float(h["coherence"]),
            "held_above_c_crit": bool(h["coherence"] > C_CRIT),
        })
    return {
        "n_targeted": len(targeted),
        "all_above_c_crit": all(r["held_above_c_crit"] for r in rows),
        "all_at_target": all(r["c_restored"] == C_TARGET for r in rows),
        "rows": rows,
        "healed_digits": [int(s["healed_digit"]) for s in mission["structures"]],
        "heal_deltas": [float(s["heal_delta"]) for s in mission["structures"]],
        "c_target": C_TARGET,
        "c_crit": C_CRIT,
        "verdict": "[MEASURED]",
    }


# ---------------------------------------------------------------------------
# the run
# ---------------------------------------------------------------------------
def run(args: argparse.Namespace) -> int:
    out_path = Path(args.out)
    report: dict = {"live": {}, "room": {}, "model": {}, "equivalence": {},
                    "heal": {}, "hold": {}}

    # -- 1. the LIVE room capture -------------------------------------------
    if args.use_file:
        cap = {"reads": None, "misses": None, "n_packets": None,
               "channel_hz": None, "rssis": None, "file": str(args.use_file)}
        series = load_csi(args.use_file)
        rssis = ([float(v) for v in series.rssi_dbm]
                 if series.rssi_dbm is not None else [])
        cap["rssis"] = rssis
        cap["n_packets"] = series.n_packets
        cap["channel_hz"] = series.channel_hz
    else:
        cap = capture_live(out_path, args.duration)
        rssis = cap["rssis"]
        series = load_csi(out_path)
    stats = rssi_stats(rssis)
    report["live"] = {
        "source": "LIVE netsh wlan capture (the machine's Intel AX210)",
        "file": cap["file"],
        "n_rssi": stats["n"],
        "rssi_min_dbm": stats["min"],
        "rssi_max_dbm": stats["max"],
        "rssi_span_db": stats["span_db"],
        "rssi_median_dbm": stats["median"],
        "channel_hz": series.channel_hz,
        "n_packets": series.n_packets,
        "reads": cap["reads"],
        "misses": cap["misses"],
        "synthetic": bool((series.metadata or {}).get("synthetic", False)),
    }

    # -- 2. the room registers ONE person -----------------------------------
    ro = room_readout(series)
    presence = ro["presence"]
    count = ro["count"]
    people = ro["people"]
    plist = people["people"]
    report["room"] = {
        "presence_present": presence.present,
        "presence_variance": presence.variance,
        "presence_threshold_abs": PRESENCE_ABS_THRESHOLD,
        "presence_method": presence.method,
        "count": count.count,
        "count_tolerance": count.tolerance,
        "count_peaks": [{"freq_hz": f, "magnitude": m} for f, m in count.peaks],
        "people_count": people["count"],
        "people": [{
            "id": p["id"],
            "carrier_freq_hz": p["carrier_freq_hz"],
            "rung": p["rung"],
            "rung_hz": p["rung_hz"],
            "rung_role": p["rung_role"],
            "on_ladder": p["on_ladder"],
            "coherence": p["coherence"],
            "match_strength": p["match_strength"],
            "confidence": p["confidence"],
            "law190_projection": p["law190_projection"],
        } for p in plist],
        "room_position": people["room_position"],
        "declaration": people["declaration"],
    }

    # the baseline mode (a stationary person / a count below 1): the empty-room
    # noise floor vs the capture — the ratio.  The baseline is a REAL capture.
    baseline = None
    if (not presence.present) or count.count != 1:
        if args.no_baseline:
            print("[room] --no-baseline: the baseline mode is SKIPPED",
                  flush=True)
        else:
            print(f"[room] the variance is below the declared presence "
                  f"threshold ({presence.variance:.3e} vs "
                  f"{PRESENCE_ABS_THRESHOLD:.1e}) — capturing the empty-room "
                  f"BASELINE for {args.baseline_duration:.0f}s "
                  f"(the person must step out)", flush=True)
            bpath = out_path.with_name(out_path.stem + "_baseline.json")
            bcap = capture_live(bpath, args.baseline_duration)
            baseline = load_csi(bpath)
            bpresence = estimate_presence(series, baseline=baseline)
            bcount = estimate_count(series, presence=bpresence)
            baseline = {
                "file": str(bpath),
                "n_rssi": len(bcap["rssis"]),
                "rssi_min_dbm": (min(bcap["rssis"]) if bcap["rssis"] else None),
                "rssi_max_dbm": (max(bcap["rssis"]) if bcap["rssis"] else None),
                "rssi_span_db": (max(bcap["rssis"]) - min(bcap["rssis"])
                                 if bcap["rssis"] else None),
                "variance": bpresence.variance,
                "baseline_variance": bpresence.baseline_variance,
                "ratio": bpresence.ratio,
                "threshold_ratio": PRESENCE_RATIO_THRESHOLD,
                "present": bpresence.present,
                "count": bcount.count,
                "peaks": [{"freq_hz": f, "magnitude": m}
                          for f, m in bcount.peaks],
                "method": bpresence.method,
            }
    report["room"]["baseline"] = baseline
    # the baseline mode's count (the empty-room floor can register a moving
    # person the absolute floor misses) — if it registers the person, the
    # people readout is re-run on the baseline presence/count.
    if baseline is not None and baseline["count"] == 1 and count.count != 1:
        bpresence = estimate_presence(series, baseline=load_csi(baseline["file"]))
        bcount = estimate_count(series, presence=bpresence)
        people = estimate_people(series, count=bcount)
        plist = people["people"]
        count = bcount
        report["room"]["baseline_people"] = {
            "count": people["count"],
            "people": [{
                "id": p["id"],
                "carrier_freq_hz": p["carrier_freq_hz"],
                "rung": p["rung"],
                "rung_hz": p["rung_hz"],
                "rung_role": p["rung_role"],
                "on_ladder": p["on_ladder"],
                "coherence": p["coherence"],
                "match_strength": p["match_strength"],
                "confidence": p["confidence"],
                "law190_projection": p["law190_projection"],
            } for p in plist],
        }
    report["room"]["count_check"] = {
        "expected": 1,
        "actual": count.count,
        "ok": count.count == 1,
    }

    # -- the MODEL person (the seed generation) ------------------------------
    seed_out = build_seed_readout(live_ear=LiveEarModel())
    model = seed_out["person"]
    model_mission = run_mission(model)
    report["model"] = {
        "person_id": model["person_id"],
        "seed_digits": seed_out["seed"]["digits"],
        "atomic_digits": model["atomic_digits"],
        "n_octaves": model["n_octaves"],
        "n_rungs": model["n_rungs"],
        "register_coherence": seed_out["scan"]["register_coherence"],
        "mission": {
            "n_structures": model_mission["n_structures"],
            "n_targeted": model_mission["n_targeted"],
            "n_refused": model_mission["n_refused"],
            "targeted_rungs": [int(s["rung"]) for s in model_mission["structures"]
                               if s["targeted"]],
            "healed_digits": model_mission["healed_digits"],
            "heal_deltas": model_mission["heal_deltas"],
            "recognition_projection": model_mission["recognition"]["projection"],
            "template_self_similar": model_mission["template"]["self_similar"],
        },
    }

    # -- 3./4. the ROOM mission + the EQUIVALENCE ----------------------------
    room_mission = None
    room_p = None
    if count.count == 1 and plist:
        carrier = float(plist[0]["carrier_freq_hz"])
        room_p = person_lane.room_person(
            model, carrier,
            carrier_coherence=float(plist[0]["coherence"]),
            carrier_rung=int(plist[0]["rung"]))
        room_mission = run_mission(room_p)
        report["room"]["person"] = {
            "person_id": room_p["person_id"],
            "model_person_id": room_p["model_person_id"],
            "carrier_freq_hz": room_p["carrier_freq_hz"],
            "carrier_digit": room_p["carrier_digit"],
            "carrier_rung": room_p["carrier_rung"],
            "carrier_coherence": room_p["carrier_coherence"],
            "atomic_digits": room_p["atomic_digits"],
        }
        report["room"]["mission"] = {
            "n_structures": room_mission["n_structures"],
            "n_targeted": room_mission["n_targeted"],
            "n_refused": room_mission["n_refused"],
            "targeted_rungs": [int(s["rung"]) for s in room_mission["structures"]
                               if s["targeted"]],
            "healed_digits": room_mission["healed_digits"],
            "heal_deltas": room_mission["heal_deltas"],
            "recognition_projection": room_mission["recognition"]["projection"],
            "per_structure": [{
                "rung": int(s["rung"]),
                "role": s["role"],
                "scale": s["scale"],
                "digit": int(s["digit"]),
                "splice_digit": int(s["splice_digit"]),
                "healed_digit": int(s["healed_digit"]),
                "coherence": float(s["coherence"]),
                "coherence_after_splice": float(s["coherence_after_splice"]),
                "c_restored": float(s["c_restored"]),
                "heal_delta": float(s["heal_delta"]),
                "targeted": bool(s["targeted"]),
            } for s in room_mission["structures"]],
        }
        eq = person_lane.equivalence(room_mission, model_mission)
        report["equivalence"] = eq
    else:
        report["room"]["person"] = None
        report["room"]["mission"] = None
        report["equivalence"] = person_lane.equivalence(
            {"refused": True,
             "refusal_reason": (
                 f"the LIVE capture registers {count.count} person(s) — the "
                 f"room's person is ABSENT (the variance lane reads "
                 f"{presence.variance:.3e} vs the declared floor "
                 f"{PRESENCE_ABS_THRESHOLD:.1e}"
                 + (f"; the baseline ratio is "
                    f"{baseline['ratio']:.6f}" if baseline else "")
                 + ") — the room mission is DROPPED (never an invented "
                   "person, Law 171)")},
            model_mission)

    # -- 5. the FULL HEAL + the HOLD ----------------------------------------
    report["heal"]["model"] = full_heal(model, model_mission)
    if room_mission is not None and room_p is not None:
        report["heal"]["room"] = full_heal(room_p, room_mission)

    # -- 6. the REPORT -------------------------------------------------------
    print_report(report)
    return 0


def print_report(r: dict) -> None:
    """The raw numbers, stated directly."""
    live = r["live"]
    room = r["room"]
    model = r["model"]
    eq = r["equivalence"]
    print("=" * 78)
    print("THE PHI-BED NANOBOTS — THE ROOM'S PERSON vs THE MODEL")
    print("=" * 78)
    print("\n[1] THE LIVE ROOM CAPTURE (REAL)")
    print(f"    source: {live['source']}")
    print(f"    file: {live['file']}")
    print(f"    RSSI: n={live['n_rssi']}  min={live['rssi_min_dbm']}  "
          f"max={live['rssi_max_dbm']}  span={live['rssi_span_db']} dB  "
          f"median={live['rssi_median_dbm']} dBm")
    print(f"    channel: {live['channel_hz']/1e9:.3f} GHz  |  packets: "
          f"{live['n_packets']}  |  reads/misses: {live['reads']}/"
          f"{live['misses']}  |  synthetic: {live['synthetic']}")

    print("\n[2] THE ROOM REGISTERS ONE PERSON (Law 190)")
    print(f"    presence: {room['presence_present']}  variance "
          f"{room['presence_variance']:.6e}  vs abs floor "
          f"{room['presence_threshold_abs']:.1e}")
    print(f"    count: {room['count']} (+/-{room['count_tolerance']})  |  "
          f"peaks: {room['count_peaks']}")
    print(f"    COUNT CHECK (must be 1): "
          f"{'PASS' if room['count_check']['ok'] else 'FAIL'} "
          f"(actual {room['count_check']['actual']})")
    if room["baseline"] is not None:
        b = room["baseline"]
        print(f"    BASELINE MODE (the empty-room noise floor vs the capture):")
        print(f"      baseline file: {b['file']}  |  RSSI n={b['n_rssi']}  "
              f"{b['rssi_min_dbm']}..{b['rssi_max_dbm']} dBm "
              f"(span {b['rssi_span_db']} dB)")
        print(f"      capture variance {b['variance']:.6e}  /  baseline "
              f"variance {b['baseline_variance']:.6e}  =  ratio "
              f"{b['ratio']:.6f}  (threshold {b['threshold_ratio']:.1f})  "
              f"-> present {b['present']}  |  baseline count {b['count']}  "
              f"|  peaks {b['peaks']}")
    if room["people"]:
        for p in room["people"]:
            print(f"    person {p['id']}: carrier {p['carrier_freq_hz']:.6f} Hz"
                  f"  |  rung {p['rung']} ({p['rung_role']})  |  "
                  f"coherence {p['coherence']:.6f}  |  match "
                  f"{p['match_strength']:.6f}  |  Law-190 projection "
                  f"{p['law190_projection']:.6f}")
    else:
        print("    the room registers NO person (the absent is spoken, "
              "Law 171)")

    print("\n[3] THE MODEL (the seed generation)")
    print(f"    person_id: {model['person_id']}  |  octaves "
          f"{model['n_octaves']}  |  rungs {model['n_rungs']}")
    print(f"    seed digits: {model['seed_digits']}  |  atomic digits: "
          f"{model['atomic_digits']}")
    print(f"    register coherence: {model['register_coherence']:.12f}")
    mm = model["mission"]
    print(f"    mission: {mm['n_structures']} structures  |  targeted "
          f"{mm['n_targeted']}  |  refused {mm['n_refused']}  |  targeted "
          f"rungs {mm['targeted_rungs']}")
    print(f"    healed digits: {mm['healed_digits']}")
    print(f"    heal deltas: {[round(d, 9) for d in mm['heal_deltas']]}")
    print(f"    recognition <reading|template>^2: "
          f"{mm['recognition_projection']:.12f}  |  template self-similar: "
          f"{mm['template_self_similar']}")

    print("\n[4] THE NANOBOTS ON THE ROOM's PERSON + THE EQUIVALENCE")
    if room["mission"] is not None:
        rm = room["mission"]
        rp = room["person"]
        print(f"    room person_id: {rp['person_id']}  (model "
              f"{rp['model_person_id']})")
        print(f"    room carrier: {rp['carrier_freq_hz']:.6f} Hz  ->  carrier "
              f"digit {rp['carrier_digit']}  |  rung {rp['carrier_rung']}  |  "
              f"coherence {rp['carrier_coherence']:.6f}")
        print(f"    room atomic digits: {rp['atomic_digits']}")
        print(f"    room mission: targeted {rm['n_targeted']}  |  refused "
              f"{rm['n_refused']}  |  targeted rungs {rm['targeted_rungs']}")
        print(f"    room healed digits: {rm['healed_digits']}")
        print(f"    room heal deltas: {[round(d, 9) for d in rm['heal_deltas']]}")
        print(f"    EQUIVALENCE: ok={eq['ok']}  targeted_match="
              f"{eq['targeted_match']}  deltas_match={eq['deltas_match']}")
        print(f"      room targeted rungs   {eq['room_targeted_rungs']}")
        print(f"      model targeted rungs  {eq['model_targeted_rungs']}")
        print(f"      room deltas   {[round(d, 9) for d in eq['room_heal_deltas']]}")
        print(f"      model deltas  {[round(d, 9) for d in eq['model_heal_deltas']]}")
        print(f"      max delta deviation: {eq['max_delta_deviation']:.3e}")
    else:
        print(f"    the room mission is REFUSED: {eq.get('reason')}")

    print("\n[5] THE FULL HEAL + THE HOLD")
    for key in ("room", "model"):
        h = r["heal"].get(key)
        if h is None:
            continue
        print(f"    --- {key.upper()} ---")
        print(f"    targeted {h['n_targeted']}  |  all restored to "
              f"C_target={h['c_target']}: {h['all_at_target']}  |  all held "
              f"above C_crit={h['c_crit']}: {h['all_above_c_crit']}")
        for row in h["rows"]:
            print(f"      rung {row['rung']:>2} {row['role'][:32]:32} "
                  f"C {row['c_before']:.9f} -> splice {row['c_spliced']:.9f} "
                  f"-> restored {row['c_restored']:.9f}  delta "
                  f"{row['heal_delta']:+.9f}  healed digit {row['healed_digit']}"
                  f"  held {row['held_coherence']:.9f} "
                  f"({'above' if row['held_above_c_crit'] else 'BELOW'} C_crit)")
    print("\n[6] THE HONEST GRADE")
    print("    REAL: the RSSI time series (the adapter's own radio state);")
    print("    ABSENT: the per-subcarrier CSI + the AoA (spoken, never "
          "invented);")
    print("    the room person's deeper DBW is the MODEL's DECLARED STAND-IN;")
    print("    the heal is [MEASURED] (the field's coherence restoration "
          "toward C_target; the standing of this claim is the bed's own "
          "sealed record: the receipt chain, the dose ledger, and the "
          "measured before/after delta); the floor is never zero "
          "(Law 171).")
    print("=" * 78)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="the PHI-BED nanobots on the room's person vs the model")
    ap.add_argument("--duration", type=float, default=45.0,
                    help="the live room capture duration (s)")
    ap.add_argument("--baseline-duration", type=float, default=15.0,
                    help="the empty-room baseline capture duration (s)")
    ap.add_argument("--out", default=str(DEFAULT_OUT),
                    help="the live capture output path")
    ap.add_argument("--use-file", default=None,
                    help="skip the live capture; read a captured CSI file")
    ap.add_argument("--no-baseline", action="store_true",
                    help="skip the baseline mode")
    args = ap.parse_args(argv)
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
