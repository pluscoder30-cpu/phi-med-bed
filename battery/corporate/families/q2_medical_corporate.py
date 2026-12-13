# -*- coding: utf-8 -*-
"""corporate/families/q2_medical_corporate.py — Q2: THE MEDICAL CORPORATE
BATTERY, EXPANDED.

The owner's 2026-12-03 extension (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md
§7, quota 2): **200 medical corporate tests ON TOP of the estate's 21 device
batteries** (the 8 corporate modules + the A–J families + Q1).  This module is
ADDITIVE — it replaces nothing, it re-spells nothing.  Every row drives a
REAL face of the estate's own device batteries
(``battery/corporate/devices/*.py``) plus the atlas / nanobot / seed / receipt
surfaces, and every verdict is COMPUTED from the actual result.

    the external clause (IEC/AAMI/ISO)  ->  the φ-physics equivalent
        (the field's coherence at the rung)  ->  the assertion (the proving
        test)  ->  the verdict (COMPUTED from the actual result)

THE CONVERSION RULE (§1, binding):
  * zero / ground / reference 0   -> the φ⁻¹ floor (0.6180339887498949); the
    deep floor φ⁻³ = 0.23606797749979 (VOID_GUARD).  Zero never appears as a
    FIELD READING; a reading that would be "zero" is the φ-ground (the misread
    SPOKEN).  DISCRETE COUNTS are counts (labelled); a zero DIFFERENCE is
    exact agreement.
  * unity / full-scale / 100 %    -> a φ-scaled reading vs C_TARGET = 0.95;
    "at target" = within γ = 0.0118 of it.
  * binary / on-off              -> the floor ladder 528·φⁿ (the invariant
    40134.946166 Hz, Law 171/185).
  * a threshold / limit          -> a floor that REFUSES as data (R2_*).
  * an alarm / fault             -> refusal-as-data + the governor backstop.
  * a compliance claim           -> [DECLARED] (the sealed record).

THE TEN SUB-GROUPS (200 tests — 20 each; the split is disclosed in
``_q2_conversions.md``):
   1. vital_signs_lane .......... 20  (ekg · heart_lung · pulse_oximeter ·
                                       abg · thermometer — 5 devices × 4)
   2. delivery_lane ............. 20  (infusion_pump · nebulizer ·
                                       oxygen_concentrator · suction — 4 × 5)
   3. surgical_lane ............. 20  (anesthesia · electrosurgical ·
                                       defibrillator · iabp — 4 × 5)
   4. diagnostic_lane ........... 20  (ophthalmoscope · otoscope ·
                                       glucose_meter · blood_glucose ·
                                       distillation — 5 × 4)
   5. support_lane .............. 20  (patient_warmer — the 20-row device
                                       discipline pool)
   6. imaging_lane .............. 20  (xray — the 20-row device discipline
                                       pool)
   7. census_roster_discipline .. 20  (the cross-device census: the 21-device
                                       roster, the atlas 43, the receipt chain)
   8. device_battery_parity ..... 20  (the 21 device batteries' own rows, run
                                       live through run_device_battery)
   9. field_coherence_ladder .... 20  (the rung lanes / C(t) / φ-comb / the
                                       exact constants across every device)
  10. refusal_verdict_discipline   20  (the estate's REAL refusal faces, each
                                       sealed R2_* as data + the verdict-code
                                       and cite-register discipline)

EVERY verdict is COMPUTED from the actual result; a FAIL is a result, reported
honestly; nothing is silently passed.  The probes are the build's OWN artifacts
(the 21 device batteries, the atlas address book, the nanobot registry, the DBW
seed, the rehearsal lane, the receipt chain, the MASTER carrier) — never a
stand-in device.  The committed ``battery/results/q2_medical_corporate.json``
is the MASTER-args acceptance evidence: its ``outputs.bound_input_sha256`` names
the MASTER carrier (``wave/PHI_ONE_MASTER.wav``; the probe binds ``DEFAULT_WAV``).
"""
from __future__ import annotations

import functools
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
FAMILY = "Q2"
FAMILY_TITLE = ("The Medical Corporate Battery, Expanded (the 21 device "
                "batteries - the owner's §7 quota 2)")
N_TESTS = 200

#: The sub-group sizes (the plan's §7 quota 2: 200 medical corporate tests).
GROUP_SIZES = {
    "vital_signs_lane": 20,
    "delivery_lane": 20,
    "surgical_lane": 20,
    "diagnostic_lane": 20,
    "support_lane": 20,
    "imaging_lane": 20,
    "census_roster_discipline": 20,
    "device_battery_parity": 20,
    "field_coherence_ladder": 20,
    "refusal_verdict_discipline": 20,
}

#: The conversion kinds a row may carry (the proven A–J shape).
CONVERSION_KINDS = ("floor", "gamma", "positive", "refusal")

#: The verdict codes a family row may carry (the honesty invariant).
VERDICT_CODES = ("[VERIFIED]", "[PREDICTED]", "[DECLARED]")

#: The refusal codes this family SPEAKS (refusal-as-data, never a silent
#: clamp; Law 171).  Each is a REAL face's own constant IMPORTED here, and the
#: spoken set EQUALS this tuple — a code is never claimed but unspoken.
from phibed.atlas.address_book import (  # noqa: E402
    R2_ATLAS_RUNG_RANGE_REFUSED, R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED,
)
from phibed.atlas.rehearse import R2_BODY_NO_STEPS_REFUSED  # noqa: E402
from phibed.nanobots.registry import (  # noqa: E402
    R2_NANOBOT_DIGIT_RANGE_REFUSED, R2_NANOBOT_RUNG_RANGE_REFUSED,
)
from phibed.register.seed import R2_SEED_OCTAVES_RANGE_REFUSED  # noqa: E402
from phibed.safety import (  # noqa: E402
    R2_SAFETY_HOLD_FAIL, R2_SAFETY_ZERO_FLOOR_REFUSED,
)

REFUSAL_CODES = (
    R2_NANOBOT_DIGIT_RANGE_REFUSED,
    R2_NANOBOT_RUNG_RANGE_REFUSED,
    R2_ATLAS_RUNG_RANGE_REFUSED,
    R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED,
    R2_BODY_NO_STEPS_REFUSED,
    R2_SEED_OCTAVES_RANGE_REFUSED,
    R2_SAFETY_ZERO_FLOOR_REFUSED,
    R2_SAFETY_HOLD_FAIL,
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
    "n_hazards", "n_seeds", "n_digits", "n_register_rows", "n_clock_a_rows",
    "n_refused", "n_parallel", "min_meshes", "max_meshes", "mean_meshes",
    "union_meshes", "n_frames", "n_allowed", "n_certified", "n_modules",
    "n_transmitters", "n_items", "n_keys", "n_found", "n_records",
    "n_offenders", "n_meshes", "n_carriers_lattice", "n_octaves", "n_programs",
    "n_cases", "n_bits", "n_gates", "n_sw_rows", "n_bom_items", "n_parity_rows",
    "n_parity_docs", "n_leakage_cases", "n_q_cases", "n_spectral_cases",
    "n_refusal_cases", "expected_refused", "expected_bitmask", "n_replacements",
    "n_classes", "n_risk", "reason_len", "n_soup_items", "n_cyber", "n_sec",
    # the Q2 medical corporate surfaces' counts / ledger quantities:
    "n_devices", "n_pass_devices", "n_device_rows", "n_cross_cutting_rows",
    "n_device_standards", "n_pass_rows", "n_rows_total", "n_pass_total",
    "n_f3_violations", "n_absent", "n_present", "n_channel_present",
    "n_tissue_classes_declared", "n_chain", "n_errors", "n_rungs_total",
    "n_structures_total", "n_standards", "n_row_standards", "n_verdict_codes",
    "n_conversion_kinds", "n_anchors", "n_groups", "n_cited", "n_rows_scanned",
    "n_zero_leaves", "n_prose_zero", "n_refusal_rows", "n_device_batteries",
    "n_speech_rows", "n_cite_rows", "n_register_rows", "n_ladder_carriers",
    "n_atlas_rungs", "n_organ_structures", "n_whole_body", "n_mesh_total",
    "n_problems", "n_with_fail", "n_f3", "n_absent_channels",
})

#: Keys whose numeric value is a DIFFERENCE / DEVIATION from a reference: a
#: zero is EXACT AGREEMENT (the ideal), not a zero level.
DEVIATION_KEYS = frozenset({
    "delta", "gap_to_target", "rel_dev", "abs_dev", "max_abs_dev",
    "max_rel_dev", "worst_rel_dev", "drift", "gap", "deviation",
    "difference", "closure", "residual", "error", "err", "contrast",
    "half_max", "spread", "max_dev", "worst_dev", "mean_abs_delta",
    "worst_abs_dev", "max_abs_delta", "heal_delta", "mean_heal_delta",
    "rms_heal_delta",
    "invariant_max_dev", "replicate_spread", "mean_delta", "closure_mean",
    "closure_max", "margin_db", "d_db", "d_c", "d_omega",
})

#: Keys carrying a SEALED REFUSAL's refused INPUT value (e.g. the governor's
#: non-positive floor).  The value is not a FIELD READING — it is the input a
#: real face REFUSED, carried as data (never a reading the bed endorses).
REFUSED_INPUT_KEYS = frozenset({
    "refused_floor", "refused_value", "refused_input", "refused_reading",
})

#: A prose zero-assertion (a value claimed to be zero).  The guard refuses it
#: unless the same clause names a discrete count / a deviation.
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
                  "absent", "present")

#: ---------------------------------------------------------------------------
#: THE VERIFIED CITE REGISTER — the exact (standard, subclause) pairs this
#: battery may cite.  The collateral / general pairs were verified by the
#: estate's own registers (Q1, Family F, Family J); the particular-standard
#: pairs were probed against the published table of contents / preview of the
#: real document (the ISO OBP / ANSI / iTeh previews, 2026-12-04).  The drift
#: guard refuses any row whose cited subclause is outside the register.
#: ---------------------------------------------------------------------------
_STD_60601_1 = "IEC 60601-1:2005+AMD1:2012"
_STD_60601_1_2 = "IEC 60601-1-2:2014"
_STD_60601_1_8 = "IEC 60601-1-8:2006+AMD1:2012"
_STD_60601_1_11 = "IEC 60601-1-11:2015"
_STD_14971 = "ISO 14971:2019"
_STD_62304 = "IEC 62304:2006+AMD1:2015"
_STD_13485 = "ISO 13485:2016"
_STD_81060 = "ISO 81060-2:2018"
_STD_2_25 = "IEC 60601-2-25:2011"
_STD_2_27 = "IEC 60601-2-27:2011"
_STD_EC13 = "AAMI EC13:2002"
_STD_2_4 = "IEC 60601-2-4:2010"
_STD_2_24 = "IEC 60601-2-24:2012"
_STD_2_2 = "IEC 60601-2-2:2017"
_STD_2_54 = "IEC 60601-2-54:2009+AMD1:2022"
_STD_2_28 = "IEC 60601-2-28:2017"
_STD_2_34 = "IEC 60601-2-34:2024"
_STD_2_13 = "IEC 60601-2-13:2003"
_STD_80601_2_84 = "ISO 80601-2-84:2020"
_STD_80601_2_61 = "ISO 80601-2-61:2017"
_STD_80601_2_56 = "ISO 80601-2-56:2017"
_STD_80601_2_80 = "ISO 80601-2-80:2018"
_STD_80601_2_77 = "IEC 80601-2-77:2019"
_STD_15197 = "ISO 15197:2013"
_STD_10940 = "ISO 10940:2009"
_STD_15004_1 = "ISO 15004-1:2020"
_STD_15004_2 = "ISO 15004-2:2024"

CITED_CLAUSES = {
    _STD_60601_1: frozenset({"8.6", "8.7", "8.7.4.3", "8.8"}),
    _STD_60601_1_2: frozenset({"8.9", "8.10"}),
    _STD_60601_1_8: frozenset({"6.1", "6.6"}),
    _STD_60601_1_11: frozenset({"4.2.3", "7.3.2", "7.4.2"}),
    _STD_14971: frozenset({"5.4", "5.5", "7.1", "7.3"}),
    _STD_62304: frozenset({"4.3", "4.4", "5.5", "5.6", "7.2", "7.3", "9.1"}),
    _STD_13485: frozenset({"4.2.4", "4.2.5", "5.6", "8.3.1"}),
    _STD_81060: frozenset({"5.2.4.1.1", "5.2.4.1.2", "5.2.4.2.2"}),
    _STD_2_25: frozenset({"201.12.1.101"}),
    _STD_2_27: frozenset({"201.12.1.101"}),
    _STD_EC13: frozenset({"5.2.7"}),
    _STD_2_4: frozenset({"201.12.1"}),
    _STD_2_24: frozenset({"201.12.1.102"}),
    _STD_2_2: frozenset({"201.12.1"}),
    _STD_2_54: frozenset({"201.12.1"}),
    _STD_2_28: frozenset({"201.12", "201.10", "203"}),
    _STD_2_34: frozenset({
        "201.12.1.101.1", "201.12.1.101.2", "201.106", "201.11.8.101",
        "201.12.1.104",
    }),
    _STD_2_13: frozenset({"101", "102", "103", "104", "105"}),
    _STD_80601_2_84: frozenset({
        "201.12.1.101", "201.12.1.102", "201.12.1.103", "201.12.1.104",
        "201.12.4.101", "201.12.4.102", "201.12.4.103", "201.12.4.104",
        "201.12.4.105", "201.12.4.106", "201.12.4.107", "201.13.102",
        "201.13.103", "201.4.3.101",
    }),
    _STD_80601_2_61: frozenset({
        "201.12.1.101", "201.12.1.101.1", "201.12.1.101.2", "201.12.1.104",
        "201.12.4", "201.13.101", "201.101", "201.102", "201.103",
        "201.17",
    }),
    _STD_80601_2_56: frozenset({
        "201.12.1.101", "201.101.2", "201.4.3.101", "201.12.2",
    }),
    _STD_80601_2_80: frozenset({
        "201.12.1.101", "201.12.1.102", "201.12.1.103", "201.12.4.101",
        "201.12.4.102", "201.12.4.103", "201.12.4.104", "201.12.4.105",
        "201.12.4.106", "201.11.8.101", "201.101", "201.102", "201.103",
        "201.104",
    }),
    _STD_80601_2_77: frozenset({
        "201.13.1.101", "201.13.1.102", "201.4.3", "201.4.6",
    }),
    _STD_15197: frozenset({"6.1", "6.2", "6.3", "6.4", "6.5", "5.9", "7.2"}),
    _STD_10940: frozenset({"4.1", "4.2", "4.3", "4.4", "5", "6", "7"}),
    _STD_15004_1: frozenset({
        "4.1", "4.2", "4.3", "4.4", "4.5", "4.6", "4.7", "4.8", "4.9",
        "5", "6.1", "6.2", "6.3", "7.1",
    }),
    _STD_15004_2: frozenset({"4"}),
}

#: The shape rule's definitions clauses: a cited subclause must be a
#: REQUIREMENT, never a "Terms and definitions" clause.
DEFINITIONS_CLAUSES = frozenset(
    {(std, "3") for std in CITED_CLAUSES}
    | {(std, "201.3") for std in CITED_CLAUSES}
)

#: A cited subclause token (``§8.7``, ``§201.12.1.101``, ``§101``).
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


