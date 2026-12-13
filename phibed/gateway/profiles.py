# -*- coding: utf-8 -*-
"""
phibed/gateway/profiles.py — THE FIVE PACKET PROFILES (T16; LC-03; DoD S4
transport), EXTRACTED to their own module by T17 (EXTRACTION DEBT; LC-04).

T16 authored the layer inside ``phibed/gateway/eigenstate_client.py``; T17
MOVED it here verbatim-in-kind (the records, the refusal, the adapter, the
factory — the honesty prose included) so the ~525-line client stepped back
from its ~550 cliff. THE IMPORT SURFACE IS STABLE: the client re-exports the
layer (import at ITS bottom; this module never imports the client at its
top), so T16's suite imports these names from where they always did and
stays green UNCHANGED. The cycle story is unchanged too: the air lane
(``phibed/nanoid/air.py``) imports the client at its top; the layer reaches
the air's ``_witness_sha`` LAZILY inside the send path; the client resolves
its default vehicle lazily inside the adapter's constructor. Neither order
of first import wedges.

Verdict: [DECLARED] (phibed.campaign.VERDICT_CODES grade). LC-03: the T02
connectivity harvest found ``meldoids↛gateway`` genuinely unbound — the
meldoid lanes (casts, drive rows, telemetry, teacher frames) had NO NAMED
ROUTE onto the gateway transports. These five profiles NAME the routes:
each meldoid lane's traffic gets its address (which transport, which ack
discipline, which packet family, which consumers).

Law 189: coherence crosses each wavelength at fidelity e^(-1/phi) — the
profiles exist BECAUSE the crossing must be made at KNOWN fidelity; each
profile speaks its own discipline so the sender knows what an
acknowledgement means before the first byte flies.

The no-moment-fields law (the T08 replay boundary): the profile layer adds
NO timestamps, nonces or counters into the PACKET BYTES. The packets stay
content-deterministic (two identical sends reproduce the identical
witness); provenance rides the RETURNED envelope, never the wire.

ADDITIVE by construction: the built transports (``ByteWireTransport.send``
included, over in ``eigenstate_client``) are untouched — this layer WRAPS
the built transports, it never rewrites them (the adapter turns the
byte-count return of ``ByteWireTransport.send`` into the ack envelope).

T17 (LC-04) LANDS the FORM consumer: the Foundry's cast-publish goes through
``profile_transport("FORM")`` and owns the not-cast-until-echoed gate AT THE
LANE (``phibed.regen.foundry.publish_cast``) — the wire's ``ack`` is the
sender-deed per the Uniform Ack Law; the LANE checks ``echo``/``echo_note``
and refuses to mark the cast laid until the echo confirms (sealed
``R2_FORM_CAST_UNECHOED_REFUSED``), hold-as-pending otherwise.
"""
from __future__ import annotations

from typing import TYPE_CHECKING

from phibed import GAMMA
from sniffer.spectrum import canonical_json

if TYPE_CHECKING:  # annotation-only: keeps the module graph acyclic
    from phibed.gateway.eigenstate_client import Transport

#: The sealed refusal code for an unnamed route (house grammar: the code
#: rides the raised refusal's str, never a silent clamp).
R2_GATEWAY_PROFILE_UNKNOWN_REFUSED = "R2_GATEWAY_PROFILE_UNKNOWN_REFUSED"


class UnknownProfileRefused(ValueError):
    """An UNKNOWN gateway profile was requested — the route is REFUSED,
    sealed ``R2_GATEWAY_PROFILE_UNKNOWN_REFUSED`` (the str CONTAINS the
    code): the estate's traffic gets its NAMED addresses (LC-03), never an
    anonymous wire. A ``ValueError`` so the broad house net catches it; typed
    so the caller receives DATA (the five DECLARED names) in the message."""


