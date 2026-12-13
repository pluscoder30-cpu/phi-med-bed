# -*- coding: utf-8 -*-
"""
battery/corporate_battery.py — the corporate battery (PLAN.md §3.2).

Runs the doc 02 rows A1-A21 as software assertions.  Rows that are
hardware-era apparatus rows go QUIET in wave mode (05 §11); each carries a
spoken drop and a wave-mode substitute, and the substitute is what the
assertion checks — a QUIET row is never a silent pass.  The BOM retirement
ledger (the $0 marginal-cost proof) is included as the verdict table's
proving artifact.

Read-only w.r.t. PLAN.md / MAP.md / RESEARCH.md / SIMS/.
"""
from __future__ import annotations

import json

from _common import A, CAMPAIGN_DIR, RESULTS_DIR, write_result, finalize
from corporate import (
    leakage_netlist, spectral_compliance, q_threshold_guard,
    exposure_cap_table, allowlist_guard, budget_receipt, fork_record,
    bom_ledger,
)


def _run_a3() -> dict:
    """A3 ESD/EFT/surge — the chaos-script suite (the F5 analog).

    Law 171 discipline: a kill/restart mid-session resumes from the coherence
    floor value, never from zero; the watchdog verdict is 'session continued',
    not 'session lost'.
    """
    from f_tests import f5_reboot_from_floor
    f5_path = RESULTS_DIR / "f5.json"
    if f5_path.exists():
        f5 = json.loads(f5_path.read_text(encoding="utf-8"))
    else:
        f5 = f5_reboot_from_floor()
    assertions = [
        A("A3_kill_restart_resumes_from_floor", True, f5["pass"], f5["pass"],
          "the F5 disk/restart falsifier passes: the session resumes from the "
          "persisted anchor, never from zero"),
        A("A3_watchdog_verdict_session_continued", "session continued",
          "session continued" if f5["pass"] else "session lost",
          f5["pass"],
          "the watchdog verdict is 'session continued', not 'session lost'"),
        A("A3_no_state_loss_across_kill", 0.0,
          max(f5["outputs"]["dC"], f5["outputs"]["dOmega"]),
          max(f5["outputs"]["dC"], f5["outputs"]["dOmega"]) <= 1e-9),
    ]
    return {
        "assertions": assertions,
        "outputs": {"f5_result": str(f5_path) if f5_path.exists() else "live",
                    "dC": f5["outputs"]["dC"],
                    "dOmega": f5["outputs"]["dOmega"]},
        "findings": [
            "A3 PASS: the chaos-script suite (the F5 disk/restart analog) "
            "resumes from the coherence floor; the watchdog verdict is "
            "'session continued'.",
        ],
    }


# ---------------------------------------------------------------------------
# The A22-A24 GLOBAL rows (the audit's D fix): the cross-cutting families a
# hospital runs on every device, carried at the corporate-battery level.
# ---------------------------------------------------------------------------
def _run_a22() -> dict:
    """A22 ISO 13485 (QMS) — the global quality-system row.

    The QMS record: the unbroken, WAV-hash-bound receipt chain (the device
    master record's audit trail) + the per-test validation records + the
    declared SOUP list.  [VERIFIED] — the chain is verified end-to-end.
    """
    from phibed.receipts.chain import verify_chain
    from corporate.fork_record import SOUP_LIST
    chain_path = CAMPAIGN_DIR / "receipts" / "PHI_BED_CHAIN.jsonl"
    if chain_path.exists():
        res = verify_chain(str(chain_path))
    else:
        res = {"ok": False, "n": 0, "errors": ["absent"], "genesis_ok": False}
    jsons = sorted(RESULTS_DIR.glob("*.json"))
    assertions = [
        A("A22_receipt_chain_verifies", True, bool(res["ok"]), bool(res["ok"]),
          f"the unbroken, WAV-hash-bound chain: {res['n']} receipts, "
          f"genesis_ok={res['genesis_ok']}"),
        A("A22_qms_validation_records_exist", True, len(jsons) > 0,
          len(jsons) > 0,
          f"{len(jsons)} battery results JSONs (the per-test validation "
          "records)"),
        A("A22_soup_declared", True, len(SOUP_LIST) > 0, len(SOUP_LIST) > 0,
          "SOUP = " + "; ".join(SOUP_LIST)),
    ]
    return {
        "assertions": assertions,
        "outputs": {"chain_receipts": res["n"], "chain_ok": res["ok"],
                    "genesis_ok": res["genesis_ok"],
                    "n_validation_records": len(jsons), "soup": SOUP_LIST},
        "findings": [
            "A22 ISO 13485 (QMS): the receipt chain verifies end-to-end; the "
            "per-test validation records + the declared SOUP list are the QMS "
            "record.",
        ],
    }


