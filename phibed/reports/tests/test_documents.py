# -*- coding: utf-8 -*-
"""The D2 / D4 / D5 / D6 / D7 / D10 documents' battery.

The contract: every document is built from the result dict that already exists
(the diagnosis suite, the cure suite, the family runs, the nanobot telemetry,
the quorum), carries the flat envelope, and renders its named sections. A
document never invents a number.

FALSIFIED IF: a section is absent, a number in the document differs from the
source dict, or the floor reads zero.
"""
from __future__ import annotations

from phibed import C_CRIT, PHI_INV
from phibed.reports import new_doc, render_markdown


# ---------------------------------------------------------------------------
# D2 - the diagnosis report
# ---------------------------------------------------------------------------
def _suite():
    return {
        "register": {"n_codes": 74879, "version": "FY 2027"},
        "n_structures": 32, "n_matched": 26, "n_unmatched": 6, "n_codes": 130,
        "structures": [
            {"name": "heart", "concept_id": "FMA7088", "primary_rung": 5,
             "tissue_class": "rhythmic", "n_match": 2,
             "match": [{"code": "I00", "title": "rheumatic fever"}]},
            {"name": "spleen", "concept_id": "FMA7196", "primary_rung": 6,
             "tissue_class": "immune", "n_match": 0, "match": []},
        ],
        "readouts": [
            {"code": "I00", "chapter": 9, "system": "circulatory", "rung": 5,
             "rung_coherence": 0.81, "clinvar_coherence": 0.80,
             "coherence": 0.805, "heal_delta": 0.145, "baseline": 0.81},
        ],
        "unmatched": ["spleen"],
        "matcher_law": "Law 190 (recognition = coherence matching)",
        "readout_law": "Law 3D-007 (the two-field composite)",
        "floor": PHI_INV,
    }


def test_d2_carries_the_six_sections():
    from phibed.reports.diagnosis import build_diagnosis_document
    doc = build_diagnosis_document(_suite(), person_id="P1", seq=4)
    md = render_markdown(doc)
    assert doc["kind"] == "D2" and doc["schema"] == "phibed/diagnosis-report-v2"
    for sec in ("1. THE READING", "2. THE ATLAS COMPARISON", "3. THE FINDINGS",
                "4. THE DIAGNOSIS LINE", "5. THE PLAN"):
        assert sec in md, sec
    assert "heart" in md and "I00" in md and "spleen" in md
    assert doc["seq"] == 4 and doc["floor"] == PHI_INV


def test_d2_carries_the_source_numbers_unchanged():
    from phibed.reports.diagnosis import build_diagnosis_document
    doc = build_diagnosis_document(_suite())
    b = doc["body"]
    assert b["n_structures"] == 32 and b["n_matched"] == 26
    assert b["readouts"][0]["coherence"] == 0.805
    assert b["readouts"][0]["heal_delta"] == 0.145
    assert b["register"]["n_codes"] == 74879


# ---------------------------------------------------------------------------
# D7 - the cure summary
# ---------------------------------------------------------------------------
def _cure():
    return {
        "n_families": 10, "n_modules": 38, "n_modules_ok": 38,
        "n_programs": 92, "n_valid": 92, "n_quorum_ok": 76,
        "n_quorum_refused": 16, "all_modules_ok": True,
        "families": {
            "cleanse": {"n_modules": 5, "n_modules_ok": 5, "n_programs": 18,
                        "n_quorum_ok": 16, "n_quorum_refused": 2,
                        "modules": {"lung": {"heal": {
                            "c0": 0.6103244018554906, "c_restored": 0.95,
                            "heal_delta": 0.3396755981445094}}}},
        },
        "falsified_if": ("a module's controlled living study shows ZERO delta "
                         "vs no-protocol; a digit reads zero"),
        "floor": PHI_INV,
    }


def test_d7_summarises_the_cure():
    from phibed.reports.cure import build_cure_document
    doc = build_cure_document(_cure())
    md = render_markdown(doc)
    assert doc["kind"] == "D7"
    assert "cleanse" in md and "FALSIFIED-IF" in md
    assert "92" in md and "76" in md and "16" in md


def test_d7_carries_the_module_heal_unchanged():
    from phibed.reports.cure import build_cure_document
    doc = build_cure_document(_cure())
    h = doc["body"]["families"]["cleanse"]["modules"]["lung"]["heal"]
    assert h["heal_delta"] == 0.3396755981445094


