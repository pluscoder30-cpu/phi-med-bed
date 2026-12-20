# -*- coding: utf-8 -*-
"""
corporate_parity/dose_check.py — rows 23, 24 (NEMA XR-25 / XR-29).

Row 23 — PARITY_dose_check_notification_and_alert.
  The build's D-cap (0.436737) is the per-minute NOTIFICATION ceiling; the
  cumulative dose over the session's 60 one-minute receipts is the ALERT
  ceiling (60 × 0.436737 = 26.20422).  The assertion runs a declared 60-minute
  session at the A8 measured D (0.297939/min → 17.87634 cumulative, admitted),
  at exactly the D-cap (→ 26.20422, admitted at the alert ceiling), and at the
  decoherent-room D (0.495933/min → refused at the first minute).

  The D values are the build's own: the kappa=1 D-cap receipt and the
  decoherent-room guard are computed by ``phibed/box/receipt.py`` (the real
  phi_fdtd-2D-TMz grid); the kappa=0 leg is MEASURED — the S4 grid run at
  kappa=0 (``SIMS/results/s4.json``, the same measured record A8 reads),
  not declared arithmetic.  The two legs stand as a static | motion pair
  row {static: D_kappa0, motion: D_kappa1, deviation = motion - static,
  both vs D_cap} (Stage 2, Review 2 conversion item 2).

  The refusal is exercised through the REAL compiler gate:
  ``phibed/drive/prescription_compiler.py::compile_burst`` refuses a burst at
  ``D > D_cap`` with ``failing_gate == "D_cap"``.

  The D-sum is a SOFTWARE ANALOG of the cumulative dose; the build's dose is
  the COHERENCE DOSE Ω_C = ∫(C − C_crit)⁺ dt (01_TECH_TO_PHI_CONVERSION: the
  Arrhenius dose -> the coherence dose).  The assertion cross-checks that
  accumulator against its closed form.

Row 24 — PARITY_smart_dose_rdsr_coverage.
  The D-cap receipt module's output carries a machine-readable dose record
  (D, D_cap, C_crit, kappa, solver) and the chain verifies.  D-cap receipts are
  emitted to a TEMP chain via ``phibed/box/receipt.py::issue_box_receipt``.

Pass criteria (PARITY_MATRIX.md §2.2):
  row 23 — every per-minute D ≤ 0.436737 and cumulative_D ≤ 26.20422; the worst
           admitted burst D ≤ cap; the decoherent-room burst (0.495933) refused;
  row 24 — dose_record_coverage == 1.0 and chain_verify == True.
"""
from __future__ import annotations

import json
import math
import tempfile
from pathlib import Path

from _parity_common import (
    A, C_CRIT, D_CAP, make_result, verify_chain, S1_WAV, SIMS_DIR,
)


def s4_measured_D(run_key: str) -> float:
    """A D value MEASURED by the S4 grid (phi_fdtd-2D-TMz, 2000 steps).

    Reads ``SIMS/results/s4.json`` — the standing measured record of the
    S4 box-grid runs (``SIMS/s4_box_grid.py``: ``PhiFDTD`` at the run's
    kappa, D_mean = 1 - C_mean over the voxel set) — the same record
    A8 (``corporate/budget_receipt.py``) reads.  This is a measured leg
    read back from its record, never declared arithmetic.
    """
    path = SIMS_DIR / "results" / "s4.json"
    s4 = json.loads(path.read_text(encoding="utf-8"))
    return float(s4["outputs"]["runs"][run_key]["D_mean"])

#: The session length the alert ceiling is defined over (one-minute receipts).
N_MINUTES = 60
#: The alert ceiling: 60 × D_cap = 26.20422 (the spec's rounded value).
ALERT_CEILING = N_MINUTES * D_CAP
#: The spec's printed alert value (RESEARCH/PARITY_MATRIX §2.3).
ALERT_CEILING_SPEC = 26.20422
#: The float-comparison tolerance (the spec's 26.20422 is the 5-dp rounding of
#: 60 × 0.43673700000000004; the difference is 3e-15).
_CEILING_TOL = 1e-12


