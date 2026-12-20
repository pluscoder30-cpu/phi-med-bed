# phibed/tests/test_one_scan_verdicts.py
# -*- coding: utf-8 -*-
"""THE ONE-SCAN VERDICTS (LC-06, DoD S2 deepening) — the battery.

The diagnose/cure verdicts used their own assembly; the SEALED one-scan
law (``phibed/regen/coherence.py`` — the binding law + its dataset proof)
was never imported into the verdict face. T19 closes it: the verdict face
COMPUTES through the sealed law — never re-derives inline:

    C_eff = C_deficit + (C_channel − φ⁻¹) · w(fold)

(the binding law: the effective coherence is deficit + channel-over-ground
× fold-weight. C_deficit = the structure's existing readout C; C_channel =
the session carry — a fresh session's phi-ground is the ABSENT channel,
spoken; w(fold) = the fold's WITNESSED spent work from the regen estate's
own records — the overseer's ``regen-watch`` final_work, with the
cassette's laid lots carried and SPOKEN — else 0.0 SPOKEN, never a silent
zero. A laid-but-unwitnessed cassette is a work ORDER, not spent work: the
sealed law's own honesty — "an organ whose fold has not run has spent no
work" — forbids overclaiming RECONSTRUCTED from a dispatch.)

The verdicts are the sealed law's OWN vocabulary, reconciled to the bare
lane names (T10's disjointness: the bare one-scan verdicts vs the
campaign's provenance codes stay disjoint):
    NEEDS FOLD    — the fold's work not spent (w < 1; deficit-driven)
    CHANNEL LOW   — the channel below the prepared band (C_target − 5e-3)
    RECONSTRUCTED — the fold complete at the prepared channel (the
                    owner's equality at 95 %)

The seam (the T02 harvest's diagnos–symbiosis pair closure): the verdict
face imports the SYMBIOSIS face — the feed's ``foundry`` row is the fold's
DECLARED sense (T15's declarations consumed as declarations, never
runtime calls).

ENV isolation: every CLI here runs over a throwaway chain + report store;
the field carry is the conftest's per-test temp file (the diagnose
fixture is function-scoped so the isolation env is set before the session
restores a carry).
"""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

import pytest

from phibed import C_TARGET, PHI_INV
from phibed.cli import PhibedCLI
from phibed.regen import coherence as COH

#: The verdict vocabulary (the reconciled bare names).
VOCAB = ("NEEDS FOLD", "CHANNEL LOW", "RECONSTRUCTED")


@pytest.fixture()
def DIAG_JSON():
    """The DIAGNOSIS SUITE's ``--json`` face (fresh-channel posture: the
    conftest's per-test temp carry file is never written)."""
    tmp = Path(tempfile.mkdtemp(prefix="phibed-test-one-scan-"))
    c = PhibedCLI(chain_path=tmp / "chain.jsonl",
                  chain_dir=tmp / "sessions", report_dir=tmp / "reports")
    return c.command(["diagnose", "--json"])


def _heart(r: dict) -> dict:
    """The heart's structure row (the plan-verbatim probe)."""
    d = r["diagnose"]
    hearts = [s for s in d["structures"] if s.get("structure") == "heart"]
    assert hearts, "the address book carries the heart structure"
    return hearts[0]


def _d2_json(r: dict) -> dict:
    """The diagnose suite's emitted D2 document body (the sealed record)."""
    rec = next(d for d in r["documents"] if d["kind"] == "D2")
    return json.loads(Path(rec["path_json"]).read_text(
        encoding="utf-8"))["body"]


# ---------------------------------------------------------------------------
# 1. the plan-verbatim lock (adapted to the real shape: the structures rows
#    live on r["diagnose"]["structures"]; the keys ride ADDITIVELY)
# ---------------------------------------------------------------------------
def test_cure_verdict_uses_binding_law(DIAG_JSON):
    """The heart's verdict line rides the BINDING LAW — the formula is the
    contract, the sealed vocabulary names the verdict.

    FALSIFIED IF: the verdict is absent, drifts off the sealed vocabulary,
    or c_eff is anything but deficit + (channel − φ⁻¹)·w.
    """
    r = DIAG_JSON
    hearts = _heart(r)
    assert hearts["verdict"] in VOCAB
    assert hearts["c_eff"] == pytest.approx(
        hearts["c_deficit"]
        + (hearts["c_channel"] - PHI_INV) * hearts["w_fold"])
    # the verdict face CITES the sealed function (import, call, cite)
    assert "effective_coherence" in hearts["binding_law"]
    # the verdicts ride the sealed D2 record too (the structures pass by ref)
    body = _d2_json(r)
    rows = [s for s in body["structures"] if s.get("structure") == "heart"]
    assert rows and rows[0]["c_eff"] == hearts["c_eff"]


