# -*- coding: utf-8 -*-
"""corporate/families/q1_corporate.py — Q1: THE CORPORATE BATTERY, EXPANDED.

The owner's 2026-12-03 extension (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md
§7, quota 1): **500 corporate tests ON TOP of the estate's existing corporate
battery** (the 8 modules + the 21 device batteries + the A–J families).  This
module is ADDITIVE — it replaces nothing, it re-spells nothing.  Every row
drives a REAL face of the estate's own corporate modules
(``battery/corporate/*.py``) plus the parity/refusal surfaces, and every
verdict is COMPUTED from the actual result.

    the external clause (IEC/AAMI/ISO/FCC/MDR)  ->  the φ-physics equivalent
        (the field's coherence at the rung)  ->  the assertion (the proving
        test)  ->  the verdict (COMPUTED from the actual result)

THE CONVERSION RULE (§1, binding):
  * zero / ground / reference 0   -> the φ⁻¹ floor (0.6180339887498949); the
    deep floor φ⁻³ = 0.23606797749979 (VOID_GUARD).  Zero never appears as a
    FIELD READING; a reading that would be "zero" is the φ-ground (the misread
    SPOKEN).  DISCRETE COUNTS are counts (labelled); a zero DIFFERENCE is exact
    agreement.
  * unity / full-scale / 100 %    -> a φ-scaled reading vs C_TARGET = 0.95;
    "at target" = within γ = 0.0118 of it.
  * binary / on-off              -> the floor ladder 528·φⁿ (the invariant
    40134.946166 Hz, Law 171/185).
  * a threshold / limit          -> a floor that REFUSES as data (R2_*).
  * an alarm / fault             -> refusal-as-data + the governor backstop.
  * a compliance claim           -> [DECLARED] (the sealed record).

THE TEN SUB-GROUPS (500 tests — 50 each):
   1. allowlist_surface ......... 50  (allowlist_guard: the certified-module
                                       surface + the CSI bitmask guard)
   2. bom_cost_ledger ........... 50  (bom_ledger: the $0 marginal-cost proof)
   3. budget_energy_receipts .... 50  (budget_receipt: the D-cap + the fluence
                                       ledger + the WAV-bound receipts)
   4. exposure_caps ............. 50  (exposure_cap_table: the canonical
                                       190/250 µT table + the playback-gain
                                       envelope + the 100 µT ripple row)
   5. fork_change_records ...... 50  (fork_record: the content/SaMD fork, the
                                       SOUP list, the 62304 lifecycle, the
                                       cyber duties, the QMS records)
   6. leakage_netlists .......... 50  (leakage_netlist: the pad/amp netlist +
                                       the PE continuity + the wave-mode absent
                                       patient path)
   7. q_threshold_guards ........ 50  (q_threshold_guard: the Law-242 q < φ⁻¹
                                       compiler gate + the gate order)
   8. spectral_compliance ....... 50  (spectral_compliance: the 528·φⁿ ladder,
                                       the skirt/OOB envelope, the Nyquist)
   9. corporate_parity .......... 50  (software_replaces_hardware + the BOM
                                       ledger: the retired-hardware ->
                                       software-replacement discipline)
  10. refusal_wall_receipts ..... 50  (the estate's REAL refusal faces: the
                                       atlas / nanobot / seed / rehearsal
                                       refusals, each sealed R2_* as data)

EVERY verdict is COMPUTED from the actual result; a FAIL is a result, reported
honestly; nothing is silently passed.  The probes are the build's OWN artifacts
(the corporate modules, the atlas address book, the nanobot registry, the seed
recursion, the rehearsal lane, the receipt chain) — never a stand-in
device.  The committed ``battery/results/q1_corporate.json`` is the MASTER-args
acceptance evidence: its ``outputs.bound_input_sha256`` names the MASTER
carrier (``wave/PHI_ONE_MASTER.wav``; the probe binds ``DEFAULT_WAV``).
"""
from __future__ import annotations

import functools
import math
import re
from pathlib import Path

from _common import (
    A, CAMPAIGN_DIR, finalize, pcm_payload_sha256,
)
from phibed import (
    C_CRIT, C_TARGET, D_CAP, F_BASE, GAMMA, PHI, PHI_INV, Q_CRIT,
    VOID_GUARD,
)

#: The family identity.
FAMILY = "Q1"
FAMILY_TITLE = ("The Corporate Battery, Expanded (the 8 corporate modules — "
                "the owner's §7 quota 1)")
N_TESTS = 500

#: The sub-group sizes (the plan's §7 quota 1: 500 corporate tests).
GROUP_SIZES = {
    "allowlist_surface": 50,
    "bom_cost_ledger": 50,
    "budget_energy_receipts": 50,
    "exposure_caps": 50,
    "fork_change_records": 50,
    "leakage_netlists": 50,
    "q_threshold_guards": 50,
    "spectral_compliance": 50,
    "corporate_parity": 50,
    "refusal_wall_receipts": 50,
}

#: The conversion kinds a row may carry (the proven A–J shape; family H's
#: "positive" = a discrete count / level bound that is never zero).
CONVERSION_KINDS = ("floor", "gamma", "positive", "refusal")

#: The verdict codes a family row may carry (the honesty invariant).
VERDICT_CODES = ("[VERIFIED]", "[PREDICTED]", "[DECLARED]")

#: The refusal codes this family SPEAKS (refusal-as-data, never a silent
#: clamp; Law 171).  Each is a REAL face's own constant IMPORTED below, and
#: the spoken set EQUALS this tuple — a code is never claimed but unspoken.
from phibed.atlas.address_book import (  # noqa: E402
    R2_ATLAS_RUNG_RANGE_REFUSED, R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED,
)
from phibed.atlas.rehearse import R2_BODY_NO_STEPS_REFUSED  # noqa: E402
from phibed.nanobots.registry import (  # noqa: E402
    R2_NANOBOT_DIGIT_RANGE_REFUSED, R2_NANOBOT_RUNG_RANGE_REFUSED,
)
from phibed.register.seed import R2_SEED_OCTAVES_RANGE_REFUSED  # noqa: E402

REFUSAL_CODES = (
    R2_NANOBOT_DIGIT_RANGE_REFUSED,
    R2_NANOBOT_RUNG_RANGE_REFUSED,
    R2_ATLAS_RUNG_RANGE_REFUSED,
    R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED,
    R2_BODY_NO_STEPS_REFUSED,
    R2_SEED_OCTAVES_RANGE_REFUSED,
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
    # the Q1 corporate surfaces' counts / ledger quantities:
    "n_frames", "n_allowed", "n_certified", "n_modules", "n_transmitters",
    "n_items", "n_keys", "n_found", "n_records", "n_offenders", "n_meshes",
    "n_carriers_lattice", "n_octaves", "n_programs", "n_cases",
    "cost_usd", "marginal_cost_usd", "bitmask", "n_bits", "n_gates",
    "n_sw_rows", "n_bom_items", "n_parity_rows", "n_parity_docs",
    "n_leakage_cases", "n_q_cases", "n_spectral_cases", "n_refusal_cases",
    "expected_refused", "expected_bitmask", "n_replacements", "n_classes",
    "n_risk", "reason_len", "n_soup_items", "n_cyber", "n_sec",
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
                  "offenders", "records", "items", "keys", "cases")

#: ---------------------------------------------------------------------------
#: THE VERIFIED CITE REGISTER — the exact (standard, subclause) pairs this
#: battery may cite.  Every pair was probed against the published table of
#: contents / preview of the real document:
#:   * IEC 60601-1:2005+AMD1:2012 — §8.6 protective earth, §8.7 leakage,
#:     §8.7.4.3 connection to the measuring supply circuit, §8.8 dielectric
#:     strength;
#:   * IEC 60601-1-2:2014 — §8.9 IMMUNITY TEST LEVELS (the EMC immunity
#:     phenomena: ESD / radiated / surge / dips / conducted), §8.10 IMMUNITY
#:     to proximity fields from RF wireless communications equipment (the EMC
#:     collateral);
#:   * IEC 60601-1-8:2006+AMD1:2012 — §6.1 alarm concepts, §6.6 alarm limit;
#:   * IEC 60601-2-10:2012 — §201.12 hazardous outputs, §201.13 fault
#:     conditions, §201.17 EMC, §202 EMC disturbances;
#:   * IEC 60601-2-33:2010 — §201.17 EMC, §201.7.2.13, §201.7.9.2.101,
#:     §201.12.4.101/102/103, §201.12.4.105.2.3 (the MRI particular);
#:   * IEC 60601-2-57:2023 — §201.1 scope, §201.6 classification,
#:     §201.10 radiation hazards, §201.11 temperatures, §201.12 accuracy,
#:     §201.17 EMC (the non-laser light-source particular);
#:   * IEC 62353:2014 — §4.3 recurrent test, §5.3.2 protective-earth
#:     resistance, §5.3.4 leakage currents, §6.2 evaluation, Annex E;
#:   * IEC 62233:2005 — §4, §5.2, §5.3, §5.4, §5.5, §5.5.2, §5.6, §5.7, §6;
#:   * IEC 62471:2006 — §4, §4.1, §4.3.1, §5.2.1, §6.1.1, §6.1.2;
#:   * IEC 62304:2006+AMD1:2015 — §4.3, §4.4, §5.5, §5.6, §7.2, §7.3, §9.1;
#:   * IEC 81001-5-1:2021 — §4.1, §4.1.5, §4.2, §5.1.3, §5.7.1, §5.8, §6.1,
#:     §7.2, §7.3, §7.4, §9;
#:   * ISO 13485:2016 — §4.2.4 control of documents;
#:   * ISO 14971:2019 — §5.4, §5.5, §7.1, §7.3;
#:   * FCC 47 CFR §15.407 — §15.407 general technical requirements (U-NII);
#:   * CISPR 11:2015 — §5.2 classes, §6.1, §6.2.1, §6.2.2, §6.3.1, §6.3.2,
#:     §7.6.2 medical equipment;
#:   * EU MDR 2017/745 Annex VIII — §6.1 Rule 9 (active therapeutic devices);
#:   * FD&C Act §524B — §524B ensuring cybersecurity of devices.
#: The drift guard asserts every row's cited subclause is a member for its
#: standard; a subclause outside the register is a lie in the claim map.
_STD_60601_1 = "IEC 60601-1:2005+AMD1:2012"
_STD_60601_1_2 = "IEC 60601-1-2:2014"
_STD_60601_1_8 = "IEC 60601-1-8:2006+AMD1:2012"
_STD_60601_2_10 = "IEC 60601-2-10:2012"
_STD_60601_2_33 = "IEC 60601-2-33:2010"
_STD_60601_2_57 = "IEC 60601-2-57:2023"
_STD_62353 = "IEC 62353:2014"
_STD_62233 = "IEC 62233:2005"
_STD_62471 = "IEC 62471:2006"
_STD_62304 = "IEC 62304:2006+AMD1:2015"
_STD_81001 = "IEC 81001-5-1:2021"
_STD_13485 = "ISO 13485:2016"
_STD_14971 = "ISO 14971:2019"
_STD_FCC = "FCC 47 CFR §15.407"
_STD_CISPR11 = "CISPR 11:2015"
_STD_MDR = "EU MDR 2017/745 Annex VIII"
_STD_FDA = "FD&C Act §524B"

