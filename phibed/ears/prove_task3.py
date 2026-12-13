# -*- coding: utf-8 -*-
"""
phibed/ears/prove_task3.py — the Task 3 proving test (BUILD_PLAN Task 3).

Runs, against the BUILT ears (phibed/ears/):
 * the S3 cli_state ear-drop grammar (15/15) — the registered falsifier;
 * the S11 wave-ear readback (5/5) — the registered falsifier;
 * the corporate A4 immunity 3 V/m row;
 * the corporate A20 allowlist row;
 * the BUILT ear contract: each ear reports LIVE or DROPPED with a spoken
 reason; no ear invents a reading; the wave-ear readback matches
 gen/PHI_ONE_MANIFEST.json; the xrf ear passes its OWN G1-G4 tissue gates;
 foreign frames / 3 V/m RF are inert.

Writes phibed/ears/prove_task3_results.json. A FAIL is a result.
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

_HERE = Path(__file__).resolve().parent   # phibed/ears
_PHIBED = _HERE.parent       # phibed/
CAMPAIGN = _PHIBED.parent      # the campaign root
for _p in (str(_PHIBED), str(CAMPAIGN), str(CAMPAIGN / "battery"),
   str(CAMPAIGN / "gen"), str(CAMPAIGN / "SIMS")):
 if _p not in sys.path:
  sys.path.insert(0, _p)

from phibed.ears import ( # noqa: E402
 WifiEar, TelemetryEar, XrfEar, MagEar, WaveEar,
 EarReport, LIVE, DROPPED, check_contract,
)
from phibed.ears.wifi_ear import _infer_dt, _fft_peaks # noqa: E402
from engine import biochannel as bio # noqa: E402
from corporate.allowlist_guard import run_a4, run_a20 # noqa: E402
from _common import finalize # noqa: E402

RESULTS = _HERE / "prove_task3_results.json"
PHI = 1.618033988749895


def A(name, expected, actual, ok, detail=""):
 return {"name": name, "expected": expected, "actual": actual,
   "pass": bool(ok), "detail": detail}


def run_sim_sandbox(script_name: str) -> dict:
 """Copy SIMS to a sandbox and run one sN script (never mutates SIMS/)."""
 sims = CAMPAIGN / "SIMS"
 tmp = Path(tempfile.mkdtemp(prefix="phibed_sims_"))
 sandbox = tmp / "SIMS"
 shutil.copytree(sims, sandbox)
 p = subprocess.run([sys.executable, str(sandbox / script_name)],
      capture_output=True, text=True, cwd=str(sandbox))
 shutil.rmtree(tmp, ignore_errors=True)
 return {"stdout": p.stdout.strip(), "stderr": p.stderr.strip(),
   "returncode": p.returncode}


def _sim_verdict(out: str) -> tuple[bool, str]:
 for line in reversed(out.splitlines()):
  if "] PASS" in line or "] FAIL" in line:
   return ("PASS" in line), line
 return False, out


def main() -> dict:
 assertions: list = []

 # ---- the registered falsifiers ----------------------------------------
 s3 = run_sim_sandbox("s3_cli_state.py")
 s3_ok, s3_line = _sim_verdict(s3["stdout"])
 assertions.append(A("S3_cli_state_ear_drop_grammar_15/15", "15/15 PASS",
      s3_line, s3_ok and "(15/15" in s3_line, s3["stdout"]))

 s11 = run_sim_sandbox("s11_wave_ear.py")
 s11_ok, s11_line = _sim_verdict(s11["stdout"])
 assertions.append(A("S11_wave_ear_readback_5/5", "5/5 PASS", s11_line,
      s11_ok and "(5/5" in s11_line, s11["stdout"]))

 a4 = finalize(run_a4())
 assertions.append(A("A4_immunity_3V_m_corporate_row", "PASS",
      f"{a4['n_pass']}/{a4['n_assertions']}",
      a4["pass"], "foreign frames inert at 3 V/m"))

 a20 = finalize(run_a20())
 assertions.append(A("A20_allowlist_corporate_row", "PASS",
      f"{a20['n_pass']}/{a20['n_assertions']}",
      a20["pass"], "sensing only on certified modules"))

 # ---- the BUILT ear contract -------------------------------------------
 absent = [WifiEar(), TelemetryEar(), XrfEar(), MagEar()]
 reports = [e.read() for e in absent]
 assertions.append(A(
  "PT3_contract_every_ear_reports_LIVE_or_DROPPED_with_reason",
  "LIVE|DROPPED + reason",
  [(r.ear, r.status) for r in reports],
  all(r.status in (LIVE, DROPPED) and r.reason.strip() for r in reports)))
 assertions.append(A(
  "PT3_contract_no_ear_invents_a_reading",
  0,
  sum(1 for r in reports if r.dropped and r.reading is not None),
  all(r.reading is None for r in reports if r.dropped),
  "every DROPPED ear carries reading=None"))
 violations = [v for r in reports for v in check_contract(r)]
 assertions.append(A("PT3_contract_check_contract_clean", [], violations,
      not violations))

 # the LIVE ears carry a reading
 live_ears = [
  WifiEar(csi_frames=[{"module": "wifi6e-ap", "certified": True, "bit": 1}]),
  TelemetryEar({"hrv_rr_intervals": [0.8, 0.82, 0.79, 0.81],
      "spo2": 98, "cgm": 5.6}),
  XrfEar(_tissue_feed()),
  MagEar(dongle_present=True, readings={"Bx": 25.0, "By": 10.0, "Bz": 40.0}),
  WaveEar(),
 ]
 live_reports = [e.read() for e in live_ears]
 assertions.append(A(
  "PT3_contract_live_ears_carry_a_reading",
  len(live_ears),
  sum(1 for r in live_reports if r.live and r.reading is not None),
  all(r.live and r.reading is not None for r in live_reports),
  [(r.ear, r.status) for r in live_reports]))

 # ---- the wave-ear readback matches gen/PHI_ONE_MANIFEST.json ----------
 wave = WaveEar()
 manifest = json.loads(
  (CAMPAIGN / "gen" / "PHI_ONE_MANIFEST.json").read_text(encoding="utf-8"))
 chapters = manifest["chapter_map"]["chapters"]
 golden = manifest["chapter_map"]["golden_point_min"]

 def _expected_chapter(t_min: float) -> int:
  for ch in chapters:
   if ch["start_min"] <= t_min < ch["end_min"]:
    return int(ch["index"])
  return int(chapters[-1]["index"])

 cases = [(0.0, 1), (3.0, 1), (chapters[1]["start_min"] + 1e-6, 2),
    (12.0, 3), (chapters[3]["start_min"] + 1e-6, 4),
    (golden, 5), (40.0, 5), (59.999, 5)]
 wave_rows = []
 for t_min, expected in cases:
  rb = wave.readback(t_min * 60.0)
  exp = _expected_chapter(t_min)
  wave_rows.append({"t_min": t_min, "expected": exp,
       "actual": rb["chapter"], "lane": rb["lane"],
       "frame": rb["frame"],
       "pass": rb["chapter"] == exp == expected})
 assertions.append(A(
  "PT3_wave_ear_readback_matches_manifest",
  len(cases), sum(1 for r in wave_rows if r["pass"]),
  all(r["pass"] for r in wave_rows), wave_rows))
 frame_ok = all(r["frame"] == int(round(r["t_min"] * 60.0 * 96000))
     for r in wave_rows)
 assertions.append(A("PT3_wave_ear_frame_readback_exact", True, frame_ok,
      frame_ok))
 gp = wave.read(golden * 60.0)
 assertions.append(A("PT3_wave_ear_golden_point_reads_ch5", 5,
      gp.reading["chapter"], gp.reading["chapter"] == 5,
      f"golden {golden:.6f} min -> ch{gp.reading['chapter']}"))

 # ---- the xrf ear passes its OWN G1-G4 tissue gates --------------------
 xrf = XrfEar(_tissue_feed())
 xr = xrf.read()
 xg = xr.reading
 assertions.append(A(
  "PT3_xrf_ear_passes_its_G1_G4_tissue_gates",
  {"G1": True, "G2": True, "G3": True, "G4": True},
  {"G1": xg["G1_never_zero"], "G2": xg["G2_retention_above_crust"],
   "G3": "FAILED" not in str(xg["G3_staircase"].get("verdict", "")),
   "G4": "too few" not in str(xg["G4_adjacent_class"].get("verdict", ""))},
  xg["tissue_gates_pass"],
  "the XRF biochannel gates (not the phibed session gates)"))
 # an unsourced feed is refused (R2) -> DROPPED, never invented
 bad = [bio.TissueFeedRow("blood", "Fe", 0.01, "")]
 bad_rep = XrfEar(bad).read()
 assertions.append(A("PT3_xrf_ear_refuses_an_unsourced_feed", DROPPED,
      bad_rep.status, bad_rep.status == DROPPED,
      bad_rep.reason))

 # ---- the wifi ear: foreign frames + 3 V/m RF are inert ----------------
 frames = [
  {"module": "wifi6e-ap", "certified": True, "bit": 0b0001},
  {"module": "uwb-anchor", "certified": True, "bit": 0b0010},
  {"module": "rogue-foreign", "certified": False, "bit": 0b0100},
 ]
 wifi = WifiEar(csi_frames=frames, rf_v_m=3.0)
 wr = wifi.read()
 inj = wifi.inject_rf(frames, 3.0)
 assertions.append(A(
  "PT3_wifi_ear_foreign_frames_inert_3V_m",
  {"state_change": False, "n_refused": 1,
   "power_density": round(3.0 ** 2 / 377.0, 6)},
  {"state_change": inj["state_change"], "n_refused": inj["guard"]["n_refused"],
   "power_density": round(inj["rf_power_density_w_m2"], 6)},
  wr.live and inj["state_change"] is False
  and inj["guard"]["n_refused"] == 1
  and abs(inj["rf_power_density_w_m2"] - 3.0 ** 2 / 377.0) <= 1e-12,
  "a 3 V/m injection is inert; the rogue frame is refused"))

 # ---- the extracted scan helpers (provenance) --------------------------
 t = [i * 0.01 for i in range(64)]
 y = [math.sin(2 * math.pi * 0.1 * ti) for ti in t]
 mean_dt, med_dt, spread = _infer_dt(t)
 peaks = _fft_peaks(t, y)
 assertions.append(A(
  "PT3_wifi_ear_uses_the_extracted_scan_helpers",
  {"dt": 0.01, "n_peaks": ">=1"},
  {"dt": round(mean_dt, 6), "n_peaks": len(peaks)},
  abs(mean_dt - 0.01) <= 1e-9 and len(peaks) >= 1,
  "frequency_scan.py::_infer_dt/_fft_peaks (annika not imported)"))

 n_pass = sum(1 for a in assertions if a["pass"])
 data = {
  "id": "prove_task3",
  "title": "Task 3 (PT3) proving test — the five software ears",
  "registered_falsifiers": {
   "s3_cli_state": s3, "s11_wave_ear": s11,
   "a4": {"pass": a4["pass"], "n_pass": a4["n_pass"],
     "n_assertions": a4["n_assertions"]},
   "a20": {"pass": a20["pass"], "n_pass": a20["n_pass"],
     "n_assertions": a20["n_assertions"]},
  },
  "wave_readback": wave_rows,
  "xrf_tissue_gates": xg,
  "assertions": assertions,
  "n_assertions": len(assertions),
  "n_pass": n_pass,
  "pass": n_pass == len(assertions),
 }
 RESULTS.write_text(json.dumps(data, indent=2, ensure_ascii=False),
      encoding="utf-8")
 print(f"[prove_task3] {'PASS' if data['pass'] else 'FAIL'} "
   f"({n_pass}/{len(assertions)} assertions)")
 for a in assertions:
  print(f" {'OK ' if a['pass'] else 'FAIL'} {a['name']}: {a['actual']}")
 return data


def _tissue_feed() -> list:
 """A tissue feed that passes the imported G1-G4 gates (exact phi-rungs)."""
 return [
  bio.TissueFeedRow("blood", "Fe", 0.004 * PHI ** 4,
       "engine/biochannel.py G3 test feed (Fe, rung 4)"),
  bio.TissueFeedRow("blood", "Zn", 0.004 * PHI ** 2,
       "engine/biochannel.py G3 test feed (Zn, rung 2)"),
 ]


if __name__ == "__main__":
 main()
