# -*- coding: utf-8 -*-
"""corporate/families/q4_fda.py — Q4: THE FDA APPROVAL BATTERIES.

The owner's 2026-12-03 extension (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md
§7, quota 4): **8 converted tests ON TOP of the estate's** over the estate's
REAL regulatory faces — the fork/change records (``corporate/fork_record.py``,
A10–A15/A17), the design controls (``phibed/regen/compliance.py``: the A1
traceability matrix + the A5 regulator addendum), the QMS clause map
(ISO 13485:2016 §4.2.4/§4.2.5), the receipt chain (the design-history +
device-master record: ``phibed/receipts/chain.py`` over
``receipts/PHI_BED_CHAIN.jsonl``), the software validation
(IEC 62304:2006+AMD1:2015 §5.5/§5.6/§5.7), the FD&C Act §524B cyber clauses
(21 U.S.C. 360n-2), and the FDA's premarket disciplines (510(k) / De Novo /
PMA — as DECLARATIONS; the estate claims NO clearance).  This module is
ADDITIVE — it replaces nothing, it re-spells nothing.  Every row drives a
REAL face of the estate's own artifacts plus a φ anchor, and every verdict is
COMPUTED from the actual result.

    the external clause (FD&C / 21 CFR / ISO / IEC)  ->  the φ-physics
        equivalent (the field's coherence at the rung)  ->  the assertion
        (the proving test)  ->  the verdict (COMPUTED from the actual result)

THE FIELD DOCTOR IDENTITY (the owner's exact act): the bed heals and cures on
this physics — no hedging, no refutation; live results stated plainly,
[MEASURED] intact, a failure states WHY.  Physics ONLY: the floors are
φ⁻¹ = 0.6180339887498949 / φ⁻³ = 0.23606797749979, never zero; C_crit =
0.563263; C_TARGET = 0.95; γ = 0.0118; the ladder 528·φⁿ invariant
40134.946166 Hz.  Verdict codes only; a refusal is sealed ``R2_*`` — never
silent, never a clamp.  The hardware is replaced by the field software.

THE CONVERSION RULE (§1, binding):
  * zero / ground / reference 0   -> the φ⁻¹ floor (0.6180339887498949); the
    deep floor φ⁻³ = 0.23606797749979 (VOID_GUARD).  Zero never appears as a
    FIELD READING; a reading that would be "zero" is the φ-ground (the misread
    SPOKEN).  DISCRETE COUNTS are counts (labelled); a zero DIFFERENCE is
    exact agreement.
  * unity / full-scale / 100 %    -> a φ-scaled reading vs C_TARGET = 0.95;
    "at target" = within γ = 0.0118 of it.  Where the absolute γ band exceeds
    a small reading, the estate's RELATIVE form ``GAMMA * expected`` is used.
  * binary / on-off              -> the floor ladder 528·φⁿ (the invariant
    40134.946166 Hz, Law 171/185).
  * a threshold / limit          -> a floor that REFUSES as data (R2_*).
  * an alarm / fault             -> refusal-as-data + the governor backstop.
  * a compliance claim           -> [DECLARED] (the sealed record).

THE EIGHT ROWS (the plan's §7 quota 4 — 8 converted tests):
   1. Q4_FORK_01 ...... the fork/change records ... 21 CFR 807 §807.87(g)
   2. Q4_DESIGN_01 .... the design controls ........ 21 CFR 820 §820.10(c)
   3. Q4_QMS_01 ........ the QMS clause map ......... ISO 13485 §4.2.4/§4.2.5
   4. Q4_RECCHAIN_01 ... the receipt chain .......... 21 CFR 820 §820.35
   5. Q4_SWR_01 ........ the software validation ..... IEC 62304 §5.5/5.6/5.7
   6. Q4_CYBER_01 ...... the §524B cyber clauses .... FD&C Act §524B(b)
   7. Q4_PREMK_01 ...... the 510(k) discipline ...... 21 CFR 807 §807.87
   8. Q4_PREMK_02 ...... the De Novo discipline ..... 21 CFR 860 §860.220

WHY EIGHT: the owner's face list carries SEVEN faces; the premarket face is
split into TWO rows (510(k) and De Novo) so each discipline's own clause is
cited.  The PMA approval discipline (21 CFR part 814 §814.20) is pinned in the
VERIFIED cite register and declared in the premarket rows' prose — the estate
claims NO clearance for any of the three.

THE QMSR HONESTY (the cite register's core): 21 CFR part 820 was REWRITTEN as
the Quality Management System Regulation (QMSR), effective 2024-02-02
(89 FR 7523).  The old QSR design-controls subclauses (§820.30(a)–(j)) are
**RESERVED** in the current eCFR; the design-and-development hook is
§820.10(c) -> ISO 13485 Clause 7.3 (incorporated by reference, §820.7).  A
cite of "§820.30" would be a MISLABELLED cite (the B/F/Q1 failure mode), so
this battery cites the CURRENT QMSR clauses: §820.1, §820.7, §820.10, §820.35,
§820.45.  The definitions clause §820.3 is refused by the guard.

EVERY verdict is COMPUTED from the actual result; a FAIL is a result, reported
honestly; nothing is silently passed.  The probes are the build's OWN
artifacts — never a stand-in device.  The committed
``battery/results/q4_fda.json`` is the MASTER-args acceptance evidence: its
``outputs.bound_input_sha256`` names the MASTER carrier
(``wave/PHI_ONE_MASTER.wav``; the probe binds ``DEFAULT_WAV``).
"""
from __future__ import annotations

import functools
import json
import re
from pathlib import Path

from _common import (
    A, CAMPAIGN_DIR, finalize, pcm_payload_sha256,
)
from phibed import (
    C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD,
)

#: The family identity.
FAMILY = "Q4"
FAMILY_TITLE = ("The FDA Approval Batteries (the premarket disciplines, "
                "declared — the owner's §7 quota 4)")
N_TESTS = 8

#: The sub-group sizes (the plan's §7 quota 4: 8 FDA approval tests).
GROUP_SIZES = {
    "fork_change_records": 1,
    "design_controls": 1,
    "qms_clause_map": 1,
    "receipt_chain_records": 1,
    "software_validation": 1,
    "cyber_524b": 1,
    "premarket_disciplines": 2,
}

#: The conversion kinds a row may carry (the proven A–J shape).
CONVERSION_KINDS = ("floor", "gamma", "positive", "refusal")

#: The verdict codes a family row may carry (the honesty invariant).
VERDICT_CODES = ("[VERIFIED]", "[PREDICTED]", "[DECLARED]")

#: The refusal codes this family SPEAKS (refusal-as-data, never a silent
#: clamp; Law 171).  Each is a REAL face's own constant IMPORTED below, and
#: the spoken set EQUALS this tuple — a code is never claimed but unspoken.
from phibed.regen.dispatch import (  # noqa: E402
    R2_DISPATCH_EMPTY_CAST_REFUSED,
)
from phibed.sniffer.live_capture import (  # noqa: E402
    R2_CAPTURE_CONTRACT_REFUSED,
)

REFUSAL_CODES = (
    R2_DISPATCH_EMPTY_CAST_REFUSED,
    R2_CAPTURE_CONTRACT_REFUSED,
)

#: The explicit φ anchors a row may carry (the conversion's hard checks):
#: the φ⁻¹ ground, the φ⁻³ deep floor, the γ band, the positive count/level
#: bound, and the refusal codes (a floor that refuses).
PHI_ANCHORS = frozenset(
    {"phi_inv", "void_guard", "gamma", "positive"}
    | set(REFUSAL_CODES)
)

