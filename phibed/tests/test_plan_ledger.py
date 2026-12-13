# phibed/tests/test_plan_ledger.py
# -*- coding: utf-8 -*-
"""The PLAN-OF-RECORD LEDGER (T06; LC-08; DoD Stage 3) — the proving tests.

The owner's Stage-3 law, verbatim intent: NOTHING touches the subject until
a plan is SEALED. The PlanOfRecord is the immutable, chain-sealed contract of
the session — technique/rung/digit/structure/target_state per step, bound to
the map it was planned against. Dispatch WITHOUT a sealed plan is refused
(``R2_PLAN_MISSING_REFUSED``, sealed, AS DATA — the bed never improvises on
a body); the wall law: no issuance without a sealed plan. After dispatch the
plan is the ruler the deed is measured against (PENDING/DONE/DRIFT per step,
``plan_vs_done`` — the ruler T10/T11 measure with). Map drift is DATA, spoken
never refused (plans may outlive a map refresh; the live sha rides every
per-step receipt).

TESTS (the task's coverage list, adapted to the house furniture):

  1. ordering contract — the plan is sealed BEFORE dispatch: every dispatch
     receipt's seq > the plan-of-record receipt's seq;
  2. dispatch without a plan → ok False + R2_PLAN_MISSING_REFUSED, the
     refusal SEALED on the chain (returned as data, never raised);
  3. the record is IMMUTABLE (mutation raises; birth copies defend) and the
     plan_id is CONTENT-ADDRESSED (same steps → same id; one step changed →
     a different id; no wall-clock in the id — the LC-17 lesson);
  4. an unlawful step (a disk-corrupted digit 0) refuses the WHOLE dispatch
     pre-flight — nothing issued, the roster lane holds its breath, the
     roster's own zero-digit speech (R2_NANOID_ZERO_REFUSED) rides the
     refusal (SINGLE-SOURCED through the roster gate, never re-spelled);
  5. sealing against a map that is not loaded → R2_PLAN_MAP_UNLOADED_REFUSED
     (the bed does not plan against ghosts: no map at all, and a ghost ref);
  6. a stale live map at dispatch → R2_MAP_STALE_REFUSED through the T04
     watchdog wall (``Watchdog.assert_live_for_dispatch`` — the aged-tick
     recipe, never a bespoke staleness check), nothing issued;
  7. map drift is SPOKEN DATA: seal against map A, refresh to map B →
     ``map_drift`` {plan_sha, live_sha, spoken} rides the result, the
     dispatch PROCEEDS, and every per-step receipt carries the LIVE sha;
  8. the happy path (offline air): per-step nanoid ISSUED then marked
     IN_FLIGHT, the opaque rider {directive, packet_sha256} on each row, a
     [MEASURED]-graded loopback air row per step, dispatch receipts sealed,
     and the census SPOKEN unbalanced-and-open (they are in flight — T11's
     recall closes the working set, never the dispatch);
  9. plan_vs_done: the PENDING / DONE / DRIFT triad (pure comparator — a
     well-formed receipt is DONE, a mismatched payload is DRIFT naming the
     drifted field, a missing receipt is PENDING);
 10. persistence roundtrip: a plan sealed by one CLI dispatches from a
     FRESH CLI (the registry survives reload off disk); an unknown id is
     still refused after the reload.

ENV ISOLATION (the house rules): the plan-ledger store, the session-map
store, the nanoid-roster store and the baseline registry all point at
per-test tmp dirs; the receipt chain is a per-test temp file; NO test opens
a socket — the air rides the declared-rehearsal loopback.
"""
from __future__ import annotations

import json
import re
from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from phibed.plan_ledger import (
    R2_PLAN_DISPATCH_INTERRUPTED_REFUSED,
    R2_PLAN_MAP_UNLOADED_REFUSED,
    R2_PLAN_MISSING_REFUSED,
    R2_PLAN_REGISTRY_UNWRITABLE_REFUSED,
    R2_PLAN_STEP_UNLAWFUL_REFUSED,
    PlanLedger,
    PlanOfRecord,
    plan_vs_done,
)
from phibed.session_map import LIVE_BUDGET_S

CODE_R2_MAP_STALE = "R2_MAP_STALE_REFUSED"


# ---------------------------------------------------------------------------
# The fixtures + builders (the T07/T04 test furniture patterns)
# ---------------------------------------------------------------------------
@pytest.fixture(autouse=True)
def _isolated_plan_env(tmp_path, monkeypatch):
    """Per-test store dirs + an isolated chain — the live campaign files are
    never touched (the test_session_map / test_nanoid_roster pattern)."""
    monkeypatch.setenv("PHIBED_PLAN_LEDGER_DIR",
                       str(tmp_path / "plan_ledger"))
    monkeypatch.setenv("PHIBED_SESSION_MAP_DIR",
                       str(tmp_path / "session_map"))
    monkeypatch.setenv("PHIBED_NANOID_ROSTER_DIR",
                       str(tmp_path / "nanoid_rosters"))
    monkeypatch.setenv("PHIBED_BASELINE_STORE",
                       str(tmp_path / "baselines.json"))
    monkeypatch.delenv("PHIBED_CSI_FILE", raising=False)