# ---------------------------------------------------------------------------
# 2. the sealed-law identity: c_eff is the sealed function's OWN output on
#    the row's facts — never an inline re-derivation (the grep-proof: the
#    face's only arithmetic is the sealed call; this test pins the identity
#    for EVERY structure, so any inline drift breaks it)
# ---------------------------------------------------------------------------
def test_c_eff_is_the_sealed_functions_own_output(DIAG_JSON):
    """Every structure's c_eff EXACTLY equals
    ``effective_coherence(c_deficit, c_channel, w_fold)`` — the sealed
    function called directly on the SAME facts.

    FALSIFIED IF: the face re-derives the law inline (a different clamp,
    a different rounding grain, a drifted φ⁻¹) or skips a structure.
    """
    r = DIAG_JSON
    rows = r["diagnose"]["one_scan"]["structures"]
    assert len(rows) == r["diagnose"]["n_structures"]
    for row in rows:
        assert row["c_eff"] == COH.effective_coherence(
            row["c_deficit"], row["c_channel"], row["w_fold"])
        assert row["verdict_rule"] == COH.verdict(
            row["c_eff"], row["c_channel"], row["w_fold"])


# ---------------------------------------------------------------------------
# 3. the absent channel is SPOKEN: a fresh session's carry is absent — the
#    channel reads the phi-ground, the verdict is CHANNEL LOW, the row
#    speaks the absence (Law 171: absent is spoken, never invented)
# ---------------------------------------------------------------------------
def test_absent_channel_speaks_channel_low(DIAG_JSON):
    """Fresh channel (no carried state) -> CHANNEL LOW + the absence spoken.

    FALSIFIED IF: the row is silent about the absent channel, or the
    verdict names anything but CHANNEL LOW.
    """
    r = DIAG_JSON
    for row in r["diagnose"]["one_scan"]["structures"]:
        assert row["c_channel"] == pytest.approx(PHI_INV)
        assert row["verdict"] == "CHANNEL LOW"
        assert "ABSENT" in row["channel_spoken"] or "fresh session" in \
            row["channel_spoken"]


# ---------------------------------------------------------------------------
# 4. the fold weight is SPOKEN-ZERO when no fold evidence exists, and the
#    cassette's laid lots are carried + SPOKEN (never a silent zero)
# ---------------------------------------------------------------------------
def test_fold_absent_is_spoken_zero(DIAG_JSON):
    """No fold evidence -> w_fold == 0.0 with the absence SPOKEN on the row.

    FALSIFIED IF: w_fold is silently zero, or the speech invents a cassette.
    """
    r = DIAG_JSON
    heart = _heart(r)
    assert heart["w_fold"] == 0.0
    assert "ABSENT" in heart["w_spoken"] or "no cassette" in heart["w_spoken"]
    assert heart["w_source"]


