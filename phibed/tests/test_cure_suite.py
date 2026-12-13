# -*- coding: utf-8 -*-
"""THE CLI SURFACE + THE THREE SUITES — the pytest battery.

The contract (every claim carries a FALSIFIED-IF):

 A. the eleven MEDICAL-FAMILY commands + the MAP survey are on the CLI
    surface; each dispatches + seals a WAV-bound receipt (``physics:
    "classical"`` + a ``law``/``label``); a bad module key is REFUSED with a
    sealed receipt.
 B. the CURE SUITE runs the WHOLE program end to end — every family module's
    nanobot program (all of them) + the heal (Law 206) + the quorum gates +
    the dose ledger + the field carry — and covers EVERY family; the quorum
    refusals are sealed, never a silent pass.
 C. the DIAGNOSIS SUITE returns the ICD-10-CM register + the Law-190 matcher
    + the Law-3D-007 readout over the address book's structures.
 D. the NANOBOT SUITE runs the whole chain — the mission (READ -> TARGET ->
    SPLICE -> RE-COHERE) + the 5 variants + the round-trip + the squads
    (dispatch/report/train/persist) + the telemetry + the program + the
    quorum.

The receipts are WAV-bound (``input_sha256 == cli.wav_sha``); the floor is
never zero (φ⁻¹, Law 171); the digits are 1-9, no zero.
"""
from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.cli import COMMANDS, PhibedCLI
from phibed.datasets.healing import SESSION_CYCLES
from phibed.nanobots.registry import LADDER_INVARIANT_HZ
from phibed.families import cleanse, rebuild, reshape, organ_vital, skin_brain

#: The twelve family commands + the survey (the new family surface).
FAMILY_COMMANDS = ("cleanse", "rebuild", "reshape", "deliver", "heart",
    "liver", "kidney", "skin", "brain", "other", "survey", "advanced")
#: The three suites.
SUITE_COMMANDS = ("cure", "diagnose", "nanobot-suite")
#: The family command -> one valid module key (the survey has none).
FAMILY_MODULE = {
    "advanced": "entropy_erasure",
    "cleanse": "lung", "rebuild": "bones", "reshape": "eyes",
    "deliver": "precision", "heart": "valve", "liver": "fatty_liver",
    "kidney": "stones", "skin": "burns", "brain": "seizure",
    "other": "pancreas",
}
#: The family command -> its whole-family module count (the survey is 1).
FAMILY_COUNT = {
    "cleanse": len(cleanse.MODULE_KEYS),
    "rebuild": len(rebuild.MODULE_KEYS),
    "reshape": len(reshape.RESHAPE_KEYS),
    "deliver": len(reshape.DELIVER_KEYS),
    "heart": len(reshape.HEART_KEYS),
    "liver": len(organ_vital.LIVER_KEYS),
    "kidney": len(organ_vital.KIDNEY_KEYS),
    "skin": len(skin_brain.FAMILY_KEYS["skin"]),
    "brain": len(skin_brain.FAMILY_KEYS["brain"]),
    "other": len(skin_brain.FAMILY_KEYS["other"]),
    "advanced": 30,
    "survey": 1,
}
#: The CURE's eleven families.
CURE_FAMILIES = ("cleanse", "rebuild", "reshape", "deliver", "heart",
    "liver", "kidney", "skin", "brain", "other", "advanced")


@pytest.fixture()
def cli(tmp_path: Path) -> PhibedCLI:
    """A CLI over a throwaway chain (the receipts never touch the campaign)."""
    return PhibedCLI(chain_path=tmp_path / "chain.jsonl",
        chain_dir=tmp_path / "sessions", report_dir=tmp_path / "reports")


@pytest.fixture(scope="module")
def CURE():
    """The whole CURE SUITE, once (the module-scoped expensive run)."""
    tmp = Path(tempfile.mkdtemp(prefix="phibed-test-cure-"))
    c = PhibedCLI(chain_path=tmp / "chain.jsonl", chain_dir=tmp / "sessions",
        report_dir=tmp / "reports")
    return c, c.command(["cure"])


@pytest.fixture(scope="module")
def DIAG():
    """The whole DIAGNOSIS SUITE, once."""
    tmp = Path(tempfile.mkdtemp(prefix="phibed-test-diag-"))
    c = PhibedCLI(chain_path=tmp / "chain.jsonl", chain_dir=tmp / "sessions",
        report_dir=tmp / "reports")
    return c, c.command(["diagnose"])


