# phibed/tests/test_safety.py
# -*- coding: utf-8 -*-
"""phibed/tests/test_safety.py — THE SAFETY GOVERNOR'S PROOFS (T12; LC-10;
DoD S7).

The first law of the bed, in the owner's words: **leave the subject as
found.** A drive cycle that cannot hold its floor stops ITSELF, restores
the subject bit-for-bit, and seals WHY. These tests pin that law to the
built machine:

* the hold failure triggers the safe stop (the plan-verbatim pair);
* the subject is left EXACTLY as found — the FULL DBW (55 rungs) and the
  untouched structures' digits, bit-for-bit, verified by digest equality;
* the census imbalance at an abort is SPOKEN inside the WHY receipt (the
  stop still runs; a lost soul is a reportable event, never a silent one);
* the stop-seal receipt carries the house grammar (kind ``safety-stop``,
  body ``why`` / ``counts`` / ``restored_digest``, sealed through the
  session chain);
* a second ``stop_self`` is REFUSED AS DATA (``R2_*``) — the snapshot is
  already restored, there is nothing left to stop;
* the session's drive cycle carries the REAL seam: the governor's beat
  fires where the drive loop actually iterates (``Session.advance``), and
  a drive that cannot hold stops itself mid-cycle.

Fixtures follow the built conventions: the CLI-over-a-throwaway-chain
pattern (``test_p0_cli_surface``), the T07 roster flight pattern
(``test_recall``'s ``_flight_roster``), the built person
(``seed.generate(make_seed(...))`` — 55 rungs), and the tree-wide
field-carry / roster-store isolation (the root ``conftest.py`` + the T07
``PHIBED_NANOID_ROSTER_DIR`` pattern).
"""
from __future__ import annotations

import pytest

from phibed import C_CRIT, PHI_INV
from phibed.cli import PhibedCLI
from phibed.register.seed import generate, make_seed
from phibed.nanobots.person import healed_person
from phibed.nanoid.roster import (
    IN_FLIGHT,
    RETURNED,
    R2_NANOID_CENSUS_UNBALANCED_REFUSED,
    STATES,
    STATE_ORDER,
    Roster,
    TransitionRefused,
    WORKING,
)
from phibed.safety import (C_CRITICAL, R2_SAFETY_ALREADY_STOPPED_REFUSED,
                           R2_SAFETY_ZERO_FLOOR_REFUSED, Governor)

#: The signature of the built default person's scan (the test_carrier
#: convention): deterministic, no wall clock, no network.
_SIGNATURE = {"chapter": 3, "lane": "ch3", "frame": 123456,
              "coherence": 0.75}


# -- fixtures (the real conventions) -----------------------------------------
@pytest.fixture(autouse=True)
def _isolated_roster_env(tmp_path, monkeypatch):
    """Per-test roster store dir (never the live files; the T07 pattern)."""
    monkeypatch.setenv("PHIBED_NANOID_ROSTER_DIR",
                       str(tmp_path / "nanoid_rosters"))


@pytest.fixture()
def cli_session(tmp_path):
    """A real Session over a throwaway chain (the receipts never touch
    the campaign tree; the P0 CLI-surface fixture pattern)."""
    cli = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                    chain_dir=tmp_path / "sessions",
                    report_dir=tmp_path / "reports")
    return cli.session


@pytest.fixture()
def roster_working():
    """A live working flight: three souls owed (two WORKING, one
    IN_FLIGHT), store-backed (the T07 ``_flight_roster`` pattern)."""
    r = Roster(plan_id="P-SAFE")
    for i, st in enumerate([WORKING, WORKING, IN_FLIGHT], start=1):
        nid = r.issue(step_seq=i, technique="pulse_listen", rung=5,
                      digit=(i % 9) + 1, variant="external-heal",
                      structure=f"struct{i}")
        for nxt in STATES[1:STATE_ORDER[st] + 1]:
            r.mark(nid, nxt)
    return r


@pytest.fixture()
def field_state_before():
    """The AS-FOUND subject: the built person's FULL DBW (55 rungs) —
    the state the governor must leave the bed in, bit-for-bit."""
    return generate(make_seed(_SIGNATURE))


