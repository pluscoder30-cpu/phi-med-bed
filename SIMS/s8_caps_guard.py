# -*- coding: utf-8 -*-
"""
S8 — caps_guard (PT5 / A5 / A7 / A8 / A19; 04:152-161 compiler gate order)

Load the exposure cap table (190 µT default / 250 µT supervised; 04:79-81,157)
and the q_crit guard (q_crit = phi^-1, Law 242), and run the 04 §3 compiler
gate order:

    q-guard -> cap -> D-cap -> duty -> serve

Asserts:
  * a compiled burst with q >= phi^-1 is REFUSED;
  * a compiled burst with D > 0.436737 is REFUSED;
  * the gate order is honoured (the first failing gate is named);
  * the cap table matches the em-feild super_field 250 uT verified design;
  * 190/250 = 76 % (the corrected arithmetic, PLAN.md:177).

Outputs: results/s8.json
"""
from __future__ import annotations

from _bootstrap import (
    capture, A, PHI, PHI_INV, C_CRIT, D_CAP, Q_CRIT,
    EXPOSURE_CAP_DEFAULT_U_T, EXPOSURE_CAP_SUPERVISED_U_T, DUTY_MAX,
)
import super_field
import phi_coil


# ---------------------------------------------------------------------------
# The declared EXPOSURE_CAP table (04:157/235 declared the symbol; it has no
# implementation anywhere — MAP.md R11 says build it fresh here).
# ---------------------------------------------------------------------------
EXPOSURE_CAP = {
    "default": EXPOSURE_CAP_DEFAULT_U_T,          # 190 uT
    "supervised": EXPOSURE_CAP_SUPERVISED_U_T,    # 250 uT (5x Earth)
}
EARTH_B_U_T = 50.0

GATE_ORDER = ("q_guard", "cap", "D_cap", "duty", "serve")


def compile_burst(q: float, amplitude_ut: float, D: float, duty: float,
                  mode: str = "default") -> dict:
    """The 04:152-161 compiler gate order, spoken gate by gate."""
    gates = []
    # 1. q-guard (Law 242: q_crit = phi^-1; every burst pre-checked q < phi^-1)
    if not (q < Q_CRIT):
        return {"verdict": "REFUSE", "failing_gate": "q_guard",
                "reason": f"q={q:.9f} >= q_crit={Q_CRIT:.9f} (Law 242)",
                "gates_checked": ["q_guard"]}
    gates.append("q_guard")
    # 2. cap (04:79-81,157; A5)
    cap = EXPOSURE_CAP[mode]
    if amplitude_ut > cap:
        return {"verdict": "REFUSE", "failing_gate": "cap",
                "reason": f"{amplitude_ut} uT > {cap} uT ({mode})",
                "gates_checked": gates + ["cap"]}
    gates.append("cap")
    # 3. D-cap (3D-008; A8)
    if D > D_CAP:
        return {"verdict": "REFUSE", "failing_gate": "D_cap",
                "reason": f"D={D:.6f} > {D_CAP:.6f} (3D-008)",
                "gates_checked": gates + ["D_cap"]}
    gates.append("D_cap")
    # 4. duty (04:144,159; 02:50-55)
    if duty > DUTY_MAX:
        return {"verdict": "REFUSE", "failing_gate": "duty",
                "reason": f"duty={duty} > {DUTY_MAX}",
                "gates_checked": gates + ["duty"]}
    gates.append("duty")
    # 5. serve
    return {"verdict": "SERVE", "failing_gate": None, "reason": "all gates met",
            "gates_checked": gates + ["serve"],
            "drive_row": {"q": q, "amplitude_ut": amplitude_ut, "D": D,
                          "duty": duty, "mode": mode}}