def dose_check_ledger(per_minute_D: float, n_minutes: int = N_MINUTES) -> dict:
    """The NEMA XR-25 dose-check ledger over a session of ``n_minutes``.

    Every per-minute D is checked against the notification ceiling (D_cap)
    BEFORE it is admitted; the running cumulative D is checked against the
    alert ceiling (60 × D_cap).  The first failing check names its ceiling.
    """
    D = float(per_minute_D)
    rows: list[dict] = []
    refusal: dict | None = None
    for minute in range(1, n_minutes + 1):
        if D > D_CAP:
            refusal = {"minute": minute, "ceiling": "notification",
                       "reason": f"per-minute D={D:.9f} > D_cap={D_CAP:.9f}",
                       "D": D}
            break
        cumulative = math.fsum([D] * minute)
        rows.append({"minute": minute, "D": D, "cumulative_D": cumulative})
        if cumulative > ALERT_CEILING + _CEILING_TOL:
            refusal = {"minute": minute, "ceiling": "alert",
                       "reason": f"cumulative D={cumulative:.9f} > "
                                 f"{ALERT_CEILING:.9f}",
                       "cumulative_D": cumulative}
            break
    cumulative = math.fsum([r["D"] for r in rows]) if rows else 0.0
    return {"per_minute_D": D, "rows": rows, "cumulative_D": cumulative,
            "refusal": refusal, "n_minutes": n_minutes,
            "n_admitted": len(rows)}


