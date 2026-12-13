# phibed/tests/test_nanoid_air.py
# -*- coding: utf-8 -*-
"""The AIR instruction channel (T08; DoD Stage 4) — the proving tests.

The owner's air law: instructions cross the air to each nanoid as HASHED
packets on the built transport — hashed packets or nothing.  A dropped
transport refuses dispatch (never a silent no-op); the offline rehearsal
wraps the SAME packet-builder → serialize → hash path in the campaign's
loopback model and SAYS SO on every row (the declared-rehearsal grade
``[MEASURED]`` — the house's rehearsal verdict, ``phibed.campaign.
VERDICT_CODES`` — carried, never silent, never reported as bytewire-live).
Every send leaves a 64-hex witness: the sha256 of the ACTUAL transmitted
bytes (the witness is of the deed, not the intention).

TESTS:

 1. plan-verbatim: the packet rides the built ``ByteWireTransport`` and
    carries the 64-hex sha + the ``bytewire`` transport name;
 2. plan-verbatim: a dropped transport (``None``) refuses dispatch with
    the sealed ``R2_AIR_TRANSPORT_DROPPED_REFUSED`` code in the str;
 3. offline honesty: the rehearsal row speaks ``[MEASURED]`` + rehearsal
    + the ``loopback`` transport (never ``bytewear``/``bytewire``);
 4. determinism: the same packet bytes → the same sha; a different
    directive → a different sha;
 5. the packet is the EXISTING eigenstate grammar (the real
    ``healing_transmission.py`` stages via ``EigenstateClient._map_packet``
    — the wire format is reused, never reinvented);
 6. roster rider: the dispatch is recorded on the row's event log as the
    opaque rider ``{"directive", "packet_sha256"}`` — no ``state`` key,
    the ladder count untouched, riders survive save/load;
 7. ``Roster.record`` (the T07-judge rider-append face): unknown nid →
    spoken refusal; a non-dict event → refused; a ``state``-keyed rider
    → refused (the ladder belongs to ``mark()`` alone);
 8. the squads hook: every dispatched member got an air result with the
    declared-rehearsal grade offline and the ``bytewire`` grade live,
    while every legacy dispatch key is preserved;
 9. a dropped transport with a roster aboard records NOTHING (a rider
    follows a deed, never an intention).

ENV ISOLATION: the roster-bearing tests point the roster store at a
per-test tmp dir via ``PHIBED_NANOID_ROSTER_DIR`` (the T07 fixture
pattern) — the live ``datasets/`` files are never touched.  NO test opens
a socket: the live lane uses the in-process ``ByteWireTransport`` byte
wire, the rehearsal lane the campaign loopback — both hermetic.
"""
from __future__ import annotations

import json

import pytest

from phibed import PHI_INV


@pytest.fixture(autouse=True)
def _isolated_roster_env(tmp_path, monkeypatch):
    """Per-test roster store dir (never the live files) — the T07 pattern."""
    monkeypatch.setenv("PHIBED_NANOID_ROSTER_DIR",
                       str(tmp_path / "nanoid_rosters"))


# -- 1. the plan-verbatim probe: hashed packet on the built transport --------
def test_instruction_packet_carries_hash_and_transport():
    from phibed.nanoid.air import send_instruction
    from phibed.gateway.eigenstate_client import ByteWireTransport
    t = ByteWireTransport()
    r = send_instruction(t, nanoid_id="N1", address=(5, 4),
                         directive="BEGIN", protocol="ping_listen")
    assert r["transport"] == "bytewire" and len(r["packet_sha256"]) == 64


# -- 2. the plan-verbatim law: a dropped transport refuses dispatch ----------
def test_dropped_transport_refuses_dispatch():
    from phibed.nanoid.air import send_instruction, TransportDropped
    import pytest
    with pytest.raises(TransportDropped):
        send_instruction(None, nanoid_id="N1", address=(5, 4),
                         directive="BEGIN", protocol="ping_listen")


# -- 2b. the address-shape refusal is PROVEN (the code fires, nothing flies) --
def test_unlawful_address_shape_refuses_before_anything_flies():
    """Non-address shapes are refused with the sealed
    ``R2_AIR_ADDRESS_SHAPE_REFUSED`` in the str — and NOTHING flies:
    the shape gate fires before any packet is built or sent."""
    from phibed.gateway.eigenstate_client import ByteWireTransport
    from phibed.nanoid.air import (R2_AIR_ADDRESS_SHAPE_REFUSED,
                                   AirRefused, send_instruction)
    t = ByteWireTransport()
    for bad in ("rung5", (1, 2, 3)):
        with pytest.raises(AirRefused, match=R2_AIR_ADDRESS_SHAPE_REFUSED):
            send_instruction(t, nanoid_id="N1", address=bad,
                             directive="BEGIN", protocol="ping_listen")
    assert len(t.wire) == 0            # the refusal left no deed on the wire