@pytest.fixture()
def cli(tmp_path):
    """A CLI over a throwaway chain (the reports/test_cli_wiring pattern)."""
    from phibed.cli import PhibedCLI
    return PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                     chain_dir=tmp_path / "sessions",
                     report_dir=tmp_path / "reports")


def _room_dict(**overrides) -> dict:
    """A minimal-but-real room half (the test_session_map pattern)."""
    room = {
        "kappa": 0.0,  # the Law-0030 classical limit — a CONTROL, not a reading
        "boundaries": {"bounded": True, "first_tap_m": 14.9896229,
                       "last_tap_m": 22.4844344, "delay_spread_m": 7.4948114},
        "coherence_transport": {
            "law": "Law 189", "n_reflectors": 2,
            "reflectors": [
                {"tap": 2, "range_m": 14.9896229, "power": 1.0,
                 "law189_fidelity": 0.29, "coherence": 0.29},
                {"tap": 3, "range_m": 22.4844344, "power": 0.6,
                 "law189_fidelity": 0.20, "coherence": 0.12},
            ],
        },
        "detected": {"count": 0, "sources": []},
        "declaration": "the room map is the coherence ledger (Law 189)",
    }
    room.update(overrides)
    return room


def _body_dict(**overrides) -> dict:
    """A minimal-but-real body half (the test_session_map pattern)."""
    body = {
        "schema": "phibed/session-map-body-v1",
        "n_structures": 1,
        "structures": [
            {"name": "heart", "concept_id": "FMA7088", "primary_rung": 5,
             "rung_coherence": 0.75},
        ],
    }
    body.update(overrides)
    return body


def _save_map(suffix: str, *, tick: float, created_ts: float | None = None,
              room: dict | None = None) -> "object":
    """Store ONE joint session map under the (env-isolated) map store as
    ``session_map_<suffix>.json`` — the suffix orders the store lexicograph-
    ically, so ``_002`` is the NEWER/current map and ``_001`` the sealed
    ancestor (deterministic, no clocks in the test)."""
    from phibed import session_map as sm_mod
    sm = sm_mod.SessionMap(room=room or _room_dict(), body=_body_dict(),
                           roster=["operator"],
                           created_ts=(created_ts if created_ts is not None
                                       else tick),
                           tick=tick)
    sm_mod.store_dir().mkdir(parents=True, exist_ok=True)
    sm.save(sm_mod.store_dir() / f"session_map_{suffix}.json")
    return sm


def _sketch_steps(**overrides) -> list[dict]:
    """The plan sketch's step grammar, verbatim."""
    step = {"seq": 1, "technique": "ping_listen", "rung": 5, "digit": 4,
            "structure": "heart", "target_state": "heal_to_0.95"}
    step.update(overrides)
    return [step]


def _por(map_sha: str, steps=None) -> PlanOfRecord:
    return PlanOfRecord(steps=steps or _sketch_steps(), map_ref=map_sha)


