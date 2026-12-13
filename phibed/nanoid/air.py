# phibed/nanoid/air.py
# -*- coding: utf-8 -*-
"""phibed/nanoid/air.py — the AIR instruction channel (T08; DoD Stage 4).

The bed's VOICE commanding its swarm. Instructions cross the air to each
nanoid as HASHED packets on the built transport — **hashed packets or
nothing**:

 * the packet is built from the EXISTING eigenstate grammar — the real
   transmission-stage constructor ``EigenstateClient._map_packet``
   (``phibed/gateway/eigenstate_client.py``), which sources the REAL
   ``healing_transmission.py`` grammar (the AGENTS/gaia-unity copy) for
   ``coherence_target`` 0.95, ``c_threshold`` 0.563263 and the seven
   ``TransmissionStage`` values. No wire format is invented here; the
   instruction fields (nanoid_id, the (rung, digit) address, directive,
   protocol [, variant/structure]) ride ON TOP of the built
   ``phibed/gateway-packet-v1`` packet;

 * delivery rides the built ``ByteWireTransport`` — the house's F3
   GatewayLoopback byte-wire model — whose ``send`` serializes the packet
   to canonical JSON bytes; the 64-hex witness is the sha256 of the
   ACTUAL transmitted bytes (taken from the wire itself when the
   transport exposes it — the witness is of the DEED, not the intention);

 * a dropped transport (``None`` on a live send) refuses dispatch with
   the sealed ``R2_AIR_TRANSPORT_DROPPED_REFUSED`` code — never a silent
   no-op: the bed does not shout into a void it cannot hear back from;

 * ``offline=True`` wraps the SAME packet-builder → serialize → hash path
   in the campaign's loopback model (the in-process rehearsal byte wire,
   :class:`RehearsalLoopback`): every row carries the house's
   declared-rehearsal grade ``[MEASURED]`` (``phibed.campaign.
   VERDICT_CODES`` — the same grade the rehearsal gate carries), SAYS
   declared-rehearsal in ``spoken`` on every row, and names the
   ``loopback`` transport it ACTUALLY used — never ``bytewire``. A
   rehearsal never touches the caller's live transport (any transport
   passed beside ``offline=True`` is held aside, and the row says so).

ADDRESSES are (rung, digit) pairs per the plan grammar — passed through
to the packet verbatim-shaped; the address LAW (digits 1-9, rungs >= 1,
φ replaces zero) belongs to the roster lane's ``issue()``/
``_validate_address`` and is NOT re-checked here.

ROSTER INTEGRATION (the T07 judge's rider grammar): with a ``roster``
aboard, the dispatch records an OPAQUE rider ``{"directive",
"packet_sha256"}`` on the row's event log through the lane's own
``Roster.record`` API — never a ``state``-valued key (that would corrupt
the ladder count), never a hand-edited store. A rider follows a DEED:
the recording happens only after the packet actually crossed the wire.

Verdict: [DECLARED] for live dispatch, [MEASURED] for the declared
rehearsal — every row speaks its grade, every send leaves its witness.
"""
from __future__ import annotations

import hashlib
import json
import time

from phibed import PHI_INV
from phibed.gateway.eigenstate_client import (
    ByteWireTransport,
    EigenstateClient,
)
from sniffer.spectrum import canonical_json

#: The refusal codes this lane OWNS (house grammar: code string, spoken
#: reason, no silent clamps).
R2_AIR_TRANSPORT_DROPPED_REFUSED = "R2_AIR_TRANSPORT_DROPPED_REFUSED"
R2_AIR_ADDRESS_SHAPE_REFUSED = "R2_AIR_ADDRESS_SHAPE_REFUSED"

#: The verdict vocabulary — the HOUSE's terms (``phibed.campaign.
#: VERDICT_CODES``), matched exactly: live dispatch is [DECLARED], the
#: offline rehearsal is [MEASURED] (the rehearsal gate's grade).
LIVE_VERDICT = "[DECLARED]"
REHEARSAL_VERDICT = "[MEASURED]"

#: The loopback transport name carried by offline rows (never "bytewire").
LOOPBACK_NAME = "loopback"


class AirRefused(ValueError):
    """Base of the air lane's typed refusals (a ``ValueError`` so the
    broad house net catches it; typed so the caller receives DATA)."""


class TransportDropped(RuntimeError):
    """The dispatch was requested over a DROPPED transport (``None`` on a
    live send) — the air lane refuses, sealing
    ``R2_AIR_TRANSPORT_DROPPED_REFUSED`` (the str CONTAINS the code).
    Operational, not a value problem: the vehicle is absent, so nothing
    flew and NOTHING was recorded."""


