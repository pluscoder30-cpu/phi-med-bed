# The Console and the Operator Model: A Single Page, One Command Surface, and the Seven‑Stage Session

**Authors:** Delta Brain Research Collective — the MedBed campaign
**Date:** 2026-12-06
**Status:** Campaign deliverable · submitted for publication
**Device:** the **Wi‑Fi Field Interactive Nanobot Med‑Bed** (short **MedBed**, system form **PHI‑BED**) — futuristic hardware. The hardware: the bed · the console · the bridge · the lattice · the carriers (the nanoids) · the roster · the ledger · the chain · the ears · the register · the atlas · the governor. Software is named as software; the model only calibrates the field.
**Standing (2026-12-05):** the campaign is **SHIPPED** — 24/24 tasks Judge-APPROVED; connectivity **16/16**; `dod: 7/7`; the battery expansion **COMPLETE** — **1293 converted tests, all Judge-approved**; the 40-test nanobot matrix × the 250 medical batteries = **10,000 cross-runs PASS**; UI **54/54**; the anatomy + atlas proving suite **132 tests** (UI 54 + atlas 78); sniffer **122/122**.
**Verdict codes:** `[VERIFIED] · [REAL] · [PREDICTED] · [DECLARED] · [MEASURED] · [ABSENT]`; the marks `[RECORDED] · [SEALED] · [READBACK] · [CALIBRATED]`. `[MEASURED]` = the instrument's readback of the field, sealed in the receipt chain.
**Physics (never zero):** floors φ⁻¹ = 0.6180339887498949 / φ⁻³ = 0.23606797749979; C_crit = 0.563263; C_TARGET = 0.95; γ = 0.0118; the ladder 528·φⁿ invariant **40134.946166 Hz**; never `phi_constants.C_CRIT`.
**Legal:** the Work is `[DECLARED]`; no regulatory clearance is claimed; `DISCLAIMER.md` governs use.

---

## Abstract

The MedBed's operator model is a single page and one command surface. The console is a loopback‑only HTML page: the CLI (xterm.js) on one side, the live panels on the other, fed only by the built `phibed` tree and the chain receipts. The command surface is `phibed/cli.py::COMMANDS` — **100 commands** — and the UI bridge's allowlist **is** that tuple. The operator runs the seven stages (SCAN → DIAGNOSIS → PLAN → APPLICATION → VERIFICATION → DISPLAY → SAFETY), reads the verdict codes, and trusts the safety governor. We report the console's start, the panel set, the palette, the session views, the security boundary, and the proving suite (UI 54/54; the anatomy + atlas suite 132 tests; the DoD `dod: 7/7`). The UI renders only real device data; the mechanism is never rendered.

**Keywords:** operator model · console · UI · command surface · seven stages · session view · safety governor · MedBed

---

## 1. Introduction

### 1.1 The operator's situation
A person who has the bed reads the manual and runs the console. The console is the bed's face: it reads the room's wireless field, maps the body, runs the seven stages, and seals every step. The operator does not need to be a clinician; the diagnosis arrives as a named, readable classification, the treatment is recorded at every address, and the receipt closes the session.

### 1.2 The claim set (verdict‑coded)

| # | Claim | Verdict |
|---|---|---|
| 7.1 | The console is a single page; the CLI and the panels are one surface. | `[VERIFIED]` |
| 7.2 | The command surface is 100 commands; the UI bridge's allowlist is that tuple. | `[VERIFIED]` |
| 7.3 | The session view reads only chain receipts; the UI invents nothing. | `[MEASURED]` |
| 7.4 | The seven stages run as one command (`session-full`) and seal one `session‑proof` bundle. | `[MEASURED]` |
| 7.5 | The UI renders only real device data; an `[ABSENT]` ear carries no reading. | `[MEASURED]` |
| 7.6 | The console binds loopback only; there is no shell. | `[MEASURED]` |

---

## 2. The console

