# -*- coding: utf-8 -*-
"""phibed/ears/ — the five software ears (PT3; BUILD_PLAN Task 3).

wifi (Law 189) · telemetry (Law 195) · xrf (Laws 2396/2397/2398) ·
mag (optional, Laws 171/2397) · wave (05 §4 playback readback).

Every ear reports LIVE or DROPPED with a spoken reason; no ear invents a
reading. The contract is imported by PT2 later (MAP.md §5 note 2).
"""
from .contract import (
 LIVE, DROPPED, STATUSES, EarReport, live, dropped, check_contract,
)
from .wifi_ear import WifiEar
from .telemetry_ear import TelemetryEar
from .xrf_ear import XrfEar
from .mag_ear import MagEar
from .wave_ear import WaveEar

#: The five ears by name (the session's ear registry).
EARS = {
 WifiEar.NAME: WifiEar,
 TelemetryEar.NAME: TelemetryEar,
 XrfEar.NAME: XrfEar,
 MagEar.NAME: MagEar,
 WaveEar.NAME: WaveEar,
}

__all__ = [
 "LIVE", "DROPPED", "STATUSES", "EarReport", "live", "dropped",
 "check_contract", "WifiEar", "TelemetryEar", "XrfEar", "MagEar",
 "WaveEar", "EARS",
]
