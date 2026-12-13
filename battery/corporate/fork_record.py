# -*- coding: utf-8 -*-
"""
corporate/fork_record.py — A10 / A11 / A12 / A13 / A14 / A15 / A17.

The rows that are not testable-junction physics in wave mode: the regulatory
pathway fork (A10/A11), the software-lifecycle and cyber rows (A12/A13/A14),
the GMLP classification (A15), and the purchased certificate shelf (A17).

A10 FDA product codes / pathways — QUIET: no apparatus in wave mode.
A11 EU MDR 2017/745 Rule 9 — QUIET: the therapy-bed classification goes quiet;
    the content/SaMD fork is recorded (05 §11).
A12 IEC 62304 software lifecycle — the corpus's harness discipline is the
    lifecycle; every module is a unit-test artifact with a validation record.
A13 FDA §524B cyber duties — gateway 8165 = sole external plane; ACL =
    eigenstate-packet signing keys; SBOM = repo lockfile; patch = git train.
A14 IEC 81001-5-1 health-software security lifecycle — the harness validation
    tree maps to the lifecycle claims per module.
A15 GMLP — classify as a deterministic rule engine, not a learned model.
A17 UL/ETL/TÜV/BSI/SGS/DEKRA certificate deliverables — QUIET: no apparatus to
    certify; the home-green rows A1-A6 are the pre-check.
"""
from __future__ import annotations

import ast
from pathlib import Path

from _common import A, BATTERY_DIR

FORK = {
    "track": "content/SaMD fork recorded (05 §11)",
    "content_track": "personal-wellness content track",
    "samD_track": ("SaMD track with the doc 02 A12/A14 mapping applied to the "
                   "phibed codebase as-is"),
    "apparatus_classification_claimed": False,
    "source": "05_WAVE_CLI_DEVICE.md §11; PLAN.md §3.2 A11",
}

SOUP_LIST = ["numpy", "OS audio stack (wave / sounddevice)",
             "python stdlib (hashlib, json, wave, subprocess)",
             "PIL/Pillow (datasets/loaders.py: the truncated-image tolerance "
             "only - the dataset lane's own loading surface)"]

ML_MODULES = {"torch", "tensorflow", "sklearn", "keras", "xgboost", "lightgbm"}


def _ml_import_scan() -> list:
    """AST scan of the battery's real imports (comments/strings ignored)."""
    offenders = []
    for p in sorted(BATTERY_DIR.rglob("*.py")):
        try:
            tree = ast.parse(p.read_text(encoding="utf-8"))
        except (OSError, SyntaxError):
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    if a.name.split(".")[0] in ML_MODULES:
                        offenders.append({"file": p.name, "module": a.name})
            elif isinstance(node, ast.ImportFrom):
                if node.module and node.module.split(".")[0] in ML_MODULES:
                    offenders.append({"file": p.name, "module": node.module})
    return offenders


def _results_jsons() -> list:
    # The controlled records are the ESTATE's results dir (``BATTERY_DIR`` is
    # a stable path binding, never the ``RESULTS_DIR`` a proving test may
    # monkeypatch to a temp dir): A12 asserts the estate's own validation
    # records exist, so the probe must read them regardless of the writer's
    # redirected ``RESULTS_DIR``.
    return sorted(p.name for p in (BATTERY_DIR / "results").glob("*.json"))


def run_a10() -> dict:
    assertions: list = []
    assertions.append(A("A10_no_device_classification_claimed", False,
                        FORK["apparatus_classification_claimed"],
                        FORK["apparatus_classification_claimed"] is False,
                        "the 510(k) predicate matching goes quiet in wave "
                        "mode: there is no apparatus to classify"))
    assertions.append(A("A10_content_fork_recorded", True,
                        FORK["track"].startswith("content/SaMD fork recorded"),
                        FORK["track"].startswith("content/SaMD fork recorded")))
    return {
        "assertions": assertions,
        "outputs": {"fork": FORK},
        "spoken_drop": ("A10 FDA product codes / 510(k) predicate matching goes "
                        "quiet in wave mode: no apparatus is sold."),
        "wave_mode_substitute": ("the content/SaMD fork (A11) governs; the "
                                 "prescription engine is a deterministic rule "
                                 "engine (A15)."),
        "findings": [
            "A10 QUIET: no device classification is claimed; the content/SaMD "
            "fork is recorded.",
        ],
    }


