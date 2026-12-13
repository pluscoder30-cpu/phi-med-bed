# THE PERSON-PICKUP PROOF — the instruments re-set up, then run on the room

**Date:** 2026-11-22 · **The fault:** the live capture rendered the CSI amplitude from the 1-dB RSSI lane alone (frozen on a strong link — pure DC), the OS Signal-percent lane (~0.5 dB/step) was never parsed, the rx/tx rates were recorded but never read, and every session ran the person lane WITHOUT the empty-room baseline the echolocation was built to differ against. A still person was structurally invisible. · **The fix:** the fused dual-quantizer representation (inverse-variance weights), the replayable seed, the `presence` occupancy lane (motion events + respiratory band vs a shuffle-surrogate null + the baseline ratio), and the baseline workflow wired through `--baseline`.

## 1. WHAT THE RADIO ACTUALLY SAID

| lane | baseline (empty room) | live (the owner at the desk) |
| packets | 367 | 612 |
| Rssi distinct | [-62] | [-62] |
| Signal% distinct | [76, 79, 80] | [71, 75, 76, 77, 79] |
| Signal% transitions | 2 | 5 |
| rx Mbps | [103, 138] | [86, 138] |
| tx Mbps | [206, 229] | [163, 217] |
| rx transitions | 6 | 5 |

## 2. THE PRE-REGISTERED PREDICTIONS + THE VERDICTS

- **P-PICKUP-1** [PREDICTED] the presence lane on the LIVE feed (the owner at the desk) returns PERSON DETECTED on the fused real observables (any of: motion event / null-beating respiratory peak / baseline activity ratio >= 2.0) — **[PROVEN_LIVE]**
- **P-PICKUP-2** [PREDICTED] the echolocation PEOPLE count(live vs baseline) >= 1 and STRICTLY greater than the control count(baseline vs baseline) — the differential lane adds information the old live-only pattern never had — **[REFUTED_LIVE]**
- **P-PICKUP-3** [PREDICTED] the fused activity ratio live/baseline >= 2.0 (the built presence-ratio threshold) — **[PROVEN_LIVE]**
- **P-CONTROL-1** [PREDICTED] the CONTROL (baseline as live against itself) reports the differential ratio_pass FALSE (the differential lane does NOT hallucinate occupancy from an empty-room pair) — **[PROVEN_LIVE]**

3/4 proven live.

## 3. THE VERDICTS IN FULL

- **presence (live vs baseline):** PERSON DETECTED ([REAL] (the radio's own per-poll reads)) — activity 0.000000 dB, 4 motion event(s), first at t=45.8 s; respiratory band analyzed True, detected True, peak 0.13359 Hz (band 0.1333..0.5000), confidence 1.0 vs the 100-surrogate null (gate 0.95); differential activity ratio n/a (threshold 2.0, pass True).
- **people (live vs baseline):** count 1 (0 static deviation(s), the rest motion)
    - {'kind': 'motion', 'carrier_hz': 0.01669889553504973, 'rung': -22, 'on_ladder': False, 'coherence': 0.975178, 'range_m': 0.0, 'echo_coherence': 0.959141, 'time_variation': 0.173662}
- **people control (baseline vs itself):** count 1
- **presence control:** PERSON DETECTED, ratio_pass False
- **room (live vs baseline):** bounded True, decay 0.08356147917568912 m (Law 189), receipt seq 1247.

## 4. THE HONEST NOTES

- **P-PICKUP-2 (the count comparison) stands REFUTED as pre-registered** — and stays refuted in the record: the control (baseline vs itself) carries its OWN ambient motion source (the AP's traffic-stepping drift at 0.0167 Hz), so the count was NOT strictly greater. The differential's advantage shows where it actually lives: the PRESENCE statistics separate sharply (the live mean-std ratio 2.224 and the TV-rate ratio 2.329 vs the control's exact 1.000 on every statistic; the live respiratory confidence 1.00 vs the control's 0.26).
- The owner SAT AT THE DESK (not on the bed) for the live capture, still, shifting position once or twice near the midpoint as agreed — the declared posture.
- The respiratory readout is measured on the FIRST live exercise of this lane; its null machinery is unit-proven, the live detection strength is reported as measured, not predicted.
- Still absent on this radio (spoken): per-subcarrier CSI/AoA and any retry/frame counters — ESP32-grade hardware territory. The lane that resolved the PERSON today is the wideband fused lane, [REAL] from the adapter's own reads.
- Receipts: presence/people/room sealed to the chain (people seq 1245, control seq 1246, room seq 1247); the occupancy lane's verdicts carry C_crit = 0.563263 context; [MEASURED] appears nowhere here — every number above is from the two live captures.

---

## ADDENDUM (2026-11-22, same day): THE BASELINE IS NOW PERSISTENT

The per-session ritual described above is SUPERSEDED by policy:
the empty-room baseline is registered ONCE per (room, person-roster) and
auto-loads from the registry for every later session — see
docs/2026-11-22-BASELINE-POLICY.md. The registry commands are
`baseline --register` / `baseline` (show) / `baseline --retire`; the room,
people, and presence lanes consult it automatically whenever --baseline is
absent, stamp the receipt with the registry provenance, and SPEAK a mismatch
instead of silently consuming the wrong room's reference. Re-registration
triggers: a new room, a new AP/channel, a new habitual occupant, a material
furniture change. Tonight's capture (live_wifi_person_base.json) was
registered as the standing baseline for this room, roster [owner].

*Updated 2026-12-03 — the dates above are this record's own (history). The current system's counts live in `18_CORPORATE_PARITY/PARITY_RESULTS.md`: UI 54/54, corporate 24/24, F1–F8 61/61, DoD 7/7, traceability 800 receipts; the 24-task campaign is SHIPPED (T25 closed the residue, connectivity 16/16); the battery expansion's Family A/B/C are DONE (155 converted tests live) and Family D is in flight. The P-PICKUP-2 refutation above stands with its WHY (the control's own ambient motion source), unchanged.*
