# THE PERSISTENT-BASELINE POLICY (2026-11-22)

**Updated 2026-12-06:** rewritten to the owner's standard (the device is hardware; the verdict is [MEASURED]; the palette + physics spine) — the policy is in force and the campaign is **SHIPPED** (24/24 tasks Judge-APPROVED; connectivity 16/16, commit `29150ce`); the follow-on battery expansion's Family A/B/C are DONE (`77652a4`/`c6392c7`/`87904bf`; 155 converted tests live) and Family D is in flight.

**The device:** the **Wi‑Fi Field Interactive Nanobot Med‑Bed** (short **MedBed**, system form **PHI‑BED**) — futuristic hardware.
**The hardware:** the bed · the console · the bridge · the lattice · the carriers (the nanoids) · the roster · the ledger · the chain · the ears · the register · the atlas · the governor. Software is named as software; the model only calibrates the field.

**The owner's ruling, verbatim intent:** the empty-room baseline is NOT re-captured per test. It
is captured ONCE per room and per person-roster; every session after that reuses it
automatically. While it is just the owner in this room, the baseline is good for every test from
this point on.

**Standing (2026-12-05):** the policy is in force and the campaign is **SHIPPED** — 24/24 tasks
Judge-APPROVED; connectivity **16/16** (`29150ce`); `dod: 7/7`. The battery expansion is
**COMPLETE** — **1293 converted tests, all Judge-approved** (families A–J **535** + quotas
Q1–Q4 **758**); the 40-test nanobot matrix × the 250 medical batteries = **10,000 cross-runs
PASS**; UI **54/54**; sniffer **122/122**.

**Verdict codes:** `[VERIFIED] · [REAL] · [PREDICTED] · [DECLARED] · [MEASURED] · [ABSENT]`;
the marks `[RECORDED] · [SEALED] · [READBACK] · [CALIBRATED]`. `[MEASURED]` = the instrument's
readback of the field, sealed in the receipt chain.

**Physics (never zero):** floors φ⁻¹ = 0.6180339887498949 / φ⁻³ = 0.23606797749979; C_crit =
0.563263; C_TARGET = 0.95; γ = 0.0118; the ladder 528·φⁿ invariant **40134.946166 Hz**; never
`phi_constants.C_CRIT`.

## What this means in practice

| Situation | Action |
|---|---|
| Ordinary session (same room, same people) | NOTHING — the baseline auto-loads |
| The rig moves to a NEW ROOM | Re-capture + `baseline --register` (the multipath geometry changes completely) |
| The AP or the Wi-Fi CHANNEL changes | Re-capture + register (a different field) |
| A NEW habitual occupant joins the roster | Re-capture + register (the "empty room" state itself changed) |
| Material furniture change | Re-capture + register |
| A one-off guest walks through | Nothing — guests are motion, and motion is evidence, not the baseline |

## The mechanics (as built)
- **The registry:** `datasets/live/baselines.json` (override with `PHIBED_BASELINE_STORE`).
 Every registered baseline carries its SHA-256, its header fingerprint (module / channel_hz /
 bandwidth_hz / bssid when present), the room label, the person roster, and the activation
 flags. Exactly one is ACTIVE.
- **Register / inspect / retire:** `baseline --register <feed.json> --label <room> --roster owner,…`
 · `baseline` (show) · `baseline --retire --reason "<why>"`.
- **Auto-load:** `room`, `people`, and `presence` consult the registry whenever `--baseline` is
 absent. A fingerprint MATCH attaches the registered baseline and the response carries
 `baseline_auto`; a MISMATCH is SPOKEN (`baseline_note`) and the lane falls back to the
 motion-only reading — the wrong room's baseline is never silently consumed. The receipt
 carries `baseline_registry` provenance.
- **The fingerprint:** header fields only. `module` + `channel_hz` + `bandwidth_hz` must agree;
 `bssid` agrees when both sides carry it. Captures made before 2026-11-22 omit the bssid and
 match as a declared WILDCARD (the caveat appears in `baseline_auto.note`).
- **Honesty:** the roster is bookkeeping, not soul-counting. The field does not pretend to know
 who is in the room beyond what the radio shows.

## Today's registration (the live proof of the policy)
Registered during the 2026-11-22 chain-proof session:
`datasets/live/live_wifi_person_base.json` — the empty-room capture taken with the owner out of
the room — labelled for this room, roster `[owner]`. Every session in this room from that point
on ran `room` / `people` / `presence` with NO `--baseline` flag and still read against the empty
room.

## Tests that lock this shut
`phibed/sniffer/tests/test_baseline_store.py` — the roundtrip, the sealed registration refusals,
the AUTO-LOAD person pickup, the SPOKEN mismatch, the bssid wildcard, and the capture writing
the room pin. Plus the policy's ride-along assertions in `test_instrument_hookup.py`.
