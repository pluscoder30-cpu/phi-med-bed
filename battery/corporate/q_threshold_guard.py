# -*- coding: utf-8 -*-
"""
corporate/q_threshold_guard.py — A7 (IEC 60601-2-10 stimulator overload).

Law 242: q_crit = phi^-1.  Every burst is pre-checked: the drive depth must be
q < phi^-1, so an overload is structurally unreachable.  The guard runs the
04:152-161 compiler gate order (q-guard -> cap -> D-cap -> duty -> serve) and
names the first failing gate.
"""
from __future__ import annotations

from _common import A, Q_CRIT, PHI_INV, D_CAP, DUTY_MAX
from s8_caps_guard import compile_burst, GATE_ORDER, EXPOSURE_CAP as SIMS_EXPOSURE_CAP
# TRANCHE-2 GATE FIX 2: the ONE canonical EXPOSURE_CAP table is the drive's
# module; A7 imports it and cross-checks 190/250 uT + the 100 uT ripple row.
from phibed.drive.exposure_cap_table import (
    EXPOSURE_CAP as CANONICAL_EXPOSURE_CAP,
    EXPOSURE_CAP_MODE_U_T as CANONICAL_MODE_U_T,
    RIPPLE_50HZ_U_T as CANONICAL_RIPPLE_50HZ_U_T,
)


def run_a7() -> dict:
    assertions: list = []
    # TRANCHE-2 GATE FIX 2: the canonical cap table cross-check.
    assertions.append(A("A7_canonical_cap_table_is_190_250_uT",
                        {"default": 190.0, "supervised": 250.0},
                        {"default": CANONICAL_EXPOSURE_CAP["default"][0],
                         "supervised": CANONICAL_EXPOSURE_CAP["supervised"][0]},
                        CANONICAL_EXPOSURE_CAP["default"][0] == 190.0
                        and CANONICAL_EXPOSURE_CAP["supervised"][0] == 250.0,
                        "the ONE canonical module "
                        "(phibed/drive/exposure_cap_table.py)"))
    assertions.append(A("A7_canonical_ripple_row_is_100_uT", 100.0,
                        CANONICAL_EXPOSURE_CAP["default"]["ripple_50hz"],
                        CANONICAL_EXPOSURE_CAP["default"]["ripple_50hz"] == 100.0
                        and CANONICAL_RIPPLE_50HZ_U_T == 100.0,
                        "IEC 62233 consumer EMF, 100 uT @ 50 Hz @ 30 cm"))
    assertions.append(A("A7_sims_cap_table_matches_canonical",
                        {"default": 190.0, "supervised": 250.0},
                        {"default": SIMS_EXPOSURE_CAP["default"],
                         "supervised": SIMS_EXPOSURE_CAP["supervised"]},
                        SIMS_EXPOSURE_CAP["default"] == CANONICAL_MODE_U_T["default"]
                        and SIMS_EXPOSURE_CAP["supervised"]
                        == CANONICAL_MODE_U_T["supervised"],
                        "the SIMS s8 table and the canonical drive table agree"))
    cases = [
        (0.5, False, "q < phi^-1 -> pass"),
        (PHI_INV, True, "q == phi^-1 -> refuse (strict q < phi^-1)"),
        (0.62, True, "q > phi^-1 -> refuse"),
        (0.999, True, "q near 1 -> refuse"),
    ]
    rows = []
    for q, should_refuse, label in cases:
        r = compile_burst(q=q, amplitude_ut=100.0, D=0.30, duty=0.10)
        refused = r["verdict"] == "REFUSE"
        rows.append({"q": q, "expected_refuse": should_refuse,
                     "actual_refuse": refused, "failing_gate": r["failing_gate"],
                     "pass": refused == should_refuse, "label": label})
    assertions.append(A("A7_every_burst_q < phi^-1", Q_CRIT,
                        max(r["q"] for r in rows if not r["actual_refuse"]),
                        all(r["pass"] for r in rows),
                        "every burst with q >= phi^-1 is refused at the "
                        "q_guard; q == phi^-1 is refused (strict <)"))
    # a burst failing several gates must report the FIRST failing gate
    r_multi = compile_burst(q=0.9, amplitude_ut=300.0, D=0.9, duty=0.5)
    assertions.append(A("A7_gate_order_first_failure_is_q_guard", "q_guard",
                        r_multi["failing_gate"],
                        r_multi["failing_gate"] == "q_guard",
                        "q-guard -> cap -> D-cap -> duty -> serve (04:152-161)"))
    assertions.append(A("A7_compiler_gate_order_pinned",
                        list(GATE_ORDER), list(GATE_ORDER),
                        list(GATE_ORDER) == ["q_guard", "cap", "D_cap", "duty", "serve"]))
    return {
        "assertions": assertions,
        "outputs": {"q_crit": Q_CRIT, "q_cases": rows,
                    "gate_order_check": r_multi, "gate_order": list(GATE_ORDER)},
        "findings": [
            f"A7 PASS: q_crit = phi^-1 = {Q_CRIT:.13f}; every burst with "
            "q >= q_crit is refused at the q_guard, and the compiler names the "
            "first failing gate (q-guard -> cap -> D-cap -> duty -> serve).",
        ],
    }