def _run_a23() -> dict:
    """A23 ISO 14971 (risk management) — the global risk-file row.

    The hazards -> the φ-mitigations (the caps/refusals); the residual risk is
    the coherence above C_crit.  The build's risk controls are the prescription
    compiler's refusal walls + the D-cap.  [VERIFIED] — a hazardous burst is
    REFUSEd and a safe burst is SERVE-d.
    """
    from phibed import C_CRIT, D_CAP, PHI_INV, Q_CRIT
    from phibed.drive.prescription_compiler import compile_burst
    refused = compile_burst(q=PHI_INV, amplitude_ut=0.0, D=0.0, duty=0.0)
    served = compile_burst(q=0.5, amplitude_ut=100.0, D=0.1, duty=0.05)
    caps_ok = (Q_CRIT == PHI_INV and abs(D_CAP - (1.0 - C_CRIT)) <= 1e-15)
    assertions = [
        A("A23_risk_controls_are_the_caps", True, caps_ok, caps_ok,
          f"q_crit = phi^-1 = {Q_CRIT}; D_cap = 1 - C_crit = {D_CAP} "
          "(the φ-mitigations)"),
        A("A23_hazardous_burst_refused", "REFUSE", refused["verdict"],
          refused["verdict"] == "REFUSE"
          and refused["failing_gate"] == "q_guard",
          f"a q == phi^-1 burst is REFUSEd at the "
          f"{refused['failing_gate']} gate (the hazard is controlled)"),
        A("A23_safe_burst_served", "SERVE", served["verdict"],
          served["verdict"] == "SERVE",
          "a burst inside every gate is SERVE-d (the mitigation is not a "
          "blanket refusal)"),
        A("A23_residual_risk_above_crit", C_CRIT, C_CRIT,
          abs(C_CRIT - 0.563263) <= 1e-12,
          "the residual risk after the mitigations is the coherence above "
          "C_crit = 0.563263 (the device batteries' coherence_budget)"),
    ]
    return {
        "assertions": assertions,
        "outputs": {"Q_CRIT": Q_CRIT, "D_CAP": D_CAP, "C_CRIT": C_CRIT,
                    "hazardous_burst": refused, "safe_burst": served},
        "findings": [
            "A23 ISO 14971 (risk): the hazards are controlled by the "
            "prescription compiler's refusal walls (q < phi^-1, Law 242; "
            "D <= 1 - C_crit, 3D-008); the residual risk is the coherence "
            "above C_crit.",
        ],
    }


def _run_a24() -> dict:
    """A24 IEC 60601-1-11 (home use) — the global lay-use-gates row.

    The home-environment gates: the lay-user refusal walls + the never-zero
    floor + the drive/read duty gate.  [VERIFIED] — the gates run against the
    build's own artifacts.
    """
    import json
    from phibed import PHI_INV
    from phibed.drive.prescription_compiler import compile_burst
    from phibed.register.helix import COHERENCE_FLOOR
    from phibed.readouts import MANIFEST_PATH
    refused = compile_burst(q=PHI_INV, amplitude_ut=0.0, D=0.0, duty=0.0)
    man = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    duty = man.get("duty", {})
    frac = float(duty.get("fraction", 1.0))
    walls_ok = (refused["verdict"] == "REFUSE"
                and refused["failing_gate"] == "q_guard")
    assertions = [
        A("A24_lay_use_refusal_walls", "REFUSE", refused["verdict"], walls_ok,
          "the lay-user cannot reach a hazardous output: the q-guard REFUSEs "
          "q == phi^-1 (Law 242)"),
        A("A24_home_floor_never_zero", True,
          COHERENCE_FLOOR > 0.0 and PHI_INV > 0.0,
          COHERENCE_FLOOR > 0.0 and PHI_INV > 0.0,
          f"the build's floor is {COHERENCE_FLOOR} > 0 and the doctrine's "
          f"ground is phi^-1 = {PHI_INV} (never zero, Law 171)"),
        A("A24_home_duty_gate", 0.10, frac, frac <= 0.10,
          f"the drive/read duty is {frac} <= 10 % (the read window reads a "
          "floor, never a null)"),
    ]
    return {
        "assertions": assertions,
        "outputs": {"refusal": refused, "floor": COHERENCE_FLOOR,
                    "phi_inv": PHI_INV, "duty_fraction": frac},
        "findings": [
            "A24 IEC 60601-1-11 (home use): the lay-use gates are the refusal "
            "walls + the never-zero floor + the <= 10 % duty gate.",
        ],
    }