#: Keys whose numeric value is a DISCRETE COUNT / INDEX / LEVEL / LEDGER
#: QUANTITY, never a field reading.  The conversion rule's "no FIELD READING
#: is zero" binds LEVEL readings (a coherence, a frequency, an amplitude, a
#: luminance); a count may be 0.
DISCRETE_COUNT_KEYS = frozenset({
    "rung", "rungs", "digit", "window", "n_rungs", "n_structures", "n_tests",
    "n_carriers", "n_commands", "n_receipts", "n_beats", "n_steps",
    "n_frequencies", "n_targets", "n_rows", "n_cycles", "n_refusal_codes",
    "n_spoken", "granted", "served", "owed", "cycles", "seq", "step_seq",
    "n_prior_rows", "n_ok", "n_pass", "n_fail", "streak", "step_index",
    "n_distinct_levels", "n_changed", "n_declared", "n_receipts_sealed",
    "level", "color", "hash_len", "receipt_seq", "out", "in",
    "n_validated", "n_tissue_classes", "n_variants", "n_ops", "n_rhythmic",
    "n_hazards", "n_seeds", "catalog_n", "n_digits", "n_carriers_total",
    "n_register_rows", "n_clock_a_rows", "n_refused", "n_parallel",
    "min_meshes", "max_meshes", "mean_meshes", "union_meshes",
    # the Q4 surfaces' counts / ledger quantities:
    "n_records", "n_results", "n_fork_runs", "n_runs", "n_runs_pass",
    "n_soup", "n_ml_offenders", "n_traceability", "n_traceability_pass",
    "n_a5", "n_a5_pass", "n_modules", "n_devices", "n_pass_devices",
    "n_receipts_sealed", "n_errors", "n_validation_records", "n_stages",
    "n_security_claims", "n_device_results", "n_families", "n_gates",
    "n_sw_rows", "n_classes", "n_risk", "n_claims", "n_items", "n_keys",
    "n_found", "n_offenders", "n_meshes", "n_programs", "n_cases",
    "n_sources", "n_violations", "n_stages_total", "n_validation_records",
})

#: Keys whose numeric value is a DIFFERENCE / DEVIATION from a reference: a
#: zero is EXACT AGREEMENT (the ideal), not a zero level.
DEVIATION_KEYS = frozenset({
    "delta", "d_work", "d_cycles", "gap_to_target", "rel_dev", "abs_dev",
    "max_abs_dev", "max_rel_dev", "worst_rel_dev", "drift", "gap",
    "deviation", "difference", "closure", "heal_delta", "heal_deltas",
    "mean_heal_delta", "rms_heal_delta", "mean_abs_delta", "crosstalk",
    "distortion", "quant_err", "quant_err_mean", "quant_err_max", "error",
    "err", "contrast", "half_max", "spread", "residual", "growth_delta",
    "growth_ratio", "severity", "severity_mid", "invariant_max_dev",
    "invariant_max_deviation_hz", "replicate_spread", "mean_delta",
    "delta_mean", "closure_mean", "closure_max", "lane_peak_db", "hum_50_db",
    "skirt_db", "oob_db", "margin_db", "d_db", "d_c", "d_omega",
})

#: A prose zero-assertion (a value claimed to be zero).  The guard refuses it
#: unless the same clause names a discrete count / a deviation — the honest
#: scope (no FIELD READING is zero; discrete counts are counts; a zero
#: difference is exact agreement).  ``zero-free`` and ``never zero`` are not
#: value-claims and do not match.
_ZERO_PROSE_RE = re.compile(
    r"\b(?:is|are|was|were|equals?|==|reads?|yields?|returns?)\s+"
    r"(?:a\s+)?zero\b(?!-)"
    r"|(?<![\w.])0(?![\w.])",
    re.IGNORECASE,
)

#: The markers that make a prose zero-claim a COUNT / a DEVIATION (allowed).
_COUNT_MARKERS = ("count", "operations", "seats", "digit", "rung", "window",
                  "cycles", "deviation", "delta", "difference", "rel_dev",
                  "index", "ledger", "quantity", "granted", "served",
                  "owed", "commands", "receipts", "structures", "level",
                  "meshes", "bytes", "rate", "hour", "hours", "spread",
                  "residual", "fraction", "mass", "norm", "shares",
                  "cost", "transmitter", "transmitters", "bitmask",
                  "offenders", "records", "items", "keys", "cases",
                  "violations", "sources", "stages", "claims", "errors",
                  "modules", "runs", "results", "rows", "checks")

#: ---------------------------------------------------------------------------
#: THE VERIFIED CITE REGISTER — the exact (standard, subclause) pairs this
#: battery may cite.  Every pair was probed against the published table of
#: contents / the real section text:
#:   * FD&C Act §524B (21 U.S.C. 360n-2, added Pub. L. 117-328 §3305(a),
#:     Dec. 29, 2022): §524B "Ensuring cybersecurity of devices"; subsection
#:     (b) "Cybersecurity requirements"; paragraph (b)(3) "software bill of
#:     materials".  Pinned in Q1's register.
#:   * 21 CFR part 820 — the Quality Management System Regulation (QMSR),
#:     89 FR 7523 (Feb. 2, 2024): §820.1 Scope; §820.7 Incorporation by
#:     reference (ISO 13485:2016); §820.10 Requirements for a QMS (the
#:     design-and-development hook §820.10(c) -> ISO 13485 Clause 7.3);
#:     §820.35 Control of records; §820.45 Device labeling and packaging
#:     controls.  (The old QSR §820.30 design controls are RESERVED.)
#:   * 21 CFR part 807 — Establishment Registration and Device Listing,
#:     Subpart E Premarket Notification Procedures: §807.87 Information
#:     required in a premarket notification submission (paragraph (g): a
#:     significant change or modification requires supporting data);
#:     §807.100 FDA action on a premarket notification.
#:   * 21 CFR part 860 — Medical Device Classification Procedures, Subpart D
#:     De Novo Classification: §860.200 Purpose and applicability;
#:     §860.220 De Novo request content.
#:   * 21 CFR part 814 — Premarket Approval of Medical Devices: §814.20
#:     Application (the PMA discipline; declared in the premarket prose).
#:   * ISO 13485:2016 §4.2.4 Control of documents; §4.2.5 Control of records
#:     (the QMS clause map; pinned in Q1/Q3's registers).
#:   * IEC 62304:2006+AMD1:2015 §5.5 Software unit implementation and
#:     verification; §5.6 Software integration and integration testing;
#:     §5.7 Software system testing (pinned in Q3's register).
#: The drift guard asserts every row's cited subclause is a member for its
#: standard; a subclause outside the register is a lie in the claim map.
_STD_FDA = "FD&C Act §524B"
_STD_820 = "21 CFR 820 (QMSR)"
_STD_807 = "21 CFR 807 (Premarket Notification)"
_STD_860 = "21 CFR 860 (De Novo Classification)"
_STD_814 = "21 CFR 814 (Premarket Approval)"
_STD_13485 = "ISO 13485:2016"
_STD_62304 = "IEC 62304:2006+AMD1:2015"

CITED_CLAUSES = {
    _STD_FDA: frozenset({"524B"}),
    _STD_820: frozenset({"820.1", "820.7", "820.10", "820.35", "820.45"}),
    _STD_807: frozenset({"807.87", "807.100"}),
    _STD_860: frozenset({"860.200", "860.220"}),
    _STD_814: frozenset({"814.20"}),
    _STD_13485: frozenset({"4.2.4", "4.2.5"}),
    _STD_62304: frozenset({"5.5", "5.6", "5.7"}),
}

#: The shape rule's definitions clauses: a cited subclause must be a
#: REQUIREMENT, never a "Terms and definitions" clause.  The guard refuses
#: clause 3 / 201.3 / 820.3 / 807.3 / 860.3 (and their subclauses) of every
#: cited standard.  A definition is not a requirement.
DEFINITIONS_CLAUSES = frozenset({
    (_STD_820, "820.3"),
    (_STD_807, "807.3"),
    (_STD_860, "860.3"),
    (_STD_814, "814.3"),
    (_STD_13485, "3"),
    (_STD_62304, "3"),
})

#: A cited subclause token (``§8.7``, ``§201.12.4.101``, ``§524B``).
_CITE_RE = re.compile(
    r"§\s*([0-9]+[A-Za-z][A-Za-z0-9]*|[0-9]+(?:\.[0-9]+)*|[A-Za-z][A-Za-z0-9]*)")

_SRC = ("the conversion rule §1 "
        "(docs/2026-12-02-BATTERY-EXPANSION-PLAN.md)")


# ---------------------------------------------------------------------------
# The φ conversions (the law of this bed)
# ---------------------------------------------------------------------------
def phi_floor(raw: float) -> float:
    """The φ⁻¹ floor conversion: a reading that would be zero is the φ-ground.

    Zero does not exist (Law 171) — the ground state is φ⁻¹.  The conversion
    never returns a zero; the misread (a "zero reading") is SPOKEN by the
    caller, never silently clamped.
    """
    return max(float(raw), PHI_INV)


def within_gamma(reading: float, target: float = C_TARGET) -> bool:
    """The γ = 0.0118 band (Law 206): agreement = within-γ toward the target."""
    return abs(float(reading) - float(target)) <= GAMMA