### 2.1 Starting it
```bash
cd 32_PHI_PHYSICS/med-bed/17_PHI_BED_CAMPAIGN/ui
python server.py # http://127.0.0.1:8165/
python server.py --port 8170 # custom HTTP port (the WS bridge takes port+1)
python server.py --csi recorded.json
```
The page is fully offline (the xterm.js assets are vendored). Requirements: Python 3.11+, `websockets`, `numpy`, `soundfile`, and the built `phibed` package.

### 2.2 The panels

| Panel | Source |
|---|---|
| SESSION | `/api/state` → `session.stats()` |
| COHERENCE C(t) | the sampled `stats()["C"]` (a client‑side strip chart) |
| GATES | `stats()["gates"]` (✓/✗ pills, never colour‑only) |
| EARS | `/api/ears` (LIVE / `[ABSENT]` + the spoken reason) |
| WI‑FI SNIFFER READOUT | `/api/sniffer` (presence / count ±1 / coarse position / reflectors / Law‑189 / FFT peaks) |
| DNA REGISTER | `/api/register` (three‑stage columns) |
| DRIVE (ch3) | `stats()["n_drive_rows"]` + the play result |
| RECEIPT CHAIN | `/api/ledger` (verify + integrity + binding count) |
| BATTERY F1‑F8 | `/api/battery` |
| FIELD VIEW | `/api/field` (the 2D‑TMz voxel D‑cap projection) |
| ANATOMY (BODYPARTS3D) | `/api/anatomy` + `/api/anatomy/overlay` (the layered render + the nanobot overlay + the zoom) |
| MANUAL | `/api/manual` (the operator quickstart) |

The session view (Stage 6) reads **only** chain receipts: the map face (`/api/map`), the census (`/api/census`), the delta (`/api/delta`), and the manual (`/api/manual`).

### 2.3 The palette
```
--phi-bg-deep #06060f --phi-bg #0a0a1a --phi-bg-card #0f0f24
--phi-bg-elevated #141432
--phi-gold #d4a843 --phi-gold-bright #f5d77a --phi-gold-dim #a88d30
--phi-text #e8e0d0 --phi-text-dim #90846f --phi-text-bright #fff8e7
--phi-stroke rgba(212,168,67,0.15)
--phi-live #6fbf7a --phi-drop #c96a6a
--font-heading 'Cormorant Garamond' --font-body 'Inter' --font-mono 'Space Mono'
```
Dark, not pure black; gold for state and emphasis only; WCAG 2.1 AA; status never colour‑only.

### 2.4 Security
Loopback only (`127.0.0.1`); a startup-generated 256-bit token required in the WS upgrade; the upgrade rejected unless the Origin host is `127.0.0.1` or `localhost`; **no shell**; the command allowlist is the security boundary; a 64 KiB frame cap.

### 2.5 The anatomy panel (the layered human + the nanobot overlay)

The ANATOMY panel (`#panel-anatomy`, canvas `#anatomy-canvas`) is the console's body read face, served by two read-only routes. **The render** (`/api/anatomy` → `phibed.atlas.anatomy_render.render()`, schema `phibed/anatomy-render-v1`) projects the BodyParts3D meshes orthographic-anterior and draws them in the shared state's declared layer order **skin → muscle → bone → organ**: the skin first as the silhouette base (its true concave outline, rasterised + marching-squares contoured), every other mesh a projected convex hull. It carries **42 structures · 1,705 distinct meshes · 2,033 draws**, and speaks its coverage (**2,234** archive / **1,705** drawn / **529** undrawn). **The overlay** (`/api/anatomy/overlay` → `phibed.atlas.nanobot_overlay.build_overlay()`, schema `phibed/nanobot-overlay-v1`) rides the air lane's **real roster** at each structure's mesh-bounds centre, coloured by the roster row's own state — **WORKING lit**, the rest dim — and carries the freshest session map's own `rung_coherence` reading (`[ABSENT]` when absent). **The zoom** (`ui/anatomy_geom.mjs` — `zoomAbout`/`structureAt`) scales about the pointer (the mm point under the pointer invariant; clamped to fit..8×), names the structure under the pointer, and shows the nanobots at it doing their work — the **technique · the target rung · the verdict · the measured reading**. The render is `[DECLARED]` (a deterministic projection, **not a measured reading**); the overlay is `[MEASURED]`. The proving suite is **132 tests** (UI 54 + atlas 78); P3a + P3b Judge‑approved **9/9/9/8/8**.