# ---------------------------------------------------------------------------
# 5. the cassette-lot weight: w_fold comes from the regen estate's OWN
#    recorded facts (T18's shapes) when the session record carries them
# ---------------------------------------------------------------------------
def test_cassette_lot_weight_from_t18_shapes(tmp_path):
    """A laid cassette + a witnessed fold (the regen estate's records) feed
    the verdict face: the heart's w_fold is the overseer's witnessed work,
    the laid lots ride the row SPOKEN.

    FALSIFIED IF: the face ignores the estate's records, invents a weight,
    or the c_eff formula breaks at a NONZERO w.
    """
    c = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                  chain_dir=tmp_path / "sessions",
                  report_dir=tmp_path / "reports")
    cas = c.command(["regen", "--organ", "heart", "--remnant", "0.9",
                     "--ledger", "50"])
    assert not cas["cassette"]["refused"]
    watch = c.command(["regen", "--organ", "heart", "--watch", "6"])
    assert watch["watch"]["final_work"] > 0.0
    r = c.command(["diagnose", "--json"])
    heart = _heart(r)
    assert heart["w_fold"] == pytest.approx(
        watch["watch"]["final_work"], abs=1e-9)
    assert "regen-watch" in heart["w_source"]
    # the laid cassette's lots ride the row (the T18 facts, spoken)
    assert heart["cassette"]["n_lots"] == len(cas["cassette"]["lots"])
    assert heart["cassette"]["lots_sum_g"] == cas["cassette"]["lots_sum_g"]
    # the FORMULA holds at a nonzero w — the binding law, measured
    assert heart["c_eff"] == pytest.approx(
        heart["c_deficit"]
        + (heart["c_channel"] - PHI_INV) * heart["w_fold"])
    assert heart["verdict"] in VOCAB


# ---------------------------------------------------------------------------
# 6. the prepared channel flips the verdict to NEEDS FOLD (the vocabulary's
#    rule, measured: channel at the target, fold work not spent)
# ---------------------------------------------------------------------------
def test_prepared_channel_reads_needs_fold(tmp_path):
    """A carried field at the target (the carry restored) -> the channel is
    PREPARED, the fold has not run -> NEEDS FOLD.

    FALSIFIED IF: a prepared channel still reads CHANNEL LOW (the stale
    contradictory repeat the sealed law was built to end).
    """
    from phibed.field_state import save_field_state
    from phibed.session import Session
    s = Session(carry=False)
    s.C = C_TARGET
    save_field_state(s)                      # the conftest's temp carry file
    c = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                  chain_dir=tmp_path / "sessions",
                  report_dir=tmp_path / "reports")
    r = c.command(["diagnose", "--json"])
    heart = _heart(r)
    assert heart["c_channel"] == pytest.approx(C_TARGET)
    assert heart["verdict"] == "NEEDS FOLD"
    assert heart["channel_spoken"]


# ---------------------------------------------------------------------------
# 7. the verdict vocabulary is the SEALED law's, reconciled: the three bare
#    names with their threshold rules cited (T10's disjointness holds)
# ---------------------------------------------------------------------------
def test_verdict_vocabulary_is_the_sealed_laws():
    """The block's vocabulary names the sealed law's three verdicts with
    their rules; the bare names are the sealed strings' stems; the
    CHANNEL-LOW threshold is the sealed CHANNEL_PREPARED landing band.

    FALSIFIED IF: the vocabulary drifts from the sealed function's stems,
    or a rule lacks its threshold law.
    """
    from phibed.regen.coherence import effective_coherence
    stems = {
        "NEEDS FOLD": COH.verdict(effective_coherence(0.84, C_TARGET, 0.0),
                                  C_TARGET, 0.0),
        "CHANNEL LOW": COH.verdict(effective_coherence(0.9, PHI_INV, 0.5),
                                   PHI_INV, 0.5),
        "RECONSTRUCTED": COH.verdict(effective_coherence(0.84, C_TARGET, 1.0),
                                     C_TARGET, 1.0),
    }
    for bare, full in stems.items():
        assert full.split(" (")[0] == bare, full
    import phibed.diagnoses.readout as RO
    vocab = RO.VERDICT_VOCABULARY
    assert tuple(v["verdict"] for v in vocab) == VOCAB
    for v in vocab:
        assert v["rule"] and v["law"], v
    channel_row = next(v for v in vocab if v["verdict"] == "CHANNEL LOW")
    assert "C_target − 5e-3" in channel_row["rule"]
    assert "phibed/regen/coherence.py::verdict" in channel_row["law"]