# ---------------------------------------------------------------------------
# D4 - the treatment step report
# ---------------------------------------------------------------------------
def _entry():
    return {
        "module": "lung", "title": "the lung cleanse", "refused": False,
        "refusal_code": None, "all_checks_ok": True,
        "heal": {"c0": 0.6103244018554906, "c_restored": 0.95,
                 "heal_delta": 0.3396755981445094, "healed_digit": 9,
                 "above_c_crit": True, "n_cycles": 3600, "floor": PHI_INV},
        "dose_ledger": {"omega_C": 9.041371120941454, "omega_C_closed_form": 9.04,
                        "dose_ok": True, "ledger_balanced": True},
        "carry": {"c_carried": 0.95, "interval": 610},
        "programs": [{
            "program_id": "p1", "rung": 1, "technique": "tag_ferry",
            "valid": True, "quorum_ok": True, "quorum_refusal_code": None,
            "quorum_receipt": {"seq": 12, "hash": "ab" * 32},
            "quorum": {"n_voters": 6, "n_aye": 6, "n_nay": 0,
                       "agreement_coherence": 0.91, "quorum_threshold": C_CRIT,
                       "target_represented": True, "enough_ayes": True,
                       "majority": True, "phi_locked": True},
        }],
        "document_sha256": "cd" * 32,
        "falsified_if": "a digit reads zero",
    }


def test_d4_carries_the_ten_sections():
    from phibed.reports.step import build_step_document
    doc = build_step_document(_entry(), program=_entry()["programs"][0],
                              structure="right lung", seq=1)
    md = render_markdown(doc)
    assert doc["kind"] == "D4" and doc["schema"] == "phibed/step-report-v2"
    for sec in ("1. THE ADDRESS", "2. THE TECHNIQUE", "3. THE BEFORE",
                "4. THE ACTION", "5. THE AFTER", "6. THE QUORUM",
                "7. THE VERIFICATION", "8. THE DOSE", "9. THE HOLD",
                "10. THE SEAL"):
        assert sec in md, sec
    assert doc["body"]["after"]["heal_delta"] == 0.3396755981445094


def test_d4_without_a_program_still_carries_the_address():
    from phibed.reports.step import build_step_document
    doc = build_step_document(_entry(), structure="lung")
    md = render_markdown(doc)
    assert "lung" in md and "tag_ferry" not in md


# ---------------------------------------------------------------------------
# D6 - the quorum minute
# ---------------------------------------------------------------------------
def test_d6_records_the_vote():
    from phibed.reports.quorum import build_quorum_document
    q = {"n_voters": 6, "n_aye": 6, "n_nay": 0, "agreement_coherence": 0.91,
         "quorum_threshold": C_CRIT, "phi_locked": True, "quorum_ok": True,
         "target_represented": True, "enough_ayes": True, "majority": True,
         "votes": [{"squad_id": "SQ-001", "rung": 1, "aye": True,
                    "match_strength": 0.9, "projection": 0.9, "on_ladder": True}]}
    doc = build_quorum_document(q, program_id="p1")
    md = render_markdown(doc)
    assert doc["kind"] == "D6"
    assert "SQ-001" in md and "phi-locked" in md and "0.91" in md


# ---------------------------------------------------------------------------
# D5 - the nanobot telemetry report
# ---------------------------------------------------------------------------
def test_d5_renders_both_lanes_and_the_verdict_codes():
    from phibed.reports.telemetry import build_telemetry_document
    tel = {
        "person_id": "P1", "kappa": 0.0, "n_rows": 3, "n_measured": 2,
        "n_no_change": 1, "floor": PHI_INV,
        "lanes": {"physical": {"wifi": {"verdict": "[MEASURED]",
                                       "n_packets": 54, "grade": "ok"},
                            "mic_before": {"verdict": "[ABSENT]"},
                            "mic_after": {"verdict": "[ABSENT]"}},
                  "field": {"n_targeted": 1, "sum_delta": 0.34}},
        "deltas": [{"key": "motion.detected", "before": False, "after": True,
                    "delta": 1.0, "verdict": "[MEASURED]", "unit": "bool"},
                   {"key": "field.rung1.coherence", "before": 0.61,
                    "after": 0.95, "delta": 0.34, "verdict": "[FIELD]",
                    "unit": "coherence"}],
        "diagnostics": [{"code": "I00", "chapter": 9, "title": "rheumatic fever",
                         "rung": 5, "coherence": 0.81}],
        "machine_readable": {"format": "phibed-squad-telemetry-v1",
                             "sha256": "ab" * 32},
    }
    doc = build_telemetry_document(tel, seq=9)
    md = render_markdown(doc)
    assert doc["kind"] == "D5"
    assert "[MEASURED]" in md and "[FIELD]" in md and "[ABSENT]" in md
    assert "motion.detected" in md and "field.rung1.coherence" in md
    assert doc["body"]["machine_readable"]["sha256"] == "ab" * 32


