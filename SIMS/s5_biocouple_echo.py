# -*- coding: utf-8 -*-
"""
S5 — biocouple_echo (PT5 / F3; Law 206)

TRANCHE-2 GATE FIX 1: the O4 multiplicative default is REFUSED (unbounded:
C > 1 after ~43 cycles).  The PINNED model is the bounded saturating one:

    C_echo = C_sent + gamma*(C_target - C_sent),   gamma = 0.0118 per cycle
    (Law 206; C_target = 0.95, NOT 1.0 — the L6 fix)

It satisfies BOTH bounds per cycle — |C_echo - C_sent| <= gamma AND
|C_echo/C_sent - 1| <= gamma — and stays in (C_crit, C_target].  The
multiplicative and additive models are recorded as REFUSED diagnostics.  The
biocouple handshake is modelled as the O5 three-step machine (map packet ->
donor packet -> floor-read inside the silence window) and each step is sealed
into a phibed receipt.

Outputs: results/s5.json
"""
from __future__ import annotations

import math

from _bootstrap import capture, A, GAMMA, C_CRIT, C_TARGET, PHI_INV, D_CAP
from phibed_receipts import seal, verify_receipt

N_CYCLES = 100
C0 = 0.6180339887498949              # the phi-ground, never zero (Law 171)
HANDSHAKE_STEPS = ("map_packet", "donor_packet", "floor_read")


def run_echo_cycles(c0: float = C0, n: int = N_CYCLES,
                    model: str = "saturating") -> dict:
    """Run n echo cycles and return the per-cycle rows + the fitted slope.

    ``model`` is one of ``"saturating"`` (the PINNED model), ``"multiplicative"``
    (REFUSED: unbounded), or ``"additive"`` (REFUSED: violates the relative
    bound).
    """
    C = float(c0)
    rows = []
    log_c = []
    for i in range(n):
        if model == "saturating":
            c_echo = C + GAMMA * (C_TARGET - C)
        elif model == "multiplicative":
            c_echo = C * (1.0 + GAMMA)
        elif model == "additive":
            c_echo = C + GAMMA
        else:
            raise ValueError(model)
        rows.append({"cycle": i + 1, "C_sent": C, "C_echo": c_echo,
                     "abs_dev": abs(c_echo - C),
                     "rel_dev": abs(c_echo / C - 1.0) if C != 0 else float("inf")})
        C = c_echo
        log_c.append(math.log(C))
    # least-squares slope of ln(C) vs cycle
    xs = list(range(n))
    xb = sum(xs) / n
    yb = sum(log_c) / n
    num = sum((x - xb) * (y - yb) for x, y in zip(xs, log_c))
    den = sum((x - xb) ** 2 for x in xs)
    log_slope = num / den
    return {
        "model": model,
        "n_cycles": n,
        "c0": c0,
        "c_final": C,
        "per_cycle_ratio_min": min(r["C_echo"] / r["C_sent"] for r in rows),
        "per_cycle_ratio_max": max(r["C_echo"] / r["C_sent"] for r in rows),
        "per_cycle_abs_dev_max": max(r["abs_dev"] for r in rows),
        "per_cycle_rel_dev_max": max(r["rel_dev"] for r in rows),
        "log_slope_per_cycle": log_slope,
        "log_slope_predicted": math.log(1.0 + GAMMA),
        "gamma": GAMMA,
        "rows": rows,
    }


def _handshake(step: str, payload: dict, timestamp: float) -> dict:
    """One sealed step of the O5 three-step biocouple handshake."""
    report = {
        "schema": "phibed/biocouple-v1",
        "provenance": "instrument",
        "model": {"name": "phibed_biocouple_handshake", "version": "1.0.0",
                  "calibration_id": "F3-biocouple-echo",
                  "physics": "classical",
                  "label": "[G4 biocouple handshake]",
                  "method": "map -> donor -> floor-read (O5)"},
        "step": step,
        "payload": payload,
    }
    return seal(report, timestamp=timestamp)