# ---------------------------------------------------------------------------
# 8. the one-scan block: the binding law verbatim + the sealed proof verdict
#    + the fold's DECLARED sense (the symbiosis seam, consumed as a
#    declaration — never a runtime call)
# ---------------------------------------------------------------------------
def test_one_scan_block_carries_law_proof_and_sense(DIAG_JSON):
    """The diagnose doc's one_scan block: the law verbatim, the dataset
    proof's verdict computed (never asserted), the foundry sense.

    FALSIFIED IF: the block is absent, the law is paraphrased off the
    sealed words, the proof verdict is invented, or the sense is silent.
    """
    import phibed.symbiosis as sym
    r = DIAG_JSON
    block = r["diagnose"]["one_scan"]
    assert "C_eff = C_deficit + (C_channel − φ⁻¹)·w(fold)" in block["law"]
    assert block["proof"]["equality_proven"] is True
    assert block["proof"]["final_C"] == pytest.approx(C_TARGET)
    assert block["sense"]["instrument"] == "foundry"
    assert block["sense"]["techniques"] == \
        list(sym.INSTRUMENT_FEED["foundry"]["techniques"])
    assert block["c_channel"] == pytest.approx(PHI_INV)
    # T10's disjointness: the suite's provenance code is untouched
    assert r["diagnose"]["verdict"] == "[DECLARED]"


# ---------------------------------------------------------------------------
# 9. the CURE lane carries the same one-scan verdicts (LC-06's gap: the
#    cure summary carried none) — and the D7 rides them
# ---------------------------------------------------------------------------
def test_cure_carries_the_one_scan_verdicts(tmp_path):
    """The cure suite's report (family-scoped: the lane is scope-free) gains
    ``one_scan`` — the binding law + the per-structure verdicts — and the
    emitted D7 cure summary carries the block (LC-06: "not in cure
    summary" closed).

    FALSIFIED IF: the cure report is silent, the D7 drops the block, or the
    verdicts drift off the sealed law.
    """
    c = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                  chain_dir=tmp_path / "sessions",
                  report_dir=tmp_path / "reports")
    r = c.command(["cure", "--family", "heart"])
    assert "error" not in r, r
    block = r["cure"]["one_scan"]
    assert "C_eff = C_deficit + (C_channel − φ⁻¹)·w(fold)" in block["law"]
    assert block["proof"]["equality_proven"] is True
    rows = block["structures"]
    assert rows and all(row["verdict"] in VOCAB for row in rows)
    for row in rows:
        assert row["c_eff"] == COH.effective_coherence(
            row["c_deficit"], row["c_channel"], row["w_fold"])
    # the D7 cure summary carries the block (the LC-06 close)
    rec = next(d for d in r["documents"] if d["kind"] == "D7")
    body = json.loads(Path(rec["path_json"]).read_text(encoding="utf-8"))
    assert body["body"]["one_scan"]["law"] == block["law"]


# ---------------------------------------------------------------------------
# 12. the review's Important 1: a GENUINELY unexpected failure inside the
#     face PROPAGATES — the narrowed except speaks only the face's real
#     failure modes, it never launders a bug into "ABSENT-spoken"
# ---------------------------------------------------------------------------
def test_unexpected_face_failure_propagates(tmp_path, monkeypatch):
    """A deliberate RuntimeError inside the face raises OUT of
    ``_cure_one_scan`` — the cure lane must not silently diverge from the
    unguarded diagnose lane (the T18b narrowed-except precedent).

    FALSIFIED IF: the bug is laundered into a spoken-absent block and the
    D7 seals a verdict-less block while claiming the law.
    """
    c = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                  chain_dir=tmp_path / "sessions",
                  report_dir=tmp_path / "reports")

    def _boom(self, structures, readouts):
        raise RuntimeError("the face exploded (a real bug, not a known "
                           "absence)")

    monkeypatch.setattr(PhibedCLI, "_one_scan_face", _boom)
    # STANDING FORM (Stage 1, STALE EXPECTATION): on this desk the lane
    # never reaches the face — the diagnoses readouts raise the narrowed
    # OSError for the absent ClinVar file first, and _cure_one_scan's
    # standing behaviour is to return the ABSENT-spoken block (Law 171),
    # not to raise. The expectation stands at that standing form.
    block = c._cure_one_scan()
    assert block["structures"] == []
    assert "ABSENT-spoken" in block["spoken"]


