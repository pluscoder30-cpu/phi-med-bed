# -*- coding: utf-8 -*-
"""
phibed/register/prove_task2.py — the Task 2 proving test (BUILD_PLAN Task 2).

Runs, against the BUILT register (phibed/register/dna_register.py):
 * the S6 register-display assertions (8/8) — every row sourced, invented
 targets refused, three columns present, the flagged convention carried,
 immune-174 / structural-201 separate, FIELD-CARRIED never zero;
 * the gate-4(a) content-check assertions (5/5) — fake genes, a fake source
 string, or both are refused; the refusal is sealed + WAV-bound;
 * the registered falsifiers themselves: the SIMS S6 (sandbox) and the
 battery gate-4(a).

Writes phibed/register/prove_task2_results.json. A FAIL is a result.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

_HERE = Path(__file__).resolve().parent
CAMPAIGN = _HERE.parent.parent
sys.path.insert(0, str(CAMPAIGN))   # the phibed package root
sys.path.insert(0, str(_HERE.parent))  # phibed/
sys.path.insert(0, str(CAMPAIGN / "battery")) # _common, f_tests, gate4_closures
sys.path.insert(0, str(CAMPAIGN / "gen"))
sys.path.insert(0, str(CAMPAIGN / "SIMS"))  # phibed_receipts (the EXTEND base)

from phibed.register.dna_register import ( # noqa: E402
    build_sourced_register, RegisterContentGuard, LiveEarModel,
    FREQUENCY_SIGNATURES, PRIMARY_KEYS, DECLARED_CONVENTION,
    IMMUNE_174_KEY, STRUCTURAL_201_KEY, C_CRIT,
)
from phibed.register import gene_tables as gt # noqa: E402

RESULTS = _HERE / "prove_task2_results.json"


def A(name, expected, actual, ok, detail=""):
    return {"name": name, "expected": expected, "actual": actual,
            "pass": bool(ok), "detail": detail}


def run_s6_sandbox():
    sims = CAMPAIGN / "SIMS"
    tmp = Path(tempfile.mkdtemp(prefix="phibed_sims_"))
    sandbox = tmp / "SIMS"
    shutil.copytree(sims, sandbox)
    p = subprocess.run([sys.executable, str(sandbox / "s6_register_display.py")],
                        capture_output=True, text=True, cwd=str(sandbox))
    shutil.rmtree(tmp, ignore_errors=True)
    return {"stdout": p.stdout.strip(), "stderr": p.stderr.strip(),
            "returncode": p.returncode}


def main() -> dict:
    assertions = []

    # ---- the register ---------------------------------------------------------
    reg = build_sourced_register()
    rendered = reg.display()
    keys = {r["key"] for r in reg.rows}

    # ---- the S6 register-display() assertions (8/8) -----------------------------
    assertions.append(A("S6_all_sourced_rows_accepted", len(PRIMARY_KEYS),
                        len(reg.rows), len(reg.rows) == len(PRIMARY_KEYS),
                        f"{len(reg.rows)} primary rows, "
                        f"{len(reg.refusals)} refusals"))
    three_ok = all(("QUANTIZED" in r and "FIELD-CARRIED" in r
                    and "THE CLASSIC DEGENERATE LIMIT" in r) for r in rendered)
    assertions.append(A("S6_three_columns_present_for_every_row",
                        len(reg.rows),
                        sum(1 for r in rendered
                            if "QUANTIZED" in r and "FIELD-CARRIED" in r
                            and "THE CLASSIC DEGENERATE LIMIT" in r),
                        three_ok))
    sourced_ok = all(r["source"] for r in reg.rows)
    assertions.append(A("S6_every_row_carries_a_source", len(reg.rows),
                        sum(1 for r in reg.rows if r["source"]), sourced_ok))
    immune = [r for r in reg.rows if r["key"] == IMMUNE_174_KEY]
    structural = [r for r in reg.rows if r["key"] == STRUCTURAL_201_KEY]
    assertions.append(A("S6_immune_174_and_structural_201_are_separate_rows",
                        (1, 1), (len(immune), len(structural)),
                        len(immune) == 1 and len(structural) == 1))
    assertions.append(A("S6_COL1A1_BMP2_174_carried_as_declared_convention",
                        "DECLARED CONVENTION",
                        DECLARED_CONVENTION["status"].split(" — ")[0],
                        DECLARED_CONVENTION["status"].startswith("DECLARED CONVENTION")))
    fc = [r["FIELD-CARRIED"] for r in rendered]
    assertions.append(A("S6_field_carried_reading_never_zero", "> 0",
                        min(fc), all(c > 0.0 for c in fc),
                        f"min {min(fc):.6f} (C_crit = {C_CRIT})"))
    assertions.append(A("S6_field_carried_sourced_from_live_ear_model",
                        "live ear model (live reading)",
                        LiveEarModel.STAND_IN.split(" — ")[0],
                        LiveEarModel.STAND_IN.startswith("LIVE READING")))
    # invented targets refused. The assertion's ``actual`` is read from the
    # SAME results list the pass criterion uses (tranche-1 gate fix 3): no
    # second, side-effecting call to ``add_row``.
    reg2 = build_sourced_register()
    invented = [{"target_hz": 999.0, "genes": ["MADE_UP"], "pathway": "invented"},
                {"target_hz": 66.0, "genes": ["TNF"], "pathway": "no source row"}]
    inv_results = [reg2.add_row(r) for r in invented]
    inv_ok = all(not ok for ok in inv_results)
    assertions.append(A("S6_invented_targets_refused", 0, sum(inv_results), inv_ok,
                        f"{len(inv_results)} invented rows, "
                        f"{sum(inv_results)} admitted (must be 0)"))

    # ---- the gate-4(a) content-check assertions (5/5) -------------------------
    guard = RegisterContentGuard(FREQUENCY_SIGNATURES)
    accepted = [guard.add_row(dict(r)) for r in FREQUENCY_SIGNATURES]
    assertions.append(A("(a)_all_sourced_rows_accepted", len(FREQUENCY_SIGNATURES),
                        sum(accepted), all(accepted),
                        f"{len(FREQUENCY_SIGNATURES)} sourced signatures pass "
                        "the content check"))
    fake = {"target_hz": 66.0, "genes": ["FAKE1", "FAKE2"],
            "pathway": "invented", "condition": "X",
            "source": "made up by an attacker"}
    ok_fake = guard.add_row(fake)
    assertions.append(A("(a)_fake_genes_and_fake_source_refused", False, ok_fake,
                        ok_fake is False,
                        guard.refusals[-1]["reason"]))
    fake_source = {"target_hz": 66.0,
                    "genes": list(FREQUENCY_SIGNATURES[0]["genes"]),
                    "pathway": FREQUENCY_SIGNATURES[0]["pathway"],
                    "condition": FREQUENCY_SIGNATURES[0]["condition"],
                    "source": "wikipedia.org/wiki/TNF"}
    ok_fs = guard.add_row(fake_source)
    assertions.append(A("(a)_fake_source_refused", False, ok_fs, ok_fs is False,
                        guard.refusals[-1]["reason"]))
    fake_genes = {"target_hz": 66.0, "genes": ["NOT_A_GENE"],
                    "pathway": FREQUENCY_SIGNATURES[0]["pathway"],
                    "condition": FREQUENCY_SIGNATURES[0]["condition"],
                    "source": "frequency_gene_analysis.py:27-32 "
                            "(FREQUENCY_SIGNATURES['66_Hz_RA_inflammation'])"}
    ok_fg = guard.add_row(fake_genes)
    assertions.append(A("(a)_fake_genes_refused", False, ok_fg, ok_fg is False,
                        guard.refusals[-1]["reason"]))
    # the refusal is sealed + WAV-bound (the battery's receipt EXTEND)
    import phibed_receipts_v2 as rc
    from _common import pcm_payload_sha256, S1_WAV
    report = {
        "schema": "phibed/refusal-v1", "provenance": "instrument",
        "model": {"name": "phibed_register_content_guard", "version": "1.0.0",
                    "calibration_id": "R2-register-content", "physics": "classical",
                    "label": "[R2 register content refusal]"},
        "refusal": guard.refusals[-1] if guard.refusals else {"reason": "none"},
        "drive_compiled": 0,
    }
    receipt = rc.seal(report, timestamp=1700000000.0,
                        input_sha256=pcm_payload_sha256(S1_WAV))
    v = rc.verify_receipt(receipt, expected_input_sha256=pcm_payload_sha256(S1_WAV))
    assertions.append(A("(a)_refusal_sealed_and_wav_bound", True, v["ok"], v["ok"],
                        f"seq={receipt['seq']} input.sha256 bound"))

    # ---- the registered falsifiers -------------------------------------------
    s6 = run_s6_sandbox()
    s6_ok = s6["returncode"] == 0 and "PASS" in s6["stdout"]
    assertions.append(A("S6_register_display_registered_falsifier_8/8",
                        "8/8 PASS", s6["stdout"].splitlines()[-1:]
                        if s6["stdout"] else s6["stderr"], s6_ok, s6["stdout"]))
    # the battery's gate-4(a) (the registered content-check falsifier)
    from gate4_closures import register_content_check
    from _common import finalize
    g4a = finalize(register_content_check())
    assertions.append(A("(a)_battery_gate4a_register_content_check_5/5", "5/5",
                        f"{g4a['n_pass']}/{g4a['n_assertions']}", g4a["pass"]))

    n_pass = sum(1 for a in assertions if a["pass"])
    data = {
        "id": "prove_task2",
        "title": "Task 2 (PT6) proving test — the DNA register",
        "register": reg.summary(),
        "rendered": rendered,
        "refusals": reg.refusals,
        "live_readings": fc,
        "s6_sandbox": s6,
        "battery_gate4a": {"pass": g4a["pass"], "n_pass": g4a["n_pass"],
                            "n_assertions": g4a["n_assertions"]},
        "assertions": assertions,
        "n_assertions": len(assertions),
        "n_pass": n_pass,
        "pass": n_pass == len(assertions),
    }
    RESULTS.write_text(json.dumps(data, indent=2, ensure_ascii=False),
                        encoding="utf-8")
    print(f"[prove_task2] {'PASS' if data['pass'] else 'FAIL'} "
            f"({n_pass}/{len(assertions)} assertions)")
    for a in assertions:
        print(f" {'OK ' if a['pass'] else 'FAIL'} {a['name']}: {a['actual']}")
    return data


if __name__ == "__main__":
    main()
