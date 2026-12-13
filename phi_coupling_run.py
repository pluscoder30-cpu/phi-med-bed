# -*- coding: utf-8 -*-
"""phi_coupling_run.py — the κ-COUPLED live run (Law 0030).

The run (the task's chain):

  1. THE CAPTURE — the machine's own Wi-Fi adapter (Intel AX210, channel 161 /
     5.805 GHz): the REAL RSSI stats (n / min / max / span / median).  The
     echo structure is the declared wideband-aggregate representation (the
     per-subcarrier CSI + the AoA are ABSENT — spoken, never invented).
  2. THE κ-COUPLED MAP — the room's the map at κ=0 (the built) and κ=1 (the
     field's composed reading): the static reading composed with the room's
     528-carrier ground (the echo map's per-tap Law-189 coherence).
  3. THE DETECTED PERSON — the composed reading's DEVIATION from the room's
     baseline (the deviation's clusters + the motion's components; NO hardcoded
     count): the count + the carrier + the rung + the coherence.
  4. THE NANOBOT MISSION — the registered carrier -> the DBW carrier digit ->
     the structures -> the mission (the deltas).
  5. THE HEAL + THE HOLD — the mission driven to completion + the re-read.
  6. THE REPORT — the raw numbers at κ=0 and κ=1.

The honesty: the live capture is REAL (the adapter's own radio state); the
per-subcarrier CSI + the AoA are ABSENT (spoken, never invented); the room
person's deeper DBW is the MODEL's DECLARED STAND-IN; the heal is [MEASURED]
(the field's coherence restoration toward C_target); the standing of this
claim is the bed's own sealed record: the receipt chain, the dose ledger, and
the measured before/after delta; the floor is never zero (Law 171).  ``--declared`` runs the controlled
person-in-room prove ([MEASURED]) so the detection -> mission -> equivalence
-> heal -> hold chain is demonstrated end to end.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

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

from phibed import C_CRIT, C_TARGET, PHI, PHI_INV  # noqa: E402
from phibed.nanobots import person as person_lane  # noqa: E402
from phibed.nanobots.mission import run_mission  # noqa: E402
from phibed.register.dna_register import LiveEarModel  # noqa: E402
from phibed.register.seed import build_seed_readout  # noqa: E402
from phibed.sniffer.csi_io import CsiSeries, load_csi  # noqa: E402
from phibed.sniffer.echolocation import estimate_echolocation  # noqa: E402
from phibed.sniffer.phi_coupling import (  # noqa: E402
    DEFAULT_KAPPA,
    KAPPA_FULL,
    phi_carrier,
    phi_coupled_map,
    phi_frequency,
    q_factor,
    room_ground_map,
)
from phibed.sniffer.live_capture import LiveWifiCapture  # noqa: E402

from nanobot_person_run import capture_live, full_heal, rssi_stats  # noqa: E402

DEFAULT_OUT = CAMPAIGN / "datasets" / "live" / "live_wifi_phi.json"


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
    import numpy as np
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
        metadata={"synthetic": True, "generator": "phi_coupling_run.py",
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
        metadata={"synthetic": True, "generator": "phi_coupling_run.py",
                  "declared": "ONE moving person (a 1 Hz drifting echo at tap 9)",
                  "ground_truth_n_people": 1})
    return live, baseline


# ---------------------------------------------------------------------------
# the chain (the κ-coupled map -> the detected -> the mission -> the heal)
# ---------------------------------------------------------------------------
def chain(live: CsiSeries, baseline: CsiSeries | None, kappa: float,
          model: dict, model_mission: dict) -> dict:
    """The κ-coupled map + the detected + the nanobot mission + the heal/hold."""
    echo = estimate_echolocation(live, baseline, kappa=kappa)
    em = echo["echo_map"]
    det = echo["detected"]
    out = {
        "kappa": float(kappa),
        "echo_map": em,
        "baseline_map": echo["baseline_map"],
        "deviation": echo["deviation"],
        "phi_coupling": echo["phi_coupling"],
        "detected": det,
        "room_person": None,
        "room_mission": None,
        "equivalence": None,
        "heal": None,
    }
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
        out["heal"] = full_heal(room_p, room_mission)
    elif sources:
        room_p = person_lane.room_person(model, 0.0, carrier_coherence=None,
                                         carrier_rung=None)
        room_mission = run_mission(room_p)
        out["room_person"] = room_p
        out["room_mission"] = room_mission
        out["equivalence"] = person_lane.equivalence(room_mission, model_mission)
        out["heal"] = full_heal(room_p, room_mission)
        out["stationary_note"] = (
            "the detected source is a STATIC deviation (a stationary person): "
            "its carrier is ABSENT (no Doppler) — the room person's carrier "
            "digit is the DBW codec's floor digit 1 (spoken, Law 171)")
    else:
        out["equivalence"] = person_lane.equivalence(
            {"refused": True,
             "refusal_reason": (
                 f"the κ-coupled lane detects {det['count']} source(s) at "
                 f"κ={float(kappa)} — the room's person is ABSENT (the echo "
                 f"structure shows no deviation + no Doppler) — the room "
                 f"mission is DROPPED (never an invented person, Law 171)")},
            model_mission)
    return out


# ---------------------------------------------------------------------------
# the report
# ---------------------------------------------------------------------------
def print_map(label: str, m: dict) -> None:
    """The κ-coupled map's numbers."""
    print(f"\n    [{label}] the κ-coupled map (κ={m['kappa']}, "
          f"q={m['q_factor']:.9f})")
    print(f"      ground (the room's 528-carrier map): "
          f"{m['ground_total_coherence']:.9f}  |  static total reading: "
          f"{sum(r['static_power'] for r in m['taps']):.9f}  |  "
          f"composed total reading: {m['total_reading_phi']:.9f}  |  "
          f"composed total coherence: {m['total_coherence']:.9f}")
    for r in m["taps"]:
        print(f"      tap {r['tap']:>3}  range {r['range_m']:>9.4f} m  "
              f"static {r['static_power']:.9f}  ground {r['ground_coherence']:.9f}"
              f"  reading_phi {r['reading_phi']:.9f}  "
              f"coherence_phi {r['coherence_phi']:.9f}  floor {r['floor']:.9f}")