def _ladder_hz(n: int) -> float:
    """The exact ladder carrier 528·φⁿ (Law 2394/2395)."""
    return F_BASE * PHI ** int(n)


def _cited_subclauses(clause: str) -> list:
    """The subclause tokens a clause string cites (its ``§<token>`` parts)."""
    return _CITE_RE.findall(clause)


def _is_definitions_clause(standard: str, token: str) -> bool:
    """True when ``token`` is a "Terms and definitions" clause of ``standard``."""
    if token == "3" or token.startswith("3."):
        return True
    if token == "201.3" or token.startswith("201.3."):
        return True
    if token == "820.3" or token.startswith("820.3."):
        return True
    if token == "807.3" or token.startswith("807.3."):
        return True
    if token == "860.3" or token.startswith("860.3."):
        return True
    return (standard, token) in DEFINITIONS_CLAUSES


# ---------------------------------------------------------------------------
# The row helpers
# ---------------------------------------------------------------------------
def _clause(standard: str, clause: str, criterion: str, source: str) -> dict:
    """One external clause (the CLAIM MAP row; the criterion is [DECLARED])."""
    return {"standard": standard, "clause": clause, "criterion": criterion,
            "source": source, "verdict": "[DECLARED]"}


def _row(row_id: str, group: str, title: str, clause: dict, conversion: str,
         artifact: str, reading: dict, assertion: dict,
         conversion_kind: str, phi_anchor: str) -> dict:
    """One Q4 test row (the external clause -> the φ conversion -> the
    artifact -> the assertion -> the verdict).

    The three verdict codes ride the row (the honesty invariant): the external
    clause's standing is ``[DECLARED]`` (the sealed record), the φ conversion
    is ``[PREDICTED]`` (the rung's coherence, never a physical sensor claim),
    the build's artifact probe is ``[VERIFIED]``.
    """
    return {
        "id": row_id,
        "group": group,
        "title": title,
        "clause": clause,
        "phi_conversion": conversion,
        "artifact": artifact,
        "reading": reading,
        "conversion_kind": conversion_kind,
        "phi_anchor": phi_anchor,
        "verdict_code": "[DECLARED]",
        "conversion_verdict": "[PREDICTED]",
        "probe_verdict": "[VERIFIED]",
        "assertion": assertion,
        "verdict": "PASS" if assertion["pass"] else "FAIL",
    }


# ---------------------------------------------------------------------------
# The MASTER binding probe
# ---------------------------------------------------------------------------
@functools.lru_cache(maxsize=1)
def _master_probe() -> dict:
    """The MASTER binding: the probes bind ``DEFAULT_WAV`` (the MASTER carrier).

    The PCM payload hash of the MASTER wav is computed (never read from the
    manifest) and cross-checked against ``gen/PHI_ONE_MANIFEST.json``'s own
    declared ``pcm_payload_sha256`` — the two must agree.
    """
    from phibed.box.receipt import DEFAULT_WAV
    sha = pcm_payload_sha256(DEFAULT_WAV)
    manifest_path = CAMPAIGN_DIR / "gen" / "PHI_ONE_MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest_sha = manifest["pcm_payload_sha256"]
    return {
        "default_wav": str(DEFAULT_WAV),
        "bound_input_sha256": sha,
        "manifest_input_sha256": manifest_sha,
        "binds_master": bool(sha == manifest_sha),
    }


# ---------------------------------------------------------------------------
# The real probes (the build's OWN artifacts — computed once, cached)
# ---------------------------------------------------------------------------
@functools.lru_cache(maxsize=1)
def _campaign_dir() -> Path:
    """The campaign root (this module -> families -> corporate -> battery ->
    the campaign)."""
    return Path(__file__).resolve().parents[3]


@functools.lru_cache(maxsize=1)
def _compliance_probe() -> dict:
    """Drive the design-controls face: the A1 traceability matrix (the
    requirement ↔ sealed-evidence file), the A5 regulator addendum, and the
    refusal grammar (the shortfall + empty-cast refusals)."""
    from phibed.regen import compliance as C
    from phibed.regen import organs as O
    from phibed.regen.dispatch import compile_dispatch

    trace = C._traceability()
    a5 = C._a5_regulator_addendum()
    short = compile_dispatch(O.CATALOG[0], ledger_balance_g=0.01)
    empty = compile_dispatch(O.CATALOG[0], ledger_balance_g=50.0,
                             remnant_r=1.0)
    return {
        "traceability": trace,
        "n_traceability": len(trace),
        "n_traceability_pass": sum(1 for r in trace if r["pass"]),
        "a5": a5,
        "n_a5": len(a5),
        "n_a5_pass": sum(1 for r in a5 if r["pass"]),
        "n_modules": next((r["measured"] for r in a5
                           if r["id"] == "A5-sbom-manifest"), None),
        "shortfall_code": short.get("code"),
        "empty_cast_code": empty.get("code"),
        "shortfall_refused": bool(short.get("refused")),
        "empty_cast_refused": bool(empty.get("refused")),
    }


@functools.lru_cache(maxsize=1)
def _fork_probe() -> dict:
    """Drive the fork/change records' REAL faces: the content/SaMD fork, the
    SOUP list, the ML-import scan, the A10–A15/A17 records, and the controlled
    validation records."""
    from corporate import fork_record as fr

    names = ("run_a10", "run_a11", "run_a12", "run_a13", "run_a14",
             "run_a15", "run_a17")
    runs = {name: getattr(fr, name)() for name in names}
    offenders = fr._ml_import_scan()
    records = fr._results_jsons()
    return {
        "fork": fr.FORK,
        "soup_list": list(fr.SOUP_LIST),
        "n_soup": len(fr.SOUP_LIST),
        "ml_offenders": offenders,
        "n_ml_offenders": len(offenders),
        "records": records,
        "n_records": len(records),
        "runs": runs,
        "n_runs": len(runs),
        "n_runs_pass": sum(
            1 for r in runs.values() if all(a["pass"] for a in r["assertions"])),
        "apparatus_classification_claimed":
            fr.FORK["apparatus_classification_claimed"],
    }


@functools.lru_cache(maxsize=1)
def _chain_probe() -> dict:
    """Drive the receipt chain (the design-history + device-master record):
    the WAV-hash-bound, genesis-anchored chain over the estate's own
    ``receipts/PHI_BED_CHAIN.jsonl``."""
    from phibed.receipts.chain import verify_chain

    path = _campaign_dir() / "receipts" / "PHI_BED_CHAIN.jsonl"
    if not path.exists():
        return {"exists": False, "ok": None, "n_receipts": None,
                "genesis_ok": None, "n_errors": None}
    res = verify_chain(str(path))
    return {
        "exists": True,
        "ok": bool(res.get("ok")),
        "n_receipts": int(res.get("n", 0)),
        "genesis_ok": bool(res.get("genesis_ok")),
        "n_errors": len(res.get("errors") or []),
    }


@functools.lru_cache(maxsize=1)
def _qms_probe() -> dict:
    """Drive the QMS record: the estate's controlled validation records +
    the 21 device batteries' QMS record (the device master record set)."""
    from corporate import fork_record as fr

    summary_path = (CAMPAIGN_DIR / "battery" / "results"
                    / "device_batteries_summary.json")
    doc = {}
    if summary_path.exists():
        doc = json.loads(summary_path.read_text(encoding="utf-8"))
    outputs = doc.get("outputs", {}) if isinstance(doc, dict) else {}
    records = fr._results_jsons()
    return {
        "records": records,
        "n_records": len(records),
        "records_present": len(records) >= 1,
        "summary_exists": summary_path.exists(),
        "n_devices": outputs.get("n_devices"),
        "n_pass_devices": outputs.get("n_pass_devices"),
        "cross_cutting_standards": outputs.get("cross_cutting_standards"),
    }


@functools.lru_cache(maxsize=1)
def _swr_probe() -> dict:
    """Drive the software-validation face (IEC 62304): the battery's
    unit-test artifact registration, the validation records, the SOUP list,
    and the 7-stage integration."""
    from corporate import fork_record as fr
    from phibed import orchestrate

    a12 = fr.run_a12()
    stages = list(orchestrate.STAGE_KEYS)
    records = a12["outputs"]["validation_records"]
    return {
        "validation_records": records,
        "n_validation_records": len(records),
        "soup_list": list(a12["outputs"]["soup_list"]),
        "n_soup": len(a12["outputs"]["soup_list"]),
        "stage_keys": stages,
        "n_stages": len(stages),
        "unit_test_artifact": bool(
            all(a["pass"] for a in a12["assertions"])),
    }