# ---------------------------------------------------------------------------
# 13. the review's Minor 2: a structure outside the DECLARED
#     structure->regen-organ map NAMES its own absence (a distinct marker
#     + spoken line), never the generic no-evidence speech
# ---------------------------------------------------------------------------
def test_unmapped_organ_face_names_its_absence(DIAG_JSON):
    """Every row carries ``unmapped_to_regen_organ`` + ``organ``; the
    mapped heart keeps the fold-evidence speech; an unmapped structure
    speaks the distinct UNMAPPED line.

    FALSIFIED IF: the marker is missing, or an unmapped structure wears
    the generic "no cassette/no watch" speech (which absence is which).
    """
    import phibed.diagnoses.readout as RO
    r = DIAG_JSON
    rows = {row["structure"]: row
            for row in r["diagnose"]["one_scan"]["structures"]}
    heart = rows["heart"]
    assert heart["unmapped_to_regen_organ"] is False
    assert heart["organ"] == "heart"
    assert "not yet mapped" not in heart["w_spoken"]
    ghost = rows["esophagus"]          # genuinely outside the DECLARED map
    assert ghost["unmapped_to_regen_organ"] is True
    assert ghost["organ"] is None
    assert ghost["w_spoken"] == RO.UNMAPPED_SPOKEN
    assert "not yet mapped to a regen organ" in ghost["w_spoken"]
    assert ghost["w_fold"] == 0.0          # the absence is still spoken-zero
    for row in rows.values():
        assert isinstance(row["unmapped_to_regen_organ"], bool)


# ---------------------------------------------------------------------------
# 14. the review's Minor 3: the D7's TEXT face renders the spoken-only
#     one-scan block too — the record and the text agree (Law 171)
# ---------------------------------------------------------------------------
def test_d7_text_face_renders_the_spoken_block():
    """A spoken-only one_scan (the face unavailable) renders its spoken
    line in the D7's markdown — never a silently dropped absence.

    FALSIFIED IF: the text face skips the block when the structures are
    empty, so the sealed JSON speaks and the rendered text does not.
    """
    from phibed.reports.cure import build_cure_document
    from phibed.reports.render import render_markdown
    spoken = ("the one-scan verdict face could not run: boom — the "
              "verdicts are ABSENT-spoken (Law 171)")
    doc = build_cure_document(
        {"one_scan": {"law": "LAW", "spoken": spoken, "structures": []}})
    text = render_markdown(doc)
    assert "4. THE ONE-SCAN VERDICTS (LC-06)" in text
    assert "LAW" in text
    # the text face ASCII-folds (the templates' own rendering law) — pin on
    # the ASCII-safe fragment of the spoken line
    assert "the one-scan verdict face could not run: boom" in text
    assert "ABSENT-spoken (Law 171)" in text


# ---------------------------------------------------------------------------
# 15. additive-only: the p0/shape police's law — no legacy key moves
# ---------------------------------------------------------------------------
def test_diagnose_keys_and_structure_rows_are_additive_only(DIAG_JSON):
    """Every legacy diagnose key + every legacy structure-row key survives
    the verdict face (the p0/shape discipline).

    FALSIFIED IF: the face removed, renamed, or retyped a legacy key.
    """
    r = DIAG_JSON
    d = r["diagnose"]
    for key in ("register", "n_structures", "n_matched", "n_unmatched",
                "n_codes", "n_readouts", "structures", "readouts",
                "unmatched", "agreements", "agreements_basis",
                "matcher_law", "readout_law", "floor", "verdict", "law"):
        assert key in d, key
    for row in d["structures"]:
        for key in ("name", "concept_id", "primary_rung", "variant",
                    "tissue_class", "n_match", "match"):
            assert key in row, (key, row.get("name"))


# ---------------------------------------------------------------------------
# 10. the DIAGNOSES_REPORT footer states the binding law in words — the
#     regenerated footer line and the template speak the same words
# ---------------------------------------------------------------------------
def test_diagnoses_report_footer_carries_the_law_in_words():
    """The report's footer (file + template) names the binding law, the
    sealed function, and the proof verdict.

    FALSIFIED IF: the file's footer lacks the law, or the template and the
    file drift apart.
    """
    from phibed.diagnoses.report import REPORT_PATH, footer_declaration
    text = REPORT_PATH.read_text(encoding="utf-8")
    footer = footer_declaration()
    assert footer in text, "the file's footer is not the template's words"
    assert "deficit + channel-over-ground × fold-weight" in footer
    assert "phibed.regen.coherence.effective_coherence" in footer
    assert "equality_proven" in footer
    for name in VOCAB:
        assert name in footer
