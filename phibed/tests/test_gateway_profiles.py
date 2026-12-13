# phibed/tests/test_gateway_profiles.py
# -*- coding: utf-8 -*-
"""The five gateway packet profiles (T16; LC-03; DoD S4 transport).

The T02 connectivity harvest found ``meldoids↛gateway`` genuinely unbound:
the meldoid lanes (casts, drive rows, telemetry, teacher frames) had NO
NAMED ROUTE onto the gateway transports. T16 names the five packet profiles
— BUILD / DRIVE / EAR / FORM / LEARN — and wires each to its consumer: the
meldoid estate's traffic gets its addresses.

House rules honored here: hermetic transports only (no live sockets), the
witness is the sha256 of the ACTUAL wire bytes (the T08 equivalence), no
moment-derived fields ever enter packet bytes (replay-safe), and every
refusal is sealed (``R2_GATEWAY_PROFILE_UNKNOWN_REFUSED``), never silent.
"""
from __future__ import annotations

import hashlib
import importlib
import re

import pytest

from phibed.campaign import VERDICT_CODES
from phibed.gateway.eigenstate_client import (
    ByteWireTransport,
    ProfileTransport,
    PROFILES,
    R2_GATEWAY_PROFILE_UNKNOWN_REFUSED,
    UnknownProfileRefused,
    profile_transport,
)
from phibed.meldoids import BuildCompiler
from sniffer.spectrum import canonical_json

PROFILE_NAMES = ("BUILD", "DRIVE", "EAR", "FORM", "LEARN")


class _DecliningVehicle:
    """A HERMETIC failing loopback: every send is declined (a stand-in for
    a dead uplink — no socket, no noise, nothing to clean up)."""

    wire = bytearray()

    def send(self, packet: dict) -> int:
        raise ConnectionError("the uplink is down (declined)")

    def receive(self) -> dict:  # pragma: no cover — never reached
        raise ConnectionError("nothing was ever sent")

    def close(self) -> None:
        pass


# ---------------------------------------------------------------------------
# Plan-verbatim (the LC-03 profile roundtrip)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("prof", ["BUILD", "DRIVE", "EAR", "FORM", "LEARN"])
def test_profile_roundtrip(prof):
    assert prof in PROFILES
    t = profile_transport(prof)
    r = t.send({"kind": prof.lower(), "rung": 5}); assert r["ack"] is True


# ---------------------------------------------------------------------------
# 1. The five profiles: declared shapes, real consumers, spoken disciplines
# ---------------------------------------------------------------------------
def test_five_profiles_declared_with_disciplines_and_real_consumers():
    assert tuple(sorted(PROFILES)) == PROFILE_NAMES
    for name in PROFILE_NAMES:
        rec = PROFILES[name]
        # the contract keys, all present, all spoken
        for key in ("transport", "ack", "ack_mode", "consumers",
                    "packets", "spoken"):
            assert key in rec and rec[key], (name, key)
        assert rec["transport"] in ("bytewire", "tcp"), (name, rec["transport"])
        # the consumers are REAL module paths — probed, importable, never
        # invented (LC-03: the estate's lanes get their ADDRESSES)
        assert isinstance(rec["consumers"], tuple) and rec["consumers"]
        for module_path in rec["consumers"]:
            importlib.import_module(module_path)  # ImportError == a lie
        # the verdict grade is the HOUSE's term, never re-spelled
        grade = rec["spoken"].split("]", 1)[0] + "]"
        assert grade in VERDICT_CODES, (name, grade)
    # the five disciplines are five DIFFERENT sentences (each profile names
    # its own ack law; no blurred shared boilerplate)
    acks = [PROFILES[n]["ack"] for n in PROFILE_NAMES]
    assert len(set(acks)) == 5
    # the acknowledgment modes: echo(E)/row(D)/fire(EAR)/frames(L)
    modes = {n: PROFILES[n]["ack_mode"] for n in PROFILE_NAMES}
    assert modes == {"BUILD": "echo", "DRIVE": "row", "EAR": "fire",
                     "FORM": "echo", "LEARN": "frames"}
    # the predicted adoption is SPOKEN where it is predicted (T17 = FORM)
    assert "PREDICTED" in PROFILES["FORM"]["spoken"]
    assert "T17" in PROFILES["FORM"]["spoken"]
    # ...and the adopted-now route is spoken too (T16 = BUILD on the
    # compiler, the natural seam this task wired)
    assert "phibed.meldoids.compiler" in PROFILES["BUILD"]["consumers"]