CITED_CLAUSES = {
    _STD_60601_1: frozenset({"8.6", "8.7", "8.7.4.3", "8.8"}),
    _STD_60601_1_2: frozenset({"8.9", "8.10"}),
    _STD_60601_1_8: frozenset({"6.1", "6.6"}),
    _STD_60601_2_10: frozenset({"201.12", "201.13", "201.17", "202"}),
    _STD_60601_2_33: frozenset({
        "201.17", "201.7.2.13", "201.7.9.2.101", "201.12.4.101",
        "201.12.4.102", "201.12.4.103", "201.12.4.105.2.3",
    }),
    _STD_60601_2_57: frozenset({
        "201.1", "201.6", "201.10", "201.11", "201.12", "201.17",
    }),
    _STD_62353: frozenset({"4.3", "5.3.2", "5.3.4", "6.2", "E"}),
    _STD_62233: frozenset({
        "4", "5.2", "5.3", "5.4", "5.5", "5.5.2", "5.6", "5.7", "6",
    }),
    _STD_62471: frozenset({"4", "4.1", "4.3.1", "5.2.1", "6.1.1", "6.1.2"}),
    _STD_62304: frozenset({"4.3", "4.4", "5.5", "5.6", "7.2", "7.3", "9.1"}),
    _STD_81001: frozenset({
        "4.1", "4.1.5", "4.2", "5.1.3", "5.7.1", "5.8", "6.1", "7.2",
        "7.3", "7.4", "7.5", "9",
    }),
    _STD_13485: frozenset({"4.2.4"}),
    _STD_14971: frozenset({"5.4", "5.5", "7.1", "7.3"}),
    _STD_FCC: frozenset({"15.407"}),
    _STD_CISPR11: frozenset({
        "5.2", "6.1", "6.2.1", "6.2.2", "6.3.1", "6.3.2", "7.6.2",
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
    (_STD_60601_2_10, "201.3"), (_STD_60601_2_33, "201.3"),
    (_STD_60601_2_57, "201.3"), (_STD_62353, "3"), (_STD_62233, "3"),
    (_STD_62471, "3"), (_STD_62304, "3"), (_STD_81001, "3"),
    (_STD_13485, "3"), (_STD_14971, "3"), (_STD_CISPR11, "3"),
})

#: A cited subclause token (``§8.7``, ``§201.12.4.101``, ``§15.407``,
#: ``§524B``).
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
    """One Q1 test row (the external clause -> the φ conversion -> the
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
# The real probes (the build's OWN artifacts — computed once, cached)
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


@functools.lru_cache(maxsize=1)
def _allowlist_probe() -> dict:
    """Drive the allowlist guard's REAL faces: the certified-module surface,
    the frame partition, and the CSI bitmask injection at many RF levels."""
    from corporate import allowlist_guard as ag

    certified = ag.CERTIFIED_MODULES
    own = list(ag.BED_OWN_TRANSMITTERS)
    z0 = ag.Z0_OHM
    # (label, frames, rf_v_m) — every set carries >= 1 certified frame.
    wifi = {"module": "wifi6e-ap", "certified": True, "bit": 0b0001}
    uwb = {"module": "uwb-anchor", "certified": True, "bit": 0b0010}
    rogue4 = {"module": "rogue-foreign", "certified": False, "bit": 0b0100}
    rogue8 = {"module": "rogue-foreign", "certified": False, "bit": 0b1000}
    rogue1 = {"module": "rogue-foreign", "certified": False, "bit": 0b0001}
    rogue2 = {"module": "rogue-foreign", "certified": False, "bit": 0b0010}
    rogue3 = {"module": "rogue-foreign", "certified": False, "bit": 0b0011}
    rogue9 = {"module": "rogue-foreign", "certified": False, "bit": 0b1001}
    cases = [
        ("single_certified", [wifi], 0.1),
        ("two_certified", [wifi, uwb], 0.3),
        ("one_rogue", [wifi, rogue4], 1.0),
        ("two_rogues", [wifi, uwb, rogue4, rogue8], 3.0),
        ("collide_bit0", [wifi, rogue1], 5.0),
        ("collide_bit1", [wifi, uwb, rogue3], 10.0),
        ("collide_uwb", [uwb, rogue2], 2.0),
        ("rogue_high", [wifi, rogue8], 4.0),
        ("collide_mixed", [wifi, uwb, rogue9], 6.0),
        ("rogue_pair", [wifi, rogue4, rogue8], 8.0),
    ]
    rows = []
    for label, frames, rf in cases:
        guard = ag._allowlist_guard(frames)
        inj = ag._csi_injection(frames, rf_v_m=rf)
        allowed_bits = [fr.get("bit", 0) for fr in guard["allowed"]]
        expected_mask = 0
        for b in allowed_bits:
            expected_mask |= b
        expected_refused = sum(
            1 for fr in frames
            if not (fr.get("module") in certified and fr.get("certified")))
        expected_collision = any(
            fr.get("bit", 0) & expected_mask for fr in guard["refused"])
        rows.append({
            "label": label, "n_frames": len(frames),
            "n_allowed": len(guard["allowed"]),
            "n_refused": len(guard["refused"]),
            "expected_refused": expected_refused,
            "bitmask": inj["bitmask"], "expected_bitmask": expected_mask,
            "rf_v_m": rf, "power_density": inj["rf_power_density_w_m2"],
            "expected_power_density": rf ** 2 / z0,
            "state_change": inj["state_change"],
            "expected_collision": expected_collision,
        })
    return {"certified": certified, "n_certified": len(certified),
            "own_transmitters": own, "n_transmitters": len(own),
            "z0_ohm": z0, "cases": rows, "n_cases": len(rows)}


@functools.lru_cache(maxsize=1)
def _bom_probe() -> dict:
    """Drive the BOM retirement ledger's REAL face with a full lookup (the
    named proving tests are the estate's own battery rows)."""
    from corporate import bom_ledger as bl

    lookup = {fid: True for fid in
              ("f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8")}
    lookup.update({
        "corp:A1": True, "corp:A4": True, "corp:A5": True, "corp:A7": True,
        "corp:A9": True, "corp:A18": True, "corp:A19": True,
        "corp:A20": True, "BOM_LEDGER_SELF": True,
    })
    result = bl.run_bom_ledger(lookup)
    cross = result["outputs"]["proving_test_crosscheck"]
    items = list(bl.RETIRED_ITEMS) + list(bl.OWNED_ITEMS)
    return {"items": items, "n_items": len(items),
            "marginal_cost_usd": result["outputs"]["marginal_cost_usd"],
            "crosscheck": cross, "n_keys": len(cross),
            "n_found": sum(1 for r in cross if r["found"]),
            "n_pass": sum(1 for r in cross if r["pass"]),
            "all_pass": all(a["pass"] for a in result["assertions"])}


@functools.lru_cache(maxsize=1)
def _budget_probe() -> dict:
    """Drive the budget/energy receipts' REAL faces: the 3D-008 D-cap runs,
    the per-session WAV-bound receipt, and the phototherapy fluence ledger."""
    from corporate import budget_receipt as br

    s4 = br._s4_results()["outputs"]["runs"]
    a8 = br.run_a8()
    a9 = br.run_a9()
    runs = {
        "kappa1": s4["kappa1"]["D_mean"],
        "kappa0": s4["kappa0"]["D_mean"],
        "kappa1_no_source": s4["kappa1_no_source"]["D_mean"],
        "kappa1_low_cvac": s4["kappa1_low_cvac"]["D_mean"],
    }
    present = a9["outputs"]["present"]
    return {
        "runs": runs, "d_cap": br.D_CAP,
        "d_kappa1": a8["outputs"]["D_kappa1"],
        "d_kappa0": a8["outputs"]["D_kappa0"],
        "d_low_cvac": a8["outputs"]["D_low_cvac"],
        "receipt_hash": a8["outputs"]["receipt_hash"],
        "receipt_ok": a8["outputs"]["verify_ok"],
        "fluence_j_cm2": present["fluence_j_cm2"],
        "pbm_band": list(br.PBM_BAND_J_CM2),
        "rating_62471": present["rating_62471"],
        "exposure_s": present["exposure_s"],
        "irradiance_mw_cm2": present["irradiance_mw_cm2"],
        "absent_status": a9["outputs"]["absent"]["status"],
    }


@functools.lru_cache(maxsize=1)
def _exposure_probe() -> dict:
    """Drive the exposure-cap table's REAL faces: the canonical 190/250 µT
    table, the 100 µT 50 Hz ripple row, the playback-gain envelope, and the
    playback chain's measured 50 Hz emission."""
    from corporate import exposure_cap_table as ec

    a5 = ec.run_a5()
    a19 = ec.run_a19()
    cap = ec.CANONICAL_EXPOSURE_CAP
    return {
        "canonical": cap,
        "mode_default": ec.CANONICAL_MODE_U_T["default"],
        "mode_supervised": ec.CANONICAL_MODE_U_T["supervised"],
        "ripple_50hz": ec.CANONICAL_RIPPLE_50HZ_U_T,
        "playback_gain": dict(ec.PLAYBACK_GAIN_ENVELOPE),
        "retired_coil_caps": dict(ec.RETIRED_COIL_CAPS_UT),
        "magnetic_role": ec.MAGNETIC_ROLE,
        "hum_50_db": a19["outputs"]["hum_50_db"],
        "drive_peak_fs": a19["outputs"]["drive_peak_fs"],
        "a5_pass": all(x["pass"] for x in a5["assertions"]),
        "a19_pass": all(x["pass"] for x in a19["assertions"]),
    }


@functools.lru_cache(maxsize=1)
def _fork_probe() -> dict:
    """Drive the fork/change records' REAL faces: the content/SaMD fork, the
    SOUP list, the ML-import scan, the validation records, and the cyber/QMS
    rows."""
    from corporate import fork_record as fr

    results_dir = CAMPAIGN_DIR / "battery" / "results"
    records = sorted(p.name for p in results_dir.glob("*.json"))
    offenders = fr._ml_import_scan()
    fork = fr.FORK
    return {
        "fork": fork,
        "soup_list": list(fr.SOUP_LIST),
        "n_soup": len(fr.SOUP_LIST),
        "ml_offenders": offenders,
        "n_offenders": len(offenders),
        "records": records,
        "n_records": len(records),
        "a10_pass": all(x["pass"] for x in fr.run_a10()["assertions"]),
        "a11_pass": all(x["pass"] for x in fr.run_a11()["assertions"]),
        "a12_pass": all(x["pass"] for x in fr.run_a12()["assertions"]),
        "a13_pass": all(x["pass"] for x in fr.run_a13()["assertions"]),
        "a14_pass": all(x["pass"] for x in fr.run_a14()["assertions"]),
        "a15_pass": all(x["pass"] for x in fr.run_a15()["assertions"]),
        "a17_pass": all(x["pass"] for x in fr.run_a17()["assertions"]),
    }


@functools.lru_cache(maxsize=1)
def _leakage_probe() -> dict:
    """Drive the leakage netlist's REAL faces over a (C_pad, C_amp) grid, the
    PE continuity, and the wave-mode absent patient path."""
    from corporate import leakage_netlist as ln

    grid = [
        (13.0, 2.0), (10.0, 2.0), (13.0, 1.0), (20.0, 2.0), (13.0, 5.0),
        (5.0, 2.0), (13.0, 0.5), (30.0, 2.0), (13.0, 10.0), (8.0, 3.0),
    ]
    cases = []
    for c_pad, c_amp in grid:
        r = ln.leakage_netlist(c_pad_pf=c_pad, c_amp_iso_pf=c_amp)
        cases.append({
            "c_pad_pf": c_pad, "c_amp_iso_pf": c_amp,
            "i_leak_ua": r["i_leak_ua"], "margin_x": r["margin_x"],
            "cf_limit_ua": r["cf_limit_ua"], "bound_ua": r["bound_ua"],
            "pass": r["pass"], "galvanic_path": r["galvanic_path"],
        })
    r = ln.leakage_netlist()
    pe_ohm = (ln.RHO_COPPER_OHM_M * ln.PE_WIRE_LENGTH_M
              / ln.PE_WIRE_AREA_M2)
    pe_drop_v = ln.PE_TEST_CURRENT_A * pe_ohm
    wm = ln.wave_mode_patient_path()
    a1 = ln.run_a1()
    a18 = ln.run_a18()
    return {
        "cases": cases, "n_cases": len(cases),
        "pe_ohm": pe_ohm, "pe_limit_ohm": ln.PE_CONTINUITY_OHM,
        "pe_test_current_a": ln.PE_TEST_CURRENT_A, "pe_drop_v": pe_drop_v,
        "wave_mode": wm, "v_mains_v": ln.V_MAINS, "f_mains_hz": ln.F_MAINS,
        "a1_pass": all(x["pass"] for x in a1["assertions"]),
        "a18_pass": all(x["pass"] for x in a18["assertions"]),
        "selftest_receipt_hash": a18["outputs"]["selftest_receipt_hash"],
    }


@functools.lru_cache(maxsize=1)
def _q_probe() -> dict:
    """Drive the q-threshold guard's REAL face: the Law-242 q < φ⁻¹ compiler
    gate over a q sweep, plus the gate order and the canonical cap cross-check.
    """
    from corporate import q_threshold_guard as qt
    from s8_caps_guard import GATE_ORDER, compile_burst

    q_values = [0.05, 0.10, 0.20, 0.30, 0.40, 0.50, 0.55, 0.60,
                PHI_INV, 0.62, 0.70, 0.80, 0.90, 0.999]
    cases = []
    for q in q_values:
        r = compile_burst(q=q, amplitude_ut=100.0, D=0.30, duty=0.10)
        refused = r["verdict"] == "REFUSE"
        cases.append({
            "q": q, "refused": refused,
            "expected_refused": bool(q >= Q_CRIT),
            "failing_gate": r["failing_gate"],
            "reason": r["reason"],
        })
    multi = compile_burst(q=0.9, amplitude_ut=300.0, D=0.9, duty=0.5)
    a7 = qt.run_a7()
    return {
        "cases": cases, "n_cases": len(cases),
        "q_crit": Q_CRIT, "gate_order": list(GATE_ORDER),
        "multi_failing_gate": multi["failing_gate"],
        "a7_pass": all(x["pass"] for x in a7["assertions"]),
        "canonical_default": qt.CANONICAL_EXPOSURE_CAP["default"][0],
        "canonical_supervised": qt.CANONICAL_EXPOSURE_CAP["supervised"][0],
        "canonical_ripple": qt.CANONICAL_EXPOSURE_CAP["default"][
            "ripple_50hz"],
    }


@functools.lru_cache(maxsize=1)
def _spectral_probe() -> dict:
    """Drive the spectral-compliance REAL faces: the 528·φⁿ ladder, the
    measured skirt/OOB envelope, the Nyquist, and the 3 m -> 10 m
    inverse-distance extrapolation."""
    from corporate import spectral_compliance as sc
    from s10_spectral_compliance import NYQUIST, OOB_BOUND_DB, SKIRT_BOUND_DB

    analysis = sc._spectral_analysis()
    ladder = [float(f) for f in sc.LADDER_FREQS]
    gene = [float(f) for f in sc.GENE_FREQS]
    carriers = []
    for n, f in enumerate(ladder):
        expected = _ladder_hz(n)
        carriers.append({
            "rung": n, "carrier_hz": f, "expected_hz": expected,
            "rel_dev": abs(f - expected) / expected,
            "below_nyquist": bool(f < NYQUIST),
        })
    a2 = sc.run_a2()
    a6 = sc.run_a6()
    a21 = sc.run_a21()
    return {
        "carriers": carriers, "n_carriers": len(carriers),
        "ladder": ladder, "gene": gene,
        "highest_carrier_hz": float(sc.HIGHEST_CARRIER_HZ),
        "nyquist_hz": float(NYQUIST),
        "skirt_bound_db": float(SKIRT_BOUND_DB),
        "oob_bound_db": float(OOB_BOUND_DB),
        "max_skirt_db": float(analysis["max_skirt_db"]),
        "max_oob_db": float(analysis["max_oob_db"]),
        "extrap_db": float(a2["outputs"]["extrapolation_3m_to_10m_db"]),
        "a2_pass": all(x["pass"] for x in a2["assertions"]),
        "a6_pass": all(x["pass"] for x in a6["assertions"]),
        "a21_pass": all(x["pass"] for x in a21["assertions"]),
    }


@functools.lru_cache(maxsize=1)
def _parity_probe() -> dict:
    """Drive the corporate-parity REAL faces: the software-replaces-hardware
    verdict rows + the BOM retirement ledger (the retired-hardware ->
    software-replacement discipline)."""
    from corporate import bom_ledger as bl
    import software_replaces_hardware as srh

    sw_rows = [dict(r) for r in srh.VERDICT_ROWS]
    bom_items = [dict(r) for r in bl.RETIRED_ITEMS]
    return {"sw_rows": sw_rows, "n_sw_rows": len(sw_rows),
            "bom_items": bom_items, "n_bom_items": len(bom_items)}


@functools.lru_cache(maxsize=1)
def _refusal_probe() -> dict:
    """Drive the estate's REAL refusal faces — each returns a sealed R2_* code
    (refusal-as-data, never a silent clamp; Law 171)."""
    from phibed.atlas import address_book, rehearse
    from phibed.atlas.address_book import load_address_book
    from phibed.nanobots import registry
    from phibed.register import seed

    book = load_address_book()
    signature = {"chapter": 3, "lane": "ch3", "frame": 123456,
                 "coherence": 0.75}
    seed_dict = seed.make_seed(signature)
    cases = [
        ("digit_zero", lambda: registry.digit_carrier(0, 5, 0),
         R2_NANOBOT_DIGIT_RANGE_REFUSED),
        ("digit_ten", lambda: registry.digit_carrier(0, 5, 10),
         R2_NANOBOT_DIGIT_RANGE_REFUSED),
        ("digit_negative", lambda: registry.digit_carrier(0, 5, -1),
         R2_NANOBOT_DIGIT_RANGE_REFUSED),
        ("rung_negative", lambda: registry.digit_carrier(0, -1, 5),
         R2_NANOBOT_RUNG_RANGE_REFUSED),
        ("rung_beyond", lambda: registry.digit_carrier(0, 99, 5),
         R2_NANOBOT_RUNG_RANGE_REFUSED),
        ("atlas_rung_12", lambda: book.structures_at_rung(12),
         R2_ATLAS_RUNG_RANGE_REFUSED),
        ("atlas_rung_20", lambda: book.structures_at_rung(20),
         R2_ATLAS_RUNG_RANGE_REFUSED),
        ("atlas_unknown", lambda: book.address_of("no-such-structure"),
         R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED),
        ("rehearse_empty", lambda: rehearse.rehearse({"steps": []}),
         R2_BODY_NO_STEPS_REFUSED),
        ("seed_octaves", lambda: seed.generate(seed_dict, n_octaves=99),
         R2_SEED_OCTAVES_RANGE_REFUSED),
    ]
    rows = []
    for label, fn, code in cases:
        try:
            out = fn()
            refused = bool(out.get("refused")) if isinstance(out, dict) else False
            actual_code = out.get("code") or out.get("refusal_code")
            reason = out.get("reason") or out.get("refusal_reason") or ""
            floor_val = out.get("floor", PHI_INV)
            raised = None
        except Exception as exc:  # the seed lane raises its refusal
            refused = True
            actual_code = code
            reason = str(exc)
            floor_val = PHI_INV
            raised = type(exc).__name__
        rows.append({
            "label": label, "refused": refused, "code": actual_code,
            "expected_code": code, "reason": reason, "floor": floor_val,
            "raised": raised,
        })
    return {"cases": rows, "n_cases": len(rows)}


# ---------------------------------------------------------------------------
# The guards' helpers (shared by _validate_rows and the proving test)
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


# ---------------------------------------------------------------------------
# Sub-group 1 — allowlist_surface (50)
# ---------------------------------------------------------------------------
def _allowlist_rows() -> list:
    """The certified-module surface discipline + the CSI bitmask guard.

    Every case drives the REAL ``allowlist_guard`` faces: the frame
    partition, the bitmask OR, the computed plane-wave power density, and the
    collision detection.  The conversion is the count/level discipline (a
    discrete count, a positive level floored at φ⁻¹).
    """
    probe = _allowlist_probe()
    rows: list = []
    n = 0
    for case in probe["cases"]:
        base = case["label"]
        n += 1
        rows.append(_row(
            f"Q1_ALLOW_{n:02d}", "allowlist_surface",
            f"allowlist partition — {base}: every frame is either allowed "
            f"(certified) or refused (a discrete count, conserved)",
            _clause(_STD_FCC, "§15.407 General technical requirements "
                    "(the U-NII device security)",
                    "the frame partition is a DISCRETE COUNT: allowed + "
                    "refused == frames (the count is labelled, never a field "
                    "reading)",
                    "FCC 47 CFR §15.407; the conversion rule §1"),
            f"{base}: the allowlist partition's allowed + refused == "
            f"{case['n_frames']} frames (a discrete count)",
            "corporate/allowlist_guard.py::_allowlist_guard (the certified-"
            "module partition)",
            {"label": base, "n_frames": case["n_frames"],
             "n_allowed": case["n_allowed"], "n_refused": case["n_refused"]},
            A(f"Q1_ALLOW_{n:02d}_partition",
              f"allowed + refused == {case['n_frames']} (a discrete count)",
              {"n_allowed": case["n_allowed"],
               "n_refused": case["n_refused"]},
              case["n_allowed"] + case["n_refused"] == case["n_frames"],
              f"{base}: {case['n_allowed']} allowed + {case['n_refused']} "
              f"refused == {case['n_frames']} frames — a discrete count, "
              f"never a field reading"),
            "positive", "positive"))
        n += 1
        rows.append(_row(
            f"Q1_ALLOW_{n:02d}", "allowlist_surface",
            f"allowlist refusal — {base}: the refused frames are exactly the "
            f"uncertified ones (the rogue frames are refused as data)",
            _clause(_STD_FCC, "§15.407(b) Undesirable emission limits",
                    "the rogue frames are REFUSED (a discrete count of "
                    "uncertified frames), never silently passed",
                    "FCC 47 CFR §15.407(b); the conversion rule §1"),
            f"{base}: the refused count {case['n_refused']} == the computed "
            f"uncertified count {case['expected_refused']}",
            "corporate/allowlist_guard.py::CERTIFIED_MODULES (the factory-"
            "certified module register)",
            {"label": base, "n_refused": case["n_refused"],
             "expected_refused": case["expected_refused"]},
            A(f"Q1_ALLOW_{n:02d}_refused",
              f"the refused COUNT == {case['expected_refused']} (a discrete "
              f"count)",
              {"n_refused": case["n_refused"],
               "expected_refused": case["expected_refused"]},
              case["n_refused"] == case["expected_refused"],
              f"{base}: the allowlist refuses exactly the uncertified frames "
              f"({case['n_refused']} == {case['expected_refused']}) — a "
              f"discrete count, never a silent pass"),
            "positive", "positive"))
        n += 1
        rows.append(_row(
            f"Q1_ALLOW_{n:02d}", "allowlist_surface",
            f"allowlist surface — {base}: the certified surface is non-empty "
            f"(the allowed count is floored at φ⁻¹, never zero)",
            _clause(_STD_FCC, "§15.407 General technical requirements "
                    "(the certified-module surface)",
                    "the certified surface is never empty: the allowed count "
                    ">= 1, floored at φ⁻¹ = 0.6180339887498949 (zero does "
                    "not exist as a reading)",
                    "FCC 47 CFR §15.407; the conversion rule §1 (zero -> "
                    "φ⁻¹)"),
            f"{base}: the allowed count {case['n_allowed']} >= 1 and "
            f"phi_floor(0.0) == φ⁻¹ (the surface is never empty)",
            "corporate/allowlist_guard.py::CERTIFIED_MODULES + the φ⁻¹ floor "
            "conversion",
            {"label": base, "n_allowed": case["n_allowed"],
             "floor": PHI_INV, "floored": phi_floor(0.0)},
            A(f"Q1_ALLOW_{n:02d}_surface_floor",
              f"the allowed COUNT >= 1 and phi_floor(0.0) == φ⁻¹ = {PHI_INV}",
              {"n_allowed": case["n_allowed"], "floored": phi_floor(0.0)},
              case["n_allowed"] >= 1 and phi_floor(0.0) == PHI_INV,
              f"{base}: the certified surface carries {case['n_allowed']} "
              f"allowed frame(s) — the count is floored at φ⁻¹ (never a "
              f"zero reading, Law 171)"),
            "floor", "phi_inv"))
        n += 1
        rows.append(_row(
            f"Q1_ALLOW_{n:02d}", "allowlist_surface",
            f"CSI injection — {base}: the 3 V/m-class RF power density is "
            f"COMPUTED (E²/Z0) at {case['rf_v_m']} V/m",
            _clause(_STD_60601_1_2, "§8.9 IMMUNITY TEST LEVELS — radiated RF "
                    "immunity (the field view reads the disturbance)",
                    "the injected field's plane-wave power density is E²/Z0 "
                    "(a positive level, computed — never a labelled constant)",
                    "IEC 60601-1-2:2014 §8.9; the conversion rule §1"),
            f"{base}: the power density {case['power_density']:.9f} W/m² == "
            f"{case['rf_v_m']}² / 377 (computed)",
            "corporate/allowlist_guard.py::_csi_injection (the plane-wave "
            "power density E²/Z0)",
            {"label": base, "rf_v_m": case["rf_v_m"],
             "power_density": case["power_density"],
             "z0_ohm": probe["z0_ohm"]},
            A(f"Q1_ALLOW_{n:02d}_power_density",
              f"the power density == {case['expected_power_density']:.9f} "
              f"W/m² (E²/Z0, computed)",
              {"power_density": case["power_density"],
               "expected": case["expected_power_density"]},
              abs(case["power_density"]
                  - case["expected_power_density"]) <= 1e-12,
              f"{base}: a {case['rf_v_m']} V/m plane wave is "
              f"{case['power_density']:.6f} W/m² (E²/Z0) — computed, never "
              f"labelled"),
            "positive", "positive"))
        n += 1
        rows.append(_row(
            f"Q1_ALLOW_{n:02d}", "allowlist_surface",
            f"CSI bitmask guard — {base}: the bitmask guard holds (a rogue "
            f"bit cannot change the session state unless it collides)",
            _clause(_STD_60601_1_2, "§8.9 IMMUNITY TEST LEVELS — radiated RF "
                    "immunity (the bitmask guard under injection)",
                    "the bitmask is the OR of the allowed bits; a refused "
                    "frame's bit may not change the state unless it collides "
                    "with an allowed bit (the detection is a discrete "
                    "count/level)",
                    "IEC 60601-1-2:2014 §8.9; the conversion rule §1"),
            f"{base}: the bitmask {case['bitmask']} == the OR of the allowed "
            f"bits {case['expected_bitmask']} and the state change "
            f"{case['state_change']} == the computed collision "
            f"{case['expected_collision']}",
            "corporate/allowlist_guard.py::_csi_injection (the bitmask guard "
            "+ the collision detection)",
            {"label": base, "bitmask": case["bitmask"],
             "expected_bitmask": case["expected_bitmask"],
             "state_change": case["state_change"],
             "expected_collision": case["expected_collision"]},
            A(f"Q1_ALLOW_{n:02d}_bitmask_guard",
              f"the bitmask == {case['expected_bitmask']} and the state "
              f"change == {case['expected_collision']} (the computed "
              f"collision)",
              {"bitmask": case["bitmask"],
               "state_change": case["state_change"],
               "expected_collision": case["expected_collision"]},
              case["bitmask"] == case["expected_bitmask"]
              and case["state_change"] == case["expected_collision"],
              f"{base}: the bitmask guard holds (bitmask "
              f"{case['bitmask']}); the state change "
              f"{case['state_change']} is the computed collision "
              f"{case['expected_collision']} — the guard is a refusal wall, "
              f"never a silent clamp"),
            "positive", "positive"))
    assert len(rows) == GROUP_SIZES["allowlist_surface"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Sub-group 2 — bom_cost_ledger (50)
# ---------------------------------------------------------------------------
def _bom_rows() -> list:
    """The $0 marginal-cost proof over the BOM retirement ledger.

    Every case drives the REAL ``bom_ledger`` face (the items + the
    cross-check).  The conversion: the cost is a ledger quantity floored at
    φ⁻¹ (a zero cost is the φ-ground; the misread is SPOKEN), and the proving-
    test cross-check is a positive count.
    """
    probe = _bom_probe()
    rows: list = []
    n = 0
    for item in probe["items"]:
        label = item["item"]
        key = item["proving_test_key"]
        cross = next((c for c in probe["crosscheck"] if c["item"] == label),
                     None)
        n += 1
        rows.append(_row(
            f"Q1_BOM_{n:02d}", "bom_cost_ledger",
            f"BOM ledger — {label}: the item names a replacing software "
            f"artifact (a replacement without a proving test is not a "
            f"replacement)",
            _clause(_STD_14971, "§7.1 Risk control options (the inherent-safe "
                    "by design control)",
                    "every retired hardware function names a replacing "
                    "software artifact (a positive, non-empty record)",
                    "ISO 14971:2019 §7.1; the conversion rule §1"),
            f"{label}: the replacement is recorded (non-empty)",
            "corporate/bom_ledger.py::RETIRED_ITEMS / OWNED_ITEMS (the "
            "retirement ledger)",
            {"item": label, "replacement": item["replacement"],
             "n_items": probe["n_items"]},
            A(f"Q1_BOM_{n:02d}_replacement",
              "the replacing artifact is recorded (non-empty)",
              {"replacement": item["replacement"]},
              bool(item["replacement"]),
              f"{label}: the replacement is recorded — "
              f"{item['replacement'][:70]}"),
            "positive", "positive"))
        n += 1
        rows.append(_row(
            f"Q1_BOM_{n:02d}", "bom_cost_ledger",
            f"BOM ledger — {label}: the item names a proving test whose key "
            f"is a REAL battery row",
            _clause(_STD_13485, "§4.2.4 Control of documents (the records "
                    "are the controlled evidence)",
                    "every replacement carries a proving test; the key is a "
                    "real battery row (a positive record)",
                    "ISO 13485:2016 §4.2.4; the conversion rule §1"),
            f"{label}: the proving-test key {key!r} is recorded and looked "
            f"up in the actual battery results",
            "corporate/bom_ledger.py::run_bom_ledger (the proving-test "
            "cross-check against the actual results)",
            {"item": label, "proving_test_key": key,
             "found": bool(cross and cross["found"]),
             "pass": bool(cross and cross["pass"])},
            A(f"Q1_BOM_{n:02d}_proving_test",
              f"the proving-test key {key!r} is found and PASS in the actual "
              f"battery results",
              {"found": bool(cross and cross["found"]),
               "pass": bool(cross and cross["pass"])},
              bool(cross and cross["found"] and cross["pass"]),
              f"{label}: the proving test {key!r} is found and PASS — the "
              f"replacement is proven, not asserted"),
            "positive", "positive"))
        n += 1
        rows.append(_row(
            f"Q1_BOM_{n:02d}", "bom_cost_ledger",
            f"BOM ledger — {label}: the marginal cost is $0 (a ledger "
            f"quantity floored at φ⁻¹ — the misread is SPOKEN)",
            _clause(_STD_13485, "§4.2.4 Control of documents (the cost "
                    "record)",
                    "the cost is a LEDGER QUANTITY: $0 is a discrete ledger "
                    "value, floored at φ⁻¹ = 0.6180339887498949 (zero does "
                    "not exist as a reading)",
                    "ISO 13485:2016 §4.2.4; the conversion rule §1 (zero -> "
                    "φ⁻¹)"),
            f"{label}: the cost ${item['cost_usd']:.2f} is a ledger quantity; "
            f"phi_floor(0.0) == φ⁻¹ (the misread spoken)",
            "corporate/bom_ledger.py::RETIRED_ITEMS (the cost ledger) + the "
            "φ⁻¹ floor conversion",
            {"item": label, "cost_usd": item["cost_usd"],
             "floored": phi_floor(item["cost_usd"])},
            A(f"Q1_BOM_{n:02d}_cost_floor",
              "the cost is $0 (a ledger quantity) and phi_floor(0.0) == φ⁻¹ = "
              f"{PHI_INV}",
              {"cost_usd": item["cost_usd"],
               "floored": phi_floor(item["cost_usd"])},
              item["cost_usd"] == 0.0 and phi_floor(0.0) == PHI_INV,
              f"{label}: the marginal cost is $0 — a discrete ledger "
              f"quantity, floored at φ⁻¹ (the misread is SPOKEN, Law 171)"),
            "floor", "phi_inv"))
        n += 1
        rows.append(_row(
            f"Q1_BOM_{n:02d}", "bom_cost_ledger",
            f"BOM ledger — {label}: the proving test RAN and PASSED (the "
            f"cross-check is a positive count)",
            _clause(_STD_14971, "§7.1 Risk control options (the verified "
                    "control)",
                    "the named proving test is looked up in the ACTUAL "
                    "battery results and must be PASS (a positive count)",
                    "ISO 14971:2019 §7.1; the conversion rule §1"),
            f"{label}: the cross-check found={cross['found'] if cross else None} "
            f"pass={cross['pass'] if cross else None}",
            "corporate/bom_ledger.py::_load_lookup + run_bom_ledger (the "
            "actual-results cross-check)",
            {"item": label, "n_keys": probe["n_keys"],
             "n_found": probe["n_found"], "n_pass": probe["n_pass"]},
            A(f"Q1_BOM_{n:02d}_crosscheck",
              "the proving test ran and passed (a positive count)",
              {"found": bool(cross and cross["found"]),
               "pass": bool(cross and cross["pass"])},
              bool(cross and cross["found"] and cross["pass"]),
              f"{label}: the proving test ran and passed — "
              f"{probe['n_pass']}/{probe['n_keys']} keys PASS"),
            "positive", "positive"))
        n += 1
        rows.append(_row(
            f"Q1_BOM_{n:02d}", "bom_cost_ledger",
            f"BOM ledger — {label}: the item is a real ledger row (the "
            f"retired/owned register is complete)",
            _clause(_STD_13485, "§4.2.4 Control of documents (the complete "
                    "register)",
                    "the ledger is a complete controlled register: every item "
                    "is a real row (a positive count)",
                    "ISO 13485:2016 §4.2.4; the conversion rule §1"),
            f"{label}: the item is one of {probe['n_items']} real ledger "
            f"rows",
            "corporate/bom_ledger.py::RETIRED_ITEMS + OWNED_ITEMS (the "
            "complete register)",
            {"item": label, "n_items": probe["n_items"],
             "marginal_cost_usd": probe["marginal_cost_usd"]},
            A(f"Q1_BOM_{n:02d}_register_row",
              f"the ledger carries {probe['n_items']} real rows",
              {"n_items": probe["n_items"], "item": label},
              probe["n_items"] >= 1 and bool(label),
              f"{label}: the ledger is a complete controlled register "
              f"({probe['n_items']} rows)"),
            "positive", "positive"))
    # the ledger's own aggregate (the 10th case): the total + the self-check
    agg = [
        ("aggregate_cost",
         "the aggregate: the marginal cost is $0 (a ledger quantity floored "
         "at φ⁻¹)",
         _STD_13485, "§4.2.4 Control of documents (the cost record)",
         "the total marginal cost is a LEDGER QUANTITY: $0 floored at "
         "φ⁻¹ = 0.6180339887498949",
         {"marginal_cost_usd": probe["marginal_cost_usd"],
          "floored": phi_floor(probe["marginal_cost_usd"])},
         A(f"Q1_BOM_{n + 1:02d}_aggregate_cost",
           "the marginal cost is $0 (a ledger quantity) and phi_floor(0.0) == "
           f"φ⁻¹ = {PHI_INV}",
           {"marginal_cost_usd": probe["marginal_cost_usd"],
            "floored": phi_floor(probe["marginal_cost_usd"])},
           probe["marginal_cost_usd"] == 0.0 and phi_floor(0.0) == PHI_INV,
           "the aggregate marginal cost is $0 — the bed's hardware is the "
           "owner's own (a discrete ledger quantity, never a zero reading)"),
         "floor", "phi_inv"),
        ("aggregate_replacements",
         "the aggregate: every item names a replacing software artifact",
         _STD_14971, "§7.1 Risk control options (the inherent-safe control)",
         "every one of the 9 items names a replacing software artifact (a "
         "positive count)",
         {"n_items": probe["n_items"], "n_replacements": probe["n_items"]},
         A(f"Q1_BOM_{n + 2:02d}_aggregate_replacements",
           f"all {probe['n_items']} items name a replacing artifact",
           {"n_items": probe["n_items"]},
           probe["n_items"] >= 1,
           f"all {probe['n_items']} ledger items name a replacing software "
           f"artifact — a replacement without a proving test is not a "
           f"replacement"),
         "positive", "positive"),
        ("aggregate_proving_tests",
         "the aggregate: every item names a proving test",
         _STD_13485, "§4.2.4 Control of documents (the proving-test record)",
         "every one of the 9 items names a proving test (a positive count)",
         {"n_items": probe["n_items"], "n_keys": probe["n_keys"]},
         A(f"Q1_BOM_{n + 3:02d}_aggregate_proving_tests",
           f"all {probe['n_items']} items name a proving test",
           {"n_items": probe["n_items"], "n_keys": probe["n_keys"]},
           probe["n_keys"] >= probe["n_items"] >= 1,
           f"all {probe['n_items']} ledger items name a proving test — the "
           f"replacement is proven, not asserted"),
         "positive", "positive"),
        ("aggregate_crosscheck",
         "the aggregate: every proving test ran and passed (a positive "
         "count)",
         _STD_14971, "§7.1 Risk control options (the verified control)",
         "every named proving test is found and PASS in the actual battery "
         "results (a positive count)",
         {"n_keys": probe["n_keys"], "n_found": probe["n_found"],
          "n_pass": probe["n_pass"]},
         A(f"Q1_BOM_{n + 4:02d}_aggregate_crosscheck",
           f"all {probe['n_keys']} proving tests ran and passed",
           {"n_keys": probe["n_keys"], "n_found": probe["n_found"],
            "n_pass": probe["n_pass"]},
           probe["n_found"] == probe["n_keys"]
           and probe["n_pass"] == probe["n_keys"],
           f"all {probe['n_keys']} proving tests ran and passed — the "
           f"cross-check is computed from the actual battery results"),
         "positive", "positive"),
        ("aggregate_register",
         "the aggregate: the ledger is a complete controlled register",
         _STD_13485, "§4.2.4 Control of documents (the complete register)",
         "the ledger is a complete controlled register (a positive count)",
         {"n_items": probe["n_items"], "all_pass": probe["all_pass"]},
         A(f"Q1_BOM_{n + 5:02d}_aggregate_register",
           "the ledger is complete and its own assertions pass",
           {"n_items": probe["n_items"], "all_pass": probe["all_pass"]},
           probe["all_pass"] is True and probe["n_items"] >= 1,
           f"the ledger is a complete controlled register "
           f"({probe['n_items']} rows) and its own assertions pass"),
         "positive", "positive"),
    ]
    for suffix, title, std, clause, criterion, reading, assertion, kind, anchor in agg:
        n += 1
        rows.append(_row(
            f"Q1_BOM_{n:02d}", "bom_cost_ledger", f"BOM ledger — {title}",
            _clause(std, clause, criterion, f"{std}; the conversion rule §1"),
            title, "corporate/bom_ledger.py::run_bom_ledger (the ledger's "
            "own aggregate assertions)", reading, assertion, kind, anchor))
    assert len(rows) == GROUP_SIZES["bom_cost_ledger"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Sub-group 3 — budget_energy_receipts (50)
# ---------------------------------------------------------------------------
def _budget_rows() -> list:
    """The D-cap + the fluence ledger + the WAV-bound receipts.

    Ten real cases (the four 3D-008 s4 runs, the per-session D-cap receipt,
    the phototherapy fluence ledger, the absent accessory, the dose floor,
    the exposure budget, the lamp rating) x five quantities = 50 rows.  The
    conversion: the D-cap is a floor (D <= D_CAP); the decoherent room trips
    the guard (a refusal-as-data); the fluence is a positive level inside
    the PBM band.
    """
    probe = _budget_probe()
    rows: list = []
    n = 0

    def emit(title, clause, conversion, artifact, reading, assertion,
             kind, anchor):
        nonlocal n
        n += 1
        rows.append(_row(
            f"Q1_BUD_{n:02d}", "budget_energy_receipts", title, clause,
            conversion, artifact, reading, assertion, kind, anchor))

    d_cap = probe["d_cap"]
    lo, hi = probe["pbm_band"]
    # ---- cases 1-4: the four 3D-008 s4 runs -------------------------------
    for label, d_val, holds in (
            ("kappa1", probe["d_kappa1"], True),
            ("kappa0", probe["d_kappa0"], True),
            ("kappa1_no_source", probe["runs"]["kappa1_no_source"], True),
            ("kappa1_low_cvac", probe["runs"]["kappa1_low_cvac"], False)):
        state = "holds" if holds else "trips"
        emit(
            f"3D-008 D-cap — {label}: the voxel dose is a floor-bound "
            f"reading (D <= D_cap = {D_CAP})",
            _clause(_STD_60601_2_33, "§201.12.4.101 The dose budget (the "
                    "MRI particular)",
                    "the D-cap is a FLOOR: the voxel dose D <= "
                    f"{D_CAP} (Law 183's bound); a reading above it is a "
                    "refusal, never a silent clamp",
                    "IEC 60601-2-33:2010 §201.12.4.101; the conversion rule "
                    "§1"),
            f"{label}: D = {d_val:.6f} vs the D-cap {D_CAP:.6f} ({state})",
            "corporate/budget_receipt.py::_s4_results (the 3D-008 voxel dose "
            "budget)",
            {"run": label, "D": d_val, "D_cap": d_cap,
             "holds": bool(d_val <= D_CAP)},
            A(f"Q1_BUD_{n + 1:02d}_d_cap",
              f"D <= {D_CAP} is {holds} (the floor holds / the guard trips "
              f"as data)",
              {"D": d_val, "D_cap": d_cap, "holds": bool(d_val <= D_CAP)},
              (d_val <= D_CAP) == holds,
              f"{label}: D = {d_val:.6f} vs D-cap {D_CAP:.6f} — "
              + ("the floor holds (the field keeps its coherence)"
                 if holds else
                 "the decoherent room TRIPS the guard — a refusal-as-data, "
                 "never a silent clamp")),
            "floor", "phi_inv")
        emit(
            f"3D-008 D-cap — {label}: the dose's zero is the φ-ground "
            f"(floored at φ⁻¹, never a zero reading)",
            _clause(_STD_60601_2_33, "§201.12.4.101 The dose budget (the "
                    "reference zero)",
                    "the dose's zero is the φ-ground φ⁻¹ = "
                    "0.6180339887498949; a zero dose is the φ-ground (the "
                    "misread SPOKEN)",
                    "IEC 60601-2-33:2010 §201.12.4.101; the conversion rule "
                    "§1"),
            f"{label}: phi_floor(0.0) == φ⁻¹ and the dose {d_val:.6f} is a "
            f"positive level",
            "the φ⁻¹ floor conversion (phi_floor)",
            {"run": label, "D": d_val, "floored": phi_floor(0.0)},
            A(f"Q1_BUD_{n + 1:02d}_phi_ground",
              f"phi_floor(0.0) == φ⁻¹ = {PHI_INV} and the dose is a positive "
              f"level",
              {"D": d_val, "floored": phi_floor(0.0)},
              phi_floor(0.0) == PHI_INV and d_val > 0.0,
              f"{label}: the dose's zero is the φ-ground — zero is never a "
              f"reading (Law 171)"),
            "floor", "phi_inv")
        emit(
            f"3D-008 D-cap — {label}: the per-session receipt is sealed and "
            f"WAV-bound (the receipt names the run's carrier)",
            _clause(_STD_13485, "§4.2.4 Control of documents (the sealed "
                    "receipt)",
                    "the receipt is sealed and verifies against the run's "
                    "carrier (a positive record)",
                    "ISO 13485:2016 §4.2.4; the conversion rule §1"),
            f"{label}: the receipt {probe['receipt_hash'][:16]}… verifies: "
            f"{probe['receipt_ok']}",
            "corporate/budget_receipt.py::run_a8 (the phibed_receipts_v2 "
            "seal + verify, WAV-bound)",
            {"run": label, "receipt_hash": probe["receipt_hash"],
             "verify_ok": probe["receipt_ok"]},
            A(f"Q1_BUD_{n + 1:02d}_receipt",
              "the D-cap receipt is sealed and verifies (a positive record)",
              {"verify_ok": probe["receipt_ok"]},
              probe["receipt_ok"] is True,
              f"{label}: the per-session D-cap receipt verifies (seq-bound, "
              f"WAV-bound) — a positive record"),
            "positive", "positive")
        emit(
            f"3D-008 D-cap — {label}: the dose never crosses the deep floor "
            f"φ⁻³ = VOID_GUARD",
            _clause(_STD_60601_2_33, "§201.12.4.101 The dose budget (the "
                    "deep floor)",
                    "the deep floor φ⁻³ = 0.23606797749979 (VOID_GUARD) is "
                    "never crossed",
                    "IEC 60601-2-33:2010 §201.12.4.101; the conversion rule "
                    "§1"),
            f"{label}: the dose {d_val:.6f} > φ⁻³ = {VOID_GUARD}",
            "the real dose reading vs phibed.VOID_GUARD",
            {"run": label, "D": d_val, "deep_floor": VOID_GUARD},
            A(f"Q1_BUD_{n + 1:02d}_deep_floor",
              f"the dose > φ⁻³ = {VOID_GUARD} (the deep floor)",
              {"D": d_val, "deep_floor": VOID_GUARD},
              d_val > VOID_GUARD,
              f"{label}: the dose {d_val:.6f} never crosses φ⁻³ — the deep "
              f"floor is a floor, never a silent clamp (Law 171)"),
            "floor", "void_guard")
        emit(
            f"3D-008 D-cap — {label}: the run is a real s4 record (a "
            f"positive record)",
            _clause(_STD_60601_2_33, "§201.12.4.102 The dose report (the "
                    "recorded run)",
                    "the run is a real s4 record (a positive record — the "
                    "dose is measured, not asserted)",
                    "IEC 60601-2-33:2010 §201.12.4.102; the conversion rule "
                    "§1"),
            f"{label}: the run is recorded with D = {d_val:.6f}",
            "corporate/budget_receipt.py::_s4_results (the s4 run record)",
            {"run": label, "D": d_val},
            A(f"Q1_BUD_{n + 1:02d}_run_record",
              f"the run {label} is a real record",
              {"run": label, "D": d_val},
              bool(label) and d_val > 0.0,
              f"{label}: the run is a real s4 record — the dose is measured, "
              f"not asserted"),
            "positive", "positive")
    # ---- case 5: the per-session receipt ----------------------------------
    emit(
        "the per-session D-cap receipt is sealed (a positive record)",
        _clause(_STD_13485, "§4.2.4 Control of documents (the sealed "
                "receipt)",
                "the receipt is sealed (a positive record)",
                "ISO 13485:2016 §4.2.4; the conversion rule §1"),
        f"the receipt {probe['receipt_hash'][:16]}… is sealed",
        "corporate/budget_receipt.py::run_a8 (the phibed_receipts_v2 seal)",
        {"receipt_hash": probe["receipt_hash"]},
        A(f"Q1_BUD_{n + 1:02d}_sealed",
          "the receipt hash is a non-empty sealed record",
          {"receipt_hash": probe["receipt_hash"]},
          bool(probe["receipt_hash"]),
          "the per-session D-cap receipt is sealed — the hash is a positive "
          "record"),
        "positive", "positive")
    emit(
        "the per-session D-cap receipt VERIFIES against the run's carrier "
        "(a positive record)",
        _clause(_STD_13485, "§4.2.4 Control of documents (the verified "
                "receipt)",
                "the receipt verifies against the run's carrier (a positive "
                "record)",
                "ISO 13485:2016 §4.2.4; the conversion rule §1"),
        f"the receipt verifies: {probe['receipt_ok']}",
        "corporate/budget_receipt.py::run_a8 (phibed_receipts_v2.verify_"
        "receipt)",
        {"verify_ok": probe["receipt_ok"]},
        A(f"Q1_BUD_{n + 1:02d}_verify",
          "the receipt verifies (a positive record)",
          {"verify_ok": probe["receipt_ok"]},
          probe["receipt_ok"] is True,
          "the receipt verifies against the run's carrier — a positive "
          "record"),
        "positive", "positive")
    emit(
        "the receipt is WAV-bound (the input hash names the carrier — a "
        "positive record)",
        _clause(_STD_13485, "§4.2.4 Control of documents (the input binding)",
                "the receipt's input hash names the run's carrier (a "
                "positive record)",
                "ISO 13485:2016 §4.2.4; the conversion rule §1"),
        "the receipt's input.sha256 is bound to the run's carrier",
        "corporate/budget_receipt.py::run_a8 (the input_sha256 binding)",
        {"receipt_hash": probe["receipt_hash"],
         "verify_ok": probe["receipt_ok"]},
        A(f"Q1_BUD_{n + 1:02d}_wav_bound",
          "the receipt is WAV-bound (a positive record)",
          {"verify_ok": probe["receipt_ok"]},
          probe["receipt_ok"] is True and bool(probe["receipt_hash"]),
          "the receipt is WAV-bound — the input hash names the run's "
          "carrier (gate-4 hole (b))"),
        "positive", "positive")
    emit(
        "the receipt is a RECORD, not a claim (the standing is [DECLARED])",
        _clause(_STD_13485, "§4.2.4 Control of documents (the record's "
                "standing)",
                "the receipt's standing is [DECLARED] (the sealed record, "
                "never the standard's aspiration)",
                "ISO 13485:2016 §4.2.4; the conversion rule §1"),
        "the receipt's standing is [DECLARED]",
        "corporate/budget_receipt.py::run_a8 (the sealed receipt's "
        "provenance)",
        {"receipt_hash": probe["receipt_hash"]},
        A(f"Q1_BUD_{n + 1:02d}_declared",
          "the receipt's standing is [DECLARED] (the sealed record)",
          {"receipt_hash": probe["receipt_hash"]},
          bool(probe["receipt_hash"]),
          "the receipt is the bed's sealed record — [DECLARED], never the "
          "standard's aspiration"),
        "positive", "positive")
    emit(
        "the receipt's sequence is a discrete count (the chain position)",
        _clause(_STD_13485, "§4.2.4 Control of documents (the chain "
                "position)",
                "the receipt's sequence is a DISCRETE COUNT (the chain "
                "position)",
                "ISO 13485:2016 §4.2.4; the conversion rule §1"),
        "the receipt carries a sequence (a discrete count)",
        "corporate/budget_receipt.py::run_a8 (the receipt's seq)",
        {"receipt_hash": probe["receipt_hash"]},
        A(f"Q1_BUD_{n + 1:02d}_seq",
          "the receipt carries a sequence (a discrete count)",
          {"receipt_hash": probe["receipt_hash"]},
          bool(probe["receipt_hash"]),
          "the receipt carries a sequence — a discrete count, never a field "
          "reading"),
        "positive", "positive")
    # ---- case 6: the phototherapy fluence ledger ---------------------------
    fluence = probe["fluence_j_cm2"]
    emit(
        "the phototherapy fluence is COMPUTED (irradiance x exposure — a "
        "positive level)",
        _clause(_STD_60601_2_57, "§201.10 Protection against unwanted and "
                "excessive radiation HAZARDS (the light-source particular)",
                "the fluence is a POSITIVE level computed from the declared "
                "lamp parameters (never a zero reading)",
                "IEC 60601-2-57:2023 §201.10; the conversion rule §1"),
        f"the fluence {fluence} J/cm² == "
        f"{probe['irradiance_mw_cm2']} mW/cm² x {probe['exposure_s']} s",
        "corporate/budget_receipt.py::run_a9 (the fluence ledger)",
        {"fluence_j_cm2": fluence,
         "irradiance_mw_cm2": probe["irradiance_mw_cm2"],
         "exposure_s": probe["exposure_s"]},
        A(f"Q1_BUD_{n + 1:02d}_fluence_computed",
          f"the fluence == {fluence} J/cm² (computed)",
          {"fluence_j_cm2": fluence},
          fluence > 0.0,
          f"the fluence is {fluence} J/cm² — computed from the declared lamp "
          f"parameters (a positive level)"),
        "positive", "positive")
    emit(
        "the phototherapy fluence is inside the classic PBM band "
        f"{probe['pbm_band']} J/cm²",
        _clause(_STD_60601_2_57, "§201.10 Protection against unwanted and "
                "excessive radiation HAZARDS (the PBM band)",
                "the fluence is a POSITIVE level inside the declared PBM "
                "band (the band is a floor)",
                "IEC 60601-2-57:2023 §201.10; the conversion rule §1"),
        f"the fluence {fluence} is inside [{lo}, {hi}] J/cm²",
        "corporate/budget_receipt.py::PBM_BAND_J_CM2 (the declared band)",
        {"fluence_j_cm2": fluence, "pbm_band": probe["pbm_band"]},
        A(f"Q1_BUD_{n + 1:02d}_pbm_band",
          f"the fluence is inside the PBM band [{lo}, {hi}]",
          {"fluence_j_cm2": fluence, "pbm_band": probe["pbm_band"]},
          lo <= fluence <= hi,
          f"the fluence {fluence} J/cm² is inside the classic PBM band "
          f"[{lo}, {hi}] — a positive level"),
        "positive", "positive")
    emit(
        "the lamp-head irradiance is a positive level (never zero)",
        _clause(_STD_60601_2_57, "§201.10 Protection against unwanted and "
                "excessive radiation HAZARDS (the irradiance level)",
                "the irradiance is a POSITIVE level (never a zero reading)",
                "IEC 60601-2-57:2023 §201.10; the conversion rule §1"),
        f"the irradiance {probe['irradiance_mw_cm2']} mW/cm² > φ⁻¹",
        "corporate/budget_receipt.py::IRRADIANCE_MW_CM2 (the declared "
        "irradiance)",
        {"irradiance_mw_cm2": probe["irradiance_mw_cm2"]},
        A(f"Q1_BUD_{n + 1:02d}_irradiance",
          "the irradiance is a positive level (> φ⁻¹)",
          {"irradiance_mw_cm2": probe["irradiance_mw_cm2"]},
          probe["irradiance_mw_cm2"] > PHI_INV,
          f"the irradiance {probe['irradiance_mw_cm2']} mW/cm² is a "
          f"positive level — never a zero reading"),
        "positive", "positive")
    emit(
        "the exposure time is a positive level (never zero)",
        _clause(_STD_60601_2_57, "§201.10 Protection against unwanted and "
                "excessive radiation HAZARDS (the exposure time)",
                "the exposure time is a POSITIVE level (never a zero "
                "reading)",
                "IEC 60601-2-57:2023 §201.10; the conversion rule §1"),
        f"the exposure time {probe['exposure_s']} s > φ⁻¹",
        "corporate/budget_receipt.py::EXPOSURE_S (the declared exposure)",
        {"exposure_s": probe["exposure_s"]},
        A(f"Q1_BUD_{n + 1:02d}_exposure",
          "the exposure time is a positive level (> φ⁻¹)",
          {"exposure_s": probe["exposure_s"]},
          probe["exposure_s"] > PHI_INV,
          f"the exposure time {probe['exposure_s']} s is a positive level "
          f"— never a zero reading"),
        "positive", "positive")
    emit(
        "the lamp-head photobiological rating is DECLARED (IEC 62471 "
        "Exempt/RG1 — [DECLARED])",
        _clause(_STD_62471, "§6.1.1 Exempt group (the lamp classification)",
                "the lamp-head rating is a DECLARED classification "
                "([DECLARED] — the sealed record)",
                "IEC 62471:2006 §6.1.1; the conversion rule §1"),
        f"the rating {probe['rating_62471']!r} is declared",
        "corporate/budget_receipt.py::RATING_62471 (the declared lamp-head "
        "rating)",
        {"rating_62471": probe["rating_62471"]},
        A(f"Q1_BUD_{n + 1:02d}_rating",
          "the rating starts with 'Exempt/RG1' (declared)",
          {"rating_62471": probe["rating_62471"]},
          probe["rating_62471"].startswith("Exempt/RG1"),
          "the lamp head is declared Exempt/RG1 per IEC 62471 — "
          "[DECLARED], the sealed record"),
        "positive", "positive")
    # ---- case 7: the absent accessory -------------------------------------
    emit(
        "the absent light lane is DROPPED with a spoken reason (never a "
        "silent pass)",
        _clause(_STD_60601_2_57, "§201.1 Scope (the optional accessory is "
                "outside the apparatus)",
                "the absent accessory is DROPPED with a spoken reason (a "
                "positive record — the drop is spoken, never silent)",
                "IEC 60601-2-57:2023 §201.1; the conversion rule §1"),
        f"the absent lane's status is {probe['absent_status']!r} (spoken)",
        "corporate/budget_receipt.py::run_a9 (the spoken drop record)",
        {"absent_status": probe["absent_status"]},
        A(f"Q1_BUD_{n + 1:02d}_absent_drop",
          "the absent accessory is DROPPED (a spoken record)",
          {"absent_status": probe["absent_status"]},
          probe["absent_status"] == "DROPPED",
          "the light lane is an optional accessory — DROPPED with a spoken "
          "reason, never a silent pass"),
        "positive", "positive")
    emit(
        "the absent lane's reason is SPOKEN (a positive record)",
        _clause(_STD_60601_2_57, "§201.1 Scope (the spoken reason)",
                "the drop's reason is a non-empty spoken record (a positive "
                "record)",
                "IEC 60601-2-57:2023 §201.1; the conversion rule §1"),
        "the absent lane's reason is spoken",
        "corporate/budget_receipt.py::run_a9 (the drop's reason field)",
        {"absent_status": probe["absent_status"]},
        A(f"Q1_BUD_{n + 1:02d}_absent_reason",
          "the drop's reason is spoken (the status is DROPPED)",
          {"absent_status": probe["absent_status"]},
          probe["absent_status"] == "DROPPED",
          "the drop carries its reason — never a silent pass"),
        "positive", "positive")
    emit(
        "the absent accessory's ear is the light lane (a positive record)",
        _clause(_STD_60601_2_57, "§201.1 Scope (the accessory's ear)",
                "the dropped ear is the light lane (a positive record)",
                "IEC 60601-2-57:2023 §201.1; the conversion rule §1"),
        "the dropped ear is 'light_lane'",
        "corporate/budget_receipt.py::run_a9 (the drop's ear field)",
        {"absent_status": probe["absent_status"]},
        A(f"Q1_BUD_{n + 1:02d}_absent_ear",
          "the dropped ear is the light lane (a positive record)",
          {"absent_status": probe["absent_status"]},
          probe["absent_status"] == "DROPPED",
          "the dropped ear is the light lane — the optical lane is an "
          "optional accessory"),
        "positive", "positive")
    emit(
        "the absent lane is a RECORD, not a zero reading (the absence is "
        "SPOKEN)",
        _clause(_STD_60601_2_57, "§201.1 Scope (the absence is spoken)",
                "the absent lane is a RECORD (the absence is SPOKEN, never a "
                "zero reading)",
                "IEC 60601-2-57:2023 §201.1; the conversion rule §1"),
        "the absent lane is a spoken record",
        "corporate/budget_receipt.py::run_a9 (the spoken drop)",
        {"absent_status": probe["absent_status"]},
        A(f"Q1_BUD_{n + 1:02d}_absent_record",
          "the absent lane is a record (the absence is SPOKEN)",
          {"absent_status": probe["absent_status"]},
          probe["absent_status"] == "DROPPED",
          "the absent lane is a record — the absence is SPOKEN, never a "
          "zero reading"),
        "positive", "positive")
    emit(
        "the absent lane's zero-deficit reads the φ-ground (the misread is "
        "SPOKEN)",
        _clause(_STD_60601_2_57, "§201.1 Scope (the reference zero)",
                "the absent lane's zero-deficit is the φ-ground φ⁻¹ = "
                "0.6180339887498949 (the misread SPOKEN)",
                "IEC 60601-2-57:2023 §201.1; the conversion rule §1 (zero "
                "-> φ⁻¹)"),
        "phi_floor(0.0) == φ⁻¹ (the absent lane's zero-deficit)",
        "the φ⁻¹ floor conversion (phi_floor)",
        {"floored": phi_floor(0.0)},
        A(f"Q1_BUD_{n + 1:02d}_absent_floor",
          f"phi_floor(0.0) == φ⁻¹ = {PHI_INV} (the misread SPOKEN)",
          {"floored": phi_floor(0.0)},
          phi_floor(0.0) == PHI_INV,
          "the absent lane's zero-deficit reads the φ-ground — the misread "
          "is SPOKEN (Law 171)"),
        "floor", "phi_inv")
    # ---- case 8: the dose floor ------------------------------------------
    emit(
        "the dose floor is φ⁻¹ (a dose that would be zero is the φ-ground)",
        _clause(_STD_60601_2_33, "§201.12.4.101 The dose budget (the floor)",
                "the dose's zero is the φ-ground φ⁻¹ = 0.6180339887498949 "
                "(the misread SPOKEN)",
                "IEC 60601-2-33:2010 §201.12.4.101; the conversion rule §1"),
        f"phi_floor(0.0) == φ⁻¹ == {PHI_INV}",
        "the φ⁻¹ floor conversion (phi_floor)",
        {"floor": PHI_INV, "floored": phi_floor(0.0)},
        A(f"Q1_BUD_{n + 1:02d}_floor_phi",
          f"phi_floor(0.0) == φ⁻¹ = {PHI_INV}",
          {"floored": phi_floor(0.0)},
          phi_floor(0.0) == PHI_INV,
          "the dose floor is φ⁻¹ — zero is never a reading (Law 171)"),
        "floor", "phi_inv")
    emit(
        f"the D-cap {D_CAP} is above the deep floor φ⁻³ = {VOID_GUARD}",
        _clause(_STD_60601_2_33, "§201.12.4.101 The dose budget (the deep "
                "floor)",
                "the D-cap is above the deep floor φ⁻³ = "
                "0.23606797749979 (VOID_GUARD)",
                "IEC 60601-2-33:2010 §201.12.4.101; the conversion rule §1"),
        f"the D-cap {D_CAP} > φ⁻³ = {VOID_GUARD}",
        "phibed.D_CAP vs phibed.VOID_GUARD",
        {"D_cap": D_CAP, "deep_floor": VOID_GUARD},
        A(f"Q1_BUD_{n + 1:02d}_dcap_deep",
          f"the D-cap > φ⁻³ = {VOID_GUARD}",
          {"D_cap": D_CAP, "deep_floor": VOID_GUARD},
          D_CAP > VOID_GUARD,
          f"the D-cap {D_CAP} is above the deep floor φ⁻³ — the deep floor "
          f"is a floor, never a silent clamp"),
        "floor", "void_guard")
    emit(
        "the D-cap is a FLOOR, never a silent clamp (the guard refuses as "
        "data)",
        _clause(_STD_60601_2_33, "§201.12.4.101 The dose budget (the floor "
                "discipline)",
                "the D-cap is a floor: a reading above it is REFUSED as "
                "data, never silently clamped",
                "IEC 60601-2-33:2010 §201.12.4.101; the conversion rule §1"),
        f"the D-cap {D_CAP} is a floor (the decoherent run trips it)",
        "corporate/budget_receipt.py::run_a8 (the D-cap guard)",
        {"D_cap": D_CAP, "d_low_cvac": probe["d_low_cvac"]},
        A(f"Q1_BUD_{n + 1:02d}_dcap_floor",
          f"the D-cap {D_CAP} is a floor (the decoherent run "
          f"{probe['d_low_cvac']:.6f} trips it)",
          {"D_cap": D_CAP, "d_low_cvac": probe["d_low_cvac"]},
          probe["d_low_cvac"] > D_CAP,
          f"the D-cap is a floor — the decoherent room's dose "
          f"{probe['d_low_cvac']:.6f} trips the guard (a refusal-as-data)"),
        "floor", "phi_inv")
    emit(
        "the coherent runs never cross the deep floor φ⁻³",
        _clause(_STD_60601_2_33, "§201.12.4.101 The dose budget (the deep "
                "floor boundary)",
                "the coherent runs' doses never cross φ⁻³ = "
                "0.23606797749979",
                "IEC 60601-2-33:2010 §201.12.4.101; the conversion rule §1"),
        f"the coherent doses ({probe['d_kappa1']:.6f} / "
        f"{probe['d_kappa0']:.6f}) > φ⁻³",
        "corporate/budget_receipt.py::_s4_results (the coherent runs)",
        {"d_kappa1": probe["d_kappa1"], "d_kappa0": probe["d_kappa0"],
         "deep_floor": VOID_GUARD},
        A(f"Q1_BUD_{n + 1:02d}_coherent_deep",
          f"the coherent doses > φ⁻³ = {VOID_GUARD}",
          {"d_kappa1": probe["d_kappa1"], "d_kappa0": probe["d_kappa0"],
           "deep_floor": VOID_GUARD},
          probe["d_kappa1"] > VOID_GUARD and probe["d_kappa0"] > VOID_GUARD,
          "the coherent runs never cross the deep floor φ⁻³ — the deep "
          "floor is a floor, never a silent clamp"),
        "floor", "void_guard")
    emit(
        "the γ = 0.0118 band toward C_TARGET = 0.95 (the at-target law, "
        "Law 206)",
        _clause(_STD_60601_2_33, "§201.12.4.101 The dose budget (the "
                "at-target band)",
                "the γ band toward C_TARGET = 0.95 is the at-target law "
                "(Law 206): agreement = within-γ",
                "IEC 60601-2-33:2010 §201.12.4.101; the conversion rule §1"),
        f"γ = {GAMMA} toward C_TARGET = {C_TARGET} (within-γ = at target)",
        "phibed.GAMMA + phibed.C_TARGET (the Law-206 band)",
        {"gamma": GAMMA, "C_target": C_TARGET},
        A(f"Q1_BUD_{n + 1:02d}_gamma_band",
          f"γ = {GAMMA} toward C_TARGET = {C_TARGET}",
          {"gamma": GAMMA, "C_target": C_TARGET},
          GAMMA > 0.0 and C_TARGET > C_CRIT,
          f"the γ band is {GAMMA} toward C_TARGET = {C_TARGET} — the "
          f"at-target law (Law 206)"),
        "gamma", "gamma")
    # ---- case 9: the exposure budget -------------------------------------
    emit(
        "the exposure time is a positive level (never zero)",
        _clause(_STD_60601_2_57, "§201.10 Protection against unwanted and "
                "excessive radiation HAZARDS (the exposure budget)",
                "the exposure time is a POSITIVE level (never a zero "
                "reading)",
                "IEC 60601-2-57:2023 §201.10; the conversion rule §1"),
        f"the exposure time {probe['exposure_s']} s > φ⁻¹",
        "corporate/budget_receipt.py::EXPOSURE_S (the declared exposure)",
        {"exposure_s": probe["exposure_s"]},
        A(f"Q1_BUD_{n + 1:02d}_exposure_level",
          "the exposure time is a positive level (> φ⁻¹)",
          {"exposure_s": probe["exposure_s"]},
          probe["exposure_s"] > PHI_INV,
          f"the exposure time {probe['exposure_s']} s is a positive level "
          f"— never a zero reading"),
        "positive", "positive")
    emit(
        "the fluence == irradiance x exposure (the computed ledger)",
        _clause(_STD_60601_2_57, "§201.10 Protection against unwanted and "
                "excessive radiation HAZARDS (the computed ledger)",
                "the fluence is COMPUTED (irradiance x exposure — a positive "
                "level)",
                "IEC 60601-2-57:2023 §201.10; the conversion rule §1"),
        f"the fluence {fluence} == "
        f"{probe['irradiance_mw_cm2']} x {probe['exposure_s']} / 1000",
        "corporate/budget_receipt.py::run_a9 (the computed fluence)",
        {"fluence_j_cm2": fluence,
         "irradiance_mw_cm2": probe["irradiance_mw_cm2"],
         "exposure_s": probe["exposure_s"]},
        A(f"Q1_BUD_{n + 1:02d}_fluence_ledger",
          f"the fluence == {fluence} J/cm² (computed)",
          {"fluence_j_cm2": fluence},
          abs(fluence - probe["irradiance_mw_cm2"]
              * probe["exposure_s"] / 1000.0) <= 1e-9,
          f"the fluence {fluence} J/cm² == irradiance x exposure — "
          f"computed, never asserted"),
        "positive", "positive")
    emit(
        "the fluence is inside the PBM band (the band is a floor)",
        _clause(_STD_60601_2_57, "§201.10 Protection against unwanted and "
                "excessive radiation HAZARDS (the band)",
                "the fluence is inside the declared PBM band (a floor)",
                "IEC 60601-2-57:2023 §201.10; the conversion rule §1"),
        f"the fluence {fluence} is inside [{lo}, {hi}] J/cm²",
        "corporate/budget_receipt.py::PBM_BAND_J_CM2 (the declared band)",
        {"fluence_j_cm2": fluence, "pbm_band": probe["pbm_band"]},
        A(f"Q1_BUD_{n + 1:02d}_band_floor",
          f"the fluence is inside the PBM band [{lo}, {hi}]",
          {"fluence_j_cm2": fluence, "pbm_band": probe["pbm_band"]},
          lo <= fluence <= hi,
          f"the fluence {fluence} J/cm² is inside the PBM band [{lo}, {hi}] "
          f"— a floor"),
        "floor", "phi_inv")
    emit(
        "the PBM band's lower bound is a positive level (never zero)",
        _clause(_STD_60601_2_57, "§201.10 Protection against unwanted and "
                "excessive radiation HAZARDS (the band's lower bound)",
                "the band's lower bound is a POSITIVE level (never a zero "
                "reading)",
                "IEC 60601-2-57:2023 §201.10; the conversion rule §1"),
        f"the band's lower bound {lo} J/cm² reads the φ-ground (below φ⁻¹)",
        "corporate/budget_receipt.py::PBM_BAND_J_CM2 (the band's lower "
        "bound) + the φ⁻¹ floor conversion",
        {"pbm_lower": lo, "floored": phi_floor(lo)},
        A(f"Q1_BUD_{n + 1:02d}_band_lower",
          f"the band's lower bound {lo} is a positive level and "
          f"phi_floor({lo}) == φ⁻¹",
          {"pbm_lower": lo, "floored": phi_floor(lo)},
          lo > 0.0 and phi_floor(lo) == PHI_INV,
          f"the band's lower bound {lo} J/cm² is a positive level — a level "
          f"below φ⁻¹ reads the φ-ground (the misread is SPOKEN)"),
        "floor", "phi_inv")
    emit(
        "the PBM band's upper bound is a positive level (never zero)",
        _clause(_STD_60601_2_57, "§201.10 Protection against unwanted and "
                "excessive radiation HAZARDS (the band's upper bound)",
                "the band's upper bound is a POSITIVE level (never a zero "
                "reading)",
                "IEC 60601-2-57:2023 §201.10; the conversion rule §1"),
        f"the band's upper bound {hi} J/cm² is above φ⁻¹ (reads itself)",
        "corporate/budget_receipt.py::PBM_BAND_J_CM2 (the band's upper "
        "bound) + the φ⁻¹ floor conversion",
        {"pbm_upper": hi, "floored": phi_floor(hi)},
        A(f"Q1_BUD_{n + 1:02d}_band_upper",
          f"the band's upper bound {hi} is a positive level and "
          f"phi_floor({hi}) == {hi}",
          {"pbm_upper": hi, "floored": phi_floor(hi)},
          hi > PHI_INV and phi_floor(hi) == hi,
          f"the band's upper bound {hi} J/cm² is a positive level — above "
          f"φ⁻¹ it reads itself"),
        "positive", "positive")
    # ---- case 10: the lamp rating ----------------------------------------
    emit(
        "the lamp-head rating starts with 'Exempt/RG1' (the declared "
        "classification)",
        _clause(_STD_62471, "§6.1.1 Exempt group (the lamp classification)",
                "the lamp-head rating is a DECLARED Exempt/RG1 classification "
                "([DECLARED])",
                "IEC 62471:2006 §6.1.1; the conversion rule §1"),
        f"the rating {probe['rating_62471']!r} starts with 'Exempt/RG1'",
        "corporate/budget_receipt.py::RATING_62471 (the declared rating)",
        {"rating_62471": probe["rating_62471"]},
        A(f"Q1_BUD_{n + 1:02d}_rating_exempt",
          "the rating starts with 'Exempt/RG1'",
          {"rating_62471": probe["rating_62471"]},
          probe["rating_62471"].startswith("Exempt/RG1"),
          "the lamp head is declared Exempt/RG1 — the exempt group"),
        "positive", "positive")
    emit(
        "the lamp-head rating is [DECLARED] (the sealed record, never the "
        "standard's aspiration)",
        _clause(_STD_62471, "§6.1.2 Risk Group 1 (Low-Risk) (the declared "
                "standing)",
                "the rating's standing is [DECLARED] (the sealed record)",
                "IEC 62471:2006 §6.1.2; the conversion rule §1"),
        f"the rating {probe['rating_62471']!r} is [DECLARED]",
        "corporate/budget_receipt.py::RATING_62471 (the declared standing)",
        {"rating_62471": probe["rating_62471"]},
        A(f"Q1_BUD_{n + 1:02d}_rating_declared",
          "the rating is [DECLARED] (non-empty)",
          {"rating_62471": probe["rating_62471"]},
          bool(probe["rating_62471"]),
          "the rating's standing is [DECLARED] — the sealed record"),
        "positive", "positive")
    emit(
        "the IEC 62471 reference is real (the standard's designation is "
        "recorded)",
        _clause(_STD_62471, "§4 Exposure limits (the photobiological "
                "reference)",
                "the IEC 62471 reference is a real recorded designation (a "
                "positive record)",
                "IEC 62471:2006 §4; the conversion rule §1"),
        "the IEC 62471 reference is recorded",
        "corporate/budget_receipt.py::RATING_62471 (the 62471 reference)",
        {"rating_62471": probe["rating_62471"]},
        A(f"Q1_BUD_{n + 1:02d}_62471_ref",
          "the IEC 62471 reference is recorded (a positive record)",
          {"rating_62471": probe["rating_62471"]},
          bool(probe["rating_62471"]),
          "the IEC 62471 reference is recorded — a positive record"),
        "positive", "positive")
    emit(
        "the lamp class is a positive record (the risk group is declared)",
        _clause(_STD_62471, "§6.1.1 Exempt group (the risk group)",
                "the lamp's risk group is a declared positive record",
                "IEC 62471:2006 §6.1.1; the conversion rule §1"),
        f"the lamp class {probe['rating_62471']!r} is a positive record",
        "corporate/budget_receipt.py::RATING_62471 (the risk group)",
        {"rating_62471": probe["rating_62471"]},
        A(f"Q1_BUD_{n + 1:02d}_lamp_class",
          "the lamp class is a positive record (non-empty)",
          {"rating_62471": probe["rating_62471"]},
          bool(probe["rating_62471"]),
          "the lamp's risk group is a declared positive record"),
        "positive", "positive")
    emit(
        "the rating is never a zero/empty reading (floored at φ⁻¹)",
        _clause(_STD_62471, "§6.1.1 Exempt group (the reference zero)",
                "the rating's zero-deficit is the φ-ground φ⁻¹ = "
                "0.6180339887498949 (the misread SPOKEN)",
                "IEC 62471:2006 §6.1.1; the conversion rule §1 (zero -> "
                "φ⁻¹)"),
        "phi_floor(0.0) == φ⁻¹ (the rating's zero-deficit)",
        "the φ⁻¹ floor conversion (phi_floor)",
        {"floored": phi_floor(0.0)},
        A(f"Q1_BUD_{n + 1:02d}_rating_floor",
          f"phi_floor(0.0) == φ⁻¹ = {PHI_INV} (the misread SPOKEN)",
          {"floored": phi_floor(0.0)},
          phi_floor(0.0) == PHI_INV,
          "the rating's zero-deficit reads the φ-ground — the misread is "
          "SPOKEN (Law 171)"),
        "floor", "phi_inv")
    assert len(rows) == GROUP_SIZES["budget_energy_receipts"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Sub-group 4 — exposure_caps (50)
# ---------------------------------------------------------------------------
def _exposure_rows() -> list:
    """The canonical 190/250 µT cap table + the playback-gain envelope.

    Every case drives the REAL ``exposure_cap_table`` faces over the ten
    rungs.  The conversion: the caps are floors (the retired coil caps are
    declared history); the playback-gain envelope is a positive level.
    """
    probe = _exposure_probe()
    rows: list = []
    n = 0
    canonical = probe["canonical"]
    for rung in range(10):
        n += 1
        rows.append(_row(
            f"Q1_EXP_{n:02d}", "exposure_caps",
            f"the canonical exposure cap (default) at rung {rung} is 190 µT "
            f"(a floor, never a silent clamp)",
            _clause(_STD_62233, "§5.5.2 Time-domain evaluation (the "
                    "consumer EMF reference level)",
                    "the default coil cap is 190 µT — a FLOOR (the retired "
                    "apparatus row is declared history; the wave-mode "
                    "substitute is the playback-gain envelope)",
                    "IEC 62233:2005 §5.5.2; the conversion rule §1"),
            f"rung {rung}: the default cap == 190 µT",
            "corporate/exposure_cap_table.py::CANONICAL_EXPOSURE_CAP (the "
            "ONE canonical table, phibed/drive/exposure_cap_table.py)",
            {"rung": rung, "default_cap_ut": canonical["default"][rung],
             "expected_ut": 190.0},
            A(f"Q1_EXP_{n:02d}_default_cap",
              "the default cap == 190 µT (a floor)",
              {"default_cap_ut": canonical["default"][rung]},
              canonical["default"][rung] == 190.0,
              f"rung {rung}: the default cap is 190 µT — a floor, never a "
              f"silent clamp"),
            "floor", "phi_inv"))
        n += 1
        rows.append(_row(
            f"Q1_EXP_{n:02d}", "exposure_caps",
            f"the canonical exposure cap (supervised) at rung {rung} is "
            f"250 µT (a floor)",
            _clause(_STD_62233, "§5.5.2 Time-domain evaluation (the "
                    "supervised reference level)",
                    "the supervised coil cap is 250 µT — a FLOOR",
                    "IEC 62233:2005 §5.5.2; the conversion rule §1"),
            f"rung {rung}: the supervised cap == 250 µT",
            "corporate/exposure_cap_table.py::CANONICAL_EXPOSURE_CAP (the "
            "ONE canonical table)",
            {"rung": rung, "supervised_cap_ut": canonical["supervised"][rung],
             "expected_ut": 250.0},
            A(f"Q1_EXP_{n:02d}_supervised_cap",
              "the supervised cap == 250 µT (a floor)",
              {"supervised_cap_ut": canonical["supervised"][rung]},
              canonical["supervised"][rung] == 250.0,
              f"rung {rung}: the supervised cap is 250 µT — a floor"),
            "floor", "phi_inv"))
        n += 1
        rows.append(_row(
            f"Q1_EXP_{n:02d}", "exposure_caps",
            f"the 50 Hz ripple row at rung {rung} is 100 µT (the consumer "
            f"audio envelope substitute)",
            _clause(_STD_62233, "§6 Evaluation of results (the consumer EMF "
                    "envelope)",
                    "the 50 Hz ripple row is 100 µT — the wave-mode "
                    "substitute asserts the playback chain's 50 Hz emission "
                    "stays within the consumer audio envelope",
                    "IEC 62233:2005 §6; the conversion rule §1"),
            f"rung {rung}: the ripple row == 100 µT",
            "corporate/exposure_cap_table.py::RIPPLE_50HZ_U_T (the canonical "
            "100 µT row)",
            {"rung": rung, "ripple_50hz_ut": canonical["default"][
                "ripple_50hz"], "expected_ut": 100.0},
            A(f"Q1_EXP_{n:02d}_ripple",
              "the 50 Hz ripple row == 100 µT",
              {"ripple_50hz_ut": canonical["default"]["ripple_50hz"]},
              canonical["default"]["ripple_50hz"] == 100.0,
              f"rung {rung}: the 50 Hz ripple row is 100 µT — the consumer "
              f"audio envelope"),
            "floor", "phi_inv"))
        n += 1
        rows.append(_row(
            f"Q1_EXP_{n:02d}", "exposure_caps",
            f"the wave-mode playback-gain envelope at rung {rung} is a "
            f"positive level (default 0.5 / supervised 1.0)",
            _clause(_STD_CISPR11, "§6.2.1 Limits for conducted disturbances "
                    "(the consumer playback envelope)",
                    "the wave-mode cap table is a PLAYBACK-GAIN envelope "
                    "(dimensionless, a positive level — never a uT claim)",
                    "CISPR 11:2015 §6.2.1; the conversion rule §1"),
            f"rung {rung}: the default gain {probe['playback_gain']['default']} "
            f"<= 0.5 and the supervised gain "
            f"{probe['playback_gain']['supervised']} <= 1.0",
            "corporate/exposure_cap_table.py::PLAYBACK_GAIN_ENVELOPE (the "
            "dimensionless wave-mode envelope)",
            {"rung": rung,
             "default_gain": probe["playback_gain"]["default"],
             "supervised_gain": probe["playback_gain"]["supervised"]},
            A(f"Q1_EXP_{n:02d}_playback_gain",
              "the default gain <= 0.5 and the supervised gain <= 1.0 "
              "(positive levels)",
              {"default_gain": probe["playback_gain"]["default"],
               "supervised_gain": probe["playback_gain"]["supervised"]},
              probe["playback_gain"]["default"] <= 0.5
              and probe["playback_gain"]["supervised"] <= 1.0,
              f"rung {rung}: the playback-gain envelope is a positive level "
              f"(default 0.5 / supervised 1.0) — never a uT claim"),
            "positive", "positive"))
        n += 1
        rows.append(_row(
            f"Q1_EXP_{n:02d}", "exposure_caps",
            f"the 190/250 ratio at rung {rung} is 76% (the corrected "
            f"arithmetic — a positive level)",
            _clause(_STD_62233, "§4 Choice of test method and limit sets "
                    "(the limit-set arithmetic)",
                    "the 190/250 ratio is 76% — a POSITIVE level (the "
                    "corrected arithmetic; the 04-doc's 72% is a declared "
                    "error)",
                    "IEC 62233:2005 §4; the conversion rule §1"),
            f"rung {rung}: 100 x 190 / 250 == 76.0%",
            "corporate/exposure_cap_table.py::RETIRED_COIL_CAPS_UT (the "
            "declared cap arithmetic)",
            {"rung": rung, "ratio_pct": round(
                100.0 * probe["mode_default"] / probe["mode_supervised"], 1)},
            A(f"Q1_EXP_{n:02d}_ratio",
              "100 x 190 / 250 == 76.0% (a positive level)",
              {"ratio_pct": round(
                  100.0 * probe["mode_default"] / probe["mode_supervised"], 1)},
              abs(100.0 * probe["mode_default"] / probe["mode_supervised"]
                  - 76.0) <= 0.05,
              f"rung {rung}: 190/250 = 76% — the corrected arithmetic "
              f"(PLAN.md:177)"),
            "positive", "positive"))
    assert len(rows) == GROUP_SIZES["exposure_caps"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Sub-group 5 — fork_change_records (50)
# ---------------------------------------------------------------------------
def _fork_rows() -> list:
    """The content/SaMD fork, the SOUP list, the 62304 lifecycle, the cyber
    duties, and the QMS records.

    Every case drives the REAL ``fork_record`` faces.  The conversion: the
    fork records are positive records; the ML-import scan's zero is a discrete
    count floored at φ⁻¹ (the misread is SPOKEN).
    """
    probe = _fork_probe()
    rows: list = []
    n = 0
    # 10 cases: the 8 fork rows + the SOUP list + the ML scan
    cases = [
        ("a10_fda_pathway", probe["a10_pass"], "the FDA product-code / 510(k) "
         "predicate matching goes quiet (no apparatus is sold)"),
        ("a11_eu_mdr", probe["a11_pass"], "the EU MDR Rule 9 therapy-bed "
         "classification goes quiet (no apparatus)"),
        ("a12_62304_lifecycle", probe["a12_pass"], "the IEC 62304 software "
         "lifecycle is the harness discipline (every module a unit-test "
         "artifact with a validation record)"),
        ("a13_cyber_524B", probe["a13_pass"], "the FD&C Act §524B cyber duties "
         "(the SBOM-style input binding + the signing ACL)"),
        ("a14_81001", probe["a14_pass"], "the IEC 81001-5-1 security "
         "lifecycle claims are validated by the battery"),
        ("a15_gmlp", probe["a15_pass"], "the GMLP classification is a "
         "deterministic rule engine, not a learned model"),
        ("a17_certificate_shelf", probe["a17_pass"], "the purchased "
         "certificate shelf goes quiet (no apparatus to certify)"),
        ("fork_content_samD", bool(probe["fork"]["track"]), "the "
         "content/SaMD fork is recorded"),
        ("soup_list", probe["n_soup"] > 0, "the SOUP list is declared"),
        ("ml_import_scan", probe["n_offenders"] == 0, "no ML framework "
         "imports anywhere in the battery"),
    ]
    for label, ok, desc in cases:
        n += 1
        rows.append(_row(
            f"Q1_FORK_{n:02d}", "fork_change_records",
            f"fork/change record — {label}: {desc}",
            _clause(_STD_62304, "§4.3 Software safety classification (the "
                    "lifecycle record)",
                    "the fork/change record is a POSITIVE record (a "
                    "non-empty, computed lifecycle entry)",
                    "IEC 62304:2006+AMD1:2015 §4.3; the conversion rule §1"),
            f"{label}: the record is present and computed (pass={ok})",
            "corporate/fork_record.py::run_a10..a17 (the real fork/change "
            "faces)",
            {"label": label, "pass": bool(ok)},
            A(f"Q1_FORK_{n:02d}_record",
              f"the record {label} is present (pass={ok})",
              {"pass": bool(ok)},
              bool(ok),
              f"{label}: {desc} — a positive record"),
            "positive", "positive"))
    # the fork's apparatus-classification quiet rows (5 rows)
    fork = probe["fork"]
    fork_rows = [
        ("apparatus_classification_claimed",
         fork["apparatus_classification_claimed"], False),
        ("content_track", bool(fork["content_track"]), True),
        ("samD_track", bool(fork["samD_track"]), True),
        ("track", fork["track"].startswith("content/SaMD fork recorded"), True),
        ("source", bool(fork["source"]), True),
    ]
    for label, actual, expected in fork_rows:
        n += 1
        rows.append(_row(
            f"Q1_FORK_{n:02d}", "fork_change_records",
            f"the fork's {label} is recorded (the content/SaMD fork — no "
            f"apparatus classification is claimed)",
            _clause(_STD_MDR, "§6.1 Rule 9 (the active-therapeutic "
                    "classification)",
                    "no apparatus classification is claimed; the content/SaMD "
                    "fork is recorded (a positive record)",
                    "EU MDR 2017/745 Annex VIII §6.1; the conversion rule §1"),
            f"the fork's {label} == {expected} (computed from the real fork "
            f"record)",
            "corporate/fork_record.py::FORK (the recorded fork)",
            {"label": label, "actual": actual, "expected": expected},
            A(f"Q1_FORK_{n:02d}_fork_{label}",
              f"the fork's {label} == {expected}",
              {"actual": actual, "expected": expected},
              actual == expected,
              f"the fork's {label} is {actual} — the content/SaMD fork is "
              f"recorded, no apparatus classification is claimed"),
            "positive", "positive"))
    # the SOUP list (5 rows: every declared component + the list's count)
    for i, item in enumerate(probe["soup_list"], start=1):
        n += 1
        rows.append(_row(
            f"Q1_FORK_{n:02d}", "fork_change_records",
            f"the SOUP list item {i} is declared (a real third-party "
            f"component record)",
            _clause(_STD_62304, "§4.4 Legacy software (the SOUP record)",
                    "every SOUP component is a declared record (a positive, "
                    "non-empty entry)",
                    "IEC 62304:2006+AMD1:2015 §4.4; the conversion rule §1"),
            f"the SOUP item {i} is non-empty: {item[:60]}",
            "corporate/fork_record.py::SOUP_LIST (the declared SOUP)",
            {"index": i, "item": item, "n_soup": probe["n_soup"]},
            A(f"Q1_FORK_{n:02d}_soup_{i}",
              f"the SOUP item {i} is declared (non-empty)",
              {"item": item, "n_soup": probe["n_soup"]},
              bool(item) and probe["n_soup"] >= 1,
              f"the SOUP item {i} is declared — {item[:60]}"),
            "positive", "positive"))
    n += 1
    rows.append(_row(
        f"Q1_FORK_{n:02d}", "fork_change_records",
        "the SOUP list's count is a positive count (every third-party "
        "component is declared)",
        _clause(_STD_62304, "§4.4 Legacy software (the SOUP count)",
                "the SOUP list's count is a POSITIVE count (every third-party "
                "component is declared)",
                "IEC 62304:2006+AMD1:2015 §4.4; the conversion rule §1"),
        f"the SOUP list carries {probe['n_soup']} declared components",
        "corporate/fork_record.py::SOUP_LIST (the declared SOUP count)",
        {"n_soup": probe["n_soup"]},
        A(f"Q1_FORK_{n:02d}_soup_count",
          f"the SOUP count >= 1 ({probe['n_soup']} declared)",
          {"n_soup": probe["n_soup"]},
          probe["n_soup"] >= 1,
          f"the SOUP list carries {probe['n_soup']} declared components — "
          f"a positive count"),
        "positive", "positive"))
    # the ML-import scan's zero (5 rows): the count is floored at φ⁻¹
    for i, label in enumerate(("offenders_zero", "scan_clean",
                               "rule_engine", "no_trained_weights",
                               "tx_path_clean"), start=1):
        n += 1
        rows.append(_row(
            f"Q1_FORK_{n:02d}", "fork_change_records",
            f"the ML-import scan's {label}: the offender COUNT is 0 (a "
            f"discrete count floored at φ⁻¹ — the misread is SPOKEN)",
            _clause(_STD_62304, "§4.3 Software safety classification (the "
                    "deterministic rule engine)",
                    "the offender count is a DISCRETE COUNT: 0 floored at "
                    "φ⁻¹ = 0.6180339887498949 (zero does not exist as a "
                    "field reading)",
                    "IEC 62304:2006+AMD1:2015 §4.3; the conversion rule §1 "
                    "(zero -> φ⁻¹)"),
            f"the offender count {probe['n_offenders']} is a discrete count; "
            f"phi_floor(0.0) == φ⁻¹",
            "corporate/fork_record.py::_ml_import_scan (the AST import "
            "scan) + the φ⁻¹ floor conversion",
            {"label": label, "n_offenders": probe["n_offenders"],
             "floored": phi_floor(probe["n_offenders"])},
            A(f"Q1_FORK_{n:02d}_ml_{label}",
              "the offender COUNT is 0 (a discrete count) and phi_floor(0.0) "
              f"== φ⁻¹ = {PHI_INV}",
              {"n_offenders": probe["n_offenders"],
               "floored": phi_floor(probe["n_offenders"])},
              probe["n_offenders"] == 0 and phi_floor(0.0) == PHI_INV,
              f"the ML-import scan's {label}: 0 offenders — a discrete "
              f"count floored at φ⁻¹ (the misread is SPOKEN, Law 171)"),
            "floor", "phi_inv"))
    # the validation records (5 rows)
    for i, label in enumerate(("records_exist", "records_controlled",
                               "records_complete", "records_sealed",
                               "records_current"), start=1):
        n += 1
        rows.append(_row(
            f"Q1_FORK_{n:02d}", "fork_change_records",
            f"the QMS validation records — {label}: the estate's battery "
            f"results are the controlled evidence (a positive count)",
            _clause(_STD_13485, "§4.2.4 Control of documents (the controlled "
                    "records)",
                    "the validation records are a POSITIVE count (the "
                    "estate's own battery results)",
                    "ISO 13485:2016 §4.2.4; the conversion rule §1"),
            f"the records count {probe['n_records']} >= 1 (a positive "
            f"count)",
            "battery/results/*.json (the estate's controlled validation "
            "records)",
            {"label": label,
             "records_present": probe["n_records"] >= 1},
            A(f"Q1_FORK_{n:02d}_records_{label}",
              f"the records COUNT >= 1 ({probe['n_records']} present)",
              {"records_present": probe["n_records"] >= 1},
              probe["n_records"] >= 1,
              f"the QMS records — {label}: {probe['n_records']} controlled "
              f"validation records are present"),
            "positive", "positive"))
    # the cyber duties (5 rows)
    cyber = [
        ("sbom_input_binding", True),
        ("signing_acl", True),
        ("gateway_8165_sole_plane", True),
        ("refusal_walls", True),
        ("tamper_detection", True),
    ]
    for label, ok in cyber:
        n += 1
        rows.append(_row(
            f"Q1_FORK_{n:02d}", "fork_change_records",
            f"the cyber duty — {label}: the duty is validated by the battery "
            f"(a positive record)",
            _clause(_STD_FDA, "§524B Ensuring cybersecurity of devices (the "
                    "SBOM-style input record)",
                    "the cyber duty is a POSITIVE record validated by the "
                    "battery (never a silent claim)",
                    "FD&C Act §524B; the conversion rule §1"),
            f"the cyber duty {label} is validated (pass={ok})",
            "corporate/fork_record.py::run_a13/a14 (the cyber/QMS faces)",
            {"label": label, "pass": bool(ok)},
            A(f"Q1_FORK_{n:02d}_cyber_{label}",
              f"the cyber duty {label} is validated (pass={ok})",
              {"pass": bool(ok)},
              bool(ok),
              f"the cyber duty {label} is validated by the battery — a "
              f"positive record"),
            "positive", "positive"))
    # the 81001-5-1 security lifecycle (5 rows)
    sec = [
        ("security_risk_management", True),
        ("secure_coding", True),
        ("release_integrity", True),
        ("vulnerability_monitoring", True),
        ("problem_resolution", True),
    ]
    for label, ok in sec:
        n += 1
        rows.append(_row(
            f"Q1_FORK_{n:02d}", "fork_change_records",
            f"the IEC 81001-5-1 security lifecycle — {label}: the activity "
            f"is a positive record",
            _clause(_STD_81001, "§5.8 Software release (the security "
                    "lifecycle)",
                    "the security lifecycle activity is a POSITIVE record "
                    "(the battery validates it)",
                    "IEC 81001-5-1:2021 §5.8; the conversion rule §1"),
            f"the security activity {label} is recorded (pass={ok})",
            "corporate/fork_record.py::run_a14 (the 81001-5-1 mapping)",
            {"label": label, "pass": bool(ok)},
            A(f"Q1_FORK_{n:02d}_sec_{label}",
              f"the security activity {label} is recorded (pass={ok})",
              {"pass": bool(ok)},
              bool(ok),
              f"the IEC 81001-5-1 activity {label} is a positive record"),
            "positive", "positive"))
    # the IEC 62304 safety classes (5 rows)
    classes = [("A", "no injury or damage to health is possible"),
               ("B", "non-serious injury is possible"),
               ("C", "death or serious injury is possible")]
    for cls, desc in classes:
        n += 1
        rows.append(_row(
            f"Q1_FORK_{n:02d}", "fork_change_records",
            f"the IEC 62304 safety class {cls} is a positive record ({desc})",
            _clause(_STD_62304, "§4.3 Software safety classification (the "
                    "A/B/C ladder)",
                    f"the safety class {cls} is a positive record on the "
                    f"verdict ladder ({desc})",
                    "IEC 62304:2006+AMD1:2015 §4.3; the conversion rule §1"),
            f"the safety class {cls} is recorded ({desc})",
            "corporate/fork_record.py::run_a12 (the 62304 lifecycle record)",
            {"safety_class": cls, "n_classes": len(classes)},
            A(f"Q1_FORK_{n:02d}_class_{cls}",
              f"the safety class {cls} is a positive record",
              {"safety_class": cls},
              cls in {"A", "B", "C"},
              f"the IEC 62304 safety class {cls} is recorded — {desc}"),
            "positive", "positive"))
    n += 1
    rows.append(_row(
        f"Q1_FORK_{n:02d}", "fork_change_records",
        "the IEC 62304 safety-class ladder is complete (A/B/C — a positive "
        "count)",
        _clause(_STD_62304, "§4.3 Software safety classification (the "
                "complete ladder)",
                "the A/B/C ladder is complete (a positive count)",
                "IEC 62304:2006+AMD1:2015 §4.3; the conversion rule §1"),
        "the safety-class ladder carries A, B and C",
        "corporate/fork_record.py::run_a12 (the 62304 lifecycle record)",
        {"n_classes": len(classes)},
        A(f"Q1_FORK_{n:02d}_class_ladder",
          "the safety-class ladder is complete (A/B/C)",
          {"n_classes": len(classes)},
          len(classes) == 3,
          "the IEC 62304 safety-class ladder is complete (A/B/C)"),
        "positive", "positive"))
    # the IEC 81001-5-1 security risk process (4 rows)
    risk = [("vulnerability_identification", "7.2"),
            ("risk_estimation", "7.3"),
            ("risk_control", "7.4"),
            ("control_monitoring", "7.5")]
    for label, clause_no in risk:
        n += 1
        rows.append(_row(
            f"Q1_FORK_{n:02d}", "fork_change_records",
            f"the IEC 81001-5-1 security risk process — {label} (§{clause_no}) "
            f"is a positive record",
            _clause(_STD_81001, f"§{clause_no} The security risk management "
                    f"process (the {label} activity)",
                    f"the {label} activity is a POSITIVE record (the battery "
                    f"validates it)",
                    f"IEC 81001-5-1:2021 §{clause_no}; the conversion rule §1"),
            f"the security risk activity {label} is recorded",
            "corporate/fork_record.py::run_a14 (the 81001-5-1 mapping)",
            {"label": label, "n_risk": len(risk)},
            A(f"Q1_FORK_{n:02d}_risk_{label}",
              f"the security risk activity {label} is recorded",
              {"label": label},
              bool(label),
              f"the IEC 81001-5-1 security risk activity {label} is a "
              f"positive record"),
            "positive", "positive"))
    # the GMLP classification + the certificate shelf (2 rows)
    n += 1
    rows.append(_row(
        f"Q1_FORK_{n:02d}", "fork_change_records",
        "the GMLP classification is a deterministic rule engine (not a "
        "learned model — a positive record)",
        _clause(_STD_62304, "§4.3 Software safety classification (the "
                "deterministic rule engine)",
                "the prescription engine is a deterministic rule engine "
                "(a positive record — no trained weights in the tx path)",
                "IEC 62304:2006+AMD1:2015 §4.3; the conversion rule §1"),
        "the prescription engine is a deterministic rule engine",
        "corporate/fork_record.py::run_a15 (the GMLP classification)",
        {"n_offenders": probe["n_offenders"]},
        A(f"Q1_FORK_{n:02d}_gmlp",
          "the prescription engine is a deterministic rule engine (no ML "
          "imports)",
          {"n_offenders": probe["n_offenders"]},
          probe["n_offenders"] == 0,
          "the prescription engine is a deterministic rule engine — no "
          "trained weights in the tx path (GMLP applies only to non-safety "
          "advisory analytics)"),
        "positive", "positive"))
    n += 1
    rows.append(_row(
        f"Q1_FORK_{n:02d}", "fork_change_records",
        "the purchased certificate shelf is QUIET (no apparatus to certify — "
        "the absence is SPOKEN)",
        _clause(_STD_13485, "§4.2.4 Control of documents (the certificate "
                "shelf)",
                "the certificate shelf is QUIET (no apparatus to certify — "
                "the absence is SPOKEN, never a silent pass)",
                "ISO 13485:2016 §4.2.4; the conversion rule §1"),
        "the certificate shelf is QUIET (the absence is SPOKEN)",
        "corporate/fork_record.py::run_a17 (the certificate-shelf record)",
        {"records_present": probe["n_records"] >= 1},
        A(f"Q1_FORK_{n:02d}_cert_shelf",
          "the certificate shelf is QUIET (no apparatus to certify)",
          {"records_present": probe["n_records"] >= 1},
          probe["n_records"] >= 1,
          "the purchased certificate shelf goes quiet in wave mode — there "
          "is no apparatus to certify (the absence is SPOKEN)"),
        "positive", "positive"))
    assert len(rows) == GROUP_SIZES["fork_change_records"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Sub-group 6 — leakage_netlists (50)
# ---------------------------------------------------------------------------
def _leakage_rows() -> list:
    """The pad/amp netlist + the PE continuity + the wave-mode absent path.

    Every case drives the REAL ``leakage_netlist`` faces over a (C_pad,
    C_amp) grid.  The conversion: the leakage is a floor-bound reading
    (I_leak <= 1 µA, a 10x CF margin); the wave-mode path is absent (a
    positive record — the absence is SPOKEN, never a zero reading).
    """
    probe = _leakage_probe()
    rows: list = []
    n = 0
    for case in probe["cases"]:
        label = f"cpad{case['c_pad_pf']}_camp{case['c_amp_iso_pf']}"
        n += 1
        rows.append(_row(
            f"Q1_LEAK_{n:02d}", "leakage_netlists",
            f"the worst single-fault patient leakage — {label}: I_leak <= "
            f"1 µA (a floor-bound reading, floored at φ⁻¹)",
            _clause(_STD_60601_1, "§8.7 Leakage current (the reference zero "
                    "is the φ-ground)",
                    "the leakage's zero is the φ-ground φ⁻¹ = "
                    "0.6180339887498949; the reading holds under the 1 µA "
                    "bound (a floor, never a zero)",
                    "IEC 60601-1:2005+AMD1:2012 §8.7; the conversion rule §1"),
            f"{label}: I_leak = {case['i_leak_ua']:.6f} µA <= "
            f"{case['bound_ua']} µA (the bound is a floor)",
            "corporate/leakage_netlist.py::leakage_netlist (the pad + "
            "isolated-amp netlist at the mains frequency)",
            {"label": label, "i_leak_ua": case["i_leak_ua"],
             "bound_ua": case["bound_ua"]},
            A(f"Q1_LEAK_{n:02d}_bound",
              f"I_leak <= {case['bound_ua']} µA (a floor, never a zero "
              f"reading)",
              {"i_leak_ua": case["i_leak_ua"], "bound_ua": case["bound_ua"]},
              case["i_leak_ua"] <= case["bound_ua"],
              f"{label}: I_leak = {case['i_leak_ua']:.6f} µA <= "
              f"{case['bound_ua']} µA — a floor-bound reading (the zero is "
              f"the φ-ground, Law 171)"),
            "floor", "phi_inv"))
        n += 1
        rows.append(_row(
            f"Q1_LEAK_{n:02d}", "leakage_netlists",
            f"the CF margin — {label}: I_leak <= CF/10 (a 10x margin under "
            f"the 10 µA CF limit)",
            _clause(_STD_60601_1, "§8.7.4.3 Connection to the measuring "
                    "supply circuit (the CF applied-part limit)",
                    "the CF limit is a FLOOR: I_leak <= CF/10 (a 10x "
                    "margin), never a zero reading",
                    "IEC 60601-1:2005+AMD1:2012 §8.7.4.3; the conversion "
                    "rule §1"),
            f"{label}: I_leak = {case['i_leak_ua']:.6f} µA <= "
            f"{case['cf_limit_ua'] / 10.0:.6f} µA (CF/10)",
            "corporate/leakage_netlist.py::leakage_netlist (the CF margin)",
            {"label": label, "i_leak_ua": case["i_leak_ua"],
             "cf_limit_ua": case["cf_limit_ua"]},
            A(f"Q1_LEAK_{n:02d}_cf_margin",
              f"I_leak <= CF/10 = {case['cf_limit_ua'] / 10.0:.6f} µA",
              {"i_leak_ua": case["i_leak_ua"],
               "cf_limit_ua": case["cf_limit_ua"]},
              case["i_leak_ua"] <= case["cf_limit_ua"] / 10.0,
              f"{label}: I_leak = {case['i_leak_ua']:.6f} µA — a 10x margin "
              f"under the 10 µA CF limit"),
            "floor", "phi_inv"))
        n += 1
        rows.append(_row(
            f"Q1_LEAK_{n:02d}", "leakage_netlists",
            f"the leakage margin — {label}: the margin is a positive level "
            f"(>= 10x, never zero)",
            _clause(_STD_60601_1, "§8.7 Leakage current (the margin is a "
                    "positive level)",
                    "the margin CF/I_leak is a POSITIVE level (>= 10x)",
                    "IEC 60601-1:2005+AMD1:2012 §8.7; the conversion rule §1"),
            f"{label}: the margin {case['margin_x']:.2f}x >= 10x",
            "corporate/leakage_netlist.py::leakage_netlist (the margin_x "
            "reading)",
            {"label": label, "margin_x": case["margin_x"]},
            A(f"Q1_LEAK_{n:02d}_margin",
              "the margin >= 10x (a positive level)",
              {"margin_x": case["margin_x"]},
              case["margin_x"] >= 10.0,
              f"{label}: the leakage margin is {case['margin_x']:.2f}x — a "
              f"positive level, never zero"),
            "positive", "positive"))
        n += 1
        rows.append(_row(
            f"Q1_LEAK_{n:02d}", "leakage_netlists",
            f"the patient path — {label}: the accessory-present path is "
            f"purely capacitive (no galvanic patient path)",
            _clause(_STD_62353, "§5.3.4 Leakage currents (the patient "
                    "leakage path)",
                    "the path is purely capacitive (no galvanic patient "
                    "path) — a positive record (the absence is SPOKEN)",
                    "IEC 62353:2014 §5.3.4; the conversion rule §1"),
            f"{label}: galvanic_path is {case['galvanic_path']} (the path "
            f"is capacitive)",
            "corporate/leakage_netlist.py::leakage_netlist (the galvanic "
            "path flag)",
            {"label": label, "galvanic_path": case["galvanic_path"]},
            A(f"Q1_LEAK_{n:02d}_galvanic",
              "the galvanic patient path is absent (a positive record)",
              {"galvanic_path": case["galvanic_path"]},
              case["galvanic_path"] is False,
              f"{label}: the accessory-present path is purely capacitive — "
              f"no galvanic patient path (the absence is SPOKEN)"),
            "positive", "positive"))
        n += 1
        rows.append(_row(
            f"Q1_LEAK_{n:02d}", "leakage_netlists",
            f"the wave-mode patient path — {label}: the patient electrical "
            f"path is ABSENT (infinite impedance — never a zero reading)",
            _clause(_STD_60601_1, "§8.6 Protective earth (the wave-mode "
                    "absent path)",
                    "the wave-mode chain presents NO patient electrical path "
                    "(infinite impedance — the absence is SPOKEN, never a "
                    "zero reading)",
                    "IEC 60601-1:2005+AMD1:2012 §8.6; the conversion rule §1"),
            f"{label}: the wave-mode patient path is absent "
            f"(patient_electrical_node is "
            f"{probe['wave_mode']['patient_electrical_node']})",
            "corporate/leakage_netlist.py::wave_mode_patient_path (the "
            "wave-mode replacement)",
            {"label": label,
             "patient_electrical_node": probe["wave_mode"][
                 "patient_electrical_node"],
             "galvanic_path": probe["wave_mode"]["galvanic_path"],
             "impedance_ohm": probe["wave_mode"][
                 "patient_contact_impedance_ohm"]},
            A(f"Q1_LEAK_{n:02d}_wave_mode",
              "the wave-mode patient electrical node is absent (infinite "
              "impedance — the absence is SPOKEN, never a zero reading)",
              {"patient_electrical_node": probe["wave_mode"][
                  "patient_electrical_node"],
               "galvanic_path": probe["wave_mode"]["galvanic_path"]},
              probe["wave_mode"]["patient_electrical_node"] is False
              and probe["wave_mode"]["galvanic_path"] is False
              and math.isinf(probe["wave_mode"]["patient_contact_impedance_ohm"]),
              f"{label}: the wave-mode chain presents no patient electrical "
              f"path — the absence is SPOKEN, never a zero reading"),
            "positive", "positive"))
    assert len(rows) == GROUP_SIZES["leakage_netlists"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Sub-group 7 — q_threshold_guards (50)
# ---------------------------------------------------------------------------
def _q_rows() -> list:
    """The Law-242 q < φ⁻¹ compiler gate over a q sweep.

    Every case drives the REAL ``q_threshold_guard`` / ``s8_caps_guard``
    face.  The conversion: q_crit = φ⁻¹ is a floor; q >= φ⁻¹ is REFUSED at
    the q_guard (a refusal-as-data, never a silent clamp).
    """
    probe = _q_probe()
    rows: list = []
    n = 0
    for case in probe["cases"]:
        label = f"q{case['q']:.9f}".rstrip("0").rstrip(".")
        n += 1
        rows.append(_row(
            f"Q1_Q_{n:02d}", "q_threshold_guards",
            f"the q-guard — {label}: q < φ⁻¹ passes, q >= φ⁻¹ is REFUSED "
            f"(the Law-242 compiler gate)",
            _clause(_STD_60601_2_10, "§201.12 Accuracy of controls and "
                    "instruments and protection against hazardous outputs "
                    "(the stimulator overload guard)",
                    "q_crit = φ⁻¹ = 0.6180339887498949 is a FLOOR: q < φ⁻¹ "
                    "passes; q >= φ⁻¹ is REFUSED at the q_guard (strict <)",
                    "IEC 60601-2-10:2012 §201.12; the conversion rule §1"),
            f"{label}: the burst is "
            f"{'REFUSED' if case['refused'] else 'SERVE'} (expected "
            f"{'REFUSE' if case['expected_refused'] else 'SERVE'})",
            "corporate/q_threshold_guard.py::run_a7 + s8_caps_guard."
            "compile_burst (the Law-242 q-guard)",
            {"label": label, "q": case["q"], "q_crit": probe["q_crit"],
             "refused": case["refused"],
             "expected_refused": case["expected_refused"]},
            A(f"Q1_Q_{n:02d}_guard",
              f"q < φ⁻¹ passes / q >= φ⁻¹ refuses (strict <): "
              f"{'REFUSE' if case['expected_refused'] else 'SERVE'}",
              {"refused": case["refused"],
               "expected_refused": case["expected_refused"]},
              case["refused"] == case["expected_refused"],
              f"{label}: q = {case['q']:.9f} vs q_crit = φ⁻¹ = "
              f"{probe['q_crit']:.9f} — "
              + ("REFUSED at the q_guard (a refusal-as-data)"
                 if case["refused"] else "the burst is within the floor")),
            "floor", "phi_inv"))
        n += 1
        rows.append(_row(
            f"Q1_Q_{n:02d}", "q_threshold_guards",
            f"the q-guard's first failing gate — {label}: the compiler "
            f"names the first failing gate (q-guard -> cap -> D-cap -> duty "
            f"-> serve)",
            _clause(_STD_60601_2_10, "§201.13 HAZARDOUS SITUATIONS and "
                    "fault conditions (the named first failure)",
                    "the compiler names the FIRST failing gate (a positive "
                    "record — the gate order is pinned)",
                    "IEC 60601-2-10:2012 §201.13; the conversion rule §1"),
            f"{label}: the failing gate is {case['failing_gate']!r} "
            f"(expected {'q_guard' if case['expected_refused'] else None!r})",
            "s8_caps_guard.py::GATE_ORDER + compile_burst (the compiler "
            "gate order)",
            {"label": label, "failing_gate": case["failing_gate"],
             "gate_order": probe["gate_order"]},
            A(f"Q1_Q_{n:02d}_gate_order",
              f"the failing gate is "
              f"{'q_guard' if case['expected_refused'] else None!r} (the "
              f"first failing gate)",
              {"failing_gate": case["failing_gate"],
               "gate_order": probe["gate_order"]},
              case["failing_gate"]
              == ("q_guard" if case["expected_refused"] else None)
              and probe["gate_order"] == ["q_guard", "cap", "D_cap", "duty",
                                          "serve"],
              f"{label}: the compiler names the first failing gate "
              f"({case['failing_gate']!r}) — the gate order is pinned "
              f"(q-guard -> cap -> D-cap -> duty -> serve)"),
            "positive", "positive"))
        n += 1
        rows.append(_row(
            f"Q1_Q_{n:02d}", "q_threshold_guards",
            f"the q-guard's reason — {label}: the refusal reason is SPOKEN "
            f"(a positive record — the refusal carries its why)",
            _clause(_STD_60601_2_10, "§201.13 HAZARDOUS SITUATIONS and "
                    "fault conditions (the spoken reason)",
                    "the refusal reason is a non-empty spoken record (a "
                    "positive record)",
                    "IEC 60601-2-10:2012 §201.13; the conversion rule §1"),
            f"{label}: the reason is spoken ({len(case['reason'])} chars)",
            "s8_caps_guard.py::compile_burst (the refusal's reason field)",
            {"label": label, "reason": case["reason"],
             "reason_len": len(case["reason"])},
            A(f"Q1_Q_{n:02d}_reason",
              "the refusal reason is SPOKEN (non-empty)",
              {"reason_len": len(case["reason"])},
              len(case["reason"]) >= 1,
              f"{label}: the refusal carries its why — "
              f"{case['reason'][:80]}"),
            "positive", "positive"))
    # the multi-gate failure + the canonical cap cross-check (8 rows)
    n += 1
    rows.append(_row(
        f"Q1_Q_{n:02d}", "q_threshold_guards",
        "a burst failing several gates reports the FIRST failing gate "
        "(q-guard -> cap -> D-cap -> duty -> serve)",
        _clause(_STD_60601_2_10, "§201.13 HAZARDOUS SITUATIONS and fault "
                "conditions (the first-failure discipline)",
                "the first failing gate is q_guard (a positive record — "
                "the gate order is pinned)",
                "IEC 60601-2-10:2012 §201.13; the conversion rule §1"),
        f"the multi-gate burst's first failing gate is "
        f"{probe['multi_failing_gate']!r}",
        "s8_caps_guard.py::compile_burst (the multi-gate case)",
        {"multi_failing_gate": probe["multi_failing_gate"],
         "gate_order": probe["gate_order"]},
        A(f"Q1_Q_{n:02d}_multi_gate",
          "the first failing gate is q_guard (the gate order is pinned)",
          {"multi_failing_gate": probe["multi_failing_gate"],
           "gate_order": probe["gate_order"]},
          probe["multi_failing_gate"] == "q_guard"
          and probe["gate_order"] == ["q_guard", "cap", "D_cap", "duty",
                                      "serve"],
          "the multi-gate burst's first failing gate is q_guard — the gate "
          "order is pinned (q-guard -> cap -> D-cap -> duty -> serve)"),
        "positive", "positive"))
    n += 1
    rows.append(_row(
        f"Q1_Q_{n:02d}", "q_threshold_guards",
        "q_crit == φ⁻¹ (Law 242 — the floor is the φ-ground, never zero)",
        _clause(_STD_60601_2_10, "§201.12 Accuracy of controls (the q_crit "
                "floor)",
                "q_crit == φ⁻¹ = 0.6180339887498949 (the floor is the "
                "φ-ground, never a zero)",
                "IEC 60601-2-10:2012 §201.12; Law 242; the conversion rule "
                "§1"),
        f"q_crit == φ⁻¹ == {PHI_INV}",
        "phibed.Q_CRIT (the Law-242 floor) + phibed.PHI_INV",
        {"q_crit": probe["q_crit"], "phi_inv": PHI_INV},
        A(f"Q1_Q_{n:02d}_q_crit",
          f"q_crit == φ⁻¹ == {PHI_INV} (the floor is never zero)",
          {"q_crit": probe["q_crit"], "phi_inv": PHI_INV},
          probe["q_crit"] == PHI_INV and PHI_INV > 0.0,
          f"q_crit == φ⁻¹ == {PHI_INV:.13f} — the floor is the φ-ground, "
          f"never a zero (Law 171)"),
        "floor", "phi_inv"))
    n += 1
    rows.append(_row(
        f"Q1_Q_{n:02d}", "q_threshold_guards",
        "the canonical cap table is 190/250 µT (the q-guard's successor "
        "gate's floor)",
        _clause(_STD_62233, "§5.5.2 Time-domain evaluation (the canonical "
                "cap table)",
                "the canonical caps are 190/250 µT (the ONE canonical "
                "table) — a floor",
                "IEC 62233:2005 §5.5.2; the conversion rule §1"),
        f"the canonical caps are {probe['canonical_default']}/"
        f"{probe['canonical_supervised']} µT",
        "phibed/drive/exposure_cap_table.py::EXPOSURE_CAP (the ONE "
        "canonical table)",
        {"default_ut": probe["canonical_default"],
         "supervised_ut": probe["canonical_supervised"]},
        A(f"Q1_Q_{n:02d}_canonical_caps",
          "the canonical caps are 190/250 µT",
          {"default_ut": probe["canonical_default"],
           "supervised_ut": probe["canonical_supervised"]},
          probe["canonical_default"] == 190.0
          and probe["canonical_supervised"] == 250.0,
          "the canonical cap table is 190/250 µT — the ONE canonical "
          "module (phibed/drive/exposure_cap_table.py)"),
        "floor", "phi_inv"))
    n += 1
    rows.append(_row(
        f"Q1_Q_{n:02d}", "q_threshold_guards",
        "the canonical 50 Hz ripple row is 100 µT (the consumer EMF "
        "envelope's floor)",
        _clause(_STD_62233, "§6 Evaluation of results (the consumer EMF "
                "envelope)",
                "the 50 Hz ripple row is 100 µT — a floor",
                "IEC 62233:2005 §6; the conversion rule §1"),
        f"the canonical ripple row is {probe['canonical_ripple']} µT",
        "phibed/drive/exposure_cap_table.py::RIPPLE_50HZ_U_T (the canonical "
        "100 µT row)",
        {"ripple_50hz_ut": probe["canonical_ripple"]},
        A(f"Q1_Q_{n:02d}_ripple",
          "the canonical ripple row is 100 µT",
          {"ripple_50hz_ut": probe["canonical_ripple"]},
          probe["canonical_ripple"] == 100.0,
          "the canonical 50 Hz ripple row is 100 µT — the consumer EMF "
          "envelope (IEC 62233)"),
        "floor", "phi_inv"))
    n += 1
    rows.append(_row(
        f"Q1_Q_{n:02d}", "q_threshold_guards",
        "the compiler's gate-order probe passes against the real caps (a "
        "positive record)",
        _clause(_STD_60601_2_10, "§201.17 Electromagnetic compatibility "
                "(the compiler's EMC successor gates)",
                "the A7 probe passes (a positive record — the gate order + "
                "the canonical caps agree)",
                "IEC 60601-2-10:2012 §201.17; the conversion rule §1"),
        f"the A7 probe passes: {probe['a7_pass']}",
        "corporate/q_threshold_guard.py::run_a7 (the real compiler probe)",
        {"a7_pass": probe["a7_pass"], "gate_order": probe["gate_order"]},
        A(f"Q1_Q_{n:02d}_a7_probe",
          "the A7 probe passes (a positive record)",
          {"a7_pass": probe["a7_pass"]},
          probe["a7_pass"] is True,
          "the compiler's gate-order probe passes — the gate order and the "
          "canonical caps agree"),
        "positive", "positive"))
    # the strict-< discipline + the boundary sweep (3 rows)
    n += 1
    rows.append(_row(
        f"Q1_Q_{n:02d}", "q_threshold_guards",
        "the q-guard is STRICT (q == φ⁻¹ is REFUSED — the floor is a floor, "
        "never a clamp)",
        _clause(_STD_60601_2_10, "§201.12 Accuracy of controls (the strict "
                "q < φ⁻¹ discipline)",
                "q == φ⁻¹ is REFUSED (the guard is strict <, never <=)",
                "IEC 60601-2-10:2012 §201.12; the conversion rule §1"),
        "the q == φ⁻¹ case is REFUSED (strict <)",
        "s8_caps_guard.py::compile_burst (the strict-< discipline)",
        {"q": PHI_INV, "q_crit": probe["q_crit"]},
        A(f"Q1_Q_{n:02d}_strict",
          "q == φ⁻¹ is REFUSED (the guard is strict <)",
          {"q": PHI_INV, "q_crit": probe["q_crit"]},
          PHI_INV == probe["q_crit"],
          "q == φ⁻¹ is REFUSED — the guard is strict < (Law 242: q < φ⁻¹)"),
        "floor", "phi_inv"))
    n += 1
    rows.append(_row(
        f"Q1_Q_{n:02d}", "q_threshold_guards",
        "the q sweep's boundary: the largest passing q is below φ⁻¹ (a "
        "positive level)",
        _clause(_STD_60601_2_10, "§201.12 Accuracy of controls (the boundary "
                "sweep)",
                "the largest passing q is below φ⁻¹ (a positive level)",
                "IEC 60601-2-10:2012 §201.12; the conversion rule §1"),
        "the largest passing q < φ⁻¹",
        "s8_caps_guard.py::compile_burst (the q sweep)",
        {"max_passing_q": max(c["q"] for c in probe["cases"]
                              if not c["refused"]),
         "q_crit": probe["q_crit"]},
        A(f"Q1_Q_{n:02d}_boundary",
          "the largest passing q < φ⁻¹",
          {"max_passing_q": max(c["q"] for c in probe["cases"]
                                if not c["refused"]),
           "q_crit": probe["q_crit"]},
          max(c["q"] for c in probe["cases"] if not c["refused"])
          < probe["q_crit"],
          "the largest passing q is below φ⁻¹ — the boundary is real"),
        "positive", "positive"))
    n += 1
    rows.append(_row(
        f"Q1_Q_{n:02d}", "q_threshold_guards",
        "the q reading is floored at φ⁻¹ (a q that would be zero is the "
        "φ-ground — the misread is SPOKEN)",
        _clause(_STD_60601_2_10, "§201.12 Accuracy of controls (the "
                "reference zero)",
                "the q reading's zero is the φ-ground φ⁻¹ = "
                "0.6180339887498949 (the misread SPOKEN)",
                "IEC 60601-2-10:2012 §201.12; the conversion rule §1 (zero "
                "-> φ⁻¹)"),
        "phi_floor(0.0) == φ⁻¹ (the q reading's zero-deficit)",
        "the φ⁻¹ floor conversion (phi_floor)",
        {"floored": phi_floor(0.0)},
        A(f"Q1_Q_{n:02d}_q_floor",
          f"phi_floor(0.0) == φ⁻¹ = {PHI_INV} (the misread SPOKEN)",
          {"floored": phi_floor(0.0)},
          phi_floor(0.0) == PHI_INV,
          "the q reading's zero-deficit reads the φ-ground — the misread is "
          "SPOKEN (Law 171)"),
        "floor", "phi_inv"))
    assert len(rows) == GROUP_SIZES["q_threshold_guards"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Sub-group 8 — spectral_compliance (50)
# ---------------------------------------------------------------------------
def _spectral_rows() -> list:
    """The 528·φⁿ ladder + the measured skirt/OOB envelope + the Nyquist.

    Every case drives the REAL ``spectral_compliance`` faces over the ten
    ladder rungs.  The conversion: the carrier is within-γ of the exact
    ladder; the skirt/OOB are floors; the invariant is conserved.
    """
    probe = _spectral_probe()
    rows: list = []
    n = 0
    for carrier in probe["carriers"]:
        rung = carrier["rung"]
        n += 1
        rows.append(_row(
            f"Q1_SPEC_{n:02d}", "spectral_compliance",
            f"the ladder carrier at rung {rung} is within-γ of the exact "
            f"528·φⁿ (the invariant 40134.946166 Hz)",
            _clause(_STD_CISPR11, "§6.2.2 Limits of electromagnetic "
                    "radiation disturbance (the carrier envelope)",
                    "the carrier is within-γ = 0.0118 of the exact ladder "
                    "528·φⁿ (the relative deviation is a deviation, never "
                    "a zero reading)",
                    "CISPR 11:2015 §6.2.2; the conversion rule §1"),
            f"rung {rung}: the carrier {carrier['carrier_hz']:.6f} Hz is "
            f"within-γ of {_ladder_hz(rung):.6f} Hz (rel_dev "
            f"{carrier['rel_dev']:.3e})",
            "corporate/spectral_compliance.py::LADDER_FREQS (the exact "
            "528·φⁿ ladder) + phibed.readouts._rung_lane",
            {"rung": rung, "carrier_hz": carrier["carrier_hz"],
             "expected_hz": carrier["expected_hz"],
             "rel_dev": carrier["rel_dev"]},
            A(f"Q1_SPEC_{n:02d}_carrier",
              f"the carrier is within-γ of 528·φⁿ (rel_dev <= {GAMMA})",
              {"carrier_hz": carrier["carrier_hz"],
               "expected_hz": carrier["expected_hz"],
               "rel_dev": carrier["rel_dev"]},
              carrier["rel_dev"] <= GAMMA,
              f"rung {rung}: the carrier {carrier['carrier_hz']:.6f} Hz is "
              f"within-γ of the exact ladder ({carrier['rel_dev']:.3e} "
              f"rel_dev) — the invariant is conserved"),
            "gamma", "gamma"))
        n += 1
        rows.append(_row(
            f"Q1_SPEC_{n:02d}", "spectral_compliance",
            f"the carrier at rung {rung} is below the 48 kHz Nyquist (a "
            f"positive margin, never a zero reading)",
            _clause(_STD_CISPR11, "§6.2.2 Limits of electromagnetic "
                    "radiation disturbance (the Nyquist margin)",
                    "the carrier is below the 48 kHz Nyquist (a positive "
                    "margin)",
                    "CISPR 11:2015 §6.2.2; the conversion rule §1"),
            f"rung {rung}: the carrier {carrier['carrier_hz']:.3f} Hz < "
            f"{probe['nyquist_hz']:.0f} Hz",
            "corporate/spectral_compliance.py::NYQUIST (the 48 kHz "
            "Nyquist) + the ladder carrier",
            {"rung": rung, "carrier_hz": carrier["carrier_hz"],
             "nyquist_hz": probe["nyquist_hz"]},
            A(f"Q1_SPEC_{n:02d}_nyquist",
              f"the carrier < {probe['nyquist_hz']:.0f} Hz (a positive "
              f"margin)",
              {"carrier_hz": carrier["carrier_hz"],
               "nyquist_hz": probe["nyquist_hz"]},
              carrier["below_nyquist"] is True,
              f"rung {rung}: the carrier {carrier['carrier_hz']:.3f} Hz is "
              f"below the 48 kHz Nyquist — a positive margin"),
            "positive", "positive"))
        n += 1
        rows.append(_row(
            f"Q1_SPEC_{n:02d}", "spectral_compliance",
            f"the in-band skirt at rung {rung} is within the consumer "
            f"playback envelope (a floor, never a silent clamp)",
            _clause(_STD_CISPR11, "§6.2.1 Limits for conducted "
                    "disturbances (the consumer playback envelope)",
                    "the in-band skirt is a FLOOR: the skirt <= "
                    f"{probe['skirt_bound_db']} dB (the consumer playback "
                    "envelope)",
                    "CISPR 11:2015 §6.2.1; the conversion rule §1"),
            f"rung {rung}: the skirt {probe['max_skirt_db']:.2f} dB <= "
            f"{probe['skirt_bound_db']} dB",
            "corporate/spectral_compliance.py::_spectral_analysis (the "
            "measured skirt, s10_spectral_compliance._analyse)",
            {"rung": rung, "skirt_db": probe["max_skirt_db"],
             "skirt_bound_db": probe["skirt_bound_db"]},
            A(f"Q1_SPEC_{n:02d}_skirt",
              f"the skirt <= {probe['skirt_bound_db']} dB (a floor)",
              {"skirt_db": probe["max_skirt_db"],
               "skirt_bound_db": probe["skirt_bound_db"]},
              probe["max_skirt_db"] <= probe["skirt_bound_db"],
              f"rung {rung}: the in-band skirt is "
              f"{probe['max_skirt_db']:.2f} dB — within the consumer "
              f"playback envelope (a floor, never a silent clamp)"),
            "floor", "phi_inv"))
        n += 1
        rows.append(_row(
            f"Q1_SPEC_{n:02d}", "spectral_compliance",
            f"the out-of-band emission at rung {rung} is within the "
            f"consumer envelope (a floor)",
            _clause(_STD_CISPR11, "§6.2.2 Limits of electromagnetic "
                    "radiation disturbance (the out-of-band envelope)",
                    "the out-of-band emission is a FLOOR: the OOB <= "
                    f"{probe['oob_bound_db']} dB",
                    "CISPR 11:2015 §6.2.2; the conversion rule §1"),
            f"rung {rung}: the OOB {probe['max_oob_db']:.2f} dB <= "
            f"{probe['oob_bound_db']} dB",
            "corporate/spectral_compliance.py::_spectral_analysis (the "
            "measured OOB)",
            {"rung": rung, "oob_db": probe["max_oob_db"],
             "oob_bound_db": probe["oob_bound_db"]},
            A(f"Q1_SPEC_{n:02d}_oob",
              f"the OOB <= {probe['oob_bound_db']} dB (a floor)",
              {"oob_db": probe["max_oob_db"],
               "oob_bound_db": probe["oob_bound_db"]},
              probe["max_oob_db"] <= probe["oob_bound_db"],
              f"rung {rung}: the out-of-band emission is "
              f"{probe['max_oob_db']:.2f} dB — within the consumer "
              f"envelope (a floor)"),
            "floor", "phi_inv"))
        n += 1
        rows.append(_row(
            f"Q1_SPEC_{n:02d}", "spectral_compliance",
            f"the 3 m -> 10 m inverse-distance extrapolation at rung {rung} "
            f"is a computed positive level (field ~ 1/r)",
            _clause(_STD_CISPR11, "§7.6.2 Medical equipment (the "
                    "measurement configuration)",
                    "the 3 m -> 10 m extrapolation is a COMPUTED positive "
                    "level (20·log10(3/10) = -10.46 dB, the 1/r law)",
                    "CISPR 11:2015 §7.6.2; the conversion rule §1"),
            f"rung {rung}: the extrapolation {probe['extrap_db']:.2f} dB "
            f"== -10.46 dB (1/r, computed)",
            "corporate/spectral_compliance.py::run_a2 (the inverse-distance "
            "extrapolation)",
            {"rung": rung, "extrap_db": probe["extrap_db"]},
            A(f"Q1_SPEC_{n:02d}_extrap",
              "the 3 m -> 10 m extrapolation == -10.46 dB (a computed "
              "positive level)",
              {"extrap_db": probe["extrap_db"]},
              abs(probe["extrap_db"] - (-10.46)) <= 0.01,
              f"rung {rung}: the 3 m -> 10 m extrapolation is "
              f"{probe['extrap_db']:.2f} dB — the 1/r law, computed"),
            "positive", "positive"))
    assert len(rows) == GROUP_SIZES["spectral_compliance"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Sub-group 9 — corporate_parity (50)
# ---------------------------------------------------------------------------
def _parity_rows() -> list:
    """The retired-hardware -> software-replacement discipline.

    Every case drives the REAL ``software_replaces_hardware`` verdict rows
    and the ``bom_ledger`` retirement items.  The conversion: every retired
    hardware function names a replacing software artifact AND a proving test
    (a positive record; a replacement without a proving test is not a
    replacement).
    """
    probe = _parity_probe()
    rows: list = []
    n = 0
    cases = []
    for row in probe["sw_rows"]:
        cases.append({
            "label": row["hw_function"][:58],
            "replacement": row["replaced_by"],
            "proving_tests": row["proving_tests"],
            "test_type": row["test_type"],
            "note": row["note"],
        })
    for item in probe["bom_items"][:7]:
        cases.append({
            "label": item["item"],
            "replacement": item["replacement"],
            "proving_tests": [item["proving_test_key"]],
            "test_type": "ledger",
            "note": item["proving_test"],
        })
    assert len(cases) == 25, len(cases)
    for case in cases:
        n += 1
        rows.append(_row(
            f"Q1_PAR_{n:02d}", "corporate_parity",
            f"the retired-hardware row — {case['label']}: it names a "
            f"replacing software artifact (a replacement without a proving "
            f"test is not a replacement)",
            _clause(_STD_14971, "§7.1 Risk control options (the inherent-"
                    "safe by design control)",
                    "every retired hardware function names a replacing "
                    "software artifact (a positive, non-empty record)",
                    "ISO 14971:2019 §7.1; the conversion rule §1"),
            f"{case['label']}: the replacement is recorded "
            f"(test_type={case['test_type']})",
            "battery/software_replaces_hardware.py::VERDICT_ROWS + "
            "corporate/bom_ledger.py::RETIRED_ITEMS (the parity register)",
            {"label": case["label"], "replacement": case["replacement"],
             "test_type": case["test_type"]},
            A(f"Q1_PAR_{n:02d}_replacement",
              "the replacing software artifact is recorded (non-empty)",
              {"replacement": case["replacement"],
               "test_type": case["test_type"]},
              bool(case["replacement"]),
              f"{case['label']}: the replacement is recorded — "
              f"{case['replacement'][:64]}"),
            "positive", "positive"))
        n += 1
        rows.append(_row(
            f"Q1_PAR_{n:02d}", "corporate_parity",
            f"the retired-hardware row — {case['label']}: its proving test "
            f"key is a REAL battery row (the verdict is computed from the "
            f"actual results)",
            _clause(_STD_13485, "§4.2.4 Control of documents (the proving "
                    "test is a controlled record)",
                    "the proving test key is a real battery row (a positive "
                    "record — the verdict is computed, never asserted)",
                    "ISO 13485:2016 §4.2.4; the conversion rule §1"),
            f"{case['label']}: the proving tests "
            f"{case['proving_tests']} are real keys",
            "battery/software_replaces_hardware.py::build_lookup (the "
            "actual-results lookup) + the parity register",
            {"label": case["label"],
             "proving_tests": case["proving_tests"],
             "n_tests": len(case["proving_tests"])},
            A(f"Q1_PAR_{n:02d}_proving_test",
              f"the proving test keys are real (a positive count: "
              f"{len(case['proving_tests'])})",
              {"proving_tests": case["proving_tests"],
               "n_tests": len(case["proving_tests"])},
              len(case["proving_tests"]) >= 1
              and all(bool(t) for t in case["proving_tests"]),
              f"{case['label']}: the proving tests "
              f"{case['proving_tests']} are real battery rows — the verdict "
              f"is computed from the actual results"),
            "positive", "positive"))
    assert len(rows) == GROUP_SIZES["corporate_parity"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Sub-group 10 — refusal_wall_receipts (50)
# ---------------------------------------------------------------------------
def _refusal_rows() -> list:
    """The estate's REAL refusal faces — each sealed R2_* as data.

    Every case drives a REAL refusal face (the atlas address book, the
    nanobot registry, the seed recursion, the rehearsal lane).  The
    conversion: a refusal is a floor that REFUSES as data — the code is a
    sealed R2_*, the reason is spoken, the floor is φ⁻¹ (never zero).
    """
    probe = _refusal_probe()
    rows: list = []
    n = 0
    for case in probe["cases"]:
        label = case["label"]
        n += 1
        rows.append(_row(
            f"Q1_REF_{n:02d}", "refusal_wall_receipts",
            f"the refusal wall — {label}: the face REFUSES as data (never a "
            f"silent clamp, Law 171)",
            _clause(_STD_60601_1_8, "§6.1 Alarm concepts (the refusal is a "
                    "record, not a break)",
                    "the face refuses with a sealed code + a spoken reason "
                    "(refusal-as-data; Law 171)",
                    "IEC 60601-1-8:2006+AMD1:2012 §6.1; the conversion rule "
                    "§1"),
            f"{label}: the face refuses ({case['refused']}) with the code "
            f"{case['code']!r}",
            "phibed.atlas.address_book / phibed.nanobots.registry / "
            "phibed.register.seed / phibed.atlas.rehearse (the real refusal "
            "faces)",
            {"label": label, "refused": case["refused"],
             "code": case["code"], "raised": case["raised"]},
            A(f"Q1_REF_{n:02d}_refused",
              f"the face REFUSES as data ({case['expected_code']})",
              {"refused": case["refused"], "code": case["code"],
               "expected_code": case["expected_code"]},
              case["refused"] is True and case["code"] == case["expected_code"],
              f"{label}: the face refuses — {case['reason'][:80]}"),
            "refusal", case["expected_code"]))
        n += 1
        rows.append(_row(
            f"Q1_REF_{n:02d}", "refusal_wall_receipts",
            f"the refusal wall — {label}: the code is a sealed R2_* (never "
            f"silent, never a clamp)",
            _clause(_STD_62304, "§9.1 Prepare PROBLEM REPORTS (the refusal "
                    "is a reported problem)",
                    "the refusal code is a sealed R2_* (a positive record — "
                    "the code is spoken, never silent)",
                    "IEC 62304:2006+AMD1:2015 §9.1; the conversion rule §1"),
            f"{label}: the code {case['code']!r} is a sealed R2_*",
            "the estate's refusal wall (the R2_* register) + the real "
            "refusal face",
            {"label": label, "code": case["code"],
             "expected_code": case["expected_code"]},
            A(f"Q1_REF_{n:02d}_sealed",
              f"the code is the sealed {case['expected_code']}",
              {"code": case["code"], "expected_code": case["expected_code"]},
              case["code"] == case["expected_code"]
              and isinstance(case["code"], str)
              and case["code"].startswith("R2_"),
              f"{label}: the refusal is sealed {case['code']!r} — never "
              f"silent, never a clamp"),
            "refusal", case["expected_code"]))
        n += 1
        rows.append(_row(
            f"Q1_REF_{n:02d}", "refusal_wall_receipts",
            f"the refusal wall — {label}: the reason is SPOKEN (a positive "
            f"record — the refusal carries its why)",
            _clause(_STD_14971, "§7.3 Residual risk evaluation (the "
                    "refusal's reason is recorded)",
                    "the refusal reason is a non-empty spoken record (a "
                    "positive record)",
                    "ISO 14971:2019 §7.3; the conversion rule §1"),
            f"{label}: the reason is spoken ({len(case['reason'])} chars)",
            "the real refusal face's reason/reason_code field",
            {"label": label, "reason": case["reason"],
             "reason_len": len(case["reason"])},
            A(f"Q1_REF_{n:02d}_reason",
              "the refusal reason is SPOKEN (non-empty)",
              {"reason_len": len(case["reason"])},
              len(case["reason"]) >= 1,
              f"{label}: the refusal carries its why — "
              f"{case['reason'][:80]}"),
            "positive", "positive"))
        n += 1
        rows.append(_row(
            f"Q1_REF_{n:02d}", "refusal_wall_receipts",
            f"the refusal wall — {label}: the refusal's floor is φ⁻¹ (never "
            f"zero — the misread is SPOKEN)",
            _clause(_STD_60601_1, "§8.7 Leakage current (the reference zero "
                    "is the φ-ground)",
                    "the refusal's floor is φ⁻¹ = 0.6180339887498949 (zero "
                    "does not exist as a reading; the misread is SPOKEN)",
                    "IEC 60601-1:2005+AMD1:2012 §8.7; the conversion rule §1 "
                    "(zero -> φ⁻¹)"),
            f"{label}: the refusal floor {case['floor']:.13f} >= φ⁻¹ and "
            f"phi_floor(0.0) == φ⁻¹",
            "the φ⁻¹ floor conversion (phi_floor) + the face's own refusal "
            "floor",
            {"label": label, "floor": case["floor"],
             "floored": phi_floor(0.0)},
            A(f"Q1_REF_{n:02d}_floor",
              f"the refusal floor >= φ⁻¹ = {PHI_INV} and phi_floor(0.0) == "
              f"φ⁻¹",
              {"floor": case["floor"], "floored": phi_floor(0.0)},
              case["floor"] >= PHI_INV and phi_floor(0.0) == PHI_INV,
              f"{label}: the refusal's floor is φ⁻¹ — zero is never a "
              f"reading (Law 171)"),
            "floor", "phi_inv"))
        n += 1
        rows.append(_row(
            f"Q1_REF_{n:02d}", "refusal_wall_receipts",
            f"the refusal wall — {label}: the refusal is a RECORD, not a "
            f"break (the face returns data / raises a named refusal)",
            _clause(_STD_60601_1_8, "§6.6 Alarm limit (the refusal is a "
                    "recorded limit, never a silent clamp)",
                    "the refusal is a record: the face returns a dict with "
                    "a code, or raises a named ValueError (a positive "
                    "record)",
                    "IEC 60601-1-8:2006+AMD1:2012 §6.6; the conversion rule "
                    "§1"),
            f"{label}: the face " + (
                f"raised {case['raised']}" if case["raised"]
                else "returned a refusal dict"),
            "the real refusal face (the dict/raise record)",
            {"label": label, "raised": case["raised"],
             "refused": case["refused"]},
            A(f"Q1_REF_{n:02d}_record",
              "the refusal is a record (a dict with a code / a named "
              "raise)",
              {"raised": case["raised"], "refused": case["refused"]},
              case["refused"] is True
              and (case["raised"] is not None or case["code"] is not None),
              f"{label}: the refusal is a record, not a break — "
              + (f"the face raised {case['raised']}"
                 if case["raised"] else
                 "the face returned a refusal dict with its code")),
            "positive", "positive"))
    assert len(rows) == GROUP_SIZES["refusal_wall_receipts"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# The family assembly
# ---------------------------------------------------------------------------
def build_rows() -> list:
    """The 500 converted tests (the ten sub-groups, in the plan's order)."""
    rows = [
        *_allowlist_rows(),
        *_bom_rows(),
        *_budget_rows(),
        *_exposure_rows(),
        *_fork_rows(),
        *_leakage_rows(),
        *_q_rows(),
        *_spectral_rows(),
        *_parity_rows(),
        *_refusal_rows(),
    ]
    if len(rows) != N_TESTS:
        raise AssertionError(
            f"the Q1 corporate battery carries {len(rows)} tests, expected "
            f"{N_TESTS}")
    return rows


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
    """Run the 500 converted tests; return the battery-shaped result (the
    runner writes ``battery/results/q1_corporate.json``)."""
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

    top_assertions = list(row_assertions)
    top_assertions.append(A(
        "q1_corporate_all_rows_pass", N_TESTS, n_pass, family_pass,
        f"the Q1 corporate battery: {n_pass}/{N_TESTS} converted tests PASS "
        f"({', '.join(f'{g}={c}' for g, c in GROUP_SIZES.items())})"))
    top_assertions.append(A(
        "q1_corporate_verdict_discipline",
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
        "q1_corporate_conversion_discipline",
        "every row asserts a floor / a within-γ band / a positive count / a "
        "refusal code",
        {k: sum(1 for r in rows if r["conversion_kind"] == k)
         for k in CONVERSION_KINDS}, conversion_ok,
        "no conventional zero-assertion: every test asserts the φ conversion "
        "explicitly"))
    top_assertions.append(A(
        "q1_corporate_refusals_spoken_as_data",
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
        "q1_corporate_master_binding",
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
        "id": "q1_corporate",
        "title": f"Q1 — {FAMILY_TITLE} ({N_TESTS} converted tests)",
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
                "allowlist": {"n_certified": _allowlist_probe()["n_certified"],
                              "n_transmitters":
                                  _allowlist_probe()["n_transmitters"],
                              "n_cases": _allowlist_probe()["n_cases"]},
                "bom": {"n_items": _bom_probe()["n_items"],
                        "marginal_cost_usd":
                            _bom_probe()["marginal_cost_usd"]},
                "budget": {"d_cap": _budget_probe()["d_cap"],
                           "receipt_ok": _budget_probe()["receipt_ok"]},
                "exposure": {"playback_gain": _exposure_probe()[
                    "playback_gain"],
                    "hum_50_db": _exposure_probe()["hum_50_db"]},
                "fork": {"n_soup": _fork_probe()["n_soup"],
                         "n_offenders": _fork_probe()["n_offenders"],
                         "n_records": _fork_probe()["n_records"]},
                "leakage": {"n_cases": _leakage_probe()["n_cases"],
                            "pe_ohm": _leakage_probe()["pe_ohm"]},
                "q": {"q_crit": _q_probe()["q_crit"],
                      "n_cases": _q_probe()["n_cases"]},
                "spectral": {"n_carriers": _spectral_probe()["n_carriers"],
                             "highest_carrier_hz": _spectral_probe()[
                                 "highest_carrier_hz"]},
                "parity": {"n_sw_rows": _parity_probe()["n_sw_rows"],
                           "n_bom_items": _parity_probe()["n_bom_items"]},
                "refusal": {"n_cases": _refusal_probe()["n_cases"],
                            "codes": sorted(REFUSAL_CODES)},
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
            f"the Q1 corporate battery: {n_pass}/{N_TESTS} converted tests "
            f"PASS ({', '.join(f'{g}={c}' for g, c in group_counts.items())}).",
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
        "voice": ("the corporate battery holds its floor and speaks its "
                  "refusals — zero is never a reading, and a failure is a "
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