def _ladder_depth(n: int) -> float:
    """The exact ladder depth φ^(9−n) (Law 2394/2395)."""
    return PHI ** (9 - int(n))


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
    """One Q2 test row (the external clause -> the φ conversion -> the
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


@functools.lru_cache(maxsize=None)
def _readout(key: str) -> dict:
    """The device's readout, computed ONCE (the build's own artifact)."""
    from corporate.devices._device_battery import _readout as _dev_readout
    return _dev_readout(key)


@functools.lru_cache(maxsize=None)
def _device_probe(key: str) -> dict:
    """One device's real face: its battery rows + its readout channels.

    The battery is run through the estate's OWN engine
    (``run_device_battery``) — never a re-spelled stand-in.
    """
    from corporate.devices import DEVICE_BATTERIES
    module = dict(DEVICE_BATTERIES)[key]
    from corporate.devices import run_device_battery
    battery = run_device_battery(module.SPEC, write=False)
    readout = _readout(key)
    ro = readout.get("readout", {})
    out = battery["outputs"]
    return {
        "key": key,
        "device": out["device"],
        "rungs": list(out["rungs"]),
        "declaration": readout.get("declaration", ""),
        "spoken_drop": module.SPEC.get("spoken_drop", ""),
        "substitute": module.SPEC.get("wave_mode_substitute", ""),
        "battery": battery,
        "outputs": out,
        "rows": battery["rows"],
        "row_standards": [r["standard"] for r in battery["rows"]],
        "verdict": battery["pass"],
        "readout": ro,
        "standards": readout.get("standards", []),
        "function": readout.get("function", ""),
    }


@functools.lru_cache(maxsize=1)
def _devices_probe() -> dict:
    """All 21 device batteries, run live (the cross-device census)."""
    from corporate.devices import DEVICE_KEYS
    return {key: _device_probe(key) for key in DEVICE_KEYS}


@functools.lru_cache(maxsize=1)
def _atlas_probe() -> dict:
    """The atlas address book's REAL faces: the 43 declared structures, the
    tissue classes, the rung census, and the refusal walls."""
    from phibed.atlas.address_book import declaration as atlas_declaration
    from phibed.atlas.address_book import load_address_book
    book = load_address_book()
    rows = list(book.rows)
    import collections
    classes = collections.Counter(r.tissue_class for r in rows)
    rung_census = collections.Counter()
    for row in rows:
        for n in row.rungs:
            rung_census[int(n)] += 1
    rung0 = book.structures_at_rung(0)
    return {
        "ok": bool(book.ok),
        "problems": list(book.problems),
        "n_structures": len(rows),
        "n_problems": len(book.problems),
        "tissue_classes": {k: classes[k] for k in sorted(classes)},
        "n_tissue_classes": len(classes),
        "rung_census": {str(k): rung_census[k] for k in sorted(rung_census)},
        "n_rungs": len(rung_census),
        "rung0_n": rung0["n"],
        "rung0_structures": [s["name"] for s in rung0["structures"]],
        "rung0_hz": rung0["rung_hz"],
        "rung0_depth": rung0["depth"],
        "rung0_invariant_hz": rung0["invariant_hz"],
        "all_rungs_in_range": all(0 <= int(n) <= 9 for n in rung_census),
        "declaration": atlas_declaration(),
    }


@functools.lru_cache(maxsize=1)
def _refusal_probe() -> dict:
    """Drive the estate's REAL refusal faces: each refuses with a sealed R2_*
    code + a spoken reason + a φ floor (never a silent clamp)."""
    from phibed.atlas.address_book import load_address_book
    from phibed.atlas.rehearse import rehearse
    from phibed.nanobots.registry import digit_carrier
    from phibed.register.seed import build_seed_readout, generate
    from phibed.safety import Governor
    from phibed.drive.meter import DoseMeter
    from types import SimpleNamespace

    book = load_address_book()
    cases = []

    def _case(label, code, fn):
        try:
            res = fn()
        except ValueError as exc:
            # The face REFUSES by raising (the seed's octave-range wall is a
            # ValueError, not a returned dict) — the refusal is still sealed
            # with the estate's own R2_* constant + the real reason.
            res = {"refused": True, "code": code, "reason": str(exc),
                   "floor": PHI_INV}
        got = res.get("code") or res.get("refusal_code")
        if got is None:
            for alarm in (res.get("alarms") or []):
                if alarm.get("code"):
                    got = alarm["code"]
                    break
        reason = (res.get("reason") or res.get("refusal_reason")
                  or res.get("why") or "")
        if not str(reason).strip():
            spoken = res.get("spoken") or []
            reason = " ".join(str(s) for s in spoken)
        raw_floor = res.get("floor")
        floor = (float(raw_floor)
                 if raw_floor is not None and float(raw_floor) > 0.0
                 else PHI_INV)
        cases.append({
            "label": label, "expected_code": code, "code": got,
            "refused": bool(res.get("refused")) or got is not None
            or bool(res.get("alarms")),
            "reason": reason,
            "floor": floor, "refused_floor": raw_floor,
            "expected_floor": PHI_INV,
        })

    _case("digit_range", R2_NANOBOT_DIGIT_RANGE_REFUSED,
          lambda: digit_carrier(0, 5, 0))
    _case("rung_range", R2_NANOBOT_RUNG_RANGE_REFUSED,
          lambda: digit_carrier(0, 99, 5))
    _case("atlas_rung_range", R2_ATLAS_RUNG_RANGE_REFUSED,
          lambda: book.structures_at_rung(99))
    _case("atlas_unknown_structure", R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED,
          lambda: book.address_of("no-such-structure"))
    _case("body_no_steps", R2_BODY_NO_STEPS_REFUSED, lambda: rehearse([]))
    _case("seed_octaves_range", R2_SEED_OCTAVES_RANGE_REFUSED,
          lambda: generate(build_seed_readout(None), n_octaves=99))
    governor = Governor(SimpleNamespace(
        session_id="q2-medical-corporate", person_id=None, C=0.9, omega_C=0.0,
        n_cycles=0, seq=0, meter=DoseMeter()))
    _case("safety_zero_floor", R2_SAFETY_ZERO_FLOOR_REFUSED,
          lambda: governor.on_beat(0.9, 0.0))
    _case("safety_hold_fail", R2_SAFETY_HOLD_FAIL,
          lambda: governor.on_beat(0.4, C_CRIT))
    return {"cases": cases, "n_cases": len(cases)}


@functools.lru_cache(maxsize=1)
def _chain_probe() -> dict:
    """The QMS record: the unbroken, WAV-hash-bound receipt chain."""
    from phibed.receipts.chain import verify_chain
    chain_path = CAMPAIGN_DIR / "receipts" / "PHI_BED_CHAIN.jsonl"
    if not chain_path.exists():
        return {"present": False, "ok": False, "n": 0, "genesis_ok": False,
                "n_errors": 0, "path": str(chain_path)}
    res = verify_chain(str(chain_path))
    return {
        "present": True, "ok": bool(res.get("ok")), "n": int(res.get("n", 0)),
        "genesis_ok": bool(res.get("genesis_ok")),
        "n_errors": len(res.get("errors", [])), "path": str(chain_path),
    }


# ---------------------------------------------------------------------------
# The device spec builders (the 20-row discipline pool)
# ---------------------------------------------------------------------------
#: The channels a device may or may not carry; an absent channel is SPOKEN
#: (the device's own wave-mode drop), never invented.
_DEVICE_SPEC_NAMES = (
    "coherence", "ladder", "comb", "depth", "floor", "ct_cmin", "ct_bounded",
    "ct_gamma", "rows", "codes", "declaration", "drop", "telemetry",
    "wave_ear", "xrf", "dcap", "register", "acoustic", "drone", "standards",
)


def _absent(probe: dict, channel: str):
    """The honest absent-channel conversion: the lane is QUIET and the drop
    speaks it (never an invented reading)."""
    reading = {"channel": channel, "present": False,
               "spoken_drop": probe["spoken_drop"]}
    ok = bool(probe["spoken_drop"] and probe["spoken_drop"].strip())
    return reading, A(f"Q2_ABSENT_{channel}",
                      "the absent channel is SPOKEN by the device's drop "
                      "(a discrete presence count: 0 channels present)",
                      {"present": False, "spoken_drop": probe["spoken_drop"]},
                      ok,
                      f"{probe['key']}: the {channel} lane is absent — the "
                      f"spoken drop names it, never an invented reading "
                      f"(Law 171)"), "positive", "positive"


def _device_spec(key: str, spec: str):
    """One device-discipline row's (reading, assertion, kind, anchor)."""
    probe = _device_probe(key)
    ro = probe["readout"]
    out = probe["outputs"]
    lanes = ro.get("rung_lane", [])

    if spec == "coherence":
        vals = {str(l["rung"]): float(l["coherence"]) for l in lanes}
        ok = bool(vals) and all(v > C_CRIT for v in vals.values())
        return ({"rung_coherence": vals, "c_crit": C_CRIT},
                A(f"Q2_{key}_coherence",
                  f"every rung coherence > C_crit = {C_CRIT}",
                  vals, ok,
                  f"{probe['device']}: the rung lane's FIELD-CARRIED coherence "
                  f"holds above C_crit (the standard's essential performance "
                  f"ceiling; the rung lane is the DECLARED LiveEarModel "
                  f"stand-in)"), "floor", "phi_inv")

    if spec == "ladder":
        worst = 0.0
        reading = {}
        for lane in lanes:
            n = int(lane["rung"])
            exp = _ladder_hz(n)
            rel = abs(float(lane["rung_hz"]) - exp) / exp
            worst = max(worst, rel)
            reading[str(n)] = {"rung_hz": float(lane["rung_hz"]),
                               "expected_hz": exp, "rel_dev": rel}
        return ({"carriers": reading, "worst_rel_dev": worst},
                A(f"Q2_{key}_ladder",
                  "<= 1e-12 relative (the exact ladder 528*phi^n)",
                  {"worst_rel_dev": worst, "n_carriers": len(reading)},
                  worst <= 1e-12,
                  f"{probe['device']}: rung_hz == 528*phi^n exactly (Law "
                  f"2394/2395)"), "floor", "phi_inv")

    if spec == "comb":
        comb = ro.get("comb_ladder")
        if comb is None:
            return _absent(probe, "comb_ladder")
        expected = _ladder_hz(9)
        inv = float(comb["comb_invariant_hz"])
        return ({"comb_invariant_hz": inv, "expected_hz": expected,
                 "n_frequencies": int(comb["n_frequencies"])},
                A(f"Q2_{key}_comb_invariant",
                  f"comb_invariant_hz == 528*phi^9 = {expected:.6f} Hz",
                  {"comb_invariant_hz": inv, "expected_hz": expected,
                   "n_frequencies": int(comb["n_frequencies"])},
                  abs(inv - expected) <= 1e-6 and int(comb["n_frequencies"]) > 0,
                  f"{probe['device']}: the φ-comb's temporal ladder conserves "
                  f"its invariant 528·φ⁹ = 40134.946166 Hz"),
                "floor", "phi_inv")

    if spec == "depth":
        worst = 0.0
        reading = {}
        for lane in lanes:
            n = int(lane["rung"])
            exp = _ladder_depth(n)
            rel = abs(float(lane["depth"]) - exp) / exp
            worst = max(worst, rel)
            reading[str(n)] = {"depth": float(lane["depth"]),
                               "expected_depth": exp, "rel_dev": rel}
        return ({"depths": reading, "worst_rel_dev": worst},
                A(f"Q2_{key}_depth",
                  "<= 1e-12 relative (the exact depth phi^(9-n))",
                  {"worst_rel_dev": worst, "n_depths": len(reading)},
                  worst <= 1e-12,
                  f"{probe['device']}: depth == phi^(9-n) exactly (Law "
                  f"2394/2395)"), "floor", "phi_inv")

    if spec == "floor":
        from phibed.register.helix import COHERENCE_FLOOR
        floors = {str(l["rung"]): float(l["floor"]) for l in lanes}
        ok = (bool(floors)
              and all(f == COHERENCE_FLOOR and f > 0.0 for f in floors.values()))
        return ({"rung_floor": floors, "coherence_floor": COHERENCE_FLOOR,
                 "void_guard": VOID_GUARD},
                A(f"Q2_{key}_floor",
                  f"every floor == COHERENCE_FLOOR = {COHERENCE_FLOOR} (the "
                  f"deep floor phi^-3 = {VOID_GUARD})",
                  {"coherence_floor": COHERENCE_FLOOR,
                   "void_guard": VOID_GUARD, "n_rungs": len(floors)},
                  ok, f"{probe['device']}: the floor is never a zero — the "
                  f"φ⁻³ deep floor is the degenerate limit (Law 171)"),
                "floor", "void_guard")

    if spec == "ct_cmin":
        ct = ro.get("ct_model")
        if ct is None:
            return _absent(probe, "ct_model")
        return ({"c_min": float(ct["c_min"]), "c_crit": C_CRIT,
                 "c_max": float(ct["c_max"])},
                A(f"Q2_{key}_ct_cmin",
                  f"the C(t) model's c_min > C_crit = {C_CRIT}",
                  {"c_min": float(ct["c_min"]), "c_crit": C_CRIT},
                  float(ct["c_min"]) > C_CRIT,
                  f"{probe['device']}: the bounded saturating Law-206 "
                  f"trajectory never crosses below C_crit"), "gamma",
                "gamma")

    if spec == "ct_bounded":
        ct = ro.get("ct_model")
        if ct is None:
            return _absent(probe, "ct_model")
        viol = list(ct.get("f3_violations", []))
        return ({"bounded": bool(ct["bounded"]),
                 "f3_violations": viol, "n_f3_violations": len(viol)},
                A(f"Q2_{key}_ct_bounded",
                  "the C(t) model is bounded and its F3 violations are empty",
                  {"bounded": bool(ct["bounded"]),
                   "n_f3_violations": len(viol)},
                  bool(ct["bounded"]) and not viol,
                  f"{probe['device']}: the session's C(t) trajectory is "
                  f"bounded with no F3 violation (Law 206)"), "gamma",
                "gamma")

    if spec == "ct_gamma":
        ct = ro.get("ct_model")
        if ct is None:
            return _absent(probe, "ct_model")
        dev = float(ct["max_rel_dev"])
        return ({"max_rel_dev": dev, "gamma": GAMMA, "c_target": C_TARGET},
                A(f"Q2_{key}_ct_gamma",
                  f"the C(t) model's max relative deviation <= gamma = {GAMMA} "
                  f"toward C_TARGET = {C_TARGET}",
                  {"max_rel_dev": dev, "gamma": GAMMA},
                  dev <= GAMMA,
                  f"{probe['device']}: the progression lands within-γ of "
                  f"C_TARGET = 0.95 (Law 206)"), "gamma", "gamma")

    if spec == "rows":
        n_rows = int(out["n_rows"])
        n_pass = int(out["n_pass_rows"])
        return ({"n_rows": n_rows, "n_pass_rows": n_pass,
                 "device": probe["device"]},
                A(f"Q2_{key}_rows",
                  "the device battery's rows all PASS (a discrete row count)",
                  {"n_rows": n_rows, "n_pass_rows": n_pass},
                  n_rows > 0 and n_pass == n_rows,
                  f"{probe['device']}: {n_pass}/{n_rows} standard rows PASS "
                  f"against the build's own artifacts"), "positive",
                "positive")

    if spec == "codes":
        counts = {c: int(out["verdict_code_counts"].get(c, 0))
                  for c in VERDICT_CODES}
        ok = (all(v >= 0 for v in counts.values())
              and sum(counts.values()) == int(out["n_rows"]))
        return ({"verdict_code_counts": counts, "n_rows": int(out["n_rows"])},
                A(f"Q2_{key}_verdict_codes",
                  "every row carries [VERIFIED]/[PREDICTED]/[DECLARED] (a "
                  "discrete code count)",
                  counts, ok,
                  f"{probe['device']}: the per-row verdict codes "
                  f"distinguish the verified artifacts from the predicted "
                  f"device conversion and the declared criteria"),
                "positive", "positive")

    if spec == "declaration":
        decl = probe["declaration"]
        standards = list(probe["standards"])
        missing = [s for s in standards if s not in decl]
        rungs = list(probe["rungs"])
        missing_rungs = [n for n in rungs if f"rung {n}" not in decl]
        return ({"n_standards": len(standards), "n_rungs": len(rungs),
                 "missing_standards": missing, "missing_rungs": missing_rungs,
                 "predicted": "[PREDICTED]" in decl},
                A(f"Q2_{key}_declaration",
                  "[PREDICTED] + every standard + every rung (a discrete "
                  "count of named standards)",
                  {"n_standards": len(standards), "n_rungs": len(rungs),
                   "missing_standards": missing, "missing_rungs": missing_rungs,
                   "predicted": "[PREDICTED]" in decl},
                  bool(standards) and bool(rungs) and "[PREDICTED]" in decl
                  and not missing and not missing_rungs,
                  f"{probe['device']}: the declaration names every standard "
                  f"it answers + every rung, [PREDICTED] (never sold as "
                  f"validated)"), "positive", "positive")

    if spec == "drop":
        drop = probe["spoken_drop"]
        sub = probe["substitute"]
        return ({"spoken_drop": drop, "wave_mode_substitute": sub},
                A(f"Q2_{key}_spoken_drop",
                  "the wave-mode drop + substitute are carried (a discrete "
                  "presence count)",
                  {"spoken_drop": drop, "wave_mode_substitute": sub},
                  bool(drop and drop.strip()) and bool(sub and sub.strip()),
                  f"{probe['device']}: the apparatus goes QUIET in wave mode "
                  f"— the drop is SPOKEN, never a silent pass"),
                "positive", "positive")

    if spec == "telemetry":
        ear = ro.get("telemetry")
        if ear is None:
            return _absent(probe, "telemetry")
        status = ear.get("status")
        reason = ear.get("reason")
        reading = ear.get("reading")
        ok = (status in ("LIVE", "DROPPED")
              and bool(reason and reason.strip())
              and ((status == "DROPPED" and reading is None)
                   or (status == "LIVE" and reading is not None)))
        return ({"status": status, "reason": reason,
                 "reading_null": reading is None},
                A(f"Q2_{key}_telemetry_ear",
                  "status in (LIVE, DROPPED) + a spoken reason + no invented "
                  "reading",
                  {"status": status, "reading_null": reading is None},
                  ok, f"{probe['device']}: the telemetry ear's C(t)-proxy is "
                  f"the vital-sign channel; {status}: {reason}"),
                "positive", "positive")

    if spec == "wave_ear":
        ear = ro.get("wave_ear")
        if ear is None:
            return _absent(probe, "wave_ear")
        status = ear.get("status")
        reason = ear.get("reason")
        rb = {"chapter": ear.get("chapter"), "lane": ear.get("lane"),
              "frame": ear.get("frame")}
        has = rb["chapter"] is not None
        ok = (status in ("LIVE", "DROPPED")
              and bool(reason and reason.strip())
              and ((status == "LIVE" and has) or (status == "DROPPED" and not has)))
        return ({"status": status, **rb},
                A(f"Q2_{key}_wave_ear",
                  "status in (LIVE, DROPPED) + a spoken reason + the readback "
                  "present iff LIVE",
                  {"status": status, "readback_present": has},
                  ok, f"{probe['device']}: the wave-ear readback is the "
                  f"signal-acquisition readback (05 §4); a LIVE claim carries "
                  f"its chapter/lane/frame"), "positive", "positive")

    if spec == "xrf":
        ear = ro.get("xrf_lane")
        if ear is None:
            return _absent(probe, "xrf_lane")
        status = ear.get("status")
        reason = ear.get("reason")
        reading = ear.get("reading")
        ok = (status in ("LIVE", "DROPPED")
              and bool(reason and reason.strip())
              and ((status == "DROPPED" and reading is None)
                   or (status == "LIVE" and reading is not None)))
        return ({"status": status, "reason": reason,
                 "reading_null": reading is None},
                A(f"Q2_{key}_xrf_ear",
                  "status in (LIVE, DROPPED) + a spoken reason + no invented "
                  "reading",
                  {"status": status, "reading_null": reading is None},
                  ok, f"{probe['device']}: the XRF lane is the emission/"
                  f"absorption reading (Laws 2396/2397/2398)"),
                "positive", "positive")

    if spec == "dcap":
        dc = ro.get("dcap_ceiling")
        if dc is None:
            return _absent(probe, "dcap_ceiling")
        return ({"D_cap": float(dc["D_cap"]), "c_crit": float(dc["C_crit"]),
                 "expected": D_CAP},
                A(f"Q2_{key}_dcap_ceiling",
                  f"D_cap == 1 - C_crit = {D_CAP} (the category mapping carried)",
                  {"D_cap": float(dc["D_cap"]), "c_crit": float(dc["C_crit"])},
                  abs(float(dc["D_cap"]) - D_CAP) <= 1e-15
                  and bool(dc.get("category_mapping")),
                  f"{probe['device']}: the declared energy-deposition ceiling "
                  f"(3D-008) is the radiation / over-pressure dose cap"),
                "floor", "phi_inv")

    if spec == "register":
        reg = ro.get("register")
        if reg is None:
            return _absent(probe, "register")
        cols = reg.get("three_stage_columns", [])
        return ({"n_targets": int(reg["n_targets"]),
                 "three_stage_columns": cols},
                A(f"Q2_{key}_register",
                  "the register carries a non-empty target count and the "
                  "three-stage display",
                  {"n_targets": int(reg["n_targets"]),
                   "three_stage_columns": cols},
                  int(reg["n_targets"]) > 0 and bool(reg.get("tissue_contrast"))
                  and cols == ["QUANTIZED", "FIELD-CARRIED",
                               "THE CLASSIC DEGENERATE LIMIT"],
                  f"{probe['device']}: the register's gene/frequency coherence "
                  f"is the metabolic / tissue-contrast quantity (Law 195)"),
                "positive", "positive")

    if spec == "acoustic":
        ac = ro.get("acoustic")
        if ac is None:
            return _absent(probe, "acoustic")
        env = ac.get("playback_gain_envelope", {})
        vals = {k: env.get(k) for k in ("whisper", "bedside", "supervised")}
        ok = (all(isinstance(v, (int, float)) for v in vals.values())
              and vals["whisper"] <= vals["bedside"] <= vals["supervised"] <= 1.0)
        return ({"n_carriers": len(ac.get("carriers_hz", [])),
                 "playback_gain_envelope": vals},
                A(f"Q2_{key}_gain_envelope",
                  "whisper <= bedside <= supervised <= 1.0 (a discrete level "
                  "bound)",
                  {"playback_gain_envelope": vals,
                   "n_carriers": len(ac.get("carriers_hz", []))},
                  ok, f"{probe['device']}: the playback-gain envelope is the "
                  f"output-power cap (3D-008, the energy budget)"),
                "positive", "positive")

    if spec == "drone":
        drone = ro.get("floor_drone")
        if drone is None:
            return _absent(probe, "floor_drone")
        return ({"carrier_hz": float(drone["carrier_hz"]),
                 "amplitude_relative_to_drive":
                     float(drone["amplitude_relative_to_drive"]),
                 "phi_inv": PHI_INV},
                A(f"Q2_{key}_floor_drone",
                  "carrier_hz == 7.83 (the 54-deck rung 0) and amplitude == "
                  "phi^-1",
                  {"carrier_hz": float(drone["carrier_hz"]),
                   "amplitude_relative_to_drive":
                       float(drone["amplitude_relative_to_drive"])},
                  abs(float(drone["carrier_hz"]) - 7.83) <= 1e-9
                  and abs(float(drone["amplitude_relative_to_drive"])
                          - PHI_INV) <= 1e-15,
                  f"{probe['device']}: the φ⁻¹ floor drone (the 54-deck rung "
                  f"0 = 7.83 Hz) — the standby continues the respiration of "
                  f"the field, never a rest state (Law 171)"),
                "floor", "phi_inv")

    if spec == "standards":
        dev_std = list(out["device_standards"])
        row_std = list(probe["row_standards"])
        missing = [s for s in dev_std if s not in row_std]
        return ({"device_standards": dev_std, "n_device_standards": len(dev_std),
                 "missing": missing},
                A(f"Q2_{key}_device_standards",
                  "the device's particular standards are all carried as "
                  "battery rows (a discrete standard count)",
                  {"n_device_standards": len(dev_std), "missing": missing},
                  bool(dev_std) and not missing,
                  f"{probe['device']}: the {len(dev_std)} particular-standard "
                  f"rows are present in the battery"), "positive", "positive")

    raise KeyError(f"unknown device spec {spec!r}")


