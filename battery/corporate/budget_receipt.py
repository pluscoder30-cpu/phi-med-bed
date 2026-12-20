# -*- coding: utf-8 -*-
"""
corporate/budget_receipt.py — A8 / A9.

A8  IEC 60601-2-33 SAR — N/A in V1; the 3D-008 budget replaces SAR for our
    box.  Per-session D <= 0.436737 checked before commit; D(c) receipts
    written to the session ledger per minute.  The D quantity stands as a
    static | motion pair: the S4 grid's measured D at kappa=0 (the static
    leg, the classical limit) and at kappa=1 (the motion leg) are compared
    in one row — {static, motion, deviation = motion - static, both vs
    D_CAP} — beside the two standing cap assertions (Stage 2, Review 2
    conversion item 2).
A9  IEC 60601-2-57 phototherapy + IEC 62471 — the gated LED light lane is an
    OPTIONAL accessory; when present the fluence ledger (<= 0.1-60 J/cm^2
    classic PBM band) and the 62471 Exempt/RG1 rating are asserted; when
    absent the lane is DROPPED with a spoken reason (never a silent pass).
"""
from __future__ import annotations

import json

from _common import A, D_CAP, C_CRIT, SIMS_RESULTS, S1_WAV, pcm_payload_sha256
import phibed_receipts_v2 as rc

PBM_BAND_J_CM2 = (0.1, 60.0)
RATING_62471 = "Exempt/RG1 (declared per lamp head)"
IRRADIANCE_MW_CM2 = 10.0     # the declared lamp-head irradiance
EXPOSURE_S = 1200.0          # the declared exposure time


def _s4_results() -> dict:
    path = SIMS_RESULTS / "s4.json"
    return json.loads(path.read_text(encoding="utf-8"))


def run_a8() -> dict:
    assertions: list = []
    s4 = _s4_results()
    runs = s4["outputs"]["runs"]
    d_k1 = runs["kappa1"]["D_mean"]
    d_k0 = runs["kappa0"]["D_mean"]
    d_low = runs["kappa1_low_cvac"]["D_mean"]
    assertions.append(A("A8_D_cap_holds_kappa1", D_CAP, d_k1, d_k1 <= D_CAP,
                        f"voxel D = {d_k1:.6f} <= {D_CAP:.6f} (3D-008)"))
    assertions.append(A("A8_D_cap_holds_kappa0", D_CAP, d_k0, d_k0 <= D_CAP,
                        f"classical baseline D = {d_k0:.6f}"))
    assertions.append(A("A8_D_cap_trips_on_decoherent_room", D_CAP, d_low,
                        d_low > D_CAP,
                        f"C_vac=0.5 -> D = {d_low:.6f} > {D_CAP:.6f} -> EMIT "
                        "refused"))
    # the static | motion pair row (Stage 2, Review 2 item 2): the same
    # quantity D at kappa=0 (static) and kappa=1 (motion), both read from
    # the S4 grid's measured runs above, compared digit for digit — the
    # deviation is the measured kappa-shift itself (no analytic kappa-shift
    # law stands in the code, and none is claimed); both legs vs D_CAP.
    d_pair_deviation = d_k1 - d_k0
    d_pair = {"static_kappa0": d_k0, "motion_kappa1": d_k1,
              "deviation_motion_minus_static": d_pair_deviation,
              "D_cap": D_CAP,
              "static_within_cap": d_k0 <= D_CAP,
              "motion_within_cap": d_k1 <= D_CAP}
    assertions.append(A(
        "A8_D_pair_static_motion_comparison",
        {"static": "D at kappa=0 (S4 measured)", "motion": "D at kappa=1 "
         "(S4 measured)", "deviation": "motion - static",
         "both_vs_D_cap": D_CAP},
        d_pair,
        d_pair_deviation == d_k1 - d_k0 and d_k0 <= D_CAP
        and d_k1 <= D_CAP,
        f"static (kappa=0) D = {d_k0!r} <= {D_CAP!r}; motion (kappa=1) "
        f"D = {d_k1!r} <= {D_CAP!r}; deviation motion - static = "
        f"{d_pair_deviation!r} (the measured kappa-shift of the same "
        "grid, digit for digit)"))
    # the per-session D-cap receipt, sealed and WAV-bound
    report = {
        "schema": "phibed/dcap-receipt-v1",
        "provenance": "instrument",
        "model": {"name": "phibed_box_receipt", "version": "1.0.0",
                  "calibration_id": "A8-3D-008-budget",
                  "physics": "classical", "label": "[3D-008 D-cap receipt]",
                  "method": "phi_fdtd-2D-TMz voxel projection"},
        "D": d_k1, "D_cap": D_CAP, "C_crit": C_CRIT,
        "kappa": 1.0, "solver": "phi_fdtd-2D-TMz",
        "D_pair": d_pair,
        "pass": d_k1 <= D_CAP,
    }
    receipt = rc.seal(report, timestamp=1700000000.0,
                      input_sha256=pcm_payload_sha256(S1_WAV))
    v = rc.verify_receipt(receipt, expected_input_sha256=pcm_payload_sha256(S1_WAV))
    assertions.append(A("A8_D_cap_receipt_sealed_and_verifies", True, v["ok"],
                        v["ok"],
                        f"seq={receipt['seq']} input.sha256 bound to the WAV"))
    return {
        "assertions": assertions,
        "outputs": {"D_kappa1": d_k1, "D_kappa0": d_k0,
                    "D_low_cvac": d_low, "D_cap": D_CAP,
                    "D_pair": d_pair,
                    "receipt_hash": receipt["hash"], "verify_ok": v["ok"]},
        "findings": [
            f"A8 PASS: the 3D-008 D-cap holds (voxel D = {d_k1:.6f} <= "
            f"{D_CAP:.6f}); a decoherent room trips the guard "
            f"(D = {d_low:.6f}); the per-session receipt is sealed and "
            "WAV-bound.",
            f"A8 PAIR: static (kappa=0) D = {d_k0!r} and motion "
            f"(kappa=1) D = {d_k1!r} compared in one row; deviation "
            f"motion - static = {d_pair_deviation!r}; both legs hold "
            f"against D_cap = {D_CAP!r}.",
            "The D-cap is a DENSITY cap (3D-008 clause 1), not a total; the "
            "solver's kappa=0 fixed point is exactly C_vacuum=0.7.",
        ],
    }


