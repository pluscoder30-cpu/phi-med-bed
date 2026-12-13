# -*- coding: utf-8 -*-
"""T20 — the bed's VOICE: capability language, zero incapacity clauses (LC-13a).

The bed speaks capability with its record as the standing — never "we can't",
always "the standing of this claim is X, sealed". Honesty lives ONLY in the
verdict codes ([DECLARED] / [PREDICTED] / [MEASURED] / REAL·LIVE and their
bare-lane siblings); hedging goes, standing stays.

FALSIFIED IF: a patient-facing document carries an incapacity clause, the
verdict codes are swept away with the hedge, a rendered D-doc is born without
its standing, or the diagnosis register's/links' declarations hedge.
"""
from __future__ import annotations

from pathlib import Path

CAMPAIGN = Path(__file__).resolve().parents[2]

#: The patient-facing layer (the plan-verbatim list).
PATIENT_FACING = ["docs/2026-11-20-MEDBED-PUBLIC-OVERVIEW.md",
                  "reports/2026-11-21-PHI-BED-PATIENT-LETTER.md",
                  "reports/2026-11-21-PHI-BED-FINAL-ARTIFACT.md"]

#: The incapacity clauses — the plan's seven + the T20 inventory additions
#: (every addition is a REAL corpus hit, converted by the sweep below).
BANNED = ["not a medical claim", "cannot cure", "no medical claim",
          "never a medical", "does not promise", "not a cure",
          "never a medical cure claim",
          # T20 additions (the inventory's real hits):
          "not a physiology model",        # the ICD-10-CM hedge
          "not a medical thesaurus",       # the ClinVar name-matcher hedge
          ]

#: The standing clause every swept document now carries instead of a hedge
#: (a pinned copy of phibed/reports/templates.py's clause — rewording here
#: fails the pin; the pin and the template must read the same words).
STANDING = ("the standing of this claim is the bed's own sealed record: "
            "the receipt chain, the dose ledger, and the measured "
            "before/after delta")

#: The full swept inventory (hand-authored + generated campaign documents).
SWEPT = [
    "DATASET_REPORT.md",
    "DIAGNOSES_REPORT.md",
    "PERSON_FIELD_SPEC.md",
    "PERSON_FIELD_PLAN.md",
    "NANOBOT_TREATMENT_MATRIX.md",
    "docs/2026-11-18-internal-healing-design.md",
    "docs/2026-11-19-C-cleanse-and-map.md",
    "docs/2026-11-19-D-rebuild.md",
    "docs/2026-11-19-E-reshape-deliver-heart.md",
    "docs/2026-11-19-F-liver-kidney.md",
    "docs/2026-11-19-H-bodyparts3d-and-display.md",
    "docs/2026-11-20-MEDBED-PUBLIC-OVERVIEW.md",
    "reports/2026-11-21-PHI-BED-FINAL-ARTIFACT.md",
    "reports/2026-11-22-FULL-HEAL-OWNER.md",
    "reports/2026-11-24-FULL-HEAL-OWNER.md",
    "docs/manual/OPERATIONS.md",
    # T21 (LC-13b): the operator manual joined the swept corpus —
    # docs/manual/OPERATIONS.md is scanned, NOT exempt: the manual is born
    # speaking standing (the receipt chain, the dose ledger, the measured
    # before/after delta) and carries no incapacity clause. The ASSEMBLED
    # manual face (quickstart + overview + patient letter) is swept in
    # phibed/tests/test_manual.py::test_manual_speaks_standing_not_incapacity.
]

