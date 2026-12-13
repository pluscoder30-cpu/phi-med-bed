# -*- coding: utf-8 -*-
"""The RELEASE GATE (the symbiosis: §5.4 connections 1-3) — the battery.

The contract (every claim carries a FALSIFIED-IF):

 A. the feed table: the design's §5.2 INSTRUMENTS — every instrument a
    declared sense carrying the techniques it feeds (a subset of the SEVEN)
    + its targets; INSTRUMENTS complete and sorted.
 B. connection 1, the two-instrument corroboration quorum: >= 2 DISTINCT
    known instruments, no dissent, every vote resolving to the SAME primary
    rung, the Law-203 phi-lock (the agreement coherence >= C_crit, computed
    from the carriers — never asserted). One instrument alone REFUSED; an
    unknown instrument REFUSED; a dissent REFUSED; disagreeing addresses
    REFUSED; the agreement never reads zero (Law 171).
 C. connection 2, the atlas as the planner: the atlas resolves the
    structure (never an invented rung); TISSUE_FAMILY maps the tissue
    class to the declared family; the module must EXIST and must TREAT the
    resolved primary rung. The protocol comes from the module; the address
    comes from the atlas; nothing hardcodes a structure.
 D. connection 3, the rehearsal before the seal: the module's OWN program
    (one NanobotProgram at the resolved rung, the declared defect digit,
    the WOVEN expected effect) runs the FULL RESOLVE / ANATOMY / PHYSICS /
    EFFECT gate; a FAIL releases nothing and is sealed.
 E. the gate end to end: corroborate -> plan -> rehearse -> RELEASE (the
    gate releases; it does not treat). Every stage's refusal carries
    ``ok: False`` + its code.
 F. the CLI: ``release`` on the surface; the happy path seals a
    ``treatment-release`` receipt; every refusal is sealed; a dissent
    refuses the release.

FALSIFIED IF: an unknown instrument corroborates, one instrument releases
alone, a dissenting instrument's release passes, two instruments release
on disagreeing rungs, a module treats a rung the atlas did not address,
the phi-lock is asserted instead of computed, the rehearsal's expected
effect is a typed literal instead of the Law-206 closed form, or a
refusal goes unsealed.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from phibed import C_CRIT, PHI_INV
from phibed.atlas.address_book import load_address_book
from phibed.cli import COMMANDS, PhibedCLI
from phibed.families import advanced
from phibed.nanobots.program import TECHNIQUE_KEYS
from phibed.reports.plan import TISSUE_FAMILY
from phibed.reports.progress import read_chain as reports_progress_read
from phibed import symbiosis


@pytest.fixture(scope="module")
def book():
    return load_address_book()


# ---------------------------------------------------------------------------
# A. the feed table
# ---------------------------------------------------------------------------
def test_the_feed_table_is_complete_and_declared():
    # The count is REGISTRY-DERIVED, never a stale literal (the anti-stale
    # lesson, asserted in test_the_feed_count_is_registry_derived below):
    # the 28 device readouts (readouts/tests/test_readouts.py) + the
    # DECLARED ``EXTRA_SENSES`` additions (live_wifi 2026-11-22, the
    # unified-swarm design §9; foundry 2026-11-24, ORAL doc PART 11; the
    # three meldoid senses, LC-02/T15). A future sense updates ONE tuple
    # in symbiosis.py — no test literal can stale again.
    assert symbiosis.INSTRUMENTS == tuple(sorted(symbiosis.INSTRUMENT_FEED))
    assert len(set(symbiosis.INSTRUMENTS)) == len(symbiosis.INSTRUMENT_FEED)
    # Every feed entry is one of the SEVEN core techniques (the toolbox,
    # MASTER-PLAN §2) or one of the two documented division ROLES the two
    # non-device senses carry (meldoids/castes.py::DIVISION_ROLES: live_wifi
    # -> {"guard", "escort"} per unified-swarm §9; foundry -> "guard" per
    # ORAL doc PART 11). A role is NOT a program technique — a program that
    # names one is still REFUSED by nanobots/program.py
    # (R2_PROGRAM_TECHNIQUE_UNKNOWN_REFUSED) — so an unknown key like "foo"
    # still fails here.
    _ROLES = {"guard", "escort"}
    for name, row in symbiosis.INSTRUMENT_FEED.items():
        assert row["techniques"], name
        assert set(row["techniques"]) <= set(TECHNIQUE_KEYS) | _ROLES, name
        assert row["targets"], name
    # the design's corroboration example: ekg + monitor for a rhythm
    assert "ekg" in symbiosis.INSTRUMENT_FEED
    assert "monitor" in symbiosis.INSTRUMENT_FEED
    assert "heart" in symbiosis.INSTRUMENT_FEED["ekg"]["targets"]


def test_the_feed_count_is_registry_derived():
    """The anti-stale lesson (LC-02/T15): the feed's count is DECLARED
    tuple arithmetic, never a literal a future addition stales.

    FALSIFIED IF a declared sense vanishes (the arithmetic drops below
    the declared sum), a declared ``EXTRA_SENSES`` name has no row (the
    subset check fails), or an undeclared row sneaks in (the arithmetic
    rises above the declared sum — the remainder stays exactly
    ``FEED_SOURCE_DEVICES``).
    """
    assert (len(symbiosis.INSTRUMENT_FEED)
            == symbiosis.FEED_SOURCE_DEVICES + len(symbiosis.EXTRA_SENSES))
    assert set(symbiosis.EXTRA_SENSES) <= set(symbiosis.INSTRUMENT_FEED)
    assert (len(set(symbiosis.INSTRUMENT_FEED) - set(symbiosis.EXTRA_SENSES))
            == symbiosis.FEED_SOURCE_DEVICES)


def test_mesh_adoption_mineral_rows_are_declared_senses():
    """LC-02: the three MELDOID senses are DECLARED rows of the feed —
    the symbiotic layer hears the meldoid mesh (the mesh coherence), the
    adoption census (the trained junctions) and the mineral balance (the
    gram ledger)."""
    for key, targets in (("mesh_coherence", ("the meldoid mesh",)),
                         ("adoption_census", ("the trained junctions",)),
                         ("mineral_balance", ("gram ledger",))):
        row = symbiosis.INSTRUMENT_FEED[key]
        assert row["targets"] == targets and row["techniques"]


def test_the_meldoid_rows_carry_the_full_row_schema():
    """Row-schema parity: a new sense is a FULL row — every key the
    existing device senses carry, never a half-row (Law 171: a half row
    is an invented silence)."""
    schema = frozenset(symbiosis.INSTRUMENT_FEED["ekg"])
    for key in symbiosis.EXTRA_SENSES:
        assert frozenset(symbiosis.INSTRUMENT_FEED[key]) == schema, key


def test_the_meldoid_bond_guard_raises_not_strippable():
    """The meldoid drift guard RAISES — a bare ``assert`` is strippable
    under ``python -O``/``PYTHONOPTIMIZE`` and would let the module import
    silently with a drifted FIELD_CASTE (the exact silent drift the bond
    forbids, Law 171). Pinned against the guard's LOGIC directly (a
    cross-module reload would rebind every importer's cached bindings —
    this is the cheap, honest pin)."""
    with pytest.raises(ImportError) as exc:
        symbiosis._require_meldoid_techniques(
            ("pattern_hold", "channel_recoherence"))
    assert "drifted" in str(exc.value) and "Law 171" in str(exc.value)
    # the LIVE registry passes (the import-time call already proved it)
    from phibed.meldoids import castes as meldoid_castes  # noqa: PLC0415
    symbiosis._require_meldoid_techniques(meldoid_castes.FIELD_CASTE)


# ---------------------------------------------------------------------------
# B. connection 1: the two-instrument corroboration quorum
# ---------------------------------------------------------------------------
def test_two_instruments_agreeing_release(book):
    r = symbiosis.corroborate(
        [{"instrument": "monitor", "structure": "heart"},
         {"instrument": "ekg", "structure": "heart"}], book)
    assert r["ok"] is True and r["refused"] is False
    assert r["released"] is True
    assert r["n_instruments"] == 2 and r["n_aye"] == 2
    assert r["phi_locked"] is True
    assert r["agreement_coherence"] >= C_CRIT  # computed, not asserted
    assert r["floor"] == PHI_INV
    assert r["votes"][0]["feed"]["techniques"] == ("ride_read", "ping_listen")


def test_one_instrument_releases_alone_never(book):
    r = symbiosis.corroborate(
        [{"instrument": "monitor", "structure": "heart"}], book)
    assert r["refused"] is True and r["released"] is False
    assert r["refusal_code"] == symbiosis.R2_RELEASE_NO_CORROBORATION_REFUSED


def test_the_same_instrument_twice_is_one_instrument(book):
    r = symbiosis.corroborate(
        [{"instrument": "monitor", "structure": "heart"},
         {"instrument": "monitor", "structure": "heart"}], book)
    assert r["refused"] is True


def test_an_unknown_instrument_is_refused(book):
    r = symbiosis.corroborate(
        [{"instrument": "monitor", "structure": "heart"},
         {"instrument": "magic_wand", "structure": "heart"}], book)
    assert r["refused"] is True
    assert (r["refusal_code"]
            == symbiosis.R2_RELEASE_UNKNOWN_INSTRUMENT_REFUSED)
    assert r["instruments"] == list(symbiosis.INSTRUMENTS)


def test_a_dissent_refuses_the_release(book):
    r = symbiosis.corroborate(
        [{"instrument": "monitor", "structure": "heart"},
         {"instrument": "ekg", "structure": "heart", "nay": True}], book)
    assert r["refused"] is True
    assert r["dissenters"] == ["ekg"]


def test_disagreeing_addresses_refuse(book):
    r = symbiosis.corroborate(
        [{"instrument": "monitor", "structure": "heart"},
         {"instrument": "ekg", "structure": "brain"}], book)
    assert r["refused"] is True
    assert r["rungs"] == {"monitor": 5, "ekg": 4}


# ---------------------------------------------------------------------------
# C. connection 2: the atlas as the treatment planner
# ---------------------------------------------------------------------------
def test_the_atlas_plans_heart_to_the_wall_module(book):
    p = symbiosis.plan("heart", "wall_remodeling", book)
    assert p["ok"] is True and p["refused"] is False
    assert p["address"]["rung"] == 5
    assert p["tissue_class"] == "rhythmic"
    assert p["family"] == TISSUE_FAMILY["rhythmic"] == "heart"
    assert p["module"] == "wall_remodeling"
    assert p["protocol"]  # the module names the protocol
    assert p["law_id"]
    assert p["address"]["invariant_hz"] > 0.0


def test_an_unknown_structure_is_refused(book):
    p = symbiosis.plan("not a structure", "wall_remodeling", book)
    assert p["refused"] is True
    assert p["refusal_code"] == symbiosis.R2_RELEASE_NO_ADDRESS_REFUSED
    assert p["atlas_refusal_code"]


def test_a_module_that_does_not_treat_the_rung_is_refused(book):
    p = symbiosis.plan("femur", "wall_remodeling", book)
    assert p["refused"] is True
    assert p["refusal_code"] == symbiosis.R2_RELEASE_MODULE_RUNG_REFUSED


def test_an_unknown_module_is_refused(book):
    p = symbiosis.plan("heart", "not_a_module", book)
    assert p["refused"] is True
    assert p["refusal_code"] == symbiosis.R2_RELEASE_NO_MODULE_REFUSED
    assert "wall_remodeling" in p["refusal_reason"]


def test_a_tissue_class_with_no_family_is_refused(book):
    """A GUARD test, not a physics test: the atlas stub exists only to
    drive the no-family refusal path."""
    class StubBook:
        ok = True
        problems: list = []

        def address_of(self, name, coherence=None):
            return {"ok": True, "refused": False, "rung": 5, "digit": 9,
                    "digit_nominal": 9, "variant": "a", "tissue_class":
                    "magnetic", "rung_hz": 1.0, "invariant_hz": 1.0,
                    "structure": {"concept_id": "X", "name": name}}
    p = symbiosis.plan("anything", "wall_remodeling", StubBook())
    assert p["refused"] is True
    assert p["refusal_code"] == symbiosis.R2_RELEASE_NO_FAMILY_REFUSED


# ---------------------------------------------------------------------------
# D. connection 3: the rehearsal before the seal
# ---------------------------------------------------------------------------
def test_the_dry_run_passes_the_full_gate(book):
    mod = advanced.MODULES["wall_remodeling"]
    v = symbiosis.rehearse_release(mod, "heart", 5, book, n_cycles=3)
    assert v.get("refused") is not True
    assert v["all_checks_ok"] is True
    assert v["checks"] == {"resolve": True, "anatomy": True,
                           "physics": True, "effect": True}
    assert v["stage"] == "rehearse"
    assert v["program_id"]


def test_the_dry_run_is_woven_not_typed(book):
    mod = advanced.MODULES["wall_remodeling"]
    v = symbiosis.rehearse_release(mod, "heart", 5, book, n_cycles=3)
    step = v["steps"][0]
    exp = step  # the program's step is carried in the rehearsal's steps
    assert exp["detail"]["coherence_before"] == pytest.approx(
        max(advanced.module_binding(mod)["field_carried"][5], PHI_INV))
    # the after is the Law-206 closed form of the floored before
    assert exp["detail"]["closed_form_after"] == pytest.approx(
        exp["detail"]["coherence_after"])
    assert exp["detail"]["lawful_outcome"] == "restore"


def test_the_dry_run_fails_on_an_unresolvable_structure(book):
    mod = advanced.MODULES["wall_remodeling"]
    v = symbiosis.rehearse_release(mod, "not a structure", 5, book)
    assert v["refused"] is True
    assert v["refusal_code"]


# ---------------------------------------------------------------------------
# E1. the domains (the family's own line, held by the gate too)
# ---------------------------------------------------------------------------
def test_the_release_refuses_an_out_of_domain_kappa(book):
    for bad in (5.0, -1.0):
        r = symbiosis.release("heart", ["monitor", "ekg"], "wall_remodeling",
                              kappa=bad, atlas=book)
        assert r["refused"] is True and r["released"] is False
        assert (r["refusal_code"]
                == symbiosis.R2_RELEASE_KAPPA_RANGE_REFUSED), bad


def test_the_release_refuses_non_positive_cycles(book):
    for bad in (-5, 0):
        r = symbiosis.release("heart", ["monitor", "ekg"], "wall_remodeling",
                              n_cycles=bad, atlas=book)
        assert r["refused"] is True and r["released"] is False
        assert r["refusal_code"] == symbiosis.R2_RELEASE_CYCLES_REFUSED, bad


def test_the_distinct_instrument_count(book):
    r = symbiosis.corroborate(
        [{"instrument": "monitor", "structure": "heart"},
         {"instrument": "ekg", "structure": "heart"},
         {"instrument": "monitor", "structure": "heart"}], book)
    assert r["ok"] is True
    assert r["n_instruments"] == 2  # the DISTINCT count


# ---------------------------------------------------------------------------
# E. the gate end to end
# ---------------------------------------------------------------------------
def test_the_gate_releases_end_to_end(book):
    r = symbiosis.release("heart", ["monitor", "ekg"], "wall_remodeling",
                          n_cycles=3, atlas=book)
    assert r["ok"] is True and r["refused"] is False
    assert r["released"] is True
    assert r["module"] == "wall_remodeling" and r["rung"] == 5
    assert r["corroboration"]["phi_locked"] is True
    assert r["plan"]["family"] == "heart"
    assert r["rehearsal"]["all_checks_ok"] is True
    assert r["protocol"]


def test_the_gate_refuses_at_each_stage(book):
    # the corroboration stage
    r1 = symbiosis.release("heart", ["monitor"], "wall_remodeling",
                           atlas=book)
    assert r1["refused"] is True and r1["stage"] == "corroborate"
    # the plan stage
    r2 = symbiosis.release("femur", ["xray", "mri"], "wall_remodeling",
                           atlas=book)
    assert r2["refused"] is True and r2["stage"] == "plan"
    # the dissent
    r3 = symbiosis.release("heart", ["monitor", "ekg"], "wall_remodeling",
                           dissent=["ekg"], atlas=book)
    assert r3["refused"] is True and r3["stage"] == "corroborate"


def test_the_gate_does_not_treat(book):
    r = symbiosis.release("heart", ["monitor", "ekg"], "wall_remodeling",
                          n_cycles=3, atlas=book)
    # the gate RELEASES; the packet names the module + the protocol; the
    # family command TREATS (no heal field in the packet)
    assert "heal" not in r
    assert r["protocol"] == advanced.MODULES["wall_remodeling"].protocol


# ---------------------------------------------------------------------------
# F. the CLI
# ---------------------------------------------------------------------------
@pytest.fixture()
def cli(tmp_path: Path) -> PhibedCLI:
    return PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                     chain_dir=tmp_path / "sessions",
                     report_dir=tmp_path / "reports")


def test_release_is_on_the_cli_surface():
    assert "release" in COMMANDS


def test_the_release_command_releases_and_seals(cli):
    r = cli.command(["release", "--structure", "heart",
                     "--instruments", "monitor,ekg",
                     "--module", "wall_remodeling", "--cycles", "3"])
    assert "error" not in r, r
    assert r["mode"] == "RELEASE"
    assert r["release"]["released"] is True
    assert r["receipt"]["input_sha256"] == cli.wav_sha
    last = cli.chain.last()
    assert last["report"]["kind"] == "treatment-release"
    assert last["report"]["law"] == symbiosis._RELEASE_LAW
    assert last["model"]["physics"] == "classical"


def test_the_release_command_refuses_are_sealed(cli):
    # one instrument alone
    r1 = cli.command(["release", "--structure", "heart",
                      "--instruments", "monitor",
                      "--module", "wall_remodeling"])
    assert r1["mode"] == "REFUSED"
    assert r1["receipt"]["seq"] is not None
    assert r1["receipt"]["input_sha256"] == cli.wav_sha
    # a dissent
    r2 = cli.command(["release", "--structure", "heart",
                      "--instruments", "monitor,ekg",
                      "--module", "wall_remodeling", "--nay", "ekg"])
    assert r2["mode"] == "REFUSED"
    # the wrong rung
    r3 = cli.command(["release", "--structure", "femur",
                      "--instruments", "xray,mri",
                      "--module", "wall_remodeling"])
    assert r3["mode"] == "REFUSED"
    codes = [c["report"]["refusal"]["code"]
             for c in reports_progress_read(cli.chain.path)
             if c["report"].get("refusal")]
    assert len(codes) == 3 and all(
        c.startswith("R2_RELEASE") for c in codes), codes