@pytest.fixture(scope="module")
def NANOBOT_SUITE():
    """The whole NANOBOT SUITE, once."""
    tmp = Path(tempfile.mkdtemp(prefix="phibed-test-suite-"))
    c = PhibedCLI(chain_path=tmp / "chain.jsonl", chain_dir=tmp / "sessions",
        report_dir=tmp / "reports")
    return c, c.command(["nanobot-suite"])


def _report(cli: PhibedCLI) -> dict:
    """The last sealed receipt's REPORT body (the envelope wraps it)."""
    return cli.chain.last()["report"]


# ---------------------------------------------------------------------------
# A. the CLI surface
# ---------------------------------------------------------------------------
def test_every_new_command_is_on_the_cli_surface():
    """The eleven family commands + the survey + the three suites are on the
    CLI surface.

    FALSIFIED IF: a command is absent from ``COMMANDS`` (the surface is not
    wired), or a suite command is missing.
    """
    for cmd in FAMILY_COMMANDS + SUITE_COMMANDS:
        assert cmd in COMMANDS, cmd
    # the tooth rebuild stays on the surface (the family arm is additive)
    assert "rebuild" in COMMANDS
    assert "teeth" in COMMANDS


@pytest.mark.parametrize("cmd", FAMILY_COMMANDS)
def test_every_family_command_dispatches_and_seals_a_wav_bound_receipt(cmd, cli):
    """Each family command dispatches + seals a WAV-bound receipt carrying
    ``physics: "classical"`` + a ``law``/``label``.

    FALSIFIED IF: the command errors, seals no receipt, the receipt is not
    bound to the WAV, or the model drops the classical physics / the law.
    """
    argv = [cmd]
    if cmd in FAMILY_MODULE:
        argv += ["--module", FAMILY_MODULE[cmd]]
    r = cli.command(argv)
    assert "error" not in r, (cmd, r)
    assert r.get("receipt"), cmd
    assert r["receipt"]["hash"], cmd
    assert r["receipt"]["input_sha256"] == cli.wav_sha, cmd
    report = _report(cli)
    assert report["provenance"] == "instrument", cmd
    assert report["model"]["physics"] == "classical", cmd
    assert report["model"].get("law"), cmd
    assert report["model"].get("label"), cmd


@pytest.mark.parametrize("cmd", FAMILY_COMMANDS)
def test_a_bad_module_key_is_refused_and_sealed(cmd, cli):
    """A module key outside the family's registry is REFUSED with a sealed
    receipt (never an invented module, Law 171).

    FALSIFIED IF: the bad key runs, no refusal is returned, or the refusal
    carries no WAV-bound receipt.
    """
    if cmd == "survey":
        pytest.skip("the survey carries no --module key")
    r = cli.command([cmd, "--module", "not_a_module"])
    assert r.get("refusal"), cmd
    assert r["refusal"]["report"]["refusal"]["code"], cmd
    assert r.get("receipt"), cmd
    assert r["receipt"]["hash"], cmd
    assert r["receipt"]["input_sha256"] == cli.wav_sha, cmd


@pytest.mark.parametrize("cmd", FAMILY_COMMANDS)
def test_the_family_commands_run_the_whole_family_without_a_module(cmd, cli):
    """Absent ``--module`` the command runs the WHOLE family (the survey is
    the one-module scan).

    FALSIFIED IF: the whole-family run's module count differs from the
    family's own registry, or a module is refused.
    """
    r = cli.command([cmd])
    assert "error" not in r, (cmd, r)
    if cmd == "rebuild":
        # the hybrid: ``rebuild`` with NO module is the TOOTH mineral rebuild
        assert "rebuild" in r, r
        assert r["rebuild"]["cycles"] == SESSION_CYCLES
        return
    doc = r.get("family") or r.get("survey")
    assert doc, cmd
    if cmd == "survey":
        assert doc["n_rungs_read"] == 10
        assert doc["complete"] is True
        return
    assert doc["n_modules"] == FAMILY_COUNT[cmd], (cmd, doc["n_modules"])
    assert doc["all_modules_ok"] is True, (cmd, doc.get("n_modules_ok"))
    for key, mod in doc["modules"].items():
        assert mod["refused"] is False, (cmd, key)
        assert mod["all_checks_ok"] is True, (cmd, key)


