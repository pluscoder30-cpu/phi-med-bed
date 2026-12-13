# -*- coding: utf-8 -*-
"""
phibed/gateway/eigenstate_client.py — the 8165 eigenstate-gateway client (PT2).

Implements the G4 BIOCOUPLE handshake (05_WAVE_CLI_DEVICE.md:135-137):

 map packet upstream -> donor packet accepted -> floor-read inside the
 silence window -> THEN drive chapters may fire. No couple -> no drive.

The client carries the real ``healing_transmission.py`` grammar (the
AGENTS/gaia-unity copy; R3) for ``COHERENCE_TARGET = 0.95``,
``C_THRESHOLD = 0.563263`` and the ``TransmissionStage`` values. The echo is
computed from the RECEIVED bytes — never an arithmetic identity in the client.

TRANSPORTS
 ``ByteWireTransport`` the default: serializes each packet to canonical
  JSON bytes, carries them over an in-process byte wire, and returns the
  far end's echo computed from the received bytes. This is the battery's
  F3 ``GatewayLoopback`` byte-wire model — a live 8165 gateway is a V2
  integration (the honest register says so).
 ``TcpTransport``  a real TCP client for a live gateway-8165.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from phibed import C_TARGET, GAMMA, PHI_INV
from sniffer.spectrum import canonical_json

GATEWAY_PORT = 8165
HANDSHAKE_STEPS = ("map_packet", "donor_packet", "floor_read")

#: The AGENTS copy of the real grammar (MAP.md R3: the med-bed path's copy is
#: not importable — its ionic_cavity / prosperity_abundance deps are missing).
_GRAMMAR_PATH = Path(r"C:\Users\delta\brain\v6\research\AGENTS\gaia-unity")


class Transport:
 """The gateway transport interface."""

 def send(self, packet: dict) -> int:
  raise NotImplementedError

 def receive(self) -> dict:
  raise NotImplementedError

 def close(self) -> None:
  pass


class ByteWireTransport(Transport):
 """The byte-wire loopback: real canonical-JSON packets over an in-process wire.

 Every ``send`` serializes the packet; every ``receive`` reads the wire and
 computes the far end's echo as a function of the RECEIVED bytes.
 """

 def __init__(self, gamma: float = GAMMA):
  self.gamma = float(gamma)
  self.wire = bytearray()
  self.packets_received = 0
  self.bytes_received = 0

 def send(self, packet: dict) -> int:
  data = canonical_json(packet).encode("utf-8")
  self.wire.extend(data)
  return len(data)

 def receive(self) -> dict:
  received = bytes(self.wire)
  self.wire.clear()
  self.packets_received += 1
  self.bytes_received += len(received)
  packet = json.loads(received.decode("utf-8"))
  c_sent = float(packet["coherence"])
  # the pinned bounded saturating echo (Law 206; C_target = 0.95, NOT 1.0)
  c_echo = c_sent + self.gamma * (C_TARGET - c_sent)
  return {
   "schema": "phibed/gateway-echo-v1",
   "gateway": GATEWAY_PORT,
   "grammar": "healing_transmission.py",
   "echo_of": packet.get("id"),
   "accepted": True,
   "C_sent": c_sent,
   "C_echo": c_echo,
   "bytes_received": len(received),
  }


class TcpTransport(Transport):
 """A real TCP client for a live gateway-8165 (V2 integration)."""

 def __init__(self, host: str = "127.0.0.1", port: int = GATEWAY_PORT,
     timeout: float = 5.0):
  self.host = host
  self.port = int(port)
  self.timeout = float(timeout)
  self.sock = None

 def connect(self) -> None:
  import socket
  self.sock = socket.create_connection((self.host, self.port),
            timeout=self.timeout)

 def send(self, packet: dict) -> int:
  if self.sock is None:
   self.connect()
  data = canonical_json(packet).encode("utf-8")
  self.sock.sendall(len(data).to_bytes(4, "big") + data)
  return len(data)

 def receive(self) -> dict:
  if self.sock is None:
   self.connect()
  header = self._recv_exact(4)
  n = int.from_bytes(header, "big")
  data = self._recv_exact(n)
  return json.loads(data.decode("utf-8"))

 def _recv_exact(self, n: int) -> bytes:
  buf = b""
  while len(buf) < n:
   chunk = self.sock.recv(n - len(buf))
   if not chunk:
    raise ConnectionError("gateway closed the connection")
   buf += chunk
  return buf

 def close(self) -> None:
  if self.sock is not None:
   try:
    self.sock.close()
   except OSError:
    pass
   self.sock = None


def load_grammar():
 """Source the REAL ``healing_transmission.py`` grammar (R3).

 Returns the module, or ``None`` when the AGENTS copy is unavailable (the
 client then carries the declared constants).
 """
 if str(_GRAMMAR_PATH) not in sys.path:
  sys.path.insert(0, str(_GRAMMAR_PATH))
 try:
  import healing_transmission as ht
  return ht
 except Exception:
  return None


class EigenstateClient:
 """The 8165 client: the G4 biocouple handshake (map -> donor -> floor-read)."""

 def __init__(self, transport: Transport | None = None,
     gateway: int = GATEWAY_PORT, grammar=None):
  self.gateway = int(gateway)
  self.transport = transport or ByteWireTransport(gamma=GAMMA)
  self.grammar = grammar if grammar is not None else load_grammar()
  self._packet_id = 0

 # -- the grammar constants ----------------------------------------------
 @property
 def coherence_target(self) -> float:
  return float(getattr(self.grammar, "COHERENCE_TARGET", 0.95))

 @property
 def c_threshold(self) -> float:
  return float(getattr(self.grammar, "C_THRESHOLD", 0.563263))

 @property
 def stages(self) -> list[str]:
  stages = getattr(self.grammar, "TransmissionStage", None)
  if stages is None:
   return []
  return [s.value for s in stages]

 # -- the handshake ------------------------------------------------------
 def _map_packet(self, c_sent: float) -> dict:
  self._packet_id += 1
  packet = {
   "schema": "phibed/gateway-packet-v1",
   "gateway": self.gateway,
   "grammar": "healing_transmission.py",
   "grammar_source": ("AGENTS/gaia-unity/healing_transmission.py"
        if self.grammar is not None else "declared"),
   "carrier_dim": 816,
   "upstream": True,
   "id": self._packet_id,
   "coherence": float(c_sent),
  }
  if self.grammar is not None:
   packet["coherence_target"] = self.coherence_target
   packet["c_threshold"] = self.c_threshold
   packet["transmission_stages"] = self.stages
  return packet

 def handshake(self, c_sent: float | None = None,
     floor_reading: float | None = None,
     inside_silence_window: bool = True) -> dict:
  """Run the O5 three-step handshake; return the echo + the step records.

  The floor-read is taken inside the declared silence window (the
  100 ms burst / 900 ms silence cycle the file carries); the reading is
  the live ear's floor (the phi-ground by default — never zero).
  """
  c_sent = float(c_sent) if c_sent is not None else PHI_INV
  floor_reading = (float(floor_reading) if floor_reading is not None
       else PHI_INV)
  # step 1: map packet upstream
  map_packet = self._map_packet(c_sent)
  n_bytes = self.transport.send(map_packet)
  # step 2: donor packet accepted (the far end's echo of the map packet)
  donor = self.transport.receive()
  accepted = bool(donor.get("accepted"))
  c_echo = float(donor.get("C_echo", c_sent))
  # step 3: floor-read inside the silence window
  floor_read = {
   "window": "silence",
   "reading": floor_reading,
   "inside_silence_window": bool(inside_silence_window),
   "source": ("the caller's live floor reading" if floor_reading is not None
        else "declared default (phi-ground)"),
  }
  steps = [
   {"step": "map_packet", "packet": map_packet,
    "bytes_sent": n_bytes},
   {"step": "donor_packet", "accepted": accepted,
    "C_sent": float(donor.get("C_sent", c_sent)),
    "C_echo": c_echo,
    "bytes_received": donor.get("bytes_received")},
   {"step": "floor_read", "payload": floor_read},
  ]
  coupled = bool(accepted and floor_read["inside_silence_window"])
  return {
   "coupled": coupled,
   "gateway": self.gateway,
   "grammar": ("healing_transmission.py"
      if self.grammar is not None else "declared"),
   "C_sent": c_sent,
   "C_echo": c_echo,
   "echo": {"C_sent": c_sent, "C_echo": c_echo,
      "abs_dev": abs(c_echo - c_sent),
      "rel_dev": abs(c_echo / c_sent - 1.0)
      if c_sent else float("inf"),
      "gamma": GAMMA},
   "steps": steps,
   "floor_read": floor_read,
   "transport": type(self.transport).__name__,
   "packets_received": getattr(self.transport,
          "packets_received", 0),
   "bytes_received": getattr(self.transport, "bytes_received", 0),
  }

 def close(self) -> None:
  self.transport.close()


# ---------------------------------------------------------------------------
# THE PROFILE LAYER - MOVED to phibed/gateway/profiles.py (T17 EXTRACTION
# DEBT; LC-04). T16 authored the five packet profiles here; T17 extracted
# them verbatim-in-kind so THIS file stepped back from its ~550-line cliff.
# The import surface is STABLE: the layer is re-exported below, so T16's
# suite imports these names from THIS module and stays green UNCHANGED.
# The re-export sits at the BOTTOM (the layer never imports the client at
# its top; the client's default vehicle + the air's _witness_sha resolve
# lazily over there) - both first-import orders stay cycle-clean and the
# air lane's acyclic story is unchanged.
# ---------------------------------------------------------------------------
from phibed.gateway.profiles import (  # noqa: E402
    PROFILES,
    R2_GATEWAY_PROFILE_UNKNOWN_REFUSED,
    UnknownProfileRefused,
    ProfileTransport,
    profile_transport,
)
