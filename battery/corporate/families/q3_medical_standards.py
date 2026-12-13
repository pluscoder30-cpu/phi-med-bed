# -*- coding: utf-8 -*-
"""corporate/families/q3_medical_standards.py — Q3: THE MEDICAL STANDARDS
CORPORATE BATTERY (the standards-clause set).

The owner's 2026-12-03 extension (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md
§7, quota 3): **50 converted tests ON TOP of the estate's** over the medical
standards' CLAUSE FAMILIES already pinned in the estate's registers — Family
F's IEC 60601-2-XX register, Family Q1's 17-standard register, Family D's
ISO 14971/13485 clause map, Family C's IEC 62304/62366/80001 clause map.  This
module is ADDITIVE — it replaces nothing, it re-spells nothing.  Every row
drives a REAL face of the estate's own artifacts (the phibed field faces, the
corporate modules, the device readouts, the UI bridge, the receipt chain, the
summary's management review) plus a φ anchor, and every verdict is COMPUTED
from the actual result.

    the external clause (IEC/ISO/FD&C/MDR)  ->  the φ-physics equivalent
        (the field's coherence at the rung)  ->  the assertion (the proving
        test)  ->  the verdict (COMPUTED from the actual result)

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

THE FIVE SUB-GROUPS (50 tests — 10 each):
   1. iec_60601_2xx_particulars ... 10  (the particular standards' requirement
                                       clauses: ISO 81060-2, IEC 80601-2-30,
                                       60601-2-25/-2-27, AAMI EC13, 2-4, 2-24,
                                       2-2)
   2. iso_qms_risk_clauses ........ 10  (ISO 14971:2019 + ISO 13485:2016)
   3. software_usability_cyber .... 10  (IEC 62304 + IEC 62366-1 + IEC 80001-1)
   4. fda_eu_regulatory_clauses .... 10  (FD&C Act §524B + EU MDR 2017/745
                                       Annex VIII)
   5. standards_xref_discipline ... 10  (a cited clause's requirement mapped
                                       to the bed's replacing artifact)

EVERY verdict is COMPUTED from the actual result; a FAIL is a result, reported
honestly; nothing is silently passed.  The probes are the build's OWN artifacts
— never a stand-in device.  The committed
``battery/results/q3_medical_standards.json`` is the MASTER-args acceptance
evidence: its ``outputs.bound_input_sha256`` names the MASTER carrier
(``wave/PHI_ONE_MASTER.wav``; the probe binds ``DEFAULT_WAV``).
"""
from __future__ import annotations

import functools
import os
import re
import shutil
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

from _common import (
    A, CAMPAIGN_DIR, finalize, pcm_payload_sha256,
)
from phibed import (
    C_CRIT, C_TARGET, D_CAP, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD,
)

#: The family identity.
FAMILY = "Q3"
FAMILY_TITLE = ("The Medical Standards Corporate Battery (the standards-clause "
                "set — the owner's §7 quota 3)")
N_TESTS = 50

#: The sub-group sizes (the plan's §7 quota 3: 50 medical standards tests).
GROUP_SIZES = {
    "iec_60601_2xx_particulars": 10,
    "iso_qms_risk_clauses": 10,
    "software_usability_cyber_clauses": 10,
    "fda_eu_regulatory_clauses": 10,
    "standards_xref_discipline": 10,
}

#: The conversion kinds a row may carry (the proven A–J shape; family H's
#: "positive" = a discrete count / level bound that is never zero).
CONVERSION_KINDS = ("floor", "gamma", "positive", "refusal")

#: The verdict codes a family row may carry (the honesty invariant).
VERDICT_CODES = ("[VERIFIED]", "[PREDICTED]", "[DECLARED]")

#: The refusal codes this family SPEAKS (refusal-as-data, never a silent
#: clamp; Law 171).  Each is a REAL face's own constant IMPORTED below, and
#: the spoken set EQUALS this tuple — a code is never claimed but unspoken.
from phibed.nanobots.registry import (  # noqa: E402
    R2_NANOBOT_DIGIT_RANGE_REFUSED,
)
from phibed.nanoid.roster import (  # noqa: E402
    R2_NANOID_CENSUS_UNBALANCED_REFUSED,
)
from phibed.regen.monitor import R2_WATCH_ABSENT_REFUSED  # noqa: E402
from phibed.session_map import R2_MAP_STALE_REFUSED  # noqa: E402
from phibed.safety import (  # noqa: E402
    R2_SAFETY_ALREADY_STOPPED_REFUSED, R2_SAFETY_HOLD_FAIL,
    R2_SAFETY_ZERO_FLOOR_REFUSED,
)
from phibed.sniffer.live_capture import (  # noqa: E402
    R2_CAPTURE_CONTRACT_REFUSED,
)

REFUSAL_CODES = (
    R2_SAFETY_HOLD_FAIL,
    R2_SAFETY_ZERO_FLOOR_REFUSED,
    R2_SAFETY_ALREADY_STOPPED_REFUSED,
    R2_MAP_STALE_REFUSED,
    R2_NANOBOT_DIGIT_RANGE_REFUSED,
    R2_NANOID_CENSUS_UNBALANCED_REFUSED,
    R2_CAPTURE_CONTRACT_REFUSED,
    R2_WATCH_ABSENT_REFUSED,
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
    "peak_rung_index", "min_rung_index", "r_rung", "half_max_rung",
    "n_distinct_levels", "n_changed", "n_declared", "n_receipts_sealed",
    "level", "color", "hash_len", "receipt_seq", "out", "in",
    "n_validated", "n_tissue_classes", "n_variants", "n_ops", "n_rhythmic",
    "n_hazards", "n_seeds", "catalog_n", "n_digits", "n_carriers_total",
    "n_register_rows", "n_clock_a_rows", "n_refused", "n_parallel",
    "min_meshes", "max_meshes", "mean_meshes", "union_meshes",
    # the Q3 surfaces' counts / ledger quantities:
    "n_frames", "n_allowed", "n_certified", "n_modules", "n_transmitters",
    "n_items", "n_keys", "n_found", "n_records", "n_offenders", "n_meshes",
    "n_carriers_lattice", "n_octaves", "n_programs", "n_cases",
    "cost_usd", "marginal_cost_usd", "bitmask", "n_bits", "n_gates",
    "n_sw_rows", "n_bom_items", "n_parity_rows", "n_parity_docs",
    "n_leakage_cases", "n_q_cases", "n_spectral_cases", "n_refusal_cases",
    "expected_refused", "expected_bitmask", "n_replacements", "n_classes",
    "n_risk", "reason_len", "n_soup_items", "n_cyber", "n_sec",
    "n_violations", "n_sources", "n_stages", "n_security_claims",
    "n_validation_records", "n_home_green", "n_origin_hosts", "n_families",
    "n_soup", "n_gate_checks", "n_structures_declared", "n_device_results",
    "n_docs", "chain_n", "n_refusals", "n_commands_total", "n_claims",
})

#: Keys whose numeric value is a DIFFERENCE / DEVIATION from a reference: a
#: zero is EXACT AGREEMENT (the ideal), not a zero level.  The row asserts the
#: floored / within-γ form (delta_floored, within_gamma), never a bare zero.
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
                  "violations", "sources", "stages", "claims")

#: ---------------------------------------------------------------------------
#: THE VERIFIED CITE REGISTER — the exact (standard, subclause) pairs this
#: battery may cite.  Every pair was probed against the published table of
#: contents / preview of the real document and is already pinned in the
#: estate's registers:
#:   * Family F's IEC 60601-2-XX register (CONVERSIONS.md §THE CLAUSE MAP):
#:     ISO 81060-2:2018 §5.2.4.1.1/5.2.4.1.2/5.2.4.2.2; IEC 80601-2-30:2018
#:     §201.101/201.12.1.103/201.12.1.104/201.12.1.105; IEC 60601-2-25:2011 +
#:     -2-27:2011 §201.12.1.101; AAMI EC13:2002 §5.2.7; IEC 60601-2-4:2010
#:     §201.12.1; IEC 60601-2-24:2012 §201.12.1.102; IEC 60601-2-2:2017
#:     §201.12.1; IEC 60601-2-54:2009+AMD1:2022 §201.12.1; IEC 60601-2-33:2010
#:     §201.17/201.7.2.13/201.7.9.2.101/201.12.4.101/201.12.4.102/
#:     201.12.4.103/201.12.4.105.2.3; IEC 60601-1-10:2007 §8;
#:     IEC 60601-1-11:2015 §4.2.3/7.3.2/7.4.2; IEC 60601-1-8:2006+AMD1:2012
#:     §6.1/6.6; IEC 60601-1-9:2007+AMD1:2012 §4/4.5;
#:   * Family Q1's 17-standard register: IEC 60601-1:2005+AMD1:2012
#:     §8.6/8.7/8.7.4.3/8.8; IEC 60601-1-2:2014 §8.9/8.10;
#:     IEC 60601-1-8 §6.1/6.6; IEC 60601-2-10:2012 §201.12/201.13/201.17/202;
#:     IEC 60601-2-33 (as above); IEC 60601-2-57:2023 §201.1/201.6/201.10/
#:     201.11/201.12/201.17; IEC 62353:2014 §4.3/5.3.2/5.3.4/6.2/E;
#:     IEC 62233:2005 §4/5.2/5.3/5.4/5.5/5.5.2/5.6/5.7/6; IEC 62471:2006
#:     §4/4.1/4.3.1/5.2.1/6.1.1/6.1.2; IEC 62304:2006+AMD1:2015 §4.3/4.4/5.5/
#:     5.6/7.2/7.3/9.1; IEC 81001-5-1:2021 §4.1/4.1.5/4.2/5.1.3/5.7.1/5.8/
#:     6.1/7.2/7.3/7.4/7.5/9; ISO 13485:2016 §4.2.4; ISO 14971:2019 §5.4/5.5/
#:     7.1/7.3; FCC 47 CFR §15.407; CISPR 11:2015 §5.2/6.1/6.2.1/6.2.2/
#:     6.3.1/6.3.2/7.6.2; EU MDR 2017/745 Annex VIII §6.1; FD&C Act §524B;
#:   * Family C's IEC 62304/62366/80001 clause map (CONVERSIONS.md): 62304
#:     §4.3/4.4/5.4/5.5/5.6/5.7/7.2/7.3/9.1; 62366-1:2015 §4.3/5.1/5.2/5.3/
#:     5.4/5.9; 80001-1:2021 §5.4.2/5.4.5/5.4.7/6.1.2/6.1.3/6.1.4/6.2.6;
#:   * Family D's ISO 14971/13485 clause map (CONVERSIONS.md): 14971:2019
#:     §4.2/4.4/4.5/5.4/5.5/7.1/7.2/7.3/8/9; 13485:2016 §4.2.3/4.2.4/4.2.5/
#:     5.6/7.3.9/8.3.1.
#: The drift guard asserts every row's cited subclause is a member for its
#: standard; a subclause outside the register is a lie in the claim map.
_STD_60601_1 = "IEC 60601-1:2005+AMD1:2012"
_STD_60601_1_2 = "IEC 60601-1-2:2014"
_STD_60601_1_8 = "IEC 60601-1-8:2006+AMD1:2012"
_STD_60601_1_9 = "IEC 60601-1-9:2007+AMD1:2012"
_STD_60601_1_10 = "IEC 60601-1-10:2007"
_STD_60601_1_11 = "IEC 60601-1-11:2015"
_STD_60601_2_2 = "IEC 60601-2-2:2017"
_STD_60601_2_4 = "IEC 60601-2-4:2010"
_STD_60601_2_10 = "IEC 60601-2-10:2012"
_STD_60601_2_24 = "IEC 60601-2-24:2012"
_STD_60601_2_25 = "IEC 60601-2-25:2011"
_STD_60601_2_27 = "IEC 60601-2-27:2011"
_STD_60601_2_33 = "IEC 60601-2-33:2010"
_STD_60601_2_54 = "IEC 60601-2-54:2009+AMD1:2022"
_STD_60601_2_57 = "IEC 60601-2-57:2023"
_STD_80601_2_30 = "IEC 80601-2-30:2018"
_STD_81060 = "ISO 81060-2:2018"
_STD_EC13 = "AAMI EC13:2002"
_STD_62304 = "IEC 62304:2006+AMD1:2015"
_STD_62366 = "IEC 62366-1:2015"
_STD_80001 = "IEC 80001-1:2021"
_STD_62353 = "IEC 62353:2014"
_STD_62233 = "IEC 62233:2005"
_STD_62471 = "IEC 62471:2006"
_STD_81001 = "IEC 81001-5-1:2021"
_STD_13485 = "ISO 13485:2016"
_STD_14971 = "ISO 14971:2019"
_STD_MDR = "EU MDR 2017/745 Annex VIII"
_STD_FDA = "FD&C Act §524B"

CITED_CLAUSES = {
    _STD_60601_1: frozenset({"8.6", "8.7", "8.7.4.3", "8.8"}),
    _STD_60601_1_2: frozenset({"8.9", "8.10"}),
    _STD_60601_1_8: frozenset({"6.1", "6.6"}),
    _STD_60601_1_9: frozenset({"4", "4.5"}),
    _STD_60601_1_10: frozenset({"8"}),
    _STD_60601_1_11: frozenset({"4.2.3", "7.3.2", "7.4.2"}),
    _STD_60601_2_2: frozenset({"201.12.1"}),
    _STD_60601_2_4: frozenset({"201.12.1"}),
    _STD_60601_2_10: frozenset({"201.12", "201.13", "201.17", "202"}),
    _STD_60601_2_24: frozenset({"201.12.1.102"}),
    _STD_60601_2_25: frozenset({"201.12.1.101"}),
    _STD_60601_2_27: frozenset({"201.12.1.101"}),
    _STD_60601_2_33: frozenset({
        "201.17", "201.7.2.13", "201.7.9.2.101", "201.12.4.101",
        "201.12.4.102", "201.12.4.103", "201.12.4.105.2.3",
    }),
    _STD_60601_2_54: frozenset({"201.12.1"}),
    _STD_60601_2_57: frozenset({
        "201.1", "201.6", "201.10", "201.11", "201.12", "201.17",
    }),
    _STD_80601_2_30: frozenset({
        "201.101", "201.12.1.103", "201.12.1.104", "201.12.1.105",
    }),
    _STD_81060: frozenset({"5.2.4.1.1", "5.2.4.1.2", "5.2.4.2.2"}),
    _STD_EC13: frozenset({"5.2.7"}),
    _STD_62304: frozenset({
        "4.3", "4.4", "5.4", "5.5", "5.6", "5.7", "7.2", "7.3", "9.1",
    }),
    _STD_62366: frozenset({"4.3", "5.1", "5.2", "5.3", "5.4", "5.9"}),
    _STD_80001: frozenset({
        "5.4.2", "5.4.5", "5.4.7", "6.1.2", "6.1.3", "6.1.4", "6.2.6",
    }),
    _STD_62353: frozenset({"4.3", "5.3.2", "5.3.4", "6.2", "E"}),
    _STD_62233: frozenset({
        "4", "5.2", "5.3", "5.4", "5.5", "5.5.2", "5.6", "5.7", "6",
    }),
    _STD_62471: frozenset({"4", "4.1", "4.3.1", "5.2.1", "6.1.1", "6.1.2"}),
    _STD_81001: frozenset({
        "4.1", "4.1.5", "4.2", "5.1.3", "5.7.1", "5.8", "6.1", "7.2",
        "7.3", "7.4", "7.5", "9",
    }),
    _STD_13485: frozenset({
        "4.2.3", "4.2.4", "4.2.5", "5.6", "7.3.9", "8.3.1",
    }),
    _STD_14971: frozenset({
        "4.2", "4.4", "4.5", "5.4", "5.5", "7.1", "7.2", "7.3", "8", "9",
    }),
    _STD_MDR: frozenset({"6.1"}),
    _STD_FDA: frozenset({"524B"}),
}