#: The five DECLARED presets — the meldoid estate's named routes onto the
#: gateway transports (LC-03). Keys: ``transport`` (the DECLARED live
#: posture), ``ack`` (the discipline, SPOKEN), ``ack_mode`` (the machine
#: tag the envelope switches on), ``consumers`` (REAL module paths —
#: probed in the estate, never invented), ``packets`` (the packet family),
#: ``spoken`` (the one-line law + verdict grade + predicted adoptions).
PROFILES = {
    "BUILD": {
        "transport": "bytewire",
        "ack": ("deed-ack at the sender; the loopback echo (the envelope's "
                "'echo' key) is the receiver's confirmation — a missing echo "
                "is SPOKEN (echo_note), it does not revoke the send deed"),
        "ack_mode": "echo",
        "consumers": ("phibed.meldoids.compiler",),
        "packets": ("compiler stage packets (the BuildCompiler staged build "
                    "plans: node-lattice doublings, register needs, viability)"),
        "spoken": ("[DECLARED] the compiler/seat-calc stages cross on the built "
                   "byte wire at known fidelity (Law 189); adopted NOW (T16): "
                   "BuildCompiler.compile(gateway_profile='BUILD') publishes "
                   "the plan over this route"),
    },
    "DRIVE": {
        "transport": "bytewire",
        "ack": ("ack-per-row: every drive row is acknowledged individually — "
                "a row sent is a row answered, never a batch blur"),
        "ack_mode": "row",
        "consumers": ("phibed.session",),
        "packets": ("drive rows (the Session drive_table rows: chapter, lane, "
                    "the per-target 528*phi^n frequencies)"),
        "spoken": ("[DECLARED] the drive-table/program rows cross on the built "
                   "byte wire at known fidelity (Law 189); adoption open to the "
                   "drive-lane wiring tasks — the route EXISTS either way"),
    },
    "EAR": {
        "transport": "tcp",
        "ack": ("fire-and-log: the telemetry uplink tolerates EVENTUAL delivery "
                "— the readout is logged with its witness; an unacknowledged "
                "readout is SPOKEN (ack False + reason), never retried forever"),
        "ack_mode": "fire",
        "consumers": ("phibed.nanobots.telemetry",),
        "packets": ("telemetry uplink readouts (the squads' physical + field "
                    "lane deltas, flowing OUT toward the monitor)"),
        "spoken": ("[DECLARED] the sniffer/monitor readouts flow OUT on the "
                   "uplink; the DECLARED live posture is tcp-8165 (the live "
                   "gateway is V2) — profile_transport's default vehicle is "
                   "therefore the byte-wire loopback, HERMETIC unless the "
                   "caller hands a live TcpTransport (the house's tests never "
                   "open sockets; the posture is spoken on every envelope)"),
    },
    "FORM": {
        "transport": "bytewire",
        "ack": ("deed-ack at the sender; the consuming lane (T17) owns the "
                "not-cast-until-echoed gate — the echo (the envelope's "
                "'echo' key) is the receiver's confirmation, graded at the "
                "lane, never at the wire"),
        "ack_mode": "echo",
        "consumers": ("phibed.regen.foundry",),
        "packets": ("Foundry casts (the cast-grid register folds: seats, "
                    "levels, the unified-registry shells)"),
        "spoken": ("[PREDICTED] T17 grafts the Foundry's cast grid onto this "
                   "route (the regen dispatch's cast lane) — declared here so "
                   "the route EXISTS before the graft; the consumer module is "
                   "real (phibed.regen.foundry), the graft is T17's; T17 "
                   "LANDED (LC-04): the publish face is "
                   "phibed.regen.foundry.publish_cast, the not-cast-until-"
                   "echoed gate grades AT THE LANE — an unechoed publish is "
                   "held pending, sealed R2_FORM_CAST_UNECHOED_REFUSED, the "
                   "signed manifest file staying the durable deed"),
    },
    "LEARN": {
        "transport": "bytewire",
        "ack": ("ack-frames: the teacher acknowledges every frame — a frame "
                "without its acknowledgement is re-taught, never skipped"),
        "ack_mode": "frames",
        "consumers": ("phibed.internal.cellular",),
        "packets": ("C20 Hebbian teacher frames (the pattern-teaching frames "
                    "of the field-Hebbian rule: the pattern is the TEACHER)"),
        "spoken": ("[DECLARED] the C20 teacher frames cross on the built byte "
                   "wire at known fidelity (Law 189); the consumer lane is real "
                   "(phibed.internal.cellular, the field-Hebbian code law) — "
                   "frame adoption open to the learning-lane wiring tasks"),
    },
}


