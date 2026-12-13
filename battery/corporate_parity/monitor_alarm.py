# -*- coding: utf-8 -*-
"""
corporate_parity/monitor_alarm.py — row 42 (IEC 60601-2-49 multiparameter
monitors: safety + essential performance).

PARITY_monitor_alarm_display_integrity: the console's ``stats`` state matches
the session's actual state after an operation sequence, and every refusal
produces a sealed receipt.

Real computation against the BUILT ``phibed/session.py`` (not the battery's
SIMS model):
  * the operation sequence is ``refuse -> stop -> resume``:
      1. ``session --scale cosmic``  -> refused by the R2 wall (a sealed
         refusal receipt);
      2. ``stop``                     -> de-coheres to STANDBY at rung-0 (the
         envelopes gate down, the floors continue, the receipts continue);
      3. ``session``                  -> resumed (the LOCK/REGISTER gates are
         earned again);
  * every field ``Session.stats()`` reports about the session is compared to
    the session's live attribute — ``state_match_after_operation_sequence``;
  * every refusal in ``Session.refusals`` is a sealed receipt whose body hash
    + signature re-derive — ``refusal_receipt_coverage``.

Pass criterion (PARITY_MATRIX.md §2.2, row 42):
``state_match_after_operation_sequence == True`` and
``refusal_receipt_coverage == 1.0``.
"""
from __future__ import annotations

from _parity_common import (
    A, C_CRIT, C_TARGET, GAMMA, S1_WAV, make_result, verify_receipt,
)


def _state_match(stats: dict, s) -> dict:
    """Compare every state field the console's ``stats`` reports to the
    session's live attribute."""
    checks = {
        "session_id": stats["session_id"] == s.session_id,
        "state": stats["state"] == s.state,
        "rung": stats["rung"] == s.rung,
        "scale": stats["scale"] == s.scale,
        "mode": stats["mode"] == s.mode,
        "chapter": stats["chapter"] == s.chapter,
        "C": stats["C"] == s.C,
        "omega_C": stats["omega_C"] == s.omega_C,
        "C_crit": stats["C_crit"] == C_CRIT,
        "target": stats["target"] == C_TARGET,
        "gamma": stats["gamma"] == GAMMA,
        "gates": stats["gates"] == s.gates,
        "n_drive_rows": stats["n_drive_rows"] == len(s.drive_table),
        "n_receipts": stats["n_receipts"] == len(s.receipts),
        "n_refusals": stats["n_refusals"] == len(s.refusals),
        "n_cycles": stats["n_cycles"] == s.n_cycles,
        "wav_sha256": stats["wav_sha256"] == s.wav_sha,
        "quarantined": stats["quarantined"] == s.quarantined,
        "drop_records": stats["drop_records"] == s.drop_records,
    }
    return checks