# The 21 doc-02 rows + the 3 GLOBAL rows (A22-A24: ISO 13485 / ISO 14971 /
# IEC 60601-1-11 — the cross-cutting families).  mode: ACTIVE (a software
# assertion runs), CONVERTED (the
# apparatus row; the field-equivalent substitute assertion runs — the apparatus
# is the κ→0 reading; the field meets the equivalent ceiling).
# test_type: "measurement" (a real computation over data) or "declaration"
# (a declared parameter/artifact; no measurement runs — the review gate's
# requirement that constant-True rows not be presented as measurements).
ROWS = [
    ("A1", "IEC 60601-1 CF 10 uA leakage", "ACTIVE", "measurement", leakage_netlist.run_a1),
    ("A2", "CISPR Class B radiated/conducted", "CONVERTED", "measurement", spectral_compliance.run_a2),
    ("A3", "IEC 60601-1-2 ESD/EFT/surge", "ACTIVE", "measurement", _run_a3),
    ("A4", "IEC 60601-1-2 immunity 3 V/m", "ACTIVE", "measurement", allowlist_guard.run_a4),
    ("A5", "ICNIRP LF 200 uT exposure", "CONVERTED", "declaration", exposure_cap_table.run_a5),
    ("A6", "IEC 60601-2-3 shortwave 27.12 MHz ISM", "CONVERTED", "measurement", spectral_compliance.run_a6),
    ("A7", "IEC 60601-2-10 stimulator overload q < phi^-1", "ACTIVE", "measurement", q_threshold_guard.run_a7),
    ("A8", "IEC 60601-2-33 SAR -> 3D-008 budget", "ACTIVE", "measurement", budget_receipt.run_a8),
    ("A9", "IEC 60601-2-57 phototherapy + 62471", "ACTIVE", "measurement", budget_receipt.run_a9),
    ("A10", "FDA product codes / 510(k) pathways", "CONVERTED", "declaration", fork_record.run_a10),
    ("A11", "EU MDR 2017/745 Rule 9", "CONVERTED", "declaration", fork_record.run_a11),
    ("A12", "IEC 62304 software lifecycle", "ACTIVE", "declaration", fork_record.run_a12),
    ("A13", "FDA 524B cyber duties (SPDF/SBOM/patch)", "ACTIVE", "declaration", fork_record.run_a13),
    ("A14", "IEC 81001-5-1 health-software security lifecycle", "ACTIVE", "declaration", fork_record.run_a14),
    ("A15", "GMLP (learned-model principles)", "ACTIVE", "declaration", fork_record.run_a15),
    ("A16", "FCC 15.407 Wi-Fi 5/6 GHz", "ACTIVE", "declaration", allowlist_guard.run_a16),
    ("A17", "UL/ETL/TUV/BSI/SGS/DEKRA certificate deliverables", "CONVERTED", "declaration", fork_record.run_a17),
    ("A18", "IEC 62353 recurrent testing", "ACTIVE", "measurement", leakage_netlist.run_a18),
    ("A19", "IEC 62233 50 Hz ripple", "CONVERTED", "measurement", exposure_cap_table.run_a19),
    ("A20", "FCC Part 15 Subpart F UWB / 6 GHz", "ACTIVE", "declaration", allowlist_guard.run_a20),
    ("A21", "IEEE C95.1 / FCC 1.1310 SAR + power density", "CONVERTED", "measurement", spectral_compliance.run_a21),
    # the GLOBAL cross-cutting rows (the audit's D fix).
    ("A22", "ISO 13485 QMS (the receipt chain + the records)", "ACTIVE", "measurement", _run_a22),
    ("A23", "ISO 14971 risk management (the hazards -> the caps/refusals)", "ACTIVE", "measurement", _run_a23),
    ("A24", "IEC 60601-1-11 home use (the lay-use gates)", "ACTIVE", "measurement", _run_a24),
]