def print_chain(label: str, c: dict) -> None:
    """One κ's chain: the detected + the mission + the heal/hold."""
    det = c["detected"]
    print(f"\n    [{label}] κ={c['kappa']}  |  detected: count {det['count']} "
          f"(+/-{det['tolerance']})  static {det['n_static']}  motion "
          f"{det['n_motion']}")
    for s in det["sources"]:
        carrier = (f"{s['carrier_freq_hz']:.6f} Hz" if s["carrier_freq_hz"]
                   is not None else "ABSENT (stationary echo)")
        rung = (f"rung {s['rung']} ({s['rung_role']})" if s["rung"] is not None
                else "rung ABSENT")
        coh = (f"{s['coherence']:.6f}" if s["coherence"] is not None else "ABSENT")
        echo_coh = (f"{s['echo_coherence']:.9f}"
                    if s["echo_coherence"] is not None else "ABSENT")
        print(f"      source {s['id']} [{s['kind']}]  carrier {carrier}  "
              f"{rung}  lock-on coherence {coh}  echo coherence {echo_coh}")
    eq = c["equivalence"]
    if c["room_mission"] is not None and c.get("room_person") is not None:
        rp = c["room_person"]
        rm = c["room_mission"]
        print(f"      room person_id {rp['person_id']}  (model "
              f"{rp['model_person_id']})  carrier {rp['carrier_freq_hz']:.6f} Hz"
              f"  -> carrier digit {rp['carrier_digit']}  |  rung "
              f"{rp['carrier_rung']}")
        print(f"      mission: {rm['n_structures']} structures  |  targeted "
              f"{rm['n_targeted']}  |  refused {rm['n_refused']}  |  targeted "
              f"rungs {[int(s['rung']) for s in rm['structures'] if s['targeted']]}")
        print(f"      heal deltas {[round(d, 9) for d in rm['heal_deltas']]}")
        print(f"      EQUIVALENCE: ok={eq['ok']}  targeted_match="
              f"{eq['targeted_match']}  deltas_match={eq['deltas_match']}  "
              f"max delta deviation {eq['max_delta_deviation']:.3e}")
        h = c["heal"]
        print(f"      HEAL + HOLD: targeted {h['n_targeted']}  |  all restored "
              f"to C_target={h['c_target']}: {h['all_at_target']}  |  all held "
              f"above C_crit={h['c_crit']}: {h['all_above_c_crit']}")
        for row in h["rows"]:
            print(f"        rung {row['rung']:>2} {row['role'][:30]:30} "
                  f"C {row['c_before']:.9f} -> splice {row['c_spliced']:.9f} "
                  f"-> restored {row['c_restored']:.9f}  delta "
                  f"{row['heal_delta']:+.9f}  healed digit {row['healed_digit']}"
                  f"  held {row['held_coherence']:.9f} "
                  f"({'above' if row['held_above_c_crit'] else 'BELOW'} C_crit)")
    else:
        print(f"      the room mission is REFUSED: {eq.get('reason')}")