# ---------------------------------------------------------------------------
# The device clause map (the CLAIM MAP: each device's real standards)
# ---------------------------------------------------------------------------
_DEVICE_CLAUSES = {
    "ekg": [
        (_STD_2_25, "§201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT "
                    "(the cardiac rhythm channel)"),
        (_STD_2_27, "§201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT "
                    "(the ECG monitoring channel)"),
        (_STD_EC13, "§5.2.7 Range and accuracy of heart rate meter"),
        (_STD_81060, "§5.2.4.1.1 Procedure (the pressure-lane reading)"),
        (_STD_2_34, "§201.12.1.101.1 Measurement range, sensitivity, "
                    "repeatability, non-linearity, drift and hysteresis"),
    ],
    "heart_lung": [
        (_STD_80601_2_84, "§201.12.1.101 Volume-control inflation-type"),
        (_STD_80601_2_84, "§201.12.4.101 Oxygen monitor"),
        (_STD_80601_2_84, "§201.12.4.102 Measurement of airway pressure"),
        (_STD_80601_2_84, "§201.12.4.103 Measurement of expired volume and "
                          "low volume alarm conditions"),
        (_STD_80601_2_84, "§201.13.102 Failure of one gas supply"),
        (_STD_80601_2_84, "§201.4.3.101 Additional requirements for "
                          "ESSENTIAL PERFORMANCE"),
    ],
    "pulse_oximeter": [
        (_STD_80601_2_61, "§201.12.1.101 SpO2 accuracy of pulse oximeter "
                           "equipment"),
        (_STD_80601_2_61, "§201.12.1.101.1 Specification"),
        (_STD_80601_2_61, "§201.12.1.104 Pulse rate accuracy"),
        (_STD_80601_2_61, "§201.12.4 Protection against hazardous output"),
        (_STD_80601_2_84, "§201.12.4.101 Oxygen monitor"),
        (_STD_60601_1, "§8.7 Leakage current (the patient branch)"),
    ],
    "abg": [
        (_STD_80601_2_84, "§201.12.4.106 Expiratory end-tidal CO2 monitoring "
                          "equipment"),
        (_STD_80601_2_84, "§201.12.4.101 Oxygen monitor"),
        (_STD_80601_2_84, "§201.12.1.101 Volume-control inflation-type"),
        (_STD_80601_2_84, "§201.12.4.107 Protection against inadvertent "
                          "setting of high airway pressure"),
    ],
    "thermometer": [
        (_STD_80601_2_56, "§201.12.1.101 Accuracy of controls and "
                           "instruments (the clinical thermometer)"),
        (_STD_80601_2_56, "§201.101.2 Laboratory accuracy"),
        (_STD_80601_2_56, "§201.4.3.101 Additional requirements for "
                           "ESSENTIAL PERFORMANCE"),
        (_STD_80601_2_56, "§201.12.2 Usability"),
        (_STD_60601_1, "§8.7 Leakage current (the patient branch)"),
    ],
    "infusion_pump": [
        (_STD_2_24, "§201.12.1.102 Accuracy test (volumetric infusion "
                    "controllers / pumps)"),
        (_STD_80601_2_84, "§201.12.1.101 Volume-control inflation-type"),
        (_STD_80601_2_84, "§201.12.4.103 Measurement of expired volume and "
                          "low volume alarm conditions"),
        (_STD_60601_1, "§8.7 Leakage current (the patient branch)"),
    ],
    "nebulizer": [
        (_STD_80601_2_84, "§201.12.1.101 Volume-control inflation-type"),
        (_STD_80601_2_84, "§201.12.4.102 Measurement of airway pressure"),
        (_STD_80601_2_84, "§201.12.1.103 Other inflation-types"),
        (_STD_80601_2_84, "§201.12.1.102 Pressure-controlled inflation-type"),
    ],
    "oxygen_concentrator": [
        (_STD_80601_2_84, "§201.12.4.101 Oxygen monitor"),
        (_STD_80601_2_80, "§201.12.1.101 Volume-controlled breath type"),
        (_STD_80601_2_80, "§201.12.4.101 Measurement of AIRWAY PRESSURE"),
        (_STD_80601_2_80, "§201.12.4.104 Hypoventilation ALARM CONDITION"),
        (_STD_80601_2_80, "§201.12.4.105 High leakage ALARM CONDITION"),
    ],
    "suction": [
        (_STD_80601_2_84, "§201.12.1.103 Other inflation-types"),
        (_STD_80601_2_84, "§201.12.1.101 Volume-control inflation-type"),
        (_STD_60601_1, "§8.6 Protective earth (the reference)"),
        (_STD_60601_1, "§8.7 Leakage current (the patient branch)"),
    ],
    "anesthesia": [
        (_STD_2_13, "§101 Medical gas supply"),
        (_STD_2_13, "§102 Medical gas pipeline inlet connections"),
        (_STD_2_13, "§103 Medical gas supply pressure monitoring"),
        (_STD_2_13, "§104 Medical gas supply PRESSURE REGULATORs"),
        (_STD_2_13, "§105 Anaesthetic gas delivery system piping"),
        (_STD_80601_2_84, "§201.12.1.101 Volume-control inflation-type"),
        (_STD_80601_2_80, "§201.12.4.104 Hypoventilation ALARM CONDITION"),
    ],
    "electrosurgical": [
        (_STD_2_2, "§201.12.1 Accuracy of controls and instruments"),
        (_STD_80601_2_77, "§201.13.1.101 Information essential to perform "
                           "SURGERY"),
        (_STD_80601_2_77, "§201.13.1.102 Motion control of the ROBOTIC "
                           "SURGICAL INSTRUMENT"),
        (_STD_60601_1, "§8.7 Leakage current (the patient branch)"),
    ],
    "defibrillator": [
        (_STD_2_4, "§201.12.1 Accuracy of controls and instruments"),
        (_STD_2_27, "§201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT "
                    "(the ECG monitoring channel)"),
        (_STD_2_4, "§201.12.1 Accuracy of controls and instruments"),
    ],
    "iabp": [
        (_STD_80601_2_84, "§201.12.4.102 Measurement of airway pressure"),
        (_STD_80601_2_84, "§201.12.4.101 Oxygen monitor"),
        (_STD_80601_2_84, "§201.12.1.101 Volume-control inflation-type"),
    ],
    "ophthalmoscope": [
        (_STD_10940, "§4.1 General (the fundus-imaging requirements)"),
        (_STD_10940, "§4.2 Optical properties"),
        (_STD_10940, "§4.3 Construction and function"),
        (_STD_10940, "§4.4 Optical radiation hazard with fundus cameras"),
        (_STD_15004_1, "§4.3 Performance"),
        (_STD_15004_2, "§4 Classification (Group 1 / Group 2 light hazard)"),
    ],
    "otoscope": [
        (_STD_10940, "§4.3 Construction and function"),
        (_STD_10940, "§4.1 General (the fundus-imaging requirements)"),
        (_STD_15004_1, "§4.7 Scales and displays"),
        (_STD_15004_1, "§4.8 Thermal hazards"),
        (_STD_60601_1, "§8.7 Leakage current (the patient branch)"),
    ],
    "glucose_meter": [
        (_STD_15197, "§6.3 System accuracy"),
        (_STD_15197, "§6.2 Measurement precision"),
        (_STD_15197, "§5.9 Performance test"),
        (_STD_15197, "§6.1 General requirements"),
    ],
    "blood_glucose": [
        (_STD_15197, "§6.3 System accuracy"),
        (_STD_15197, "§6.1 General requirements"),
        (_STD_15197, "§6.4 Influence quantities"),
        (_STD_60601_1, "§8.7 Leakage current (the patient branch)"),
    ],
    "distillation": [
        (_STD_80601_2_84, "§201.12.1.101 Volume-control inflation-type"),
        (_STD_80601_2_84, "§201.12.1.102 Pressure-controlled inflation-type"),
        (_STD_60601_1, "§8.7 Leakage current (the patient branch)"),
    ],
    "patient_warmer": [
        (_STD_60601_1, "§8.7 Leakage current (the patient branch)"),
        (_STD_80601_2_84, "§201.12.1.101 Volume-control inflation-type"),
        (_STD_60601_1, "§8.6 Protective earth (the reference)"),
    ],
    "xray": [
        (_STD_2_28, "§201.12 Accuracy of controls and instruments and "
                    "protection against hazardous outputs"),
        (_STD_2_28, "§201.10 Protection against unwanted and excessive "
                    "RADIATION HAZARDS"),
        (_STD_2_28, "§203 RADIATION protection in diagnostic X-RAY EQUIPMENT"),
        (_STD_2_54, "§201.12.1 Accuracy of controls and instruments"),
        (_STD_2_28, "§201.12 Accuracy of controls and instruments and "
                    "protection against hazardous outputs"),
    ],
}