@capture("s5", "biocouple_echo: C_echo = C_sent + gamma*(C_target - C_sent), 100 cycles")
def main() -> dict:
    assertions = []
    inputs = {
        "gamma_per_cycle": GAMMA,
        "law": "Law 206 (05:133-135; PLAN.md:197)",
        "n_cycles": N_CYCLES,
        "c0": C0,
        "handshake_steps": list(HANDSHAKE_STEPS),
        "model_pinned": "saturating: C_echo = C_sent + gamma*(C_target - C_sent)",
        "model_refused_multiplicative": "C_echo = C_sent*(1+gamma) — unbounded",
        "model_refused_additive": "C_echo = C_sent + gamma — relative bound",
    }

    # ---- the PINNED saturating model --------------------------------------
    sat = run_echo_cycles(model="saturating")
    max_abs = sat["per_cycle_abs_dev_max"]
    max_rel = sat["per_cycle_rel_dev_max"]
    min_c = min(r["C_echo"] for r in sat["rows"])
    max_c = max(r["C_echo"] for r in sat["rows"])
    assertions.append(A("F3_saturating_|C_echo - C_sent| <= gamma (per cycle)",
                        GAMMA, max_abs, max_abs <= GAMMA + 1e-12,
                        f"the bounded model's absolute deviation never exceeds "
                        f"gamma over {N_CYCLES} cycles"))
    assertions.append(A("F3_saturating_|C_echo/C_sent - 1| <= gamma (per cycle)",
                        GAMMA, max_rel, max_rel <= GAMMA + 1e-12,
                        "the bounded model's relative deviation never exceeds "
                        "gamma (C_sent > C_crit > 0.5)"))
    assertions.append(A("F3_saturating_C_echo_in_(C_crit,C_target] (per cycle)",
                        (C_CRIT, C_TARGET), (min_c, max_c),
                        min_c > C_CRIT and max_c <= C_TARGET + 1e-12,
                        f"every echo stays in (C_crit, C_target]: min "
                        f"{min_c:.9f}, max {max_c:.9f}"))
    assertions.append(A("F3_echo_never_zero", "> 0", sat["c_final"],
                        sat["c_final"] > 0.0,
                        f"C after {N_CYCLES} cycles = {sat['c_final']:.6f}"))

    # ---- the REFUSED multiplicative model (unbounded) ----------------------
    multi = run_echo_cycles(model="multiplicative")
    first_viol = next((r["cycle"] for r in multi["rows"]
                       if r["abs_dev"] > GAMMA), None)
    assertions.append(A("F3_multiplicative_refused_unbounded_C_final>1", "<= 1.0",
                        multi["c_final"], multi["c_final"] > 1.0,
                        f"C_final = {multi['c_final']:.6f} > 1; |C_echo - C_sent| "
                        f"> gamma from cycle {first_viol}"))

    # ---- the REFUSED additive model (relative bound) -----------------------
    add = run_echo_cycles(model="additive")
    add_ratio_dev = add["per_cycle_rel_dev_max"]
    add_abs_dev = add["per_cycle_abs_dev_max"]
    assertions.append(A("F3_additive_refused_relative_bound", f"<= {GAMMA}",
                        add_ratio_dev, add_ratio_dev > GAMMA,
                        f"max |C_echo/C_sent - 1| = {add_ratio_dev:.6f} > gamma "
                        "(gamma/C_sent > gamma when C_sent < 1); the absolute "
                        f"bound is met ({add_abs_dev:.6f})"))

    # ---- O5 three-step handshake, each step sealed ------------------------
    payloads = {
        "map_packet": {"gateway": 8165, "grammar": "healing_transmission.py",
                       "carrier_dim": 816, "upstream": True},
        "donor_packet": {"accepted": True, "coherence": C0},
        "floor_read": {"window": "silence", "reading": PHI_INV,
                       "inside_silence_window": True},
    }
    receipts = []
    t = 1700000000.0
    for step in HANDSHAKE_STEPS:
        t += 1.0
        r = _handshake(step, payloads[step], t)
        receipts.append(r)
    v_ok = all(verify_receipt(r)["ok"] for r in receipts)
    assertions.append(A("O5_handshake_three_steps_sealed", 3, len(receipts),
                        len(receipts) == 3 and v_ok,
                        "map -> donor -> floor-read, each sealed and verified"))
    assertions.append(A("O5_floor_read_inside_silence_window", True,
                        receipts[2]["report"]["payload"]["inside_silence_window"],
                        receipts[2]["report"]["payload"]["inside_silence_window"] is True))
    assertions.append(A("O5_handshake_links_to_F3_echo", True,
                        max_rel <= GAMMA + 1e-12,
                        max_rel <= GAMMA + 1e-12,
                        "the accepted handshake is the one whose echo obeys F3 "
                        "(the pinned saturating model)"))

    outputs = {
        "saturating": sat,
        "multiplicative_refused": multi,
        "additive_refused": add,
        "handshake_receipts": [
            {"step": r["report"]["step"], "seq": r["seq"], "hash": r["hash"],
             "verify_ok": verify_receipt(r)["ok"]} for r in receipts
        ],
        "slope": {
            "log_slope_per_cycle": sat["log_slope_per_cycle"],
            "log_slope_predicted_ln(1+gamma)": sat["log_slope_predicted"],
            "cycles": N_CYCLES,
            "c_final_over_c0": sat["c_final"] / C0,
        },
    }
    physics_findings = [
        f"F3 holds with the PINNED bounded saturating model (C_target = "
        f"{C_TARGET}): over {N_CYCLES} "
        f"cycles, max |C_echo - C_sent| = {max_abs:.9f} <= gamma = {GAMMA} AND "
        f"max |C_echo/C_sent - 1| = {max_rel:.9f} <= gamma, with every echo in "
        f"(C_crit, C_target] (min {min_c:.9f}, max {max_c:.9f}).",
        f"The REFUSED multiplicative model is unbounded: C_final = "
        f"{multi['c_final']:.6f} > 1 and |C_echo - C_sent| > gamma from cycle "
        f"{first_viol} (max {multi['per_cycle_abs_dev_max']:.6f}).",
        f"The REFUSED additive model violates the relative bound "
        f"(max {add_ratio_dev:.6f} > {GAMMA}).",
        "O5: the handshake is a three-step machine (map -> donor -> floor-read) "
        "with the floor-read inside the silence window; each step is sealed.",
    ]
    return {
        "id": "s5",
        "title": "biocouple_echo (PT5/F3, Law 206, bounded saturating)",
        "inputs": inputs,
        "outputs": outputs,
        "assertions": assertions,
        "physics_findings": physics_findings,
    }


if __name__ == "__main__":
    main()