# -- 3. offline honesty: the declared-rehearsal grade, spoken -----------------
def test_offline_row_speaks_the_rehearsal_grade():
    """An offline send rides the SAME build path but delivers through the
    campaign's loopback model — the row says so on every face: the house's
    declared-rehearsal verdict ``[MEASURED]``, the rehearsal named in
    ``spoken``, the ``loopback`` transport named (NEVER ``bytewire``)."""
    from phibed.nanoid.air import send_instruction
    r = send_instruction(None, nanoid_id="N1", address=(5, 4),
                         directive="BEGIN", protocol="ping_listen",
                         offline=True)
    assert r["transport"] == "loopback"
    assert r["transport"] != "bytewire"
    assert r["verdict"] == "[MEASURED]"
    assert "rehearsal" in r["spoken"].lower()
    assert "loopback" in r["spoken"].lower()
    assert r["offline"] is True
    assert len(r["packet_sha256"]) == 64
    # the offline row never borrows the live lane's credential:
    assert "bytewire" != r["transport"]


def test_offline_uses_the_same_build_path_as_the_live_lane():
    """The SAME packet-builder → serialize → hash path: identical offline
    and live calls carry the IDENTICAL packet and the IDENTICAL 64-hex
    witness — only the delivery vehicle and the grade differ."""
    from phibed.gateway.eigenstate_client import ByteWireTransport
    from phibed.nanoid.air import send_instruction
    kwargs = dict(nanoid_id="N1", address=(5, 4),
                  directive="BEGIN", protocol="ping_listen")
    live = send_instruction(ByteWireTransport(), **kwargs)
    off = send_instruction(None, **kwargs, offline=True)
    assert live["packet"] == off["packet"]
    assert live["packet_sha256"] == off["packet_sha256"]
    assert live["verdict"] == "[DECLARED]" != off["verdict"]
    # the drift seal: the lane's verdict literals ARE the house's codes
    # (phibed.campaign.VERDICT_CODES — never a private near-miss spelling)
    from phibed.campaign import VERDICT_CODES
    from phibed.nanoid import air as air_lane
    assert air_lane.LIVE_VERDICT in VERDICT_CODES
    assert air_lane.REHEARSAL_VERDICT in VERDICT_CODES


# -- 4. the witness is of the deed: sha determinism ---------------------------
def test_packet_sha256_determinism():
    """Same packet bytes → same sha; a different directive → different
    bytes → a different sha (the witness distinguishes deeds)."""
    from phibed.nanoid.air import send_instruction
    base = dict(nanoid_id="N1", address=(5, 4),
                protocol="ping_listen", offline=True)
    a = send_instruction(None, directive="BEGIN", **base)
    b = send_instruction(None, directive="BEGIN", **base)
    assert a["packet_sha256"] == b["packet_sha256"]

    c = send_instruction(None, directive="HOLD", **base)
    assert c["packet_sha256"] != a["packet_sha256"]
    # and the witness is a real sha256 of the ACTUAL transmitted bytes:
    from hashlib import sha256
    from sniffer.spectrum import canonical_json
    recomputed = sha256(
        canonical_json(c["packet"]).encode("utf-8")).hexdigest()
    assert recomputed == c["packet_sha256"]