def _chain_kinds(chain_path) -> list[str]:
    """Every sealed receipt's report identity, in chain order (read from
    the file, never trusted from a return dict). Refusal receipts speak
    their ``schema`` (phibed/refusal-v1) instead of a ``kind`` — both
    identities count."""
    out = []
    for line in Path(chain_path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            report = json.loads(line).get("report") or {}
            out.append(report.get("kind") or report.get("schema"))
    return out


def _registry_paths() -> list[Path]:
    """The plan-ledger store's record files (env-isolated)."""
    from phibed.plan_ledger import store_dir
    return sorted(Path(store_dir()).glob("plan_*.json"))


# ---------------------------------------------------------------------------
# 1. the ordering contract: the plan precedes the deed
# ---------------------------------------------------------------------------
def test_plan_sealed_before_dispatch_orders_the_chain(cli):
    """Seal first, dispatch second: every dispatch receipt's seq is strictly
    greater than the plan-of-record receipt's seq — the plan precedes the
    deed ON THE CHAIN (DoD Stage 3), never merely in wall-clock fiction."""
    sha_A = _save_map("001", tick=1000.0).sha256
    por = _por(sha_A)
    rcpt = cli.seal_plan(por)
    # the sealed receipt IS a plan-of-record receipt carrying its seq
    assert rcpt["report"]["kind"] == "plan-of-record"
    plan_seq = rcpt["seq"]
    assert isinstance(plan_seq, int)

    done = cli.dispatch_plan(por.plan_id, now=1001.0)
    assert done["ok"] is True, done
    assert done["plan_id"] == por.plan_id
    assert done["dispatch_receipts"], "the dispatch sealed no receipts"
    assert all(r["seq"] > plan_seq
               for r in done["dispatch_receipts"]), done["dispatch_receipts"]
    kinds = _chain_kinds(cli.chain.path)
    assert kinds.index("plan-of-record") < kinds.index("plan-dispatch")


# ---------------------------------------------------------------------------
# 2. dispatch without a plan → sealed refusal AS DATA
# ---------------------------------------------------------------------------
def test_dispatch_without_plan_refuses_as_data(cli):
    """An unknown plan_id returns (never raises) the refusal verdict:
    ``ok`` False, the code R2_PLAN_MISSING_REFUSED, the plan_id echoed, and
    the refusal SEALED on the chain — the bed never improvises on a body."""
    r = cli.dispatch_plan(plan_id="nope")
    assert r["ok"] is False
    assert r["code"] == R2_PLAN_MISSING_REFUSED
    assert r["plan_id"] == "nope"
    # the refusal is sealed, AS DATA, on the chain (the house grammar:
    # the phibed/refusal-v1 report carries the code + the spoken reason)
    sealed = r["refusal"]
    assert sealed["report"]["refusal"]["code"] == R2_PLAN_MISSING_REFUSED
    assert sealed["report"]["refusal"]["reason"]
    tail = json.loads(
        Path(cli.chain.path).read_text(encoding="utf-8").splitlines()[-1])
    assert tail["report"]["refusal"]["code"] == R2_PLAN_MISSING_REFUSED
    # nothing flew: no plan-dispatch receipt exists anywhere on the chain
    assert "plan-dispatch" not in _chain_kinds(cli.chain.path)


# ---------------------------------------------------------------------------
# 3. the immutable record + the content-addressed id
# ---------------------------------------------------------------------------
def test_plan_record_is_immutable_and_content_addressed():
    """The PlanOfRecord is FROZEN (attribute mutation raises) and defends its
    own data (the caller's step dicts are copied at birth, so mutating them
    afterwards cannot reach the record). The id is CONTENT-ADDRESSED over the
    canonical steps JSON alone: identical steps → the identical id, one
    step changed → a different id, and NO wall-clock ever feeds it (the
    LC-17 lesson — the id is the plan's identity, not its birth certificate)."""
    sha = "ab" * 32
    raw_steps = _sketch_steps()
    por = PlanOfRecord(steps=raw_steps, map_ref=sha)

    # immutable: attribute writes raise (the frozen dataclass contract)
    with pytest.raises(FrozenInstanceError):
        por.map_ref = "cd" * 32
    with pytest.raises(FrozenInstanceError):
        por.steps = ()

    # defended: the birth COPIED the caller's dicts — post-birth mutations
    # of the input never reach the record
    raw_steps[0]["digit"] = 9
    assert por.steps[0]["digit"] == 4

    # content-addressed: same steps → same id; one step changed → different
    por_again = PlanOfRecord(steps=_sketch_steps(), map_ref=sha)
    assert por_again.plan_id == por.plan_id
    changed = PlanOfRecord(
        steps=_sketch_steps(digit=5, seq=1), map_ref=sha)
    assert changed.plan_id != por.plan_id
    # the id binds the STEPS, not the map (map_ref is the plan's context):
    same_steps_other_map = PlanOfRecord(steps=_sketch_steps(),
                                        map_ref="cd" * 32)
    assert same_steps_other_map.plan_id == por.plan_id

    # the id grammar: PLAN- + 12 hex, no clock anywhere in it
    assert re.fullmatch(r"PLAN-[0-9A-F]{12}", por.plan_id), por.plan_id
    # canonical steps JSON, independent of the caller's dict key order
    reordered = PlanOfRecord(
        steps=[{k: _sketch_steps()[0][k] for k in
                ("target_state", "structure", "digit", "rung",
                 "technique", "seq")}],
        map_ref=sha)
    assert reordered.plan_id == por.plan_id


# ---------------------------------------------------------------------------
# 4. the unlawful step: the whole dispatch refuses BEFORE anything flies
# ---------------------------------------------------------------------------
def test_unlawful_step_refuses_the_whole_dispatch_pre_flight(cli):
    """A plan whose step carries a disk-corrupted digit 0 refuses the WHOLE
    dispatch pre-flight — nothing is issued (the roster lane never gains a
    row, its store stays empty), and the refusal carries the roster lane's
    own zero-digit speech SINGLE-SOURCED through the roster gate (the digit
    law is never re-implemented here, so the R2_NANOID_ZERO_REFUSED code
    arrives intact beside the plan lane's own R2_PLAN_STEP_UNLAWFUL_REFUSED).
    The ingress exercised is the only one past the birth walls: a tampered
    registry store (the load face re-crosses the SAME gate — the roster's
    load-face discipline)."""
    sha_A = _save_map("001", tick=1000.0).sha256
    por = _por(sha_A)
    rcpt = cli.seal_plan(por)

    # tamper the STORED steps behind the walls (digit 4 -> 0)
    records = _registry_paths()
    assert len(records) == 1
    doc = json.loads(records[0].read_text(encoding="utf-8"))
    doc["record"]["steps"][0]["digit"] = 0
    records[0].write_text(json.dumps(doc), encoding="utf-8")

    done = cli.dispatch_plan(por.plan_id, now=1001.0)
    assert done["ok"] is False
    assert done["code"] == R2_PLAN_STEP_UNLAWFUL_REFUSED
    assert R2_PLAN_STEP_UNLAWFUL_REFUSED in done["note"]
    # the roster lane's law, carried verbatim (single-sourced gate)
    assert "R2_NANOID_ZERO_REFUSED" in done["note"]
    # nothing issued: no per-step deed rows, and the roster store is EMPTY
    assert done["dispatched"] == []
    from phibed.nanoid.roster import store_dir as roster_store
    assert not any(Path(roster_store()).glob("*")), "something issued!"
    # the refusal is sealed; the plan receipt itself remains on the chain
    assert done["refusal"]["seq"] > rcpt["seq"]


# ---------------------------------------------------------------------------
# 5. the bed does not plan against ghosts: R2_PLAN_MAP_UNLOADED_REFUSED
# ---------------------------------------------------------------------------
def test_seal_refuses_when_map_unloaded(cli):
    """Sealing against a map that is not loaded is REFUSED — both faces of
    the ghost: an empty session-map store (no live map exists at all) and a
    ref no stored map carries. Refusals are data verdicts, sealed."""
    por_ghost_store = _por("ab" * 32)
    r = cli.seal_plan(por_ghost_store)
    assert r["ok"] is False
    assert r["code"] == R2_PLAN_MAP_UNLOADED_REFUSED
    assert r["refusal"]["report"]["refusal"]["code"] == \
        R2_PLAN_MAP_UNLOADED_REFUSED

    # a stored map exists, but the plan's ref resolves to NOTHING loaded
    _save_map("001", tick=1000.0)
    por_ghost_ref = _por("cd" * 32)
    r2 = cli.seal_plan(por_ghost_ref)
    assert r2["ok"] is False
    assert r2["code"] == R2_PLAN_MAP_UNLOADED_REFUSED
    # and neither plan got registered (the refusal precedes registration)
    assert _registry_paths() == []


# ---------------------------------------------------------------------------
# 6. the T04 dispatch-wall: a stale live map refuses the dispatch
# ---------------------------------------------------------------------------
def test_stale_live_map_refuses_dispatch_via_the_wall(cli):
    """The whole dispatch crosses ``Watchdog.assert_live_for_dispatch`` (the
    T04 wall — never a bespoke staleness check): a live map past the
    declared LIVE_BUDGET_S seals R2_MAP_STALE_REFUSED, speaking the measured
    staleness + the budget, and nothing is issued. The map's tick is aged
    through its STORED payload (the T04 recipe — no sleeping, no clock
    patching); the dispatch's ``now`` is injected for determinism."""
    from phibed.session_map import MapStale  # noqa: F401  (the wall's type)
    sha_A = _save_map("001", tick=1000.0).sha256
    por = _por(sha_A)
    cli.seal_plan(por)

    late_now = 1000.0 + LIVE_BUDGET_S + 5.0        # 5 s past the budget
    done = cli.dispatch_plan(por.plan_id, now=late_now)
    assert done["ok"] is False
    assert done["code"] == CODE_R2_MAP_STALE
    note = done["note"]
    assert "stale" in note.lower()
    assert "35" in note                            # the measured staleness
    assert f"{LIVE_BUDGET_S:.1f}" in note          # the budget, spoken
    assert done["dispatched"] == []                # nothing flew
    from phibed.nanoid.roster import store_dir as roster_store
    assert not any(Path(roster_store()).glob("*"))


# ---------------------------------------------------------------------------
# 7. drift is DATA: spoken, proceeded-with, carried on the receipts
# ---------------------------------------------------------------------------
def test_map_drift_is_data_spoken_and_the_dispatch_proceeds(cli):
    """The plan was sealed against map A; the map is then refreshed to B.
    The dispatch does NOT refuse — it SPEAKS the drift (plan_sha vs live_sha
    + the decision-to-proceed speech) and every per-step receipt carries the
    LIVE sha (the deed names the map it actually acted on)."""
    sha_A = _save_map("001", tick=1000.0).sha256
    por = _por(sha_A)
    cli.seal_plan(por)
    sm_B = _save_map("002", tick=1000.5)           # the refreshed map
    sha_B = sm_B.sha256
    assert sha_B != sha_A

    done = cli.dispatch_plan(por.plan_id, now=1001.0)
    assert done["ok"] is True, done                # drift proceeds
    drift = done["map_drift"]
    assert drift["plan_sha"] == sha_A
    assert drift["live_sha"] == sha_B
    assert drift["spoken"]
    assert sha_A[:16] in drift["spoken"] and sha_B[:16] in drift["spoken"]
    # the receipts carry the LIVE sha — the deed's map, not the plan's
    for r in done["dispatch_receipts"]:
        assert r["map_sha256"] == sha_B
    tail = json.loads(
        Path(cli.chain.path).read_text(encoding="utf-8").splitlines()[-1])
    assert tail["report"]["kind"] == "plan-dispatch"
    assert tail["report"]["map_sha256"] == sha_B


# ---------------------------------------------------------------------------
# 8. the happy path (offline air): the full bridge, row for row
# ---------------------------------------------------------------------------
def test_happy_path_offline_air_weaves_the_full_bridge(cli):
    """Two steps, no transport: the dispatch issues each nanoid THROUGH THE
    ROSTER LANE (bound to the live map), sends each instruction THROUGH THE
    AIR LANE on the declared-rehearsal loopback, records the opaque rider
    {directive, packet_sha256} per row, advances ISSUED → IN_FLIGHT, seals a
    plan-dispatch receipt per step, and SPOKE the census: out == in + owed —
    the swarm is in flight and the working set stays OPEN (closing is T11's
    recall, never the dispatch's)."""
    sha_A = _save_map("001", tick=1000.0).sha256
    steps = [
        {"seq": 1, "technique": "ping_listen", "rung": 5, "digit": 4,
         "structure": "heart", "target_state": "heal_to_0.95"},
        {"seq": 2, "technique": "ping_listen", "rung": 3, "digit": 2,
         "structure": "liver", "target_state": "ease_to_ground"},
    ]
    por = PlanOfRecord(steps=steps, map_ref=sha_A)
    cli.seal_plan(por)

    done = cli.dispatch_plan(por.plan_id, now=1001.0)
    assert done["ok"] is True, done
    # the air mode is SPOKEN exactly as the squads weave speaks it
    assert done["air_mode"] == "rehearsal"
    assert done["spoken"]
    assert "rehearsal" in done["spoken"].lower()

    # per-step deed rows, in seq order
    rows = done["dispatched"]
    assert [r["seq"] for r in rows] == [1, 2]
    for row in rows:
        assert row["nanoid_id"].startswith("N-")
        assert row["state"] == "IN_FLIGHT"      # the lawful mark after ISSUED
        assert len(row["packet_sha256"]) == 64
        assert row["verdict"] == "[MEASURED]"  # the declared-rehearsal grade
        assert row["transport"] == "loopback"   # never bytewire offline
        assert row["protocol"] == "ping_listen"

    # the riders + the ladder, read back from the PERSISTED roster (the
    # deed landed on the disk ledger, not just in the return dict)
    store = done["roster_summary"]["store"]
    from phibed.nanoid.roster import Roster
    roster = Roster.load(Path(store))
    assert roster.plan_id == por.plan_id
    rows_disk = roster.rows()
    assert [r["step_seq"] for r in rows_disk] == [1, 2]
    for r in rows_disk:
        assert r["state"] == "IN_FLIGHT"
        riders = [e for e in r["events"] if "packet_sha256" in e]
        assert len(riders) == 1
        assert set(riders[0].keys()) == {"directive", "packet_sha256"}
        assert len(riders[0]["packet_sha256"]) == 64
    # every dispatched row's witness matches its roster rider
    by_seq = {r["step_seq"]: r for r in rows_disk}
    for row in rows:
        assert by_seq[row["seq"]]["nanoid_id"] == row["nanoid_id"]

    # the census: SPOKEN, unbalanced, and OPEN — never closed here
    rs = done["roster_summary"]
    assert rs["counts"] == {"out": 2, "in": 0}
    assert rs["balanced"] is False
    assert rs["closeable"] is False
    assert "in flight" in rs["spoken"].lower()
    kinds = _chain_kinds(cli.chain.path)
    assert "nanoid-census" not in kinds            # the dispatch closes nothing

    # the per-step receipts: sealed, ordered, live-sha-carrying
    assert len(done["dispatch_receipts"]) == 2
    seqs = [r["seq"] for r in done["dispatch_receipts"]]
    assert seqs == sorted(seqs)


# ---------------------------------------------------------------------------
# 8b. the death path THROUGH the CLI face: refusal as data + sealed + replay
# ---------------------------------------------------------------------------
class _DieOnSecond:
    """An EXTERNAL vehicle stub (duck-typed ``send`` — the T08
    ``test_nanoid_air._DropoutWire`` pattern, no mock of our modules): it
    flies honestly, then suffers a SPOKEN RF dropout on its SECOND send."""

    def __init__(self):
        self.calls = 0

    def send(self, packet: dict) -> int:
        from sniffer.spectrum import canonical_json
        self.calls += 1
        if self.calls == 2:
            raise RuntimeError("stubbed RF dropout mid-dispatch — the air "
                               "went quiet on the second send")
        return len(canonical_json(packet).encode("utf-8"))


def test_mid_air_death_refuses_as_data_then_replays_row_for_row(cli):
    """The dispatch death, driven end to end through ``cli.dispatch_plan``
    (the spec contract): a transport dying on the SECOND member's send
    produces the dispatch-level refusal AS DATA — the code
    ``R2_PLAN_DISPATCH_INTERRUPTED_REFUSED``, the underlying cause NAMED,
    ``flown``/``dispatched`` carrying the partial deed — never a raw
    AttributeError; the refusal is SEALED on the chain (the house grammar);
    and the re-dispatch over a working vehicle reproduces the very same
    nanoid ids and 64-hex witnesses, ROW FOR ROW (content-deterministic
    packets; the fresh plan-scoped roster re-mints deterministically)."""
    sha_A = _save_map("001", tick=1000.0).sha256
    steps = [
        {"seq": 1, "technique": "ping_listen", "rung": 5, "digit": 4,
         "structure": "heart", "target_state": "heal_to_0.95"},
        {"seq": 2, "technique": "ping_listen", "rung": 3, "digit": 2,
         "structure": "liver", "target_state": "ease_to_ground"},
    ]
    por = PlanOfRecord(steps=steps, map_ref=sha_A)
    rcpt = cli.seal_plan(por)
    assert rcpt["seq"]

    # -- the death: the second send raises mid-air -------------------------
    first = cli.dispatch_plan(por.plan_id, transport=_DieOnSecond(),
                              offline=False, now=1001.0)
    # refusal AS DATA — never an AttributeError, never a raise to the caller
    assert first["ok"] is False, first
    assert first["code"] == R2_PLAN_DISPATCH_INTERRUPTED_REFUSED
    assert "RF dropout" in first["cause"]          # the cause is NAMED
    assert first["air_mode"] == "live"
    assert first["flown"] == 1                     # only step 1 flew
    assert [r["seq"] for r in first["dispatched"]] == [1]
    witness_first = first["dispatched"][0]["packet_sha256"]
    nid_first = first["dispatched"][0]["nanoid_id"]
    assert len(witness_first) == 64
    assert first["plan_id"] == por.plan_id
    # the partial deed's receipt sealed BEFORE the death, the step's own
    # per-step receipt riding the deed row (the flown step is witnessed)
    assert first["dispatched"][0]["receipt"]["seq"] > rcpt["seq"]

    # the refusal is SEALED on the chain (same grammar the other
    # refusal tests assert) — read from the file, not the return dict
    tail = json.loads(
        Path(cli.chain.path).read_text(encoding="utf-8").splitlines()[-1])
    assert tail["report"]["refusal"]["code"] == \
        R2_PLAN_DISPATCH_INTERRUPTED_REFUSED
    assert "RF dropout" in tail["report"]["refusal"]["reason"]
    assert tail["seq"] > rcpt["seq"]

    # -- the replay: a working vehicle reproduces the deed, row for row ----
    from phibed.gateway.eigenstate_client import ByteWireTransport
    again = cli.dispatch_plan(por.plan_id, transport=ByteWireTransport(),
                              offline=False, now=1002.0)
    assert again["ok"] is True, again
    assert [r["seq"] for r in again["dispatched"]] == [1, 2]
    assert len(again["dispatch_receipts"]) == 2
    for died_row, flew_row in zip(first["dispatched"],
                                  again["dispatched"]):
        assert flew_row["nanoid_id"] == died_row["nanoid_id"], \
            (died_row, flew_row)
        assert flew_row["packet_sha256"] == died_row["packet_sha256"], \
            (died_row, flew_row)
    assert again["dispatched"][0]["packet_sha256"] == witness_first
    assert again["dispatched"][0]["nanoid_id"] == nid_first


# ---------------------------------------------------------------------------
# 9. the ruler: plan_vs_done — PENDING / DONE / DRIFT
# ---------------------------------------------------------------------------
def test_plan_vs_done_pends_does_and_drifts():
    """The pure comparator: a step with a well-formed receipt is DONE; a step
    whose receipt mismatches the plan's address/target is DRIFT — NAMING the
    drifted field; a step with no receipt is PENDING. No state, no I/O —
    the ruler T10/T11 measure the deed with. A declared ``variant`` drifts
    TOO when the deed flew with a different variant than the plan spoke."""
    sha = "ab" * 32
    por = PlanOfRecord(steps=[
        {"seq": 1, "technique": "ping_listen", "rung": 5, "digit": 4,
         "structure": "heart", "target_state": "heal_to_0.95"},
        {"seq": 2, "technique": "ping_listen", "rung": 3, "digit": 2,
         "structure": "liver", "target_state": "ease_to_ground",
         "variant": "internal-heal"},
        {"seq": 3, "technique": "ping_listen", "rung": 2, "digit": 7,
         "structure": "lung", "target_state": "clear_to_floor"},
    ], map_ref=sha)

    good = {"seq": 11, "hash": "h1", "step_seq": 1, "nanoid_id": "N-AAAA0001",
            "packet_sha256": "11" * 32,
            "address": {"technique": "ping_listen", "rung": 5, "digit": 4,
                        "structure": "heart"},
            "target_state": "heal_to_0.95", "map_sha256": sha}
    drifted = {"seq": 12, "hash": "h2", "step_seq": 2, "nanoid_id": "N-AAAA0002",
               "packet_sha256": "22" * 32,
               "address": {"technique": "ping_listen", "rung": 3, "digit": 6,
                           "structure": "liver",
                           "variant": "external-heal"},
               "target_state": "ease_to_ground", "map_sha256": sha}

    rows = plan_vs_done(por, [good, drifted])
    assert [r["verdict"] for r in rows] == ["DONE", "DRIFT", "PENDING"]
    done_row = rows[0]
    assert done_row["seq"] == 1 and done_row["packet_sha256"] == good[
        "packet_sha256"]
    assert done_row["drift"] == {}
    drift_row = rows[1]
    assert drift_row["drift"]["digit"]["plan"] == 2
    assert drift_row["drift"]["digit"]["deed"] == 6
    assert drift_row["drift"]["variant"] == {"plan": "internal-heal",
                                             "deed": "external-heal"}
    assert "digit" in drift_row["note"]
    assert "variant" in drift_row["note"]
    pending_row = rows[2]
    assert pending_row["seq"] == 3
    assert pending_row["drift"] == {}

    # a receipt without its witness is not DONE: the missing packet_sha256
    # is itself the named drift (the deed's witness rides every receipt)
    witness_less = {"seq": 13, "hash": "h3", "step_seq": 1,
                    "nanoid_id": "N-AAAA0003",
                    "address": good["address"],
                    "target_state": good["target_state"]}
    rows2 = plan_vs_done(por, [witness_less])
    assert rows2[0]["verdict"] == "DRIFT"
    assert "packet_sha256" in rows2[0]["drift"]


# ---------------------------------------------------------------------------
# 10. persistence: the registry survives reload; unknown stays refused
# ---------------------------------------------------------------------------
def test_registry_survives_reload_and_unknown_still_refused(tmp_path):
    """A plan sealed by one CLI instance dispatches from a FRESH instance
    (the sealed registry is on disk, campaign-anchored, env-overridable):
    the reloaded lookup re-derives the plan, the dispatch proceeds, and the
    ordering contract STILL holds against the ORIGINAL plan receipt. An
    unknown id is refused after the reload exactly as before."""
    from phibed.cli import PhibedCLI
    sha_A = _save_map("001", tick=1000.0).sha256
    por = _por(sha_A)
    cli1 = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                     chain_dir=tmp_path / "sessions",
                     report_dir=tmp_path / "reports")
    rcpt = cli1.seal_plan(por)
    plan_seq = rcpt["seq"]

    # a genuinely fresh in-memory registry over the same store
    cli2 = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                     chain_dir=tmp_path / "sessions",
                     report_dir=tmp_path / "reports")
    done = cli2.dispatch_plan(por.plan_id, now=1001.0)
    assert done["ok"] is True, done
    assert all(r["seq"] > plan_seq
               for r in done["dispatch_receipts"])

    # the disk record face resolves with its sealing provenance
    rec = PlanLedger().get(por.plan_id)
    assert rec is not None
    assert rec["sealed_seq"] == plan_seq
    assert rec["map_ref"] == sha_A

    # and the unknown-id refusal survives the reload untouched
    r2 = cli2.dispatch_plan(plan_id="ghost-id")
    assert r2["ok"] is False
    assert r2["code"] == R2_PLAN_MISSING_REFUSED