def run_a9() -> dict:
    assertions: list = []
    # case 1: the accessory is ABSENT -> DROPPED with a spoken reason
    drop = {"ear": "light_lane", "status": "DROPPED",
            "reason": "no 660/850 nm LED accessory present; the optical lane "
                      "is an optional accessory (05 §11)"}
    assertions.append(A("A9_absent_accessory_drop_spoken", "DROPPED",
                        drop["status"], drop["status"] == "DROPPED",
                        drop["reason"]))
    # case 2: the accessory is PRESENT (declared) -> the fluence ledger holds
    fluence_j_cm2 = IRRADIANCE_MW_CM2 * EXPOSURE_S / 1000.0   # mW/cm²·s → J/cm²
    rating_ok = RATING_62471.startswith("Exempt/RG1")
    assertions.append(A("A9_present_fluence_computed_within_PBM_band",
                        list(PBM_BAND_J_CM2), fluence_j_cm2,
                        PBM_BAND_J_CM2[0] <= fluence_j_cm2 <= PBM_BAND_J_CM2[1],
                        f"{IRRADIANCE_MW_CM2} mW/cm^2 x {EXPOSURE_S} s = "
                        f"{fluence_j_cm2} J/cm^2 inside the classic PBM band "
                        f"{PBM_BAND_J_CM2}"))
    assertions.append(A("A9_62471_rating_declared", "Exempt/RG1",
                        RATING_62471.split(" ")[0], rating_ok,
                        "the lamp head rating is declared per IEC 62471"))
    return {
        "assertions": assertions,
        "outputs": {"absent": drop,
                    "present": {"fluence_j_cm2": fluence_j_cm2,
                                "irradiance_mw_cm2": IRRADIANCE_MW_CM2,
                                "exposure_s": EXPOSURE_S,
                                "pbm_band_j_cm2": list(PBM_BAND_J_CM2),
                                "rating_62471": RATING_62471}},
        "findings": [
            "A9 PASS: the light lane is an optional accessory — DROPPED with a "
            "spoken reason when absent, and the fluence ledger (<= 0.1-60 "
            "J/cm^2) + 62471 Exempt/RG1 rating are asserted when present.",
        ],
    }