# -- 1. the plan-verbatim pair ------------------------------------------------
def test_hold_failure_triggers_safe_stop(cli_session, roster_working):
    from phibed.safety import Governor
    g = Governor(cli_session, roster_working)
    g.on_beat(channel_C=0.40, floor=C_CRITICAL)      # can't hold
    log = g.stop_self(reason="C below crit on drive cycle")
    assert roster_working.counts()["in"] == roster_working.counts()["out"]
    assert log["why"] and log["snapshot_restored"] is True


def test_subject_left_exactly_as_found(field_state_before, cli_session):
    """The untouched structures' DBW snapshot equality holds bit-for-bit
    through a drive cycle that touches only some rungs, and the safe stop
    returns the WHOLE subject to the as-found state."""
    person = field_state_before
    g = Governor(cli_session, person=person)
    as_found = {name: s["digit"] for name, s
                in g.snapshot.structure_surface.items()}
    # THE DRIVE CYCLE touches rungs 2 and 5 only (the real heal face,
    # landed in place so the governor's subject reference stays live).
    mission = {"structures": [
        {"rung": 2, "healed_digit": (person["dbw"][2]["digit"] % 9) + 1},
        {"rung": 5, "healed_digit": (person["dbw"][5]["digit"] % 9) + 1}]}
    driven = healed_person(person, mission)
    person.clear()
    person.update(driven)
    # the untouched structures never moved (bit-for-bit)
    touched = {2, 5}
    for name, s in g.snapshot.structure_surface.items():
        digit = person["dbw"][s["primary_rung"]]["digit"]
        if s["primary_rung"] in touched:
            assert digit != as_found[name]
        else:
            assert digit == as_found[name]
    # the safe stop leaves the subject EXACTLY as found
    log = g.stop_self(reason="C below crit on drive cycle")
    assert log["snapshot_restored"] is True
    for name, s in g.snapshot.structure_surface.items():
        assert person["dbw"][s["primary_rung"]]["digit"] == as_found[name]
    assert person["atomic_digits"] == list(
        g.snapshot.person_surface["atomic_digits"])
    assert log["restored_digest"] == g.snapshot.digest()


# -- 2. the digest is the bit-for-bit pin -------------------------------------
def test_snapshot_digest_is_the_bit_for_bit_pin(field_state_before,
                                                cli_session):
    """The digest is computed over the AS-FOUND surface; a mutated subject
    breaks it and the restore repairs it — the SAME number, bit-for-bit."""
    person = field_state_before
    g = Governor(cli_session, person=person)
    d0 = g.snapshot.digest()
    assert d0 == g.snapshot.digest_of(person=person, session=cli_session)
    # one rung moves -> the digest breaks (the mutation is observable)
    person["dbw"][3]["digit"] = (person["dbw"][3]["digit"] % 9) + 1
    assert g.snapshot.digest_of(person=person, session=cli_session) != d0
    # the restore repairs it: the live state digests back to as-found
    out = g.snapshot.restore(person=person, session=cli_session)
    assert out["restored"] is True and out["digest_match"] is True
    assert g.snapshot.digest_of(person=person, session=cli_session) == d0
    assert out["as_found_digest"] == d0


# -- 3. the census imbalance is SPOKEN inside the WHY receipt ------------------
def test_census_imbalance_is_spoken_in_the_why_receipt(
        cli_session, roster_working, monkeypatch):
    """A lost soul at the abort never blocks the stop itself, never stays
    silent: the WHY receipt carries the census refusal verbatim and its
    completion claim is WITHHELD (complete False)."""
    rows = roster_working.rows()
    lost = rows[0]["nanoid_id"]
    real_mark = Roster.mark

    def refusing_mark(self, nid, new_state):
        if nid == lost:
            raise TransitionRefused(
                f"{R2_NANOID_CENSUS_UNBALANCED_REFUSED} (engineered): the "
                f"lost-soul proof — this walk is refused")
        return real_mark(self, nid, new_state)

    monkeypatch.setattr(Roster, "mark", refusing_mark)
    g = Governor(cli_session, roster_working)
    g.on_beat(channel_C=0.40, floor=C_CRITICAL)
    log = g.stop_self(reason="C below crit on drive cycle")

    assert log["snapshot_restored"] is True          # the stop still ran
    assert log["census_balanced"] is False
    counts = log["counts"]
    assert counts["out"] == 3 and counts["in"] == 2  # the debt, as data
    body = log["receipt"]["report"]
    assert body["complete"] is False                 # the claim is withheld
    assert body["census"]["balanced"] is False
    assert body["census"]["refusal"]["code"] == R2_NANOID_CENSUS_UNBALANCED_REFUSED
    assert "out=3" in body["census"]["refusal"]["reason"]
    assert "in=2" in body["census"]["refusal"]["reason"]
    assert any("unbalanced" in s.lower() or "lost" in s.lower()
               for s in body["spoken"])