# ---------------------------------------------------------------------------
# 11. the census-per-flight law: sibling ledgers, recall keys on store paths
# ---------------------------------------------------------------------------
def test_two_flights_mint_sibling_census_ledgers_keyed_by_store_path(cli):
    """CENSUS PER FLIGHT (decided at T11's seam, and SPOKEN): every dispatch
    mints its OWN roster ledger — two successful flights of one plan leave
    two SIBLING store files (content-tied names never clobber), each census
    counting only its OWN flight (out == its own N, in == 0, owed == N),
    and ``roster_summary.store`` DIFFERS between flights. The same soul ids
    re-mint deterministically (the plan-scoped mint), so recall (T11) MUST
    key on the returned store paths — NEVER a directory scan."""
    sha_A = _save_map("001", tick=1000.0).sha256
    steps = [
        {"seq": 1, "technique": "ping_listen", "rung": 5, "digit": 4,
         "structure": "heart", "target_state": "heal_to_0.95"},
        {"seq": 2, "technique": "ping_listen", "rung": 3, "digit": 2,
         "structure": "liver", "target_state": "ease_to_ground"},
    ]
    por = PlanOfRecord(steps=steps, map_ref=sha_A)
    cli.seal_plan(por)
    f1 = cli.dispatch_plan(por.plan_id, now=1001.0)
    f2 = cli.dispatch_plan(por.plan_id, now=1002.0)
    assert f1["ok"] is True and f2["ok"] is True, (f1, f2)

    s1 = f1["roster_summary"]["store"]
    s2 = f2["roster_summary"]["store"]
    assert s1 and s2 and s1 != s2, "the two flights share a census ledger!"
    assert Path(s1).exists() and Path(s2).exists()

    from phibed.nanoid.roster import Roster
    for store, flight in ((s1, f1), (s2, f2)):
        ledger = Roster.load(Path(store))
        assert ledger.plan_id == por.plan_id
        # each ledger counts ONLY its own flight: out == its own N
        assert ledger.counts() == {"out": 2, "in": 0}
        assert ledger.counts()["out"] - ledger.counts()["in"] == \
            flight["roster_summary"]["owed"] == 2
        assert ledger.counts()["out"] == len(ledger.rows())
    # the same souls re-mint per flight; the LEDGERS stay distinct siblings
    ids1 = [r["nanoid_id"] for r in Roster.load(Path(s1)).rows()]
    ids2 = [r["nanoid_id"] for r in Roster.load(Path(s2)).rows()]
    assert ids1 == ids2
    # the law is SPOKEN on the summary: the store path + the recall rule
    sp1 = f1["roster_summary"]["spoken"]
    assert "never a directory scan" in sp1.lower()
    assert str(s1) in sp1
    assert "sibling ledger per flight" in sp1.lower()


