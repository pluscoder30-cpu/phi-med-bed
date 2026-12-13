THE LIVE CALIBRATION RUN - 2026-12-09
=======================================

Ten captures from the owner's room, taken live through the Wi-Fi instrument
(netsh Signal% per access point, 1 Hz, 60 s each), five silent/empty + five
dancing/interleaved, run by the live conductor (calib_center.py --live).

FILES
  calib_dance_1..5.json   the DANCE captures (the owner moving at the
                          geometric middle of the room)
  calib_empty_1..5.json   the EMPTY captures (the owner out of the middle)
  CENTER_MARK.json        the aggregate analysis (A-minus-B over 5 pairs)

THE FINDING (honest, measured)
  22 of 23 Wi-Fi paths: NO-MOVE across all five pairs (spoken, Law 171).
  Top path 4a:06:00:47:c8:38: net movement +0.0133% (agreement 5/5,
  confidence 0.000133). The body's multipath is below netsh's integer
  Signal% floor (~1% resolution) at this geometry - a resolution limit of
  the commodity ear, not a failure of the method. Five pairs cancelled
  drift; nothing was forced.

THE CENTER (the map's middle stands)
  COINCIDE - cell (20, 15): centroid == geometric midpoint.
  2.0-2.05 m from the west wall, 1.5-1.55 m from the north wall
  (between the desk and the bench). No path contradicted it.

GRADES
  captures [MEASURED] (the radio read it, the output shows it)
  aggregate [COMPUTED] on those measurements
  center lines [DECLARED: computed on the declared ground_truth() map]
  zero discipline: every measured zero spoken (NO-MOVE / CONSTANT /
  CANCELLED / NO-NET-MOVE / UNDETERMINED) - no bare 0.0 anywhere.

UPGRADE PATH for a body signature: dBm RSSI (WMI, ~10x finer than integer
percent), a closer AP whose path crosses the center, or CSI (ESP32 fleet).