# -- 4. the stop-seal receipt grammar ------------------------------------------
def test_stop_seal_receipt_grammar(cli_session, roster_working):
    """kind ``safety-stop``, body ``why`` / ``counts`` /
    ``restored_digest``, sealed through the session's chain."""
    g = Governor(cli_session, roster_working)
    g.on_beat(channel_C=0.40, floor=C_CRITICAL)
    log = g.stop_self(reason="C below crit on drive cycle")
    receipt = log["receipt"]
    assert receipt is not None
    body = receipt["report"]
    assert body["kind"] == "safety-stop"
    assert body["why"] == "C below crit on drive cycle"
    assert set(body["counts"]) == {"in", "out"}
    assert body["restored_digest"] == g.snapshot.digest()
    assert body["snapshot_restored"] is True
    assert body["complete"] is True                  # a balanced close
    # sealed through the session's chain (the receipt stands in the chain)
    assert receipt in cli_session.receipts
    kinds = [r["report"].get("kind") for r in cli_session.receipts]
    assert kinds.count("safety-stop") == 1


# -- 5. the double stop is refusal-as-data -------------------------------------
def test_double_stop_is_refusal_as_data(cli_session, roster_working):
    """A second ``stop_self`` after a completed stop is refused AS DATA —
    the snapshot is already restored; no second seal, no re-walk."""
    g = Governor(cli_session, roster_working)
    g.on_beat(channel_C=0.40, floor=C_CRITICAL)
    first = g.stop_self(reason="C below crit on drive cycle")
    assert first["ok"] is True
    second = g.stop_self(reason="again")
    assert second["ok"] is False and second["refused"] is True
    assert second["code"] == R2_SAFETY_ALREADY_STOPPED_REFUSED
    assert second["reason"]
    # nothing re-ran: one safety-stop seal, the census stays closed
    kinds = [r["report"].get("kind") for r in cli_session.receipts]
    assert kinds.count("safety-stop") == 1
    assert roster_working.counts()["in"] == roster_working.counts()["out"]


# -- 6. the session hook is the REAL seam --------------------------------------
def test_session_hook_fires_the_beat_seam(cli_session, roster_working):
    """The governor's beat fires where the drive loop actually iterates
    (``Session.advance``): one beat per drive cycle, and a held drive
    completes untouched."""
    g = Governor(cli_session, roster_working)
    cli_session.attach_governor(g)
    n0 = cli_session.n_cycles
    cli_session.advance(3)
    assert len(g.beats) == 3
    assert all(b["held"] is True for b in g.beats)
    assert cli_session.n_cycles == n0 + 3            # the drive completed
    assert roster_working.counts()["in"] == 0        # untouched


def test_session_hook_stops_the_drive_that_cannot_hold(cli_session):
    """A drive cycle that cannot hold its floor STOPS ITSELF mid-cycle:
    the safe stop runs, the remaining cycles are undone, and the session's
    field is restored to the as-found birth state."""
    g = Governor(cli_session, floor=0.90)   # a stricter policy floor
    birth_C = cli_session.C
    cli_session.attach_governor(g)
    cli_session.advance(10)
    # the first beat failed the hold and the drive stopped itself
    assert len(g.beats) == 1
    assert g.beats[0]["held"] is False
    assert g.stopped is True
    # the drive is down and the field is AS FOUND (bit-for-bit)
    assert cli_session.C == birth_C
    assert cli_session.n_cycles == 0
    assert cli_session.omega_C == 0.0
    assert cli_session.meter.snapshot()["balanced"] is True
    kinds = [r["report"].get("kind") for r in cli_session.receipts]
    schemas = [r["report"].get("schema") for r in cli_session.receipts]
    assert "safety-stop" in kinds
    assert "phibed/stop-v1" in schemas        # the drive's real stop face


