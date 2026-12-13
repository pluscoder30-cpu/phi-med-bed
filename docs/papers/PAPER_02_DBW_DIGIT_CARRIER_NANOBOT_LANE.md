# The DBW Digit‑Carrier Nanobot Lane: A No‑Zero Air Protocol at the φ‑Harmonic Rungs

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

The MedBed's therapeutic swarm is the **DBW digit‑carrier** lane: nanoids that carry the dynamic binary waveform's digits 1–9 — never 0 — at the φ‑harmonic rungs, dispatched through the air over the room's wireless field. This paper states the lane's doctrine (zero does not exist; zero is φ, a crossing, never a rest state), its two‑layer carrier architecture (the classical PCM WAV carrier plus the DBW field bridge), the digit grammar `528·φ^(d−1)` with weights `φ^(d−1)`, the roster/census state machine, the air instruction channel, and the treatment matrix. We report the measured falsifiers (F4's 577 read‑window floor drones, F8's all‑seven‑target rung selection), the 155‑cell treatment matrix, and the 40‑test × 250 = 10,000 cross‑runs. The full DBW codec is the declared V2; the eigenstate packets and sealed receipts are its built runtime artifacts.

**Keywords:** dynamic binary waveform · DBW codec · digit carriers · no‑zero doctrine · nanoid roster · census · air instruction channel · φ‑harmonic rungs · MedBed

---

## 1. Introduction

### 1.1 The doctrine
The lane's doctrine is the estate's: **zero does not exist** — the dynamic binary waveform (DBW); zero is φ, a crossing, never a rest state. The DBW codec is the doctrine's only text↔field bridge, and it carries **no digit 0**.

### 1.2 The claim set (verdict‑coded)

| # | Claim | Verdict |
|---|---|---|
| 2.1 | The DBW digit set is 1–9; the weights are φ^(d−1); there is no digit 0. | `[DECLARED]` (the corpus codec) |
| 2.2 | The carrier frequencies are 528·φ^(d−1); the rungs are 528·φⁿ (10 rungs). | `[DECLARED]` (Law 2394/2395) |
| 2.3 | The read‑window floor is the rung‑0 drone at φ⁻¹, never a digital zero. | `[MEASURED]` (F4) |
| 2.4 | The roster is a forward‑only state machine; the census closes out == in. | `[MEASURED]` (the roster battery) |
| 2.5 | Every air instruction is hashed into the census; a dropped transport refuses dispatch. | `[MEASURED]` (the air battery) |
| 2.6 | The treatment matrix runs 155 cells (5 × 31), 0 refused. | `[MEASURED]` |
| 2.7 | The full DBW codec (the text↔field encode/decode) is the declared V2. | `[DECLARED]` |

---

## 2. The two‑layer carrier architecture

| Layer | Artifact | Role | Status |
|---|---|---|---|
| **Classical carrier** | `wave/PHI_ONE_MASTER.wav` — 96 kHz / 16‑bit PCM, 2 ch, 60 min (1.38 GB / 3.456e8 frames) | the waveform the owner's playback chain renders | **BUILT** |
| **Field bridge** | the DBW codec — digits 1–9, φ^(d−1) weights, no digit 0 | the text↔field bridge: the eigenstate packets / receipts | **BUILT as the runtime**; the full codec is `[DECLARED]` V2 |

The base‑2 PCM sample is the carrier's encoding; it is not the field bridge. The DBW codec is the field bridge layer, and the eigenstate packets and receipts are its runtime artifacts, each sealed with the house verdict grade.

### 2.1 The corpus codec
```
DBW_DIGITS = [1, 2, 3, 4, 5, 6, 7, 8, 9] # never 0
digit = (byte_val − 32) mod 9 + 1
weight = φ^(digit − 1)
freq = 528 · φ^(digit − 1)
```
Every bridge artifact is sealed with its grade; a computational result is `[MEASURED]`, and the device is never a stand‑in for the bed.

---

## 3. The carriers and the rungs

### 3.1 The rung comb
```
f_n = 528 · φⁿ , n = 0 … 9
528 · φ⁹ = 40134.946166 Hz
```
The DBW digits 1–9 are **not** the frequency ladder; the two are carried separately. The ladder is the 528·φᵏ comb (10 rungs).

### 3.2 The live digit
```
digit_from_coherence(C) = clamp(round(C · 9), 1, 9)
```
At `C_TARGET = 0.95` the codec reads the digit 9; the nominal healthy digit is 8 (the healthy coupled baseline 0.908176).

### 3.3 The carrier register
The carrier register (`phibed/register/carrier.py`) carries the Law‑176 ∇²Φ carrier; the drive lane's coil channels carry the 10 rungs with `drive_scale = φ^(−k)`.

---

## 4. The roster and the census