# ---------------------------------------------------------------------------
# 2. The unknown profile refuses, sealed — never a silent anonymous wire
# ---------------------------------------------------------------------------
def test_unknown_profile_refused_sealed():
    for bad in ("SPARKLE", "", None, 7, "build"):  # names are CASE-EXACT
        with pytest.raises(UnknownProfileRefused) as raised:
            profile_transport(bad)
        assert R2_GATEWAY_PROFILE_UNKNOWN_REFUSED in str(raised.value)
        assert "BUILD" in str(raised.value)  # the five names ride along
        assert "LEARN" in str(raised.value)
    # and the refusal is a ValueError (the broad house net catches it)
    assert issubclass(UnknownProfileRefused, ValueError)


# ---------------------------------------------------------------------------
# 3. Witness honesty: the sha256 of the ACTUAL wire bytes (T08 equivalence)
# ---------------------------------------------------------------------------
def test_witness_matches_actual_wire_bytes():
    t = profile_transport("DRIVE")  # per-row ack pulls NO echo — the wire
    packet = {"kind": "drive", "row": 1, "hz": 40134.946166}
    r = t.send(packet)
    # the deed, read straight off the vehicle's wire (last `bytes` sent)
    wire_slice = bytes(t.vehicle.wire)[-r["bytes"]:]
    assert hashlib.sha256(wire_slice).hexdigest() == r["packet_sha256"]
    # the T08 equivalence: same bytes as the canonical serialization
    assert wire_slice == canonical_json(packet).encode("utf-8")
    assert hashlib.sha256(
        canonical_json(packet).encode("utf-8")).hexdigest() == r["packet_sha256"]
    assert re.fullmatch(r"[0-9a-f]{64}", r["packet_sha256"])


def test_envelope_adapts_the_byte_count_never_rewrites_the_sender():
    """Wrap, don't rewrite: the vehicle's ``send`` return (its byte count)
    rides the envelope verbatim — the profile layer adapts, the built
    transport semantics stay untouched."""
    vehicle = ByteWireTransport()
    t = profile_transport("DRIVE", vehicle=vehicle)
    packet = {"kind": "raw", "x": 1}
    assert vehicle.send(packet) == len(  # the sender's contract: byte count
        canonical_json(packet).encode("utf-8"))
    before = len(vehicle.wire)
    r = t.send(packet)
    assert r["bytes"] == len(canonical_json(packet).encode("utf-8"))
    assert r["bytes"] == len(vehicle.wire) - before  # the wire grew by EXACTLY
    # the sent packet — the layer added nothing to the stream
    # the echo is the RECEIVER's confirmation (the uniform ack law: ack =
    # the sender-deed) — observing the received grammar packet
    echo_vehicle = ByteWireTransport()
    et = profile_transport("BUILD", vehicle=echo_vehicle)
    grammar_packet = {"kind": "build", "rung": 5, "coherence": 0.6180339887498949}
    er = et.send(grammar_packet)
    assert er["echo"] is not None and er["echo"]["accepted"] is True
    assert er["echo"]["C_sent"] == 0.6180339887498949
    assert er["echo"]["C_echo"] > er["echo"]["C_sent"]  # the Law-206 echo
    # ...and consuming the echo drained the wire (the loopback was heard)
    assert len(echo_vehicle.wire) == 0


# ---------------------------------------------------------------------------
# 4. EAR fire-and-log: the unacked send is FALSE + SPOKEN, hermetic
# ---------------------------------------------------------------------------
def test_ear_fire_and_log_unacked_is_spoken_false():
    t = profile_transport("EAR", vehicle=_DecliningVehicle())
    r = t.send({"kind": "ear", "lane": "physical", "delta": 0.0})
    assert r["ack"] is False                       # tolerated, not hidden
    assert r["packet_sha256"] is None              # nothing flew, no fake deed
    assert r["bytes"] == 0
    assert "uplink is down" in r["error"]          # the cause is named
    assert "LOGGED" in r["spoken"] and "eventual delivery" in r["spoken"]
    # ...and an ack-required discipline refuses the SAME vehicle LOUDLY
    # (a dropped transport refuses the dispatch — the air lane's grammar)
    loud = profile_transport("BUILD", vehicle=_DecliningVehicle())
    with pytest.raises(ConnectionError):
        loud.send({"kind": "build", "rung": 5})


def test_ear_working_uplink_acks_true_with_eventual_delivery_spoken():
    t = profile_transport("EAR")
    r = t.send({"kind": "ear", "lane": "field", "delta": 0.01})
    assert r["ack"] is True and r["fire_and_log"] is True
    assert "eventual delivery" in r["spoken"]
    assert re.fullmatch(r"[0-9a-f]{64}", r["packet_sha256"])


# ---------------------------------------------------------------------------
# 5. Opt-in neutrality: the BUILD compiler without the profile is legacy
# ---------------------------------------------------------------------------
_LEGACY_STOCK = {"Fe": 100.0, "Ag": 100.0, "Ti": 100.0, "Zn": 100.0,
                 "Ce": 100.0, "Si": 100.0}


