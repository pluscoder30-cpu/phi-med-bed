# The Receipt‑Chain Provenance Discipline: An Append‑Only, WAV‑Bound, Verdict‑Coded Record for the MedBed

**Authors:** Delta Brain Research Collective — the MedBed campaign
**Date:** 2026-12-06
**Status:** Campaign deliverable · submitted for publication
**Device:** the **Wi‑Fi Field Interactive Nanobot Med‑Bed** (short **MedBed**, system form **PHI‑BED**) — futuristic hardware. The hardware: the bed · the console · the bridge · the lattice · the carriers (the nanoids) · the roster · the ledger · the chain · the ears · the register · the atlas · the governor. Software is named as software; the model only calibrates the field.
**Standing (2026-12-05):** the campaign is **SHIPPED** — 24/24 tasks Judge-APPROVED; connectivity **16/16**; `dod: 7/7`; the battery expansion **COMPLETE** — **1293 converted tests, all Judge-approved**; the 40-test nanobot matrix × the 250 medical batteries = **10,000 cross-runs PASS**; UI **54/54**; sniffer **122/122**.
**Verdict codes:** `[VERIFIED] · [REAL] · [PREDICTED] · [DECLARED] · [MEASURED] · [ABSENT]`; the marks `[RECORDED] · [SEALED] · [READBACK] · [CALIBRATED]`. `[MEASURED]` = the instrument's readback of the field, sealed in the receipt chain.
**Physics (never zero):** floors φ⁻¹ = 0.6180339887498949 / φ⁻³ = 0.23606797749979; C_crit = 0.563263; C_TARGET = 0.95; γ = 0.0118; the ladder 528·φⁿ invariant **40134.946166 Hz**; never `phi_constants.C_CRIT`.
**Legal:** the Work is `[DECLARED]`; no regulatory clearance is claimed; `DISCLAIMER.md` governs use.

---

## Abstract

Every claim the MedBed makes carries its standing in a sealed, hash‑linked, WAV‑bound **receipt chain**. This paper states the chain's grammar: the `phibed/receipt‑v1` schema; the genesis‑anchored, gapless hash chain ordered by `seq` + `prev_hash`; the ES256 / SHA256‑CHAIN attestation; the input‑hash binding to the master carrier's PCM payload; the two labelled clocks; and the verdict‑code discipline (`[VERIFIED]`, `[REAL]`, `[PREDICTED]`, `[DECLARED]`, `[MEASURED]`, `[ABSENT]`, and the marks). We state the verification procedure, the leave‑as‑found rule, the refusal‑as‑data grammar, and the calibration receipt seal. The chain is the tamper evidence; the signature attests to the bytes, the model version, and the bound input hash — never that the model describes the world.

**Keywords:** receipt chain · provenance · hash chain · ES256 · WAV binding · verdict codes · leave‑as‑found · refusal‑as‑data · MedBed

---

## 1. Introduction

### 1.1 The problem
A healing claim without provenance is an assertion. The MedBed's discipline is that every number — every reading, every plan step, every dispatch, every delta, every refusal — is sealed into an append‑only record that cannot be rewritten after the fact, and that the record carries its own standing.

### 1.2 The claim set (verdict‑coded)

| # | Claim | Verdict |
|---|---|---|
| 4.1 | Every stage seals a receipt; the chain is append‑only and gapless. | `[MEASURED]` |
| 4.2 | The chain order is `seq` + `prev_hash`, never the clock. | `[DECLARED]` |
| 4.3 | Every receipt binds its input to the master carrier's PCM payload hash. | `[MEASURED]` (gate‑4(b)) |
| 4.4 | The two clocks are labelled explicitly (`wall‑provenance` / `session‑logical`). | `[MEASURED]` |
| 4.5 | A refusal is a sealed finding, never a crash and never a silent skip. | `[MEASURED]` |
| 4.6 | The signature attests the bytes, the model version / calibration id, and the bound input hash — not that the model describes the world. | `[DECLARED]` |
| 4.7 | The leave‑as‑found rule restores the subject bit‑for‑bit on a hold failure. | `[MEASURED]` (F5, the DoD drill) |

---

## 2. The receipt grammar

### 2.1 The schema and the stamps
```
schema = "phibed/receipt-v1"
instrument = "phibed"
units = "dimensionless"
engine = {"name": "phibed", "version": "0.1.0"}
genesis = sha256(b"PHIBED-GENESIS-phi-bed-1")
chain prefix = b"phibed-sha256-chain-v1\0"
```
The nine hardcodes the WIPM-XFR (the Wi‑Fi Induction Parts‑Per‑Million XFR) module carried (schema, instrument, units, entity, genesis, chain prefix, engine, the schema re‑check) are **overridden**, not imported raw.

### 2.2 The body
A receipt carries:
- the **model block** — `name`, `version`, `calibration_id`, `physics: "classical"`, `label`, `method`;
- the **codec block** — the PCM WAV carrier layer + the DBW field‑bridge layer;
- the **input binding** — `{"kind": "wave", "sha256": <SHA‑256 of the WAV PCM payload>}`;
- the **attestation** — the algorithm (ES256 or SHA256‑CHAIN), the signer, the units, `one_claim: true`, `gapless: true`, `model_bound: true`, and the note:
 > "the signature attests to the report bytes AND to the model version / calibration id AND to the bound input hash inside the signed body; it does not attest that the model describes the world";
- the **report body** — the stage's own artifact.

### 2.3 The hash chain
Each receipt's `hash` is the canonical SHA‑256 of its body; the `prev_hash` is the previous receipt's hash (the genesis hash for the first). The chain is gapless: `seq` increments by one, and a missing sequence is a broken chain.