class ProfileTransport:
    """The profile ack-envelope adapter OVER a transport vehicle (wrapped,
    never rewritten): ``send(packet) -> dict`` turns the vehicle's byte-count
    return (``ByteWireTransport.send`` returns the wire length, semantics
    untouched) into the ack envelope::

        {"ack": True/False, "profile": <name>, "transport": <posture>,
         "bytes": <int>, "packet_sha256": <64-hex witness of the ACTUAL wire
         bytes>, "spoken": <the discipline, spoken>}

    CONDITIONAL keys, present only on the paths that earn them (state keys
    are ``ack`` + ``error``; the rest decorate)::

        "echo"         BUILD/FORM — the receiver's echo, when one parses;
        "echo_note"    BUILD/FORM — WHY no parseable echo came back;
        "fire_and_log" EAR — the eventually-delivered uplink flag;
        "error"        EAR fire-failure — the named cause of the logged
                       non-delivery (present iff ``ack`` is False).

    THE UNIFORM ACK LAW (sender-deed, never receiver-grade): ``ack`` is
    ALWAYS the sender-deed — the witnessed flight of the bytes from THIS
    end. Echo grade arrives via ``echo``/``echo_note`` and GATES AT THE
    CONSUMING LANE (the wire's ``ack`` never waits on a receiver; a
    BUILD/FORM consumer that must not proceed without an echo checks the
    echo grade itself).

    The witness reuses the air lane's ``_witness_sha`` (T08's honesty grade:
    the hash of the DEED — the bytes that actually hit the vehicle's wire —
    not of the intention; single-writer sequential sends, per that helper's
    own spoken caveat). The no-moment-fields law holds: the packet dict is
    never mutated on the way through; nothing moment-derived enters the
    bytes.
    """

    def __init__(self, profile: str, vehicle: Transport | None = None):
        self.profile = str(profile)
        self.record = dict(PROFILES[self.profile])
        # the vehicle that ACTUALLY flies: the factory's hermetic default is
        # the built ``ByteWireTransport`` — resolved LAZILY from the client
        # module (the extraction keeps this module's top import-free of the
        # client; even for the tcp-postured EAR the default never opens a
        # socket, spoken on the envelope).
        if vehicle is None:
            from phibed.gateway.eigenstate_client import ByteWireTransport
            vehicle = ByteWireTransport(gamma=GAMMA)
        #: the vehicle that ACTUALLY flies
        self.vehicle = vehicle

    @property
    def wire(self):
        """The vehicle's wire (T08: a transport exposes its wire) — ``None``
        for vehicles that carry no readable wire."""
        return getattr(self.vehicle, "wire", None)

    def close(self) -> None:
        self.vehicle.close()

    def _spoken_line(self) -> str:
        return (f"profile {self.profile} ({self.record['transport']} posture, "
                f"{self.record['ack']}; witness = sha256 of the ACTUAL "
                f"transmitted bytes — the deed, not the intention; "
                f"no moment fields ride the packet bytes)")

    def send(self, packet: dict) -> dict:
        mode = self.record["ack_mode"]
        try:
            n_bytes = self.vehicle.send(packet)
        except Exception as exc:  # the vehicle refused/dropped mid-flight
            if mode != "fire":
                # ack-required disciplines die LOUD: a dropped transport
                # refuses the dispatch (the air lane's own grammar), never a
                # silent no-op.
                raise
            return {
                "ack": False, "profile": self.profile,
                "transport": self.record["transport"], "bytes": 0,
                "packet_sha256": None,
                "error": f"{type(exc).__name__}: {exc}",
                "spoken": ("fire-and-log per the EAR discipline: the uplink "
                           "readout could not be delivered ("
                           + f"{type(exc).__name__}: {exc}"
                           + ") — LOGGED and SPOKEN here, never retried "
                             "forever; telemetry tolerates eventual delivery; "
                           + self._spoken_line()),
            }
        sha = self._witness(packet, n_bytes)
        result = {
            "ack": True, "profile": self.profile,
            "transport": self.record["transport"], "bytes": int(n_bytes),
            "packet_sha256": sha,
            "spoken": self._spoken_line(),
        }
        if mode == "echo":
            # the echo is the RECEIVER's confirmation (graded at the consuming
            # lane — the uniform ack law above): pull it from the loopback (it
            # computes the echo from the RECEIVED bytes). Bare packets without
            # the grammar's ``coherence`` field get no parseable echo — the
            # send deed still governs the ack; the absence is SPOKEN, never
            # hidden.
            try:
                result["echo"] = self.vehicle.receive()
            except Exception as exc:
                result["echo"] = None
                result["echo_note"] = ("no parseable echo came back (" +
                    f"{type(exc).__name__}: {exc}" + ") — the loopback echoes "
                    "grammar-shaped packets; the send deed carries the ack")
        elif mode == "fire":
            result["fire_and_log"] = True
            result["spoken"] += ("; fire-and-log: telemetry tolerates eventual "
                                 "delivery — this envelope reports the LOGGED "
                                 "write, not a reader's handshake")
        elif mode == "row":
            result["spoken"] += ("; ack-per-row: THIS acknowledgement answers "
                                 "THIS row")
        elif mode == "frames":
            result["spoken"] += ("; ack-frames: THIS acknowledgement answers "
                                 "THIS teacher frame")
        return result

    def _witness(self, packet: dict, n_bytes: int) -> str:
        """The 64-hex witness of the deed — reused from the air lane (T08);
        lazy import there keeps the module graph acyclic (the air lane imports
        the client module, which re-exports this layer)."""
        from phibed.nanoid.air import _witness_sha
        return _witness_sha(self.vehicle, packet, n_bytes)