class RehearsalLoopback(ByteWireTransport):
    """The declared-rehearsal loopback: the house's own byte-wire loopback
    model (the ``ByteWireTransport`` F3 GatewayLoopback), ridden under the
    ``[MEASURED]`` grade. Everything is inherited — the same canonical
    serialization, the same wire — only the NAME (``loopback``) and the
    grade on the row distinguish it from a live ``bytewire`` dispatch."""

    #: The air-lane vehicle name (named by :func:`_transport_name`).
    AIR_NAME = LOOPBACK_NAME


def _transport_name(transport) -> str:
    """The name the row reports for the vehicle that ACTUALLY flew.

    The lane's own ``AIR_NAME`` wins (the rehearsal loopback names itself
    ``loopback``); otherwise the transport class names itself minus the
    ``Transport`` suffix — ``ByteWireTransport`` speaks ``bytewire``.
    """
    named = getattr(transport, "AIR_NAME", None)
    if isinstance(named, str) and named:
        return named
    cls = type(transport).__name__
    return (cls[:-len("Transport")] if cls.endswith("Transport")
            else cls).lower() or cls.lower()


def _normalize_address(address):
    """Shape the address for the packet — passthrough, never validation.

    The plan grammar passes ``(rung, digit)`` positionally (a 2-sequence);
    an address dict rides verbatim (the roster lane owns the address law:
    digits 1-9, rungs >= 1, φ replaces zero — NOT re-checked here). Any
    other shape is refused loudly — the packet would mislabel the air.
    """
    if isinstance(address, (tuple, list)) and len(address) == 2:
        return {"rung": address[0], "digit": address[1]}
    if isinstance(address, dict):
        return dict(address)
    raise AirRefused(
        f"{R2_AIR_ADDRESS_SHAPE_REFUSED}: the address {address!r} is not "
        f"an air address — the plan grammar is a (rung, digit) pair "
        f"(positional, per the dispatch plan) or an address dict; the "
        f"packet would mislabel the air, so the send is REFUSED")


def _build_packet(*, nanoid_id, address, directive, protocol, variant,
                  structure) -> dict:
    """The instruction packet, built from the EXISTING eigenstate grammar.

    The base is the REAL transmission-stage constructor
    ``EigenstateClient._map_packet`` (a fresh client per packet keeps the
    packet bytes deterministic — the witness hashes bytes, not moments):
    schema ``phibed/gateway-packet-v1``, gateway 8165, the REAL
    ``healing_transmission.py`` grammar + its seven stages, the 816
    carrier dim, the φ-ground coherence φ⁻¹ (Law 171, never zero). The
    fresh-per-packet client also pins the grammar's packet counter at
    ``id: 1`` on every packet — fine for the loopback receiver (which
    correlates through the witness bytes, not the counter); derive the
    id from packet content BEFORE any real gateway correlator exists.
    The instruction rides on top. ``variant``/``structure`` ride only WHEN
    GIVEN (the dispatch plan's ``[+ variant/structure when given]``).
    """
    packet = EigenstateClient()._map_packet(PHI_INV)
    packet["kind"] = "instruction"
    packet["lane"] = "air"
    packet["nanoid_id"] = str(nanoid_id)
    packet["address"] = _normalize_address(address)
    packet["directive"] = str(directive)
    packet["protocol"] = str(protocol)
    if variant is not None:
        packet["variant"] = str(variant)
    if structure is not None:
        packet["structure"] = str(structure)
    return packet


def _witness_sha(vehicle, packet, n_bytes) -> str:
    """The 64-hex witness of the DEED: the sha256 of the bytes that
    ACTUALLY hit the wire.

    When the transport exposes its wire (the built ``ByteWireTransport``
    family does), the last ``n_bytes`` bytes ARE the transmitted deed and
    are hashed directly; otherwise the same canonical serialization the
    built transports perform in ``send`` is hashed (identical bytes for
    the ``ByteWireTransport``/``TcpTransport`` pair — both serialize with
    ``sniffer.spectrum.canonical_json``). Single-writer sequential sends
    are assumed — the last ``n_bytes`` of a shared wire are this deed
    only under one writer; interleaved writers would need the
    ``canonical_json`` fallback explicitly.
    """
    wire = getattr(vehicle, "wire", None)
    if (isinstance(wire, bytearray) and isinstance(n_bytes, int)
            and 0 < n_bytes <= len(wire)):
        transmitted = bytes(wire[len(wire) - n_bytes:])
    else:
        transmitted = canonical_json(packet).encode("utf-8")
    return hashlib.sha256(transmitted).hexdigest()