def _compiler() -> BuildCompiler:
    return BuildCompiler(structure="phantom_rung5", rungs=(5,),
                         extent_mm=40.0, target_nodes=48)


def test_opt_in_neutrality_build_compiler_legacy_byte_identical():
    legacy = _compiler().compile(0.6180339887498949, 50.0, _LEGACY_STOCK)
    explicit_none = _compiler().compile(0.6180339887498949, 50.0,
                                        _LEGACY_STOCK, gateway_profile=None)
    # no profile arg == explicit None == the pre-T16 plan, byte for byte
    assert canonical_json(legacy) == canonical_json(explicit_none)
    assert "gateway_publish" not in legacy  # no half-spoken keys, ever
    # the pre-existing suites stay green on the SAME default path (the
    # meldoids suite + the air suite exercise these lanes untouched)


def test_opt_in_publish_adds_only_the_envelope_and_is_replay_safe():
    c = _compiler()
    legacy = c.compile(0.6180339887498949, 50.0, _LEGACY_STOCK)
    opt1 = _compiler().compile(0.6180339887498949, 50.0, _LEGACY_STOCK,
                               gateway_profile="BUILD")
    opt2 = _compiler().compile(0.6180339887498949, 50.0, _LEGACY_STOCK,
                               gateway_profile="BUILD")
    # the opt-in adds EXACTLY one key; the interior stays byte-identical
    assert set(opt1) - set(legacy) == {"gateway_publish"}
    stripped = {k: v for k, v in opt1.items() if k != "gateway_publish"}
    assert canonical_json(stripped) == canonical_json(legacy)
    # the publish envelope: acked, witnessed, BUILD-named
    pub = opt1["gateway_publish"]
    assert pub["ack"] is True and pub["profile"] == "BUILD"
    assert re.fullmatch(r"[0-9a-f]{64}", pub["packet_sha256"])
    # replay-safe: no moment fields — two compiles witness the SAME bytes
    assert pub["packet_sha256"] == opt2["gateway_publish"]["packet_sha256"]
    assert "AS COMPILED" in pub["published_shape"]


def test_opt_in_unknown_profile_refuses_through_the_consumer():
    with pytest.raises(UnknownProfileRefused) as raised:
        _compiler().compile(0.6180339887498949, 50.0, _LEGACY_STOCK,
                            gateway_profile="CASTS")
    assert R2_GATEWAY_PROFILE_UNKNOWN_REFUSED in str(raised.value)


# ---------------------------------------------------------------------------
# 6. The tcp-postured profile: hermetic by default, posture SPOKEN
# ---------------------------------------------------------------------------
def test_tcp_postured_profile_defaults_hermetic_no_socket():
    assert PROFILES["EAR"]["transport"] == "tcp"
    t = profile_transport("EAR")          # NO vehicle handed in
    # the default vehicle is the built byte-wire loopback — never a socket
    assert isinstance(t.vehicle, ByteWireTransport)
    assert getattr(t.vehicle, "sock", None) is None
    # the posture is SPOKEN on the record and on the envelope, not silent
    assert "tcp-8165" in PROFILES["EAR"]["spoken"]
    assert "HERMETIC" in PROFILES["EAR"]["spoken"]
    r = t.send({"kind": "ear", "lane": "field"})
    assert r["ack"] is True and "tcp" in r["spoken"]
    assert getattr(t.vehicle, "sock", None) is None  # still no socket, after


def test_profile_transport_accepts_di_override_and_exposes_the_wire():
    vehicle = ByteWireTransport()
    t = profile_transport("LEARN", vehicle=vehicle)
    assert t.wire is vehicle.wire          # T08: the transport exposes .wire
    r = t.send({"kind": "learn", "frame": 1, "pattern": "rung5"})
    assert r["ack"] is True and "teacher frame" in r["spoken"]


# ---------------------------------------------------------------------------
# 7. The no-moment-fields replay boundary: packets gain NOTHING on the way
# ---------------------------------------------------------------------------
def test_packets_gain_nothing_moment_free_and_idempotent():
    t1, t2 = profile_transport("DRIVE"), profile_transport("DRIVE")
    packet = {"kind": "drive", "row": 2, "chapter": 3, "lane": "A"}
    keys_before = frozenset(packet)
    r1, r2 = t1.send(packet), t2.send(packet)
    assert frozenset(packet) == keys_before        # the caller's dict: unmuted
    assert r1["packet_sha256"] == r2["packet_sha256"]  # identical bytes,
    # identical witnesses — no timestamps/nonces/counters entered the wire
    a, b = profile_transport("FORM"), profile_transport("FORM")
    ra, rb = a.send({"kind": "form", "seats": [1, 2, 3]}), \
        b.send({"kind": "form", "seats": [1, 2, 3]})
    assert ra["packet_sha256"] == rb["packet_sha256"]
