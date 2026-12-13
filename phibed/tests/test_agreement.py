# phibed/tests/test_agreement.py
# -*- coding: utf-8 -*-
"""T05 — the CONVENTIONAL AGREEMENT CHECKER (LC-12, DoD Stage 2).

The lost connection repaired: the bed's findings never checked against the
conventional instruments reading the same subject. The checker NAMES WHERE
ITS FINDINGS AGREE with a conventional reader of the same physiology, and
SPEAKS uncertainty where they diverge — a disagreement downgrades the
finding to UNCERTAIN, flagged in the record, never dropped, never hidden.
Either face uncomputable reads UNKNOWN with the missing face SPOKEN
(Law 171 — never guess a side, never 0-fill a mean).

THE DIRECTION SEMANTICS (encoded): the conventional metric must sit on the
side of its cohort mean that the field's C implies — C's side of the cohort
coupled baseline (``couple(cohort_mean)`` via the lane's DECLARED coupling
spec) is translated through the lane's DECLARED direction (+1: like sides;
−1: opposite sides) into the predicted side, and the observed side (the
value vs the cohort mean) must match it. A C at the phi^-1 ground is a
LAWFUL never-zero reading and proceeds through the side machinery (Law 171)
— UNKNOWN is reserved for absent/uncomputable faces and for a C below the
deep floor phi^-3 (an unlawful, unfloorable reading).

FALSIFIED IF: a pinned case flips its verdict, an uncomputable face reads a
guessed side, a floor C reads UNKNOWN, or the diagnose wiring drops the
agreements lane.
"""
from __future__ import annotations

import json

import pytest

from phibed import PHI_INV, VOID_GUARD


# ---------------------------------------------------------------------------
# The pinned plan cases (verbatim)
# ---------------------------------------------------------------------------
def test_finding_agrees_with_conventional_read():
    from phibed.agreement import check_finding
    f = {"structure": "heart", "rung": 5, "C": 0.749654,
         "conventional": {"source": "mitdb", "metric": "rmssd_ms", "value": 42.0,
                          "expected_direction": "below_cohort"}}
    r = check_finding(f)
    assert r["agreement"] == "AGREE"


def test_disagreement_downgrades_to_uncertain_spoken():
    from phibed.agreement import check_finding
    f = {"structure": "bone", "rung": 3, "C": 0.95,   # field says healthy
         "conventional": {"source": "fracatlas", "metric": "edge_density",
                          "value": 0.42, "expected_direction": "above_cohort"}}
    r = check_finding(f)
    assert r["agreement"] == "UNCERTAIN" and r["spoken"]


# ---------------------------------------------------------------------------
# The output contract
# ---------------------------------------------------------------------------
def test_every_result_carries_the_core_shape_and_a_verdict():
    """Every check carries the plan's core keys, a verdict code, the n, and
    the spoken provenance.

    FALSIFIED IF: a core key is missing, the verdict is not a verdict code,
    or the cohort's n is unspoken.
    """
    from phibed.agreement import check_finding
    f = {"structure": "heart", "rung": 5, "C": 0.749654,
         "conventional": {"source": "mitdb", "metric": "rmssd_ms",
                          "value": 42.0,
                          "expected_direction": "below_cohort"}}
    r = check_finding(f)
    for key in ("structure", "rung", "C", "coupled_baseline", "cohort_mean",
                "predicted_side", "observed_side", "agreement", "spoken",
                "verdict"):
        assert key in r, key
    assert r["verdict"].startswith("[") and r["verdict"].endswith("]")
    assert r["n"] >= 1
    assert r["spoken"]


# ---------------------------------------------------------------------------
# The UNKNOWN legs (Law 171 — never guess a side, never 0-fill a mean)
# ---------------------------------------------------------------------------
def test_unavailable_witness_reads_unknown_spoken():
    """A witness whose backing table is gone reads UNKNOWN with the absence
    SPOKEN — an ABSENT-as-data face, never a fake mean, never a crash.

    FALSIFIED IF: the spiked table invents a side or the absence is mute.
    """
    import phibed.agreement as agr

    def _spiked(source, metric, subject=None):
        return {"available": False, "source": source, "metric": metric,
                "spoken": ("the mitdb table is absent — the witness "
                           "testifies to nothing (Law 171)")}

    saved = agr.SOURCES["mitdb"]
    agr.SOURCES["mitdb"] = _spiked
    try:
        r = agr.check_finding(
            {"structure": "heart", "rung": 5, "C": 0.749654,
             "conventional": {"source": "mitdb", "metric": "rmssd_ms",
                              "value": 42.0}})
    finally:
        agr.SOURCES["mitdb"] = saved
    assert r["agreement"] == "UNKNOWN"
    assert r["spoken"]
    assert "absent" in r["spoken"].lower()


