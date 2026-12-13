# THE LIVE CALIBRATION RUN — 2026-12-09

**Owner-run, live, from the owner's room** (on a second computer), brought in as
`assembler/CALIBRATION_RUN_2026-12-09.zip`.

**Provenance:** the zip's SHA-256 is `1B1E71122FB347EE38095D4A30D851CB9875B3F7C8FF0B91C4D78CA32C7D54F6`
(9,036 B, 12 entries). The 12 files here are byte-identical to the zip's entries.
The family-J sealed calibration folder was NOT touched (verified after the extract:
`seal ok: True, fixtures: 7`).

## What it is

Ten captures through the Wi-Fi instrument (`netsh` Signal% per access point, 1 Hz, 60 s
each), run by `calib_center.py --live`:

| files | meaning |
|---|---|
| `calib_empty_1..5.json` | the EMPTY captures — the owner out of the middle of the room |
| `calib_dance_1..5.json` | the DANCE captures — the owner moving at the geometric middle |
| `CENTER_MARK.json` | the aggregate analysis (A-minus-B over the 5 pairs) |

## THE FINDING (honest, measured)

- **22 of 23 Wi-Fi paths: NO-MOVE across all five pairs** — every zero spoken (Law 171).
- The one path that moved: `4a:06:00:47:c8:38` — net movement **+0.0133%**, agreement **5/5**,
  confidence 0.000133.
- **Why:** the body's multipath sits below `netsh`'s integer Signal% floor (~1% resolution) at
  this geometry — **a resolution limit of the commodity ear, not a failure of the method.**
  Five pairs cancelled the drift; nothing was forced.

This independently confirms the estate's own read-lane probe (2026-12-09): on the OS-level
capture the read lane floors rungs 0-7 at exactly φ⁻¹, because the per-subcarrier CSI is
absent on this lane. The commodity ear cannot resolve a body signature at this geometry.

## THE CENTER (the map's middle stands)

**COINCIDE** — cell **(20, 15)**: the centroid == the geometric midpoint.
2.0–2.05 m from the west wall, 1.5–1.55 m from the north wall (between the desk and the
bench). **No path contradicted it.**

## GRADES (the estate's register)

| what | grade |
|---|---|
| the ten captures | `[MEASURED]` — the radio read it, the output shows it |
| the aggregate (A-minus-B) | `[COMPUTED]` on those measurements |
| the center lines | `[DECLARED]` — computed on the declared `ground_truth()` map |

**Zero discipline:** every measured zero is spoken — `NO-MOVE` / `CONSTANT` / `CANCELLED` /
`NO-NET-MOVE` / `UNDETERMINED` — no bare `0.0` anywhere.

## UPGRADE PATH (for a body signature)

1. **dBm RSSI** (WMI) — ~10× finer than integer percent.
2. **A closer AP** whose path crosses the center.
3. **CSI (the ESP32 fleet)** — the per-subcarrier lane the estate's firmware tree already
   points at.

The third is the one that would let the body-move test read the owner's motion directly on
the anatomy; the first two are within the current commodity ear.