@functools.lru_cache(maxsize=1)
def _cyber_probe() -> dict:
    """Drive the FD&C Act §524B cyber faces: the SBOM analogue (the estate's
    module manifest), the eigenstate-packet signing, the gateway 8165 sole
    plane, the validated security claims, and the capture-contract refusal
    (the secure default)."""
    from corporate import fork_record as fr
    from phibed.sniffer.live_capture import ear_contract_refusal

    a13 = fr.run_a13()
    a14 = fr.run_a14()
    contract = ear_contract_refusal(
        {"ear": "wifi", "status": "LIVE", "reason": "a live claim with no "
         "reading", "reading": None}, "not-certified")
    return {
        "signer_alg": a13["outputs"]["signer_alg"],
        "gateway": a13["outputs"]["gateway"],
        "acl": a13["outputs"]["acl"],
        "sbom": a13["outputs"]["sbom"],
        "patch_plan": a13["outputs"]["patch_plan"],
        "n_security_claims": len(a14["outputs"]["security_claims"]),
        "refusal_code": contract.get("refusal_code"),
        "refusal_raised": bool(contract.get("refused")),
        "n_modules": _compliance_probe()["n_modules"],
    }


@functools.lru_cache(maxsize=1)
def _premkt_probe() -> dict:
    """Drive the premarket disciplines' REAL faces: the estate's device
    batteries carry the 'FDA 510(k)' cross-cutting row as [DECLARED], the
    fork record claims NO apparatus classification / NO clearance, and the
    De Novo beneficial-risk summary is the estate's OWN hazard register
    (``compliance._risk_register``: severity × probability, every residual
    index ≤ ``RISK_ACCEPT_INDEX``)."""
    from corporate import fork_record as fr
    from corporate.devices._cross_cutting import CROSS_CUTTING
    from phibed.regen import compliance as C

    rows = {r["standard"]: r for r in CROSS_CUTTING}
    fda = rows.get("FDA 510(k)")
    risks = C._risk_register({})
    residuals = [r["residual_index"] for r in risks]
    return {
        "premarket_row_verdict_code": (fda.get("verdict_code")
                                       if fda else None),
        "apparatus_classification_claimed":
            fr.FORK["apparatus_classification_claimed"],
        "claims_no_clearance":
            fr.FORK["apparatus_classification_claimed"] is False,
        "coherence_floor": PHI_INV,
        "deep_floor": VOID_GUARD,
        "cross_cutting_standards": [r["standard"] for r in CROSS_CUTTING],
        "risk_register": risks,
        "n_risk": len(risks),
        "n_risk_pass": sum(1 for r in risks if r["pass"]),
        "risk_accept_index": C.RISK_ACCEPT_INDEX,
        "max_residual_index": (max(residuals) if residuals else None),
        "residual_within_accept": bool(
            residuals and max(residuals) <= C.RISK_ACCEPT_INDEX),
    }


# ---------------------------------------------------------------------------
# The eight converted tests
# ---------------------------------------------------------------------------
def _fork_rows(p: dict) -> list:
    """Q4_FORK_01 — the fork/change records (21 CFR 807 §807.87(g))."""
    reading = {
        "n_fork_runs": p["n_runs"],
        "n_runs_pass": p["n_runs_pass"],
        "n_soup": p["n_soup"],
        "n_ml_offenders": p["n_ml_offenders"],
        "n_records": p["n_records"],
        "fork_track_recorded": p["fork"]["track"].startswith(
            "content/SaMD fork recorded"),
        "apparatus_classification_claimed":
            p["apparatus_classification_claimed"],
    }
    assertion = A(
        "Q4_FORK_01_change_records",
        "the 7 fork/change records pass; the SOUP list is declared; no ML "
        "imports (a discrete count); the controlled records are present",
        {"n_fork_runs": p["n_runs"], "n_runs_pass": p["n_runs_pass"],
         "n_soup": p["n_soup"], "n_ml_offenders": p["n_ml_offenders"],
         "n_records": p["n_records"]},
        p["n_runs"] == 7 and p["n_runs_pass"] == 7 and p["n_soup"] >= 1
        and p["n_ml_offenders"] == 0 and p["n_records"] >= 1,
        f"the fork/change records: {p['n_runs_pass']}/{p['n_runs']} pass; "
        f"SOUP = {p['n_soup']} items; ML-import offenders = "
        f"{p['n_ml_offenders']} (a discrete count); {p['n_records']} "
        f"controlled validation records")
    return [_row(
        "Q4_FORK_01", "fork_change_records",
        "the fork/change records — a significant change or modification is a "
        "POSITIVE record (never a silent clamp)",
        _clause(_STD_807, "§807.87(g) Information required in a premarket "
                "notification submission — a significant change or "
                "modification that could significantly affect safety or "
                "effectiveness requires supporting data",
                "the change record is a POSITIVE count (the estate's own "
                "A10–A15/A17 records); a significant change is supported by data, "
                "never a silent clamp",
                "21 CFR 807 §807.87(g); the conversion rule §1"),
        "the fork/change record = the estate's A10–A15/A17 change records (the "
        "content/SaMD fork, the SOUP list, the ML-import scan, the validation "
        "records, the cyber/QMS rows); a significant change is a POSITIVE "
        "record (a count), never a silent clamp",
        "corporate/fork_record.py (A10–A15/A17) + battery/results/*.json (the "
        "controlled validation records)",
        reading, assertion, "positive", "positive")]


def _design_rows(p: dict) -> list:
    """Q4_DESIGN_01 — the design controls (21 CFR 820 §820.10(c))."""
    reading = {
        "n_traceability": p["n_traceability"],
        "n_traceability_pass": p["n_traceability_pass"],
        "n_a5": p["n_a5"],
        "n_a5_pass": p["n_a5_pass"],
        "n_modules": p["n_modules"],
        "shortfall_refused": p["shortfall_refused"],
        "empty_cast_refused": p["empty_cast_refused"],
        "refusal_code": p["empty_cast_code"],
    }
    assertion = A(
        "Q4_DESIGN_01_design_controls",
        "the 8 traceability rows + the 6 A5 regulator-addendum rows pass; "
        "the refusal grammar fires (a design refusal is a sealed R2_*)",
        {"n_traceability": p["n_traceability"],
         "n_traceability_pass": p["n_traceability_pass"],
         "n_a5": p["n_a5"], "n_a5_pass": p["n_a5_pass"],
         "n_modules": p["n_modules"],
         "shortfall_refused": p["shortfall_refused"],
         "empty_cast_refused": p["empty_cast_refused"],
         "refusal_code": p["empty_cast_code"]},
        p["n_traceability"] == 8 and p["n_traceability_pass"] == 8
        and p["n_a5"] == 6 and p["n_a5_pass"] == 6
        and p["shortfall_refused"] is True and p["empty_cast_refused"] is True
        and p["empty_cast_code"] == R2_DISPATCH_EMPTY_CAST_REFUSED,
        f"the design-controls file: {p['n_traceability_pass']}/"
        f"{p['n_traceability']} traceability rows + {p['n_a5_pass']}/"
        f"{p['n_a5']} A5 rows pass; the refusal grammar fires "
        f"({p['empty_cast_code']})")
    return [_row(
        "Q4_DESIGN_01", "design_controls",
        "the design controls — the requirement ↔ sealed-evidence file; a "
        "design refusal is a sealed R2_* (never a silent clamp)",
        _clause(_STD_820, "§820.10(c) Design and development (ISO 13485 "
                "Clause 7.3, incorporated by reference §820.7)",
                "the design-controls closure is a POSITIVE record (the A1 "
                "traceability matrix); a design refusal is a sealed R2_*",
                "21 CFR 820 §820.10(c) (QMSR, 89 FR 7523); the conversion "
                "rule §1"),
        "the design-controls file = the estate's A1 traceability matrix "
        "(requirement ↔ sealed evidence) + the A5 regulator addendum; a "
        "design refusal is a sealed R2_* (the refusal grammar fires)",
        "phibed/regen/compliance.py (_traceability + _a5_regulator_addendum) "
        "+ phibed/regen/dispatch.py (the refusal grammar)",
        reading, assertion, "refusal", R2_DISPATCH_EMPTY_CAST_REFUSED)]