# ---------------------------------------------------------------------------
# 12. the map-resolution order: birth (created_ts), never the filename
# ---------------------------------------------------------------------------
def test_stored_map_order_follows_created_ts_not_filename():
    """A hijack-styled name (``session_map_zeta.json`` sorts lexically
    LAST) carrying an OLDER birth never outranks the real stamped maps:
    ``stored_session_maps`` orders by the PARSED created_ts — filename
    settles only same-birth ties, deterministically — so
    ``current_session_map`` returns the youngest map the bed holds."""
    import phibed.plan_ledger as pl
    young = _save_map("001", tick=1000.0)
    elder = _save_map("zeta", tick=900.0)      # lexically LAST, born FIRST
    tie = _save_map("aaa", tick=1000.0)        # same birth as 001

    names = [p.name for p, _ in pl.stored_session_maps()]
    assert names == ["session_map_zeta.json",      # eldest birth first
                     "session_map_001.json",       # tie: filename asc
                     "session_map_aaa.json"]
    # the CURRENT map is the youngest birth-band's filename-last member —
    # the zeta name's lexical lowness/highness bought it nothing
    assert pl.current_session_map().sha256 == tie.sha256
    assert tie.sha256 == young.sha256              # identical births
    assert elder.sha256 != tie.sha256