# ---------------------------------------------------------------------------
# D10 - the refusal record
# ---------------------------------------------------------------------------
def test_d10_carries_the_refusal_and_its_seal():
    from phibed.reports.refusal import build_refusal_record
    receipt = {
        "seq": 21, "hash": "cd" * 32,
        "input": {"kind": "wave", "sha256": "ef" * 32},
        "report": {"schema": "phibed/refusal-v1",
                   "refusal": {"code": "R2_QUORUM_NO_TARGET_REFUSED",
                               "reason": "the roster carries no target"},
                   "model": {"physics": "classical"}},
    }
    doc = build_refusal_record(receipt, seq=21)
    md = render_markdown(doc)
    assert doc["kind"] == "D10" and doc["verdict"] == "[REFUSED]"
    assert "R2_QUORUM_NO_TARGET_REFUSED" in md and "the roster carries no target" in md
    assert doc["body"]["seal"]["input_sha256"] == "ef" * 32


# ---------------------------------------------------------------------------
# D1 - the scan report
# ---------------------------------------------------------------------------
def test_d1_carries_the_reading_and_its_source():
    from phibed.reports.scan import build_scan_document
    reading = {
        "source": "the model person's DBW (the seed readout)",
        "live": False, "n_packets": None,
        "rungs": [{"rung": 0, "rung_hz": 528.0, "depth": 0.0196,
                   "digit": 9, "coherence": 0.95, "floor": PHI_INV}],
        "law": "Law 2394/2395 (the ladder) + Law 171 (the floor)",
    }
    doc = build_scan_document(reading, person_id="P1")
    md = render_markdown(doc)
    assert doc["kind"] == "D1"
    assert "528.000000" in md and "the model person" in md


# ---------------------------------------------------------------------------
# D3 - the treatment plan
# ---------------------------------------------------------------------------
def test_d3_names_each_finding_and_its_family():
    from phibed.reports.plan import build_plan_document
    suite = _suite()
    doc = build_plan_document(suite, person_id="P1")
    md = render_markdown(doc)
    assert doc["kind"] == "D3"
    assert "I00" in md and "heart" in md
    assert doc["body"]["n_findings"] == 1


# ---------------------------------------------------------------------------
# D9 - the session record
# ---------------------------------------------------------------------------
def test_d9_carries_the_drive_and_the_dose_ledger():
    from phibed.reports.session import build_session_document
    state = {"gates": {"LOCK": True, "BOX": True},
             "drive_table": [{"chapter": 1, "lane": "A"}],
             "dose_ledger": {"granted": 776, "served": 776, "owed": 0},
             "omega_C_cross_check": {"ok": True},
             "quarantined": False, "clock": "session-logical"}
    doc = build_session_document(state, session_id="S1")
    md = render_markdown(doc)
    assert doc["kind"] == "D9" and doc["session_id"] == "S1"
    assert "LOCK" in md and "granted" in md


# ---------------------------------------------------------------------------
# D8 - the progress note
# ---------------------------------------------------------------------------
def test_d8_reads_back_the_chain(tmp_path):
    import json
    from phibed.reports.progress import build_progress_note
    chain = tmp_path / "chain.jsonl"
    rows = [{"seq": 1, "t_iso": "2026-11-20T00:00:00+00:00",
             "hash": "aa" * 32, "model": {"physics": "classical"},
             "report": {"kind": "diagnosis-suite", "schema": "phibed/diagnosis-suite-v1"}},
            {"seq": 2, "t_iso": "2026-11-20T01:00:00+00:00",
             "hash": "bb" * 32, "model": {"physics": "classical"},
             "report": {"kind": "cure-suite", "schema": "phibed/cure-suite-v1"}}]
    chain.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    doc = build_progress_note(chain)
    md = render_markdown(doc)
    assert doc["kind"] == "D8" and doc["body"]["n_records"] == 2
    assert "diagnosis-suite" in md and "cure-suite" in md
