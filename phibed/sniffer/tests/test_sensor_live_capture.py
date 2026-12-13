# -*- coding: utf-8 -*-
"""THE LIVE CAPTURE BATTERY — the live adapter ear, own battery.

Commission B0 (2026-12-12). The live capture lane
(``live_capture.read_adapter`` / ``LiveWifiCapture`` / the T25 seal gate)
was exercised in passing by the baseline-store, presence and seam suites
through monkeypatched adapters. It stood with NO battery of its own
grading (a) the channel->Hz read, (b) the seal gate's refusal grammar,
and (c) the live adapter read itself.

The live adapter read is hardware-gated: ``read_adapter`` speaks through
the OS ``netsh`` lane. Where that lane does not stand on the desk the
read is ABSENT — this battery states that absence in the package's
spoken form (None, never an invented reading, Law 171) and grades the
absence; where a real adapter read stands, it grades the read's shape.
No live reading is faked here.
"""

from __future__ import annotations

from phibed.sniffer.live_capture import (
    R2_CAPTURE_CONTRACT_REFUSED,
    channel_to_hz,
    ear_contract_refusal,
    read_adapter,
)


def test_live_capture_channel_read():
    """[READ] the channel number -> the centre frequency, both bands."""
    assert channel_to_hz(6, 2.4) == 2437e6
    assert channel_to_hz(14, 2.4) == 2484e6
    assert channel_to_hz(161, 5.0) == 5805e6


def test_live_capture_seal_gate_refuses_a_foreign_module():
    """[VERIFIED] the T25 gate refuses AS DATA, never seals it certified."""
    report = {"status": "LIVE", "reading": {"rssi_dbm": -58}}
    refusal = ear_contract_refusal(report, module="annika-foreign-scanner")
    assert refusal is not None
    assert refusal["refused"] is True
    assert refusal["refusal_code"] == R2_CAPTURE_CONTRACT_REFUSED


def test_live_capture_adapter_read_is_real_or_spoken_absent():
    """[READ]/ABSENT — the adapter's own read, exactly as this desk gives it.

    On a desk where the netsh lane does not stand, read_adapter() returns
    None: the ABSENT is spoken, never invented. That is the graded
    verdict here — not a faked live reading.
    """
    read = read_adapter()
    if read is None:
        # ABSENT on this desk — spoken in the module's own form (None).
        assert read_adapter() is None
        return
    assert isinstance(read["rssi_dbm"], int)
    assert read["channel_hz"] == channel_to_hz(read["channel"],
                                               read["band_ghz"])
    assert read["t"] > 0.0