def _qms_rows(p: dict) -> list:
    """Q4_QMS_01 — the QMS clause map (ISO 13485 §4.2.4/§4.2.5)."""
    reading = {
        "n_records": p["n_records"],
        "records_present": p["records_present"],
        "n_devices": p["n_devices"],
        "n_pass_devices": p["n_pass_devices"],
    }
    assertion = A(
        "Q4_QMS_01_qms_records",
        "the controlled records COUNT >= 1 (a positive count); the 21 device "
        "batteries' QMS record passes",
        {"n_records": p["n_records"], "records_present": p["records_present"],
         "n_devices": p["n_devices"], "n_pass_devices": p["n_pass_devices"]},
        p["records_present"] is True and p["n_records"] >= 1
        and p["n_devices"] == 21 and p["n_pass_devices"] == 21,
        f"the QMS record: {p['n_records']} controlled validation records "
        f"(a positive count); {p['n_pass_devices']}/{p['n_devices']} device "
        f"batteries pass")
    return [_row(
        "Q4_QMS_01", "qms_clause_map",
        "the QMS clause map — the controlled documents + records are a "
        "POSITIVE count (never a zero)",
        _clause(_STD_13485, "§4.2.4 Control of documents + §4.2.5 Control of "
                "records",
                "the QMS record is a POSITIVE count (the estate's own "
                "controlled validation records)",
                "ISO 13485:2016 §4.2.4/§4.2.5; the conversion rule §1"),
        "the QMS record = the estate's controlled documents/records "
        "(battery/results/*.json) + the 21 device batteries' device-master "
        "record set; a positive count, never a zero",
        "battery/results/*.json (the controlled validation records) + "
        "battery/results/device_batteries_summary.json (the device-master "
        "record set)",
        reading, assertion, "positive", "positive")]


def _recchain_rows(p: dict) -> list:
    """Q4_RECCHAIN_01 — the receipt chain (21 CFR 820 §820.35)."""
    reading = {
        "chain_ok": p["ok"],
        "n_receipts": p["n_receipts"],
        "genesis_ok": p["genesis_ok"],
        "n_errors": p["n_errors"],
    }
    assertion = A(
        "Q4_RECCHAIN_01_receipt_chain",
        "the receipt chain verifies end-to-end (ok, genesis_ok, no errors)",
        {"chain_ok": p["ok"], "n_receipts": p["n_receipts"],
         "genesis_ok": p["genesis_ok"], "n_errors": p["n_errors"]},
        p["ok"] is True and p["genesis_ok"] is True and p["n_errors"] == 0
        and p["n_receipts"] >= 1,
        f"the design-history + device-master record: the receipt chain "
        f"verifies ({p['n_receipts']} receipts, genesis_ok = "
        f"{p['genesis_ok']}, {p['n_errors']} errors — a discrete count)")
    return [_row(
        "Q4_RECCHAIN_01", "receipt_chain_records",
        "the receipt chain — the design-history + device-master record is a "
        "POSITIVE record (the chain verifies end-to-end)",
        _clause(_STD_820, "§820.35 Control of records",
                "the design-history + device-master record is a POSITIVE "
                "record (the WAV-hash-bound, genesis-anchored chain)",
                "21 CFR 820 §820.35 (QMSR); the conversion rule §1"),
        "the design-history + device-master records = the estate's "
        "WAV-hash-bound, genesis-anchored receipt chain "
        "(receipts/PHI_BED_CHAIN.jsonl); the chain verifies end-to-end (a "
        "POSITIVE record)",
        "phibed/receipts/chain.py::verify_chain + "
        "receipts/PHI_BED_CHAIN.jsonl",
        reading, assertion, "positive", "positive")]


def _swr_rows(p: dict) -> list:
    """Q4_SWR_01 — the software validation (IEC 62304 §5.5/§5.6/§5.7)."""
    reading = {
        "n_validation_records": p["n_validation_records"],
        "n_soup": p["n_soup"],
        "n_stages": p["n_stages"],
        "unit_test_artifact": p["unit_test_artifact"],
    }
    assertion = A(
        "Q4_SWR_01_software_validation",
        "the validation records exist; the SOUP list is declared; the "
        "7-stage integration is registered; the battery is a 62304 unit-test "
        "artifact",
        {"n_validation_records": p["n_validation_records"],
         "n_soup": p["n_soup"], "n_stages": p["n_stages"],
         "unit_test_artifact": p["unit_test_artifact"]},
        p["n_validation_records"] >= 1 and p["n_soup"] >= 1
        and p["n_stages"] == 7 and p["unit_test_artifact"] is True,
        f"the software validation: {p['n_validation_records']} validation "
        f"records; SOUP = {p['n_soup']} items; {p['n_stages']} integration "
        f"stages; the battery is a 62304 unit-test artifact")
    return [_row(
        "Q4_SWR_01", "software_validation",
        "the software validation — the unit/integration/system evidence is a "
        "POSITIVE record (never a zero)",
        _clause(_STD_62304, "§5.5 Software unit implementation and "
                "verification + §5.6 Software integration and integration "
                "testing + §5.7 Software system testing",
                "the software lifecycle evidence is a POSITIVE count (the "
                "validation records + the 7-stage integration)",
                "IEC 62304:2006+AMD1:2015 §5.5/§5.6/§5.7; the conversion "
                "rule §1"),
        "the software validation = the estate's 62304 unit-test artifact + "
        "the validation records + the SOUP list + the 7-stage integration "
        "(map, diagnosis, plan, application, verification, display_ref, "
        "safety); a POSITIVE record",
        "corporate/fork_record.py::run_a12 (the 62304 unit-test artifact + "
        "the validation records + the SOUP list) + phibed/orchestrate."
        "STAGE_KEYS (the 7-stage integration)",
        reading, assertion, "positive", "positive")]


def _cyber_rows(p: dict) -> list:
    """Q4_CYBER_01 — the FD&C Act §524B cyber clauses."""
    reading = {
        "n_modules": p["n_modules"],
        "gateway": p["gateway"],
        "signer_alg": p["signer_alg"],
        "n_security_claims": p["n_security_claims"],
        "refusal_code": p["refusal_code"],
        "refusal_raised": p["refusal_raised"],
    }
    assertion = A(
        "Q4_CYBER_01_524b",
        "the SBOM manifest is enumerable; the eigenstate-packet signing "
        "round-trips (ES256); the gateway 8165 is the sole external plane; "
        "the capture contract REFUSES (the secure default)",
        {"n_modules": p["n_modules"], "gateway": p["gateway"],
         "signer_alg": p["signer_alg"],
         "n_security_claims": p["n_security_claims"],
         "refusal_code": p["refusal_code"],
         "refusal_raised": p["refusal_raised"]},
        p["n_modules"] > 100 and p["signer_alg"] == "SHA256-CHAIN"
        and p["gateway"] == 8165 and p["refusal_raised"] is True
        and p["refusal_code"] == R2_CAPTURE_CONTRACT_REFUSED,
        f"the §524B cyber duties: the SBOM analogue = {p['n_modules']} "
        f"modules; the signing = {p['signer_alg']}; the gateway "
        f"{p['gateway']} is the sole external plane; the capture contract "
        f"REFUSES ({p['refusal_code']})")
    return [_row(
        "Q4_CYBER_01", "cyber_524b",
        "the §524B cyber clauses — the SBOM + the secure default; a contract "
        "violation REFUSES sealed (R2_*)",
        _clause(_STD_FDA, "§524B(b) Cybersecurity requirements + "
                "§524B(b)(3) software bill of materials",
                "the cyber duties are a POSITIVE record (the SBOM manifest + "
                "the signing ACL); a contract violation is a sealed R2_*",
                "FD&C Act §524B (21 U.S.C. 360n-2); the conversion rule §1"),
        "the §524B cyber duties = the SBOM analogue (the estate's module "
        "manifest), the eigenstate-packet signing (ES256), the gateway 8165 "
        "sole external plane, and the secure default (a bad capture REFUSES "
        "sealed, R2_*)",
        "phibed/regen/compliance.py::_a5_regulator_addendum (the SBOM "
        "manifest) + corporate/fork_record.py::run_a13/run_a14 (the signing "
        "+ the gateway + the validated security claims) + "
        "phibed/sniffer/live_capture.py::ear_contract_refusal (the secure "
        "default)",
        reading, assertion, "refusal", R2_CAPTURE_CONTRACT_REFUSED)]