# ---------------------------------------------------------------------------
# 13. the registry divergence: an unwritable store never raises past the seal
# ---------------------------------------------------------------------------
def test_seal_registry_oserror_refuses_as_data(cli, tmp_path, monkeypatch):
    """The never-raise face holds at the registry too: with the plan-ledger
    store pointed AT a plain file (unwritable as a directory), ``seal_plan``
    returns DATA — the plan-of-record receipt stays sealed on the chain and
    its seq/hash ride the refusal under ``sealed_plan_receipt``; no OSError
    reaches the caller (the divergence is SPOKEN, never silent — Law 171)."""
    sha_A = _save_map("001", tick=1000.0).sha256
    por = _por(sha_A)
    blocker = tmp_path / "blocker"
    blocker.write_text("a file, not a directory", encoding="utf-8")
    monkeypatch.setenv("PHIBED_PLAN_LEDGER_DIR", str(blocker))

    r = cli.seal_plan(por)                         # must NOT raise OSError
    assert r["ok"] is False
    assert r["code"] == R2_PLAN_REGISTRY_UNWRITABLE_REFUSED
    prc = r["sealed_plan_receipt"]
    assert prc["seq"] and prc["hash"]
    assert str(prc["seq"]) in r["note"]            # the seal is SPOKEN
    # the plan receipt really is on the chain; the refusal tail seals the code
    kinds = _chain_kinds(cli.chain.path)
    assert "plan-of-record" in kinds
    tail = json.loads(
        Path(cli.chain.path).read_text(encoding="utf-8").splitlines()[-1])
    assert tail["report"]["refusal"]["code"] == \
        R2_PLAN_REGISTRY_UNWRITABLE_REFUSED