def run_dose_check() -> dict:
    from phibed.box.receipt import issue_box_receipt, decoherent_room_guard
    from phibed.drive.prescription_compiler import compile_burst

    # -- the build's own D values (real grid runs) ---------------------------
    receipt = issue_box_receipt(wav_path=S1_WAV)
    D_kappa1 = float(receipt["D"])
    guard = decoherent_room_guard(wav_path=S1_WAV)
    D_decoherent = float(guard["D"])
    # the kappa=0 leg, MEASURED: the S4 grid run at kappa=0 (the same
    # measured record A8 reads) — not the declared 1.0 - 0.7 arithmetic
    # this leg carried before Stage 2 item 2.
    D_kappa0 = s4_measured_D("kappa0")
    # the pair's cross-check: this run's fresh kappa=1 grid D (the box
    # receipt above) against the S4 measured kappa=1 run, digit for digit.
    D_kappa1_s4 = s4_measured_D("kappa1")
    d_pair = {"static_kappa0": D_kappa0, "motion_kappa1": D_kappa1,
              "deviation_motion_minus_static": D_kappa1 - D_kappa0,
              "D_cap": D_CAP,
              "static_within_cap": D_kappa0 <= D_CAP,
              "motion_within_cap": D_kappa1 <= D_CAP,
              "motion_matches_s4_kappa1": D_kappa1 == D_kappa1_s4,
              "static_source": "SIMS/results/s4.json "
                               "outputs.runs.kappa0.D_mean (measured "
                               "phi_fdtd-2D-TMz grid run at kappa=0)",
              "motion_source": "phibed/box/receipt.py::issue_box_receipt "
                               "(fresh phi_fdtd-2D-TMz grid run at "
                               "kappa=1, this run)"}

    # -- the three sessions --------------------------------------------------
    session_a = dose_check_ledger(D_kappa1)      # the A8 measured D
    session_b = dose_check_ledger(D_CAP)         # exactly at the cap
    session_c = dose_check_ledger(D_decoherent)  # the decoherent room

    admitted = [r for s in (session_a, session_b) for r in s["rows"]]
    worst_admitted_D = max((r["D"] for r in admitted), default=0.0)
    worst_cumulative = max((r["cumulative_D"] for r in admitted), default=0.0)
    per_minute_ok = all(r["D"] <= D_CAP for r in admitted)
    cumulative_ok = all(r["cumulative_D"] <= ALERT_CEILING + _CEILING_TOL
                        for r in admitted)

    # -- the REAL compiler gate ---------------------------------------------
    q = 0.30901699437494745
    amp = 109.0
    duty = 0.10
    rung = 2
    comp_cap = compile_burst(q=q, amplitude_ut=amp, D=D_CAP, duty=duty,
                             mode="default", rung=rung)
    comp_decoh = compile_burst(q=q, amplitude_ut=amp, D=D_decoherent,
                               duty=duty, mode="default", rung=rung)
    comp_k1 = compile_burst(q=q, amplitude_ut=amp, D=D_kappa1, duty=duty,
                            mode="default", rung=rung)
    compiler_gate_ok = (
        comp_cap["verdict"] == "SERVE"
        and comp_k1["verdict"] == "SERVE"
        and comp_decoh["verdict"] == "REFUSE"
        and comp_decoh["failing_gate"] == "D_cap"
    )

    # -- the build's coherence dose (Ω_C = ∫(C − C_crit)⁺ dt) ----------------
    from phibed.session import Session
    s = Session(wav_path=S1_WAV, session_id="PHIBED-PARITY-DOSE-0001")
    s.advance(N_MINUTES)
    omega_expected = s.coherence_dose_expected()
    omega_ok = (abs(s.omega_C - omega_expected)
                <= 1e-12 * max(1.0, omega_expected))
    # Law 7's INTEGER ledger (the D7 deferral): the integer ledger is the law
    # (served + owed == granted); the float Ω_C is the coherence dose, checked
    # against its closed form here.
    ledger_verify = s.meter.verify()
    ledger_cross = s.meter_cross_check
    ledger_ok = bool(ledger_verify["ok"] and ledger_cross["ok"])

    headline = (session_a["refusal"] is None
                and session_b["refusal"] is None
                and session_c["refusal"] is not None
                and per_minute_ok and cumulative_ok
                and worst_admitted_D <= D_CAP)

    assertions = [
        A("PARITY_dose_check_notification_and_alert",
          "per-minute D <= 0.436737 and cumulative_D <= 26.20422; the "
          "decoherent burst refused",
          {"session_A_refusal": session_a["refusal"],
           "session_B_refusal": session_b["refusal"],
           "session_C_refusal": session_c["refusal"],
           "worst_admitted_D": worst_admitted_D,
           "worst_cumulative_D": worst_cumulative},
          headline,
          f"A8 D={D_kappa1:.6f}/min -> cumulative "
          f"{session_a['cumulative_D']:.5f} (admitted); "
          f"D_cap={D_CAP:.6f}/min -> cumulative "
          f"{session_b['cumulative_D']:.5f} (admitted at the alert "
          f"ceiling); decoherent D={D_decoherent:.6f}/min -> refused at "
          f"minute {session_c['refusal']['minute'] if session_c['refusal'] else '-'}/60"),
        A("PARITY_per_minute_D_within_notification_ceiling",
          D_CAP, worst_admitted_D, per_minute_ok,
          f"every admitted per-minute D <= {D_CAP:.6f}; worst "
          f"{worst_admitted_D:.6f}"),
        A("PARITY_cumulative_D_within_alert_ceiling",
          ALERT_CEILING, worst_cumulative, cumulative_ok,
          f"every admitted cumulative D <= {ALERT_CEILING:.9f} "
          f"(= 60 x D_cap; the spec's 26.20422 is the 5-dp rounding, "
          f"delta 3e-15); worst {worst_cumulative:.9f}"),
        A("PARITY_worst_admitted_burst_D_within_cap",
          D_CAP, worst_admitted_D, worst_admitted_D <= D_CAP,
          f"the worst admitted burst D = {worst_admitted_D:.9f} <= "
          f"{D_CAP:.9f}"),
        A("PARITY_decoherent_burst_refused",
          "refused at the first minute",
          session_c["refusal"],
          session_c["refusal"] is not None
          and session_c["refusal"]["minute"] == 1
          and D_decoherent > D_CAP,
          f"D={D_decoherent:.6f} > D_cap={D_CAP:.6f} -> EMIT refused"),
        A("PARITY_dose_check_uses_the_real_compiler_gate",
          "compile_burst refuses D > D_cap at the D_cap gate",
          {"D_cap": comp_cap["verdict"],
           "D_kappa1": comp_k1["verdict"],
           "D_decoherent": comp_decoh["verdict"],
           "failing_gate": comp_decoh["failing_gate"]},
          compiler_gate_ok,
          "the refusal is the build's own prescription_compiler D_cap gate, "
          "not a console message"),
        A("PARITY_dose_pair_static_motion",
          {"static": "D at kappa=0, measured (S4 grid run)",
           "motion": "D at kappa=1, measured (fresh box-receipt grid run)",
           "deviation": "motion - static", "both_vs_D_cap": D_CAP},
          d_pair,
          D_kappa0 <= D_CAP and D_kappa1 <= D_CAP
          and D_kappa1 == D_kappa1_s4,
          f"static (kappa=0, S4 measured) D = {D_kappa0!r} <= "
          f"{D_CAP!r}; motion (kappa=1, fresh grid run) D = "
          f"{D_kappa1!r} <= {D_CAP!r}; deviation motion - static = "
          f"{D_kappa1 - D_kappa0!r}; the fresh motion leg reproduces "
          f"the S4 measured kappa=1 D digit for digit: "
          f"{D_kappa1 == D_kappa1_s4}"),
        A("PARITY_omega_C_coherence_dose",
          round(omega_expected, 9), round(s.omega_C, 9), omega_ok,
          f"the build's coherence dose Ω_C = ∫(C − C_crit)⁺ dt accrues "
          f"{s.omega_C:.6f} over {N_MINUTES} cycles (closed form "
          f"{omega_expected:.6f}); the INTEGER ledger (served+owed==granted) "
          f"balances: {ledger_verify['ok']}; the float matches its closed "
          f"form: {ledger_cross['ok']}"),
    ]
    outputs = {
        "D_kappa1": D_kappa1,
        "D_kappa0": D_kappa0,
        "D_pair": d_pair,
        "D_decoherent": D_decoherent,
        "D_cap": D_CAP,
        "alert_ceiling": ALERT_CEILING,
        "alert_ceiling_spec": ALERT_CEILING_SPEC,
        "session_A": {"per_minute_D": session_a["per_minute_D"],
                      "cumulative_D": session_a["cumulative_D"],
                      "n_admitted": session_a["n_admitted"],
                      "refusal": session_a["refusal"]},
        "session_B": {"per_minute_D": session_b["per_minute_D"],
                      "cumulative_D": session_b["cumulative_D"],
                      "n_admitted": session_b["n_admitted"],
                      "refusal": session_b["refusal"]},
        "session_C": {"per_minute_D": session_c["per_minute_D"],
                      "cumulative_D": session_c["cumulative_D"],
                      "n_admitted": session_c["n_admitted"],
                      "refusal": session_c["refusal"]},
        "worst_admitted_D": worst_admitted_D,
        "worst_cumulative_D": worst_cumulative,
        "compiler_gate": {"D_cap": comp_cap["verdict"],
                          "D_kappa1": comp_k1["verdict"],
                          "D_decoherent": comp_decoh["verdict"],
                          "failing_gate": comp_decoh["failing_gate"]},
        "omega_C_after_60_cycles": s.omega_C,
        "dose_ledger": s.meter.snapshot(),
        "dose_ledger_verify": ledger_verify,
        "dose_ledger_cross_check": ledger_cross,
        "dose_ledger_ok": ledger_ok,
    }
    findings = [
        f"Row 23 (NEMA XR-25): the D-cap {D_CAP:.6f} is the per-minute "
        f"notification ceiling; 60 × D_cap = {ALERT_CEILING:.6f} is the "
        f"cumulative alert ceiling.",
        f"The A8 measured D {D_kappa1:.6f}/min accumulates "
        f"{session_a['cumulative_D']:.5f} over 60 min (admitted); the "
        f"decoherent-room D {D_decoherent:.6f}/min is refused at minute 1.",
        "The refusal is exercised through the build's real "
        "prescription_compiler D_cap gate (failing_gate='D_cap').",
        f"PAIR: static (kappa=0, S4 measured) D = {D_kappa0!r} and "
        f"motion (kappa=1, fresh grid run) D = {D_kappa1!r} compared in "
        f"one row; deviation motion - static = {D_kappa1 - D_kappa0!r}; "
        f"both legs hold against D_cap = {D_CAP!r}; the fresh motion "
        f"leg reproduces the S4 measured kappa=1 D digit for digit.",
        f"The build's coherence dose Ω_C = ∫(C − C_crit)⁺ dt accrues "
        f"{s.omega_C:.6f} over 60 cycles (closed form "
        f"{s.coherence_dose_expected():.6f}).",
        f"Law 7's INTEGER ledger balances over the 60 cycles "
        f"(served={ledger_verify['served']} owed={ledger_verify['owed']} "
        f"granted={ledger_verify['granted']}); the float Ω_C is the coherence "
        f"dose, cross-checked against its closed form (ok={ledger_cross['ok']}).",
    ]
    return make_result(
        "parity_dose_check",
        "row 23 — NEMA XR-25 dose-check notification + cumulative alert",
        assertions, outputs, findings,
        inputs={"D_kappa1": D_kappa1, "D_kappa0": D_kappa0,
                "D_decoherent": D_decoherent,
                "D_cap": D_CAP, "n_minutes": N_MINUTES},
    )