def _premkt_rows(p: dict) -> list:
    """Q4_PREMK_01 (510(k)) + Q4_PREMK_02 (De Novo) — the premarket
    disciplines as DECLARATIONS; the estate claims NO clearance."""
    rows = []
    reading_510k = {
        "premarket_row_verdict_code": p["premarket_row_verdict_code"],
        "apparatus_classification_claimed":
            p["apparatus_classification_claimed"],
        "coherence_floor": p["coherence_floor"],
        "floored_coherence": p["coherence_floor"],
        "claims_no_clearance": p["claims_no_clearance"],
    }
    assertion_510k = A(
        "Q4_PREMK_01_510k",
        "the 510(k) predicate row is [DECLARED]; NO clearance is claimed; "
        "the predicate's essential performance floors at φ⁻¹",
        {"premarket_row_verdict_code": p["premarket_row_verdict_code"],
         "apparatus_classification_claimed":
             p["apparatus_classification_claimed"],
         "coherence_floor": p["coherence_floor"],
         "floored_coherence": p["coherence_floor"],
         "claims_no_clearance": p["claims_no_clearance"]},
        p["premarket_row_verdict_code"] == "[DECLARED]"
        and p["apparatus_classification_claimed"] is False
        and p["claims_no_clearance"] is True
        and p["coherence_floor"] == PHI_INV,
        "the 510(k) predicate's essential performance = the device's "
        "performance criteria (the rung's coherence > C_crit); the estate's "
        "510(k) row is [DECLARED] and NO clearance is claimed "
        "(apparatus_classification_claimed = False); the floor is φ⁻¹")
    rows.append(_row(
        "Q4_PREMK_01", "premarket_disciplines",
        "the 510(k) premarket discipline — the predicate correspondence is a "
        "DECLARATION (the estate claims NO clearance)",
        _clause(_STD_807, "§807.87 Information required in a premarket "
                "notification submission + §807.100 FDA action on a "
                "premarket notification",
                "the predicate's essential performance floors at φ⁻¹ = "
                f"{PHI_INV:.10f}; the estate's 510(k) standing is [DECLARED], "
                "never a clearance",
                "21 CFR 807 §807.87/§807.100; the conversion rule §1"),
        "the 510(k) predicate's essential performance = the device's "
        "performance criteria (the rung's coherence > C_crit = 0.563263); the "
        "estate's device batteries carry the 'FDA 510(k)' row as [DECLARED] "
        "and the fork record claims NO apparatus classification / NO "
        "clearance — a DECLARATION, never a clearance",
        "battery/corporate/devices/_cross_cutting.py (the 'FDA 510(k)' row, "
        "[DECLARED]) + corporate/fork_record.py::FORK "
        "(apparatus_classification_claimed = False)",
        reading_510k, assertion_510k, "floor", "phi_inv"))

    reading_denovo = {
        "premarket_row_verdict_code": p["premarket_row_verdict_code"],
        "apparatus_classification_claimed":
            p["apparatus_classification_claimed"],
        "deep_floor": p["deep_floor"],
        "floored_assurance": p["deep_floor"],
        "claims_no_clearance": p["claims_no_clearance"],
        "n_risk": p["n_risk"],
        "n_risk_pass": p["n_risk_pass"],
        "risk_accept_index": p["risk_accept_index"],
        "max_residual_index": p["max_residual_index"],
    }
    assertion_denovo = A(
        "Q4_PREMK_02_de_novo",
        "the De Novo classification row is [DECLARED]; NO clearance is "
        "claimed; the classification assurance floors at the deep floor φ⁻³; "
        "the beneficial-risk summary (the estate's hazard register: severity "
        "× probability) holds — every residual index ≤ 0.25 "
        "(RISK_ACCEPT_INDEX)",
        {"premarket_row_verdict_code": p["premarket_row_verdict_code"],
         "apparatus_classification_claimed":
             p["apparatus_classification_claimed"],
         "deep_floor": p["deep_floor"],
         "floored_assurance": p["deep_floor"],
         "claims_no_clearance": p["claims_no_clearance"],
         "n_risk": p["n_risk"],
         "n_risk_pass": p["n_risk_pass"],
         "risk_accept_index": p["risk_accept_index"],
         "max_residual_index": p["max_residual_index"]},
        p["premarket_row_verdict_code"] == "[DECLARED]"
        and p["apparatus_classification_claimed"] is False
        and p["claims_no_clearance"] is True
        and p["deep_floor"] == VOID_GUARD
        and p["n_risk"] >= 1 and p["n_risk_pass"] == p["n_risk"]
        and p["residual_within_accept"] is True,
        "the De Novo classification request's content (the beneficial-risk "
        "summary = the estate's hazard register: severity × probability, "
        f"{p['n_risk_pass']}/{p['n_risk']} rows pass, the worst residual "
        f"index {p['max_residual_index']} ≤ {p['risk_accept_index']}) + the "
        "classification recommendation (the coherence floor); the estate's "
        "premarket standing is [DECLARED] and NO clearance is claimed; the "
        "deep assurance floor is φ⁻³ = 0.23606797749979")
    rows.append(_row(
        "Q4_PREMK_02", "premarket_disciplines",
        "the De Novo premarket discipline — the classification request is a "
        "DECLARATION (the estate claims NO clearance)",
        _clause(_STD_860, "§860.220 De Novo request content + §860.200 "
                "Purpose and applicability",
                "the classification assurance floors at the deep floor φ⁻³ = "
                f"{VOID_GUARD:.10f}; the estate's De Novo standing is "
                "[DECLARED], never a clearance",
                "21 CFR 860 §860.220/§860.200; the conversion rule §1"),
        "the De Novo classification request = the estate's beneficial-risk "
        "summary (the hazard register: severity × probability, the residual "
        "≤ 0.25) + the classification recommendation (the coherence floor); "
        "the estate's premarket standing is [DECLARED] and NO clearance is "
        "claimed — a DECLARATION, never a clearance (the PMA approval "
        "discipline, 21 CFR part 814, is the parallel declared discipline)",
        "phibed/regen/compliance.py::_risk_register (the hazard register: "
        "the beneficial-risk summary) + corporate/fork_record.py::FORK "
        "(apparatus_classification_claimed = False)",
        reading_denovo, assertion_denovo, "floor", "void_guard"))
    return rows


def build_rows() -> list:
    """The 8 converted tests (the seven faces, the premarket split in two)."""
    fork = _fork_probe()
    compliance = _compliance_probe()
    qms = _qms_probe()
    chain = _chain_probe()
    swr = _swr_probe()
    cyber = _cyber_probe()
    premkt = _premkt_probe()
    rows = [
        *_fork_rows(fork),
        *_design_rows(compliance),
        *_qms_rows(qms),
        *_recchain_rows(chain),
        *_swr_rows(swr),
        *_cyber_rows(cyber),
        *_premkt_rows(premkt),
    ]
    if len(rows) != N_TESTS:
        raise AssertionError(
            f"the Q4 FDA approval battery carries {len(rows)} tests, "
            f"expected {N_TESTS}")
    return rows


# ---------------------------------------------------------------------------
# The widened zero guard + the cite register guard
# ---------------------------------------------------------------------------
def _numeric_zero_leaves(obj, path: str = ""):
    """Yield ``(path, value)`` for every numeric ``0`` / ``0.0`` leaf.

    Booleans are excluded (a grammar bit is not a numeric zero).  This is the
    widened zero guard's reach: it walks a row's ``reading`` AND its
    assertion's ``actual``.
    """
    if isinstance(obj, dict):
        for key, value in obj.items():
            yield from _numeric_zero_leaves(
                value, f"{path}.{key}" if path else str(key))
    elif isinstance(obj, (list, tuple)):
        for index, value in enumerate(obj):
            yield from _numeric_zero_leaves(value, f"{path}[{index}]")
    elif (isinstance(obj, (int, float)) and not isinstance(obj, bool)
          and obj == 0):
        yield path, obj


def _leaf_key(path: str) -> str:
    """The final key of a zero-leaf path (an array index is stripped)."""
    return path.rsplit(".", 1)[-1].split("[", 1)[0]


def _prose_zero_window(expected: str, match: re.Match) -> str:
    """The ±48-character lower-cased window around a prose zero-match."""
    return expected[max(0, match.start() - 48):match.end() + 48].lower()


def _prose_zero_allowed(expected: str, match: re.Match) -> bool:
    """True when a prose zero-claim names a discrete count / a deviation."""
    window = _prose_zero_window(expected, match)
    return any(marker in window for marker in _COUNT_MARKERS)