def test_missing_cohort_mean_reads_unknown_spoken():
    """A witness whose cohort mean cannot be computed (no built rows) reads
    UNKNOWN with the missing face SPOKEN — never a 0-filled mean (Law 171).

    FALSIFIED IF: a meanless cohort yields a side or a guessed baseline.
    """
    import phibed.agreement as agr
    saved = agr._cohort_stat
    agr._cohort_stat = lambda source, metric: None
    try:
        r = agr.check_finding(
            {"structure": "heart", "rung": 5, "C": 0.749654,
             "conventional": {"source": "mitdb", "metric": "rmssd_ms",
                              "value": 42.0}})
    finally:
        agr._cohort_stat = saved
    assert r["agreement"] == "UNKNOWN"
    assert "cohort mean" in r["spoken"].lower()


def test_unknown_source_is_spoken_never_invented():
    """A conventional source outside SOURCES reads UNKNOWN naming the
    registry — the witness is not in the building (Law 171).

    FALSIFIED IF: an unknown source invents a cohort or crashes.
    """
    from phibed.agreement import check_finding
    r = check_finding(
        {"structure": "heart", "rung": 5, "C": 0.749654,
         "conventional": {"source": "not_a_source", "metric": "x",
                          "value": 1.0}})
    assert r["agreement"] == "UNKNOWN"
    assert "not_a_source" in r["spoken"]


def test_value_at_the_cohort_mean_has_no_side():
    """A value sitting AT its cohort mean makes no side-call: UNKNOWN,
    spoken (neither above nor below — never a guessed side).

    FALSIFIED IF: a tie reads a side.
    """
    from phibed.agreement import check_finding
    first = check_finding(
        {"structure": "heart", "rung": 5, "C": 0.749654,
         "conventional": {"source": "mitdb", "metric": "rmssd_ms",
                          "value": 42.0}})
    mean = first["cohort_mean"]
    r = check_finding(
        {"structure": "heart", "rung": 5, "C": 0.749654,
         "conventional": {"source": "mitdb", "metric": "rmssd_ms",
                          "value": mean}})
    assert r["agreement"] == "UNKNOWN"
    assert "cohort mean" in r["spoken"].lower()


def test_C_at_the_coupled_baseline_has_no_side():
    """A C sitting AT its coupled baseline makes no side-call: UNKNOWN,
    spoken (the field rests ON the baseline — neither side).

    FALSIFIED IF: a baseline tie reads a side.
    """
    from phibed.agreement import check_finding
    first = check_finding(
        {"structure": "heart", "rung": 5, "C": 0.749654,
         "conventional": {"source": "mitdb", "metric": "rmssd_ms",
                          "value": 42.0}})
    baseline = first["coupled_baseline"]
    r = check_finding(
        {"structure": "heart", "rung": 5, "C": baseline,
         "conventional": {"source": "mitdb", "metric": "rmssd_ms",
                          "value": 42.0}})
    assert r["agreement"] == "UNKNOWN"
    assert "baseline" in r["spoken"].lower()


def test_C_below_the_deep_floor_is_unfloorable():
    """A C below the deep floor (phi^-3) crosses the never-zero floor set:
    UNKNOWN, spoken — no lawful reading exists there to side.

    FALSIFIED IF: a sub-floor C reads a side or the floor is mute.
    """
    from phibed.agreement import check_finding
    r = check_finding(
        {"structure": "heart", "rung": 5, "C": VOID_GUARD / 2.0,
         "conventional": {"source": "mitdb", "metric": "rmssd_ms",
                          "value": 42.0}})
    assert r["agreement"] == "UNKNOWN"
    assert "deep floor" in r["spoken"].lower()


def test_absent_or_malformed_C_is_unknown_spoken():
    """A missing / non-numeric / non-finite C reads UNKNOWN with the missing
    face SPOKEN — the field side is uncomputable, never guessed.

    FALSIFIED IF: a null or garbage C yields a verdict.
    """
    from phibed.agreement import check_finding
    for bad in (None, "high", float("nan"), float("inf")):
        r = check_finding(
            {"structure": "heart", "rung": 5, "C": bad,
             "conventional": {"source": "mitdb", "metric": "rmssd_ms",
                              "value": 42.0}})
        assert r["agreement"] == "UNKNOWN", bad
        assert r["spoken"], bad