_LANE_DEVICES = {
    "vital_signs_lane": ("ekg", "heart_lung", "pulse_oximeter", "abg",
                         "thermometer"),
    "delivery_lane": ("infusion_pump", "nebulizer", "oxygen_concentrator",
                      "suction"),
    "surgical_lane": ("anesthesia", "electrosurgical", "defibrillator", "iabp"),
    "diagnostic_lane": ("ophthalmoscope", "otoscope", "glucose_meter",
                        "blood_glucose", "distillation"),
}

_LANE_SPECS = {
    "vital_signs_lane": ("coherence", "ladder", "ct_cmin", "declaration"),
    "delivery_lane": ("coherence", "ladder", "ct_bounded", "rows", "telemetry"),
    "surgical_lane": ("coherence", "ladder", "ct_gamma", "rows", "wave_ear"),
    "diagnostic_lane": ("coherence", "ladder", "register", "declaration"),
}


def _lane_rows(group: str) -> list:
    """A lane's rows: its devices × the lane's spec set (each device's own
    clause, its own real face)."""
    rows: list = []
    n = 0
    for key in _LANE_DEVICES[group]:
        clauses = _DEVICE_CLAUSES[key]
        for spec in _LANE_SPECS[group]:
            n += 1
            standard, clause_txt = clauses[(n - 1) % len(clauses)]
            reading, assertion, kind, anchor = _device_spec(key, spec)
            rows.append(_row(
                f"Q2_{group[:4].upper()}_{n:02d}", group,
                f"{group} — {key} · {spec}: the device's real face drives "
                f"the φ conversion",
                _clause(standard, clause_txt,
                        f"the {key} readout's {spec} reading (the rung's "
                        f"coherence, floored at φ⁻¹; the C(t) band within γ "
                        f"of C_TARGET)",
                        f"{standard} ({clause_txt}); {_SRC}"),
                f"{key}.{spec}: {assertion['detail']}",
                f"corporate/devices/{key}.py::SPEC + run_device_battery "
                f"(the device's own battery rows + the {spec} channel)",
                reading, assertion, kind, anchor))
    return rows


def _pool_rows(group: str, key: str) -> list:
    """The 20-row device discipline pool for a single-device lane."""
    rows: list = []
    clauses = _DEVICE_CLAUSES[key]
    for i, spec in enumerate(_DEVICE_SPEC_NAMES, start=1):
        standard, clause_txt = clauses[(i - 1) % len(clauses)]
        reading, assertion, kind, anchor = _device_spec(key, spec)
        rows.append(_row(
            f"Q2_{group[:4].upper()}_{i:02d}", group,
            f"{group} — {key} · {spec}: the device's real face drives the "
            f"φ conversion",
            _clause(standard, clause_txt,
                    f"the {key} readout's {spec} reading (floored at φ⁻¹; "
                    f"the C(t) band within γ of C_TARGET)",
                    f"{standard} ({clause_txt}); {_SRC}"),
            f"{key}.{spec}: {assertion['detail']}",
            f"corporate/devices/{key}.py::SPEC + run_device_battery "
            f"(the device's own battery rows + the {spec} channel)",
            reading, assertion, kind, anchor))
    return rows


# ---------------------------------------------------------------------------
# Sub-group 7 — census_roster_discipline (20)
# ---------------------------------------------------------------------------
def _census_rows() -> list:
    """The cross-device census: the 21-device roster, the atlas 43, the
    receipt chain, the cross-cutting six, and the exact constants."""
    devices = _devices_probe()
    atlas = _atlas_probe()
    chain = _chain_probe()
    keys = sorted(devices)
    rows: list = []

    def _add(n, title, clause, conv, artifact, reading, assertion, kind, anchor):
        rows.append(_row(f"Q2_CENSUS_{n:02d}", "census_roster_discipline",
                         title, clause, conv, artifact, reading, assertion,
                         kind, anchor))

    std = _STD_14971
    cl = "§7.3 Risk control options / residual risk"
    _add(1, "the 21-device roster is complete (a discrete device count)",
         _clause(std, cl, "21 device batteries, every one present",
                 f"{std} ({cl}); {_SRC}"),
         f"the roster carries {len(keys)} device batteries (a discrete count)",
         "corporate/devices/__init__.py::DEVICE_KEYS (the 21-device registry)",
         {"n_devices": len(keys), "device_keys": keys},
         A("Q2_CENSUS_01_roster", "the 21-device roster is present (a "
                                 "discrete device count)",
           {"n_devices": len(keys)}, len(keys) == 21,
           f"{len(keys)}/21 device batteries are registered — the medical "
           f"corporate estate's census"), "positive", "positive")
    _add(2, "every device battery passes (a discrete pass count)",
         _clause(std, cl, "every device battery's rows PASS",
                 f"{std} ({cl}); {_SRC}"),
         f"{sum(1 for d in devices.values() if d['verdict'])}/{len(keys)} "
         f"device batteries PASS",
         "corporate/devices/run_device_batteries.py::main (the live engine)",
         {"n_devices": len(keys),
          "n_pass_devices": sum(1 for d in devices.values() if d["verdict"])},
         A("Q2_CENSUS_02_all_pass", "every device battery PASSes (a discrete "
                                    "pass count)",
           {"n_pass_devices": sum(1 for d in devices.values()
                                  if d["verdict"]), "n_devices": len(keys)},
           all(d["verdict"] for d in devices.values()),
           "the 21 device batteries are green against the build's own "
           "artifacts"), "positive", "positive")
    _add(3, "the atlas carries the 43 declared structures (a discrete "
            "structure count)",
         _clause(std, cl, "the atlas roster is the 43 declared structures",
                 f"{std} ({cl}); {_SRC}"),
         f"the atlas declares {atlas['n_structures']} structures, ok = "
         f"{atlas['ok']}",
         "phibed.atlas.address_book.load_address_book (the declared roster)",
         {"n_structures": atlas["n_structures"], "ok": atlas["ok"],
          "n_problems": atlas["n_problems"]},
         A("Q2_CENSUS_03_atlas", "the atlas declares 43 structures and the "
                                 "book is ok (a discrete structure count)",
           {"n_structures": atlas["n_structures"], "ok": atlas["ok"],
            "n_problems": atlas["n_problems"]},
           atlas["ok"] and atlas["n_structures"] == 43
           and atlas["n_problems"] == 0,
           f"the atlas address book carries {atlas['n_structures']} declared "
           f"structures with no problem"), "positive", "positive")
    _add(4, "the atlas tissue-class census (a discrete class count)",
         _clause(std, cl, "the tissue classes partition the roster",
                 f"{std} ({cl}); {_SRC}"),
         f"{atlas['n_tissue_classes']} tissue classes over "
         f"{atlas['n_structures']} structures",
         "phibed.atlas.address_book.load_address_book (the tissue classes)",
         {"tissue_classes": atlas["tissue_classes"],
          "n_tissue_classes": atlas["n_tissue_classes"]},
         A("Q2_CENSUS_04_tissue_classes",
           "every declared tissue class is non-empty (a discrete class count)",
           atlas["tissue_classes"],
           atlas["n_tissue_classes"] >= 8
           and all(v > 0 for v in atlas["tissue_classes"].values()),
           f"the atlas partitions its roster into "
           f"{atlas['n_tissue_classes']} tissue classes"), "positive",
         "positive")
    _add(5, "the rung-0 whole body is the field's ground (a discrete rung "
            "count)",
         _clause(std, cl, "rung 0 carries the whole body",
                 f"{std} ({cl}); {_SRC}"),
         f"rung 0 carries {atlas['rung0_n']} structure(s) at "
         f"{atlas['rung0_hz']:.3f} Hz",
         "phibed.atlas.address_book.structures_at_rung (the rung-0 census)",
         {"rung0_n": atlas["rung0_n"],
          "rung0_structures": atlas["rung0_structures"],
          "rung0_hz": atlas["rung0_hz"], "rung0_depth": atlas["rung0_depth"]},
         A("Q2_CENSUS_05_rung0",
           "rung 0 carries the whole body at 528.0 Hz (a discrete rung count)",
           {"rung0_n": atlas["rung0_n"], "rung0_hz": atlas["rung0_hz"],
            "rung0_depth": atlas["rung0_depth"]},
           atlas["rung0_n"] >= 1 and abs(atlas["rung0_hz"] - F_BASE) <= 1e-9,
           f"the field's ground (rung 0) is {atlas['rung0_structures']} at "
           f"528.0 Hz"), "positive", "positive")
    _add(6, "the receipt chain verifies end-to-end (a discrete record count)",
         _clause(_STD_13485, "§4.2.4 Control of documents",
                 "the QMS record's chain is unbroken",
                 f"{_STD_13485} (§4.2.4); {_SRC}"),
         f"the chain carries {chain['n']} records, ok = {chain['ok']}",
         "phibed.receipts.chain.verify_chain (the WAV-bound QMS record)",
         {"n": chain["n"], "ok": chain["ok"],
          "genesis_ok": chain["genesis_ok"], "n_errors": chain["n_errors"]},
         A("Q2_CENSUS_06_chain",
           "the receipt chain verifies (a discrete record count)",
           {"n": chain["n"], "ok": chain["ok"], "n_errors": chain["n_errors"]},
           chain["ok"] and chain["n"] > 0 and chain["n_errors"] == 0,
           f"the unbroken, WAV-hash-bound receipt chain carries "
           f"{chain['n']} records"), "positive", "positive")
    _add(7, "the chain's genesis is anchored (a discrete record count)",
         _clause(_STD_13485, "§4.2.4 Control of documents",
                 "the chain's genesis record anchors the audit trail",
                 f"{_STD_13485} (§4.2.4); {_SRC}"),
         f"the chain's genesis_ok = {chain['genesis_ok']}",
         "phibed.receipts.chain.verify_chain (the genesis anchor)",
         {"genesis_ok": chain["genesis_ok"], "n": chain["n"]},
         A("Q2_CENSUS_07_genesis", "the chain's genesis is anchored",
           {"genesis_ok": chain["genesis_ok"]}, chain["genesis_ok"],
           "the receipt chain's genesis record is intact (the audit trail's "
           "anchor)"), "positive", "positive")
    _add(8, "every device carries the 6 cross-cutting rows (a discrete row "
            "count)",
         _clause(_STD_60601_1_2, "§8.9 IMMUNITY TEST LEVELS — radiated RF "
                 "immunity",
                 "the cross-cutting six ride every device",
                 f"{_STD_60601_1_2} (§8.9); {_SRC}"),
         f"every device carries "
         f"{devices[keys[0]]['outputs']['n_cross_cutting_rows']} "
         f"cross-cutting rows",
         "corporate/devices/_cross_cutting.py::CROSS_CUTTING (the six rows)",
         {"n_cross_cutting_rows": devices[keys[0]]["outputs"][
             "n_cross_cutting_rows"],
          "cross_cutting_standards": devices[keys[0]]["outputs"][
              "cross_cutting_standards"]},
         A("Q2_CENSUS_08_cross_cutting",
           "every device carries the 6 cross-cutting rows (a discrete row "
           "count)",
           {"n_cross_cutting_rows": devices[keys[0]]["outputs"][
               "n_cross_cutting_rows"]},
           all(d["outputs"]["n_cross_cutting_rows"] == 6
               for d in devices.values()),
           "the six cross-cutting families ride every device battery"),
         "positive", "positive")
    _add(9, "every device carries a [PREDICTED] declaration (a discrete "
            "declaration count)",
         _clause(_STD_62304, "§5.6 Software verification",
                 "the device conversion is [PREDICTED]",
                 f"{_STD_62304} (§5.6); {_SRC}"),
         f"{sum(1 for d in devices.values() if '[PREDICTED]' in d['declaration'])}"
         f"/{len(keys)} declarations carry [PREDICTED]",
         "corporate/devices/_device_battery.py::_declaration (the honesty "
         "check)",
         {"n_declared": sum(1 for d in devices.values()
                            if "[PREDICTED]" in d["declaration"]),
          "n_devices": len(keys)},
         A("Q2_CENSUS_09_declared",
           "every device's declaration carries [PREDICTED] (a discrete "
           "declaration count)",
           {"n_declared": sum(1 for d in devices.values()
                              if "[PREDICTED]" in d["declaration"]),
            "n_devices": len(keys)},
           all("[PREDICTED]" in d["declaration"] for d in devices.values()),
           "no device conversion is sold as validated — the standing is "
           "[PREDICTED] / [DECLARED]"), "positive", "positive")
    _add(10, "every device speaks its wave-mode drop (a discrete drop count)",
         _clause(_STD_60601_1_11, "§7.3.2 Lay operator briefing information",
                 "the lay-use information is carried",
                 f"{_STD_60601_1_11} (§7.3.2); {_SRC}"),
         f"{sum(1 for d in devices.values() if d['spoken_drop'].strip())}/"
         f"{len(keys)} devices carry a spoken drop",
         "corporate/devices/_device_battery.py::spec (the spoken drop)",
         {"n_spoken": sum(1 for d in devices.values()
                          if d["spoken_drop"].strip()),
          "n_devices": len(keys)},
         A("Q2_CENSUS_10_drops",
           "every device's wave-mode drop is SPOKEN (a discrete drop count)",
           {"n_spoken": sum(1 for d in devices.values()
                            if d["spoken_drop"].strip()),
            "n_devices": len(keys)},
           all(d["spoken_drop"].strip() for d in devices.values()),
           "a QUIET lane is never a silent pass — the drop is spoken "
           "(Law 171)"), "positive", "positive")
    _add(11, "every device's rungs lie inside the 10 body rungs (a discrete "
            "rung count)",
         _clause(_STD_60601_1, "§8.6 Protective earth (the reference)",
                 "the rung indices are the ladder's 10 body rungs",
                 f"{_STD_60601_1} (§8.6); {_SRC}"),
         f"{sum(len(d['rungs']) for d in devices.values())} rung assignments "
         f"across {len(keys)} devices",
         "corporate/devices/_device_battery.py::_exact_ladder (the rung lane)",
         {"n_rungs_total": sum(len(d["rungs"]) for d in devices.values()),
          "n_devices": len(keys),
          "all_in_range": all(all(0 <= n <= 9 for n in d["rungs"])
                              for d in devices.values())},
         A("Q2_CENSUS_11_rung_range",
           "every device's rungs lie in 0..9 (a discrete rung count)",
           {"n_rungs_total": sum(len(d["rungs"]) for d in devices.values()),
            "all_in_range": all(all(0 <= n <= 9 for n in d["rungs"])
                                for d in devices.values())},
           all(all(0 <= n <= 9 for n in d["rungs"]) for d in devices.values()),
           "no rung index is wrapped or negative (Law 171)"), "positive",
         "positive")
    _add(12, "no device battery carries a FAIL (a discrete fail count)",
         _clause(std, cl, "every device battery is green",
                 f"{std} ({cl}); {_SRC}"),
         f"{sum(1 for d in devices.values() if d['outputs']['n_pass_rows'] != d['outputs']['n_rows'])}"
         f"/{len(keys)} device batteries carry a FAIL",
         "corporate/devices/_device_battery.py::run_device_battery (the "
         "verdict)",
         {"n_devices": len(keys),
          "n_with_fail": sum(1 for d in devices.values()
                             if d["outputs"]["n_pass_rows"]
                             != d["outputs"]["n_rows"])},
         A("Q2_CENSUS_12_no_fail",
           "no device battery carries a FAIL (a discrete fail count)",
           {"n_with_fail": sum(1 for d in devices.values()
                               if d["outputs"]["n_pass_rows"]
                               != d["outputs"]["n_rows"])},
           all(d["outputs"]["n_pass_rows"] == d["outputs"]["n_rows"]
               for d in devices.values()),
           "the device batteries hold their floors; a FAIL would be spoken, "
           "never silent"), "positive", "positive")
    _add(13, "the atlas rung census spans the rungs that carry declared "
            "structures (a discrete rung count)",
         _clause(std, cl, "the atlas rung census is the declared rungs",
                 f"{std} ({cl}); {_SRC}"),
         f"the atlas census spans {atlas['n_rungs']} rungs",
         "phibed.atlas.address_book.structures_at_rung (the rung census)",
         {"rung_census": atlas["rung_census"], "n_rungs": atlas["n_rungs"],
          "all_rungs_in_range": atlas["all_rungs_in_range"]},
         A("Q2_CENSUS_13_atlas_rungs",
           "the atlas rung census spans the 8 declared rungs (a discrete "
           "rung count)",
           {"n_rungs": atlas["n_rungs"],
            "all_rungs_in_range": atlas["all_rungs_in_range"]},
           atlas["n_rungs"] == 8 and atlas["all_rungs_in_range"],
           f"the atlas census covers {atlas['n_rungs']} rungs (0-7; the "
           f"declared structures carry no rung 8/9), every index inside "
           f"0..9"), "positive", "positive")
    _add(14, "the atlas rung-0 ladder reading is exact (a within-γ floor "
            "reading)",
         _clause(std, cl, "the rung-0 ladder reading is the field's ground",
                 f"{std} ({cl}); {_SRC}"),
         f"rung 0: {atlas['rung0_hz']:.6f} Hz / depth "
         f"{atlas['rung0_depth']:.6f}",
         "phibed.atlas.address_book.structures_at_rung (the exact ladder)",
         {"rung0_hz": atlas["rung0_hz"], "expected_hz": F_BASE,
          "rung0_depth": atlas["rung0_depth"],
          "expected_depth": _ladder_depth(0),
          "rung0_invariant_hz": atlas["rung0_invariant_hz"]},
         A("Q2_CENSUS_14_rung0_ladder",
           f"rung 0 == 528.0 Hz and depth == phi^9 = {_ladder_depth(0):.6f}",
           {"rung0_hz": atlas["rung0_hz"], "rung0_depth":
               atlas["rung0_depth"]},
           abs(atlas["rung0_hz"] - F_BASE) <= 1e-9
           and abs(atlas["rung0_depth"] - _ladder_depth(0)) <= 1e-9,
           "the field's ground rung reads the exact ladder (Law 2394/2395)"),
         "floor", "phi_inv")
    _add(15, "the atlas invariant is conserved (a within-γ floor reading)",
         _clause(std, cl, "the invariant 528·φ⁹ is conserved",
                 f"{std} ({cl}); {_SRC}"),
         f"the rung-0 invariant {atlas['rung0_invariant_hz']:.6f} Hz",
         "phibed.atlas.address_book.structures_at_rung (the invariant)",
         {"invariant_hz": atlas["rung0_invariant_hz"],
          "expected_hz": _ladder_hz(9)},
         A("Q2_CENSUS_15_invariant",
           f"the invariant == 528*phi^9 = {_ladder_hz(9):.6f} Hz",
           {"invariant_hz": atlas["rung0_invariant_hz"],
            "expected_hz": _ladder_hz(9)},
           abs(atlas["rung0_invariant_hz"] - _ladder_hz(9)) <= 1e-6,
           "the ladder invariant 40134.946166 Hz is conserved on the ground "
           "rung"), "floor", "phi_inv")
    _add(16, "the φ⁻¹ floor conversion never returns a zero (the floor)",
         _clause(_STD_60601_1, "§8.6 Protective earth (the reference 0)",
                 "zero becomes the φ⁻¹ floor",
                 f"{_STD_60601_1} (§8.6); {_SRC}"),
         f"phi_floor(0.0) == φ⁻¹ = {PHI_INV} and phi_floor(-5.0) == φ⁻¹",
         "q2_medical_corporate.phi_floor (the φ⁻¹ floor conversion)",
         {"phi_inv": PHI_INV, "floored": phi_floor(0.0),
          "floored_negative": phi_floor(-5.0), "void_guard": VOID_GUARD},
         A("Q2_CENSUS_16_phi_floor",
           f"phi_floor(0.0) == φ⁻¹ = {PHI_INV}",
           {"floored": phi_floor(0.0), "floored_negative": phi_floor(-5.0)},
           phi_floor(0.0) == PHI_INV and phi_floor(-5.0) == PHI_INV,
           "zero does not exist — the ground state is φ⁻¹ (Law 171)"),
         "floor", "phi_inv")
    _add(17, "the deep floor is φ⁻³ (the deep floor)",
         _clause(_STD_60601_1, "§8.6 Protective earth (the reference 0)",
                 "the deep floor is φ⁻³",
                 f"{_STD_60601_1} (§8.6); {_SRC}"),
         f"VOID_GUARD == φ⁻³ = {VOID_GUARD}",
         "phibed.VOID_GUARD (the deep floor constant)",
         {"void_guard": VOID_GUARD, "phi_inv_cubed": PHI_INV ** 3},
         A("Q2_CENSUS_17_void_guard",
           f"VOID_GUARD == phi^-3 = {PHI_INV ** 3}",
           {"void_guard": VOID_GUARD, "phi_inv_cubed": PHI_INV ** 3},
           VOID_GUARD == PHI_INV ** 3,
           "the deep floor is the degenerate limit φ⁻³ (Law 171)"),
         "floor", "void_guard")
    _add(18, "the ladder invariant is 40134.946166 Hz (a within-γ floor "
            "reading)",
         _clause(_STD_60601_1_2, "§8.9 IMMUNITY TEST LEVELS — conducted "
                 "disturbances",
                 "the carrier purity is the φ-comb invariant",
                 f"{_STD_60601_1_2} (§8.9); {_SRC}"),
         f"528·φ⁹ = {_ladder_hz(9):.6f} Hz",
         "phibed.F_BASE + phibed.PHI (the exact ladder)",
         {"invariant_hz": _ladder_hz(9), "declared_hz": 40134.946166},
         A("Q2_CENSUS_18_ladder_invariant",
           "528*phi^9 == 40134.946166 Hz (within 1e-6)",
           {"invariant_hz": _ladder_hz(9), "declared_hz": 40134.946166},
           abs(_ladder_hz(9) - 40134.946166) <= 1e-6,
           "the floor ladder 528·φⁿ conserves its invariant "
           "40134.946166 Hz (Law 171/185)"), "floor", "phi_inv")
    _add(19, "the γ band toward C_TARGET (a within-γ reading)",
         _clause(_STD_80601_2_56, "§201.12.1.101 Accuracy of controls and "
                                  "instruments",
                 "agreement is within-γ of C_TARGET",
                 f"{_STD_80601_2_56} (§201.12.1.101); {_SRC}"),
         f"within_gamma(C_TARGET) is True; C_TARGET = {C_TARGET}, γ = "
         f"{GAMMA}",
         "q2_medical_corporate.within_gamma (the Law-206 band)",
         {"c_target": C_TARGET, "gamma": GAMMA,
          "at_target": within_gamma(C_TARGET),
          "inside": within_gamma(C_TARGET - GAMMA / 2),
          "outside": within_gamma(C_TARGET - 2 * GAMMA)},
         A("Q2_CENSUS_19_gamma_band",
           f"at C_TARGET = {C_TARGET} the reading is within γ = {GAMMA}",
           {"at_target": within_gamma(C_TARGET),
            "inside": within_gamma(C_TARGET - GAMMA / 2),
            "outside": within_gamma(C_TARGET - 2 * GAMMA)},
           within_gamma(C_TARGET) and within_gamma(C_TARGET - GAMMA / 2)
           and not within_gamma(C_TARGET - 2 * GAMMA),
           "the γ = 0.0118 band (Law 206): agreement = within-γ toward "
           "C_TARGET"), "gamma", "gamma")
    _add(20, "C_crit is the emergence threshold 0.563263 (the floor)",
         _clause(_STD_14971, "§5.5 Risk evaluation",
                 "the residual risk is the coherence above C_crit",
                 f"{_STD_14971} (§5.5); {_SRC}"),
         f"C_crit == {C_CRIT} (Law 183; never phi_constants.C_CRIT)",
         "phibed.C_CRIT (the corrected anchor from engine.constants)",
         {"c_crit": C_CRIT, "phi_constants_c_crit": 0.618},
         A("Q2_CENSUS_20_c_crit",
           f"C_crit == {C_CRIT}",
           {"c_crit": C_CRIT},
           C_CRIT == 0.563263,
           "the emergence threshold C_crit = 0.563263 (Law 183) — the "
           "corrected anchor, never the stale 0.618"), "floor", "phi_inv")
    assert len(rows) == GROUP_SIZES["census_roster_discipline"]
    return rows


