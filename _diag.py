# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, ".")
from phibed.sniffer.tests.test_echolocation import _controlled_cir_series
from phibed.sniffer.room import build_room_map
from phibed.sniffer.echolocation import estimate_echolocation

baseline = _controlled_cir_series([(2, 1.0), (5, 0.6)])
live = _controlled_cir_series([(2, 1.0), (5, 0.6), (9, 0.4)])
echo = estimate_echolocation(live, baseline)
print("estimate_echolocation keys:", list(echo.keys()))
print("echo_map keys:", list((echo.get("echo_map") or {}).keys()))
rm = build_room_map(live, baseline=baseline)
print("room_map keys:", list(rm.keys()))
print("room echo_map keys:", list((rm.get("echo_map") or {}).keys()))
