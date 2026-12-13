# THE LIVE LUNG SESSION — the real adapter, the room, the lungs

**Person:** the owner (live, 2026-11-21) · **The source:** the machine's own Wi-Fi adapter (Intel AX210) reading the room live (`datasets\live\live_wifi_lung2.json`, 435 reads over 90 s) · **Coupled:** True

## 1. THE INSTRUMENTS (the live scan)

- **the radio state (REAL):** RSSI **-62…-62 dBm** (span 0 dB — the link is strong and steady on this adapter, spoken), channel 5.805 GHz.
- **the room's live traffic (REAL):** receive rate **86…103 Mbps** moving through the window (distinct reads [86, 103]), transmit 146…172 Mbps — the room's activity in the field, from the adapter's own counters.
- **the room map (from the live feed, Law 189):** bounded True, 1 reflectors, decay 0.08356147917568912 m, delay spread 0.0 m.
- **the person lane:** count 0, Friis range 29.094347039823063 m — the honest grade: this single-radio RSSI lane resolves the LINK, not the body; person resolution needs the per-subcarrier mesh (ESP32-grade CSI), which is ABSENT on this machine — spoken, never invented. The person the session treats is the owner, present in the room; the lock-on lane that would corroborate him is the absent one.

## 2. THE DIAGNOSTICS (the respiratory chapter + the lung lane)

| code | rung | C | heal delta |
|---|---|---|---|
| J00 | 5 | 0.840479 | +0.109521 |

Targeted (the DBW defects):


## 3. THE CLEANSE + THE REBUILD

cleanse: 0.474301 → 0.914451 on rungs [1, 2, 6] · rebuild: 0.474301 → 0.836675 · full ladder restored: True · checks ok: True

## 4. THE MELDOID MATERIAL PLAN

stages 4 at nodes [6, 12, 24, 48] · viable True · ledger balanced True · exit C 0.95

## 5. THE HEAL + THE HOLD

dose cycles 776 · channel **0.950000000000 → 0.950000000000** · carried True · the hold row: {"t_s": 1, "C": 0.9499999999999953, "held": true, "above_c_crit": true, "carried": true, "n_cycles": 0, "C_target": 0.95, "floor": 0.6180339887498949, "field_state": "PHIBED-DF312D2C2265", "live": null}

---

*The instruments carried the room: the radio state and the traffic rates are the adapter's own read (REAL); the per-subcarrier mesh and the AoA are ABSENT on this radio (spoken). The diagnosis and the heal are the field's declared model, applied to the person present in the scanned room. [RECORDED] for the modeled arms; the live scan is the real radio read.*

*Updated 2026-12-03 — the dates above are this record's own (history). The current system's counts live in `18_CORPORATE_PARITY/PARITY_RESULTS.md`: UI 54/54, corporate 24/24, F1–F8 61/61, DoD 7/7, traceability 800 receipts; the 24-task campaign is SHIPPED (T25 closed the residue, connectivity 16/16); the battery expansion's Family A/B/C are DONE (155 converted tests live) and Family D is in flight. The [RECORDED] tags are unchanged — the modeled arms stay [RECORDED]; the live radio reads stay [REAL].*