# ---------------------------------------------------------------------------
# appendix II: the stale-wall code has ONE home (the T06 consolidation)
# ---------------------------------------------------------------------------
def test_r2_map_stale_refused_has_a_single_home():
    """``R2_MAP_STALE_REFUSED`` lives on ``phibed.session_map`` beside
    ``MapStale``/``Watchdog``; the plan lane IMPORTS it (never re-spells) —
    identity ``is`` proves the single home, and both seal faces' tests stay
    green unchanged."""
    from phibed import plan_ledger as pl_mod
    from phibed import session_map as sm_mod
    assert pl_mod.R2_MAP_STALE_REFUSED is sm_mod.R2_MAP_STALE_REFUSED
    assert sm_mod.R2_MAP_STALE_REFUSED == "R2_MAP_STALE_REFUSED"


# ---------------------------------------------------------------------------
# appendix: the plan id is stable across a reload roundtrip (no clock, no
# drift between the sealed id and the reconstructed record's id)
# ---------------------------------------------------------------------------
def test_registered_plan_rebuilds_byte_identically():
    """The registry record roundtrips: ``from_dict`` re-derives the VERY same
    plan_id from the stored steps (content addressing end to end), and a
    store corrupted so the id no longer matches the steps refuses at the
    load face (typed, spoken — never healed)."""
    sha = "ab" * 32
    por = _por(sha)
    record = {"plan_id": por.plan_id, "map_ref": por.map_ref,
              "steps": list(por.steps)}
    reborn = PlanOfRecord.from_dict(record)
    assert reborn.plan_id == por.plan_id
    assert reborn.steps == por.steps
    assert reborn.map_ref == por.map_ref

    doc = dict(record)
    doc["plan_id"] = "PLAN-DEADBEEF0000"
    with pytest.raises(Exception, match="plan_id"):
        PlanOfRecord.from_dict(doc)