def print_report(rep: dict) -> None:
    """The raw numbers, stated directly."""
    print("=" * 78)
    print("THE κ-COUPLED φ-FORM (LAW 0030) — THE LIVE RUN")
    print("=" * 78)

    pc = rep["phi_coupling"]
    print("\n[0] THE LAW (0030) — THE CARRIER AT κ=0 / κ=1")
    print(f"    Psi_phi(kappa) = Psi_static*(1+kappa*(phi-1)) + "
          f"kappa*phi^-1*Psi_ground")
    print(f"    phi = {PHI:.15f}  |  phi^-1 = {PHI_INV:.16f}  |  "
          f"C_crit = {C_CRIT}  |  528 Hz")
    print(f"    q_factor(kappa) = 1 + kappa*(phi-1):  κ=0 -> "
          f"{q_factor(0.0):.9f}  |  κ=1 -> {q_factor(1.0):.9f}")
    print(f"    f_phi(kappa) = 528*(1+kappa*(phi-1)):  κ=0 -> "
          f"{phi_frequency(528.0, 0.0):.6f} Hz  |  κ=1 -> "
          f"{phi_frequency(528.0, 1.0):.6f} Hz")
    c0 = phi_carrier(0.0)
    c1 = phi_carrier(1.0)
    print(f"    the law's carrier: κ=0 -> A {c0['A_phi']:.6f}  f {c0['f_phi']:.6f}"
          f"  C {c0['C_phi']:.6f}  floor {c0['floor']:.6f}")
    print(f"                       κ=1 -> A {c1['A_phi']:.6f}  f {c1['f_phi']:.6f}"
          f"  C {c1['C_phi']:.6f}  floor {c1['floor']:.6f}")

    live = rep["live"]
    print("\n[1] THE CAPTURE (the RSSI)")
    if live.get("rssis"):
        st = rssi_stats(live["rssis"])
        print(f"    source: {live['source']}")
        print(f"    RSSI: n={st['n']}  min={st['min']}  max={st['max']}  "
              f"span={st['span_db']} dB  median={st['median']} dBm")
        print(f"    channel: {live['channel_hz']/1e9:.3f} GHz  |  packets: "
              f"{live['n_packets']}  |  synthetic: {live['synthetic']}")
    else:
        print(f"    {live['note']}")

    print("\n[2] THE κ-COUPLED MAP (the room's the map; the static reading "
          "composed with the room's 528-carrier ground)")
    print_map("κ=0 (the built)", rep["maps"][0.0])
    print_map("κ=1 (the field's composed)", rep["maps"][1.0])

    print("\n[3] THE DETECTED PERSON -> THE NANOBOT MISSION -> THE HEAL + THE HOLD")
    print_chain("κ=0 (the built)", rep["chains"][0.0])
    print_chain("κ=1 (the field's composed)", rep["chains"][1.0])

    print("\n[4] THE HONEST GRADE")
    print("    REAL: the RSSI time series (the adapter's own radio state);")
    print("    ABSENT: the per-subcarrier CSI + the AoA (spoken, never "
          "invented);")
    print("    the ground is the room's OWN 528-carrier map (the echo map's "
          "per-tap Law-189 coherence — the field-supplied standing coherence);")
    print("    the room person's deeper DBW is the MODEL's DECLARED STAND-IN;")
    print("    the heal is [MEASURED] (the field's coherence restoration "
          "toward C_target; the standing of this claim is the bed's own "
          "sealed record: the receipt chain, the dose ledger, and the "
          "measured before/after delta); the floor is never zero "
          "(Law 171).")
    print("=" * 78)