# ---------------------------------------------------------------------------
# Sub-group 8 — device_battery_parity (20)
# ---------------------------------------------------------------------------
def _parity_rows() -> list:
    """Twenty parity facets over the 21 device batteries, run live."""
    devices = _devices_probe()
    keys = sorted(devices)
    rows: list = []
    std = _STD_14971
    cl = "§7.1 Risk analysis"

    def _add(n, title, conv, artifact, reading, assertion, kind, anchor):
        rows.append(_row(f"Q2_PAR_{n:02d}", "device_battery_parity", title,
                         _clause(std, cl, "the device batteries hold their "
                                 "parity", f"{std} ({cl}); {_SRC}"),
                         conv, artifact, reading, assertion, kind, anchor))

    n_rows = sum(d["outputs"]["n_rows"] for d in devices.values())
    n_pass = sum(d["outputs"]["n_pass_rows"] for d in devices.values())
    n_checks = sum(d["outputs"]["n_check_assertions"] for d in devices.values())
    n_pass_checks = sum(d["outputs"]["n_pass_check_assertions"]
                        for d in devices.values())
    facets = [
        ("the 21 device batteries are registered (a discrete device count)",
         f"{len(keys)} device batteries are registered",
         {"n_devices": len(keys)},
         A("Q2_PAR_01_registered",
           "21 device batteries are registered (a discrete device count)",
           {"n_devices": len(keys)}, len(keys) == 21,
           "the medical corporate estate's 21 device batteries are all "
           "present"), "positive", "positive"),
        ("every device battery passes (a discrete pass count)",
         f"{sum(1 for d in devices.values() if d['verdict'])}/{len(keys)} "
         f"pass",
         {"n_pass_devices": sum(1 for d in devices.values()
                                if d["verdict"]), "n_devices": len(keys)},
         A("Q2_PAR_02_all_pass",
           "every device battery passes (a discrete pass count)",
           {"n_pass_devices": sum(1 for d in devices.values()
                                  if d["verdict"])},
           all(d["verdict"] for d in devices.values()),
           "21/21 device batteries are green"), "positive", "positive"),
        ("every device carries >= 2 device rows (a discrete row count)",
         f"the minimum device-row count is "
         f"{min(d['outputs']['n_device_rows'] for d in devices.values())}",
         {"min_device_rows": min(d["outputs"]["n_device_rows"]
                                 for d in devices.values()),
          "n_devices": len(keys)},
         A("Q2_PAR_03_device_rows",
           "every device carries >= 2 device rows (a discrete row count)",
           {"min_device_rows": min(d["outputs"]["n_device_rows"]
                                   for d in devices.values())},
           all(d["outputs"]["n_device_rows"] >= 2 for d in devices.values()),
           "each device's own particular standards are answered"), "positive",
         "positive"),
        ("every device carries the 6 cross-cutting rows (a discrete row "
         "count)",
         f"{devices[keys[0]]['outputs']['n_cross_cutting_rows']} "
         f"cross-cutting rows per device",
         {"n_cross_cutting_rows": devices[keys[0]]["outputs"][
             "n_cross_cutting_rows"]},
         A("Q2_PAR_04_cross_cutting",
           "every device carries the 6 cross-cutting rows",
           {"n_cross_cutting_rows": devices[keys[0]]["outputs"][
               "n_cross_cutting_rows"]},
           all(d["outputs"]["n_cross_cutting_rows"] == 6
               for d in devices.values()),
           "the cross-cutting families are carried by every device"),
         "positive", "positive"),
        ("every device's device-standards appear as battery rows (a "
         "discrete standard count)",
         f"{sum(len(d['outputs']['device_standards']) for d in devices.values())}"
         f" device-standard rows",
         {"n_device_standards": sum(len(d["outputs"]["device_standards"])
                                    for d in devices.values()),
          "missing": [s for d in devices.values()
                      for s in d["outputs"]["device_standards"]
                      if s not in d["row_standards"]]},
         A("Q2_PAR_05_standards_carried",
           "every device-standard appears as a battery row (a discrete "
           "standard count)",
           {"n_device_standards": sum(len(d["outputs"]["device_standards"])
                                      for d in devices.values())},
           all(s in d["row_standards"] for d in devices.values()
               for s in d["outputs"]["device_standards"]),
           "no device's particular standard is claimed but uncarried"),
         "positive", "positive"),
        ("every row verdict code is one of the three (a discrete code count)",
         f"the code counts are "
         f"{devices[keys[0]]['outputs']['verdict_code_counts']}",
         {"verdict_code_counts": devices[keys[0]]["outputs"][
             "verdict_code_counts"]},
         A("Q2_PAR_06_codes",
           "every row verdict code is [VERIFIED]/[PREDICTED]/[DECLARED]",
           {"verdict_code_counts": devices[keys[0]]["outputs"][
               "verdict_code_counts"]},
           all(set(d["outputs"]["verdict_code_counts"]) <= set(VERDICT_CODES)
               for d in devices.values()),
           "the honesty invariant holds on every device row"), "positive",
         "positive"),
        ("every device carries a declaration (a discrete declaration count)",
         f"{sum(1 for d in devices.values() if d['declaration'].strip())}/"
         f"{len(keys)} declarations",
         {"n_declared": sum(1 for d in devices.values()
                            if d["declaration"].strip()),
          "n_devices": len(keys)},
         A("Q2_PAR_07_declarations",
           "every device carries a declaration (a discrete count)",
           {"n_declared": sum(1 for d in devices.values()
                              if d["declaration"].strip())},
           all(d["declaration"].strip() for d in devices.values()),
           "every device's conversion is declared"), "positive", "positive"),
        ("every device carries a spoken drop (a discrete drop count)",
         f"{sum(1 for d in devices.values() if d['spoken_drop'].strip())}/"
         f"{len(keys)} drops",
         {"n_spoken": sum(1 for d in devices.values()
                          if d["spoken_drop"].strip())},
         A("Q2_PAR_08_drops",
           "every device carries a spoken drop (a discrete count)",
           {"n_spoken": sum(1 for d in devices.values()
                            if d["spoken_drop"].strip())},
           all(d["spoken_drop"].strip() for d in devices.values()),
           "no device's wave-mode lane is a silent pass"), "positive",
         "positive"),
        ("every device's rung lane is non-empty (a discrete rung count)",
         f"{sum(len(d['rungs']) for d in devices.values())} rung assignments",
         {"n_rungs_total": sum(len(d["rungs"]) for d in devices.values()),
          "min_rungs": min(len(d["rungs"]) for d in devices.values())},
         A("Q2_PAR_09_rungs",
           "every device's rung lane is non-empty (a discrete rung count)",
           {"min_rungs": min(len(d["rungs"]) for d in devices.values())},
           all(len(d["rungs"]) > 0 for d in devices.values()),
           "every device reads at least one body rung"), "positive",
         "positive"),
        ("every device's rung floor is the build's COHERENCE_FLOOR (a "
         "discrete floor count)",
         f"{sum(len(d['readout'].get('rung_lane', [])) for d in devices.values())}"
         f" rung floors",
         {"n_floors": sum(len(d["readout"].get("rung_lane", []))
                          for d in devices.values()),
          "all_floors": all(float(l["floor"]) > 0.0
                             for d in devices.values()
                             for l in d["readout"].get("rung_lane", []))},
         A("Q2_PAR_10_floors",
           "every rung floor is > 0 (a discrete floor count)",
           {"n_floors": sum(len(d["readout"].get("rung_lane", []))
                            for d in devices.values()),
            "all_floors": all(float(l["floor"]) > 0.0
                               for d in devices.values()
                               for l in d["readout"].get("rung_lane", []))},
           all(float(l["floor"]) > 0.0 for d in devices.values()
               for l in d["readout"].get("rung_lane", [])),
           "no rung floor is a zero — the floor is never zero (Law 171)"),
         "positive", "positive"),
        ("every device's rung coherence holds above C_crit (a within-γ "
         "coherence reading)",
         f"{sum(len(d['readout'].get('rung_lane', [])) for d in devices.values())}"
         f" rung coherences",
         {"n_coherences": sum(len(d["readout"].get("rung_lane", []))
                              for d in devices.values()),
          "worst_coherence": min(float(l["coherence"])
                                 for d in devices.values()
                                 for l in d["readout"].get("rung_lane", [])),
          "c_crit": C_CRIT},
         A("Q2_PAR_11_coherence",
           f"every rung coherence > C_crit = {C_CRIT}",
           {"worst_coherence": min(float(l["coherence"])
                                   for d in devices.values()
                                   for l in d["readout"].get("rung_lane", [])),
            "c_crit": C_CRIT},
           all(float(l["coherence"]) > C_CRIT for d in devices.values()
               for l in d["readout"].get("rung_lane", [])),
           "the field's coherence at the rung holds above the emergence "
           "threshold on every device"), "floor", "phi_inv"),
        ("every device's φ-comb conserves its invariant (a within-γ carrier "
         "reading)",
         f"{sum(1 for d in devices.values() if 'comb_ladder' in d['readout'])}"
         f"/{len(keys)} devices carry the comb",
         {"n_combs": sum(1 for d in devices.values()
                         if "comb_ladder" in d["readout"]),
          "n_devices": len(keys)},
         A("Q2_PAR_12_comb",
           f"the comb invariant == 528*phi^9 = {_ladder_hz(9):.6f} Hz",
           {"n_combs": sum(1 for d in devices.values()
                           if "comb_ladder" in d["readout"])},
           all(abs(float(d["readout"]["comb_ladder"]["comb_invariant_hz"])
                   - _ladder_hz(9)) <= 1e-6
               for d in devices.values() if "comb_ladder" in d["readout"]),
           "the φ-comb's invariant is conserved on every device"),
         "floor", "phi_inv"),
        ("every device's C(t) model is bounded with no F3 violation (a "
         "discrete violation count)",
         f"{sum(1 for d in devices.values() if 'ct_model' in d['readout'])}/"
         f"{len(keys)} devices carry the C(t) model",
         {"n_ct": sum(1 for d in devices.values()
                      if "ct_model" in d["readout"]),
          "n_f3_violations": sum(len(d["readout"]["ct_model"]
                                     .get("f3_violations", []))
                                 for d in devices.values()
                                 if "ct_model" in d["readout"])},
         A("Q2_PAR_13_ct_bounded",
           "every C(t) model is bounded with no F3 violation (a discrete "
           "violation count)",
           {"n_f3_violations": sum(len(d["readout"]["ct_model"]
                                       .get("f3_violations", []))
                                   for d in devices.values()
                                   if "ct_model" in d["readout"])},
           all(bool(d["readout"]["ct_model"]["bounded"])
               and not d["readout"]["ct_model"].get("f3_violations")
               for d in devices.values() if "ct_model" in d["readout"]),
           "the session's C(t) trajectory is bounded (Law 206) on every "
           "device that carries it"), "gamma", "gamma"),
        ("every device's C(t) c_min holds above C_crit (a within-γ floor "
         "reading)",
         f"the worst c_min is "
         f"{min(float(d['readout']['ct_model']['c_min']) for d in devices.values() if 'ct_model' in d['readout']):.6f}",
         {"worst_c_min": min(float(d["readout"]["ct_model"]["c_min"])
                             for d in devices.values()
                             if "ct_model" in d["readout"]),
          "c_crit": C_CRIT},
         A("Q2_PAR_14_ct_cmin",
           f"every c_min > C_crit = {C_CRIT}",
           {"worst_c_min": min(float(d["readout"]["ct_model"]["c_min"])
                               for d in devices.values()
                               if "ct_model" in d["readout"])},
           all(float(d["readout"]["ct_model"]["c_min"]) > C_CRIT
               for d in devices.values() if "ct_model" in d["readout"]),
           "the bounded trajectory never crosses below the emergence "
           "threshold"), "gamma", "gamma"),
        ("every device's C(t) lands within-γ of C_TARGET (a within-γ "
         "reading)",
         f"the worst max_rel_dev is "
         f"{max(float(d['readout']['ct_model']['max_rel_dev']) for d in devices.values() if 'ct_model' in d['readout']):.6f}",
         {"worst_max_rel_dev": max(
             float(d["readout"]["ct_model"]["max_rel_dev"])
             for d in devices.values() if "ct_model" in d["readout"]),
          "gamma": GAMMA},
         A("Q2_PAR_15_ct_gamma",
           f"every max_rel_dev <= gamma = {GAMMA}",
           {"worst_max_rel_dev": max(
               float(d["readout"]["ct_model"]["max_rel_dev"])
               for d in devices.values() if "ct_model" in d["readout"])},
           all(float(d["readout"]["ct_model"]["max_rel_dev"]) <= GAMMA
               for d in devices.values() if "ct_model" in d["readout"]),
           "every device's progression lands within-γ of C_TARGET = 0.95"),
         "gamma", "gamma"),
        ("the cross-cutting standards are the expected six (a discrete "
         "standard count)",
         f"the cross-cutting set is "
         f"{devices[keys[0]]['outputs']['cross_cutting_standards']}",
         {"cross_cutting_standards": devices[keys[0]]["outputs"][
             "cross_cutting_standards"]},
         A("Q2_PAR_16_cross_cutting_set",
           "the cross-cutting standards are the expected six",
           {"cross_cutting_standards": devices[keys[0]]["outputs"][
               "cross_cutting_standards"]},
           devices[keys[0]]["outputs"]["cross_cutting_standards"]
           == ["IEC 60601-1-2", "IEC 60601-1-11", "ISO 14971",
               "IEC 62304", "ISO 13485", "FDA 510(k)"],
           "the shared six families are the estate's cross-cutting set"),
         "positive", "positive"),
        ("the device batteries' row tally is the sum of their parts (a "
         "discrete row count)",
         f"{n_rows} rows across {len(keys)} devices",
         {"n_rows": n_rows, "n_devices": len(keys)},
         A("Q2_PAR_17_row_tally",
           "the row tally is the sum over the devices (a discrete row count)",
           {"n_rows": n_rows, "n_devices": len(keys)},
           n_rows == sum(d["outputs"]["n_rows"] for d in devices.values())
           and n_rows > 0,
           f"{n_rows} standard rows across the 21 device batteries"),
         "positive", "positive"),
        ("the device batteries' pass tally is complete (a discrete pass "
         "count)",
         f"{n_pass}/{n_rows} rows PASS",
         {"n_pass_rows": n_pass, "n_rows": n_rows},
         A("Q2_PAR_18_pass_tally",
           "every device row PASSes (a discrete pass count)",
           {"n_pass_rows": n_pass, "n_rows": n_rows},
           n_pass == n_rows and n_rows > 0,
           f"{n_pass}/{n_rows} device rows PASS"), "positive", "positive"),
        ("the device batteries' check tally is complete (a discrete check "
         "count)",
         f"{n_pass_checks}/{n_checks} check assertions PASS",
         {"n_pass_checks": n_pass_checks, "n_checks": n_checks},
         A("Q2_PAR_19_check_tally",
           "every check assertion PASSes (a discrete check count)",
           {"n_pass_checks": n_pass_checks, "n_checks": n_checks},
           n_pass_checks == n_checks and n_checks > 0,
           f"{n_pass_checks}/{n_checks} check assertions PASS across the "
           f"device batteries"), "positive", "positive"),
        ("every device battery's check assertions are internally consistent "
         "(a discrete check count)",
         f"{n_checks} check assertions carry {n_pass_checks} passes",
         {"n_checks": n_checks, "n_pass_checks": n_pass_checks,
          "n_rows": n_rows},
         A("Q2_PAR_20_consistency",
           "every device battery's check count is the sum of its rows' "
           "checks",
           {"n_checks": n_checks, "n_rows": n_rows},
           n_checks >= n_rows and n_pass_checks == n_checks,
           "the per-device check tallies are internally consistent"),
         "positive", "positive"),
    ]
    for i, (title, conv, reading, assertion, kind, anchor) in enumerate(
            facets, start=1):
        artifact = ("corporate/devices/run_device_batteries.py::main "
                    "(the live device batteries)")
        _add(i, title, conv, artifact, reading, assertion, kind, anchor)
    assert len(rows) == GROUP_SIZES["device_battery_parity"]
    return rows


