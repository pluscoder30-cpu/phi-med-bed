# -*- coding: utf-8 -*-
"""phibed/gateway/ — the 8165 eigenstate-gateway client (PT2; BUILD_PLAN Task 8).

``eigenstate_client.py`` implements the G4 BIOCOUPLE handshake (05:135-137):

 map packet upstream -> donor packet accepted -> floor-read inside the
 silence window -> THEN drive chapters may fire.

The default transport is the byte-wire loopback (the battery's F3 model); a
live 8165 gateway is a V2 integration (``TcpTransport``).
"""
from .eigenstate_client import (
 EigenstateClient, ByteWireTransport, TcpTransport, Transport,
 GATEWAY_PORT, HANDSHAKE_STEPS,
)

__all__ = [
 "EigenstateClient", "ByteWireTransport", "TcpTransport", "Transport",
 "GATEWAY_PORT", "HANDSHAKE_STEPS",
]