def run_monitor_alarm() -> dict:
    import tempfile
    from pathlib import Path
    from phibed.session import Session

    # a TEMP session dir: the real Session persists its anchor + refusal
    # receipts (the build's designed behaviour); the assertion must not
    # pollute the campaign's receipts/sessions/ with test runs.
    chain_dir = Path(tempfile.mkdtemp(prefix="phibed_monitor_alarm_"))
    s = Session(wav_path=S1_WAV, mode="bedside", chain=None,
                chain_dir=chain_dir)

    # -- the operation sequence: refuse -> stop -> resume --------------------
    r_refuse = s.start_session(scale=["cosmic"])
    refused = (r_refuse.get("accepted") is False)
    refusal_code = ((r_refuse.get("refusal") or {}).get("report", {})
                    .get("refusal", {}).get("code"))

    r_stop = s.stop()
    stopped = (r_stop.get("state") == "STANDBY" and r_stop.get("rung") == 0
               and r_stop.get("floors_continue") is True
               and r_stop.get("receipts_continue") is True)

    # the resume is a NORMAL session (the cosmic scale was the refused one)
    r_resume = s.start_session(scale=["micro", "macro"], earn_box=False)
    resumed = (r_resume.get("accepted") is True)

    stats = s.stats()
    checks = _state_match(stats, s)
    state_match = all(checks.values())

    # -- every refusal produces a sealed receipt -----------------------------
    n_refusals = len(s.refusals)
    verified = 0
    refusal_details = []
    for ref in s.refusals:
        v = verify_receipt(ref, expected_input_sha256=s.wav_sha)
        ok = bool(v["ok"])
        verified += 1 if ok else 0
        refusal_details.append({
            "seq": ref.get("seq"), "hash": ref.get("hash"),
            "code": (ref.get("report", {}).get("refusal", {}) or {}).get("code"),
            "verify_ok": ok, "errors": v.get("errors", []),
        })
    coverage = (verified / n_refusals) if n_refusals else 0.0

    headline = (state_match and coverage == 1.0)

    assertions = [
        A("PARITY_monitor_alarm_display_integrity",
          "state_match_after_operation_sequence == True and "
          "refusal_receipt_coverage == 1.0",
          {"state_match_after_operation_sequence": state_match,
           "refusal_receipt_coverage": coverage},
          headline,
          f"stats() matches the live session on {sum(checks.values())}/"
          f"{len(checks)} fields after refuse->stop->resume; "
          f"{verified}/{n_refusals} refusal receipts verify"),
        A("PARITY_state_match_after_operation_sequence", True, state_match,
          state_match,
          f"{sum(checks.values())}/{len(checks)} stats fields match: "
          f"{[k for k, v in checks.items() if not v] or 'all'}"),
        A("PARITY_refusal_receipt_coverage", 1.0, coverage, coverage == 1.0,
          f"{verified}/{n_refusals} refusals carry a sealed, WAV-bound "
          f"receipt that re-derives"),
        A("PARITY_operation_sequence_refuse_stop_resume",
          "refuse -> stop -> resume",
          {"refused": refused, "refusal_code": refusal_code,
           "stopped": stopped, "resumed": resumed,
           "final_state": stats["state"], "final_rung": stats["rung"]},
          refused and stopped and resumed,
          "cosmic scale refused by the R2 wall; stop de-cohered to STANDBY "
          "rung-0 (floors + receipts continue); the session resumed"),
        A("PARITY_refusal_is_sealed", True,
          all(d["verify_ok"] for d in refusal_details),
          all(d["verify_ok"] for d in refusal_details),
          f"refusal codes: {[d['code'] for d in refusal_details]}"),
        A("PARITY_stats_reports_every_state_field", len(checks),
          sum(checks.values()),
          sum(checks.values()) == len(checks),
          "state/rung/scale/mode/chapter/C/omega_C/gates/counters/quarantine "
          "all match the live session"),
    ]
    outputs = {
        "operation_sequence": {"refused": refused, "refusal_code": refusal_code,
                               "stopped": stopped, "resumed": resumed},
        "state_match": state_match,
        "state_match_checks": checks,
        "n_state_fields": len(checks),
        "n_state_fields_matched": sum(checks.values()),
        "n_refusals": n_refusals,
        "n_refusals_verified": verified,
        "refusal_receipt_coverage": coverage,
        "refusal_details": refusal_details,
        "final_state": stats["state"],
        "final_rung": stats["rung"],
        "final_gates": stats["gates"],
        "n_receipts": stats["n_receipts"],
    }
    findings = [
        f"Row 42 (IEC 60601-2-49): after refuse->stop->resume the console's "
        f"stats() matches the live session on {sum(checks.values())}/"
        f"{len(checks)} state fields.",
        f"{verified}/{n_refusals} refusals produce a sealed, WAV-bound "
        f"receipt that re-derives — a refusal is never a console message.",
    ]
    return make_result(
        "parity_monitor_alarm",
        "row 42 — IEC 60601-2-49 monitor display integrity + sealed refusals",
        assertions, outputs, findings,
        inputs={"wav": str(S1_WAV), "sequence": "refuse -> stop -> resume"},
    )


if __name__ == "__main__":   # pragma: no cover
    from _parity_common import finalize
    r = finalize(run_monitor_alarm())
    print(f"[parity_monitor_alarm] {'PASS' if r['pass'] else 'FAIL'}  "
          f"({r['n_pass']}/{r['n_assertions']})")
    for a in r["assertions"]:
        print(f"  {'OK ' if a['pass'] else 'FAIL'} {a['name']}: {a['actual']}")