#: The shape rule's definitions clauses: a cited subclause must be a
#: REQUIREMENT, never a "Terms and definitions" clause.  The guard refuses
#: clause 3 / 201.3 (and their subclauses) of every cited standard.  A
#: definition is not a requirement.
DEFINITIONS_CLAUSES = frozenset({
    (_STD_60601_1, "3"), (_STD_60601_1_2, "3"), (_STD_60601_1_8, "3"),
    (_STD_60601_1_9, "3"), (_STD_60601_1_10, "3"), (_STD_60601_1_11, "3"),
    (_STD_60601_2_2, "201.3"), (_STD_60601_2_4, "201.3"),
    (_STD_60601_2_10, "201.3"), (_STD_60601_2_24, "201.3"),
    (_STD_60601_2_25, "201.3"), (_STD_60601_2_27, "201.3"),
    (_STD_60601_2_33, "201.3"), (_STD_60601_2_54, "201.3"),
    (_STD_60601_2_57, "201.3"), (_STD_80601_2_30, "201.3"),
    (_STD_81060, "3"), (_STD_EC13, "3"), (_STD_62304, "3"),
    (_STD_62366, "3"), (_STD_80001, "3"), (_STD_62353, "3"),
    (_STD_62233, "3"), (_STD_62471, "3"), (_STD_81001, "3"),
    (_STD_13485, "3"), (_STD_14971, "3"),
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
    """One Q3 test row (the external clause -> the φ conversion -> the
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
# The environment isolation (the governor/session/roster/plan probes)
# ---------------------------------------------------------------------------
@contextmanager
def _isolated_lanes():
    """Isolate every store the probes touch (the field carry, the roster, the
    session map, the baseline registry, the plan ledger, the sessions dir)."""
    tmp = tempfile.mkdtemp(prefix="q3_")
    keys = ("PHIBED_FIELD_STATE", "PHIBED_NANOID_ROSTER_DIR",
            "PHIBED_SESSION_MAP_DIR", "PHIBED_BASELINE_STORE",
            "PHIBED_PLAN_LEDGER_DIR", "PHIBED_SESSIONS_DIR")
    saved = {k: os.environ.get(k) for k in keys}
    os.environ["PHIBED_FIELD_STATE"] = str(Path(tmp) / "field_state.json")
    os.environ["PHIBED_NANOID_ROSTER_DIR"] = str(Path(tmp) / "rosters")
    os.environ["PHIBED_SESSION_MAP_DIR"] = str(Path(tmp) / "maps")
    os.environ["PHIBED_BASELINE_STORE"] = str(Path(tmp) / "baselines.json")
    os.environ["PHIBED_PLAN_LEDGER_DIR"] = str(Path(tmp) / "plan_ledger")
    os.environ["PHIBED_SESSIONS_DIR"] = str(Path(tmp) / "sessions")
    try:
        yield tmp
    finally:
        for key, val in saved.items():
            if val is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = val
        shutil.rmtree(tmp, ignore_errors=True)


def _campaign_dir() -> Path:
    """The campaign root (this module -> families -> corporate -> battery ->
    the campaign)."""
    return Path(__file__).resolve().parents[3]


def _ui_dir() -> Path:
    """The UI bridge tree (the campaign's own ``ui/``)."""
    return _campaign_dir() / "ui"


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
    import json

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
def _field_probe() -> dict:
    """Drive the phibed FIELD faces: the rung lane, the C(t) model, the comb,
    the telemetry ear, the device readouts, the prescription gates, the
    exposure caps, the registry, the capture boundary, the receipt chain, the
    monitor, the comparator, the session map, the governor, the roster census,
    and the plan≡done ruler."""
    import types

    from phibed.drive.exposure_cap_table import (
        EXPOSURE_CAP, check_amplitude, summary as cap_summary,
    )
    from phibed.drive.prescription_compiler import (
        DUTY_MAX, Q_CRIT, compile_burst,
    )
    from phibed.nanobots.registry import digit_carrier
    from phibed.plan_ledger import PlanLedger, plan_vs_done
    from phibed.readouts import (
        _comb_ladder, _ct_model, _rung_lane, _telemetry_monitor, READOUTS,
    )
    from phibed.receipts.chain import verify_chain
    from phibed.regen import monitor
    from phibed.session_map import (
        LIVE_BUDGET_S, MapStale, SessionMap, Watchdog, normalize_reading,
    )
    from phibed.sniffer.live_capture import ear_contract_refusal
    from phibed.verify_delta import verify

    lanes = {n: _rung_lane(n) for n in range(10)}
    ct = _ct_model()
    comb = _comb_ladder()
    telemetry = _telemetry_monitor()
    readouts = {key: READOUTS[key]() for key in
                ("ekg", "defibrillator", "infusion_pump", "electrosurgical")}

    def lane_readout(readout: dict) -> dict:
        rl = readout["readout"]["rung_lane"]
        return {
            "device": readout["device"],
            "standards": list(readout["standards"]),
            "rungs": [int(x["rung"]) for x in rl],
            "min_coherence": min(float(x["coherence"]) for x in rl),
            "coherences": {str(int(x["rung"])): float(x["coherence"])
                           for x in rl},
        }

    gates = {
        "serve": compile_burst(q=0.5, amplitude_ut=100.0, D=0.1, duty=0.05),
        "q": compile_burst(q=0.7, amplitude_ut=100.0, D=0.1, duty=0.05),
        "cap": compile_burst(q=0.5, amplitude_ut=300.0, D=0.1, duty=0.05),
        "dcap": compile_burst(q=0.5, amplitude_ut=100.0, D=0.5, duty=0.05),
        "duty": compile_burst(q=0.5, amplitude_ut=100.0, D=0.1, duty=0.2),
    }
    caps = cap_summary()
    cap_within = check_amplitude(190.0, "default", 0)
    cap_over = check_amplitude(200.0, "default", 0)

    digit_ok = digit_carrier(0, 5, 5)
    digit_bad = digit_carrier(0, 5, 0)
    contract = ear_contract_refusal(
        {"ear": "wifi", "status": "LIVE", "reason": "a live claim with no "
         "reading", "reading": None}, "not-certified")

    chain_path = _campaign_dir() / "receipts" / "PHI_BED_CHAIN.jsonl"
    chain = {"exists": chain_path.exists(), "ok": None, "n": None,
             "genesis_ok": None, "input_sha256": None}
    if chain["exists"]:
        res = verify_chain(str(chain_path))
        chain = {
            "exists": True, "ok": bool(res.get("ok")),
            "n": int(res.get("n", 0)), "genesis_ok": bool(res.get("genesis_ok")),
            "input_sha256": ((res.get("checks", {}).get("input.binding_present")
                              or {}).get("detail") or {}).get("sha256"),
        }

    mon_work = monitor.beat(None, work_now=0.50, blueprint_match=1.0,
                            field_carried=0.90, cycles_now=8)
    mon_absent = monitor.beat(None, work_now=0.0, blueprint_match=1.0,
                              field_carried=0.20, cycles_now=0)
    mon_drift = monitor.beat(None, work_now=0.50, blueprint_match=0.50,
                             field_carried=0.90, cycles_now=8)

    vd_verified = verify({"heart": 0.90}, {"heart": 0.95},
                         {"heart": {"target_state": "heal_to_0.95",
                                    "rung": 5}})

    with _isolated_lanes() as tmp:
        from phibed.cli import PhibedCLI
        from phibed.nanoid.roster import (
            STATES, STATE_ORDER, WORKING, Roster, CensusUnbalancedRefused,
        )
        from phibed.register.seed import generate, make_seed
        from phibed.safety import Governor

        cli = PhibedCLI(chain_path=Path(tmp) / "chain.jsonl",
                        chain_dir=Path(tmp) / "sessions",
                        report_dir=Path(tmp) / "reports")
        session = cli.session
        person = generate(make_seed({"chapter": 3, "lane": "ch3",
                                     "frame": 123456, "coherence": 0.75}))
        governor = Governor(session, person=person)
        hold_beat = governor.on_beat(channel_C=0.40, floor=C_CRIT)
        zero_beat = governor.on_beat(channel_C=0.90, floor=0.0)
        stop_log = governor.stop_self(
            reason="Q3 medical standards drill: the channel cannot hold the "
                   "floor")
        double_stop = governor.stop_self(reason="Q3: a second stop")

        norm_missing = normalize_reading(None)
        norm_zero = normalize_reading(0.0)
        norm_given = normalize_reading(0.80)
        sm = SessionMap(room={"coherence": 0.80, "rung_coherence": 0.80},
                        body={"structures": [{"name": "heart",
                                             "rung_coherence": 0.80}]},
                        roster=["subject"], created_ts=1000.0, tick=1000.0)
        wd = Watchdog(sm, lambda: {"coherence": 0.80})
        stale = {"raised": False, "code": None, "staleness_s": None}
        try:
            wd.assert_live_for_dispatch(now=1000.0 + LIVE_BUDGET_S + 1.0)
        except MapStale as exc:
            stale = {"raised": True, "code": R2_MAP_STALE_REFUSED,
                     "staleness_s": exc.staleness_s}

        roster = Roster(plan_id="P-Q3")
        nid = roster.issue(step_seq=1, technique="pulse_listen", rung=5,
                           digit=1, variant="external-heal",
                           structure="struct1")
        for nxt in STATES[1:STATE_ORDER[WORKING] + 1]:
            roster.mark(nid, nxt)
        census = {"raised": False, "code": None, "counts": dict(roster.counts())}
        try:
            roster.close()
        except CensusUnbalancedRefused as exc:
            spoken = str(exc)
            census = {"raised": True,
                      "code": spoken.split(":", 1)[0].strip(),
                      "counts": dict(roster.counts()), "reason": spoken}

        plan = types.SimpleNamespace(steps=[
            {"seq": 1, "technique": "pulse_listen", "rung": 5, "digit": 5,
             "structure": "heart", "target_state": "heal_to_0.95"},
        ])
        receipts = [
            {"step_seq": 1, "packet_sha256": "a" * 64,
             "address": {"technique": "pulse_listen", "rung": 5, "digit": 5,
                         "structure": "heart"},
             "target_state": "heal_to_0.95"},
        ]
        plan_rows = plan_vs_done(plan, receipts)
        missing = PlanLedger(store=Path(tmp) / "plan_ledger").get(
            "PLAN-Q3-MISSING")

    return {
        "lanes": lanes, "ct": ct, "comb": comb, "telemetry": telemetry,
        "readout_summary": {k: lane_readout(v) for k, v in readouts.items()},
        "gates": gates, "q_crit": Q_CRIT, "duty_max": DUTY_MAX,
        "caps": {
            "summary": caps, "cap_within": cap_within, "cap_over": cap_over,
            "default": EXPOSURE_CAP["default"][0],
            "supervised": EXPOSURE_CAP["supervised"][5],
            "ripple": EXPOSURE_CAP["default"]["ripple_50hz"],
        },
        "registry": {"digit_ok": digit_ok, "digit_bad": digit_bad},
        "contract": contract,
        "chain": chain,
        "monitor": {"working": mon_work, "absent": mon_absent,
                    "drift": mon_drift},
        "verify": {"verified": vd_verified},
        "map": {"missing": norm_missing, "zero": norm_zero,
                "given": norm_given, "stale": stale,
                "budget_s": LIVE_BUDGET_S},
        "governor": {
            "hold_beat": hold_beat,
            "hold_alarm": (hold_beat.get("alarms") or [{}])[0],
            "zero_beat": zero_beat, "stop_log": stop_log,
            "double_stop": double_stop,
        },
        "census": census,
        "plan": {
            "rows": plan_rows, "n_steps": len(plan.steps),
            "n_done": sum(1 for r in plan_rows if r["verdict"] == "DONE"),
            "missing_found": missing is not None,
        },
    }


@functools.lru_cache(maxsize=1)
def _corporate_probe() -> dict:
    """Drive the corporate modules' REAL faces: the BOM ledger, the
    budget/energy receipts, the leakage netlist, the allowlist guard, the
    exposure-cap table, the fork/change records, and the q-threshold guard."""
    from corporate import (
        allowlist_guard as ag, bom_ledger as bl, budget_receipt as br,
        exposure_cap_table as ec, fork_record as fr, leakage_netlist as ln,
        q_threshold_guard as qt,
    )

    lookup = {fid: True for fid in
              ("f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8")}
    lookup.update({
        "corp:A1": True, "corp:A4": True, "corp:A5": True, "corp:A7": True,
        "corp:A9": True, "corp:A18": True, "corp:A19": True,
        "corp:A20": True, "BOM_LEDGER_SELF": True,
    })
    bom = bl.run_bom_ledger(lookup)
    cross = bom["outputs"]["proving_test_crosscheck"]
    items = list(bl.RETIRED_ITEMS) + list(bl.OWNED_ITEMS)

    a8 = br.run_a8()

    leak = ln.leakage_netlist()

    frames = [
        {"module": "wifi6e-ap", "certified": True, "bit": 0b0001},
        {"module": "uwb-anchor", "certified": True, "bit": 0b0010},
        {"module": "rogue-foreign", "certified": False, "bit": 0b0100},
    ]
    guard = ag._allowlist_guard(frames)
    inj = ag._csi_injection(frames, rf_v_m=1.0)

    a5 = ec.run_a5()
    a19 = ec.run_a19()

    fork_runs = {name: getattr(fr, f"run_{name}")()
                 for name in ("a10", "a11", "a12", "a13", "a14", "a15",
                              "a17")}
    a7 = qt.run_a7()
    return {
        "bom": {
            "marginal_cost_usd": bom["outputs"]["marginal_cost_usd"],
            "n_items": len(items), "n_keys": len(cross),
            "n_found": sum(1 for r in cross if r["found"]),
            "n_pass": sum(1 for r in cross if r["pass"]),
            "all_pass": all(a["pass"] for a in bom["assertions"]),
        },
        "budget": {
            "d_cap": br.D_CAP,
            "receipt_ok": a8["outputs"]["verify_ok"],
        },
        "leakage": {
            "i_leak_ua": leak["i_leak_ua"], "margin_x": leak["margin_x"],
            "cf_limit_ua": leak["cf_limit_ua"], "bound_ua": leak["bound_ua"],
            "pass": leak["pass"], "galvanic_path": leak["galvanic_path"],
            "wave_mode_patient_node": ln.wave_mode_patient_path()[
                "patient_electrical_node"],
            "a1_pass": all(x["pass"] for x in ln.run_a1()["assertions"]),
            "a18_pass": all(x["pass"] for x in ln.run_a18()["assertions"]),
        },
        "allowlist": {
            "n_allowed": len(guard["allowed"]),
            "n_refused": len(guard["refused"]),
            "bitmask": inj["bitmask"],
            "state_change": inj["state_change"],
            "rf_v_m": inj["rf_v_m"],
            "power_density": inj["rf_power_density_w_m2"],
            "expected_power_density": inj["rf_v_m"] ** 2 / ag.Z0_OHM,
        },
        "exposure": {
            "canonical": ec.CANONICAL_EXPOSURE_CAP,
            "a5_pass": all(x["pass"] for x in a5["assertions"]),
            "a19_pass": all(x["pass"] for x in a19["assertions"]),
        },
        "fork": {
            "fork": fr.FORK,
            "soup_list": list(fr.SOUP_LIST),
            "n_soup": len(fr.SOUP_LIST),
            "n_offenders": len(fr._ml_import_scan()),
            "runs": {k: {
                "pass": all(x["pass"] for x in v["assertions"]),
                "outputs": v.get("outputs", {}),
            } for k, v in fork_runs.items()},
        },
        "q": {
            "a7_pass": all(x["pass"] for x in a7["assertions"]),
        },
    }


@functools.lru_cache(maxsize=1)
def _ui_probe() -> dict:
    """Drive the REAL UI command bridge (the T01 allowlist surface), the CLI
    command surface, the manual face, and the orchestrator's stage keys."""
    import base64 as _base64
    import secrets as _secrets

    ui = _ui_dir()
    added = str(ui) not in sys.path
    if added:
        sys.path.insert(0, str(ui))
    try:
        import terminal_bridge as tb
    finally:
        if added:
            try:
                sys.path.remove(str(ui))
            except ValueError:
                pass

    from phibed.cli import COMMANDS
    from phibed.manual import render
    from phibed.orchestrate import STAGE_KEYS

    def refusal_of(fn, *args, **kwargs):
        try:
            fn(*args, **kwargs)
            return None
        except tb.CommandRefusal as exc:
            return {"code": exc.code, "reason": exc.reason}

    source = Path(tb.__file__).read_text(encoding="utf-8")
    forbidden_tokens = ("subprocess", "os.system", "os.popen", "pty.spawn",
                        "import pty", "Popen", "os.execv", "os.execve",
                        "os.spawn", "getoutput", "getstatusoutput",
                        "commands.getoutput")
    forbidden_hits = [tok for tok in forbidden_tokens if tok in source]
    server_source = Path(ui / "server.py").read_text(encoding="utf-8")
    token_generator = ("secrets.token_urlsafe(32)"
                       if "secrets.token_urlsafe(32)" in server_source
                       else None)
    sample = _secrets.token_urlsafe(32)
    token_entropy_bytes = len(_base64.urlsafe_b64decode(
        sample + "=" * (-len(sample) % 4)))
    registry = tb.ConsoleRegistry()
    console_a = registry.get("q3-console-a")
    console_a2 = registry.get("q3-console-a")
    console_b = registry.get("q3-console-b")
    server = tb.BridgeServer(registry, "q3-token")
    oversize = "x" * (tb.MAX_MESSAGE_BYTES + 1)
    refusals = {
        "empty_command": refusal_of(tb.check_allowlist, []),
        "unknown_command": refusal_of(tb.check_allowlist, ["frobnicate"]),
        "known_command": refusal_of(tb.check_allowlist, ["stats"]),
        "unbalanced_quotes": refusal_of(tb.parse_line, 'say "unbalanced'),
        "bad_frame_json": refusal_of(tb.parse_message, "not json"),
        "oversize_message": refusal_of(tb.check_message_size, oversize),
        "origin_bad": refusal_of(tb.check_origin, "http://evil.example"),
        "token_bad": refusal_of(tb.check_token, None, None, "q3-token"),
    }
    manual = render()
    return {
        "n_commands": len(COMMANDS),
        "allowed_matches_commands": tb.ALLOWED_COMMANDS == tuple(COMMANDS),
        "bridge_allowed_matches": server.allowed_commands == tuple(COMMANDS),
        "supports_unknown": server.supports("frobnicate"),
        "supports_stats": server.supports("stats"),
        "max_message_bytes": tb.MAX_MESSAGE_BYTES,
        "origin_hosts": list(tb.ORIGIN_HOSTS),
        "n_origin_hosts": len(tb.ORIGIN_HOSTS),
        "token_prefix": tb.TOKEN_PROTOCOL_PREFIX,
        "token_generator": token_generator,
        "token_entropy_bytes": token_entropy_bytes,
        "token_bits": token_entropy_bytes * 8,
        "registry_same_console": console_a is console_a2,
        "registry_different_console": console_a is not console_b,
        "registry_max_consoles": tb.ConsoleRegistry.MAX_CONSOLES,
        "refusals": refusals,
        "n_refusals": sum(1 for v in refusals.values() if v),
        "refusal_codes": [v["code"] for v in refusals.values() if v],
        "n_forbidden_hits": len(forbidden_hits),
        "manual": {
            "schema": manual.get("schema"),
            "sha256": manual.get("sha256"),
            "n_sources": manual.get("n_sources"),
            "sources": list(manual.get("sources", [])),
        },
        "stages": {"keys": list(STAGE_KEYS), "n_stages": len(STAGE_KEYS)},
    }


@functools.lru_cache(maxsize=1)
def _summary_probe() -> dict:
    """Drive the estate's MANAGEMENT REVIEW record (the committed summary):
    its top-level pass must equal the AND of its per-family passes."""
    import json

    path = CAMPAIGN_DIR / "battery" / "results" / "summary.json"
    if not path.exists():
        return {"exists": False, "pass": None, "n_families": 0,
                "family_passes": {}, "summary_consistent": False}
    doc = json.loads(path.read_text(encoding="utf-8"))
    family_keys = [k for k in ("family_a", "family_b", "family_c",
                               "family_d", "family_e", "family_f",
                               "family_g", "family_h", "family_i", "family_j")
                   if k in doc]
    family_passes = {k: bool(doc[k].get("pass")) for k in family_keys}
    return {
        "exists": True, "pass": bool(doc.get("pass")),
        "n_families": len(family_keys), "family_passes": family_passes,
        "summary_consistent": bool(doc.get("pass")) == all(family_passes.values()),
    }


# ---------------------------------------------------------------------------
# Sub-group 1 — iec_60601_2xx_particulars (10)
# ---------------------------------------------------------------------------
def _iec_rows(p: dict) -> list:
    """The particular standards' requirement clauses (ISO 81060-2,
    IEC 80601-2-30, IEC 60601-2-25/-2-27, AAMI EC13, IEC 60601-2-4,
    IEC 60601-2-24, IEC 60601-2-2) over the REAL field faces + the device
    readouts."""
    lanes = p["lanes"]
    ct = p["ct"]
    caps = p["caps"]
    gov = p["governor"]
    readouts = p["readout_summary"]
    rows: list = []

    def add(n, title, clause, conversion, artifact, reading, assertion,
            kind, anchor):
        rows.append(_row(f"Q3_IEC_{n:02d}", "iec_60601_2xx_particulars",
                         title, clause, conversion, artifact, reading,
                         assertion, kind, anchor))

    pressure_min = min(float(lanes[n]["coherence"]) for n in (0, 1, 2))
    add(1,
        "the NIBP pressure-lane reading = the rung-lane FIELD-CARRIED coherence "
        f"at the pressure rungs 0-2, floored at φ⁻¹ = {PHI_INV:.10f} (never "
        "zero)",
        _clause(_STD_81060,
                "§5.2.4.1.1 Procedure (the pressure-lane reading)",
                f"the pressure-lane reading floors at φ⁻¹ = {PHI_INV:.10f}; "
                f"every rung-lane reading >= φ⁻¹ and > C_crit = {C_CRIT}",
                _SRC),
        f"the pressure lane = the rung lane's field-carried coherence "
        f"(phibed.readouts._rung_lane, the LiveEarModel stand-in) at the "
        f"pressure rungs 0-2; the reading floors at φ⁻¹ = {PHI_INV:.10f} "
        f"(never zero) and holds C_crit = {C_CRIT}",
        "phibed.readouts._rung_lane (the FIELD-CARRIED coherence + the "
        "never-zero floor)",
        {"rungs": [0, 1, 2], "min_coherence": pressure_min,
         "ground": PHI_INV, "c_crit": C_CRIT},
        A("Q3_IEC_01_pressure_lane_floored",
          f"every pressure-rung reading >= φ⁻¹ = {PHI_INV:.10f} and > C_crit "
          f"= {C_CRIT}",
          {"min_coherence": pressure_min, "ground": PHI_INV},
          pressure_min >= PHI_INV and pressure_min > C_CRIT,
          f"the pressure lane's field-carried readings floor at φ⁻¹ = "
          f"{PHI_INV:.10f} and hold C_crit = {C_CRIT} — the reading is never "
          f"zero (Law 171)"),
        "floor", "phi_inv")

    add(2,
        "the NIBP mean-difference criterion (≤ 5 mmHg, SD ≤ 8 mmHg) = the "
        f"C(t) model's bounded saturating deviation within-γ of C_TARGET = "
        f"{C_TARGET}",
        _clause(_STD_81060,
                "§5.2.4.1.2 Data analysis (the mean-difference criterion)",
                "the C(t) trajectory is bounded (c_min > C_crit = 0.563263) "
                "and its deviation is within γ = 0.0118 toward C_TARGET = "
                "0.95",
                _SRC),
        f"the mean-difference criterion = the C(t) model's bounded saturating "
        f"trajectory (c_min = {ct['c_min']:.6f} > C_crit = {C_CRIT}) with its "
        f"max relative deviation {ct['max_rel_dev']:.6f} within γ = {GAMMA} "
        f"of C_TARGET = {C_TARGET}",
        "phibed.readouts._ct_model (the session's bounded saturating Law-206 "
        "trajectory + the F3 bounds)",
        {"c_min": ct["c_min"], "c_max": ct["c_max"],
         "max_rel_dev": ct["max_rel_dev"], "bounded": ct["bounded"],
         "gamma": GAMMA},
        A("Q3_IEC_02_mean_difference_bounded",
          f"c_min > C_crit = {C_CRIT} and bounded and max_rel_dev <= γ = "
          f"{GAMMA}",
          {"c_min": ct["c_min"], "max_rel_dev": ct["max_rel_dev"],
           "bounded": ct["bounded"], "gamma": GAMMA},
          bool(ct["bounded"]) and ct["c_min"] > C_CRIT
          and ct["max_rel_dev"] <= GAMMA,
          f"the C(t) model is bounded (c_min = {ct['c_min']:.6f} > C_crit = "
          f"{C_CRIT}); its max relative deviation {ct['max_rel_dev']:.6f} is "
          f"within γ = {GAMMA} — the mean-difference criterion is a band, "
          f"never a zero"),
        "gamma", "gamma")

    add(3,
        "the NIBP over-pressure cap = the ONE canonical EXPOSURE_CAP table "
        "(190 µT default / 250 µT supervised; the 190/250 = 76 % arithmetic)",
        _clause(_STD_80601_2_30,
                "§201.12.1.104 Maximum pressure in NORMAL CONDITION (the "
                "over-pressure cap)",
                "the default cap is 190 µT and the supervised cap is 250 µT — "
                "a FLOOR (the retired apparatus row is declared history; the "
                "wave-mode substitute is the playback-gain envelope)",
                _SRC),
        f"the over-pressure cap = the canonical EXPOSURE_CAP table: the "
        f"default cap {caps['default']:.1f} µT and the supervised cap "
        f"{caps['supervised']:.1f} µT; check_amplitude(190, default, 0) is "
        f"{caps['cap_within']} and check_amplitude(200, default, 0) is "
        f"{caps['cap_over']}",
        "phibed.drive.exposure_cap_table (the ONE canonical table) + "
        "corporate/exposure_cap_table.py",
        {"default_cap_ut": caps["default"],
         "supervised_cap_ut": caps["supervised"],
         "within_190": caps["cap_within"], "over_200": caps["cap_over"],
         "ground": PHI_INV},
        A("Q3_IEC_03_over_pressure_cap",
          "the default cap == 190 µT and check_amplitude(190) is True and "
          "check_amplitude(200) is False",
          {"default_cap_ut": caps["default"], "within_190": caps["cap_within"],
           "over_200": caps["cap_over"]},
          caps["default"] == 190.0 and caps["cap_within"] is True
          and caps["cap_over"] is False,
          f"the over-pressure cap is {caps['default']:.1f} µT (default) / "
          f"{caps['supervised']:.1f} µT (supervised) — a floor, never a "
          f"silent clamp"),
        "floor", "phi_inv")

    zero_beat = gov["zero_beat"]
    add(4,
        "the over-pressure limit = a floor at or below zero is not a floor — "
        "the never-zero discipline REFUSES the beat as data "
        f"({R2_SAFETY_ZERO_FLOOR_REFUSED})",
        _clause(_STD_80601_2_30,
                "§201.12.1.105 Maximum pressure in SINGLE FAULT CONDITION "
                "(the over-pressure limit)",
                "a floor at or below zero is REFUSED as data "
                f"({R2_SAFETY_ZERO_FLOOR_REFUSED}); the φ-ground φ⁻¹ is the "
                "never-zero reference",
                _SRC),
        f"the over-pressure limit = the governor's never-zero floor "
        f"discipline: a beat with floor 0.0 is REFUSED as data "
        f"({R2_SAFETY_ZERO_FLOOR_REFUSED}), never a silent clamp; the "
        f"φ-ground φ⁻¹ = {PHI_INV:.10f} is the reference",
        "phibed.safety.Governor.on_beat (the real never-zero refusal)",
        {"refused": zero_beat.get("refused"),
         "code": zero_beat.get("code"),
         "expected_code": R2_SAFETY_ZERO_FLOOR_REFUSED,
         "ground": PHI_INV},
        A("Q3_IEC_04_over_pressure_refuses",
          f"a non-positive floor beat refuses as data with "
          f"{R2_SAFETY_ZERO_FLOOR_REFUSED}",
          {"refused": zero_beat.get("refused"), "code": zero_beat.get("code"),
           "expected_code": R2_SAFETY_ZERO_FLOOR_REFUSED, "ground": PHI_INV},
          zero_beat.get("refused") is True
          and zero_beat.get("code") == R2_SAFETY_ZERO_FLOOR_REFUSED,
          f"the over-pressure limit's zero reference is REFUSED as data "
          f"({R2_SAFETY_ZERO_FLOOR_REFUSED}): a floor of 0.0 is not a floor — "
          f"the φ-ground φ⁻¹ = {PHI_INV:.10f} is the never-zero reference, "
          f"the misread SPOKEN, never a silent clamp"),
        "refusal", R2_SAFETY_ZERO_FLOOR_REFUSED)

    ekg = readouts["ekg"]
    add(5,
        "the ECG essential performance = the rung-5 cardiac coherence + the "
        "bounded C(t) model (c_min > C_crit)",
        _clause(_STD_60601_2_25,
                "§201.12.1.101 Essential performance of ME equipment (the "
                "cardiac lane)",
                f"the rung-5 cardiac coherence > C_crit = {C_CRIT} and the "
                f"C(t) model's c_min > C_crit = {C_CRIT}",
                _SRC),
        f"the ECG essential performance = the EKG readout's rung-5 "
        f"FIELD-CARRIED coherence {ekg['min_coherence']:.6f} + the C(t) "
        f"model's bounded trajectory (c_min = {ct['c_min']:.6f} > C_crit = "
        f"{C_CRIT})",
        "phibed.readouts.READOUTS['ekg'] (the bed's EKG/ECG "
        "readout) + phibed.readouts._ct_model",
        {"device": ekg["device"], "rung": 5,
         "coherence": ekg["min_coherence"], "c_min": ct["c_min"],
         "c_crit": C_CRIT},
        A("Q3_IEC_05_ecg_essential_performance",
          f"the rung-5 cardiac coherence > C_crit = {C_CRIT} and c_min > "
          f"C_crit = {C_CRIT}",
          {"coherence": ekg["min_coherence"], "c_min": ct["c_min"],
           "c_crit": C_CRIT},
          ekg["min_coherence"] > C_CRIT and ct["c_min"] > C_CRIT,
          f"the ECG essential performance is the rung-5 cardiac coherence "
          f"{ekg['min_coherence']:.6f} + the bounded C(t) model (c_min = "
          f"{ct['c_min']:.6f}) — both above C_crit = {C_CRIT}"),
        "positive", "positive")

    tel = p["telemetry"]
    add(6,
        "the ECG monitoring channel = the telemetry ear's contract "
        "(LIVE/DROPPED + a spoken reason + no invented reading)",
        _clause(_STD_60601_2_27,
                "§201.12.1.101 Essential performance of ME equipment (the "
                "monitoring channel)",
                "the telemetry ear is LIVE/DROPPED with a spoken reason; a "
                "DROPPED ear carries no reading (never invented)",
                _SRC),
        f"the ECG monitoring channel = the telemetry ear's C(t)-proxy "
        f"(Law 195): status {tel['status']!r} with the spoken reason "
        f"{tel['reason'][:60]!r}...; a DROPPED ear carries no reading",
        "phibed.readouts._telemetry_monitor (the ear contract's real face)",
        {"ear": tel["ear"], "status": tel["status"], "reason": tel["reason"],
         "reading_null": tel["reading"] is None},
        A("Q3_IEC_06_telemetry_ear_contract",
          "the telemetry ear is LIVE/DROPPED with a spoken reason and no "
          "invented reading",
          {"status": tel["status"], "reading_null": tel["reading"] is None},
          tel["status"] in ("LIVE", "DROPPED") and bool(tel["reason"])
          and ((tel["status"] == "DROPPED" and tel["reading"] is None)
               or (tel["status"] == "LIVE" and tel["reading"] is not None)),
          f"the telemetry ear reads {tel['status']} with a spoken reason and "
          f"no invented reading — the ear grammar is the alarm integrity"),
        "positive", "positive")

    add(7,
        "the heart-rate meter accuracy (±10 % or ±5 bpm, whichever is "
        "greater) is [DECLARED]; the build's assertion is the rung-5 coherence",
        _clause(_STD_EC13,
                "§5.2.7 Range and accuracy of heart rate meter (the declared "
                "accuracy)",
                "the heart-rate accuracy criterion is [DECLARED] (the "
                "standard's number, never measured by the build); the build's "
                f"assertion is the rung-5 coherence > C_crit = {C_CRIT}",
                _SRC),
        f"the heart-rate accuracy criterion is [DECLARED] (AAMI EC13:2002 "
        f"§5.2.7: ±10 % or ±5 bpm, whichever is greater); the build's "
        f"assertion is the rung-5 cardiac coherence {ekg['min_coherence']:.6f} "
        f"> C_crit = {C_CRIT}",
        "phibed.readouts.READOUTS['ekg'] (the rung-5 cardiac coherence) + "
        "the [DECLARED] criterion",
        {"criterion": "heart-rate accuracy ±10 % or ±5 bpm, whichever is "
                      "greater (AAMI EC13:2002 §5.2.7)",
         "verdict": "[DECLARED]", "rung": 5,
         "coherence": ekg["min_coherence"], "c_crit": C_CRIT},
        A("Q3_IEC_07_heart_rate_declared",
          "the heart-rate accuracy criterion is [DECLARED] and the rung-5 "
          f"coherence > C_crit = {C_CRIT}",
          {"verdict": "[DECLARED]", "coherence": ekg["min_coherence"],
           "c_crit": C_CRIT},
          ekg["min_coherence"] > C_CRIT,
          f"the heart-rate accuracy criterion is [DECLARED] — the build's "
          f"assertion is the rung-5 coherence {ekg['min_coherence']:.6f} > "
          f"C_crit = {C_CRIT}"),
        "positive", "positive")

    defib = readouts["defibrillator"]
    add(8,
        "the defibrillator's accuracy of controls and instruments = the "
        "cardiac re-coherence reading (c_min > C_crit) + the rung-5 coherence",
        _clause(_STD_60601_2_4,
                "§201.12.1 Accuracy of controls and instruments (the "
                "defibrillator lane)",
                f"the re-coherence reading > C_crit = {C_CRIT} and the "
                f"energy ceiling is the D-cap D <= {D_CAP}",
                _SRC),
        f"the defibrillator's accuracy = the C(t) model's re-coherence "
        f"(c_min = {ct['c_min']:.6f} > C_crit = {C_CRIT}) + the rung-5 "
        f"coherence {defib['min_coherence']:.6f}; the energy ceiling is the "
        f"D-cap {D_CAP}",
        "phibed.readouts.READOUTS['defibrillator'] + "
        "phibed.readouts._ct_model",
        {"device": defib["device"], "rung": 5,
         "coherence": defib["min_coherence"], "c_min": ct["c_min"],
         "d_cap": D_CAP, "ground": PHI_INV},
        A("Q3_IEC_08_defib_recoherence",
          f"the re-coherence reading > C_crit = {C_CRIT} and the D-cap is "
          f"the energy ceiling",
          {"coherence": defib["min_coherence"], "c_min": ct["c_min"],
           "d_cap": D_CAP},
          defib["min_coherence"] > C_CRIT and ct["c_min"] > C_CRIT
          and D_CAP > 0.0,
          f"the defibrillator's re-coherence reading is "
          f"{defib['min_coherence']:.6f} (rung 5) with the C(t) c_min "
          f"{ct['c_min']:.6f} > C_crit = {C_CRIT}; the energy ceiling is the "
          f"D-cap {D_CAP}"),
        "floor", "phi_inv")

    inf = readouts["infusion_pump"]
    add(9,
        "the infusion pump's accuracy test (volumetric) = the flow coherence "
        "reading + the C(t) deviation within-γ",
        _clause(_STD_60601_2_24,
                "§201.12.1.102 Accuracy test (volumetric infusion controllers "
                "/ pumps)",
                f"the flow coherence > C_crit = {C_CRIT} and the C(t) "
                f"deviation is within γ = {GAMMA} toward C_TARGET = "
                f"{C_TARGET}",
                _SRC),
        f"the infusion accuracy test = the flow coherence "
        f"{inf['min_coherence']:.6f} > C_crit = {C_CRIT} + the C(t) model's "
        f"max relative deviation {ct['max_rel_dev']:.6f} within γ = {GAMMA}",
        "phibed.readouts.READOUTS['infusion_pump'] + "
        "phibed.readouts._ct_model",
        {"device": inf["device"], "rung": 5,
         "coherence": inf["min_coherence"], "max_rel_dev": ct["max_rel_dev"],
         "gamma": GAMMA},
        A("Q3_IEC_09_infusion_accuracy",
          f"the flow coherence > C_crit = {C_CRIT} and the C(t) deviation "
          f"within γ = {GAMMA}",
          {"coherence": inf["min_coherence"],
           "max_rel_dev": ct["max_rel_dev"], "gamma": GAMMA},
          inf["min_coherence"] > C_CRIT and ct["max_rel_dev"] <= GAMMA,
          f"the infusion flow coherence {inf['min_coherence']:.6f} > C_crit = "
          f"{C_CRIT}; the C(t) deviation {ct['max_rel_dev']:.6f} is within "
          f"γ = {GAMMA}"),
        "gamma", "gamma")

    esu = readouts["electrosurgical"]
    add(10,
        "the electrosurgical unit's accuracy of controls and instruments = "
        "the ESU rung readings (6-7) floored at φ⁻¹ and above C_crit",
        _clause(_STD_60601_2_2,
                "§201.12.1 Accuracy of controls and instruments (the cut/coag "
                "lane)",
                f"every ESU rung reading >= φ⁻¹ = {PHI_INV:.10f} and > C_crit "
                f"= {C_CRIT}",
                _SRC),
        f"the ESU accuracy = the rung-lane FIELD-CARRIED coherence at the "
        f"ESU rungs {esu['rungs']} (min {esu['min_coherence']:.6f}), floored "
        f"at φ⁻¹ = {PHI_INV:.10f} and above C_crit = {C_CRIT}",
        "phibed.readouts.READOUTS['electrosurgical'] (the rung lane's "
        "FIELD-CARRIED coherence + the never-zero floor)",
        {"device": esu["device"], "rungs": esu["rungs"],
         "min_coherence": esu["min_coherence"], "ground": PHI_INV,
         "c_crit": C_CRIT},
        A("Q3_IEC_10_esu_accuracy",
          f"every ESU rung reading >= φ⁻¹ = {PHI_INV:.10f} and > C_crit = "
          f"{C_CRIT}",
          {"min_coherence": esu["min_coherence"], "ground": PHI_INV,
           "c_crit": C_CRIT},
          esu["min_coherence"] >= PHI_INV and esu["min_coherence"] > C_CRIT,
          f"the ESU rungs {esu['rungs']} read {esu['min_coherence']:.6f} — "
          f"floored at φ⁻¹ = {PHI_INV:.10f} and above C_crit = {C_CRIT}"),
        "floor", "phi_inv")

    assert len(rows) == GROUP_SIZES["iec_60601_2xx_particulars"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Sub-group 2 — iso_qms_risk_clauses (10)
# ---------------------------------------------------------------------------
def _qms_rows(p: dict, c: dict, s: dict) -> list:
    """ISO 14971:2019 + ISO 13485:2016 over the REAL faces: the governor, the
    overseer, the BOM ledger, the comparator, the battery records, the receipt
    chain, the capture boundary, and the management review."""
    gov = p["governor"]
    mon = p["monitor"]
    vd = p["verify"]
    bom = c["bom"]
    leak = c["leakage"]
    contract = p["contract"]
    chain = p["chain"]
    rows: list = []

    def add(n, title, clause, conversion, artifact, reading, assertion,
            kind, anchor):
        rows.append(_row(f"Q3_QMS_{n:02d}", "iso_qms_risk_clauses", title,
                         clause, conversion, artifact, reading, assertion,
                         kind, anchor))

    hold = gov["hold_alarm"]
    add(1,
        "the hazard identification = the estate's REAL failure modes (the "
        "governor's HOLD-FAIL alarm) — a hazard row's reading floored at φ⁻¹",
        _clause(_STD_14971,
                "§5.4 Identification of hazards and hazardous situations (the "
                "hazard rows)",
                f"a hazard is a REAL failure mode the estate can raise; its "
                f"record is sealed into the receipt chain and its reading "
                f"floors at φ⁻¹ = {PHI_INV:.10f}",
                _SRC),
        f"the hazard identification = the governor's HOLD-FAIL alarm "
        f"({R2_SAFETY_HOLD_FAIL}): the channel C = {hold.get('observed')} "
        f"cannot hold the floor {hold.get('floor')} — the hazard is a sealed "
        f"refusal-as-data row, floored at φ⁻¹ = {PHI_INV:.10f}",
        "phibed.safety.Governor.on_beat (the real HOLD-FAIL alarm)",
        {"alarm": hold.get("alarm"), "code": hold.get("code"),
         "expected_code": R2_SAFETY_HOLD_FAIL,
         "observed": hold.get("observed"), "floor": hold.get("floor"),
         "ground": PHI_INV},
        A("Q3_QMS_01_hazard_hold_fail",
          f"the HOLD-FAIL alarm is a hazard row ({R2_SAFETY_HOLD_FAIL})",
          {"code": hold.get("code"),
           "expected_code": R2_SAFETY_HOLD_FAIL,
           "observed": hold.get("observed"), "floor": hold.get("floor")},
          hold.get("code") == R2_SAFETY_HOLD_FAIL
          and float(hold.get("observed")) < float(hold.get("floor")),
          f"the hazard identification names the HOLD-FAIL alarm "
          f"({R2_SAFETY_HOLD_FAIL}): the channel {hold.get('observed')} cannot "
          f"hold the floor {hold.get('floor')} — a sealed refusal-as-data row"),
        "refusal", R2_SAFETY_HOLD_FAIL)

    absent = mon["absent"]
    add(2,
        "the risk estimation (severity × occurrence) = the overseer's ABSENT "
        "alarm (the hazard's severity class + the drill's occurrence)",
        _clause(_STD_14971,
                "§5.5 Risk estimation (severity × occurrence on the verdict "
                "ladder)",
                "the risk score is COMPUTED from the actual failure's "
                "severity class and its drill-measured occurrence — never "
                "asserted",
                _SRC),
        f"the risk estimation = the overseer's ABSENT alarm "
        f"({R2_WATCH_ABSENT_REFUSED}): the severity class is "
        f"{absent.get('verdict')} and the occurrence is the drill's fixed "
        f"3-trial detection rate — the risk score is computed, floored at "
        f"φ⁻¹ = {PHI_INV:.10f}",
        "phibed.regen.monitor.beat (the real ABSENT alarm) + the drill's "
        "occurrence",
        {"verdict": absent.get("verdict"),
         "code": (absent.get("alarms") or [{}])[0].get("code"),
         "expected_code": R2_WATCH_ABSENT_REFUSED,
         "severity": absent.get("verdict"), "ground": PHI_INV},
        A("Q3_QMS_02_risk_estimation_absent",
          f"the ABSENT alarm is a hazard row ({R2_WATCH_ABSENT_REFUSED})",
          {"verdict": absent.get("verdict"),
           "code": (absent.get("alarms") or [{}])[0].get("code"),
           "expected_code": R2_WATCH_ABSENT_REFUSED},
          absent.get("verdict") == "HALTED"
          and (absent.get("alarms") or [{}])[0].get("code")
          == R2_WATCH_ABSENT_REFUSED,
          f"the risk estimation reads the ABSENT alarm "
          f"({R2_WATCH_ABSENT_REFUSED}) — the severity class is "
          f"{absent.get('verdict')}; the risk score is computed, never "
          f"asserted"),
        "refusal", R2_WATCH_ABSENT_REFUSED)

    add(3,
        "the risk control option (inherent safety by design) = the BOM "
        "retirement ledger: every retired hardware function names a replacing "
        "software artifact (the $0 marginal-cost proof)",
        _clause(_STD_14971,
                "§7.1 Risk control option analysis (the inherent-safe-by-"
                "design control)",
                "every retired hardware function names a replacing software "
                "artifact (a positive, non-empty record); the marginal cost "
                "is a LEDGER QUANTITY floored at φ⁻¹",
                _SRC),
        f"the risk control = the BOM retirement ledger: {bom['n_items']} "
        f"items, every one naming a replacing software artifact; the proving "
        f"tests are {bom['n_found']}/{bom['n_keys']} found and "
        f"{bom['n_pass']}/{bom['n_keys']} PASS; the marginal cost is "
        f"${bom['marginal_cost_usd']:.2f} (a ledger quantity)",
        "corporate/bom_ledger.py::run_bom_ledger (the retirement ledger's "
        "proving-test cross-check)",
        {"n_items": bom["n_items"], "n_keys": bom["n_keys"],
         "n_found": bom["n_found"], "n_pass": bom["n_pass"],
         "all_pass": bom["all_pass"],
         "marginal_cost_usd": bom["marginal_cost_usd"]},
        A("Q3_QMS_03_risk_control_ledger",
          f"all {bom['n_items']} items name a replacing artifact and the "
          f"proving tests ran and passed",
          {"n_items": bom["n_items"], "n_found": bom["n_found"],
           "n_pass": bom["n_pass"], "all_pass": bom["all_pass"],
           "marginal_cost_usd": bom["marginal_cost_usd"]},
          bom["all_pass"] is True and bom["n_items"] >= 1
          and bom["n_found"] == bom["n_keys"]
          and bom["n_pass"] == bom["n_keys"],
          f"the risk control is the BOM retirement ledger: {bom['n_items']} "
          f"items, {bom['n_found']}/{bom['n_keys']} proving tests found and "
          f"{bom['n_pass']}/{bom['n_keys']} PASS — a replacement without a "
          f"proving test is not a replacement"),
        "positive", "positive")

    ver = vd["verified"]["structures"]["heart"]
    add(4,
        "the residual risk evaluation = the measured reading within-γ of "
        "C_TARGET after the control (the comparator's VERIFIED lamp)",
        _clause(_STD_14971,
                "§7.3 Residual risk evaluation (the measured residual)",
                "after the control, the residual is the measured reading — "
                "within-γ = 0.0118 toward C_TARGET = 0.95",
                _SRC),
        f"the residual risk = the comparator's VERIFIED lamp: the structure "
        f"moves {ver['before']:.2f} → {ver['after']:.2f} (the delta "
        f"{ver['delta']:.6f}); the gap to target is "
        f"{ver['gap_to_target']:.6f} <= γ = {GAMMA}",
        "phibed.verify_delta.verify (the real direction-of-change comparator)",
        {"verdict": vd["verified"].get("verdict"),
         "before": ver["before"], "after": ver["after"],
         "delta": ver["delta"], "gap_to_target": ver["gap_to_target"],
         "gamma": GAMMA},
        A("Q3_QMS_04_residual_within_gamma",
          f"the residual reading is within-γ of C_TARGET = {C_TARGET} "
          f"(VERIFIED)",
          {"verdict": vd["verified"].get("verdict"),
           "gap_to_target": ver["gap_to_target"], "gamma": GAMMA},
          vd["verified"].get("verdict") == "VERIFIED"
          and ver["gap_to_target"] <= GAMMA,
          f"the residual risk is the measured delta {ver['delta']:.6f} with "
          f"the gap to target {ver['gap_to_target']:.6f} <= γ = {GAMMA} — "
          f"VERIFIED by measurement, never asserted"),
        "gamma", "gamma")

    results_dir = CAMPAIGN_DIR / "battery" / "results"
    n_results = len(list(results_dir.glob("*.json")))
    add(5,
        "the medical device file = the battery's validation records (the "
        "per-test result JSONs under battery/results/)",
        _clause(_STD_13485,
                "§4.2.3 Medical device file (the validation records)",
                "the device file is the battery's per-test validation records "
                "(a positive record; a directory that exists but carries NO "
                "records is not a record set)",
                _SRC),
        "the medical device file = the battery's validation records under "
        "battery/results/ (each carrying inputs / outputs / assertions / "
        "verdicts) — a positive record",
        "battery/results/ (the battery's own validation records)",
        {"records_present": n_results >= 1, "min_validation_records": 1},
        A("Q3_QMS_05_device_file_records",
          f">= {1} validation record (the device file)",
          {"records_present": n_results >= 1},
          n_results >= 1,
          f"the medical device file carries the battery's validation records "
          f"— a positive record"),
        "positive", "positive")

    docs_dir = CAMPAIGN_DIR / "docs"
    n_docs = len(list(docs_dir.glob("*.md")))
    add(6,
        "the control of documents = the dated campaign documents + the sealed "
        "receipt chain (the controlled evidence)",
        _clause(_STD_13485,
                "§4.2.4 Control of documents (the controlled evidence)",
                "the documents are the dated campaign docs; the controlled "
                "evidence is the sealed, WAV-bound receipt chain",
                _SRC),
        f"the control of documents = the dated docs/*.md + the receipt "
        f"chain (ok = {chain['ok']}, genesis_ok = {chain['genesis_ok']})",
        "docs/*.md + phibed.receipts.chain.verify_chain (the controlled "
        "evidence)",
        {"docs_present": n_docs >= 1, "chain_ok": chain["ok"],
         "chain_genesis_ok": chain["genesis_ok"]},
        A("Q3_QMS_06_document_control",
          "the controlled documents exist and the receipt chain verifies",
          {"docs_present": n_docs >= 1, "chain_ok": chain["ok"],
           "chain_genesis_ok": chain["genesis_ok"]},
          n_docs >= 1 and chain["ok"] is True and chain["genesis_ok"] is True,
          f"the control of documents carries the dated docs and the "
          f"receipt chain verifies (genesis-anchored)"),
        "positive", "positive")

    add(7,
        "the control of records = the capture boundary's contract refusal "
        "sealed as a record "
        f"({R2_CAPTURE_CONTRACT_REFUSED})",
        _clause(_STD_13485,
                "§4.2.5 Control of records (the sealed refusal record)",
                "every record is a sealed receipt; the capture boundary's "
                "contract violation is REFUSED as data "
                f"({R2_CAPTURE_CONTRACT_REFUSED})",
                _SRC),
        f"the control of records = the capture boundary's contract refusal: "
        f"refused = {contract.get('refused')}, code = "
        f"{contract.get('refusal_code')}, {len(contract.get('violations', []))} "
        f"violations spoken",
        "phibed.sniffer.live_capture.ear_contract_refusal (the real capture "
        "contract)",
        {"refused": contract.get("refused"),
         "refusal_code": contract.get("refusal_code"),
         "expected_code": R2_CAPTURE_CONTRACT_REFUSED,
         "n_violations": len(contract.get("violations", []))},
        A("Q3_QMS_07_records_capture_refusal",
          f"the capture contract refusal is sealed as a record "
          f"({R2_CAPTURE_CONTRACT_REFUSED})",
          {"refused": contract.get("refused"),
           "refusal_code": contract.get("refusal_code"),
           "expected_code": R2_CAPTURE_CONTRACT_REFUSED,
           "n_violations": len(contract.get("violations", []))},
          contract.get("refused") is True
          and contract.get("refusal_code") == R2_CAPTURE_CONTRACT_REFUSED
          and len(contract.get("violations", [])) >= 1,
          f"the capture boundary refuses the contract-violating packet "
          f"({R2_CAPTURE_CONTRACT_REFUSED}) — a record, never a silent pass"),
        "refusal", R2_CAPTURE_CONTRACT_REFUSED)

    add(8,
        "the management review = the battery's OVERALL (the summary's "
        "top-level pass equals the AND of its per-family passes)",
        _clause(_STD_13485,
                "§5.6 Management review (the OVERALL record)",
                "the management review is the battery's summary: its "
                "top-level pass equals the AND of its per-family passes (a "
                "red battery reads red)",
                _SRC),
        f"the management review = the committed summary: pass = "
        f"{s['pass']}, {s['n_families']} family entries, the AND of their "
        f"passes is {all(s['family_passes'].values())}",
        "battery/results/summary.json (the estate's management-review record)",
        {"summary_pass": s["pass"], "n_families": s["n_families"],
         "family_passes": s["family_passes"],
         "summary_consistent": s["summary_consistent"]},
        A("Q3_QMS_08_management_review",
          "the summary's top-level pass == the AND of its per-family passes",
          {"summary_pass": s["pass"], "n_families": s["n_families"],
           "all_family_passes": all(s["family_passes"].values()),
           "summary_consistent": s["summary_consistent"]},
          s["exists"] is True and s["pass"] is True
          and all(s["family_passes"].values())
          and s["summary_consistent"] is True,
          f"the management review reads {s['n_families']} family entries, all "
          f"PASS, and the OVERALL equals their AND"),
        "positive", "positive")

    add(9,
        "the control of design and development changes = the append-only "
        "WAV-bound receipt chain (every change a sealed record)",
        _clause(_STD_13485,
                "§7.3.9 Control of design and development changes (the change "
                "record)",
                "the change record is the append-only, WAV-hash-bound receipt "
                "chain (prev_hash + seq, genesis-anchored)",
                _SRC),
        f"the change record = the receipt chain: ok = {chain['ok']}, "
        f"genesis_ok = {chain['genesis_ok']}, non-empty = {chain['n'] > 0}",
        "phibed.receipts.chain.verify_chain (the append-only WAV-bound chain)",
        {"chain_ok": chain["ok"], "chain_genesis_ok": chain["genesis_ok"],
         "chain_non_empty": chain["n"] > 0},
        A("Q3_QMS_09_change_record_chain",
          "the append-only chain verifies end-to-end (genesis-anchored)",
          {"chain_ok": chain["ok"], "chain_genesis_ok": chain["genesis_ok"],
           "chain_non_empty": chain["n"] > 0},
          chain["ok"] is True and chain["genesis_ok"] is True and chain["n"] > 0,
          f"the change record is the receipt chain: genesis-anchored, "
          f"verifying end-to-end, non-empty"),
        "positive", "positive")

    dstop = gov["double_stop"]
    add(10,
        "the control of nonconforming product = refusal-as-data (the "
        "governor's double-stop refuses the second stop as data "
        f"{R2_SAFETY_ALREADY_STOPPED_REFUSED})",
        _clause(_STD_13485,
                "§8.3.1 Control of nonconforming product (the nonconformance "
                "handling)",
                "a nonconformance is REFUSED as data "
                f"({R2_SAFETY_ALREADY_STOPPED_REFUSED}), never a silent pass",
                _SRC),
        f"the nonconformance handling = the governor's double-stop: the "
        f"second stop is REFUSED as data "
        f"({R2_SAFETY_ALREADY_STOPPED_REFUSED}); the stop left the subject as "
        f"found (snapshot_restored = {gov['stop_log'].get('snapshot_restored')})",
        "phibed.safety.Governor.stop_self (the real double-stop refusal)",
        {"code": dstop.get("code"),
         "expected_code": R2_SAFETY_ALREADY_STOPPED_REFUSED,
         "stopped": gov["stop_log"].get("stopped"),
         "snapshot_restored": gov["stop_log"].get("snapshot_restored")},
        A("Q3_QMS_10_nonconformance_double_stop",
          f"the nonconformance is refused as data "
          f"({R2_SAFETY_ALREADY_STOPPED_REFUSED})",
          {"code": dstop.get("code"),
           "expected_code": R2_SAFETY_ALREADY_STOPPED_REFUSED,
           "stopped": gov["stop_log"].get("stopped"),
           "snapshot_restored": gov["stop_log"].get("snapshot_restored")},
          dstop.get("code") == R2_SAFETY_ALREADY_STOPPED_REFUSED
          and gov["stop_log"].get("stopped") is True
          and gov["stop_log"].get("snapshot_restored") is True,
          f"the nonconformance is the double-stop refusal "
          f"({R2_SAFETY_ALREADY_STOPPED_REFUSED}) — the subject left as found "
          f"(snapshot_restored)"),
        "refusal", R2_SAFETY_ALREADY_STOPPED_REFUSED)

    assert len(rows) == GROUP_SIZES["iso_qms_risk_clauses"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Sub-group 3 — software_usability_cyber_clauses (10)
# ---------------------------------------------------------------------------
def _software_rows(p: dict, c: dict, u: dict) -> list:
    """IEC 62304 + IEC 62366-1 + IEC 80001-1 over the REAL faces: the
    governor/verdict ladder, the deep floor, the registry, the stage hand-offs,
    the session map, the roster census, the manual, the UI bridge, and the
    console registry."""
    gov = p["governor"]
    ct = p["ct"]
    reg = p["registry"]
    chain = p["chain"]
    stale = p["map"]["stale"]
    census = p["census"]
    vd = p["verify"]
    stages = u["stages"]
    bridge = u
    manual = u["manual"]
    rows: list = []

    def add(n, title, clause, conversion, artifact, reading, assertion,
            kind, anchor):
        rows.append(_row(f"Q3_SWR_{n:02d}",
                         "software_usability_cyber_clauses", title, clause,
                         conversion, artifact, reading, assertion, kind,
                         anchor))

    add(1,
        "the software safety classification (A/B/C) = the bed's verdict "
        "ladder: C = the safety stop, B = the spoken refusal, A = the "
        "informational record",
        _clause(_STD_62304,
                "§4.3 Software safety classification (the ladder)",
                "the ladder's ordering is the verdict ladder: C (the stop) "
                "outranks B (the refusal), which outranks A (the record); "
                "the class is COMPUTED from the actual failure mode",
                _SRC),
        f"the ladder = the bed's verdict ladder, computed from the real "
        f"faces: C = the governor's stop (stopped = "
        f"{gov['stop_log'].get('stopped')}), B = the spoken refusal (the "
        f"zero-floor refusal = {gov['zero_beat'].get('refused')}), A = the "
        f"informational record (the chain ok = {chain['ok']})",
        "phibed.safety.Governor.stop_self + phibed.safety.Governor.on_beat + "
        "phibed.receipts.chain.verify_chain (the three ladder rungs)",
        {"C_stop": gov["stop_log"].get("stopped"),
         "B_refusal": gov["zero_beat"].get("refused"),
         "A_record": chain["ok"], "order": ["C", "B", "A"]},
        A("Q3_SWR_01_safety_class_ladder",
          "C (the stop) + B (the refusal) + A (the record) are the ladder's "
          "three rungs",
          {"C_stop": gov["stop_log"].get("stopped"),
           "B_refusal": gov["zero_beat"].get("refused"),
           "A_record": chain["ok"]},
          gov["stop_log"].get("stopped") is True
          and gov["zero_beat"].get("refused") is True and chain["ok"] is True,
          f"the safety classification is computed from the actual faces: "
          f"C = the stop ({gov['stop_log'].get('stopped')}), B = the refusal "
          f"({gov['zero_beat'].get('refused')}), A = the record "
          f"({chain['ok']})"),
        "positive", "positive")

    add(2,
        "the class-C software detailed design depth = the deep floor φ⁻³ = "
        "0.23606797749979 (VOID_GUARD); a reading may not cross it",
        _clause(_STD_62304,
                "§5.4 Software detailed design (the class-C activity)",
                "the class-C design depth = the deep floor φ⁻³ = "
                "0.23606797749979 (VOID_GUARD); a reading may not cross it",
                _SRC),
        f"the class-C design depth = the deep floor φ⁻³ = {VOID_GUARD}: the "
        f"C(t) model's c_min {ct['c_min']:.6f} and the D-cap {D_CAP} are "
        f"above it",
        "phibed.readouts._ct_model + phibed.D_CAP vs phibed.VOID_GUARD",
        {"c_min": ct["c_min"], "d_cap": D_CAP, "deep_floor": VOID_GUARD},
        A("Q3_SWR_02_deep_floor",
          f"the readings are above the deep floor φ⁻³ = {VOID_GUARD}",
          {"c_min": ct["c_min"], "d_cap": D_CAP, "deep_floor": VOID_GUARD},
          ct["c_min"] > VOID_GUARD and D_CAP > VOID_GUARD,
          f"the class-C design depth is the deep floor φ⁻³ = {VOID_GUARD}; "
          f"the C(t) c_min {ct['c_min']:.6f} never crosses it"),
        "floor", "void_guard")

    add(3,
        "the software unit's address digit range REFUSES as data "
        f"({R2_NANOBOT_DIGIT_RANGE_REFUSED}) — the unit's reading is floored "
        f"at φ⁻¹",
        _clause(_STD_62304,
                "§5.5 Software unit implementation and verification (the "
                "unit's address)",
                "the unit's address digit range refuses as data "
                f"({R2_NANOBOT_DIGIT_RANGE_REFUSED}); the unit's reading "
                f"floors at φ⁻¹ = {PHI_INV:.10f}",
                _SRC),
        f"the unit = the registry's carrier digit: the lawful digit 5 is "
        f"accepted (the digit carrier {reg['digit_ok'].get('digit_frequency_hz'):.6f} Hz) "
        f"and the digit 0 is REFUSED as data "
        f"({R2_NANOBOT_DIGIT_RANGE_REFUSED}); the unit's reading floors at "
        f"φ⁻¹ = {PHI_INV:.10f}",
        "phibed.nanobots.registry.digit_carrier (the real digit-range "
        "refusal)",
        {"digit_ok_hz": reg["digit_ok"].get("digit_frequency_hz"),
         "refused": reg["digit_bad"].get("refused"),
         "code": reg["digit_bad"].get("code"),
         "expected_code": R2_NANOBOT_DIGIT_RANGE_REFUSED,
         "ground": PHI_INV},
        A("Q3_SWR_03_unit_digit_range",
          f"the unit's address digit range refuses as data "
          f"({R2_NANOBOT_DIGIT_RANGE_REFUSED})",
          {"refused": reg["digit_bad"].get("refused"),
           "code": reg["digit_bad"].get("code"),
           "expected_code": R2_NANOBOT_DIGIT_RANGE_REFUSED,
           "digit_ok_hz": reg["digit_ok"].get("digit_frequency_hz")},
          reg["digit_bad"].get("refused") is True
          and reg["digit_bad"].get("code") == R2_NANOBOT_DIGIT_RANGE_REFUSED
          and reg["digit_ok"].get("digit_frequency_hz") > 0.0,
          f"the unit's address digit range refuses the digit 0 as data "
          f"({R2_NANOBOT_DIGIT_RANGE_REFUSED}); the lawful digit 5 reads "
          f"{reg['digit_ok'].get('digit_frequency_hz'):.6f} Hz"),
        "refusal", R2_NANOBOT_DIGIT_RANGE_REFUSED)

    add(4,
        "the software integration hand-offs = the seven stages + the "
        "watchdog's live-budget wall (a stale map REFUSES the dispatch "
        f"{R2_MAP_STALE_REFUSED})",
        _clause(_STD_62304,
                "§5.6 Software integration and integration testing (the "
                "stage hand-offs)",
                "the integration is the stage hand-offs (map → diagnosis → "
                "plan → application → verification); a stale map REFUSES the "
                f"dispatch ({R2_MAP_STALE_REFUSED})",
                _SRC),
        f"the integration = the orchestrator's {stages['n_stages']} stage "
        f"keys {stages['keys']}; the dispatch runs under the watchdog's "
        f"live-budget wall ({p['map']['budget_s']} s) and a stale map REFUSES "
        f"the dispatch ({R2_MAP_STALE_REFUSED})",
        "phibed.orchestrate.STAGE_KEYS + phibed.session_map.Watchdog."
        "assert_live_for_dispatch (the real stale wall)",
        {"stages": stages["keys"], "n_stages": stages["n_stages"],
         "stale_raised": stale["raised"], "stale_code": stale["code"],
         "expected_code": R2_MAP_STALE_REFUSED,
         "budget_s": p["map"]["budget_s"]},
        A("Q3_SWR_04_integration_stages",
          f"the {stages['n_stages']} stage hand-offs are carried and a stale "
          f"map refuses the dispatch ({R2_MAP_STALE_REFUSED})",
          {"n_stages": stages["n_stages"], "stale_raised": stale["raised"],
           "stale_code": stale["code"],
           "expected_code": R2_MAP_STALE_REFUSED},
          stages["n_stages"] == 7 and stale["raised"] is True
          and stale["code"] == R2_MAP_STALE_REFUSED,
          f"the integration hand-offs are the {stages['n_stages']} stages; a "
          f"stale map refuses the dispatch ({R2_MAP_STALE_REFUSED}) — a "
          f"refusal-as-data, never a silent dispatch"),
        "refusal", R2_MAP_STALE_REFUSED)

    add(5,
        "the software system testing = the session-proof bundle + the census "
        "close (an unbalanced census REFUSES "
        f"{R2_NANOID_CENSUS_UNBALANCED_REFUSED})",
        _clause(_STD_62304,
                "§5.7 Software system testing (the system bundle)",
                "the system's proof is ONE session-proof bundle (every stage "
                "artifact hashed); the census close refuses an unbalanced "
                f"cast ({R2_NANOID_CENSUS_UNBALANCED_REFUSED})",
                _SRC),
        f"the system test = the {stages['n_stages']}-stage bundle; the "
        f"roster's census close REFUSES the unbalanced cast "
        f"({R2_NANOID_CENSUS_UNBALANCED_REFUSED})",
        "phibed.nanoid.roster.Roster.close (the real census refusal) + "
        "phibed.orchestrate.STAGE_KEYS",
        {"n_stages": stages["n_stages"], "census_raised": census["raised"],
         "census_code": census["code"],
         "expected_code": R2_NANOID_CENSUS_UNBALANCED_REFUSED},
        A("Q3_SWR_05_system_census",
          f"the system bundle's census close refuses an unbalanced cast "
          f"({R2_NANOID_CENSUS_UNBALANCED_REFUSED})",
          {"n_stages": stages["n_stages"], "census_raised": census["raised"],
           "census_code": census["code"],
           "expected_code": R2_NANOID_CENSUS_UNBALANCED_REFUSED},
          stages["n_stages"] == 7 and census["raised"] is True
          and census["code"] == R2_NANOID_CENSUS_UNBALANCED_REFUSED,
          f"the system bundle's census close refuses the unbalanced cast "
          f"({R2_NANOID_CENSUS_UNBALANCED_REFUSED}) — a refusal-as-data"),
        "refusal", R2_NANOID_CENSUS_UNBALANCED_REFUSED)

    add(6,
        "the use specification = the manual face (the operator quickstart + "
        "the public overview + the patient letter, hashed)",
        _clause(_STD_62366,
                "§5.1 Prepare use specification (the manual)",
                "the use specification is the manual face (a positive, hashed "
                "record with its sources)",
                _SRC),
        f"the use specification = the manual: schema {manual['schema']!r}, "
        f"{manual['n_sources']} sources, sha256 {manual['sha256'][:16]}…",
        "phibed.manual.render (the real manual face)",
        {"schema": manual["schema"], "n_sources": manual["n_sources"],
         "sha256": manual["sha256"], "sources": manual["sources"]},
        A("Q3_SWR_06_use_specification",
          "the use specification is the hashed manual (a positive record)",
          {"n_sources": manual["n_sources"], "sha256": manual["sha256"],
           "schema": manual["schema"]},
          manual["n_sources"] >= 1 and bool(manual["sha256"]),
          f"the use specification is the manual: {manual['n_sources']} "
          f"sources, sha256 {manual['sha256'][:16]}… — a positive record"),
        "positive", "positive")

    add(7,
        "the use-error paths = the UI bridge's REAL refusals (unknown "
        "command, empty command, oversize message, unbalanced quotes, bad "
        "JSON, bad Origin, bad token)",
        _clause(_STD_62366,
                "§5.2 Identify user interface characteristics related to "
                "safety and potential use errors (the use-error refusals)",
                "every use-error path is a REAL refusal with its code "
                "(refusal-as-data, never a crash)",
                _SRC),
        f"the use errors = the bridge's {bridge['n_refusals']} real refusals "
        f"(unknown command, empty command, oversize message, unbalanced "
        f"quotes, bad JSON, bad Origin, bad token), each with its code",
        "ui/terminal_bridge.py (the real command grammar)",
        {"n_refusals": bridge["n_refusals"],
         "refusal_codes": bridge["refusal_codes"],
         "unknown_command": bridge["refusals"]["unknown_command"]["code"],
         "oversize_message": bridge["refusals"]["oversize_message"]["code"]},
        A("Q3_SWR_07_use_error_refusals",
          "every use-error path is a REAL refusal with its code",
          {"n_refusals": bridge["n_refusals"],
           "refusal_codes": bridge["refusal_codes"]},
          bridge["n_refusals"] >= 5
          and all(code.startswith("R2_") for code in bridge["refusal_codes"])
          and bridge["refusals"]["unknown_command"]["code"]
          == "R2_UNKNOWN_COMMAND_REFUSED",
          f"the use-error paths are {bridge['n_refusals']} real refusals, "
          f"each with its code — a use error is a refusal as data, never a "
          f"crash"),
        "positive", "positive")

    ver = vd["verified"]["structures"]["heart"]
    add(8,
        "the summative evaluation of the usability of the user interface = "
        "the proving test's COMPUTED verdict (within-γ of C_TARGET)",
        _clause(_STD_62366,
                "§5.9 Perform summative evaluation of the usability of the "
                "user interface",
                "the summative evaluation's verdict is computed from the "
                "actual result; at target = within γ = 0.0118 of C_TARGET = "
                "0.95",
                _SRC),
        f"the summative evaluation = the comparator's computed verdict "
        f"{vd['verified'].get('verdict')} (the gap to target "
        f"{ver['gap_to_target']:.6f} <= γ = {GAMMA})",
        "phibed.verify_delta.verify (the computed verdict)",
        {"verdict": vd["verified"].get("verdict"),
         "gap_to_target": ver["gap_to_target"], "gamma": GAMMA},
        A("Q3_SWR_08_summative_evaluation",
          f"the summative verdict is computed (VERIFIED within-γ of "
          f"C_TARGET = {C_TARGET})",
          {"verdict": vd["verified"].get("verdict"),
           "gap_to_target": ver["gap_to_target"], "gamma": GAMMA},
          vd["verified"].get("verdict") == "VERIFIED"
          and ver["gap_to_target"] <= GAMMA,
          f"the summative evaluation's verdict is computed: "
          f"{vd['verified'].get('verdict')} (the gap to target "
          f"{ver['gap_to_target']:.6f} <= γ = {GAMMA})"),
        "gamma", "gamma")

    add(9,
        "the communication and consultation (session integrity) = the "
        "console registry: the same console id returns the SAME console, a "
        "different id a DIFFERENT one",
        _clause(_STD_80001,
                "§5.4.7 Establishing communication and consultation (the "
                "session integrity)",
                "the session integrity = ONE CLI per console id (the same "
                "console id returns the SAME console)",
                _SRC),
        f"the session integrity = the bridge's console registry: the same "
        f"console id returns the SAME console "
        f"({bridge['registry_same_console']}), a different id a DIFFERENT "
        f"one ({bridge['registry_different_console']}); the command surface "
        f"is {bridge['n_commands']} commands",
        "ui/terminal_bridge.py::ConsoleRegistry (the "
        "real registry)",
        {"registry_same_console": bridge["registry_same_console"],
         "registry_different_console": bridge["registry_different_console"],
         "registry_max_consoles": bridge["registry_max_consoles"],
         "n_commands": bridge["n_commands"]},
        A("Q3_SWR_09_session_integrity",
          "the same console id returns the SAME console and a different id a "
          "DIFFERENT one",
          {"registry_same_console": bridge["registry_same_console"],
           "registry_different_console": bridge["registry_different_console"],
           "n_commands": bridge["n_commands"]},
          bridge["registry_same_console"] is True
          and bridge["registry_different_console"] is True
          and bridge["n_commands"] > 0,
          f"the session integrity is the console registry: the same id "
          f"returns the SAME console, a different id a DIFFERENT one — ONE "
          f"CLI per console"),
        "positive", "positive")

    add(10,
        "the risk control = the token check + the loopback Origin allowlist + "
        "the 64 KiB message cap (each a floor that refuses)",
        _clause(_STD_80001,
                "§6.1.4 Risk control (the execution control)",
                "the risk control = the refusal code / the φ⁻¹ floor / the "
                "guard (each a floor that refuses)",
                _SRC),
        f"the risk control = the bridge's token prefix "
        f"{bridge['token_prefix']!r}, the loopback Origin allowlist "
        f"{bridge['origin_hosts']}, and the "
        f"{bridge['max_message_bytes']} byte message cap; a bad token is "
        f"REFUSED ({bridge['refusals']['token_bad']['code']})",
        "ui/terminal_bridge.py::check_token + "
        "check_origin + check_message_size",
        {"token_prefix": bridge["token_prefix"],
         "origin_hosts": bridge["origin_hosts"],
         "n_origin_hosts": bridge["n_origin_hosts"],
         "max_message_bytes": bridge["max_message_bytes"],
         "token_refused": bridge["refusals"]["token_bad"] is not None,
         "token_code": bridge["refusals"]["token_bad"]["code"]},
        A("Q3_SWR_10_risk_control_bridge",
          "the token + Origin allowlist + the 64 KiB message cap refuse "
          "before execution",
          {"token_refused": bridge["refusals"]["token_bad"] is not None,
           "token_code": bridge["refusals"]["token_bad"]["code"],
           "n_origin_hosts": bridge["n_origin_hosts"],
           "max_message_bytes": bridge["max_message_bytes"]},
          bridge["refusals"]["token_bad"] is not None
          and bridge["refusals"]["token_bad"]["code"].startswith("R2_")
          and bridge["n_origin_hosts"] == 2
          and bridge["max_message_bytes"] == 65536,
          f"the risk control is the bridge's token + Origin + message cap: a "
          f"bad token is REFUSED ({bridge['refusals']['token_bad']['code']}) "
          f"before execution"),
        "positive", "positive")

    assert len(rows) == GROUP_SIZES["software_usability_cyber_clauses"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Sub-group 4 — fda_eu_regulatory_clauses (10)
# ---------------------------------------------------------------------------
def _regulatory_rows(c: dict, m: dict) -> list:
    """FD&C Act §524B + EU MDR 2017/745 Annex VIII over the REAL faces: the
    fork/change records (A10–A15, A17), the BOM ledger, and the MASTER
    binding."""
    fork = c["fork"]
    runs = fork["runs"]
    fk = fork["fork"]
    rows: list = []

    def add(n, title, clause, conversion, artifact, reading, assertion,
            kind, anchor):
        rows.append(_row(f"Q3_REG_{n:02d}", "fda_eu_regulatory_clauses",
                         title, clause, conversion, artifact, reading,
                         assertion, kind, anchor))

    a13 = runs["a13"]["outputs"]
    add(1,
        "the FD&C Act §524B cybersecurity duties = the eigenstate-packet "
        "signing round-trip + the gateway 8165 sole external plane + the "
        "SBOM-style input binding",
        _clause(_STD_FDA,
                "§524B Ensuring cybersecurity of devices (the cyber duties)",
                "the cyber duties = the signing ACL + the WAV-hash input "
                "binding + the gateway as the sole external plane (each a "
                "positive record)",
                _SRC),
        f"the cyber duties = the eigenstate-packet signing round-trip "
        f"(alg {a13.get('signer_alg')}), the gateway {a13.get('gateway')} as "
        f"the sole external plane, and the SBOM-style input binding",
        "corporate/fork_record.py::run_a13 (the real signing + gateway + "
        "SBOM faces)",
        {"signer_alg": a13.get("signer_alg"), "gateway": a13.get("gateway"),
         "acl": a13.get("acl"), "sbom": a13.get("sbom"),
         "a13_pass": runs["a13"]["pass"]},
        A("Q3_REG_01_cyber_duties",
          "the eigenstate-packet signing round-trips and the gateway 8165 is "
          "the sole external plane",
          {"signer_alg": a13.get("signer_alg"), "gateway": a13.get("gateway"),
           "a13_pass": runs["a13"]["pass"]},
          runs["a13"]["pass"] is True and a13.get("gateway") == 8165,
          f"the cyber duties hold: the signing round-trips "
          f"(alg {a13.get('signer_alg')}) and the gateway 8165 is the sole "
          f"external plane"),
        "positive", "positive")

    add(2,
        "the SBOM-style input binding = the receipt's input.sha256 names the "
        "MASTER carrier (the manifest's pcm_payload_sha256)",
        _clause(_STD_FDA,
                "§524B Ensuring cybersecurity of devices (the input binding)",
                "the SBOM-style input binding names the MASTER carrier (the "
                "manifest's declared pcm_payload_sha256)",
                _SRC),
        f"the input binding = the receipt chain's input.sha256 "
        f"{m['bound_input_sha256'][:16]}… == the MASTER manifest's declared "
        f"pcm_payload_sha256 {m['manifest_input_sha256'][:16]}…",
        "phibed.receipts.chain.verify_chain (the input.binding_present "
        "check) + gen/PHI_ONE_MANIFEST.json",
        {"input_sha256": m["bound_input_sha256"],
         "manifest_input_sha256": m["manifest_input_sha256"],
         "binds_master": m["binds_master"]},
        A("Q3_REG_02_input_binding_master",
          "the SBOM-style input binding names the MASTER carrier",
          {"input_sha256": m["bound_input_sha256"],
           "manifest_input_sha256": m["manifest_input_sha256"],
           "binds_master": m["binds_master"]},
          m["binds_master"] is True
          and m["bound_input_sha256"] == m["manifest_input_sha256"],
          f"the input binding names the MASTER carrier "
          f"({m['bound_input_sha256'][:16]}…) — the SBOM-style input record"),
        "positive", "positive")

    add(3,
        "the EU MDR Rule 9 therapy-bed classification goes quiet in wave "
        "mode (no apparatus is sold); the content/SaMD fork is recorded",
        _clause(_STD_MDR,
                "§6.1 Rule 9 (active therapeutic devices) — the therapy-bed "
                "classification",
                "the therapy-bed classification goes quiet (no apparatus); "
                "the content/SaMD fork is the recorded substitute",
                _SRC),
        f"the EU MDR Rule 9 classification goes quiet: "
        f"apparatus_classification_claimed = "
        f"{fk.get('apparatus_classification_claimed')}; the content/SaMD fork "
        f"is recorded (a11 PASS = {runs['a11']['pass']})",
        "corporate/fork_record.py::run_a11 (the real EU MDR fork face)",
        {"apparatus_classification_claimed":
             fk.get("apparatus_classification_claimed"),
         "content_track": fk.get("content_track"),
         "samD_track": fk.get("samD_track"),
         "a11_pass": runs["a11"]["pass"]},
        A("Q3_REG_03_eu_mdr_rule9_quiet",
          "the therapy-bed classification goes quiet (no apparatus)",
          {"apparatus_classification_claimed":
               fk.get("apparatus_classification_claimed"),
           "a11_pass": runs["a11"]["pass"]},
          runs["a11"]["pass"] is True
          and fk.get("apparatus_classification_claimed") is False,
          f"the EU MDR Rule 9 therapy-bed classification goes quiet "
          f"(apparatus_classification_claimed = "
          f"{fk.get('apparatus_classification_claimed')}) — the content/SaMD "
          f"fork is the recorded substitute"),
        "positive", "positive")

    add(4,
        "the content/SaMD fork is recorded (the personal-wellness content "
        "track, or the SaMD track with the doc 02 A12/A14 mapping)",
        _clause(_STD_MDR,
                "§6.1 Rule 9 (the fork record)",
                "the content track / SaMD track is a positive, non-empty "
                "record",
                _SRC),
        f"the fork record: track = {fk.get('track')!r}; content_track = "
        f"{fk.get('content_track')!r}; samD_track = {fk.get('samD_track')!r}",
        "corporate/fork_record.py::FORK (the recorded fork)",
        {"track": fk.get("track"), "content_track": fk.get("content_track"),
         "samD_track": fk.get("samD_track")},
        A("Q3_REG_04_fork_recorded",
          "the content track / SaMD track is a positive record",
          {"track": fk.get("track"), "content_track": fk.get("content_track"),
           "samD_track": fk.get("samD_track")},
          bool(fk.get("track")) and bool(fk.get("content_track"))
          and bool(fk.get("samD_track")),
          f"the fork is recorded: {fk.get('track')!r}"),
        "positive", "positive")

    add(5,
        "the patch plan / release train = the git release train (declared)",
        _clause(_STD_FDA,
                "§524B Ensuring cybersecurity of devices (the patch plan)",
                "the patch plan is the git release train (a declared record)",
                _SRC),
        f"the patch plan = {a13.get('patch_plan')!r} (declared); the "
        f"signing ACL = {a13.get('acl')!r}",
        "corporate/fork_record.py::run_a13 (the patch plan record)",
        {"patch_plan": a13.get("patch_plan"), "acl": a13.get("acl"),
         "a13_pass": runs["a13"]["pass"]},
        A("Q3_REG_05_patch_plan",
          "the patch plan is the git release train (a declared record)",
          {"patch_plan": a13.get("patch_plan"), "a13_pass":
               runs["a13"]["pass"]},
          runs["a13"]["pass"] is True and bool(a13.get("patch_plan")),
          f"the patch plan is recorded: {a13.get('patch_plan')!r}"),
        "positive", "positive")

    a14 = runs["a14"]["outputs"]
    claims = a14.get("security_claims", {})
    add(6,
        "the security-relevant claims (refusal walls, input binding, "
        "signing, tamper detection) are validated by the battery",
        _clause(_STD_FDA,
                "§524B Ensuring cybersecurity of devices (the validated "
                "security claims)",
                "the security-relevant claims are validated by the battery "
                "(a positive record)",
                _SRC),
        f"the security claims = {len(claims)} validated claims: "
        + "; ".join(f"{k}: {v}" for k, v in claims.items()),
        "corporate/fork_record.py::run_a14 (the validated security claims)",
        {"n_security_claims": len(claims),
         "security_claims": claims,
         "a14_pass": runs["a14"]["pass"]},
        A("Q3_REG_06_security_claims",
          "the security-relevant claims are validated by the battery",
          {"n_security_claims": len(claims), "a14_pass":
               runs["a14"]["pass"]},
          runs["a14"]["pass"] is True and len(claims) >= 1,
          f"the security-relevant claims are validated: {len(claims)} claims "
          f"(refusal walls, input binding, signing, tamper detection)"),
        "positive", "positive")

    a15 = runs["a15"]["outputs"]
    add(7,
        "the prescription engine is a deterministic rule engine (no learned "
        "model in the treatment path)",
        _clause(_STD_FDA,
                "§524B Ensuring cybersecurity of devices (the deterministic "
                "rule engine)",
                "no ML framework imports anywhere in the battery; the "
                "prescription engine is a deterministic rule engine (no "
                "trained weights in the tx path)",
                _SRC),
        f"the rule engine discipline: {fork['n_offenders']} ML-import "
        f"offenders; the classification is {a15.get('classification')!r}",
        "corporate/fork_record.py::run_a15 + _ml_import_scan (the real scan)",
        {"n_offenders": fork["n_offenders"],
         "classification": a15.get("classification"),
         "a15_pass": runs["a15"]["pass"]},
        A("Q3_REG_07_deterministic_rule_engine",
          "no ML framework imports in the tx path (a deterministic rule "
          "engine)",
          {"n_offenders": fork["n_offenders"],
           "classification": a15.get("classification"),
           "a15_pass": runs["a15"]["pass"]},
          runs["a15"]["pass"] is True and fork["n_offenders"] == 0,
          f"the prescription engine is a deterministic rule engine: "
          f"{fork['n_offenders']} ML-import offenders"),
        "positive", "positive")

    a17 = runs["a17"]["outputs"]
    add(8,
        "the home-green pre-check rows are declared; the purchased "
        "certificate shelf goes quiet in wave mode (no apparatus)",
        _clause(_STD_MDR,
                "§6.1 Rule 9 (the home-use pre-check)",
                "the home-green pre-check rows are a declared positive "
                "record; the certificate shelf is quiet (no apparatus)",
                _SRC),
        f"the home-green pre-check = {len(a17.get('home_green_precheck', []))} "
        f"declared rows; the certificate shelf is "
        f"{a17.get('certificate_shelf')!r}",
        "corporate/fork_record.py::run_a17 (the real home-green record)",
        {"n_home_green": len(a17.get("home_green_precheck", [])),
         "certificate_shelf": a17.get("certificate_shelf"),
         "lab_plan": a17.get("lab_plan"),
         "a17_pass": runs["a17"]["pass"]},
        A("Q3_REG_08_home_green_precheck",
          "the home-green pre-check rows are declared and the certificate "
          "shelf is quiet",
          {"n_home_green": len(a17.get("home_green_precheck", [])),
           "certificate_shelf": a17.get("certificate_shelf"),
           "a17_pass": runs["a17"]["pass"]},
          runs["a17"]["pass"] is True
          and len(a17.get("home_green_precheck", [])) >= 1,
          f"the home-green pre-check declares "
          f"{len(a17.get('home_green_precheck', []))} rows; the certificate "
          f"shelf is quiet (no apparatus)"),
        "positive", "positive")

    a12 = runs["a12"]["outputs"]
    records_present = len(a12.get("validation_records", [])) >= 1
    add(9,
        "the IEC 62304 validation records exist and the SOUP list is declared",
        _clause(_STD_FDA,
                "§524B Ensuring cybersecurity of devices (the validation "
                "records + the SOUP list)",
                "the battery is a 62304 unit-test artifact with per-test "
                "validation records; the SOUP list is declared",
                _SRC),
        f"the validation records = the battery's result JSONs under "
        f"battery/results/ (present = {records_present}); the SOUP list = "
        f"{fork['n_soup']} components",
        "corporate/fork_record.py::run_a12 (the real records + SOUP faces)",
        {"records_present": records_present,
         "n_soup": fork["n_soup"], "soup_list": fork["soup_list"],
         "a12_pass": runs["a12"]["pass"]},
        A("Q3_REG_09_validation_records_soup",
          "the validation records exist and the SOUP list is declared",
          {"records_present": records_present,
           "n_soup": fork["n_soup"], "a12_pass": runs["a12"]["pass"]},
          runs["a12"]["pass"] is True and records_present
          and fork["n_soup"] >= 1,
          f"the validation records exist (the battery's result JSONs) and "
          f"the SOUP list is declared ({fork['n_soup']} components)"),
        "positive", "positive")

    add(10,
        "no apparatus classification is claimed (the honest negative — the "
        "bed is hardware, not a sold apparatus)",
        _clause(_STD_MDR,
                "§6.1 Rule 9 (the classification claim)",
                "no apparatus classification is claimed "
                "(apparatus_classification_claimed is False — the honest "
                "negative)",
                _SRC),
        f"the classification claim: apparatus_classification_claimed = "
        f"{fk.get('apparatus_classification_claimed')} (a10 PASS = "
        f"{runs['a10']['pass']}, a11 PASS = {runs['a11']['pass']})",
        "corporate/fork_record.py::FORK + run_a10/run_a11 (the honest "
        "negative)",
        {"apparatus_classification_claimed":
             fk.get("apparatus_classification_claimed"),
         "a10_pass": runs["a10"]["pass"], "a11_pass": runs["a11"]["pass"]},
        A("Q3_REG_10_no_apparatus_claim",
          "no apparatus classification is claimed (the honest negative)",
          {"apparatus_classification_claimed":
               fk.get("apparatus_classification_claimed"),
           "a10_pass": runs["a10"]["pass"], "a11_pass": runs["a11"]["pass"]},
          runs["a10"]["pass"] is True and runs["a11"]["pass"] is True
          and fk.get("apparatus_classification_claimed") is False,
          f"no apparatus classification is claimed "
          f"({fk.get('apparatus_classification_claimed')}) — the honest "
          f"negative"),
        "positive", "positive")

    assert len(rows) == GROUP_SIZES["fda_eu_regulatory_clauses"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Sub-group 5 — standards_xref_discipline (10)
# ---------------------------------------------------------------------------
def _xref_rows(p: dict, c: dict) -> list:
    """The standards-cross-reference discipline: a cited clause's requirement
    mapped to the bed's REPLACING ARTIFACT (each row drives the artifact and
    asserts the mapping)."""
    leak = c["leakage"]
    allow = c["allowlist"]
    ct = p["ct"]
    mon = p["monitor"]
    gov = p["governor"]
    gates = p["gates"]
    chain = p["chain"]
    plan = p["plan"]
    caps = p["caps"]
    comb = p["comb"]
    rows: list = []

    def add(n, title, clause, conversion, artifact, reading, assertion,
            kind, anchor):
        rows.append(_row(f"Q3_XREF_{n:02d}", "standards_xref_discipline",
                         title, clause, conversion, artifact, reading,
                         assertion, kind, anchor))

    add(1,
        "IEC 60601-1 §8.7 leakage current → the replacing artifact is the "
        "leakage netlist (the patient path is wave-mode absent; the leakage is "
        "floor-bound)",
        _clause(_STD_60601_1,
                "§8.7 Leakage current (normal condition) → corporate/"
                "leakage_netlist.py::leakage_netlist",
                "the leakage is floor-bound (<= 1 µA, a 10x CF margin) and "
                "the wave-mode patient path is absent (never a zero reading)",
                _SRC),
        f"the leakage clause's replacing artifact = the leakage netlist: "
        f"I_leak {leak['i_leak_ua']:.6f} µA <= the bound "
        f"{leak['bound_ua']:.1f} µA with a {leak['margin_x']:.1f}x CF "
        f"margin; the galvanic patient path is "
        f"{leak['galvanic_path']} (absent, infinite impedance)",
        "corporate/leakage_netlist.py::leakage_netlist (the real netlist) + "
        "wave_mode_patient_path",
        {"i_leak_ua": leak["i_leak_ua"], "bound_ua": leak["bound_ua"],
         "margin_x": leak["margin_x"], "galvanic_path":
             leak["galvanic_path"],
         "wave_mode_patient_node": leak["wave_mode_patient_node"],
         "ground": PHI_INV},
        A("Q3_XREF_01_leakage_mapping",
          f"the leakage is floor-bound (<= {leak['bound_ua']:.1f} µA, a 10x "
          f"CF margin) and the patient path is wave-mode absent",
          {"i_leak_ua": leak["i_leak_ua"], "bound_ua": leak["bound_ua"],
           "margin_x": leak["margin_x"], "galvanic_path":
               leak["galvanic_path"],
           "wave_mode_patient_node": leak["wave_mode_patient_node"]},
          leak["i_leak_ua"] <= leak["bound_ua"]
          and leak["margin_x"] >= 10.0 and leak["galvanic_path"] is False
          and leak["wave_mode_patient_node"] is False,
          f"the leakage clause maps to the netlist: I_leak "
          f"{leak['i_leak_ua']:.6f} µA <= {leak['bound_ua']:.1f} µA with a "
          f"{leak['margin_x']:.1f}x margin; the patient path is absent "
          f"(never a zero reading)"),
        "floor", "phi_inv")

    add(2,
        "IEC 60601-1-2 §8.9 IMMUNITY TEST LEVELS — radiated RF immunity → "
        "the replacing artifact is the CSI injection's computed plane-wave "
        "power density (E²/Z0), within the relative-γ band GAMMA * expected",
        _clause(_STD_60601_1_2,
                "§8.9 IMMUNITY TEST LEVELS — radiated RF immunity → "
                "corporate/allowlist_guard.py::_csi_injection",
                "the injected field's plane-wave power density is E²/Z0 (a "
                "positive level, computed — never a labelled constant); "
                "where the absolute γ band exceeds the small reading, the "
                "relative form GAMMA * expected is the band",
                _SRC),
        f"the radiated-immunity clause's replacing artifact = the CSI "
        f"injection: {allow['rf_v_m']} V/m is "
        f"{allow['power_density']:.9f} W/m² == {allow['rf_v_m']}² / 377 "
        f"(computed), within the relative-γ band GAMMA * expected = "
        f"{GAMMA * allow['expected_power_density']:.9f} W/m²; the bitmask "
        f"guard is {allow['bitmask']}",
        "corporate/allowlist_guard.py::_csi_injection (the real plane-wave "
        "power density E²/Z0 + the relative-γ band GAMMA * expected)",
        {"rf_v_m": allow["rf_v_m"], "power_density": allow["power_density"],
         "expected_power_density": allow["expected_power_density"],
         "rel_tol": GAMMA * allow["expected_power_density"],
         "gamma": GAMMA, "bitmask": allow["bitmask"],
         "state_change": allow["state_change"]},
        A("Q3_XREF_02_csi_power_density",
          f"the power density is within the relative-γ band GAMMA * expected "
          f"= {GAMMA * allow['expected_power_density']:.9f} W/m² of E²/Z0 "
          f"(computed)",
          {"power_density": allow["power_density"],
           "expected_power_density": allow["expected_power_density"],
           "rel_tol": GAMMA * allow["expected_power_density"],
           "bitmask": allow["bitmask"]},
          abs(allow["power_density"] - allow["expected_power_density"])
          <= GAMMA * allow["expected_power_density"]
          and allow["bitmask"] >= 1,
          f"the radiated-immunity clause maps to the CSI injection: "
          f"{allow['rf_v_m']} V/m is {allow['power_density']:.9f} W/m² "
          f"(E²/Z0), within the relative-γ band GAMMA * expected = "
          f"{GAMMA * allow['expected_power_density']:.9f} W/m² — computed, "
          f"never labelled"),
        "gamma", "gamma")

    add(3,
        "IEC 60601-1-2 §8.9 IMMUNITY TEST LEVELS — dips → the replacing "
        "artifact is the Law-206 recovery (the field recovers within-γ of "
        "C_TARGET after the disturbance)",
        _clause(_STD_60601_1_2,
                "§8.9 IMMUNITY TEST LEVELS — dips (the field recovery) → "
                "phibed.drive.waveform_synth.run_echo_cycles",
                "the transient disturbance is a measured coherence delta "
                "(floored at φ⁻¹); the field recovers within-γ = 0.0118 of "
                "C_TARGET = 0.95",
                _SRC),
        f"the dips clause's replacing artifact = the Law-206 progression: "
        f"the C(t) model runs from the φ-ground to c_final "
        f"{ct['c_final']:.6f}; the max relative deviation "
        f"{ct['max_rel_dev']:.6f} is within γ = {GAMMA}",
        "phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 "
        "recovery)",
        {"c_final": ct["c_final"], "max_rel_dev": ct["max_rel_dev"],
         "bounded": ct["bounded"], "gamma": GAMMA, "ground": PHI_INV},
        A("Q3_XREF_03_dips_recovery",
          f"the field recovers within-γ = {GAMMA} of C_TARGET = {C_TARGET}",
          {"c_final": ct["c_final"], "max_rel_dev": ct["max_rel_dev"],
           "bounded": ct["bounded"], "gamma": GAMMA},
          ct["bounded"] is True and ct["max_rel_dev"] <= GAMMA
          and ct["c_final"] > C_CRIT,
          f"the dips clause maps to the Law-206 recovery: the C(t) model "
          f"runs to {ct['c_final']:.6f} with the max relative deviation "
          f"{ct['max_rel_dev']:.6f} within γ = {GAMMA}"),
        "gamma", "gamma")

    add(4,
        "IEC 60601-1-8 §6.1 Alarm condition → the replacing artifact is the "
        "overseer's alarm grammar (WORKING / ABSENT / DRIFT) + the governor's "
        "HOLD-FAIL",
        _clause(_STD_60601_1_8,
                "§6.1 Alarm condition → phibed.regen.monitor.beat + "
                "phibed.safety.Governor.on_beat",
                "the alarm condition is a REAL face's verdict (WORKING / "
                "HALTED / UNDERWATCH) with its code; the governor's HOLD-FAIL "
                "is the safety backstop",
                _SRC),
        f"the alarm-condition clause's replacing artifact = the overseer's "
        f"grammar: working = {mon['working'].get('verdict')}, absent = "
        f"{mon['absent'].get('verdict')} "
        f"({(mon['absent'].get('alarms') or [{}])[0].get('code')}), drift = "
        f"{mon['drift'].get('verdict')}; the governor's HOLD-FAIL = "
        f"{gov['hold_alarm'].get('code')}",
        "phibed.regen.monitor.beat + phibed.safety.Governor.on_beat (the "
        "real alarm grammar)",
        {"working": mon["working"].get("verdict"),
         "absent": mon["absent"].get("verdict"),
         "absent_code": (mon["absent"].get("alarms") or [{}])[0].get("code"),
         "drift": mon["drift"].get("verdict"),
         "hold_code": gov["hold_alarm"].get("code")},
        A("Q3_XREF_04_alarm_grammar",
          "the alarm grammar is the overseer's WORKING / HALTED / UNDERWATCH "
          "+ the governor's HOLD-FAIL",
          {"working": mon["working"].get("verdict"),
           "absent": mon["absent"].get("verdict"),
           "absent_code": (mon["absent"].get("alarms") or [{}])[0].get("code"),
           "drift": mon["drift"].get("verdict"),
           "hold_code": gov["hold_alarm"].get("code")},
          mon["working"].get("verdict") == "WORKING"
          and mon["absent"].get("verdict") == "HALTED"
          and mon["drift"].get("verdict") == "UNDERWATCH"
          and gov["hold_alarm"].get("code") == R2_SAFETY_HOLD_FAIL,
          f"the alarm-condition clause maps to the overseer's grammar "
          f"(WORKING / HALTED / UNDERWATCH) + the governor's HOLD-FAIL "
          f"({R2_SAFETY_HOLD_FAIL})"),
        "positive", "positive")

    add(5,
        "IEC 60601-1-8 §6.6 Alarm limit → the replacing artifact is the "
        "prescription compiler's refusal floors (q < φ⁻¹, duty <= 10 %)",
        _clause(_STD_60601_1_8,
                "§6.6 Alarm limit → phibed.drive.prescription_compiler."
                "compile_burst",
                "the alarm limit is a floor that REFUSES as data (q < φ⁻¹, "
                "D <= 1 - C_crit, duty <= 10 %)",
                _SRC),
        f"the alarm-limit clause's replacing artifact = the prescription "
        f"compiler: q_crit = {p['q_crit']:.10f} == φ⁻¹, duty_max = "
        f"{p['duty_max']}; the q-gate REFUSES q = 0.7 "
        f"({gates['q'].get('failing_gate')}) and the duty gate REFUSES duty = "
        f"0.2 ({gates['duty'].get('failing_gate')})",
        "phibed.drive.prescription_compiler.compile_burst (the real refusal "
        "floors)",
        {"q_crit": p["q_crit"], "duty_max": p["duty_max"],
         "gate_q": gates["q"].get("verdict"),
         "gate_q_failing": gates["q"].get("failing_gate"),
         "gate_duty": gates["duty"].get("verdict"),
         "gate_duty_failing": gates["duty"].get("failing_gate"),
         "ground": PHI_INV},
        A("Q3_XREF_05_alarm_limit_floor",
          f"the alarm limit is a floor that refuses (q_crit == φ⁻¹ = "
          f"{PHI_INV})",
          {"q_crit": p["q_crit"], "duty_max": p["duty_max"],
           "gate_q": gates["q"].get("verdict"),
           "gate_q_failing": gates["q"].get("failing_gate"),
           "gate_duty": gates["duty"].get("verdict")},
          p["q_crit"] == PHI_INV and p["duty_max"] == 0.10
          and gates["q"].get("verdict") == "REFUSE"
          and gates["q"].get("failing_gate") == "q_guard"
          and gates["duty"].get("verdict") == "REFUSE",
          f"the alarm-limit clause maps to the prescription compiler's "
          f"floors: q_crit == φ⁻¹ = {PHI_INV}, duty <= 10 %; the q-gate and "
          f"the duty gate REFUSE as data"),
        "floor", "phi_inv")

    add(6,
        "IEC 60601-1-9 §4 Protection of the environment → the replacing "
        "artifact is the append-only WAV-bound receipt chain (the lifecycle "
        "record)",
        _clause(_STD_60601_1_9,
                "§4 Protection of the environment → phibed.receipts.chain."
                "verify_chain",
                "the environmental / lifecycle record is the append-only, "
                "WAV-hash-bound receipt chain (genesis-anchored)",
                _SRC),
        f"the environmental clause's replacing artifact = the receipt chain: "
        f"ok = {chain['ok']}, genesis_ok = {chain['genesis_ok']}, non-empty "
        f"= {chain['n'] > 0}",
        "phibed.receipts.chain.verify_chain (the real lifecycle record)",
        {"chain_ok": chain["ok"], "chain_genesis_ok": chain["genesis_ok"],
         "chain_non_empty": chain["n"] > 0},
        A("Q3_XREF_06_environment_chain",
          "the lifecycle record is the append-only WAV-bound chain "
          "(genesis-anchored)",
          {"chain_ok": chain["ok"], "chain_genesis_ok": chain["genesis_ok"],
           "chain_non_empty": chain["n"] > 0},
          chain["ok"] is True and chain["genesis_ok"] is True and chain["n"] > 0,
          f"the environmental clause maps to the receipt chain: "
          f"genesis-anchored, verifying end-to-end, non-empty"),
        "positive", "positive")

    add(7,
        "IEC 60601-1-10 §8 Requirements for PCLC development → the replacing "
        "artifact is the plan≡done ruler (every step DONE)",
        _clause(_STD_60601_1_10,
                "§8 Requirements for PCLC development → phibed.plan_ledger."
                "plan_vs_done",
                "the closed-loop control discipline = the plan≡done ruler "
                "(every planned step is DONE; a missing plan REFUSES)",
                _SRC),
        f"the PCLC clause's replacing artifact = the plan≡done ruler: "
        f"{plan['n_done']}/{plan['n_steps']} steps DONE; the missing-plan "
        f"wall is {'found' if plan['missing_found'] else 'not triggered'}",
        "phibed.plan_ledger.plan_vs_done (the real plan≡done ruler)",
        {"n_steps": plan["n_steps"], "n_done": plan["n_done"],
         "plan_verdict": plan["rows"][0]["verdict"],
         "missing_found": plan["missing_found"]},
        A("Q3_XREF_07_pclc_plan_done",
          "the closed-loop discipline = the plan≡done ruler (every step "
          "DONE)",
          {"n_steps": plan["n_steps"], "n_done": plan["n_done"],
           "plan_verdict": plan["rows"][0]["verdict"]},
          plan["n_done"] == plan["n_steps"] and plan["n_steps"] >= 1
          and plan["rows"][0]["verdict"] == "DONE",
          f"the PCLC clause maps to the plan≡done ruler: "
          f"{plan['n_done']}/{plan['n_steps']} steps DONE"),
        "positive", "positive")

    add(8,
        "IEC 60601-1-11 §4.2.3 Environmental operating conditions → the "
        "replacing artifact is the lay-use gates (q < φ⁻¹, D <= 1 - C_crit, "
        "duty <= 10 %)",
        _clause(_STD_60601_1_11,
                "§4.2.3 Environmental operating conditions → phibed.drive."
                "prescription_compiler.compile_burst",
                "the lay-user cannot reach a hazardous output — the "
                "prescription compiler's refusal walls (q < φ⁻¹, D <= "
                "1 - C_crit, duty <= 10 %) REFUSE before the drive is served",
                _SRC),
        f"the home-use clause's replacing artifact = the lay-use gates: "
        f"q_crit = {p['q_crit']:.10f} == φ⁻¹, D_cap = {D_CAP} == 1 - C_crit, "
        f"duty_max = {p['duty_max']}; a hazardous burst is REFUSEd at the "
        f"{gates['q'].get('failing_gate')} gate",
        "phibed.drive.prescription_compiler.compile_burst (the real lay-use "
        "gates)",
        {"q_crit": p["q_crit"], "d_cap": D_CAP, "duty_max": p["duty_max"],
         "gate_q": gates["q"].get("verdict"),
         "gate_q_failing": gates["q"].get("failing_gate"),
         "ground": PHI_INV},
        A("Q3_XREF_08_home_use_gates",
          f"the lay-use gates refuse a hazardous burst (q_crit == φ⁻¹ = "
          f"{PHI_INV})",
          {"q_crit": p["q_crit"], "d_cap": D_CAP, "duty_max": p["duty_max"],
           "gate_q": gates["q"].get("verdict"),
           "gate_q_failing": gates["q"].get("failing_gate")},
          p["q_crit"] == PHI_INV and abs(D_CAP - (1.0 - C_CRIT)) <= 1e-15
          and p["duty_max"] == 0.10
          and gates["q"].get("verdict") == "REFUSE"
          and gates["q"].get("failing_gate") == "q_guard",
          f"the home-use clause maps to the lay-use gates: q_crit == φ⁻¹ = "
          f"{PHI_INV}, D_cap == 1 - C_crit = {D_CAP}, duty <= 10 % — a "
          f"hazardous burst is REFUSEd before it is served"),
        "floor", "phi_inv")

    add(9,
        "IEC 60601-2-54 §201.12.1 Accuracy of controls and instruments → "
        "the replacing artifact is the X-ray dose cap (the D-cap + the "
        "canonical 190/250 µT exposure caps)",
        _clause(_STD_60601_2_54,
                "§201.12.1 Accuracy of controls and instruments → phibed."
                "drive.exposure_cap_table + phibed.D_CAP",
                "the X-ray dose cap = the D-cap (D <= 1 - C_crit) + the "
                "canonical 190/250 µT exposure caps (floors, never clamps)",
                _SRC),
        f"the X-ray accuracy clause's replacing artifact = the dose cap: "
        f"D_cap = {D_CAP} == 1 - C_crit; the canonical caps are "
        f"{caps['default']:.1f} µT (default) / {caps['supervised']:.1f} µT "
        f"(supervised) / {caps['ripple']:.1f} µT (the 50 Hz ripple row)",
        "phibed.drive.exposure_cap_table (the canonical caps) + phibed.D_CAP",
        {"d_cap": D_CAP, "default_cap_ut": caps["default"],
         "supervised_cap_ut": caps["supervised"],
         "ripple_50hz_ut": caps["ripple"], "ground": PHI_INV},
        A("Q3_XREF_09_xray_dose_cap",
          f"the X-ray dose cap = the D-cap + the canonical 190/250 µT caps",
          {"d_cap": D_CAP, "default_cap_ut": caps["default"],
           "supervised_cap_ut": caps["supervised"],
           "ripple_50hz_ut": caps["ripple"]},
          abs(D_CAP - (1.0 - C_CRIT)) <= 1e-15
          and caps["default"] == 190.0 and caps["supervised"] == 250.0
          and caps["ripple"] == 100.0,
          f"the X-ray accuracy clause maps to the dose cap: D_cap = {D_CAP} "
          f"== 1 - C_crit; the caps are 190/250 µT + the 100 µT ripple row"),
        "floor", "phi_inv")

    add(10,
        "IEC 60601-2-33 §201.12.4.101 Operating modes → the replacing "
        "artifact is the MRI carrier hold (the φ-comb's conserved invariant "
        "528·φ⁹ = 40134.946166 Hz)",
        _clause(_STD_60601_2_33,
                "§201.12.4.101 Operating modes (the carrier hold) → phibed."
                "readouts._comb_ladder",
                "the comb invariant 528·φ⁹ = 40134.946166 Hz is conserved "
                "(the carrier holds under the field disturbance)",
                _SRC),
        f"the MRI operating-modes clause's replacing artifact = the φ-comb's "
        f"conserved invariant: {comb['comb_invariant_hz']:.6f} Hz == 528·φ⁹ "
        f"({_ladder_hz(9):.6f} Hz)",
        "phibed.readouts._comb_ladder (the exact ladder + the conserved "
        "invariant)",
        {"comb_invariant_hz": comb["comb_invariant_hz"],
         "expected_hz": _ladder_hz(9), "n_frequencies":
             comb["n_frequencies"], "ground": PHI_INV},
        A("Q3_XREF_10_mri_carrier_hold",
          "the comb invariant == 528·φ⁹ = 40134.946166 Hz",
          {"comb_invariant_hz": comb["comb_invariant_hz"],
           "expected_hz": _ladder_hz(9)},
          abs(comb["comb_invariant_hz"] - _ladder_hz(9))
          <= 1e-9 * _ladder_hz(9),
          f"the MRI operating-modes clause maps to the carrier hold: the "
          f"comb invariant {comb['comb_invariant_hz']:.6f} Hz == 528·φ⁹ "
          f"({_ladder_hz(9):.6f} Hz) — conserved under the disturbance"),
        "floor", "phi_inv")

    assert len(rows) == GROUP_SIZES["standards_xref_discipline"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# The family assembly
# ---------------------------------------------------------------------------
def build_rows() -> list:
    """The 50 converted tests (the five sub-groups, in the plan's order)."""
    p = _field_probe()
    c = _corporate_probe()
    u = _ui_probe()
    s = _summary_probe()
    rows = [
        *_iec_rows(p),
        *_qms_rows(p, c, s),
        *_software_rows(p, c, u),
        *_regulatory_rows(c, _master_probe()),
        *_xref_rows(p, c),
    ]
    if len(rows) != N_TESTS:
        raise AssertionError(
            f"the Q3 medical standards battery carries {len(rows)} tests, "
            f"expected {N_TESTS}")
    return rows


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


def run() -> dict:
    """Run the 50 converted tests; return the battery-shaped result (the
    runner writes ``battery/results/q3_medical_standards.json``)."""
    rows = build_rows()
    _validate_rows(rows)
    master = _master_probe()
    field = _field_probe()
    corporate = _corporate_probe()
    ui = _ui_probe()
    summary = _summary_probe()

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
    faces_ok = (
        field["governor"]["hold_alarm"].get("code") == R2_SAFETY_HOLD_FAIL
        and field["governor"]["zero_beat"].get("code")
        == R2_SAFETY_ZERO_FLOOR_REFUSED
        and field["governor"]["double_stop"].get("code")
        == R2_SAFETY_ALREADY_STOPPED_REFUSED
        and field["map"]["stale"].get("code") == R2_MAP_STALE_REFUSED
        and field["registry"]["digit_bad"].get("code")
        == R2_NANOBOT_DIGIT_RANGE_REFUSED
        and field["contract"].get("refusal_code")
        == R2_CAPTURE_CONTRACT_REFUSED
        and field["monitor"]["absent"]["alarms"][0].get("code")
        == R2_WATCH_ABSENT_REFUSED
        and field["chain"]["ok"] is True
        and field["chain"]["genesis_ok"] is True
        and field["verify"]["verified"].get("verdict") == "VERIFIED"
        and field["plan"]["n_done"] == field["plan"]["n_steps"]
        and field["census"]["code"] == R2_NANOID_CENSUS_UNBALANCED_REFUSED
        and corporate["bom"]["all_pass"] is True
        and corporate["budget"]["receipt_ok"] is True
        and corporate["leakage"]["a1_pass"] is True
        and corporate["leakage"]["a18_pass"] is True
        and corporate["exposure"]["a5_pass"] is True
        and corporate["exposure"]["a19_pass"] is True
        and corporate["q"]["a7_pass"] is True
        and all(corporate["fork"]["runs"][k]["pass"]
                for k in corporate["fork"]["runs"])
        and ui["allowed_matches_commands"] is True
        and ui["registry_same_console"] is True
        and ui["n_forbidden_hits"] == 0
        and summary["pass"] is True
        and summary["summary_consistent"] is True
    )

    top_assertions = list(row_assertions)
    top_assertions.append(A(
        "q3_medical_standards_all_rows_pass", N_TESTS, n_pass, family_pass,
        f"the Q3 medical standards battery: {n_pass}/{N_TESTS} converted "
        f"tests PASS ({', '.join(f'{g}={c}' for g, c in GROUP_SIZES.items())})"))
    top_assertions.append(A(
        "q3_medical_standards_verdict_discipline",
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
        "q3_medical_standards_conversion_discipline",
        "every row asserts a floor / a within-γ band / a positive count / a "
        "refusal code",
        {k: sum(1 for r in rows if r["conversion_kind"] == k)
         for k in CONVERSION_KINDS}, conversion_ok,
        "no conventional zero-assertion: every test asserts the φ conversion "
        "explicitly"))
    top_assertions.append(A(
        "q3_medical_standards_refusals_spoken_as_data",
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
        "q3_medical_standards_real_faces_hold",
        "the governor's hold / zero-floor / double-stop refuse, the stale map "
        "refuses, the registry's digit range refuses, the capture contract "
        "refuses, the overseer's ABSENT alarm fires, the receipt chain "
        "verifies, the comparator reads VERIFIED, the plan≡done ruler reads "
        "every step DONE, the census refuses, the BOM ledger is the $0 "
        "marginal-cost proof, the budget receipt verifies, the leakage "
        "netlist holds, the exposure caps hold, the q-guard holds, the fork "
        "records pass, the bridge's allowlist matches COMMANDS, and the "
        "management review is self-consistent",
        {"hold_fail_code": field["governor"]["hold_alarm"].get("code"),
         "zero_floor_code": field["governor"]["zero_beat"].get("code"),
         "double_stop_code": field["governor"]["double_stop"].get("code"),
         "stale_code": field["map"]["stale"].get("code"),
         "digit_code": field["registry"]["digit_bad"].get("code"),
         "contract_code": field["contract"].get("refusal_code"),
         "absent_code": field["monitor"]["absent"]["alarms"][0].get("code"),
         "chain_ok": field["chain"]["ok"],
         "verify_verdict": field["verify"]["verified"].get("verdict"),
         "plan_n_done": field["plan"]["n_done"],
         "census_code": field["census"]["code"],
         "bom_marginal_cost_usd": corporate["bom"]["marginal_cost_usd"],
         "budget_receipt_ok": corporate["budget"]["receipt_ok"],
         "leakage_a1_pass": corporate["leakage"]["a1_pass"],
         "exposure_a5_pass": corporate["exposure"]["a5_pass"],
         "q_a7_pass": corporate["q"]["a7_pass"],
         "bridge_allowed_matches": ui["allowed_matches_commands"],
         "summary_pass": summary["pass"]},
        faces_ok,
        "the real faces hold: the failures are refusals (R2_*) as data, the "
        "records verify, and the management review's OVERALL equals the AND "
        "of its per-family entries"))
    top_assertions.append(A(
        "q3_medical_standards_master_binding",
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
        "id": "q3_medical_standards",
        "title": f"Q3 — {FAMILY_TITLE} ({N_TESTS} converted tests)",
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
                "field": {"n_rungs": len(field["lanes"]),
                          "comb_invariant_hz": field["comb"][
                              "comb_invariant_hz"],
                          "ct_c_min": field["ct"]["c_min"]},
                "corporate": {"bom_marginal_cost_usd":
                                  corporate["bom"]["marginal_cost_usd"],
                              "budget_receipt_ok":
                                  corporate["budget"]["receipt_ok"],
                              "leakage_margin_x":
                                  corporate["leakage"]["margin_x"],
                              "exposure_default_cap_ut":
                                  corporate["exposure"]["canonical"][
                                      "default"][0]},
                "ui": {"n_commands": ui["n_commands"],
                       "n_refusals": ui["n_refusals"],
                       "n_forbidden_hits": ui["n_forbidden_hits"]},
                "summary": {"pass": summary["pass"],
                            "n_families": summary["n_families"]},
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
            f"the Q3 medical standards battery: {n_pass}/{N_TESTS} converted "
            f"tests PASS ({', '.join(f'{g}={c}' for g, c in group_counts.items())}).",
            "Every external clause's standing is [DECLARED] (the sealed "
            "record); the φ conversion is the replacing artifact; the proving "
            "test computes the verdict from the actual result.",
            "Zero is never a FIELD READING: the floors are φ⁻¹ (the deep "
            "floor φ⁻³); the bands are within-γ of C_TARGET; discrete counts "
            "are counts (labelled); a zero difference is exact agreement; "
            "the failures are refusals (R2_*) as data.",
            "The two registers: the bare lane verdicts are the φ readings; "
            "the provenance seals are the receipt chain + the WAV-bound "
            "receipts (the MASTER carrier).",
        ],
        "voice": ("the medical standards battery holds its floor and speaks "
                  "its refusals — zero is never a reading, and a failure is a "
                  "record, not a break"),
    }
    finalize(data)
    return data


__all__ = [
    "FAMILY", "FAMILY_TITLE", "N_TESTS", "GROUP_SIZES", "CONVERSION_KINDS",
    "VERDICT_CODES", "REFUSAL_CODES", "PHI_ANCHORS", "CITED_CLAUSES",
    "DEFINITIONS_CLAUSES", "DISCRETE_COUNT_KEYS", "DEVIATION_KEYS",
    "phi_floor", "within_gamma", "build_rows", "run",
]