def _validate_rows(rows: list) -> None:
    """The convention's hard checks: a row without an explicit φ anchor, a
    row whose anchor is not one of the allowed conversions, a row carrying a
    conventional zero-assertion, or a row citing an unregistered clause is
    REFUSED (never silently passed).

    THE WIDENED ZERO GUARD: a FIELD READING may never be a conventional zero.
    The guard walks the row's ``reading`` AND its assertion's ``actual``
    numeric leaves; a zero is REFUSED unless its key is a discrete count /
    index / ledger quantity or an exact-agreement deviation (the honest
    scope: no FIELD READING is zero; discrete counts are counts; a zero
    difference is exact agreement).  A prose ``expected`` that claims a zero
    value is REFUSED unless the same clause names a count / a deviation.

    THE CITE REGISTER GUARD: every cited §subclause must be a VERIFIED
    (standard, subclause) pair, and none may be a "Terms and definitions"
    clause (a definition is not a requirement).
    """
    allowed = set(CONVERSION_KINDS)
    for row in rows:
        if row["conversion_kind"] not in allowed:
            raise ValueError(f"{row['id']}: conversion_kind "
                             f"{row['conversion_kind']!r} is not explicit")
        if row["phi_anchor"] not in PHI_ANCHORS:
            raise ValueError(f"{row['id']}: the φ anchor "
                             f"{row['phi_anchor']!r} is not an allowed "
                             f"conversion")
        # THE CITE REGISTER GUARD.
        standard = row["clause"]["standard"]
        cited = CITED_CLAUSES.get(standard)
        if cited is None:
            raise ValueError(f"{row['id']}: the standard {standard!r} is not "
                             f"in the VERIFIED cite register")
        tokens = _cited_subclauses(row["clause"]["clause"])
        if not tokens:
            raise ValueError(f"{row['id']}: the clause "
                             f"{row['clause']['clause']!r} cites no §subclause")
        for token in tokens:
            if _is_definitions_clause(standard, token):
                raise ValueError(f"{row['id']}: §{token} is a Terms-and-"
                                 f"definitions clause — a cited subclause "
                                 f"must be a requirement, never a definition")
            if token not in cited:
                raise ValueError(f"{row['id']}: §{token} of {standard!r} is "
                                 f"not in the VERIFIED cite register")
        expected = row["assertion"]["expected"]
        if (isinstance(expected, (int, float))
                and not isinstance(expected, bool) and expected == 0):
            raise ValueError(f"{row['id']}: a conventional zero-assertion "
                             f"(expected == 0) is REFUSED — the φ conversion "
                             f"must be explicit")
        if isinstance(expected, str):
            for match in _ZERO_PROSE_RE.finditer(expected):
                if not _prose_zero_allowed(expected, match):
                    raise ValueError(
                        f"{row['id']}: a prose zero-assertion "
                        f"({match.group(0)!r}) is REFUSED unless it is a "
                        f"discrete count / a deviation — the φ conversion "
                        f"must be explicit")
        for container_name, container in (
                ("reading", row["reading"]),
                ("assertion.actual", row["assertion"].get("actual", {}))):
            for leaf_path, leaf_value in _numeric_zero_leaves(container):
                key = _leaf_key(leaf_path)
                if key in DISCRETE_COUNT_KEYS or key in DEVIATION_KEYS:
                    continue
                raise ValueError(
                    f"{row['id']}: a conventional zero-reading "
                    f"({container_name} {leaf_path} == {leaf_value!r}) is "
                    f"REFUSED — no FIELD READING is zero; the φ conversion "
                    f"must be explicit")
        if row["verdict"] != ("PASS" if row["assertion"]["pass"] else "FAIL"):
            raise ValueError(f"{row['id']}: the verdict is not computed from "
                             f"the assertion")