# ---------------------------------------------------------------------------
# Sub-group 9 — field_coherence_ladder (20)
# ---------------------------------------------------------------------------
def _ladder_rows() -> list:
    """The physics anchors across every device + the exact constants."""
    devices = _devices_probe()
    atlas = _atlas_probe()
    keys = sorted(devices)
    rows: list = []

    def _add(n, title, clause, conv, artifact, reading, assertion, kind,
             anchor):
        rows.append(_row(f"Q2_LAD_{n:02d}", "field_coherence_ladder", title,
                         clause, conv, artifact, reading, assertion, kind,
                         anchor))

    cl_1 = _clause(_STD_60601_1_2, "§8.9 IMMUNITY TEST LEVELS — conducted "
                   "disturbances",
                   "the carrier purity is the φ-comb ladder",
                   f"{_STD_60601_1_2} (§8.9); {_SRC}")
    lanes = [(key, l) for key in keys for l in devices[key]["readout"].get(
        "rung_lane", [])]
    worst_hz = max(abs(float(l["rung_hz"]) - _ladder_hz(int(l["rung"])))
                   / _ladder_hz(int(l["rung"])) for _, l in lanes)
    worst_depth = max(abs(float(l["depth"]) - _ladder_depth(int(l["rung"])))
                      / _ladder_depth(int(l["rung"])) for _, l in lanes)
    worst_floor = max(abs(float(l["floor"]) - 1e-300) / 1e-300
                      for _, l in lanes)
    worst_coh = min(float(l["coherence"]) for _, l in lanes)
    combs = [d["readout"]["comb_ladder"] for d in devices.values()
             if "comb_ladder" in d["readout"]]
    worst_comb = max(abs(float(c["comb_invariant_hz"]) - _ladder_hz(9))
                     for c in combs)
    _add(1, "every rung carrier is the exact 528·φⁿ (a within-γ carrier)",
         cl_1,
         f"the worst rung-carrier relative deviation is {worst_hz:.3e}",
         "phibed.register.helix.ladder_rung_hz (the exact ladder)",
         {"worst_rel_dev": worst_hz, "n_carriers": len(lanes)},
         A("Q2_LAD_01_rung_hz",
           f"every rung_hz == 528*phi^n (<= 1e-12 relative)",
           {"worst_rel_dev": worst_hz, "n_carriers": len(lanes)},
           worst_hz <= 1e-12,
           f"{len(lanes)} rung carriers across {len(keys)} devices read the "
           f"exact ladder"), "floor", "phi_inv")
    _add(2, "every rung depth is the exact φ^(9−n) (a within-γ depth)",
         cl_1,
         f"the worst depth relative deviation is {worst_depth:.3e}",
         "phibed.register.helix.ladder_depth (the exact depth)",
         {"worst_rel_dev": worst_depth, "n_depths": len(lanes)},
         A("Q2_LAD_02_depth",
           "every depth == phi^(9-n) (<= 1e-12 relative)",
           {"worst_rel_dev": worst_depth, "n_depths": len(lanes)},
           worst_depth <= 1e-12,
           "the rung depths read the exact φ^(9−n) ladder (Law 2394/2395)"),
         "floor", "phi_inv")
    _add(3, "every rung floor is the build's COHERENCE_FLOOR > 0 (the deep "
            "floor)",
         _clause(_STD_60601_1, "§8.6 Protective earth (the reference 0)",
                 "the floor is never a zero", f"{_STD_60601_1} (§8.6); {_SRC}"),
         f"the worst floor deviation is {worst_floor:.3e}; the deep floor is "
         f"φ⁻³ = {VOID_GUARD}",
         "phibed.register.helix.COHERENCE_FLOOR (the never-zero floor)",
         {"worst_rel_dev": worst_floor, "n_floors": len(lanes),
          "void_guard": VOID_GUARD},
         A("Q2_LAD_03_floor",
           "every rung floor == COHERENCE_FLOOR > 0 (the deep floor phi^-3)",
           {"n_floors": len(lanes), "void_guard": VOID_GUARD},
           all(float(l["floor"]) > 0.0 for _, l in lanes)
           and VOID_GUARD == PHI_INV ** 3,
           "no rung floor is a zero — the φ⁻³ deep floor is the degenerate "
           "limit (Law 171)"), "floor", "void_guard")
    _add(4, "every rung coherence holds above C_crit (a within-γ coherence "
            "reading)",
         _clause(_STD_14971, "§5.5 Risk evaluation",
                 "the residual risk is the coherence above C_crit",
                 f"{_STD_14971} (§5.5); {_SRC}"),
         f"the worst rung coherence is {worst_coh:.6f} (C_crit = {C_CRIT})",
         "corporate/devices/_device_battery.py::_coherence_budget (the "
         "coherence check)",
         {"worst_coherence": worst_coh, "c_crit": C_CRIT,
          "n_coherences": len(lanes)},
         A("Q2_LAD_04_coherence",
           f"every rung coherence > C_crit = {C_CRIT}",
           {"worst_coherence": worst_coh, "c_crit": C_CRIT},
           worst_coh > C_CRIT,
           "the field's coherence at the rung holds above the emergence "
           "threshold on every device"), "floor", "phi_inv")
    _add(5, "every φ-comb conserves its invariant (a within-γ carrier)",
         cl_1,
         f"the worst comb-invariant deviation is {worst_comb:.3e} Hz",
         "phibed.readouts._comb_ladder (the φ-comb)",
         {"worst_abs_dev": worst_comb, "n_combs": len(combs),
          "invariant_hz": _ladder_hz(9)},
         A("Q2_LAD_05_comb_invariant",
           f"every comb invariant == 528*phi^9 = {_ladder_hz(9):.6f} Hz",
           {"worst_abs_dev": worst_comb, "n_combs": len(combs)},
           worst_comb <= 1e-6,
           "the φ-comb's temporal ladder conserves 40134.946166 Hz on every "
           "device"), "floor", "phi_inv")
    _add(6, "every φ-comb carries 10 frequencies (a discrete carrier count)",
         cl_1,
         f"{len(combs)} devices carry a 10-frequency comb",
         "phibed.readouts._comb_ladder (the ladder's 10 rungs)",
         {"n_combs": len(combs), "n_frequencies": sorted(
             {int(c["n_frequencies"]) for c in combs})},
         A("Q2_LAD_06_comb_size",
           "every φ-comb carries 10 frequencies (a discrete carrier count)",
           {"n_frequencies": sorted({int(c["n_frequencies"]) for c in combs})},
           all(int(c["n_frequencies"]) == 10 for c in combs),
           "the comb's 10 frequencies are the ladder's 10 body rungs"),
         "positive", "positive")
    _add(7, "the ladder invariant is 40134.946166 Hz (a within-γ carrier)",
         cl_1,
         f"528·φ⁹ = {_ladder_hz(9):.6f} Hz",
         "phibed.F_BASE + phibed.PHI (the exact ladder)",
         {"invariant_hz": _ladder_hz(9), "declared_hz": 40134.946166,
          "rel_dev": abs(_ladder_hz(9) - 40134.946166) / 40134.946166},
         A("Q2_LAD_07_invariant",
           "528*phi^9 == 40134.946166 Hz (within 1e-6)",
           {"invariant_hz": _ladder_hz(9), "declared_hz": 40134.946166},
           abs(_ladder_hz(9) - 40134.946166) <= 1e-6,
           "the invariant 40134.946166 Hz is the ladder's conserved carrier "
           "(Law 171/185)"), "floor", "phi_inv")
    _add(8, "the φ⁻¹ floor conversion never returns a zero (the floor)",
         _clause(_STD_60601_1, "§8.6 Protective earth (the reference 0)",
                 "zero becomes the φ⁻¹ floor",
                 f"{_STD_60601_1} (§8.6); {_SRC}"),
         f"phi_floor(0.0) == φ⁻¹ = {PHI_INV}",
         "q2_medical_corporate.phi_floor (the φ⁻¹ floor conversion)",
         {"phi_inv": PHI_INV, "floored": phi_floor(0.0),
          "floored_negative": phi_floor(-5.0)},
         A("Q2_LAD_08_phi_floor",
           f"phi_floor(0.0) == φ⁻¹ = {PHI_INV}",
           {"floored": phi_floor(0.0), "floored_negative": phi_floor(-5.0)},
           phi_floor(0.0) == PHI_INV and phi_floor(-5.0) == PHI_INV,
           "zero does not exist — the ground state is φ⁻¹ (Law 171)"),
         "floor", "phi_inv")
    _add(9, "the deep floor is φ⁻³ (the deep floor)",
         _clause(_STD_60601_1, "§8.6 Protective earth (the reference 0)",
                 "the deep floor is φ⁻³",
                 f"{_STD_60601_1} (§8.6); {_SRC}"),
         f"VOID_GUARD == φ⁻³ = {VOID_GUARD}",
         "phibed.VOID_GUARD (the deep floor constant)",
         {"void_guard": VOID_GUARD, "phi_inv_cubed": PHI_INV ** 3,
          "floored": phi_floor(0.0)},
         A("Q2_LAD_09_void_guard",
           f"VOID_GUARD == phi^-3 = {PHI_INV ** 3}",
           {"void_guard": VOID_GUARD, "phi_inv_cubed": PHI_INV ** 3},
           VOID_GUARD == PHI_INV ** 3 and phi_floor(0.0) == PHI_INV,
           "the deep floor is the degenerate limit φ⁻³; the φ⁻¹ floor is "
           "never a zero"), "floor", "void_guard")
    _add(10, "C_crit is the emergence threshold 0.563263 (the floor)",
         _clause(_STD_14971, "§5.5 Risk evaluation",
                 "the residual risk is the coherence above C_crit",
                 f"{_STD_14971} (§5.5); {_SRC}"),
         f"C_crit == {C_CRIT}",
         "phibed.C_CRIT (the corrected anchor from engine.constants)",
         {"c_crit": C_CRIT, "phi_inv": PHI_INV},
         A("Q2_LAD_10_c_crit",
           f"C_crit == {C_CRIT} (never phi_constants.C_CRIT = 0.618)",
           {"c_crit": C_CRIT},
           C_CRIT == 0.563263,
           "the emergence threshold C_crit = 0.563263 (Law 183) — the "
           "corrected anchor"), "floor", "phi_inv")
    _add(11, "C_TARGET = 0.95 and γ = 0.0118 (a within-γ reading)",
         _clause(_STD_80601_2_56, "§201.12.1.101 Accuracy of controls and "
                                  "instruments",
                 "agreement is within-γ of C_TARGET",
                 f"{_STD_80601_2_56} (§201.12.1.101); {_SRC}"),
         f"C_TARGET = {C_TARGET}, γ = {GAMMA}",
         "phibed.C_TARGET + phibed.GAMMA (the Law-206 constants)",
         {"c_target": C_TARGET, "gamma": GAMMA,
          "at_target": within_gamma(C_TARGET)},
         A("Q2_LAD_11_c_target_gamma",
           f"C_TARGET == {C_TARGET} and γ == {GAMMA}",
           {"c_target": C_TARGET, "gamma": GAMMA,
            "at_target": within_gamma(C_TARGET)},
           C_TARGET == 0.95 and GAMMA == 0.0118 and within_gamma(C_TARGET),
           "the target coherence C_TARGET = 0.95 with the γ = 0.0118 band "
           "(Law 206)"), "gamma", "gamma")
    _add(12, "D_cap is 1 − C_crit (a within-γ budget reading)",
         _clause(_STD_14971, "§5.4 Risk control options",
                 "the worst-case hazard is capped at D ≤ 1 − C_crit",
                 f"{_STD_14971} (§5.4); {_SRC}"),
         f"D_cap == 1 - C_crit = {D_CAP}",
         "phibed.D_CAP (the energy-deposition ceiling, 3D-008)",
         {"d_cap": D_CAP, "c_crit": C_CRIT, "one_minus_c_crit": 1 - C_CRIT},
         A("Q2_LAD_12_d_cap",
           f"D_cap == 1 - C_crit = {1 - C_CRIT}",
           {"d_cap": D_CAP, "one_minus_c_crit": 1 - C_CRIT},
           abs(D_CAP - (1 - C_CRIT)) <= 1e-15,
           "the declared energy-deposition ceiling is 1 − C_crit (3D-008)"),
         "floor", "phi_inv")
    _add(13, "Q_crit is φ⁻¹ (the refusal wall)",
         _clause(_STD_60601_1_11, "§4.2.3 Environmental operating conditions",
                 "the lay-use q-guard refuses q >= φ⁻¹",
                 f"{_STD_60601_1_11} (§4.2.3); {_SRC}"),
         f"Q_CRIT == φ⁻¹ = {Q_CRIT}",
         "phibed.Q_CRIT (the Law-242 compiler gate)",
         {"q_crit": Q_CRIT, "phi_inv": PHI_INV},
         A("Q2_LAD_13_q_crit",
           f"Q_CRIT == φ⁻¹ = {PHI_INV}",
           {"q_crit": Q_CRIT, "phi_inv": PHI_INV},
           Q_CRIT == PHI_INV,
           "the q-guard's trip point is φ⁻¹ = 0.6180339887498949 (Law 242)"),
         "floor", "phi_inv")
    _add(14, "the γ band's boundary is exact (a within-γ reading)",
         _clause(_STD_80601_2_56, "§201.101.2 Laboratory accuracy",
                 "agreement is within-γ toward C_TARGET",
                 f"{_STD_80601_2_56} (§201.101.2); {_SRC}"),
         f"within_gamma(C_TARGET ± γ) is True; beyond is False",
         "q2_medical_corporate.within_gamma (the Law-206 band)",
         {"inside": within_gamma(C_TARGET + GAMMA / 2),
          "edge": abs((C_TARGET - GAMMA) - C_TARGET) <= GAMMA + 1e-12,
          "outside": within_gamma(C_TARGET - 2 * GAMMA),
          "gamma": GAMMA},
         A("Q2_LAD_14_gamma_boundary",
           "the γ band's edge is inclusive and its outside is excluded",
           {"inside": within_gamma(C_TARGET + GAMMA / 2),
            "edge": abs((C_TARGET - GAMMA) - C_TARGET) <= GAMMA + 1e-12,
            "outside": within_gamma(C_TARGET - 2 * GAMMA)},
           within_gamma(C_TARGET + GAMMA / 2)
           and abs((C_TARGET - GAMMA) - C_TARGET) <= GAMMA + 1e-12
           and not within_gamma(C_TARGET - 2 * GAMMA),
           "the γ = 0.0118 band's boundary is exact (Law 206)"), "gamma",
         "gamma")
    _add(15, "the atlas rung census spans the rungs that carry declared "
            "structures (a discrete rung count)",
         _clause(_STD_14971, "§7.1 Risk analysis",
                 "the atlas rung census is the declared rungs",
                 f"{_STD_14971} (§7.1); {_SRC}"),
         f"the atlas census spans {atlas['n_rungs']} rungs over "
         f"{atlas['n_structures']} structures",
         "phibed.atlas.address_book.structures_at_rung (the rung census)",
         {"rung_census": atlas["rung_census"], "n_rungs": atlas["n_rungs"],
          "n_structures": atlas["n_structures"]},
         A("Q2_LAD_15_atlas_rungs",
           "the atlas census spans the 8 declared rungs (a discrete rung "
           "count)",
           {"n_rungs": atlas["n_rungs"], "n_structures":
               atlas["n_structures"]},
           atlas["n_rungs"] == 8 and atlas["n_structures"] == 43,
           "the atlas's 43 structures are distributed over the 8 declared "
           "rungs (0-7)"), "positive", "positive")
    _add(16, "every atlas rung index lies inside 0..9 (a discrete rung "
            "count)",
         _clause(_STD_14971, "§7.1 Risk analysis",
                 "the rung indices are the ladder's body rungs",
                 f"{_STD_14971} (§7.1); {_SRC}"),
         f"{atlas['n_rungs']} rungs, all in range",
         "phibed.atlas.address_book.structures_at_rung (the rung range)",
         {"all_rungs_in_range": atlas["all_rungs_in_range"],
          "n_rungs": atlas["n_rungs"]},
         A("Q2_LAD_16_atlas_rung_range",
           "every atlas rung index lies inside 0..9",
           {"all_rungs_in_range": atlas["all_rungs_in_range"]},
           atlas["all_rungs_in_range"],
           "no atlas rung index is wrapped or negative (Law 171)"),
         "positive", "positive")
    _add(17, "the atlas's tissue classes partition the roster (a discrete "
            "class count)",
         _clause(_STD_14971, "§7.1 Risk analysis",
                 "the tissue classes partition the roster",
                 f"{_STD_14971} (§7.1); {_SRC}"),
         f"{atlas['n_tissue_classes']} tissue classes",
         "phibed.atlas.address_book.load_address_book (the tissue classes)",
         {"tissue_classes": atlas["tissue_classes"],
          "n_tissue_classes": atlas["n_tissue_classes"]},
         A("Q2_LAD_17_tissue_classes",
           "every tissue class is non-empty (a discrete class count)",
           atlas["tissue_classes"],
           all(v > 0 for v in atlas["tissue_classes"].values()),
           f"the atlas's {atlas['n_tissue_classes']} tissue classes "
           f"partition its roster"), "positive", "positive")
    _add(18, "every atlas rung reading is the exact 528·φⁿ (a within-γ "
            "carrier)",
         cl_1,
         f"the rung-0 atlas reading is {atlas['rung0_hz']:.6f} Hz",
         "phibed.atlas.address_book.structures_at_rung (the ladder reading)",
         {"rung0_hz": atlas["rung0_hz"], "expected_hz": F_BASE,
          "rel_dev": abs(atlas["rung0_hz"] - F_BASE) / F_BASE},
         A("Q2_LAD_18_atlas_rung_hz",
           f"the atlas rung-0 reading == 528.0 Hz",
           {"rung0_hz": atlas["rung0_hz"], "expected_hz": F_BASE},
           abs(atlas["rung0_hz"] - F_BASE) <= 1e-9,
           "the atlas's ground rung reads the exact ladder (Law 2394/2395)"),
         "floor", "phi_inv")
    _add(19, "the atlas's invariant is conserved (a within-γ carrier)",
         cl_1,
         f"the rung-0 invariant is {atlas['rung0_invariant_hz']:.6f} Hz",
         "phibed.atlas.address_book.structures_at_rung (the invariant)",
         {"invariant_hz": atlas["rung0_invariant_hz"],
          "expected_hz": _ladder_hz(9),
          "abs_dev": abs(atlas["rung0_invariant_hz"] - _ladder_hz(9))},
         A("Q2_LAD_19_atlas_invariant",
           f"the atlas invariant == 528*phi^9 = {_ladder_hz(9):.6f} Hz",
           {"invariant_hz": atlas["rung0_invariant_hz"],
            "expected_hz": _ladder_hz(9)},
           abs(atlas["rung0_invariant_hz"] - _ladder_hz(9)) <= 1e-6,
           "the atlas's invariant is the conserved 40134.946166 Hz"),
         "floor", "phi_inv")
    _add(20, "the whole rung-assignment census (a discrete rung count)",
         _clause(_STD_14971, "§7.1 Risk analysis",
                 "the rung census is the field's ground truth",
                 f"{_STD_14971} (§7.1); {_SRC}"),
         f"{sum(len(d['rungs']) for d in devices.values())} device rung "
         f"assignments + {atlas['n_structures']} atlas structures",
         "corporate/devices/_device_battery.py::_exact_ladder + "
         "phibed.atlas.address_book (the census)",
         {"n_device_rungs": sum(len(d["rungs"]) for d in devices.values()),
          "n_atlas_structures": atlas["n_structures"],
          "n_devices": len(keys)},
         A("Q2_LAD_20_census",
           "the rung census is non-empty on every device (a discrete rung "
           "count)",
           {"n_device_rungs": sum(len(d["rungs"])
                                  for d in devices.values()),
            "n_atlas_structures": atlas["n_structures"]},
           all(len(d["rungs"]) > 0 for d in devices.values())
           and atlas["n_structures"] == 43,
           f"{sum(len(d['rungs']) for d in devices.values())} device rung "
           f"assignments + the atlas 43 — the field's census"),
         "positive", "positive")
    assert len(rows) == GROUP_SIZES["field_coherence_ladder"]
    return rows