def test_the_rebuild_family_arm_and_the_tooth_rebuild_coexist(cli):
    """``rebuild --module bones`` runs the REBUILD family; ``rebuild``
    (no module) keeps the TOOTH mineral rebuild.

    FALSIFIED IF: the family arm is absent, or the tooth rebuild's own
    surface (the ``rebuild`` key + ``full_ladder_restored``) is broken.
    """
    fam = cli.command(["rebuild", "--module", "bones"])
    assert "error" not in fam, fam
    assert fam["module"] == "bones"
    assert fam["family"]["module"] == "bones"
    tooth = cli.command(["rebuild"])
    assert "error" not in tooth, tooth
    assert tooth["rebuild"]["cycles"] == SESSION_CYCLES
    assert tooth["rebuild"]["rebuild"]["full_ladder_restored"] is True


def test_the_survey_is_scan_only(cli):
    """The MAP survey carries NO heal op (the heal delta is 0, the closure is
    absent) and rides every rung 0-9.

    FALSIFIED IF: the survey carries a heal delta, a rung is missing, or the
    invariant drifts on a bin.
    """
    r = cli.command(["survey"])
    assert "error" not in r, r
    s = r["survey"]
    assert s["mode"] == "scan-only (NO heal op)"
    assert s["heal_delta"] == 0.0
    assert s["closure"] is None
    assert s["n_rungs_read"] == 10
    assert [row["rung"] for row in s["rungs"]] == list(range(10))
    assert s["bins"]["invariant_conserved"] is True
    assert s["bins"]["invariant_hz"] == pytest.approx(
        LADDER_INVARIANT_HZ, rel=1e-9)


# ---------------------------------------------------------------------------
# B. the CURE SUITE
# ---------------------------------------------------------------------------
def test_the_cure_suite_covers_every_family(CURE):
    """The CURE SUITE runs the whole program: every family module's nanobot
    program + the heal (Law 206) + the quorum gates + the dose ledger + the
    field carry, over EVERY family.

    FALSIFIED IF: a family is absent, a module is refused, a program is
    invalid, or the quorum gate did not run for every program.
    """
    cli, r = CURE
    assert "error" not in r, r
    c = r["cure"]
    assert set(c["families"]) == set(CURE_FAMILIES)
    assert c["n_families"] == len(CURE_FAMILIES) == 11
    assert c["n_modules"] == 68, c["n_modules"]
    assert c["n_modules_ok"] == c["n_modules"]
    assert c["all_modules_ok"] is True
    assert c["n_programs"] > 0
    assert c["n_valid"] == c["n_programs"]
    assert c["all_programs_valid"] is True
    # the quorum gate ran for EVERY program (ok + refused == total)
    assert c["n_quorum_ok"] + c["n_quorum_refused"] == c["n_programs"]
    for name, fam in c["families"].items():
        assert fam["n_modules"] > 0, name
        assert fam["n_programs"] > 0, name
        for key, entry in fam["modules"].items():
            assert entry["refused"] is False, (name, key)
            assert entry["all_checks_ok"] is True, (name, key)
            assert entry["n_programs"] > 0, (name, key)
            assert entry["heal"]["n_cycles"] == SESSION_CYCLES, (name, key)
            assert entry["dose_ledger"]["dose_ok"] is True, (name, key)
            assert entry["dose_ledger"]["ledger_balanced"] is True, (name, key)


def test_the_cure_suite_scopes_to_one_family(cli):
    """``cure --family cleanse`` scopes the whole program to one family.

    FALSIFIED IF: the scope is ignored, the family's module count is wrong,
    or another family's modules ride along.
    """
    r = cli.command(["cure", "--family", "cleanse"])
    assert "error" not in r, r
    c = r["cure"]
    assert c["family_scope"] == "cleanse"
    assert set(c["families"]) == {"cleanse"}
    assert c["n_modules"] == len(cleanse.MODULE_KEYS) == 5
    assert c["all_modules_ok"] is True


def test_the_cure_suite_refuses_an_unknown_family(cli):
    """An unknown ``--family`` is REFUSED with a sealed receipt.

    FALSIFIED IF: the unknown family runs, or the refusal carries no receipt.
    """
    r = cli.command(["cure", "--family", "not_a_family"])
    assert r.get("refusal"), r
    assert r["refusal"]["report"]["refusal"]["code"] == "R2_CURE_UNKNOWN_FAMILY_REFUSED"
    assert r["receipt"]["input_sha256"] == cli.wav_sha