# ---------------------------------------------------------------------------
# The direction machinery (both directions pinned through the coupling)
# ---------------------------------------------------------------------------
def test_high_C_above_baseline_predicts_like_the_coupling_direction():
    """The predicted side is C's side of the coupled baseline translated
    through the lane's DECLARED direction: the ecg lane (+1) maps a C ABOVE
    the baseline to ABOVE the cohort mean, so an above-mean read AGREEs.

    FALSIFIED IF: the +1 lane flips sides or the above leg reads UNCERTAIN.
    """
    from phibed.agreement import check_finding
    first = check_finding(
        {"structure": "heart", "rung": 5, "C": 0.749654,
         "conventional": {"source": "mitdb", "metric": "rmssd_ms",
                          "value": 42.0}})
    assert first["predicted_side"] == "below_cohort"
    assert first["observed_side"] == "below_cohort"
    r = check_finding(
        {"structure": "heart", "rung": 5, "C": 0.99,
         "conventional": {"source": "mitdb", "metric": "rmssd_ms",
                          "value": 400.0}})
    assert r["predicted_side"] == "above_cohort"
    assert r["observed_side"] == "above_cohort"
    assert r["agreement"] == "AGREE"


def test_opposite_direction_lane_flips_the_prediction():
    """The bone lane's DECLARED direction is −1 (C falls as the edge density
    rises): a C BELOW the coupled baseline predicts ABOVE the cohort mean,
    so an above-mean read AGREEs — and a C ABOVE it (the pinned healthy 0.95
    case) predicts BELOW, holding the UNCERTAIN downgrade.

    FALSIFIED IF: the −1 lane forgets to flip, either way.
    """
    from phibed.agreement import check_finding
    r_low = check_finding(
        {"structure": "bone organ", "rung": 3, "C": 0.84,
         "conventional": {"source": "fracatlas", "metric": "edge_density",
                          "value": 0.42}})
    assert r_low["predicted_side"] == "above_cohort"
    assert r_low["observed_side"] == "above_cohort"
    assert r_low["agreement"] == "AGREE"
    r_high = check_finding(
        {"structure": "bone organ", "rung": 3, "C": 0.95,
         "conventional": {"source": "fracatlas", "metric": "edge_density",
                          "value": 0.42}})
    assert r_high["predicted_side"] == "below_cohort"
    assert r_high["observed_side"] == "above_cohort"
    assert r_high["agreement"] == "UNCERTAIN"


def test_floor_C_is_a_lawful_reading_that_proceeds():
    """A C at the phi^-1 ground is a LEGITIMATE never-zero reading (Law 171):
    the side machinery proceeds and the check lands AGREE or UNCERTAIN —
    never UNKNOWN (UNKNOWN is for absent/uncomputable faces; the floor is a
    reading, not an error). A C exactly AT the deep floor is equally lawful.

    FALSIFIED IF: the phi^-1 ground trips UNKNOWN, or the deep-floor tie
    does.
    """
    from phibed.agreement import check_finding
    r = check_finding(
        {"structure": "heart", "rung": 5, "C": PHI_INV,
         "conventional": {"source": "mitdb", "metric": "rmssd_ms",
                          "value": 42.0}})
    assert r["agreement"] in ("AGREE", "UNCERTAIN")
    assert r["agreement"] == "AGREE"  # pinned: 0.618 < the coupled baseline
    # (the phi^-1 ground sits below the cohort coupled baseline, the ecg
    # lane's +1 direction predicts below-cohort, and 42.0 reads below the
    # cohort mean — the floor reading AGREES; documented in the module
    # docstring: the floor is a lawful READING, never an error)
    r_deep = check_finding(
        {"structure": "heart", "rung": 5, "C": VOID_GUARD,
         "conventional": {"source": "mitdb", "metric": "rmssd_ms",
                          "value": 42.0}})
    assert r_deep["agreement"] in ("AGREE", "UNCERTAIN")