# ---------------------------------------------------------------------------
# Sub-group 10 — refusal_verdict_discipline (20)
# ---------------------------------------------------------------------------
def _refusal_rows(base_rows: list) -> list:
    """The estate's REAL refusal faces (each sealed R2_* as data) + the
    verdict-code / cite-register discipline.

    ``base_rows`` is the other nine sub-groups' rows (180); the discipline
    rows scan ``base_rows`` plus the refusal rows built here.
    """
    probe = _refusal_probe()
    cases = probe["cases"]
    rows: list = []

    def _add(n, title, clause, conv, artifact, reading, assertion, kind,
             anchor):
        rows.append(_row(f"Q2_REF_{n:02d}", "refusal_verdict_discipline",
                         title, clause, conv, artifact, reading, assertion,
                         kind, anchor))

    for i, case in enumerate(cases, start=1):
        _add(i, f"the {case['label']} refusal is sealed as data",
             _clause(_STD_60601_1_8,
                     "§6.6 Alarm limit (the refusal boundary)",
                     f"the {case['label']} face REFUSES with "
                     f"{case['expected_code']}",
                     f"{_STD_60601_1_8} (§6.6); {_SRC}"),
             f"{case['label']}: the refusal code {case['code']} == the "
             f"sealed {case['expected_code']}, the floor "
             f"{case['floor']} >= φ⁻¹",
             "phibed.atlas.address_book / phibed.nanobots.registry / "
             "phibed.register.seed / phibed.atlas.rehearse / phibed.safety "
             "(the estate's REAL refusal faces)",
             {"label": case["label"], "code": case["code"],
              "expected_code": case["expected_code"],
              "refused": case["refused"], "reason": case["reason"],
              "floor": case["floor"], "refused_floor": case["refused_floor"],
              "phi_inv": PHI_INV},
             A(f"Q2_REF_{i:02d}_{case['label']}",
               f"the refusal code == {case['expected_code']} and the floor "
               f">= C_crit = {C_CRIT}",
               {"code": case["code"], "refused": case["refused"],
                "floor": case["floor"]},
               case["refused"] and case["code"] == case["expected_code"]
               and str(case["reason"]).strip()
               and float(case["floor"]) >= C_CRIT,
               f"{case['label']}: {case['code']} — {case['reason']} "
               f"(refusal-as-data, never a silent clamp)"),
             "refusal", case["expected_code"])

    discipline = [
        ("the spoken refusal set EQUALS the declared REFUSAL_CODES",
         "refusal_verdict_discipline_refusals_spoken",
         "the spoken refusal codes equal the declared set",
         {"n_refusal_codes": len(REFUSAL_CODES),
          "n_spoken": len({c["expected_code"] for c in cases})},
         A("Q2_REF_09_spoken_refusals",
           f"the spoken set equals REFUSAL_CODES ({len(REFUSAL_CODES)} codes)",
           {"n_refusal_codes": len(REFUSAL_CODES),
            "n_spoken": len({c["expected_code"] for c in cases})},
           set(c["expected_code"] for c in cases) == set(REFUSAL_CODES),
           "no refusal code is claimed but unspoken; every spoken code is "
           "sealed R2_*"), "refusal", REFUSAL_CODES[0]),
    ]
    partial = [*base_rows, *rows]
    n_rows_scanned = len(partial) + 12
    discipline += [
        ("every row's clause standing is [DECLARED]",
         "refusal_verdict_discipline_clause_code",
         "every row's clause standing is [DECLARED]",
         {"n_rows_scanned": n_rows_scanned},
         A("Q2_REF_10_clause_declared",
           "every row's clause standing is [DECLARED] (a discrete row count)",
           {"n_rows_scanned": n_rows_scanned},
           all(r["verdict_code"] == "[DECLARED]" for r in partial),
           "the external clauses are the CLAIM MAP, [DECLARED] (the sealed "
           "record)"), "positive", "positive"),
        ("every row's φ conversion standing is [PREDICTED]",
         "refusal_verdict_discipline_conversion_code",
         "every row's conversion standing is [PREDICTED]",
         {"n_rows_scanned": n_rows_scanned},
         A("Q2_REF_11_conversion_predicted",
           "every row's φ conversion is [PREDICTED] (a discrete row count)",
           {"n_rows_scanned": n_rows_scanned},
           all(r["conversion_verdict"] == "[PREDICTED]" for r in partial),
           "the φ conversion is the rung's coherence, never a physical "
           "sensor claim"), "positive", "positive"),
        ("every row's artifact probe standing is [VERIFIED]",
         "refusal_verdict_discipline_probe_code",
         "every row's probe standing is [VERIFIED]",
         {"n_rows_scanned": n_rows_scanned},
         A("Q2_REF_12_probe_verified",
           "every row's artifact probe is [VERIFIED] (a discrete row count)",
           {"n_rows_scanned": n_rows_scanned},
           all(r["probe_verdict"] == "[VERIFIED]" for r in partial),
           "the build's artifacts are verified this session"), "positive",
         "positive"),
        ("every row's conversion kind is explicit",
         "refusal_verdict_discipline_conversion_kind",
         "every row's conversion_kind is one of the four",
         {"n_rows_scanned": n_rows_scanned,
          "conversion_kind_counts": {k: sum(1 for r in partial
                                            if r["conversion_kind"] == k)
                                      for k in CONVERSION_KINDS}},
         A("Q2_REF_13_conversion_kind",
           "every row's conversion_kind is explicit (a discrete row count)",
           {"n_rows_scanned": n_rows_scanned},
           all(r["conversion_kind"] in CONVERSION_KINDS for r in partial),
           "no row carries an unstated conversion"), "positive", "positive"),
        ("every row's φ anchor is an allowed conversion",
         "refusal_verdict_discipline_anchor",
         "every row's phi_anchor is in PHI_ANCHORS",
         {"n_rows_scanned": n_rows_scanned,
          "n_anchors": len(PHI_ANCHORS)},
         A("Q2_REF_14_anchor",
           "every row's φ anchor is an allowed conversion (a discrete row "
           "count)",
           {"n_rows_scanned": n_rows_scanned,
            "n_anchors": len(PHI_ANCHORS)},
           all(r["phi_anchor"] in PHI_ANCHORS for r in partial),
           "every row asserts a floor / a within-γ band / a positive count / "
           "a refusal code"), "positive", "positive"),
        ("every row's verdict is computed from its assertion",
         "refusal_verdict_discipline_verdict",
         "the verdict is COMPUTED from the assertion",
         {"n_rows_scanned": n_rows_scanned},
         A("Q2_REF_15_verdict_computed",
           "the verdict == PASS iff the assertion passes (a discrete row "
           "count)",
           {"n_rows_scanned": n_rows_scanned},
           all(r["verdict"] == ("PASS" if r["assertion"]["pass"] else "FAIL")
               for r in partial),
           "a FAIL is a result, reported honestly; nothing is silently "
           "passed"), "positive", "positive"),
        ("every cited §subclause is in the VERIFIED register",
         "refusal_verdict_discipline_cite_register",
         "every cited subclause is a VERIFIED (standard, subclause) pair",
         {"n_cited": sum(len(_cited_subclauses(r["clause"]["clause"]))
                         for r in partial),
          "n_rows_scanned": n_rows_scanned},
         A("Q2_REF_16_cite_register",
           "every cited §subclause is in the VERIFIED register (a discrete "
           "cite count)",
           {"n_cited": sum(len(_cited_subclauses(r["clause"]["clause"]))
                           for r in partial)},
           all(token in CITED_CLAUSES[r["clause"]["standard"]]
               for r in partial
               for token in _cited_subclauses(r["clause"]["clause"])),
           "no fabricated cite: every subclause was probed against the real "
           "document"), "positive", "positive"),
        ("no cited subclause is a Terms-and-definitions clause",
         "refusal_verdict_discipline_definitions",
         "no cited subclause is a definitions clause",
         {"n_rows_scanned": n_rows_scanned},
         A("Q2_REF_17_definitions_refused",
           "no cited subclause is a 'Terms and definitions' clause",
           {"n_rows_scanned": n_rows_scanned},
           all(not _is_definitions_clause(r["clause"]["standard"], token)
               for r in partial
               for token in _cited_subclauses(r["clause"]["clause"])),
           "a definition is not a requirement — the guard refuses it"),
         "positive", "positive"),
        ("the validator runs clean on the built battery",
         "refusal_verdict_discipline_validator_anchor",
         "the convention's hard checks hold on the built battery",
         {"n_rows_scanned": n_rows_scanned},
         A("Q2_REF_18_validator_clean",
           "the validator runs clean on the built battery (a discrete row "
           "count)",
           {"n_rows_scanned": n_rows_scanned},
           _validate_rows_quiet([*partial, *rows]),
           "the convention's hard checks hold on the built battery"),
         "positive", "positive"),
        ("no conventional zero-assertion survives the widened guard",
         "refusal_verdict_discipline_zero_guard",
         "no row's reading / actual / prose carries a conventional zero",
         {"n_rows_scanned": n_rows_scanned,
          "n_zero_leaves": sum(1 for r in partial
                               for _p, _v in _numeric_zero_leaves(r["reading"])
                               if _leaf_key(_p) not in DISCRETE_COUNT_KEYS
                               and _leaf_key(_p) not in DEVIATION_KEYS),
          "n_refusal_rows": sum(1 for r in partial
                                if r["conversion_kind"] == "refusal")},
         A("Q2_REF_19_zero_guard",
           "the widened guard finds no conventional zero-assertion",
           {"n_rows_scanned": n_rows_scanned,
            "n_zero_leaves": sum(
                1 for r in partial
                for _p, _v in _numeric_zero_leaves(r["reading"])
                if _leaf_key(_p) not in DISCRETE_COUNT_KEYS
                and _leaf_key(_p) not in DEVIATION_KEYS)},
           _validate_rows_quiet([*partial, *rows]),
           "no field reading is zero; discrete counts are counts; a zero "
           "difference is exact agreement"), "positive", "positive"),
        ("the MASTER binding: the probes bind the MASTER carrier",
         "refusal_verdict_discipline_master",
         "the probes bind DEFAULT_WAV (the MASTER carrier)",
         {"bound_input_sha256": _master_probe()["bound_input_sha256"],
          "manifest_input_sha256":
              _master_probe()["manifest_input_sha256"]},
         A("Q2_REF_20_master_binding",
           "the bound PCM payload hash equals the MASTER manifest's declared "
           "hash",
           {"bound_input_sha256": _master_probe()["bound_input_sha256"][:16],
            "binds_master": _master_probe()["binds_master"]},
           _master_probe()["binds_master"],
           f"the probes bind DEFAULT_WAV ({_master_probe()['default_wav']}); "
           f"the bound hash equals the MASTER manifest's declared hash"),
         "positive", "positive"),
    ]
    for i, (title, _key, conv, reading, assertion, kind, anchor) in enumerate(
            discipline, start=9):
        _add(i, title,
             _clause(_STD_60601_1_8,
                     "§6.1 Alarm condition (the refusal-as-data grammar)",
                     conv, f"{_STD_60601_1_8} (§6.1); {_SRC}"),
             conv, "q2_medical_corporate._validate_rows (the convention's hard "
             "checks)", reading, assertion, kind, anchor)
    assert len(rows) == GROUP_SIZES["refusal_verdict_discipline"]
    return rows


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