def test_the_cure_quorum_refusals_are_sealed_and_wav_bound(CURE):
    """Every quorum refusal is a SEALED, WAV-bound receipt (never a silent
    pass).

    FALSIFIED IF: a refused program carries no receipt, or the receipt is not
    bound to the WAV.
    """
    cli, r = CURE
    c = r["cure"]
    n_refused = 0
    for fam in c["families"].values():
        for entry in fam["modules"].values():
            for p in entry["programs"]:
                if p["quorum_ok"]:
                    continue
                n_refused += 1
                assert p["quorum_refusal_code"], p
                qr = p["quorum_receipt"]
                assert qr, p
                assert qr["hash"], p
                assert qr["input_sha256"] == cli.wav_sha, p
    assert n_refused == c["n_quorum_refused"] > 0


def test_the_cure_heal_is_law_206_and_never_zero(CURE):
    """Every module's heal is the Law-206 constructive progression: the
    closed form matches the iterative model; the healed digit is 1-9; the
    floor is never zero.

    FALSIFIED IF: the closed form deviates, the healed digit reads zero or
    outside 1-9, or the floor reads zero.
    """
    _, r = CURE
    for fam in r["cure"]["families"].values():
        for entry in fam["modules"].values():
            h = entry["heal"]
            assert h["delta_closed_form"] <= 1e-9, h
            assert h["delta_iterative"] <= 1e-9, h
            assert h["c_restored"] == pytest.approx(
                C_TARGET - (C_TARGET - h["c0"]) * (1.0 - GAMMA) ** h["n_cycles"],
                rel=1e-12)
            assert 1 <= int(h["healed_digit"]) <= 9, h
            assert h["floor"] == PHI_INV > 0.0, h
            assert h["c_restored"] > 0.0, h


def test_the_cure_receipt_is_wav_bound_and_classical(CURE):
    """The CURE SUITE seals a WAV-bound ``cure-suite`` receipt with the
    classical physics + a law + a label.

    FALSIFIED IF: the receipt is absent, not WAV-bound, or drops the
    classical physics / the law.
    """
    cli, r = CURE
    assert r["receipt"]["hash"]
    assert r["receipt"]["input_sha256"] == cli.wav_sha
    report = _report(cli)
    assert report["kind"] == "cure-suite"
    assert report["model"]["physics"] == "classical"
    assert report["model"]["law"]
    assert report["model"]["label"]


def test_the_cure_panel_is_the_human_document(CURE):
    """The CURE SUITE prints the human document (every family + the
    FALSIFIED-IF).

    FALSIFIED IF: the panel is absent, a family is missing from it, or the
    falsified-if is not carried.
    """
    _, r = CURE
    panel = r["panel"]
    for name in CURE_FAMILIES:
        assert name in panel, name
    assert "FALSIFIED-IF" in panel
    assert "[DECLARED]" in panel


# ---------------------------------------------------------------------------
# C. the DIAGNOSIS SUITE
# ---------------------------------------------------------------------------
def test_the_diagnosis_suite_returns_the_register_and_the_matcher(DIAG):
    """The DIAGNOSIS SUITE returns the ICD-10-CM register + the Law-190
    matcher over the address book's structures + the Law-3D-007 readouts.

    FALSIFIED IF: the register count is wrong, no structure is matched, a
    readout is missing, or the matcher's law is not Law 190.
    """
    cli, r = DIAG
    assert "error" not in r, r
    d = r["diagnose"]
    assert d["register"]["n_codes"] == 74879
    assert d["register"]["n_chapters"] == 22
    assert d["n_structures"] > 0
    assert d["n_matched"] > 0
    assert d["n_codes"] > 0
    assert d["n_readouts"] == d["n_codes"]
    assert "Law 190" in d["matcher_law"]
    assert "Law 3D-007" in d["readout_law"]
    assert r["receipt"]["input_sha256"] == cli.wav_sha
    report = _report(cli)
    assert report["kind"] == "diagnosis-suite"
    assert report["model"]["physics"] == "classical"


def test_the_diagnosis_readout_is_the_two_field_composite(DIAG):
    """Every readout's coherence is the Law-3D-007 arithmetic mean of the
    rung's and the genetic coherence (not the product).

    FALSIFIED IF: the composite is not the mean, a coherence reads zero, or
    the floor is not the coupled floor.
    """
    from phibed.datasets.coupling import COUPLED_FLOOR
    _, r = DIAG
    for row in r["diagnose"]["readouts"]:
        assert not row.get("refused"), row
        assert row["coherence"] == pytest.approx(
            0.5 * (row["rung_coherence"] + row["clinvar_coherence"]),
            abs=1e-12)
        assert row["coherence"] > 0.0
        assert row["floor"] == COUPLED_FLOOR > 0.0