def test_expected_direction_declared_absent_or_malformed():
    """The finding's declared expected_direction is the finding's own face:
    absent -> the check proceeds with the absence SPOKEN (the lane's
    coupling direction spoke the prediction); malformed -> UNKNOWN.

    FALSIFIED IF: a malformed declaration reads a side, or an absent one is
    consumed silently.
    """
    from phibed.agreement import check_finding
    r_absent = check_finding(
        {"structure": "heart", "rung": 5, "C": 0.749654,
         "conventional": {"source": "mitdb", "metric": "rmssd_ms",
                          "value": 42.0}})
    assert r_absent["agreement"] in ("AGREE", "UNCERTAIN")
    assert "declares no expected_direction" in r_absent["spoken"]
    r_bad = check_finding(
        {"structure": "heart", "rung": 5, "C": 0.749654,
         "conventional": {"source": "mitdb", "metric": "rmssd_ms",
                          "value": 42.0,
                          "expected_direction": "sideways"}})
    assert r_bad["agreement"] == "UNKNOWN"
    assert "sideways" in r_bad["spoken"]


def test_uncoupled_source_has_no_predicted_side():
    """A witness with no declared coupling lane (the ICD nosology) carries no
    coupled baseline and no predicted side: UNKNOWN, SPOKEN — the field side
    of that pairing is not built.

    FALSIFIED IF: an uncoupled witness invents a baseline or a side.
    """
    from phibed.agreement import check_finding
    r = check_finding(
        {"structure": "heart", "rung": 5, "C": 0.749654,
         "conventional": {"source": "icd", "metric": "icd_token_hits",
                          "value": 5.0}})
    assert r["agreement"] == "UNKNOWN"
    assert "coupling" in r["spoken"].lower()


# ---------------------------------------------------------------------------
# The registry (populated only with witnesses that resolve to built tables)
# ---------------------------------------------------------------------------
def test_sources_registry_resolves_the_built_witnesses():
    """SOURCES carries exactly the witnesses that resolve to built tables on
    this estate, every reader callable, the bindings declared, and the
    not-built witnesses declared in prose (absent is spoken, Law 171).

    FALSIFIED IF: a dead witness squats in SOURCES or an absent one is mute.
    """
    import phibed.agreement as agr
    assert {"mitdb", "fracatlas", "clinvar", "icd"} <= set(agr.SOURCES)
    for name, reader in agr.SOURCES.items():
        assert callable(reader), name
    assert agr.BINDINGS["heart"] == ("mitdb", "rmssd_ms")
    assert agr.BINDINGS["bone organ"] == ("fracatlas", "edge_density")
    assert agr.BINDINGS["spleen"] == ("clinvar", "pathogenicity_score")
    # the nosology is a classification, not a same-physiology instrument:
    # its reader resolves but binds no structure (spoken in the docstring)
    assert "icd" not in {src for src, _ in agr.BINDINGS.values()}
    assert agr.NOT_BUILT, "the not-built declaration must not be empty"
    basis = agr.basis()
    assert set(basis["sources"]) == set(agr.SOURCES)


def test_clinvar_reader_resolves_the_built_channel():
    """The ClinVar reader computes its cohort from the BUILT ClinVar channel
    (the register's genes over the DECLARED sample): value, cohort mean, n.

    FALSIFIED IF: the reader invents a cohort or returns an empty mean.
    """
    import phibed.agreement as agr
    row = agr.SOURCES["clinvar"]("clinvar", "pathogenicity_score")
    assert row["available"] is True
    assert row["source"] == "clinvar"
    assert row["metric"] == "pathogenicity_score"
    assert row["cohort_mean"] is not None
    assert row["n"] >= 1
    assert row["value"] is not None


# ---------------------------------------------------------------------------
# The disk-cache namespace (a metric never borrows another metric's cohort)
# ---------------------------------------------------------------------------
def test_cache_namespace_keeps_metrics_apart(tmp_path, monkeypatch):
    """TWO BELTS on the cohort-stat cache: the metric is in the FILENAME
    (two metrics on one witness stamp -> two distinct files, no
    cross-contamination) AND the loaded doc must declare the same metric
    (a stamped-but-mislabeled file is rejected -> recompute).

    FALSIFIED IF: metric B reads metric A's cohort, or belt 2 accepts a
    mislabeled inner doc.
    """
    import phibed.agreement as agr
    monkeypatch.setattr(agr, "_CACHE_DIR", tmp_path)
    stamp = "cafef00dcafef00d"
    doc_a = {"source": "witness", "metric": "m1", "cohort_mean": 1.0,
             "n": 3, "sources_stamp": stamp}
    doc_b = {"source": "witness", "metric": "m2", "cohort_mean": 2.0,
             "n": 4, "sources_stamp": stamp}
    agr._store_stat_cache("witness", "m1", stamp, doc_a)
    agr._store_stat_cache("witness", "m2", stamp, doc_b)
    path_a = agr._cache_path("witness", "m1", stamp)
    path_b = agr._cache_path("witness", "m2", stamp)
    assert path_a != path_b
    assert path_a.exists() and path_b.exists()
    got_a = agr._load_stat_cache("witness", "m1", stamp)
    got_b = agr._load_stat_cache("witness", "m2", stamp)
    assert got_a["cohort_mean"] == 1.0 and got_a["metric"] == "m1"
    assert got_b["cohort_mean"] == 2.0 and got_b["metric"] == "m2"
    # belt 2: the file is NAMED for m2 but its inner doc is mislabeled m1
    # — rejected, the cohort recomputes (never a borrowed cohort)
    path_b.write_text(json.dumps(dict(doc_a)), encoding="utf-8")
    assert agr._load_stat_cache("witness", "m2", stamp) is None
    assert agr._load_stat_cache("witness", "m1", stamp) is not None


