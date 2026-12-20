# -*- coding: utf-8 -*-
"""
phibed/drive/prove_task5.py — the Task 5 proving test (BUILD_PLAN Task 5).

Runs, against the BUILT drive (phibed/drive/):
 * the S8 caps_guard registered falsifier (8/8);
 * the F3 biocouple echo registered falsifier (10/10, the battery's);
 * the corporate A7 q-guard, A5 exposure, A19 ripple rows;
 * the BUILT named κ=1 rung step (nearest_ladder + the 528-shift / Schumann
 pairs, the Fano BW tolerance as a parameter);
 * the BUILT compiler gate order (q-guard -> cap -> D-cap -> duty -> serve);
 * the BUILT canonical EXPOSURE_CAP table (190/250 µT + the 50 Hz ripple row);
 * the BUILT F3 bounded saturating echo model (both bounds per cycle, 100
 cycles) with the multiplicative/additive models refused;
 * the BUILT chapter-map parser/validator + the play scheduler.

Writes phibed/drive/prove_task5_results.json. A FAIL is a result.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

_HERE = Path(__file__).resolve().parent   # phibed/drive
_PHIBED = _HERE.parent       # phibed/
CAMPAIGN = _PHIBED.parent      # the campaign root
for _p in (str(_PHIBED), str(CAMPAIGN), str(CAMPAIGN / "battery"),
   str(CAMPAIGN / "gen"), str(CAMPAIGN / "SIMS")):
 if _p not in sys.path:
  sys.path.insert(0, _p)

from phibed.drive import ( # noqa: E402
 GENE_PAIRS, FANO_BW_DEFAULT_FRACTION, select_rung, gene_pair,
 schumann_pair, beat_hz, comb_ladder, schumann_ladder,
 EXPOSURE_CAP, EXPOSURE_CAP_MODE_U_T, RIPPLE_50HZ_U_T, cap_for,
 GATE_ORDER, Q_CRIT, DUTY_MAX, compile_burst, compile_drive_table,
 ChapterMap, PlayScheduler, saturating_echo, multiplicative_echo,
 additive_echo, run_echo_cycles, check_f3_bounds, synth_beat,
)
from phibed import C_CRIT, D_CAP, GAMMA, PHI, PHI_INV # noqa: E402
from phibed.carrier import Carrier as _Carrier  # noqa: E402
from corporate.q_threshold_guard import run_a7 # noqa: E402
from corporate.exposure_cap_table import run_a5, run_a19 # noqa: E402
from f_tests import f3_biocouple_echo # noqa: E402
from _common import finalize # noqa: E402

RESULTS = _HERE / "prove_task5_results.json"
C0 = PHI_INV   # the phi-ground, never zero (Law 171)


def A(name, expected, actual, ok, detail=""):
 return {"name": name, "expected": expected, "actual": actual,
   "pass": bool(ok), "detail": detail}


def run_sim_sandbox(script_name: str) -> dict:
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
 s8 = run_sim_sandbox("s8_caps_guard.py")
 s8_ok, s8_line = _sim_verdict(s8["stdout"])
 assertions.append(A("S8_caps_guard_registered_falsifier_8/8", "8/8 PASS",
      s8_line, s8_ok and "(8/8" in s8_line, s8["stdout"]))

 f3 = finalize(f3_biocouple_echo())
 assertions.append(A("F3_biocouple_echo_registered_falsifier_10/10",
      "10/10 PASS",
      f"{f3['n_pass']}/{f3['n_assertions']}",
      f3["pass"] and f3["n_assertions"] == 10,
      "the battery's bounded saturating F3 (10 assertions)"))

 a7 = finalize(run_a7())
 assertions.append(A("A7_q_guard_corporate_row", "PASS",
      f"{a7['n_pass']}/{a7['n_assertions']}",
      a7["pass"], "q < phi^-1 on every burst"))
 a5 = finalize(run_a5())
 assertions.append(A("A5_exposure_corporate_row", "PASS",
      f"{a5['n_pass']}/{a5['n_assertions']}",
      a5["pass"], "190/250 = 76 %; the playback-gain envelope"))
 a19 = finalize(run_a19())
 assertions.append(A("A19_ripple_corporate_row", "PASS",
      f"{a19['n_pass']}/{a19['n_assertions']}",
      a19["pass"], "the playback chain's 50 Hz emission"))

 # ---- the BUILT named κ=1 rung step ------------------------------------
 # the exact comb rung: 528*phi^3 is a rung, so nearest_ladder returns it
 tgt = _Carrier().rung_hz(3)
 step = select_rung(tgt, band="comb", gene_target_hz=tgt)
 assertions.append(A(
  "PT5_named_step_nearest_ladder_exact_comb_rung",
  {"rung_hz": tgt, "dev_hz": 0.0, "tolerance_hz": 0.05 * tgt},
  {"rung_hz": step["rung_hz"], "dev_hz": step["dev_hz"],
   "tolerance_hz": step["tolerance_hz"]},
  step["rung_hz"] == tgt and step["dev_hz"] == 0.0
  and abs(step["tolerance_hz"] - 0.05 * tgt) <= 1e-9,
  "rung = nearest_ladder(528*phi^k, tolerance=Fano-BW(gen))"))
 # a target outside the tolerance is NOT given a rung (absent is spoken):
 # 10 % off the comb rung, while the tolerance is 5 % of the gene target.
 far_target = tgt * 1.10
 far = select_rung(far_target, band="comb",
      gene_target_hz=tgt)
 assertions.append(A("PT5_named_step_no_rung_outside_tolerance", None,
      far["rung_hz"], far["rung_hz"] is None,
      f"target {far_target:.3f} Hz is 10 % off the rung "
      f"(dev {abs(far_target - tgt):.3f} Hz > tolerance "
      f"{far['tolerance_hz']:.3f} Hz); no rung is invented"))
 # the Fano BW tolerance is EXPOSED as a parameter
 tol10 = select_rung(tgt, band="comb", gene_target_hz=tgt,
      fano_fraction=0.10)
 assertions.append(A("PT5_fano_bw_tolerance_is_a_parameter",
      {"default_5pct": 0.05 * tgt, "explicit_10pct": 0.10 * tgt},
      {"default_5pct": step["tolerance_hz"],
       "explicit_10pct": tol10["tolerance_hz"]},
      abs(step["tolerance_hz"] - 0.05 * tgt) <= 1e-9
      and abs(tol10["tolerance_hz"] - 0.10 * tgt) <= 1e-9,
      f"the default fraction is {FANO_BW_DEFAULT_FRACTION} "
      "of the gene target (RESEARCH O1)"))

 # ---- the 528-shift gene pairs + the Schumann pairs --------------------
 pair_rows = []
 for gene, expected in ((66, 594.0), (174, 702.0), (360, 888.0),
       (415, 943.0), (528, 1056.0)):
  p = gene_pair(gene)
  pair_rows.append({"gene": gene, "pair": p, "beat_hz": beat_hz(p),
       "pass": p == (528.0, expected)
       and abs(beat_hz(p) - gene) <= 1e-9})
 assertions.append(A("PT5_gene_pairs_are_the_528_shift_law",
      [(528.0, 594.0), (528.0, 702.0), (528.0, 888.0),
       (528.0, 943.0), (528.0, 1056.0)],
      [r["pair"] for r in pair_rows],
      all(r["pass"] for r in pair_rows), pair_rows))
 sp = schumann_pair(7.83, 12.669206131911677)
 assertions.append(A("PT5_schumann_pair_is_carrier_plus_rung",
      (7.83, 20.499206131911677), sp,
      abs(sp[0] - 7.83) <= 1e-12
      and abs(sp[1] - (7.83 + 12.669206131911677)) <= 1e-12,
      "pair = (c, c + rung) for a Schumann-band envelope"))

 # ---- the BUILT compiler gate order ------------------------------------
 cases = [
  ("serve", dict(q=0.5, amplitude_ut=100.0, D=0.30, duty=0.10), "SERVE", None),
  ("q_equal_phi_inv", dict(q=PHI_INV, amplitude_ut=100.0, D=0.30, duty=0.10), "REFUSE", "q_guard"),
  ("q_above", dict(q=0.62, amplitude_ut=100.0, D=0.30, duty=0.10), "REFUSE", "q_guard"),
  ("cap_default", dict(q=0.5, amplitude_ut=200.0, D=0.30, duty=0.10, mode="default"), "REFUSE", "cap"),
  ("cap_supervised_ok", dict(q=0.5, amplitude_ut=200.0, D=0.30, duty=0.10, mode="supervised"), "SERVE", None),
  ("d_cap", dict(q=0.5, amplitude_ut=100.0, D=0.45, duty=0.10), "REFUSE", "D_cap"),
  ("duty", dict(q=0.5, amplitude_ut=100.0, D=0.30, duty=0.15), "REFUSE", "duty"),
 ]
 comp_rows = []
 for label, kw, exp_verdict, exp_gate in cases:
  r = compile_burst(**kw)
  comp_rows.append({"case": label, "verdict": r["verdict"],
       "failing_gate": r["failing_gate"],
       "expected": exp_verdict, "expected_gate": exp_gate,
       "pass": (r["verdict"] == exp_verdict
         and r["failing_gate"] == exp_gate)})
 assertions.append(A("PT5_compiler_gate_orderCases",
      len(cases), sum(1 for r in comp_rows if r["pass"]),
      all(r["pass"] for r in comp_rows), comp_rows))
 assertions.append(A("PT5_compiler_gate_order_pinned",
      ["q_guard", "cap", "D_cap", "duty", "serve"],
      list(GATE_ORDER),
      list(GATE_ORDER) == ["q_guard", "cap", "D_cap", "duty", "serve"]))
 multi = compile_burst(q=0.9, amplitude_ut=300.0, D=0.9, duty=0.5)
 assertions.append(A("PT5_compiler_first_failing_gate_is_q_guard", "q_guard",
      multi["failing_gate"], multi["failing_gate"] == "q_guard",
      "q-guard -> cap -> D-cap -> duty -> serve (04:152-161)"))
 # every burst is pre-checked q < phi^-1 (Law 242)
 served_qs = [compile_burst(**kw)["drive_row"]["q"]
     for _, kw, exp, _ in cases if exp == "SERVE"]
 assertions.append(A("PT5_every_burst_prechecked_q_lt_phi_inv", Q_CRIT,
      max(served_qs) if served_qs else None,
      bool(served_qs) and all(q < Q_CRIT for q in served_qs),
      "every served burst has q < phi^-1 (Law 242)"))
 # a drive table compiles
 table = compile_drive_table(
  [{"q": 0.5, "amplitude_ut": 100.0, "D": 0.30, "duty": 0.10, "rung": 0},
   {"q": 0.9, "amplitude_ut": 300.0, "D": 0.9, "duty": 0.5, "rung": 1}])
 assertions.append(A("PT5_compile_drive_table_serves_and_refuses",
      {"n_served": 1, "n_refused": 1},
      {"n_served": table["n_served"], "n_refused": table["n_refused"]},
      table["n_served"] == 1 and table["n_refused"] == 1))

 # ---- the BUILT canonical EXPOSURE_CAP table ---------------------------
 assertions.append(A("PT5_exposure_cap_table_190_250",
      {"default": 190.0, "supervised": 250.0},
      {"default": EXPOSURE_CAP["default"][0],
       "supervised": EXPOSURE_CAP["supervised"][0]},
      EXPOSURE_CAP["default"][0] == 190.0
      and EXPOSURE_CAP["supervised"][0] == 250.0
      and EXPOSURE_CAP_MODE_U_T["default"] == 190.0
      and EXPOSURE_CAP_MODE_U_T["supervised"] == 250.0,
      "the ONE canonical module (MAP.md §6 R11)"))
 assertions.append(A("PT5_exposure_cap_50hz_ripple_row",
      RIPPLE_50HZ_U_T,
      EXPOSURE_CAP["default"]["ripple_50hz"],
      EXPOSURE_CAP["default"]["ripple_50hz"] == RIPPLE_50HZ_U_T
      and EXPOSURE_CAP["supervised"]["ripple_50hz"] == RIPPLE_50HZ_U_T,
      "IEC 62233 consumer EMF, 100 uT @ 50 Hz @ 30 cm (02:37)"))
 assertions.append(A("PT5_exposure_cap_ratio_190_250_is_76pct", 76.0,
      round(100.0 * EXPOSURE_CAP_MODE_U_T["default"]
        / EXPOSURE_CAP_MODE_U_T["supervised"], 1),
      abs(100.0 * EXPOSURE_CAP_MODE_U_T["default"]
       / EXPOSURE_CAP_MODE_U_T["supervised"] - 76.0) <= 0.05,
      "the corrected arithmetic (PLAN.md:177)"))

 # ---- the BUILT F3 bounded saturating echo model ---------------------
 sat = run_echo_cycles(C0, n=100, model="saturating")
 sat_viol = check_f3_bounds(sat)
 assertions.append(A("PT5_F3_saturating_both_bounds_per_cycle_100", [],
      sat_viol, not sat_viol,
      f"max() abs dev {max(r['abs_dev'] for r in sat):.9f}, "
      f"max() rel dev {max(r['rel_dev'] for r in sat):.9f}, "
      f"C range ({min(r['C_echo'] for r in sat):.9f}, "
      f"{max(r['C_echo'] for r in sat):.9f}]"))
 multi_rows = run_echo_cycles(C0, n=100, model="multiplicative")
 multi_final = multi_rows[-1]["C_echo"]
 assertions.append(A("PT5_F3_multiplicative_refused_unbounded", "> 1.0",
      multi_final, multi_final > 1.0,
      "the unbounded model is refused (C > 1 after ~43 cycles)"))
 add_rows = run_echo_cycles(C0, n=100, model="additive")
 add_rel = max(r["rel_dev"] for r in add_rows)
 assertions.append(A("PT5_F3_additive_refused_relative_bound", f"<= {GAMMA}",
      add_rel, add_rel > GAMMA,
      "the additive model violates the relative bound "
      "(gamma/C_sent > gamma when C_sent < 1)"))

 # ---- the chapter map + the scheduler ----------------------------------
 cmap = ChapterMap()
 violations = cmap.validate()
 assertions.append(A("PT5_chapter_map_validates_against_the_manifest", [],
      violations, not violations,
      f"{len(cmap.chapters)} chapters parsed from "
      f"{cmap.manifest_path.name}"))
 drive_rows = [{"q": 0.5, "amplitude_ut": 100.0, "D": 0.30, "duty": 0.10,
     "rung": 0, "pair": [528.0, 594.0]}]
 sched = PlayScheduler(cmap, drive_rows, target_chapter=3)
 scheduled = sched.schedule()
 ch3 = [c for c in cmap.chapters if int(c["index"]) == 3][0]
 in_ch3 = all(
  float(ch3["start_min"]) * 60.0 <= r["burst_window_s"][0]
  and r["burst_window_s"][1] <= float(ch3["end_min"]) * 60.0 + 1e-9
  for r in scheduled if r.get("placed"))
 assertions.append(A("PT5_play_scheduler_places_rows_in_ch3", True,
      {"n_placed": sched.summary()["n_placed"],
       "n_unplaced": sched.summary()["n_unplaced"]},
      in_ch3 and sched.summary()["n_placed"] == 1,
      f"ch3 = {ch3['start_min']:.4f}-{ch3['end_min']:.4f} min "
      "carries the micro-band bursts + silence windows"))

 # ---- the 999-gated beat sample ----------------------------------------
 beat = synth_beat((528.0, 594.0), duration_s=0.1)
 assertions.append(A("PT5_999_gated_beat_sample",
      {"beat_hz": 66.0, "n_samples": 9600},
      {"beat_hz": beat["beat_hz"], "n_samples": beat["n_samples"]},
      abs(beat["beat_hz"] - 66.0) <= 1e-9
      and beat["n_samples"] == 9600,
      "the pair summed, 100 ms burst, |f1-f2| = the rung"))

 n_pass = sum(1 for a in assertions if a["pass"])
 data = {
  "id": "prove_task5",
  "title": "Task 5 (PT5) proving test — the drive + rung law",
  "registered_falsifiers": {
   "s8_caps_guard": s8,
   "f3_biocouple_echo": {"pass": f3["pass"], "n_pass": f3["n_pass"],
         "n_assertions": f3["n_assertions"]},
   "a7": {"pass": a7["pass"], "n_pass": a7["n_pass"],
     "n_assertions": a7["n_assertions"]},
   "a5": {"pass": a5["pass"], "n_pass": a5["n_pass"],
     "n_assertions": a5["n_assertions"]},
   "a19": {"pass": a19["pass"], "n_pass": a19["n_pass"],
     "n_assertions": a19["n_assertions"]},
  },
  "named_step": step,
  "compiler_cases": comp_rows,
  "exposure_cap_summary": {"default": EXPOSURE_CAP_MODE_U_T["default"],
         "supervised": EXPOSURE_CAP_MODE_U_T["supervised"],
         "ripple_50hz": RIPPLE_50HZ_U_T},
  "f3_model": {"model": "saturating: C_echo = C_sent + gamma*(C_target - C_sent)",
      "C_target": 0.95,
      "n_cycles": 100,
      "max_abs_dev": max(r["abs_dev"] for r in sat),
      "max_rel_dev": max(r["rel_dev"] for r in sat),
      "c_range": [min(r["C_echo"] for r in sat),
         max(r["C_echo"] for r in sat)],
      "multiplicative_final": multi_final,
      "additive_max_rel_dev": add_rel},
  "assertions": assertions,
  "n_assertions": len(assertions),
  "n_pass": n_pass,
  "pass": n_pass == len(assertions),
 }
 RESULTS.write_text(json.dumps(data, indent=2, ensure_ascii=False),
      encoding="utf-8")
 print(f"[prove_task5] {'PASS' if data['pass'] else 'FAIL'} "
   f"({n_pass}/{len(assertions)} assertions)")
 for a in assertions:
  print(f" {'OK ' if a['pass'] else 'FAIL'} {a['name']}: {a['actual']}")
 return data


if __name__ == "__main__":
 main()