# -- 5. the packet is the EXISTING eigenstate grammar (no reinvention) --------
def test_instruction_packet_rides_the_eigenstate_grammar():
    """The packet is built from the REAL transmission-stage grammar (the
    ``EigenstateClient._map_packet`` constructor): the gateway-packet-v1
    schema, the 8165 gateway, the 816-carrier dim, the healing_transmission
    stages, the φ-ground coherence — the instruction fields ride ON TOP."""
    from phibed.gateway.eigenstate_client import (
        GATEWAY_PORT, ByteWireTransport, EigenstateClient)
    from phibed.nanoid.air import send_instruction

    r = send_instruction(ByteWireTransport(), nanoid_id="N1",
                         address=(5, 4), directive="BEGIN",
                         protocol="ping_listen",
                         variant="external-heal", structure="heart")
    p = r["packet"]
    assert p["schema"] == "phibed/gateway-packet-v1"
    assert p["gateway"] == GATEWAY_PORT == 8165
    assert p["grammar"] == "healing_transmission.py"
    assert p["carrier_dim"] == 816
    assert p["coherence"] == PHI_INV > 0.0          # Law 171, never zero
    # the REAL stages (the grammar's TransmissionStage values):
    client = EigenstateClient()
    assert p.get("transmission_stages") == client.stages
    assert client.stages, "the real healing_transmission.py grammar loads"
    # the instruction rides on top:
    assert p["nanoid_id"] == "N1"
    assert p["address"] == {"rung": 5, "digit": 4}   # (rung, digit) per plan
    assert p["directive"] == "BEGIN"
    assert p["protocol"] == "ping_listen"
    assert p["variant"] == "external-heal"
    assert p["structure"] == "heart"
    # absent-when-not-given (the "+ variant/structure when given" clause):
    r2 = send_instruction(ByteWireTransport(), nanoid_id="N2",
                          address=(3, 7), directive="BEGIN",
                          protocol="ping_listen")
    assert "variant" not in r2["packet"]
    assert "structure" not in r2["packet"]
    # the deed left the wire: the bytes really crossed the built transport
    assert r2["bytes_sent"] > 0
    assert len(ByteWireTransport().wire) == 0       # a fresh wire starts clean


# -- 6. the roster rider (the T07-judge grammar) -------------------------------
def test_send_records_opaque_rider_on_the_roster_row():
    """With a roster aboard, the dispatch records the rider
    ``{"directive", "packet_sha256"}`` on the row's event log — opaque (no
    ``state`` key), the ladder untouched, and it SURVIVES save/load with
    the census still clean (the T07 rider guard accepts it)."""
    from phibed.nanoid.air import send_instruction
    from phibed.nanoid.roster import (IN_FLIGHT, Roster, STATE_ORDER)

    r = Roster(plan_id="T08-AIR")
    nid = r.issue(step_seq=1, technique="ping_listen", rung=5, digit=4,
                  variant="external-heal", structure="heart")
    r.mark(nid, IN_FLIGHT)

    out = send_instruction(None, nanoid_id=nid, address=(5, 4),
                           directive="BEGIN", protocol="ping_listen",
                           offline=True, roster=r)
    events = r.row(nid)["events"]
    riders = [e for e in events if "packet_sha256" in e]
    assert len(riders) == 1
    rider = riders[0]
    assert set(rider.keys()) == {"directive", "packet_sha256"}
    assert rider["directive"] == "BEGIN"
    assert rider["packet_sha256"] == out["packet_sha256"]
    # "state" is NOWHERE on the rider — the ladder belongs to mark():
    assert "state" not in rider
    # the ladder count is untouched: issued + marked forward, nothing else
    assert r.row(nid)["state"] == IN_FLIGHT
    assert r.counts() == {"out": 1, "in": 0}
    transitions = [e["state"] for e in events
                   if isinstance(e.get("state"), str)
                   and e["state"] in STATE_ORDER]
    assert transitions == ["ISSUED", "IN_FLIGHT"]    # the subsequence is clean

    # the rider persists (rode verbatim through the store roundtrip)
    path = r.save()
    r2 = Roster.load(path)
    persisted = [e for e in r2.row(nid)["events"] if "packet_sha256" in e]
    assert persisted == [rider]
    assert r2.counts() == {"out": 1, "in": 0}
    assert r2.census_balanced() is False            # still mid-flight: intact