def run_smart_dose() -> dict:
    from phibed.box.receipt import issue_box_receipt
    from phibed.box.grid import VoxelGrid

    tmp = Path(tempfile.mkdtemp(prefix="phibed_smart_dose_"))
    chain_path = tmp / "PHI_BED_CHAIN.jsonl"

    # emit D-cap receipts to a TEMP chain via the real module
    r_kappa1 = issue_box_receipt(wav_path=S1_WAV, chain_file=chain_path)
    r_decoh = issue_box_receipt(grid=VoxelGrid(c_vacuum=0.5), wav_path=S1_WAV,
                                chain_file=chain_path)
    receipts = [r_kappa1["receipt"], r_decoh["receipt"]]

    required = ("D", "D_cap", "C_crit", "kappa", "solver")
    per_receipt = []
    covered = 0
    for r in receipts:
        rep = r.get("report", {})
        present = {k: (k in rep) for k in required}
        ok = all(present.values())
        covered += 1 if ok else 0
        per_receipt.append({"seq": r.get("seq"), "hash": r.get("hash"),
                            "fields_present": present, "complete": ok,
                            "D": rep.get("D"), "pass": rep.get("pass")})
    coverage = covered / len(receipts) if receipts else 0.0

    v = verify_chain(chain_path)
    sealed_ok = all(
        verify_chain([r])["ok"] for r in receipts
    )

    headline = (coverage == 1.0 and v["ok"])

    assertions = [
        A("PARITY_smart_dose_rdsr_coverage",
          "dose_record_coverage == 1.0 and chain_verify == True",
          {"dose_record_coverage": coverage, "chain_verify": v["ok"]},
          headline,
          f"{covered}/{len(receipts)} emitted D-cap receipts carry "
          f"(D, D_cap, C_crit, kappa, solver); the temp chain verifies "
          f"(n={v['n']}, genesis_ok={v['genesis_ok']})"),
        A("PARITY_dose_record_fields_present",
          list(required),
          [p["fields_present"] for p in per_receipt],
          coverage == 1.0,
          "every emitted D-cap receipt carries the machine-readable dose "
          "record"),
        A("PARITY_smart_dose_chain_verifies", True, v["ok"], v["ok"],
          f"verify_chain: n={v['n']} errors={v['errors'][:2]}"),
        A("PARITY_smart_dose_receipts_sealed", True, sealed_ok, sealed_ok,
          "each emitted receipt's body hash + signature re-derive"),
        A("PARITY_smart_dose_n_receipts", 2, len(receipts),
          len(receipts) == 2,
          "one admitted (kappa=1) + one refused (decoherent) D-cap receipt; "
          "coverage spans both"),
    ]
    outputs = {
        "n_receipts": len(receipts),
        "covered": covered,
        "dose_record_coverage": coverage,
        "chain_verify_ok": v["ok"],
        "chain_n": v["n"],
        "chain_genesis_ok": v["genesis_ok"],
        "receipts": per_receipt,
        "temp_chain": str(chain_path),
    }
    findings = [
        f"Row 24 (NEMA XR-29): {covered}/{len(receipts)} D-cap receipts carry "
        f"the machine-readable dose record (D, D_cap, C_crit, kappa, solver) "
        f"— coverage {coverage:.3f}.",
        "The receipts are emitted by the build's own "
        "phibed/box/receipt.py::issue_box_receipt to a temp chain; the chain "
        "verifies end-to-end.",
    ]
    return make_result(
        "parity_smart_dose",
        "row 24 — NEMA XR-29 smart dose: the RDSR dose-record coverage",
        assertions, outputs, findings,
        inputs={"required_fields": list(required),
                "temp_chain": str(chain_path)},
    )


if __name__ == "__main__":   # pragma: no cover
    from _parity_common import finalize
    for fn, tid in ((run_dose_check, "parity_dose_check"),
                    (run_smart_dose, "parity_smart_dose")):
        r = finalize(fn())
        print(f"[{tid}] {'PASS' if r['pass'] else 'FAIL'}  "
              f"({r['n_pass']}/{r['n_assertions']})")
        for a in r["assertions"]:
            print(f"  {'OK ' if a['pass'] else 'FAIL'} {a['name']}: "
                  f"{a['actual']}")