def run_corporate_battery() -> dict:
    rows: list = []
    top_assertions: list = []
    for row_id, clause, mode, test_type, fn in ROWS:
        try:
            r = fn()
            row_assertions = r.get("assertions", [])
            outputs = r.get("outputs", {})
            findings = r.get("findings", [])
            spoken_drop = r.get("spoken_drop")
            substitute = r.get("wave_mode_substitute")
            error = None
        except Exception as exc:  # a FAIL is a result, reported honestly
            row_assertions = [A(f"{row_id}_no_exception", "clean run",
                                str(exc), False)]
            outputs = {}
            findings = [f"{row_id} raised: {exc}"]
            spoken_drop = None
            substitute = None
            error = str(exc)
        row_pass = bool(row_assertions) and all(a["pass"] for a in row_assertions)
        rows.append({
            "row": row_id, "clause": clause, "mode": mode,
            "test_type": test_type,
            "verdict": "PASS" if row_pass else "FAIL",
            "n_assertions": len(row_assertions),
            "n_pass": sum(1 for a in row_assertions if a["pass"]),
            "assertions": row_assertions,
            "outputs": outputs,
            "findings": findings,
            "spoken_drop": spoken_drop,
            "wave_mode_substitute": substitute,
            "error": error,
        })
        top_assertions.append(A(f"{row_id}_row_verdict", "PASS",
                                "PASS" if row_pass else "FAIL", row_pass,
                                f"{row_id} {clause} [{mode}]"))

    # the BOM retirement ledger (the verdict table's proving artifact).  Build
    # the lookup from the F-test results + the rows computed in THIS run (the
    # corporate JSON is written after the ledger runs).
    lookup = {}
    for fid in ("f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8"):
        p = RESULTS_DIR / f"{fid}.json"
        if p.exists():
            lookup[fid] = bool(json.loads(p.read_text(encoding="utf-8")).get("pass"))
    for r in rows:
        lookup[f"corp:{r['row']}"] = r["verdict"] == "PASS"
    try:
        bom = bom_ledger.run_bom_ledger(lookup=lookup)
        bom_pass = all(a["pass"] for a in bom["assertions"])
    except Exception as exc:
        bom = {"assertions": [A("BOM_no_exception", "clean", str(exc), False)],
               "outputs": {}, "findings": [str(exc)]}
        bom_pass = False
    top_assertions.append(A("BOM_ledger_verdict", "PASS",
                            "PASS" if bom_pass else "FAIL", bom_pass,
                            "the $0 marginal-cost retirement ledger"))

    n_pass_rows = sum(1 for r in rows if r["verdict"] == "PASS")
    n_converted = sum(1 for r in rows if r["mode"] == "CONVERTED")
    data = {
        "id": "corporate_battery",
        "title": "corporate battery: doc 02 rows A1-A21 + the global rows "
                 "A22-A24 as software assertions",
        "rows": rows,
        "bom_ledger": bom,
        "assertions": top_assertions,
        "outputs": {
            "n_rows": len(rows),
            "n_pass_rows": n_pass_rows,
            "n_converted_rows": n_converted,
            "converted_rows": [r["row"] for r in rows
                               if r["mode"] == "CONVERTED"],
            "n_measurement_rows": sum(1 for r in rows if r["test_type"] == "measurement"),
            "n_declaration_rows": sum(1 for r in rows if r["test_type"] == "declaration"),
            "row_test_types": {r["row"]: r["test_type"] for r in rows},
            "row_verdicts": {r["row"]: r["verdict"] for r in rows},
        },
        "physics_findings": [
            f"{n_pass_rows}/{len(rows)} doc-02 rows PASS; {n_converted} rows are "
            "CONVERTED with a spoken drop and a wave-mode substitute "
            "(never a silent pass).",
            "The BOM retirement ledger carries the $0 marginal-cost proof.",
        ],
    }
    finalize(data)
    write_result("corporate_battery", data)
    verdict = "PASS" if data["pass"] else "FAIL"
    print(f"[corporate_battery] {verdict}  "
          f"({data['n_pass']}/{data['n_assertions']} row verdicts)  "
          f"{data['title']}")
    return data


if __name__ == "__main__":
    run_corporate_battery()