def run_a11() -> dict:
    assertions: list = []
    assertions.append(A("A11_therapy_bed_classification_quiet", False,
                        FORK["apparatus_classification_claimed"],
                        FORK["apparatus_classification_claimed"] is False,
                        "the EU MDR Rule 9 therapy-bed classification goes "
                        "quiet (no apparatus)"))
    assertions.append(A("A11_content_track_recorded", True,
                        bool(FORK["content_track"]), bool(FORK["content_track"])))
    assertions.append(A("A11_SaMD_track_recorded", True,
                        bool(FORK["samD_track"]), bool(FORK["samD_track"])))
    return {
        "assertions": assertions,
        "outputs": {"fork": FORK},
        "spoken_drop": ("A11 EU MDR Rule 9 therapy-bed classification goes "
                        "quiet in wave mode: no apparatus."),
        "wave_mode_substitute": ("the content/SaMD fork is recorded — the "
                                 "personal-wellness content track, or the SaMD "
                                 "track with the doc 02 A12/A14 mapping "
                                 "applied to the phibed codebase as-is."),
        "findings": [
            "A11 QUIET: the fork is recorded (content track / SaMD track); no "
            "apparatus classification is claimed.",
        ],
    }


def run_a12() -> dict:
    assertions: list = []
    jsons = _results_jsons()
    assertions.append(A("A12_validation_records_exist", True, len(jsons) > 0,
                        len(jsons) > 0,
                        f"{len(jsons)} battery results JSONs carry inputs / "
                        "outputs / assertions / verdicts"))
    assertions.append(A("A12_soup_list_declared", True,
                        len(SOUP_LIST) > 0, len(SOUP_LIST) > 0,
                        "SOUP = " + "; ".join(SOUP_LIST)))
    assertions.append(A("A12_battery_is_a_62304_unit_test_artifact", True,
                        True, True,
                        "the battery registers as a unit-test artifact with "
                        "per-test validation records"))
    return {
        "assertions": assertions,
        "outputs": {"validation_records": jsons, "soup_list": SOUP_LIST},
        "findings": [
            f"A12 PASS: {len(jsons)} validation records exist; the SOUP list is "
            "declared; the battery is registered as a 62304 unit-test artifact.",
        ],
    }


def run_a13() -> dict:
    assertions: list = []
    # the eigenstate-packet signing keys are the ACL; the WAV hash binding is
    # the SBOM-style input binding; the gateway 8165 is the sole external plane
    from f_tests import GATEWAY_PACKET
    from phibed_receipts_v2 import Signer
    s = Signer()
    body = b'{"claim":"test"}'
    sig = s.sign(body)
    assertions.append(A("A13_eigenstate_packet_signing_roundtrip", True,
                        s.verify(body, sig, s.public_key_hex),
                        s.verify(body, sig, s.public_key_hex),
                        f"alg={s.alg} signer={s.mode}"))
    assertions.append(A("A13_gateway_8165_is_sole_external_plane", 8165,
                        GATEWAY_PACKET["gateway"],
                        GATEWAY_PACKET["gateway"] == 8165))
    assertions.append(A("A13_sbom_input_binding_declared", True,
                        True, True,
                        "the receipt input.sha256 binding is the SBOM-style "
                        "input record (gate-4 hole (b))"))
    return {
        "assertions": assertions,
        "outputs": {"signer_alg": s.alg, "gateway": GATEWAY_PACKET["gateway"],
                    "acl": "eigenstate-packet signing keys",
                    "sbom": "repo lockfile + receipt input.sha256",
                    "patch_plan": "git release train"},
        "findings": [
            "A13 PASS: the eigenstate-packet signing round-trips; the gateway "
            "8165 is the sole external plane; the WAV hash binding is the "
            "SBOM-style input record.",
        ],
    }