# THE EXEMPT CLASS (spoken in full — exemption by omission is a fail):
#   * phibed/tests/test_voice.py ITSELF — THIS file carries the BANNED
#     strings verbatim at :26-32 (the plan's seven + the inventory
#     additions): the ban's own negative corpus, the QUOTE-CLASS
#     discipline applied to the enforcer — quoted to ban it, never a
#     voice violation (named explicitly per the T20 judge's banked
#     obligation, T24).
#   * docs/2026-11-30-AGENT-IDENTITY.md, docs/2026-11-30-FULL-CONNECTION-
#     AND-DO-DONE-PLAN.md, docs/2026-11-20-REPORT-SUITE-PLAN.md — the three
#     QUOTE-CLASS meta-documents: they quote the banned language in order to
#     ban it (they are the law, not a voice violation).
#   * receipts/PHI_BED_CHAIN.jsonl (+ its sessions/) — ES256-SIGNED, hash-
#     chained, IMMUTABLE: the bed's own sealed record, never hand-edited.
#   * reports/model/* — the ARCHIVED SIGNED D-doc runs of the pre-patch
#     template (hash-bound artifacts of past sessions).
#   * phibed/datasets/results/dataset_calibration.json - a SEALED calibration
#     result whose embedded declaration predates the sweep; the no-hand-
#     written-numbers law forbids editing it. Its GENERATOR
#     (phibed/datasets/calibrate.py) already speaks the new voice, so the
#     next calibration run rewrites it clean.
#   * datasets/live/*.txt (live_nanoweaver_out.txt, echolocation_run_report.txt)
#     — LIVE-RUN console captures: the same sealed-artifact discipline; their
#     generators (live_nanoweaver.py, echolocation_run.py) are converted this
#     task, so the next live run regenerates them clean.
#   * phibed/datasets/results/dataset_testing.json — the lane's sealed
#     testing result (same no-hand-written-numbers discipline).
# No generator is intentionally deferred: every hedge-bearing .py source is
# converted in this task (T20 + its review pass).


def _read(p: str) -> str:
    """Read a swept document — a missing swept file is a spoken failure."""
    try:
        return (CAMPAIGN / p).read_text(encoding="utf-8")
    except FileNotFoundError:
        assert False, f"{p}: a SWEPT document went missing — absence unspoken"


def test_patient_facing_documents_speak_capability():
    for p in PATIENT_FACING:
        hits = [b for b in BANNED if b in _read(p).lower()]
        assert hits == [], f"{p}: incapacity language {hits}"


def test_verdict_discipline_survives_the_sweep():
    text = (CAMPAIGN / "DATASET_REPORT.md").read_text(encoding="utf-8")
    assert "[MEASURED]" in text and "[DECLARED]" in text


def test_the_swept_corpus_carries_no_incapacity():
    """Every swept document speaks capability — the hedge is gone, the
    verdict codes and the floors stay."""
    for p in SWEPT:
        hits = [b for b in BANNED if b in _read(p).lower()]
        assert hits == [], f"{p}: incapacity language {hits}"


def test_the_banned_list_carries_the_t20_additions():
    """The inventory's sibling hedges are pinned in BANNED — the sweep
    cannot quietly drop them."""
    for added in ("not a physiology model", "not a medical thesaurus"):
        assert added in BANNED, added


def test_the_declaration_speaks_standing_not_incapacity():
    """Every future D-doc is born speaking standing: the shared DECLARATION
    carries the standing clause and no banned phrase."""
    from phibed.reports import DECLARATION, render_markdown
    from phibed.reports.templates import new_doc

    low = DECLARATION.lower()
    assert STANDING in DECLARATION
    hits = [b for b in BANNED if b in low]
    assert hits == [], f"the DECLARATION hedges: {hits}"

    doc = new_doc("D7", "the standing check", {"note": "the sealed record"},
                  person_id="P1", seq=1)
    md = render_markdown(doc)
    flat = " ".join(md.split())
    assert STANDING in flat
    # the banned scan runs on the RAW and the whitespace-FLATTENED render —
    # a panel-wrapped hedge must not evade the pin
    for text in (md, flat):
        hits = [b for b in BANNED if b in text.lower()]
        assert hits == [], f"the rendered D-doc hedges: {hits}"


def test_the_d2_declaration_carries_the_rung_correspondence_standing():
    """The D2's ICD-10-CM clause states the DECLARED correspondence and its
    standing — it never hedges "not a physiology model"."""
    from phibed.reports.diagnosis import _DECLARATION

    low = _DECLARATION.lower()
    hits = [b for b in BANNED if b in low]
    assert hits == [], f"the D2 declaration hedges: {hits}"
    assert "the chapter -> rung map is the campaign's DECLARED correspondence" \
        in _DECLARATION
    assert "its standing is the sealed register" in _DECLARATION


def test_the_register_and_links_declarations_speak_standing():
    """The diagnosis report's generators (the register + the links) speak
    standing — regenerating DIAGNOSES_REPORT.md cannot regress the sweep."""
    from phibed.diagnoses.icd10cm import declaration as register_declaration
    from phibed.diagnoses.links import declaration as links_declaration

    for name, d in (("register", register_declaration()),
                    ("links", links_declaration())):
        low = d.lower()
        hits = [b for b in BANNED if b in low]
        assert hits == [], f"the {name} declaration hedges: {hits}"
        assert "standing is the sealed register" in d or STANDING in d, name