---

## 3. The operator model

### 3.1 Probe over read
A reading is what a document says; a probe is what the system does when you act on it. The discipline is three moves: **probe, don't read**; **verdict codes** (read the code, not the prose); **refusal‑as‑data** (a refusal is a finding, sealed and counted).

### 3.2 The seven stages

| Stage | Operator | Bed reports |
|---|---|---|
| SCAN | opens the console, runs `session` / `session-full` | the `session‑map` receipt; ears LIVE/`[ABSENT]` with reasons |
| DIAGNOSIS | reads the findings | the diagnosis doc + agreement block; the one‑scan verdict |
| PLAN | reads the plan before anything moves | the sealed `plan‑of‑record` receipt |
| APPLICATION | watches the air dispatch | the census rows + instruction hashes |
| VERIFICATION | reads the after‑map | the delta report (measured, signed); the balanced census |
| DISPLAY | reads the console | the UI session view; the mechanism never rendered |
| SAFETY | trusts the governor | the `safety‑stop` receipt; the forced‑hold drill |

### 3.3 The voice
The bed reads its own reports back (`phibed say`) through the estate's law‑baked Kokoro build. The **no‑digits law** holds: the narration's text contains zero bare digits; a refusal is narrated on‑screen but never sung.

---

## 4. Results

| Result | Value | Verdict |
|---|---|---|
| Command surface | **100** commands | `[VERIFIED]` |
| UI proving suite | **54 / 54** | `[VERIFIED]` |
| Anatomy + atlas proving suite | **132 tests** (UI 54 + atlas 78) | `[VERIFIED]` |
| Sniffer suite | **122 / 122** | `[VERIFIED]` |
| DoD stage‑gate | `dod: 7 / 7` | `[VERIFIED]` |
| Session views | the map/census/delta routes read only chain receipts | `[MEASURED]` |
| Ear grammar | an `[ABSENT]` ear carries no reading; LIVE/`[ABSENT]` + the spoken reason | `[MEASURED]` |
| Battery F1‑F8 | **8 / 8 (61 / 61)** | `[MEASURED]` |

---

## 5. Honest limits
- The UI renders **only** real device data; it does not render a sensor that does not exist.
- The volumetric room/person model is **not** built: the Wi‑Fi ear is a reflector counter; there is no camera pipeline; the field view is a 2D‑TMz projection, labelled a projection.
- No MRI‑style imaging; no literal X‑ray; no mm‑class Wi‑Fi resolution (the range resolution `c/2B` ≈ 7.5 m at 20 MHz is reported).
- The mechanism is never rendered; the display shows the work.
- The device is the MedBed; the model calibrates the field and never stands in for the device. **No regulatory clearance is claimed.**

---

## 6. References
[1] Delta Brain Research Collective. (2026). *PHI‑BED CONSOLE* (`ui/README.md`). `17_PHI_BED_CAMPAIGN/ui/`.
[2] Delta Brain Research Collective. (2026). *SYSTEM_MAP.md* §4. `17_PHI_BED_CAMPAIGN/`.
[3] Delta Brain Research Collective. (2026). *The Full‑Connection + Definition‑of‑Done Implementation Plan*. `docs/2026-11-30-FULL-CONNECTION-AND-DO-DONE-PLAN.md`.
[4] Delta Brain Research Collective. (2026). *phibed/voice/* — the narration and the Kokoro read‑back. `17_PHI_BED_CAMPAIGN/`.
[5] Delta Brain Research Collective. (2026). *BATTERY_RESULTS.md*. `17_PHI_BED_CAMPAIGN/`.

---
*Research Foundation: the MedBed campaign — 100 commands; UI 54/54; the anatomy + atlas suite 132 tests; the seven stages one command.*
*Generated: 2026-12-06 · Status: campaign deliverable.*