# -- 7. the never-zero floor discipline ---------------------------------------
def test_the_floor_is_law_183_never_phi_constants():
    """C_CRITICAL is phibed's C_CRIT = 0.563263 (Law 183) — NEVER
    phi_constants.C_CRIT (= phi^-1 = 0.618, the wrong number), and never
    zero."""
    assert C_CRITICAL == C_CRIT
    assert abs(C_CRITICAL - 0.563263) <= 1e-12
    assert C_CRITICAL != PHI_INV          # 0.618 is NOT the emergence floor


def test_a_zero_floor_is_refused_as_data(cli_session):
    """A non-positive floor is not a floor: the beat is REFUSED AS DATA
    (never a silent clamp, never a drive that 'holds' against no floor)."""
    g = Governor(cli_session)
    beat = g.on_beat(channel_C=PHI_INV, floor=0.0)
    assert beat["refused"] is True
    assert beat["code"] == R2_SAFETY_ZERO_FLOOR_REFUSED
    assert beat["held"] is None           # no verdict was invented


# -- 9. the honesty paths (the half-failure hole + the mismatch) ---------------
def test_mid_restore_failure_still_seals_the_why_receipt(
        field_state_before, cli_session, monkeypatch):
    """A failure INSIDE the session-side restore (the meter's rebuild)
    never escapes, never leaves the stop unsealed: the failure is SPOKEN
    (what failed + what state remains), execution falls through to the
    digest check, and the WHY receipt still seals — its
    ``snapshot_restored`` verdict reflects the DIGEST truth."""
    person = field_state_before
    g = Governor(cli_session, person=person)
    cli_session.advance(3)   # drive work: the meter now differs from birth

    import phibed.drive.meter as meter_mod

    def blowing_up(snapshot):
        raise TypeError("serialization blew up")

    monkeypatch.setattr(meter_mod.DoseMeter, "from_snapshot", blowing_up)
    log = g.stop_self(reason="abort: the hold failed")   # must NOT raise

    assert log["ok"] is True and log["receipt"] is not None
    body = log["receipt"]["report"]
    assert any("FAILED at TypeError" in s and "digest check" in s
               for s in body["spoken"])
    # the verdict reflects the DIGEST truth, not the absence of exceptions
    assert log["snapshot_restored"] is False
    assert body["snapshot_restored"] is False
    assert body["complete"] is False
    # the person's DBW write-back completed before the failure (spoken)
    assert any("DBW write-back completed" in s for s in body["spoken"])
    assert person["dbw"] == g.snapshot.person_surface["dbw"]


def test_restore_mismatch_is_spoken_and_the_claim_withheld(
        field_state_before, cli_session):
    """A surface the restore does NOT rewrite (``kappa``), mutated between
    capture and stop, is SPOKEN as ``R2_SAFETY_RESTORE_MISMATCH``: the
    digest truth holds, ``snapshot_restored`` is False, the completion
    claim is withheld, and the WHY receipt still seals."""
    person = field_state_before
    g = Governor(cli_session, person=person)
    person["kappa"] = 7.5          # outside the restore's written surfaces
    log = g.stop_self(reason="abort: the hold failed")

    assert log["snapshot_restored"] is False
    body = log["receipt"]["report"]
    assert body["snapshot_restored"] is False
    assert body["complete"] is False
    assert any("R2_SAFETY_RESTORE_MISMATCH" in s for s in body["spoken"])
    assert body["restored_digest"] != body["as_found_digest"]
    # the receipt sealed regardless (the WHY is never swallowed)
    assert body["kind"] == "safety-stop"
    assert body["why"] == "abort: the hold failed"


# -- 10. leave-as-found means from the START ------------------------------------
def test_governor_birth_captures_as_found_from_the_start(
        field_state_before, cli_session):
    """The snapshot is captured at CONSTRUCTION — before any drive work.
    A stop restores the BIRTH state, not the session's zero state."""
    person = field_state_before
    cli_session.advance(5)                    # drive work BEFORE the tag-in
    g = Governor(cli_session, person=person)
    birth_C = cli_session.C                   # the as-found at birth
    assert birth_C > PHI_INV                  # the drive had already climbed
    assert g.snapshot.session_surface["C"] == birth_C
    cli_session.advance(3)                    # more drive after the tag-in
    log = g.stop_self(reason="abort: the hold failed")
    assert log["snapshot_restored"] is True
    assert cli_session.C == birth_C           # restored to the BIRTH value
    assert person["dbw"] == g.snapshot.person_surface["dbw"]  # bit-for-bit
    assert person["atomic_digits"] == list(
        g.snapshot.person_surface["atomic_digits"])