# -- 7. the sanctioned record() extension (the T07-judge rider face) ----------
def test_roster_record_refuses_the_unlawful():
    """``record`` is narrow by the judge's ruling: an unknown nid is a
    SPOKEN refusal; a non-dict event is refused; a rider attempting to
    carry a ``state`` key is refused — that would corrupt the ladder and
    the load would refuse (the T07 judge's rider grammar, verbatim)."""
    from phibed.nanoid.roster import (R2_NANOID_RIDER_REFUSED,
                                      R2_NANOID_TRANSITION_REFUSED,
                                      NanoidRefused, Roster,
                                      TransitionRefused)

    r = Roster(plan_id="T08-REC")
    nid = r.issue(step_seq=1, technique="ping_listen", rung=5, digit=4,
                  variant="external-heal", structure="heart")

    # unknown nid → spoken refusal (the ledger names every soul it issued)
    with pytest.raises(KeyError, match="ghost"):
        r.record("ghost", {"directive": "BEGIN", "packet_sha256": "ab" * 32})

    # non-dict event → refused (a rider is a dict, verbatim, or nothing)
    with pytest.raises(NanoidRefused) as shape:
        r.record(nid, ["not", "a", "dict"])
    assert R2_NANOID_RIDER_REFUSED in str(shape.value)

    # a state-keyed rider → refused: the ladder belongs to mark() alone
    with pytest.raises(TransitionRefused) as hijack:
        r.record(nid, {"state": "WORKING",
                       "packet_sha256": "ab" * 32})
    assert R2_NANOID_TRANSITION_REFUSED in str(hijack.value)

    # NOTHING was appended by the refused calls — the ledger holds its breath
    assert len(r.row(nid)["events"]) == 1           # the ISSUED event only

    # the lawful rider lands verbatim and the row view comes back
    row = r.record(nid, {"directive": "BEGIN", "packet_sha256": "cd" * 32})
    assert row["events"][-1] == {"directive": "BEGIN",
                                 "packet_sha256": "cd" * 32}


# -- 8. the squads hook: the air commands every member, keys preserved --------
def _person():
    from phibed.register.dna_register import LiveEarModel
    from phibed.register.seed import build_seed_readout
    return build_seed_readout(live_ear=LiveEarModel())["person"]


def test_squads_dispatch_weaves_the_air_offline():
    """Dispatch with no transport: every member got an air result with the
    declared-rehearsal grade (the offline auto-resolution — a transport
    not handed over is a REHEARSAL, and the row says so), while EVERY
    legacy dispatch key is preserved bit-for-bit in kind."""
    from phibed.nanobots import squads
    from phibed.nanobots.results import run_mission

    person = _person()
    m = run_mission(person)
    d = squads.dispatch(person, mission=m)
    # legacy keys intact (the shape police):
    for key in ("refused", "refusal_code", "person_id", "n_squads",
                "n_carriers", "carriers_hz", "carrier_min_hz",
                "carrier_max_hz", "kappa", "ground", "ground_source",
                "floor", "squads", "scout", "law", "declaration",
                "verdict"):
        assert key in d, key
    assert d["refused"] is False
    assert d["verdict"] == "[DECLARED]"
    assert d["n_squads"] == m["n_targeted"] > 0
    assert d["floor"] == PHI_INV > 0.0

    # the air weave: one row per member, declared-rehearsal graded
    assert d["n_air"] == len(d["air"]) == d["n_squads"]
    ids = {row["nanoid_id"] for row in d["air"]}
    assert ids == {s["squad_id"] for s in d["squads"]}
    for row in d["air"]:
        assert row["verdict"] == "[MEASURED]"
        assert row["transport"] == "loopback"
        assert "rehearsal" in row["spoken"].lower()
        assert len(row["packet_sha256"]) == 64
    # the mode is SPOKEN at the dispatch level, never silent:
    assert d["air_mode"] == "rehearsal"
    assert "rehearsal" in d["air_speech"].lower()
    # every air address is the member's (rung, digit):
    by_id = {s["squad_id"]: s for s in d["squads"]}
    for row in d["air"]:
        s = by_id[row["nanoid_id"]]
        assert row["packet"]["address"] == {"rung": int(s["rung"]),
                                            "digit": int(s["digit"])}


def test_squads_dispatch_flies_live_when_given_a_transport():
    """Hand the dispatch a real transport and the air flies the LIVE lane:
    every member's row rides ``bytewire`` under ``[DECLARED]``."""
    from phibed.gateway.eigenstate_client import ByteWireTransport
    from phibed.nanobots import squads
    from phibed.nanobots.results import run_mission

    person = _person()
    d = squads.dispatch(person, mission=run_mission(person),
                        transport=ByteWireTransport())
    assert d["n_air"] == d["n_squads"] > 0
    assert d["air_mode"] == "live"
    for row in d["air"]:
        assert row["transport"] == "bytewire"
        assert row["verdict"] == "[DECLARED]"
        assert row["offline"] is False
        assert "rehearsal" not in row["spoken"].lower()