def test_the_diagnosis_suite_refuses_when_the_address_book_is_not_ok(
        cli, monkeypatch):
    """A NOT-ok address book REFUSES the diagnosis suite with a sealed
    receipt (never an invented address).

    FALSIFIED IF: the suite runs against a broken book, or the refusal
    carries no WAV-bound receipt.
    """
    from phibed.atlas import address_book as atlas_mod

    class _BadBook:
        ok = False
        problems = ["the archive is absent"]

    monkeypatch.setattr(atlas_mod, "load_address_book", lambda *a, **k: _BadBook())
    r = cli.command(["diagnose"])
    assert r.get("refusal"), r
    assert r["refusal"]["report"]["refusal"]["code"] == "R2_DIAGNOSE_ATLAS_REFUSED"
    assert r["receipt"]["input_sha256"] == cli.wav_sha


# ---------------------------------------------------------------------------
# D. the NANOBOT SUITE
# ---------------------------------------------------------------------------
def test_the_nanobot_suite_runs_the_whole_chain(NANOBOT_SUITE):
    """The NANOBOT SUITE runs the mission + the 5 variants + the round-trip +
    the squads + the telemetry + the program/quorum.

    FALSIFIED IF: a chain stage is absent/refused, the round-trip does not
    telescope, or the program's quorum gate did not run.
    """
    cli, r = NANOBOT_SUITE
    assert "error" not in r, r
    s = r["nanobot_suite"]
    assert s["mission"]["n_structures"] == 10
    assert s["mission"]["n_targeted"] > 0
    assert set(s["variants"]) == {
        "diagnose", "internal-heal", "external-heal", "virus", "wound"}
    for v, d in s["variants"].items():
        assert d["refused"] is False, v
        assert d["all_zero_free"] is True, v
    assert s["roundtrip"]["all_telescope"] is True
    assert s["roundtrip"]["all_bounded"] is True
    assert s["roundtrip"]["all_zero_free"] is True
    assert s["roundtrip"]["floor_ok"] is True
    sq = s["squads"]
    assert sq["dispatch"]["n_squads"] > 0
    assert sq["training"]["refused"] is False
    assert sq["persist"]["refused"] is False
    assert sq["load"]["n_records"] == 1
    assert len(sq["load"]["lock_on"]) > 0
    assert s["telemetry"]["n_rows"] > 0
    assert s["telemetry"]["machine_readable"]["sha256"]
    assert s["program"]["valid"] is True
    assert s["program"]["quorum_ok"] is True
    assert s["program"]["sealed"]["receipt"]["hash"]
    assert r["receipt"]["input_sha256"] == cli.wav_sha
    report = _report(cli)
    assert report["kind"] == "nanobot-suite"
    assert report["model"]["physics"] == "classical"


def test_nanobots_suite_mode_flag_runs_the_same_chain(cli):
    """``nanobots --suite`` is the same NANOBOT SUITE (the mode flag).

    FALSIFIED IF: the flag errors or seals a different kind.
    """
    r = cli.command(["nanobots", "--suite"])
    assert "error" not in r, r
    assert r["nanobot_suite"]["mission"]["n_targeted"] > 0
    assert r["receipt"]["input_sha256"] == cli.wav_sha
    assert _report(cli)["kind"] == "nanobot-suite"


# ---------------------------------------------------------------------------
# E. the phi anchors (the surface never binds a rounded copy)
# ---------------------------------------------------------------------------
def test_the_phi_anchors_are_exact():
    """The build's corrected anchors (the families' physics).

    FALSIFIED IF: an anchor drifted (PHI / C_CRIT / C_TARGET / GAMMA /
    F_BASE / the invariant).
    """
    assert PHI == 1.618033988749895
    assert PHI_INV == 0.6180339887498949
    assert C_CRIT == 0.563263
    assert C_TARGET == 0.95
    assert GAMMA == 0.0118
    assert F_BASE == 528.0
    assert VOID_GUARD == PHI_INV ** 3
    assert LADDER_INVARIANT_HZ == pytest.approx(40134.946166, rel=1e-9)
    assert SESSION_CYCLES == 3600