def profile_transport(profile: str,
                      vehicle: Transport | None = None) -> ProfileTransport:
    """The profile factory: the NAMED route's transport, ready to fly.

    Args:
        profile: one of the five DECLARED names (``PROFILES``) — anything
            else is refused, sealed ``R2_GATEWAY_PROFILE_UNKNOWN_REFUSED``.
        vehicle: optional DI override — the transport that ACTUALLY flies
            (e.g. a live ``TcpTransport`` for the EAR uplink posture).
            Absent, the factory hands the built ``ByteWireTransport``
            loopback: HERMETIC by default (the house's tests never open
            sockets), even for the tcp-postured profile — whose live
            posture is then SPOKEN on every envelope, never silent.

    Returns:
        The profile's :class:`ProfileTransport` — its ``send(packet)``
        returns the ack envelope whose exact shape + conditional keys are
        documented in THAT class's docstring (the uniform law holding
        throughout: ``ack`` is always the sender-deed; echo grade arrives
        via ``echo``/``echo_note`` and gates at the consuming lane).
    """
    if not isinstance(profile, str) or profile not in PROFILES:
        raise UnknownProfileRefused(
            f"{R2_GATEWAY_PROFILE_UNKNOWN_REFUSED}: the gateway profile "
            f"{profile!r} is not DECLARED — the five named routes are "
            f"{sorted(PROFILES)}; the estate's traffic gets its NAMED "
            f"address, never an anonymous wire (LC-03)")
    return ProfileTransport(profile, vehicle)