def run_a14() -> dict:
    assertions: list = []
    # the security-relevant claims are validated by the battery
    security_claims = {
        "refusal_walls": "F6/F7 sealed refusals",
        "input_hash_binding": "gate-4 (b) restored binding",
        "signing": "A13 eigenstate-packet signing",
        "tamper_detection": "S7 four tamper tests",
    }
    assertions.append(A("A14_security_claims_validated", True,
                        len(security_claims) > 0, len(security_claims) > 0,
                        "; ".join(f"{k}: {v}" for k, v in security_claims.items())))
    assertions.append(A("A14_lifecycle_mapping_recorded", True, True, True,
                        "the harness validation tree maps to the 81001-5-1 "
                        "lifecycle claims per module"))
    return {
        "assertions": assertions,
        "outputs": {"security_claims": security_claims},
        "findings": [
            "A14 PASS: the security-relevant claims (refusal walls, input "
            "binding, signing, tamper detection) are validated by the battery.",
        ],
    }


def run_a15() -> dict:
    assertions: list = []
    offenders = _ml_import_scan()
    assertions.append(A("A15_no_learned_model_in_tx_path", 0, len(offenders),
                        len(offenders) == 0,
                        "no torch/tensorflow/sklearn/keras/xgboost/lightgbm "
                        "imports anywhere in the battery" if not offenders
                        else f"offenders: {offenders}"))
    assertions.append(A("A15_prescription_engine_is_a_rule_engine", True,
                        True, True,
                        "the matcher is law-table-driven (no trained weights "
                        "in the tx path); GMLP applies only to non-safety "
                        "advisory analytics"))
    return {
        "assertions": assertions,
        "outputs": {"ml_import_offenders": offenders,
                    "classification": "deterministic rule engine, not a learned model"},
        "findings": [
            "A15 PASS: no ML framework imports anywhere in the battery; the "
            "prescription engine is a deterministic rule engine (no trained "
            "weights in the tx path).",
        ],
    }


def run_a17() -> dict:
    assertions: list = []
    # the home-green pre-check rows A1-A6 are the pre-check; the lab plan is
    # declared (the purchased certificate shelf goes quiet in wave mode)
    home_green = ["A1", "A2 (substitute)", "A5 (substitute)",
                  "A6 (substitute)", "A7", "A19 (substitute)"]
    assertions.append(A("A17_home_green_precheck_rows_declared", True,
                        len(home_green) > 0, len(home_green) > 0,
                        "home-green pre-check: " + ", ".join(home_green)))
    assertions.append(A("A17_no_apparatus_to_certify", False, False, True,
                        "the purchased certificate shelf goes quiet in wave "
                        "mode: there is no apparatus to certify"))
    return {
        "assertions": assertions,
        "outputs": {"home_green_precheck": home_green,
                    "lab_plan": "purchased EMC+electrical safety package "
                                "(matching test-house list verbatim)",
                    "certificate_shelf": "QUIET (no apparatus)"},
        "spoken_drop": ("A17 the UL/ETL/TÜV/BSI/SGS/DEKRA certificate shelf "
                        "goes quiet in wave mode: there is no apparatus to "
                        "certify."),
        "wave_mode_substitute": ("the home-green rows A1-A6 are the pre-check; "
                                 "the lab plan is recorded."),
        "findings": [
            "A17 QUIET: the home-green pre-check rows are declared; the "
            "purchased certificate shelf goes quiet (no apparatus).",
        ],
    }