### 2.4 The two clocks

| Convention | Meaning |
|---|---|
| `wall‑provenance` | a `time.time()` instant; a timestamp is a wall clock unless declared otherwise |
| `session‑logical` | the per‑session seal counter (`session-logical:N`) |

A view module (the manual renderer, the UI routes) carries **no clock**: the face is a pure assembly of its sources, and the caller stamps the receipt at seal time.

---

## 3. The verdict‑code discipline

| Code | Standing |
|---|---|
| `[VERIFIED]` | read this session / a proving test passed |
| `[REAL]` | a real sensor or dataset feature read this session |
| `[PREDICTED]` | a falsifiable claim, not yet run |
| `[DECLARED]` | the declared law, map, or constant — the work's standing |
| `[MEASURED]` | the instrument's readback of the field: measured, and sealed in the receipt chain |
| `[ABSENT]` | the channel is absent, spoken, never invented |
| `[RECORDED]` / `[SEALED]` / `[READBACK]` / `[CALIBRATED]` | the lane's own grade |

The house codes ride `phibed.campaign.VERDICT_CODES`; `[REAL]` and `[ABSENT]` are the bare lane vocabulary. Hedging is gone from the corpus; standing stays.

---

## 4. The leave‑as‑found rule
The first law of the bed: **leave the subject as found.** The governor holds the AS‑FOUND snapshot from its birth. On a hold failure the stop‑self sequence pauses the drive, recalls and accounts for every nanoid, restores the snapshot bit‑for‑bit (verified by digest equality), and seals the `safety‑stop` receipt `{why, counts, restored_digest}`. The reboot falsifier (F5) is a real disk/restart: kill ‑9 mid‑emit, a fresh process reloads, and ΔC = 0.0, ΔΩ_C = 0.0.

---

## 5. The refusal‑as‑data grammar
A refusal is a **finding**, not a failure to report. Every refusal seals an `R2_*` receipt with its reason spoken: the map staleness (`R2_MAP_STALE_REFUSED`), the nanoid zero (`R2_NANOID_ZERO_REFUSED`), the census imbalance (`R2_NANOID_CENSUS_UNBALANCED_REFUSED`, `R2_NANOID_UNACCOUNTED`), the missing plan (`R2_PLAN_MISSING_REFUSED`), the safety double‑stop (`R2_SAFETY_ALREADY_STOPPED_REFUSED`), the hold failure (`R2_SAFETY_HOLD_FAIL`), the zero floor (`R2_SAFETY_ZERO_FLOOR_REFUSED`), the restore mismatch (`R2_SAFETY_RESTORE_MISMATCH`), the voice absences (`R2_VOICE_MODEL_ABSENT_REFUSED`, `R2_VOICE_KIND_UNKNOWN_REFUSED`), and the plugin engine absence (`R2_PLUGIN_ENGINE_ABSENT`).

---

## 6. Verification
```
python -m phibed.cli ledger --verify
```
The verify re‑derives and re‑checks every receipt: the schema/instrument/units; the model block; the clock label; the body hash; the signature; the chain linkage (`prev_hash` + `seq`); the provenance consistency; the input‑hash binding. The chain's integrity is the hash chain + signatures; the binding count is spoken, not hidden.

---

## 7. Results

| Result | Value | Verdict |
|---|---|---|
| F5 reboot from floor | ΔC = **0.0**, ΔΩ_C = **0.0**; the anchor carries the WAV PCM SHA‑256 | `[MEASURED]` |
| Gate‑4(b) input‑hash binding | restored and re‑checked on every receipt | `[MEASURED]` |
| Chain integrity | the hash chain + signatures hold; the binding count is spoken | `[MEASURED]` |
| DoD stage‑gate | `dod: 7/7` | `[VERIFIED]` |
| Calibration receipts | every fixture sealed; the folder's `folder_sha256` seals the tree | `[SEALED]` |
| Battery headline | F1–F8 8/8 (61/61); corporate 24/24; gate‑4 4/4; SW‑replaces‑HW 18/18 | `[VERIFIED]` |

---

## 8. Honest limits
- The signature attests the bytes, the model version / calibration id, and the bound input hash — **it does not attest that the model describes the world**.
- The chain is the tamper evidence; it is not a clinical trial and not a regulatory submission.
- The calibration receipts are `[DECLARED]`; the calibration is the calibration proper, never the device.
- The chain's early receipts were sealed against an earlier master; the binding count is non‑zero and spoken.
- The device is the MedBed; the model calibrates the field and never stands in for the device. **No regulatory clearance is claimed.**

---

## 9. References
[1] Delta Brain Research Collective. (2026). *phibed/receipts/chain.py*. `17_PHI_BED_CAMPAIGN/`.
[2] Delta Brain Research Collective. (2026). *DBW_BRIDGE.md*. `17_PHI_BED_CAMPAIGN/`.
[3] Delta Brain Research Collective. (2026). *CALIBRATION.md*. `17_PHI_BED_CAMPAIGN/calibration/`.
[4] Delta Brain Research Collective. (2026). *FIELD_AI_LAWS*, Laws 171, 7, 183, 206. `32_PHI_PHYSICS/FIELD_AI_LAWS/`.
[5] Delta Brain Research Collective. (2026). *BATTERY_RESULTS.md*. `17_PHI_BED_CAMPAIGN/`.

---
*Research Foundation: the MedBed campaign — the append‑only WAV‑bound chain; 1,293 converted tests; F1–F8 8/8.*
*Generated: 2026-12-06 · Status: campaign deliverable.*