def test_raising_witness_is_contained_through_diagnose(cli, monkeypatch):
    """A witness that RAISES mid-suite is contained: the diagnose lane
    survives, the row reads UNKNOWN shaped 'could not testify' with the
    exception spoken, and the sibling rows stand intact.

    FALSIFIED IF: the exception escapes the lane, or a sibling row dies
    with it.
    """
    import phibed.agreement as agr

    def _boom(source, metric, subject=None):
        raise RuntimeError("the instrument exploded")

    monkeypatch.setitem(agr.SOURCES, "mitdb", _boom)
    r = cli.command(["diagnose"])
    assert "error" not in r, r
    rows = {row["structure"]: row
            for row in r["diagnose"]["agreements"]}
    assert len(rows) == 8  # every bound row kept — a death is not a hole
    heart = rows["heart"]
    assert heart["agreement"] == "UNKNOWN"
    assert "could not testify" in heart["spoken"]
    assert "the instrument exploded" in heart["spoken"]
    sibling = rows["femur"]
    assert sibling["agreement"] in ("AGREE", "UNCERTAIN")
    assert sibling["spoken"]


# ---------------------------------------------------------------------------
# The diagnose wiring (Step 3 — the lane appears, honest even when empty)
# ---------------------------------------------------------------------------
@pytest.fixture()
def cli(tmp_path):
    """A CLI over a throwaway chain (the receipts never touch the campaign)."""
    from phibed.cli import PhibedCLI
    return PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                     chain_dir=tmp_path / "sessions")


def test_diagnose_carries_the_agreements_lane(cli):
    """The diagnose output gains ``agreements`` (a check per bound structure)
    + ``agreements_basis`` (the sources consulted, spoken once) — and no
    existing diagnose key is removed or renamed.

    FALSIFIED IF: the lane is absent, a row is malformed, or a legacy key
    vanished.
    """
    r = cli.command(["diagnose"])
    assert "error" not in r, r
    d = r["diagnose"]
    for key in ("register", "n_structures", "n_matched", "n_codes",
                "n_readouts", "structures", "readouts", "unmatched",
                "matcher_law", "readout_law", "floor", "verdict", "law"):
        assert key in d, key
    assert "agreements" in d and isinstance(d["agreements"], list)
    assert "agreements_basis" in d
    assert set(d["agreements_basis"]["sources"]) <= set(d["agreements_basis"]
                                                       ["declared_sources"])
    assert d["agreements"], "the built witnesses bind on this estate"
    rows = {row["structure"]: row for row in d["agreements"]}
    assert "heart" in rows  # the pinned real case: the rung-5 field reading
    for row in d["agreements"]:
        assert row["agreement"] in ("AGREE", "UNCERTAIN", "UNKNOWN")
        assert row["spoken"]
        assert row["verdict"].startswith("[")


def test_diagnose_agreements_survive_a_dead_witness(cli, monkeypatch):
    """A witness whose table dies mid-suite contributes an UNKNOWN row, not
    a hole: the lane stays honest about the absence (Law 171).

    FALSIFIED IF: a dead witness deletes its row or crashes the suite.
    """
    import phibed.agreement as agr

    def _dead(source, metric, subject=None):
        return {"available": False, "source": source, "metric": metric,
                "spoken": "the witness table is absent (Law 171)"}

    monkeypatch.setitem(agr.SOURCES, "mitdb", _dead)
    r = cli.command(["diagnose"])
    assert "error" not in r, r
    rows = {row["structure"]: row for row in r["diagnose"]["agreements"]}
    assert "heart" in rows
    assert rows["heart"]["agreement"] == "UNKNOWN"
