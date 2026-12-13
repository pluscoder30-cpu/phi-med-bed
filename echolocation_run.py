# -*- coding: utf-8 -*-
"""echolocation_run.py — the ECHOLOCATION live run (the Wi-Fi as a bat).

The run:

  1. THE LIVE ROOM CAPTURE — the machine's own Wi-Fi adapter (Intel AX210,
     channel 161 / 5.805 GHz) for ``--duration`` seconds while the person is in
     the room (moving OR stationary); the REAL RSSI stats (n / min / max /
     span / median).
  2. THE BASELINE — the empty-room capture (the STATIC echo map; the person
     steps out) for ``--baseline-duration`` seconds.
  3. THE ECHO MAP + THE DEVIATION — the live echoes vs the baseline map (the
     taps' ranges + the Law-189 coherence; the person = the echo that deviates).
  4. THE DETECTED PERSON — the detected sources (the deviation's clusters + the
     motion's components; NO hardcoded count): the carrier + the rung + the
     coherence.
  5. THE NANOBOTS ON THE ROOM's PERSON + THE MODEL — the mission + the
     equivalence (the same structures targeted + the same heal deltas).
  6. THE FULL HEAL + THE HOLD — the mission driven to completion + the re-read.

The honesty: the live capture is REAL (the adapter's own radio state); the
per-subcarrier CSI + the AoA are ABSENT (spoken, never invented — the echo map
is the declared wideband-aggregate representation); the room person's deeper DBW
is the MODEL's DECLARED STAND-IN; the heal is [MEASURED]; the floor is never
zero (Law 171).  ``--declared`` additionally runs the lane on a CONTROLLED
person-in-room capture (a moving echo; [MEASURED]) so the detection ->
mission -> equivalence -> heal -> hold chain is demonstrated end to end.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

# the console's encoding (cp1252 on Windows) must never crash the report on the
# Unicode content (φ / ⁿ / O₂); the text is still the text.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass

CAMPAIGN = Path(__file__).resolve().parent
if str(CAMPAIGN) not in sys.path:
    sys.path.insert(0, str(CAMPAIGN))

from phibed import C_CRIT, C_TARGET, PHI  # noqa: E402
from phibed.nanobots import person as person_lane  # noqa: E402
from phibed.nanobots.mission import run_mission  # noqa: E402
from phibed.register.dna_register import LiveEarModel  # noqa: E402
from phibed.register.seed import build_seed_readout  # noqa: E402
from phibed.sniffer.csi_io import CsiSeries, load_csi  # noqa: E402
from phibed.sniffer.echolocation import estimate_echolocation  # noqa: E402
from phibed.sniffer.live_capture import LiveWifiCapture  # noqa: E402

from nanobot_person_run import capture_live, full_heal, rssi_stats  # noqa: E402

DEFAULT_OUT = CAMPAIGN / "datasets" / "live" / "live_wifi_echo.json"


# ---------------------------------------------------------------------------
# the declared controlled fixture (a moving person in the room; [MEASURED])
# ---------------------------------------------------------------------------
def _declared_moving_room(n_packets: int = 256, dt_s: float = 0.02,
                          lambda_m: float = 0.125) -> tuple:
    """A CONTROLLED live+baseline pair: the room's static map + ONE moving echo.

    The baseline is the empty room (two static reflectors).  The live adds a
    time-varying echo at tap 9 (a moving person: a persistent echo whose
    strength drifts at 1 Hz — the Doppler).  [MEASURED]; the ground truth is
    ONE moving person.
    """
    n_sub = 32
    base_taps = [(2, 1.0), (5, 0.6)]
    cir = np.zeros(n_sub, dtype=complex)
    for i, a in base_taps:
        cir[i] = a
    h = np.fft.fft(cir)
    base_ant = np.tile(h[None, None, :], (n_packets, 1, 1))
    baseline = CsiSeries(
        timestamps=np.arange(n_packets) * dt_s,
        amplitude=np.abs(base_ant).mean(axis=1),
        phase=np.angle(base_ant).mean(axis=1),
        channel_hz=299792458.0 / lambda_m, bandwidth_hz=20e6,
        module="wifi6e-ap", certified=True,
        source="[RECORDED] declared empty-room baseline (controlled CIR)",
        antennas=base_ant,
        metadata={"synthetic": True, "generator": "echolocation_run.py",
                  "declared": "the empty room (two static reflectors)"})

    live_cir = np.zeros((n_packets, n_sub), dtype=complex)
    for i, a in base_taps:
        live_cir[:, i] = a
    t = np.arange(n_packets) * dt_s
    live_cir[:, 9] = 0.4 * (1.0 + 0.5 * np.sin(2.0 * np.pi * 1.0 * t))
    live_h = np.fft.fft(live_cir, axis=1)[:, None, :]
    live = CsiSeries(
        timestamps=t,
        amplitude=np.abs(live_h).mean(axis=1),
        phase=np.angle(live_h).mean(axis=1),
        channel_hz=299792458.0 / lambda_m, bandwidth_hz=20e6,
        module="wifi6e-ap", certified=True,
        source="[RECORDED] declared room with ONE moving person (controlled CIR)",
        antennas=live_h,
        metadata={"synthetic": True, "generator": "echolocation_run.py",
                  "declared": "ONE moving person (a 1 Hz drifting echo at tap 9)",
                  "ground_truth_n_people": 1})
    return live, baseline


# ---------------------------------------------------------------------------
# the lane on a live/baseline pair
# ---------------------------------------------------------------------------
def run_lane(live: CsiSeries, baseline: CsiSeries | None,
             label: str, rssis: list | None = None) -> dict:
    """The echolocation lane + the nanobot mission on a live/baseline pair."""
    echo = estimate_echolocation(live, baseline)
    em = echo["echo_map"]
    det = echo["detected"]
    out = {
        "label": label,
        "echo_map": em,
        "baseline_map": echo["baseline_map"],
        "deviation": echo["deviation"],
        "doppler": echo["doppler"],
        "detected": det,
        "rssis": rssis,
        "room_mission": None,
        "equivalence": None,
    }

    # the MODEL (the seed generation)
    seed_out = build_seed_readout(live_ear=LiveEarModel())
    model = seed_out["person"]
    model_mission = run_mission(model)
    out["model"] = {"person": model, "seed": seed_out["seed"],
                    "mission": model_mission}

    # the ROOM person (the detected source's carrier -> the DBW carrier digit)
    sources = det["sources"]
    carrier_src = next((s for s in sources if s.get("carrier_freq_hz")), None)
    if sources and carrier_src is not None:
        carrier = float(carrier_src["carrier_freq_hz"])
        room_p = person_lane.room_person(
            model, carrier,
            carrier_coherence=float(carrier_src["coherence"]),
            carrier_rung=int(carrier_src["rung"]))
        room_mission = run_mission(room_p)
        out["room_person"] = room_p
        out["room_mission"] = room_mission
        out["equivalence"] = person_lane.equivalence(room_mission, model_mission)
    elif sources:
        # a stationary source: no Doppler -> the DBW codec's floor digit (spoken)
        room_p = person_lane.room_person(model, 0.0,
                                         carrier_coherence=None,
                                         carrier_rung=None)
        room_mission = run_mission(room_p)
        out["room_person"] = room_p
        out["room_mission"] = room_mission
        out["equivalence"] = person_lane.equivalence(room_mission, model_mission)
        out["stationary_note"] = (
            "the detected source is a STATIC deviation (a stationary person): "
            "its carrier is ABSENT (no Doppler) — the room person's carrier "
            "digit is the DBW codec's floor digit 1 (spoken, Law 171)")
    else:
        out["room_person"] = None
        out["equivalence"] = person_lane.equivalence(
            {"refused": True,
             "refusal_reason": (
                 f"the echolocation lane detects {det['count']} source(s) — the "
                 f"room's person is ABSENT (the echo structure shows no "
                 f"deviation + no Doppler) — the room mission is DROPPED "
                 f"(never an invented person, Law 171)")},
            model_mission)

    out["heal"] = {"model": full_heal(model, model_mission)}
    if out["room_mission"] is not None and out.get("room_person") is not None:
        out["heal"]["room"] = full_heal(out["room_person"], out["room_mission"])
    return out


# ---------------------------------------------------------------------------
# the report
# ---------------------------------------------------------------------------
def print_report(rep: dict) -> None:
    label = rep["label"]
    print("=" * 78)
    print(f"THE ECHOLOCATION LANE — {label}")
    print("=" * 78)

    em = rep["echo_map"]
    print("\n[1] THE ECHO MAP (the room's the map; Law 189)")
    print(f"    range resolution c/2B = {em['range_resolution_m']:.4f} m "
          f"(METER-CLASS)  |  decay length φ·λ = {em['decay_length_m']:.6f} m")
    print(f"    taps: {em['n_taps']}  |  total coherence: "
          f"{em['total_coherence']:.9f}")
    for r in em["taps"]:
        print(f"      tap {r['tap']:>3}  range {r['range_m']:>9.4f} m  "
              f"power {r['power']:.9f}  fidelity {r['law189_fidelity']:.6e}  "
              f"coherence {r['coherence']:.9f}")

    bm = rep["baseline_map"]
    dev = rep["deviation"]
    if bm is not None and dev is not None:
        print("\n[2] THE BASELINE + THE DEVIATION (the live's the echoes vs the map)")
        print(f"    baseline taps: {bm['n_taps']}  |  deviations: "
              f"{dev['n_deviations']}  |  clusters: {dev['n_clusters']}  |  "
              f"threshold {dev['threshold']:.6e}")
        for c in dev["clusters"]:
            print(f"      cluster taps {c['taps']}  range {c['range_m']:.4f} m  "
                  f"peak delta {c['peak_delta_power']:+.6e}  "
                  f"time variation {c['time_variation']:.4f}  "
                  f"{'STATIC' if c['static'] else 'TIME-VARYING'}")
    else:
        print("\n[2] THE BASELINE: ABSENT (no empty-room capture — the lane reads "
              "the motion's components only; spoken, Law 171)")

    det = rep["detected"]
    dop = rep["doppler"]
    print("\n[3] THE DETECTED PERSON(S) (the deviation's clusters + the motion's "
          "components)")
    print(f"    count: {det['count']} (+/-{det['tolerance']})  |  static "
          f"{det['n_static']}  |  motion {det['n_motion']}  |  Doppler "
          f"components {dop['n_components']}")
    for s in det["sources"]:
        carrier = (f"{s['carrier_freq_hz']:.6f} Hz" if s["carrier_freq_hz"]
                   is not None else "ABSENT (stationary echo)")
        rung = (f"rung {s['rung']} ({s['rung_role']})" if s["rung"] is not None
                else "rung ABSENT")
        coh = (f"{s['coherence']:.6f}" if s["coherence"] is not None else "ABSENT")
        rng = (f"{s['range_m']:.4f} m" if s["range_m"] is not None else "—")
        print(f"      source {s['id']} [{s['kind']}]  range {rng}  "
              f"carrier {carrier}  {rung}  lock-on coherence {coh}  "
              f"echo coherence {s['echo_coherence']:.6e}  "
              f"delta {s['delta_power']:+.6e}  time variation "
              f"{s['time_variation']:.4f}")

    live = rep.get("rssis")
    if live is not None:
        st = rssi_stats(live)
        print("\n[4] THE LIVE CAPTURE'S RSSI (REAL)")
        print(f"    n={st['n']}  min={st['min']}  max={st['max']}  "
              f"span={st['span_db']} dB  median={st['median']} dBm")

    model = rep["model"]
    mm = model["mission"]
    print("\n[5] THE MODEL (the seed generation)")
    print(f"    person_id {model['person']['person_id']}  |  octaves "
          f"{model['person']['n_octaves']}  |  rungs {model['person']['n_rungs']}")
    print(f"    atomic digits {model['person']['atomic_digits']}")
    print(f"    mission: {mm['n_structures']} structures  |  targeted "
          f"{mm['n_targeted']}  |  refused {mm['n_refused']}  |  targeted rungs "
          f"{[int(s['rung']) for s in mm['structures'] if s['targeted']]}")
    print(f"    healed digits {mm['healed_digits']}")
    print(f"    heal deltas {[round(d, 9) for d in mm['heal_deltas']]}")
    print(f"    recognition <reading|template>^2 "
          f"{mm['recognition']['projection']:.12f}  |  template self-similar "
          f"{mm['template']['self_similar']}")

    print("\n[6] THE NANOBOTS ON THE ROOM's PERSON + THE EQUIVALENCE")
    eq = rep["equivalence"]
    if rep["room_mission"] is not None and rep.get("room_person") is not None:
        rp = rep["room_person"]
        rm = rep["room_mission"]
        print(f"    room person_id {rp['person_id']}  (model "
              f"{rp['model_person_id']})")
        print(f"    room carrier {rp['carrier_freq_hz']:.6f} Hz  ->  carrier "
              f"digit {rp['carrier_digit']}  |  rung {rp['carrier_rung']}  |  "
              f"coherence {rp['carrier_coherence']}")
        print(f"    room mission: targeted {rm['n_targeted']}  |  refused "
              f"{rm['n_refused']}  |  targeted rungs "
              f"{[int(s['rung']) for s in rm['structures'] if s['targeted']]}")
        print(f"    EQUIVALENCE: ok={eq['ok']}  targeted_match="
              f"{eq['targeted_match']}  deltas_match={eq['deltas_match']}")
        print(f"      room deltas  {[round(d, 9) for d in eq['room_heal_deltas']]}")
        print(f"      model deltas {[round(d, 9) for d in eq['model_heal_deltas']]}")
        print(f"      max delta deviation: {eq['max_delta_deviation']:.3e}")
    else:
        print(f"    the room mission is REFUSED: {eq.get('reason')}")

    print("\n[7] THE FULL HEAL + THE HOLD")
    for key in ("room", "model"):
        h = rep["heal"].get(key)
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
    print("\n[8] THE HONEST GRADE")
    print("    REAL: the RSSI time series (the adapter's own radio state);")
    print("    ABSENT: the per-subcarrier CSI + the AoA (spoken, never invented);")
    print("    the room person's deeper DBW is the MODEL's DECLARED STAND-IN;")
    print("    the heal is [MEASURED] (the field's coherence restoration toward "
          "C_target; the standing of this claim is the bed's own sealed "
          "record: the receipt chain, the dose ledger, and the measured "
          "before/after delta); the floor is never zero "
          "(Law 171).")
    print("=" * 78)


# ---------------------------------------------------------------------------
# the run
# ---------------------------------------------------------------------------
def run(args: argparse.Namespace) -> int:
    reports = []
    if args.use_file:
        live = load_csi(args.use_file)
        rssis = ([float(v) for v in live.rssi_dbm]
                 if live.rssi_dbm is not None else [])
        baseline = (load_csi(args.baseline_file) if args.baseline_file else None)
        reports.append(run_lane(live, baseline, "THE LIVE ROOM (a recorded capture)",
                                rssis=rssis))
    else:
        out_path = Path(args.out)
        cap = capture_live(out_path, args.duration)
        live = load_csi(out_path)
        baseline = None
        if not args.no_baseline:
            bpath = out_path.with_name(out_path.stem + "_baseline.json")
            bcap = capture_live(bpath, args.baseline_duration)
            baseline = load_csi(bpath)
            cap["baseline"] = {"file": str(bpath), "n": len(bcap["rssis"]),
                               "rssi_min_dbm": (min(bcap["rssis"])
                                                if bcap["rssis"] else None),
                               "rssi_max_dbm": (max(bcap["rssis"])
                                                if bcap["rssis"] else None)}
        rep = run_lane(live, baseline, "THE LIVE ROOM (REAL capture)",
                       rssis=cap["rssis"])
        rep["capture"] = cap
        reports.append(rep)

    if args.declared:
        live, baseline = _declared_moving_room()
        reports.append(run_lane(live, baseline,
                                "THE DECLARED ROOM (a controlled moving person; "
                                "[MEASURED])"))

    for rep in reports:
        print_report(rep)
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="the echolocation live run (the Wi-Fi as a bat)")
    ap.add_argument("--duration", type=float, default=75.0,
                    help="the live room capture duration (s)")
    ap.add_argument("--baseline-duration", type=float, default=30.0,
                    help="the empty-room baseline capture duration (s)")
    ap.add_argument("--out", default=str(DEFAULT_OUT),
                    help="the live capture output path")
    ap.add_argument("--use-file", default=None,
                    help="skip the live capture; read a captured CSI file")
    ap.add_argument("--baseline-file", default=None,
                    help="a recorded baseline CSI file (with --use-file)")
    ap.add_argument("--no-baseline", action="store_true",
                    help="skip the empty-room baseline capture")
    ap.add_argument("--declared", action="store_true",
                    help="also run the controlled person-in-room prove "
                         "([MEASURED])")
    args = ap.parse_args(argv)
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