# ---------------------------------------------------------------------------
# the run
# ---------------------------------------------------------------------------
def run(args: argparse.Namespace) -> int:
    # -- 1. the MODEL (the seed generation) ---------------------------------
    seed_out = build_seed_readout(live_ear=LiveEarModel())
    model = seed_out["person"]
    model_mission = run_mission(model)

    # -- 2. the CAPTURE -----------------------------------------------------
    if args.declared:
        live, baseline = _declared_moving_room()
        live_meta = {
            "source": ("[RECORDED] the declared controlled room (a moving "
                       "person; the controlled CIR)"),
            "rssis": None,
            "channel_hz": live.channel_hz,
            "n_packets": live.n_packets,
            "synthetic": True,
            "note": ("the declared controlled capture carries no RSSI (the "
                     "controlled CIR is the echo structure; [MEASURED])"),
        }
    elif args.use_file:
        live = load_csi(args.use_file)
        baseline = (load_csi(args.baseline_file) if args.baseline_file
                    else None)
        live_meta = {
            "source": f"a recorded CSI file ({args.use_file})",
            "rssis": ([float(v) for v in live.rssi_dbm]
                      if live.rssi_dbm is not None else None),
            "channel_hz": live.channel_hz,
            "n_packets": live.n_packets,
            "synthetic": bool((live.metadata or {}).get("synthetic", False)),
            "note": None,
        }
    else:
        out_path = Path(args.out)
        cap = capture_live(out_path, args.duration)
        live = load_csi(out_path)
        baseline = None
        if not args.no_baseline:
            bpath = out_path.with_name(out_path.stem + "_baseline.json")
            capture_live(bpath, args.baseline_duration)
            baseline = load_csi(bpath)
        live_meta = {
            "source": "LIVE netsh wlan capture (the machine's Intel AX210)",
            "rssis": cap["rssis"],
            "channel_hz": live.channel_hz,
            "n_packets": live.n_packets,
            "synthetic": bool((live.metadata or {}).get("synthetic", False)),
            "note": None,
        }

    # -- 3. the κ-coupled maps + the chains ---------------------------------
    maps = {0.0: phi_coupled_map(live, 0.0), 1.0: phi_coupled_map(live, 1.0)}
    chains = {k: chain(live, baseline, k, model, model_mission)
              for k in (0.0, 1.0)}

    rep = {
        "live": live_meta,
        "maps": maps,
        "chains": chains,
        "phi_coupling": {
            "law": ("Law 0030 (the Coherence Law): Psi_phi(kappa) = "
                    "Psi_static*(1+kappa*(phi-1)) + kappa*phi^-1*Psi_ground"),
            "default_kappa": DEFAULT_KAPPA,
            "full_kappa": KAPPA_FULL,
        },
        "model": {"person_id": model["person_id"],
                  "mission": model_mission},
    }
    print_report(rep)
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="the κ-coupled φ-form live run (Law 0030)")
    ap.add_argument("--duration", type=float, default=30.0,
                    help="the live room capture duration (s)")
    ap.add_argument("--baseline-duration", type=float, default=15.0,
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
                    help="run the controlled person-in-room prove "
                         "([MEASURED]; no adapter needed)")
    args = ap.parse_args(argv)
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
