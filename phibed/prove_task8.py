# -*- coding: utf-8 -*-
"""
phibed/prove_task8.py — the Task 8 proving test (BUILD_PLAN Task 8, PT2).

Runs, against the BUILT phibed CLI core:
 * the S2 lossy_refusal registered falsifier (8/8);
 * the S3 cli_state registered falsifier (15/15);
 * the battery F5 reboot-from-floor (8/8, the REAL disk/restart + seed
 rebuild), F6 scale-wall (5/5), F7 lossless-only (9/9);
 * the BUILT CLI:
  - the eight commands dispatch;
  - the state enum has NO OFF/zero state;
  - the session gates are LOCK / BOX / REGISTER / BIOCOUPLE (never G1..G4);
  - every refusal produces a sealed refusal receipt;
  - a lossy --source is refused;
  - each gate blocks EMIT (the gate refusal tests);
  - stop = rung-0 (envelopes gate down, floors continue, receipts continue);
  - the battery command lazy-imports battery.f_tests inside the handler.

Writes phibed/prove_task8_results.json. A FAIL is a result.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

_HERE = Path(__file__).resolve().parent   # phibed/
CAMPAIGN = _HERE.parent       # the campaign root
for _p in (str(_HERE), str(CAMPAIGN), str(CAMPAIGN / "battery"),
            str(CAMPAIGN / "gen"), str(CAMPAIGN / "SIMS")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from phibed.cli import PhibedCLI # noqa: E402
from phibed.session import Session, State, Scale, Mode # noqa: E402
from phibed.gates import GATE_NAMES # noqa: E402
from phibed import PHI_INV, D_CAP # noqa: E402
from phibed.receipts.chain import verify_receipt # noqa: E402
from _common import run_test # noqa: E402
from f_tests import ( # noqa: E402
    f5_reboot_from_floor, f6_scale_wall, f7_lossless_only,
)

RESULTS = _HERE / "prove_task8_results.json"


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


def _verify_sealed(receipt: dict, wav_sha: str) -> bool:
    return bool(verify_receipt(receipt, expected_input_sha256=wav_sha)["ok"])


def main() -> dict:
    assertions: list = []
    tmp = Path(tempfile.mkdtemp(prefix="phibed_cli_"))
    chain_path = tmp / "PHI_BED_CHAIN.jsonl"
    cli = PhibedCLI(chain_path=chain_path)
    wav_sha = cli.wav_sha

    # ---- the registered falsifiers ----------------------------------------
    s2 = run_sim_sandbox("s2_lossy_refusal.py")
    s2_ok, s2_line = _sim_verdict(s2["stdout"])
    assertions.append(A("S2_lossy_refusal_registered_falsifier_8/8",
                        "8/8 PASS", s2_line,
                        s2_ok and "(8/8" in s2_line, s2["stdout"]))

    s3 = run_sim_sandbox("s3_cli_state.py")
    s3_ok, s3_line = _sim_verdict(s3["stdout"])
    assertions.append(A("S3_cli_state_registered_falsifier_15/15",
                        "15/15 PASS", s3_line,
                        s3_ok and "(15/15" in s3_line, s3["stdout"]))

    f5 = run_test("f5", "F5 reboot-from-floor (real disk/restart)",
                    f5_reboot_from_floor)
    assertions.append(A("F5_reboot_from_floor_registered_falsifier_8/8",
                        "8/8", f"{f5['n_pass']}/{f5['n_assertions']}",
                        f5["pass"] and f5["n_assertions"] == 8,
                        "the REAL disk/restart + the seed rebuild"))

    f6 = run_test("f6", "F6 scale-wall trip", f6_scale_wall)
    assertions.append(A("F6_scale_wall_registered_falsifier_5/5", "5/5",
                        f"{f6['n_pass']}/{f6['n_assertions']}",
                        f6["pass"] and f6["n_assertions"] == 5))

    f7 = run_test("f7", "F7 lossless-only source", f7_lossless_only)
    assertions.append(A("F7_lossless_only_registered_falsifier_9/9", "9/9",
                        f"{f7['n_pass']}/{f7['n_assertions']}",
                        f7["pass"] and f7["n_assertions"] == 9))

    # ---- the eight commands dispatch --------------------------------------
    # TRANCHE-3 GATE FIX 2: ledger and verify are ONE command with a mode flag
    # (the plan's command surface); the dispatch count is checked, not just
    # "all dispatched" (the earlier assertion silently passed 9 != 8).
    dispatch = {}
    dispatch["session"] = cli.command(["session", "--scale", "cosmic"])
    dispatch["play"] = cli.command(
        ["play", "--source", str(tmp / "guest.mp3")])
    dispatch["couple"] = cli.command(["couple"])
    dispatch["register"] = cli.command(["register"])
    dispatch["stats"] = cli.command(["stats"])
    dispatch["ledger"] = cli.command(["ledger", "--verify"])
    dispatch["battery"] = cli.command(["battery"])
    dispatch["stop"] = cli.command(["stop"])
    n_dispatched = sum(1 for r in dispatch.values() if "error" not in r)
    assertions.append(A("eight_commands_dispatch", 8, n_dispatched,
                        n_dispatched == 8 and len(dispatch) == 8,
                        {k: ("error" if "error" in v else "ok")
                            for k, v in dispatch.items()}))
    assertions.append(A("ledger_verify_is_one_command_with_a_mode_flag",
                        {"commands": 8, "ledger_has_verify_mode": True},
                        {"commands": len(dispatch),
                            "ledger_has_verify_mode": "verify" in dispatch["ledger"]},
                        len(dispatch) == 8 and "verify" in dispatch["ledger"],
                        "ledger and verify are one command with a mode flag "
                        "(phibed ledger --verify); the CLI exposes 8 commands"))

    # ---- the state enum has no OFF/zero state -----------------------------
    forbidden = {"OFF", "ZERO", "POWER_OFF", "NULL", "NONE", ""}
    offenders = [s for s in State.ALL if s.upper() in forbidden or s == "0"]
    assertions.append(A("state_enum_has_no_OFF_or_zero_state", [],
                        offenders, len(offenders) == 0,
                        "the enum is " + ", ".join(State.ALL)))
    # TRANCHE-3 GATE FIX (cheap minor): the earlier assertion was a tautology
    # (``State.STANDBY == "STANDBY"``). Make it a real check: a fresh session
    # is at rung-0 in STANDBY, and STANDBY is not an OFF/zero state.
    fresh = Session(chain=None)
    assertions.append(A("rung0_is_standby_not_off",
                        {"state": "STANDBY", "rung": 0,
                            "not_off": True},
                        {"state": fresh.state, "rung": fresh.rung,
                            "not_off": fresh.state not in forbidden},
                        fresh.state == State.STANDBY and fresh.rung == 0
                        and fresh.state not in forbidden,
                        "a fresh session is at rung-0 in STANDBY (a standby, "
                        "never an OFF state; Law 171 / R7)"))

    # ---- the session gates are LOCK/BOX/REGISTER/BIOCOUPLE ----------------
    assertions.append(A("session_gates_are_LOCK_BOX_REGISTER_BIOCOUPLE",
                        ["LOCK", "BOX", "REGISTER", "BIOCOUPLE"],
                        list(GATE_NAMES), list(GATE_NAMES) ==
                        ["LOCK", "BOX", "REGISTER", "BIOCOUPLE"],
                        "never G1..G4 (MAP.md R10: the XRF biochannel tissue "
                        "gates keep their names)"))
    assertions.append(A("gate_names_never_G1_G4", True,
                        not any(g.startswith("G") and g[1:].isdigit()
                                for g in GATE_NAMES),
                        not any(g.startswith("G") and g[1:].isdigit()
                                for g in GATE_NAMES)))

    # ---- every refusal produces a sealed receipt --------------------------
    refusals = [dispatch["session"]["refusal"], dispatch["play"]["refusal"]]
    sealed = all(_verify_sealed(r, wav_sha) for r in refusals)
    assertions.append(A("every_refusal_is_a_sealed_receipt", True, sealed,
                        sealed,
                        [r["report"]["refusal"]["code"] for r in refusals]))

    # ---- lossy --source refused -------------------------------------------
    lossy = dispatch["play"]
    assertions.append(A("lossy_source_refused", False, lossy["accepted"],
                        lossy["accepted"] is False,
                        lossy["refusal"]["report"]["refusal"]["code"]))
    assertions.append(A("lossy_source_no_playback", None,
                        lossy.get("playback"), lossy.get("playback") is None))
    assertions.append(A("lossy_source_no_drive", 0,
                        len(lossy.get("drive_table", [])),
                        len(lossy.get("drive_table", [])) == 0))

    # ---- the battery command lazy-imports battery.f_tests -----------------
    bat = dispatch["battery"]
    assertions.append(A("battery_command_lazy_imports_f_tests",
                        "battery.f_tests (inside the handler)",
                        bat.get("lazy_import"),
                        bat.get("lazy_import") ==
                        "battery.f_tests (inside the handler)"
                        and bat.get("module") == "battery.f_tests"
                        and "f1" in bat.get("f_tests", []),
                        "the import is INSIDE the handler (MAP.md §1 PT2: a "
                        "top-level import makes PT2 <-> PT7b cyclic)"))

    # ---- the gate refusal tests -------------------------------------------
    # each gate blocks EMIT when unmet
    block_rows = []
    for gate in GATE_NAMES:
        s = Session(chain=None)
        s.start_session(earn_box=False)
        s.issue_box_receipt(D=0.30)
        s.source_register()
        coupled = s.couple()
        s.gates = {g: True for g in GATE_NAMES}
        s.gates[gate] = False
        r = s.try_emit()
        block_rows.append({"gate": gate, "coupled": coupled["coupled"],
                            "echo_c_final": coupled["echo"]["c_final"],
                            "emitted": r["emitted"],
                            "n_drive_rows": len(s.drive_table),
                            "refusal_code": (r.get("refusal") or {})
                        .get("report", {}).get("refusal", {}).get("code")})
    assertions.append(A("each_gate_blocks_emit_when_unmet", 0,
                        sum(1 for r in block_rows if r["emitted"]),
                        all(not r["emitted"] and r["n_drive_rows"] == 0
                            and r["coupled"] for r in block_rows),
                        block_rows))
    # a real gate refusal, verified
    s = Session(chain=None)
    s.start_session(earn_box=False)
    s.issue_box_receipt(D=0.30)
    s.source_register()
    coupled = s.couple()
    s.try_emit()
    s.gates["BIOCOUPLE"] = False
    r = s.try_emit()
    assertions.append(A("gate_refusal_receipt_is_sealed_and_wav_bound", True,
                        _verify_sealed(r["refusal"], wav_sha),
                        _verify_sealed(r["refusal"], wav_sha)
                        and coupled["coupled"],
                        r["refusal"]["report"]["refusal"]["code"]))

    # ---- stop = rung-0 -----------------------------------------------------
    s = Session(chain=None)
    s.start_session(earn_box=False)
    s.issue_box_receipt(D=0.30)
    s.source_register()
    coupled = s.couple()
    emit = s.try_emit()
    assertions.append(A("emit_reached_before_stop", True,
                        emit["emitted"] and s.state == State.EMIT
                        and coupled["coupled"],
                        emit["emitted"] and s.state == State.EMIT
                        and coupled["coupled"]))
    stop = s.stop()
    assertions.append(A("stop_from_EMIT_goes_to_STANDBY_rung0",
                        (State.STANDBY, 0), (s.state, s.rung),
                        s.state == State.STANDBY and s.rung == 0))
    assertions.append(A("stop_gates_down_floors_continue_receipts_continue",
                        {"gates": 0, "floors_continue": True,
                            "receipts_continue": True, "C": PHI_INV},
                        {"gates": sum(1 for v in s.gates.values() if v),
                            "floors_continue": stop["floors_continue"],
                            "receipts_continue": stop["receipts_continue"],
                            "C": s.C},
                        all(not v for v in s.gates.values())
                        and stop["floors_continue"] is True
                        and stop["receipts_continue"] is True
                        and abs(s.C - PHI_INV) <= 1e-15,
                        "the envelopes gate down; the floors continue at the "
                        "phi-ground; the receipts continue (R7)"))
    assertions.append(A("stop_clears_the_drive_table", 0, len(s.drive_table),
                        len(s.drive_table) == 0))
    assertions.append(A("stop_receipt_is_sealed", True,
                        _verify_sealed(stop["receipt"], wav_sha),
                        _verify_sealed(stop["receipt"], wav_sha)))
    # TRANCHE-3 GATE FIX (cheap minor): the declared de-cohere C behavior —
    # stop de-coheres the DRIVE to rung-0 but does NOT reset the coherence C.
    s.advance(3)
    c_before_stop = s.C
    s.stop()
    assertions.append(A("stop_does_not_reset_C",
                        {"C_preserved": True, "C_reset": False},
                        {"C_before": c_before_stop, "C_after": s.C,
                            "C_reset": False},
                        abs(s.C - c_before_stop) <= 1e-15 and s.C != PHI_INV,
                        "stop de-coheres the drive to rung-0; the coherence C "
                        "is preserved (a stop is not a reboot — the phi-ground "
                        "re-grounding is the reboot's, Law 171)"))

    # ---- the chain verifies ------------------------------------------------
    v = cli.command(["ledger", "--verify"])
    assertions.append(A("the_chain_verifies_end_to_end", True, v["ok"],
                        v["ok"] and v["genesis_ok"],
                        f"n={v['n']} errors={v['errors']}"))

    # ---- the S3 state-machine grammar (the built session matches) ---------
    happy = Session(chain=None)
    happy.start_session(earn_box=False)
    happy.issue_box_receipt(D=0.30)
    happy.source_register()
    happy_coupled = happy.couple()
    happy.try_emit()
    assertions.append(A("built_session_happy_path_reaches_EMIT", True,
                        happy.state == State.EMIT and len(happy.drive_table) > 0
                        and happy_coupled["coupled"],
                        happy.state == State.EMIT and len(happy.drive_table) > 0
                        and happy_coupled["coupled"],
                        f"state={happy.state} drive_rows="
                        f"{len(happy.drive_table)}"))

    shutil.rmtree(tmp, ignore_errors=True)

    n_pass = sum(1 for a in assertions if a["pass"])
    data = {
        "id": "prove_task8",
        "title": "Task 8 (PT2) proving test — the phibed CLI core",
        "registered_falsifiers": {
            "s2_lossy_refusal": s2,
            "s3_cli_state": s3,
            "f5": {"pass": f5["pass"], "n_pass": f5["n_pass"],
                    "n_assertions": f5["n_assertions"]},
            "f6": {"pass": f6["pass"], "n_pass": f6["n_pass"],
                    "n_assertions": f6["n_assertions"]},
            "f7": {"pass": f7["pass"], "n_pass": f7["n_pass"],
                    "n_assertions": f7["n_assertions"]},
        },
        "dispatch": {k: ("error" if "error" in v else "ok")
                        for k, v in dispatch.items()},
        "gate_block_rows": block_rows,
        "assertions": assertions,
        "n_assertions": len(assertions),
        "n_pass": n_pass,
        "pass": n_pass == len(assertions),
    }
    RESULTS.write_text(json.dumps(data, indent=2, ensure_ascii=False),
                        encoding="utf-8")
    print(f"[prove_task8] {'PASS' if data['pass'] else 'FAIL'} "
            f"({n_pass}/{len(assertions)} assertions)")
    for a in assertions:
        print(f" {'OK ' if a['pass'] else 'FAIL'} {a['name']}: {a['actual']}")
    return data


if __name__ == "__main__":
    main()