@capture("s8", "caps_guard: q-guard + exposure cap + D-cap + duty compiler")
def main() -> dict:
    assertions = []
    inputs = {
        "exposure_cap_uT": EXPOSURE_CAP,
        "q_crit": Q_CRIT,
        "D_cap": D_CAP,
        "duty_max": DUTY_MAX,
        "gate_order": GATE_ORDER,
        "sources": {"cap": "04:79-81,157; 02:23",
                    "q_crit": "Law 242:17,49",
                    "D_cap": "3D-008:16",
                    "duty": "04:144,159; 02:50-55"},
    }

    # ---- the q-guard ------------------------------------------------------
    q_cases = [
        (0.5, False, "q < phi^-1 -> pass"),
        (PHI_INV, True, "q == phi^-1 -> refuse (strict q < phi^-1)"),
        (0.62, True, "q > phi^-1 -> refuse"),
        (0.999, True, "q near 1 -> refuse"),
    ]
    q_rows = []
    for q, should_refuse, label in q_cases:
        r = compile_burst(q=q, amplitude_ut=100.0, D=0.30, duty=0.10)
        refused = r["verdict"] == "REFUSE"
        q_rows.append({"q": q, "expected_refuse": should_refuse,
                       "actual_refuse": refused, "failing_gate": r["failing_gate"],
                       "pass": refused == should_refuse, "label": label})
    assertions.append(A("q_guard_refuses_q_geq_phi_inv", 3,
                        sum(1 for r in q_rows if r["actual_refuse"]),
                        all(r["pass"] for r in q_rows),
                        "every q >= phi^-1 is refused at the q_guard"))

    # ---- the D-cap --------------------------------------------------------
    d_cases = [
        (0.30, False, "D < cap -> pass"),
        (D_CAP, False, "D == cap -> pass (<=)"),
        (0.45, True, "D > cap -> refuse"),
        (0.90, True, "D near 1 -> refuse"),
    ]
    d_rows = []
    for D, should_refuse, label in d_cases:
        r = compile_burst(q=0.5, amplitude_ut=100.0, D=D, duty=0.10)
        refused = r["verdict"] == "REFUSE"
        d_rows.append({"D": D, "expected_refuse": should_refuse,
                       "actual_refuse": refused, "failing_gate": r["failing_gate"],
                       "pass": refused == should_refuse, "label": label})
    assertions.append(A("D_cap_refuses_D_above_0.436737", 2,
                        sum(1 for r in d_rows if r["actual_refuse"]),
                        all(r["pass"] for r in d_rows)))

    # ---- the exposure cap + supervised mode -------------------------------
    cap_cases = [
        (150.0, "default", False, "150 uT default -> pass"),
        (200.0, "default", True, "200 uT default -> refuse (cap 190)"),
        (200.0, "supervised", False, "200 uT supervised -> pass (cap 250)"),
        (250.0, "supervised", False, "250 uT supervised -> pass (== cap)"),
        (260.0, "supervised", True, "260 uT supervised -> refuse"),
    ]
    cap_rows = []
    for amp, mode, should_refuse, label in cap_cases:
        r = compile_burst(q=0.5, amplitude_ut=amp, D=0.30, duty=0.10, mode=mode)
        refused = r["verdict"] == "REFUSE"
        cap_rows.append({"amplitude_ut": amp, "mode": mode,
                         "expected_refuse": should_refuse,
                         "actual_refuse": refused,
                         "failing_gate": r["failing_gate"],
                         "pass": refused == should_refuse, "label": label})
    assertions.append(A("exposure_cap_table_enforced", len(cap_cases),
                        sum(1 for r in cap_rows if r["pass"]),
                        all(r["pass"] for r in cap_rows)))

    # ---- the duty gate ----------------------------------------------------
    duty_cases = [(0.10, False, "10% -> pass"), (0.15, True, "15% -> refuse")]
    duty_rows = []
    for duty, should_refuse, label in duty_cases:
        r = compile_burst(q=0.5, amplitude_ut=100.0, D=0.30, duty=duty)
        refused = r["verdict"] == "REFUSE"
        duty_rows.append({"duty": duty, "expected_refuse": should_refuse,
                          "actual_refuse": refused,
                          "failing_gate": r["failing_gate"],
                          "pass": refused == should_refuse, "label": label})
    assertions.append(A("duty_gate_enforced", len(duty_rows),
                        sum(1 for r in duty_rows if r["pass"]),
                        all(r["pass"] for r in duty_rows)))

    # ---- the gate order is honoured ---------------------------------------
    # a burst failing several gates must report the FIRST failing gate
    r_multi = compile_burst(q=0.9, amplitude_ut=300.0, D=0.9, duty=0.5)
    assertions.append(A("gate_order_first_failure_named", "q_guard",
                        r_multi["failing_gate"],
                        r_multi["failing_gate"] == "q_guard",
                        "q-guard -> cap -> D-cap -> duty -> serve (04:152-161)"))

    # ---- cross-check the em-feild 250 uT verified design ------------------
    sf = super_field.ladder_design(250e-6, segments=8, length_m=0.1, i0=1.0)
    check = phi_coil.solenoid_field(sf["turns_per_m"], 1.0) * sf["ladder_sum"]
    assertions.append(A("super_field_250uT_design_verifies", 250e-6, check,
                        abs(check - 250e-6) / 250e-6 <= 0.01,
                        f"ladder_sum={sf['ladder_sum']:.13f}, "
                        f"B={check*1e6:.4f} uT"))
    assertions.append(A("190_over_250_is_76_percent", 76.0,
                        round(100.0 * EXPOSURE_CAP_DEFAULT_U_T
                              / EXPOSURE_CAP_SUPERVISED_U_T, 1),
                        abs(100.0 * EXPOSURE_CAP_DEFAULT_U_T
                            / EXPOSURE_CAP_SUPERVISED_U_T - 76.0) <= 0.05,
                        "the corrected arithmetic (PLAN.md:177); the 04-doc "
                        "value 72% is a declared error"))

    # ---- the amplitude ladder (I0*phi^-k) --------------------------------
    lad = phi_coil.phi_ladder_field(1.0, 1.0, segments=8)
    assertions.append(A("amplitude_ladder_sum_matches_em_feild", 2.5623058987490532,
                        lad["ladder_sum"],
                        abs(lad["ladder_sum"] - 2.5623058987490532) <= 1e-12))

    outputs = {
        "exposure_cap_uT": EXPOSURE_CAP,
        "q_cases": q_rows,
        "D_cases": d_rows,
        "cap_cases": cap_rows,
        "duty_cases": duty_rows,
        "gate_order_check": r_multi,
        "super_field_check": {"B_target": 250e-6, "B_check": check,
                              "ladder_sum": sf["ladder_sum"],
                              "segment_currents": sf["segment_currents"]},
        "amplitude_ladder": {"ladder_sum": lad["ladder_sum"]},
    }
    physics_findings = [
        "The compiler gate order is q-guard -> cap -> D-cap -> duty -> serve; "
        "the first failing gate is named, so a burst failing several gates is "
        "refused at the q-guard.",
        f"q_crit = phi^-1 = {Q_CRIT:.13f}; every burst with q >= q_crit is "
        "refused (Law 242).",
        f"D_cap = 1 - C_crit = {D_CAP:.6f}; every burst with D > D_cap is "
        "refused (3D-008).",
        f"The cap table (190/250 uT) matches the em-feild super_field design: "
        f"the 8-segment ladder reaches {check*1e6:.4f} uT with "
        f"ladder_sum={sf['ladder_sum']:.13f}.",
        "190/250 = 76 % (the corrected arithmetic; the 04-doc 72 % is a "
        "declared error).",
    ]
    return {
        "id": "s8",
        "title": "caps_guard (PT5/A5/A7/A8/A19)",
        "inputs": inputs,
        "outputs": outputs,
        "assertions": assertions,
        "physics_findings": physics_findings,
    }


if __name__ == "__main__":
    main()