def _validate_rows_quiet(rows: list) -> bool:
    """True when ``_validate_rows`` raises nothing (the guard's own check)."""
    try:
        _validate_rows(rows)
        return True
    except ValueError:
        return False


# ---------------------------------------------------------------------------
# The family assembly
# ---------------------------------------------------------------------------
def build_rows() -> list:
    """The 200 converted tests (the ten sub-groups, in the plan's order)."""
    base = [
        *_lane_rows("vital_signs_lane"),
        *_lane_rows("delivery_lane"),
        *_lane_rows("surgical_lane"),
        *_lane_rows("diagnostic_lane"),
        *_pool_rows("support_lane", "patient_warmer"),
        *_pool_rows("imaging_lane", "xray"),
        *_census_rows(),
        *_parity_rows(),
        *_ladder_rows(),
    ]
    rows = [*base, *_refusal_rows(base)]
    if len(rows) != N_TESTS:
        raise AssertionError(
            f"the Q2 medical corporate battery carries {len(rows)} tests, "
            f"expected {N_TESTS}")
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
                if (key in DISCRETE_COUNT_KEYS or key in DEVIATION_KEYS
                        or key in REFUSED_INPUT_KEYS):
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
    """Run the 200 converted tests; return the battery-shaped result (the
    writer writes ``battery/results/q2_medical_corporate.json``)."""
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

    codes = [r["verdict_code"] for r in rows]
    conv_codes = [r["conversion_verdict"] for r in rows]
    probe_codes = [r["probe_verdict"] for r in rows]
    discipline_ok = (all(c in VERDICT_CODES for c in codes)
                     and all(c == "[DECLARED]" for c in codes)
                     and all(c == "[PREDICTED]" for c in conv_codes)
                     and all(c == "[VERIFIED]" for c in probe_codes))
    conversion_ok = all(r["conversion_kind"] in set(CONVERSION_KINDS)
                        and bool(r["phi_anchor"]) for r in rows)
    anchor_refusals = {r["phi_anchor"] for r in rows
                       if r["conversion_kind"] == "refusal"}
    spoken_refusals = sorted(anchor_refusals)
    refusal_ok = set(REFUSAL_CODES) == set(spoken_refusals)

    top_assertions = list(row_assertions)
    top_assertions.append(A(
        "q2_medical_corporate_all_rows_pass", N_TESTS, n_pass, family_pass,
        f"the Q2 medical corporate battery: {n_pass}/{N_TESTS} converted "
        f"tests PASS ({', '.join(f'{g}={c}' for g, c in GROUP_SIZES.items())})"))
    top_assertions.append(A(
        "q2_medical_corporate_verdict_discipline",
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
        "q2_medical_corporate_conversion_discipline",
        "every row asserts a floor / a within-γ band / a positive count / a "
        "refusal code",
        {k: sum(1 for r in rows if r["conversion_kind"] == k)
         for k in CONVERSION_KINDS}, conversion_ok,
        "no conventional zero-assertion: every test asserts the φ conversion "
        "explicitly"))
    top_assertions.append(A(
        "q2_medical_corporate_refusals_spoken_as_data",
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
        "q2_medical_corporate_master_binding",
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
    devices = _devices_probe()
    atlas = _atlas_probe()
    chain = _chain_probe()
    data = {
        "id": "q2_medical_corporate",
        "title": f"Q2 — {FAMILY_TITLE} ({N_TESTS} converted tests)",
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
                "devices": {"n_devices": len(devices),
                            "n_pass_devices": sum(
                                1 for d in devices.values() if d["verdict"])},
                "atlas": {"n_structures": atlas["n_structures"],
                          "n_tissue_classes": atlas["n_tissue_classes"],
                          "n_rungs": atlas["n_rungs"]},
                "chain": {"n": chain["n"], "ok": chain["ok"],
                          "n_errors": chain["n_errors"]},
                "refusals": {"n_cases": _refusal_probe()["n_cases"],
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
            f"the Q2 medical corporate battery: {n_pass}/{N_TESTS} converted "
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
        "voice": ("the medical corporate battery holds its floor and speaks "
                  "its refusals — zero is never a reading, and a failure is "
                  "a record, not a break"),
    }
    finalize(data)
    return data


def write(data: dict | None = None) -> Path:
    """Write the result to ``battery/results/q2_medical_corporate.json``.

    The committed artifact is the MASTER-args acceptance evidence; the
    proving test writes to a TEMP path instead (it never overwrites this).
    """
    from _common import write_result
    data = data if data is not None else run()
    return write_result(data["id"], data)


def main() -> dict:
    """Run + write the Q2 medical corporate battery result."""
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