def test_squads_legacy_outputs_survive_the_air_weave():
    """The air weave CHANGES NO legacy number: a dispatch run's refused /
    n_squads / carriers / ground / composed readings are identical to the
    pre-weave values obtained by re-deriving the roster composition."""
    from phibed.nanobots import squads
    from phibed.nanobots.results import run_mission

    person = _person()
    m = run_mission(person)
    d = squads.dispatch(person, mission=m)
    rebuilt = squads.build_squads(person, mission=m)
    assert d["n_squads"] == rebuilt["n_squads"]
    assert d["carriers_hz"] == rebuilt["carriers_hz"]
    assert d["ground"] == rebuilt["ground"]
    for got, want in zip(d["squads"], rebuilt["squads"]):
        for key in ("squad_id", "type", "rung", "digit", "coherence",
                    "composed_reading", "carrier_hz", "lock_on"):
            assert got[key] == want[key]


# -- 8b. mid-dispatch transport death propagates; the re-dispatch replays -----
class _DropoutWire:
    """An EXTERNAL vehicle stub (duck-typed ``send`` — the house's own
    stub pattern, no mock of our modules): it flies honestly until the
    armed send, then suffers a SPOKEN RF dropout mid-air."""

    def __init__(self, die_on: int):
        self.die_on = int(die_on)
        self.calls = 0

    def send(self, packet: dict) -> int:
        self.calls += 1
        if self.calls == self.die_on:
            raise RuntimeError("stubbed RF dropout mid-dispatch — the air "
                               "went quiet mid-squad")
        from sniffer.spectrum import canonical_json
        return len(canonical_json(packet).encode("utf-8"))


def test_mid_dispatch_transport_death_propagates_and_replays():
    """The mid-roster death contract (the dispatch docstring, verbatim):
    a member's ``send()`` raising mid-comprehension propagates OUT of the
    dispatch as a dispatch-level refusal naming the underlying cause
    (never a swallowed per-row error); the squads flown before the death
    are unwitnessed but REPLAY-SAFE — an idempotent re-dispatch over a
    working vehicle reproduces the very same ``packet_sha256`` witnesses,
    row for row (content-deterministic packets)."""
    from phibed.nanobots import squads
    from phibed.nanobots.results import run_mission

    person = _person()
    d_good = squads.dispatch(person, mission=run_mission(person),
                             transport=_DropoutWire(die_on=10 ** 6))
    shas_first = [row["packet_sha256"] for row in d_good["air"]]
    assert d_good["n_air"] == d_good["n_squads"] > 1

    # the death: the second member's send raises and PROPAGATES with the
    # underlying cause named (dispatch-level refusal, never swallowed)
    with pytest.raises(RuntimeError, match="RF dropout") as died:
        squads.dispatch(person, mission=run_mission(person),
                        transport=_DropoutWire(die_on=2))
    assert "mid-dispatch" in str(died.value)

    # the replay: a working vehicle reproduces the SAME witnesses, row for row
    d_again = squads.dispatch(person, mission=run_mission(person),
                              transport=_DropoutWire(die_on=10 ** 6))
    assert [r["packet_sha256"] for r in d_again["air"]] == shas_first


# -- 9. a dropped dispatch records NOTHING --------------------------------------
def test_dropped_transport_with_roster_records_nothing():
    """A rider follows a DEED: the transport drops before the packet flies,
    so the refusal raises and the row's event log gains NOTHING."""
    from phibed.nanoid.air import TransportDropped, send_instruction
    from phibed.nanoid.roster import Roster

    r = Roster(plan_id="T08-DROP")
    nid = r.issue(step_seq=1, technique="ping_listen", rung=5, digit=4,
                  variant="external-heal", structure="heart")
    with pytest.raises(TransportDropped) as dropped:
        send_instruction(None, nanoid_id=nid, address=(5, 4),
                         directive="BEGIN", protocol="ping_listen",
                         offline=False, roster=r)
    assert "R2_AIR_TRANSPORT_DROPPED_REFUSED" in str(dropped.value)
    assert len(r.row(nid)["events"]) == 1           # the ISSUED event only


# -- appendix: the dropped str is the sealed code (spoken, Law 171) --------------
def test_transport_dropped_str_carries_the_code():
    from phibed.nanoid.air import (R2_AIR_TRANSPORT_DROPPED_REFUSED,
                                   TransportDropped, send_instruction)
    with pytest.raises(TransportDropped) as dropped:
        send_instruction(None, nanoid_id="N1", address=(5, 4),
                         directive="BEGIN", protocol="ping_listen")
    assert R2_AIR_TRANSPORT_DROPPED_REFUSED == "R2_AIR_TRANSPORT_DROPPED_REFUSED"
    assert R2_AIR_TRANSPORT_DROPPED_REFUSED in str(dropped.value)
    assert "dropped" in str(dropped.value).lower()