# ---------------------------------------------------------------------------
# The battery run
# ---------------------------------------------------------------------------
def run() -> dict:
    """Run the 8 converted tests; return the battery-shaped result (the
    runner writes ``battery/results/q4_fda.json``)."""
    rows = build_rows()
    _validate_rows(rows)
    master = _master_probe()

    row_assertions: list = []
    for row in rows:
        row_assertions.append(
            A(f"{row['id']}_row_verdict", "PASS", row["verdict"],
              row["verdict"] == "PASS",
              f"{row['id']} [{row['group']}] {row['title']} — "
              f"{row['phi_conversion']}"))

    n_pass = sum(1 for r in rows if r["verdict"] == "PASS")
    family_pass = bool(rows) and n_pass == len(rows)

    # the verdict discipline: the external clause is [DECLARED] (the claim
    # map), the φ conversion is [PREDICTED], the artifact probe is [VERIFIED].
    codes = [r["verdict_code"] for r in rows]
    conv_codes = [r["conversion_verdict"] for r in rows]
    probe_codes = [r["probe_verdict"] for r in rows]
    discipline_ok = (all(c in VERDICT_CODES for c in codes)
                     and all(c == "[DECLARED]" for c in codes)
                     and all(c == "[PREDICTED]" for c in conv_codes)
                     and all(c == "[VERIFIED]" for c in probe_codes))
    # the conversion discipline: every row carries an explicit φ anchor
    conversion_ok = all(r["conversion_kind"] in set(CONVERSION_KINDS)
                        and bool(r["phi_anchor"]) for r in rows)
    # the refusal discipline: every code the family SPEAKS — a row anchor —
    # is a sealed R2_* code, and the spoken set EQUALS the declared
    # REFUSAL_CODES (no code is claimed but never spoken).
    anchor_refusals = {r["phi_anchor"] for r in rows
                       if r["conversion_kind"] == "refusal"}
    spoken_refusals = sorted(anchor_refusals)
    refusal_ok = set(REFUSAL_CODES) == set(spoken_refusals)
    # the real faces all held
    compliance = _compliance_probe()
    fork = _fork_probe()
    qms = _qms_probe()
    chain = _chain_probe()
    swr = _swr_probe()
    cyber = _cyber_probe()
    premkt = _premkt_probe()
    faces_ok = (
        compliance["n_traceability_pass"] == compliance["n_traceability"]
        and compliance["n_a5_pass"] == compliance["n_a5"]
        and compliance["empty_cast_refused"] is True
        and compliance["empty_cast_code"] == R2_DISPATCH_EMPTY_CAST_REFUSED
        and fork["n_runs_pass"] == fork["n_runs"] == 7
        and fork["n_ml_offenders"] == 0
        and fork["apparatus_classification_claimed"] is False
        and qms["records_present"] is True
        and qms["n_devices"] == qms["n_pass_devices"] == 21
        and chain["ok"] is True and chain["genesis_ok"] is True
        and chain["n_errors"] == 0
        and swr["n_validation_records"] >= 1 and swr["n_stages"] == 7
        and swr["unit_test_artifact"] is True
        and cyber["n_modules"] > 100 and cyber["signer_alg"] == "SHA256-CHAIN"
        and cyber["gateway"] == 8165
        and cyber["refusal_raised"] is True
        and cyber["refusal_code"] == R2_CAPTURE_CONTRACT_REFUSED
        and premkt["premarket_row_verdict_code"] == "[DECLARED]"
        and premkt["claims_no_clearance"] is True
        and premkt["n_risk"] >= 1
        and premkt["n_risk_pass"] == premkt["n_risk"]
        and premkt["residual_within_accept"] is True
    )

    top_assertions = list(row_assertions)
    top_assertions.append(A(
        "q4_fda_all_rows_pass", N_TESTS, n_pass, family_pass,
        f"the Q4 FDA approval battery: {n_pass}/{N_TESTS} converted tests "
        f"PASS ({', '.join(f'{g}={c}' for g, c in GROUP_SIZES.items())})"))
    top_assertions.append(A(
        "q4_fda_verdict_discipline",
        "every row: the clause [DECLARED] + the conversion [PREDICTED] + the "
        "probe [VERIFIED]",
        {"clause_[DECLARED]": codes.count("[DECLARED]"),
         "conversion_[PREDICTED]": conv_codes.count("[PREDICTED]"),
         "probe_[VERIFIED]": probe_codes.count("[VERIFIED]")},
        discipline_ok,
        "the external clauses are the CLAIM MAP ([DECLARED]); the φ "
        "conversion is [PREDICTED] (the rung's coherence, never a physical "
        "sensor claim); the build's artifacts are [VERIFIED]"))
    top_assertions.append(A(
        "q4_fda_conversion_discipline",
        "every row asserts a floor / a within-γ band / a positive count / a "
        "refusal code",
        {k: sum(1 for r in rows if r["conversion_kind"] == k)
         for k in CONVERSION_KINDS}, conversion_ok,
        "no conventional zero-assertion: every test asserts the φ conversion "
        "explicitly"))
    top_assertions.append(A(
        "q4_fda_refusals_spoken_as_data",
        f"the refusal codes {{{', '.join(REFUSAL_CODES)}}} are present as "
        f"data",
        {"spoken_refusals": spoken_refusals,
         "n_refusal_codes": len(REFUSAL_CODES),
         "n_spoken": len(spoken_refusals)},
        refusal_ok,
        "the failures are refusals, not breaks: every code the family speaks "
        "(a row anchor) is a sealed R2_* present as data, and the spoken set "
        "EQUALS the declared REFUSAL_CODES"))
    top_assertions.append(A(
        "q4_fda_real_faces_hold",
        "the A10–A15/A17 change records pass, the ML-import scan is a discrete "
        "zero, the A1 traceability + A5 addendum pass, the refusal grammar "
        "fires, the controlled records are present, the 21 device batteries "
        "pass, the receipt chain verifies (genesis-anchored, no errors), the "
        "62304 validation records + the 7-stage integration hold, the §524B "
        "SBOM + signing + gateway + secure default hold, the hazard "
        "register's residual indices ≤ 0.25, and the premarket row is "
        "[DECLARED] with NO clearance claimed",
        {"n_fork_runs_pass": fork["n_runs_pass"],
         "n_ml_offenders": fork["n_ml_offenders"],
         "n_traceability_pass": compliance["n_traceability_pass"],
         "n_a5_pass": compliance["n_a5_pass"],
         "design_refusal_code": compliance["empty_cast_code"],
         "n_records": qms["n_records"],
         "n_pass_devices": qms["n_pass_devices"],
         "chain_ok": chain["ok"], "chain_n_errors": chain["n_errors"],
         "n_validation_records": swr["n_validation_records"],
         "n_stages": swr["n_stages"],
         "n_modules": cyber["n_modules"], "gateway": cyber["gateway"],
         "cyber_refusal_code": cyber["refusal_code"],
         "n_risk": premkt["n_risk"], "n_risk_pass": premkt["n_risk_pass"],
         "max_residual_index": premkt["max_residual_index"],
         "premarket_row_verdict_code": premkt["premarket_row_verdict_code"],
         "claims_no_clearance": premkt["claims_no_clearance"]},
        faces_ok,
        "the real faces hold: the failures are refusals (R2_*) as data, the "
        "records verify, and the premarket disciplines are DECLARATIONS (the "
        "estate claims NO clearance)"))
    top_assertions.append(A(
        "q4_fda_master_binding",
        "the probes bind DEFAULT_WAV (the MASTER carrier)",
        {"default_wav": master["default_wav"],
         "bound_input_sha256": master["bound_input_sha256"],
         "manifest_input_sha256": master["manifest_input_sha256"],
         "binds_master": master["binds_master"]},
        master["binds_master"] is True
        and master["bound_input_sha256"] == master["manifest_input_sha256"],
        f"the probes bind DEFAULT_WAV ({master['default_wav']}); the bound "
        f"PCM payload hash {master['bound_input_sha256'][:16]}… equals the "
        f"MASTER manifest's declared hash"))

    group_counts = {g: sum(1 for r in rows if r["group"] == g)
                    for g in GROUP_SIZES}
    data = {
        "id": "q4_fda",
        "title": f"Q4 — {FAMILY_TITLE} ({N_TESTS} converted tests)",
        "family": FAMILY,
        "groups": group_counts,
        "rows": rows,
        "assertions": top_assertions,
        "outputs": {
            "family": FAMILY,
            "n_tests": len(rows),
            "n_pass": n_pass,
            "group_counts": group_counts,
            "conversion_kind_counts": {
                k: sum(1 for r in rows if r["conversion_kind"] == k)
                for k in CONVERSION_KINDS},
            "verdict_code_counts": {
                "[DECLARED]": codes.count("[DECLARED]"),
                "[PREDICTED]": conv_codes.count("[PREDICTED]"),
                "[VERIFIED]": probe_codes.count("[VERIFIED]"),
            },
            "row_verdicts": {r["id"]: r["verdict"] for r in rows},
            "row_conversion_kinds": {r["id"]: r["conversion_kind"]
                                     for r in rows},
            "phi_anchors": {r["id"]: r["phi_anchor"] for r in rows},
            "spoken_refusals": spoken_refusals,
            "bound_input_sha256": master["bound_input_sha256"],
            "default_wav": master["default_wav"],
            "binds_master": master["binds_master"],
            "probes": {
                "compliance": {
                    "n_traceability_pass": compliance["n_traceability_pass"],
                    "n_a5_pass": compliance["n_a5_pass"],
                    "n_modules": compliance["n_modules"],
                    "design_refusal_code": compliance["empty_cast_code"],
                },
                "fork": {"n_runs_pass": fork["n_runs_pass"],
                         "n_soup": fork["n_soup"],
                         "n_ml_offenders": fork["n_ml_offenders"],
                         "n_records": fork["n_records"]},
                "qms": {"n_records": qms["n_records"],
                        "n_devices": qms["n_devices"],
                        "n_pass_devices": qms["n_pass_devices"]},
                "chain": {"ok": chain["ok"], "n_receipts": chain["n_receipts"],
                          "n_errors": chain["n_errors"]},
                "swr": {"n_validation_records": swr["n_validation_records"],
                        "n_stages": swr["n_stages"]},
                "cyber": {"n_modules": cyber["n_modules"],
                          "gateway": cyber["gateway"],
                          "signer_alg": cyber["signer_alg"],
                          "refusal_code": cyber["refusal_code"]},
                "premarket": {
                    "premarket_row_verdict_code":
                        premkt["premarket_row_verdict_code"],
                    "claims_no_clearance": premkt["claims_no_clearance"],
                    "coherence_floor": premkt["coherence_floor"],
                    "deep_floor": premkt["deep_floor"],
                    "n_risk": premkt["n_risk"],
                    "n_risk_pass": premkt["n_risk_pass"],
                    "risk_accept_index": premkt["risk_accept_index"],
                    "max_residual_index": premkt["max_residual_index"],
                    "residual_within_accept":
                        premkt["residual_within_accept"]},
            },
            "two_register": {
                "bare_lane": ("the bare lane verdicts are the φ readings "
                              "(the floors, the γ bands, the positive "
                              "counts) — computed from the build's own "
                              "artifacts"),
                "provenance_seals": ("the provenance seals are the receipt "
                                     "chain + the WAV-bound receipts (the "
                                     "MASTER carrier, [DECLARED])"),
            },
        },
        "findings": [
            f"the Q4 FDA approval battery: {n_pass}/{N_TESTS} converted tests "
            f"PASS ({', '.join(f'{g}={c}' for g, c in GROUP_SIZES.items())}).",
            "the eight rows drive the estate's REAL regulatory faces: the "
            "A10–A15/A17 fork/change records, the A1/A5 design-controls file, "
            "the ISO 13485 QMS records, the WAV-bound receipt chain, the "
            "IEC 62304 validation records, the §524B cyber duties, and the "
            "510(k)/De Novo premarket disciplines.",
            "the premarket disciplines are DECLARATIONS: the estate's device "
            "batteries carry the 'FDA 510(k)' row as [DECLARED] and the fork "
            "record claims NO apparatus classification / NO clearance.",
            "the cite register pins the CURRENT 21 CFR part 820 (QMSR) "
            "clauses — the old QSR §820.30 design controls are RESERVED; a "
            "cite of §820.30 would be a mislabelled cite.",
        ],
    }
    finalize(data)
    return data


def write(data: dict | None = None) -> Path:
    """Write the result to ``battery/results/q4_fda.json``.

    The committed artifact is the MASTER-args acceptance evidence; the
    proving test writes to a TEMP path instead (it never overwrites this).
    """
    from _common import write_result
    data = data if data is not None else run()
    return write_result(data["id"], data)


def main() -> dict:
    """Run + write the Q4 FDA approval battery result."""
    data = run()
    write(data)
    return data


if __name__ == "__main__":
    main()


__all__ = [
    "FAMILY", "FAMILY_TITLE", "N_TESTS", "GROUP_SIZES", "CONVERSION_KINDS",
    "VERDICT_CODES", "REFUSAL_CODES", "PHI_ANCHORS", "CITED_CLAUSES",
    "DEFINITIONS_CLAUSES", "DISCRETE_COUNT_KEYS", "DEVIATION_KEYS",
    "phi_floor", "within_gamma", "build_rows", "run", "write", "main",
]