def send_instruction(transport, *, nanoid_id, address, directive, protocol,
                     variant=None, structure=None, offline=False, roster=None,
                     now=None) -> dict:
    """Send ONE instruction packet across the air; return the witnessed row.

    Args:
        transport: the delivery vehicle — the built
            :class:`~phibed.gateway.eigenstate_client.ByteWireTransport`
            (adapted to its ``send(packet: dict) -> int`` signature as-is;
            the class is never bent). ``None`` on a live send raises
            :class:`TransportDropped` (never a silent no-op).
        nanoid_id: the commanded soul's id (opaque at this layer; the
            squads lane passes its member squad ids).
        address: the (rung, digit) pair per the plan grammar (or an
            address dict, passed through).
        directive: the command word (e.g. ``"BEGIN"``).
        protocol: the protocol name (e.g. ``"ping_listen"``).
        variant: optional variant/structure riders — packed WHEN GIVEN.
        structure: see ``variant``.
        offline: ``True`` wraps the SAME packet-builder → serialize →
            hash path in the campaign's rehearsal loopback
            (:class:`RehearsalLoopback`): the row grades ``[MEASURED]``,
            speaks declared-rehearsal, and names the ``loopback``
            transport it actually used — never ``bytewire``. A transport
            passed beside ``offline=True`` is HELD ASIDE (spoken).
        roster: optional :class:`~phibed.nanoid.roster.Roster` — the
            dispatch is recorded as the opaque rider
            ``{"directive", "packet_sha256"}`` via ``Roster.record`` (the
            T07 judge's rider grammar; no ``state`` key, ladder intact).
            Only a flown packet is recorded — a dropped transport
            records nothing.
        now: optional wall ts for ``sent_ts`` (provenance only — it never
            feeds the packet bytes, so the witness stays deterministic).

    Returns the result row::

        {"nanoid_id": <the commanded soul's id>,
         "transport": <vehicle name — "bytewire" live, "loopback" rehearsal>,
         "transport_class": ..., "offline": bool,
         "packet_sha256": <64-hex of the ACTUAL transmitted bytes>,
         "sent_ts": <wall epoch>, "verdict": "[DECLARED]"|"[MEASURED]",
         "spoken": <the row's honesty speech>,
         "packet": <the canonical packet dict that crossed the wire>,
         "bytes_sent": <int>,
         ["held_aside": <spoken — a passed transport held from a rehearsal>]
         ["roster_recorded", "roster_rider": <when a roster was aboard>]}
    """
    sent_ts = time.time() if now is None else float(now)
    packet = _build_packet(nanoid_id=nanoid_id, address=address,
                           directive=directive, protocol=protocol,
                           variant=variant, structure=structure)
    if offline:
        vehicle = RehearsalLoopback()
        verdict = REHEARSAL_VERDICT
        spoken = (
            "DECLARED-REHEARSAL on the campaign loopback (the in-process "
            "rehearsal byte wire, the ByteWireTransport GatewayLoopback "
            "model ridden under the [MEASURED] grade): the SAME "
            "packet-builder -> serialize -> hash path ran as the live "
            "air, delivery stayed inside the loopback, and this row is "
            "never reported as bytewire-live")
    else:
        if transport is None:
            raise TransportDropped(
                f"{R2_AIR_TRANSPORT_DROPPED_REFUSED}: the air transport "
                f"is DROPPED (None) — the dispatch is REFUSED (hashed "
                f"packets or nothing: the bed does not shout into a void "
                f"it cannot hear back from; hand the lane a "
                f"ByteWireTransport, or declare offline=True for the "
                f"campaign's declared-rehearsal loopback)")
        vehicle = transport
        verdict = LIVE_VERDICT
        spoken = (
            "the air carried the instruction as a HASHED packet on the "
            "built transport (the ByteWireTransport byte wire): the "
            "eigenstate-grammar packet was serialized canonically, sent, "
            "and witnessed by the sha256 of the ACTUAL transmitted bytes "
            "(the witness is of the deed, not the intention; dropped "
            "transports refuse dispatch, never a silent no-op)")
    n_bytes = vehicle.send(packet)
    result = {
        "nanoid_id": str(nanoid_id),
        "transport": _transport_name(vehicle),
        "transport_class": type(vehicle).__name__,
        "offline": bool(offline),
        "packet_sha256": _witness_sha(vehicle, packet, n_bytes),
        "sent_ts": sent_ts,
        "verdict": verdict,
        "spoken": spoken,
        "packet": packet,
        "bytes_sent": int(n_bytes),
    }
    if offline and transport is not None:
        result["held_aside"] = (
            "the caller's transport was HELD ASIDE during the rehearsal "
            "- the declared-rehearsal delivery used the campaign loopback "
            "only (a rehearsal never touches the live lane)")
    if roster is not None:
        rider = {"directive": str(directive),
                 "packet_sha256": result["packet_sha256"]}
        roster.record(str(nanoid_id), rider)
        result["roster_recorded"] = True
        result["roster_rider"] = dict(rider)
    return result


if __name__ == "__main__":  # pragma: no cover
    row = send_instruction(None, nanoid_id="N1", address=(5, 4),
                           directive="BEGIN", protocol="ping_listen",
                           offline=True)
    print(json.dumps(row, indent=2, ensure_ascii=True, default=str))