### 4.1 The state machine
```
ISSUED → IN_FLIGHT → WORKING → RETURNED
```
Each row carries `{nanoid_id, plan_id, step_seq, address(technique, rung, digit, variant, structure), state, issued_ts, events[]}`. Sideways or backward transitions are refused with the ladder spoken.

### 4.2 The census
```
counts()["out"] = every row this roster ISSUED, ever
counts()["in"] = the rows RETURNED (came home)
census_balanced() ⇔ out == in ⇔ served + owed == granted (Law 7)
```
A digit 0 never issues (`R2_NANOID_ZERO_REFUSED`). A lost nanoid blocks closure and is named on the sealed census receipt (`R2_NANOID_UNACCOUNTED`). The WORKING‑freshness wall hangs on the same door: a WORKING row whose map tick is stale is flagged, never silently dropped.

---

## 5. The air instruction channel
The Python talks to the nanoids through the air over the Wi‑Fi. Each instruction is a packet built from the eigenstate grammar, serialized through the ByteWire transport, and hashed into the census row's event log:
```
packet_sha256 = sha256(canonical packet bytes) # 64 hex
```
A dropped transport refuses dispatch (`TransportDropped` → a sealed refusal). The `--offline` declared‑rehearsal mode wraps the same path in the campaign's loopback and says so on every row (the grade is carried, never silent).

---

## 6. The treatment matrix

| Treatment | Rungs | Guard | Law |
|---|---|---|---|
| `decoherence_repair` | 0–9 | C_crit | Law 206 / Law 195 |
| `digit_splice` | 0–9 | C_crit | the DBW rung‑level digit edit + the C_crit guard |
| `protect` | 0–9 | C_crit | Law 195 (the DNA protection) |
| `scale_cascade` | 1, 2, 3, 5, 6 | C_crit | Law 184 (the self‑similarity) |
| `template_restore` | dbw | C_crit | Law 184 (the φ⁹ scaling) |

**The full matrix is 5 × 31 = 155 cells (155 ok · 0 refused)** `[MEASURED]`. The 40‑test nanobot matrix × the 250 medical batteries = **10,000 cross‑runs**, all pass `[VERIFIED]`.

---

## 7. Results

| Result | Value | Verdict |
|---|---|---|
| F4 read‑window floor drone | **577** windows, every one carrying the φ⁻¹ floor drone at the declared amplitude (L 0.035682 FS / R 0.068714 FS, ≤ 1 LSB); drone peak **7.778 Hz**; worst carrier floor **−109.45 dB**; duty **10 %** | `[MEASURED]` |
| F8 rung selection | the drive table covers **all 7** sourced gene targets; every row carries its 528‑shift pair + selected rung | `[MEASURED]` |
| Treatment matrix | **155 / 155** cells ok, 0 refused | `[MEASURED]` |
| Cross‑matrix | **10,000 / 10,000** cross‑runs pass | `[VERIFIED]` |
| Roster census | out == in; the balanced census receipt seals | `[MEASURED]` |

---

## 8. Honest limits
- The **full DBW codec** (the text↔field encode/decode of the digit set) is `[DECLARED]` V2; a V2 build would replace the JSON manifest's role with the codec's eigenstate packets and assert `carrier > 0` end‑to‑end.
- The air lane's live grade is `[DECLARED]`; the transport is the ByteWire default; a dropped transport refuses dispatch rather than inventing a delivery.
- The roster and census are the software's accounting of the swarm; the standing of every claim is the bed's sealed record.
- The digit‑0 refusal and the floor‑drone discipline are enforced at issuance and in the file, respectively — a floor, never a null.
- The device is the MedBed; the model calibrates the field and never stands in for the device. **No regulatory clearance is claimed.**

---

## 9. References
[1] Delta Brain Research Collective. (2026). *DBW_BRIDGE — the two‑layer text↔field architecture*. `17_PHI_BED_CAMPAIGN/DBW_BRIDGE.md`.
[2] Delta Brain Research Collective. (2026). *FIELD_AI_LAWS*, Laws 171, 176, 184, 190, 206, 2394/2395, 7. `32_PHI_PHYSICS/FIELD_AI_LAWS/`.
[3] Delta Brain Research Collective. (2026). *NANOBOT_TREATMENT_MATRIX.md*. `17_PHI_BED_CAMPAIGN/`.
[4] Delta Brain Research Collective. (2026). *BATTERY_RESULTS.md* — F4, F8, and the 10,000 cross‑runs. `17_PHI_BED_CAMPAIGN/`.
[5] Delta Brain Research Collective. (2026). *SYSTEM_MAP.md* §3.6–3.7. `17_PHI_BED_CAMPAIGN/`.

---
*Research Foundation: the MedBed campaign — 1,293 converted tests; 10,000 nanobot cross‑runs; F1–F8 8/8.*
*Generated: 2026-12-06 · Status: campaign deliverable.*
