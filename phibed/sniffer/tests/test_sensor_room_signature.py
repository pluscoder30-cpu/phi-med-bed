# -*- coding: utf-8 -*-
"""THE ROOM SIGNATURE BATTERY — the room's scan signature, own battery.

Commission B0 (2026-12-12). The room signature
(``room_signature.room_signature``: chapter = the dominant echo's range
bin, lane = the channel's band label, frame = the last packet's timestamp
in the frame's units, coherence = the echo map's total Law-189 coherence)
stood with NO battery of its own in the sniffer's home — it was touched
only in passing by the register seed suite and a seam-wiring mention.
This battery exercises the signature's own read and grades it.

Every fixture is [RECORDED] (the declared recorder), never a hardware
capture. An empty capture is DROPPED with the sealed refusal code
R2_ROOM_SIG_EMPTY_REFUSED — graded as spoken, never filled in.
"""

from __future__ import annotations

from phibed import PHI_INV
from phibed.sniffer.csi_io import CsiSeries
from phibed.sniffer.record import simulate_series
from phibed.sniffer.room_signature import (
    R2_ROOM_SIG_EMPTY_REFUSED,
    room_signature,
)


def test_room_signature_reads_the_scan():
    """[READ] the signature is read from the echo map + the timestamps."""
    s = simulate_series(n_people=1, seed=81)
    sig = room_signature(s)
    assert sig["refused"] is False
    assert sig["chapter"] >= 1
    assert sig["lane"] == f"{s.channel_hz / 1e9:.3f}GHz_roomlane"
    assert sig["n_packets"] == s.n_packets
    assert sig["coherence"] > 0.0  # the floor is never zero (Law 171)
    assert sig["frame"] >= 0


def test_room_signature_same_scan_same_signature():
    """[VERIFIED] the same scan -> the same signature (determinism)."""
    s = simulate_series(n_people=2, seed=82)
    assert room_signature(s) == room_signature(s)


def test_room_signature_empty_capture_is_dropped_spoken():
    """[VERIFIED] an empty capture is DROPPED, in the package's spoken form."""
    import numpy as np
    empty = CsiSeries(
        timestamps=np.zeros(0), amplitude=np.zeros((0, 56)),
        phase=np.zeros((0, 56)), channel_hz=5.805e9, bandwidth_hz=20e6,
        module="wifi6e-ap", certified=True,
        source="[RECORDED] the empty capture (declared)")
    assert empty.n_packets == 0
    sig = room_signature(empty)
    assert sig["refused"] is True
    assert sig["refusal_code"] == R2_ROOM_SIG_EMPTY_REFUSED
    assert sig["floor"] == PHI_INV
    assert room_signature(None)["refusal_code"] == R2_ROOM_SIG_EMPTY_REFUSED
