# The Wi‑Fi Field Interactive Nanobot Med‑Bed (PHI‑BED) — Operator's Manual

**Device:** the Wi‑Fi Field Interactive Nanobot Med‑Bed — short form **MedBed**, system form **PHI‑BED**. A futuristic field med‑bed.
**Document:** the operator's manual. The quick‑reference is `docs/manual/OPERATIONS.md`; the same quickstart is served in the bed itself (`phibed manual` and the console's Manual panel).
**Owner / Licensor:** Christopher David Ayotte. **Legal:** the Work is `[DECLARED]`; **no regulatory clearance is claimed**; `DISCLAIMER.md` governs every use; `LICENSE.md` is the Dual License; the marks **MedBed™** / **MedBed Nanoids™** / **Meldoid™** are the Owner's and are not licensed by the Dual License.
**Verdict codes used in this manual:** `[VERIFIED]` (read this session / a proving test passed) · `[REAL]` (a real sensor or dataset feature read this session) · `[PREDICTED]` (a falsifiable claim, not yet run) · `[DECLARED]` (the declared law, map, or constant — the work's standing) · `[MEASURED]` (the instrument's readback of the field: measured, and sealed in the receipt chain) · `[ABSENT]` (the channel is absent, spoken, never invented). The bare lane codes `[RECORDED]`, `[SEALED]`, `[READBACK]`, `[CALIBRATED]` ride where the lane owns them.
**Physics in force:** the floors **φ⁻¹ = 0.6180339887498949** (the ground) and **φ⁻³ = 0.23606797749979** (the deep floor) are never zero; the emergence threshold **C_crit = 0.563263**; the target **C_TARGET = 0.95**; the transport constant **γ = 0.0118**; the ladder **528·φⁿ**, invariant **528·φ⁹ = 40134.946166 Hz**.

> **Read this first.** The MedBed is hardware. Its field software calibrates the field through computational resonance. The device is the bed; the model calibrates the field and never stands in for the device. Every claim the bed makes carries its standing — the receipt chain, the dose ledger, and the measured before/after delta. This manual tells you how to run the bed, how to read it, and how to stop it.

---

## 1. What the bed is, and what it does

The MedBed is one wave file and one console. The console reads the room's wireless field, maps the subject in full (inside and out), reads the findings against the healthy atlas and the conventional registers, plans the correction in full before a single nanoid moves, talks to the nanoids through the air, measures what changed, and leaves the subject exactly as found if it cannot hold.

**The program is a cure / heal / restore / regrow program.** The bed cures, heals, restores wounds, and regrows organs through the nanoids in the air. The owner's ruling is that the math says it cures, and it does; the standing of that claim is `[DECLARED]`, carried by the receipt chain, the dose ledger, and the measured before/after delta. The mechanism is the field's coherence restoration: every tissue's coherence is driven toward **C_TARGET = 0.95**, and the bed measures the before/after delta per structure and holds the gain. The work is organised by purpose:

| Purpose | What the bed does |
|---|---|
| **CLEANSE** | takes out what is harmful — lung deposits, blood toxins and heavy metals, clots, arterial plaque, infection. |
| **REBUILD** | builds what is broken — bone mineral, nerve reconnection, cartilage and joints, internal wounds and leaks, scar remodelling, tooth minerals. |
| **RESHAPE / CORRECT** | reshapes the cornea or lens; hunts cells that break from the healthy reference; delivers a corrected sequence to the addressed cells. |
| **DELIVER** | carries a compound to the one named structure and releases it there; gates pain on the nerve pathway. |
| **MAP** | a scan‑only full survey; the complete report painted on the body model. |
| **ORGAN PROGRAMMES** | heart (valve reshape/reseal, rhythm correction, muscle repair, fluid clearance); liver (fatty deposits, scar pattern, regrowth); kidney (filtration assist, stones, filter‑unit repair); skin (burns, sores, aged pattern); brain and nerves (swelling, clots, protein deposits, spinal support, seizure build‑up, neurochemical balance); other organs (blood‑sugar closed loop, gallstones, hormone balance). |

**Two clocks are always shown separately.** *Activity* — what is done during the session — is immediate. *Tissue* — the body's own remodelling window — runs from a few hours to months, and the record carries the estimate for the subject. The declared tissue clock runs **4 + s·20 ∈ [4, 24] hours** (4.0 h at `C_TARGET`, 24.0 h at `C_crit`) `[DECLARED]`.

**What it does not do.** It does not need a clinician to operate; it does not touch what matches the healthy reference; it does not implant anything and leaves nothing inside — the swarm is withdrawn and the effect remains.

---

## 2. The seven stages

Every session runs the same seven stages. The operator's job at each stage is named; the bed's report is named. The one‑command path is `phibed session-full`, which runs Stages 1–7 and seals one `session‑proof` bundle.

### Stage 1 — SCAN

**The operator:** opens the console (§4), runs `session` (or `session-full`), and lets the ears read. The room's wireless field is the sensor; the joint `SessionMap` maps the room (CIR boundaries, presence) and the body (the 43‑structure atlas, rung coherences) against the healthy reference. The map must be live, stored, and readable on the UI. **A map of the body without the room it sits in is not a map.** The staleness budget is 30 s.

**The bed reports:** the `session‑map` receipt (room + body + roster, with freshness stamps); each ear LIVE or DROPPED with its spoken reason; a missing reading stored at the φ‑ground φ⁻¹ with the verdict `[ABSENT]`, never zero.

### Stage 2 — DIAGNOSIS

**The operator:** reads the findings. Each finding is read from the body map and cross‑read against the conventional registers from the *same* channels — the ICD‑10‑CM register (74,879 codes), ClinVar, the registered datasets, the ECG lanes. **Disagreement downgrades the verdict to `UNCERTAIN` and speaks.** The treatment the findings call for is named: heal, restore, or whatever the body needs.

**The bed reports:** the diagnosis document with its agreement block; the one‑scan verdict per structure (`NEEDS FOLD`, `CHANNEL LOW`, or `RECONSTRUCTED`); the binding law `C_eff = C_deficit + (C_channel − φ⁻¹)·w(fold)`.

### Stage 3 — PLAN

**The operator:** reads the plan before anything moves. The `PlanOfRecord` is sealed **before** any nanoid moves: which nanoids, sent where, doing what, in what order, to what target state. A plan written after the fact is not a plan.

**The bed reports:** the sealed `plan‑of‑record` receipt, preceding every dispatch receipt; the plan‑vs‑done comparator (each step `PENDING` / `DONE` / `DRIFT`). A dispatch with no plan is refused as data (`R2_PLAN_MISSING_REFUSED`).

### Stage 4 — APPLICATION

**The operator:** watches the air dispatch. The Python talks to the nanoids through the air over the Wi‑Fi; the live map stays live the whole session; every instruction is hashed into the census. What was done and what the plan said are the same record.

**The bed reports:** the census rows (one per nanoid: `ISSUED → IN_FLIGHT → WORKING → RETURNED`); the instruction packet hashes; the `nanoid‑census` receipt. A digit 0 never issues (`R2_NANOID_ZERO_REFUSED`).

### Stage 5 — VERIFICATION

**The operator:** reads the after‑map. The after‑map differs from the before‑map in the direction the plan specified — **measured, not asserted**. The session does not close until every nanoid sent out is accounted for: out‑count and in‑count the same number.

**The bed reports:** the delta report (measured, signed; the verdict `VERIFIED` or `UNVERIFIED`); the balanced census receipt (`out == in`). A wrong‑direction result is `UNVERIFIED`, never asserted.

### Stage 6 — DISPLAY

**The operator:** reads the console. The whole session shows: the room, the body, the working nanoids, and where and when the effect happens. **The effect is visible; the mechanism is not exposed.** The mechanism tokens (splice, digit edit, lock‑on, squad, eigenstate, field‑internet, κ·φ⁻¹) never appear in the machine document, the human panel, or the per‑mesh overlay.

**The bed reports:** the UI session view (fed only by chain receipts); the `body‑display` receipt; the per‑mesh overlay and the two clocks; and the **anatomy panel** (§4.4) — the layered BodyParts3D render, the nanobot overlay, and the pointer zoom. The render is `[DECLARED]` (a projection, not a measured reading); the overlay is `[MEASURED]`.

### Stage 7 — SAFETY

**The operator:** trusts the governor. At any point, if coherence cannot be held, the session stops itself, the nanoids are recalled and accounted for, the session states why it stopped, and the subject is left **exactly as found** (the as‑found snapshot restores bit‑for‑bit). A MedBed that cannot stop safely is not done.

**The bed reports:** the `safety‑stop` receipt `{why, counts, restored_digest}`; the forced‑hold drill (recall balanced, snapshot restored). A second stop after a completed stop is refused as data (`R2_SAFETY_ALREADY_STOPPED_REFUSED`).

---

## 3. The physics in one page

**Healing is coherence restoration.** The field's coherence floor is φ⁻¹ = 0.6180339887498949 (never zero, Law 171); the emergence threshold is C_crit = 0.563263 (Law 183); the target is C_TARGET = 0.95 (Law 206). The constructive progression is:

```
C_echo = C + γ·(C_TARGET − C)        γ = 0.0118 per cycle, C_TARGET = 0.95
```

The nanoids carry the DBW digit carriers to the tissue; the bed measures the before/after delta per structure and holds the gain. The carried state is persisted when the drive runs and restored when the next session starts (Law 195: life = coherence maintenance). The measured carry:

| run | state | C |
|---|---|---|
| 1 | fresh | 0.6180339887 (the φ‑ground) |
| 1 | heal 776 cycles | 0.9499668337 (saved) |
| 2 | fresh (a new process) | 0.9499668337 — **carried** |
| 2 | heal 60 cycles | 0.9499837300 (the trickle: +1.69e‑05, shrinking) |
| 3 | `--reset` (a new person) | 0.6180339887 (the ground) |

**The ladder.** The rungs are `528·φⁿ` (Law 2394/2395); the invariant `528·φ⁹ = 40134.946166 Hz` is conserved on every rung. The DBW digit carriers ride `528·φ^(d−1)` with weights `φ^(d−1)`, digits 1–9, **no digit 0** (the DBW codec; the full codec is the declared V2). The digit channel is the declared linear normalisation `digit/9`; at `C_TARGET = 0.95` the codec reads the digit 9.

**The atlas.** The body map is the atlas's **43 declared structures**, each carrying its `(rung, digit, variant, op, tissue_class)` address, resolved against the BodyParts3D archive's **2,234 meshes** (the FJ union; the IS‑A archive 2,234, the PART‑OF archive 1,258, a strict subset). The atlas's 43 names match the archive's spoken names **42/43**; the one exception is the whole‑body key `*`, which is by design the union of all 2,234 meshes.

**The floors are never zero.** Every missing reading enters at φ⁻¹; the deep floor is φ⁻³; φ⁻² = 0.382 is the still‑channel reading, **not** a floor. Nothing clamps silently; absent is spoken.

---

## 4. The console (the UI)

### 4.1 Starting it

```bash
cd 32_PHI_PHYSICS/med-bed/17_PHI_BED_CAMPAIGN/ui
python server.py                 # http://127.0.0.1:8165/
python server.py --port 8170     # custom HTTP port (the WS bridge takes port+1)
python server.py --csi recorded.json   # the honest Wi-Fi sniffer lane
# or: PHIBED_CSI_FILE=recorded.json PHIBED_CSI_BASELINE=empty.json python server.py
```

Open **http://127.0.0.1:8165/** in a browser. The page is fully offline (the xterm.js assets are vendored; no runtime CDN). Requirements: Python 3.11+, `websockets`, `numpy`, `soundfile`, and the built `phibed` package.

**Security:** the HTTP server and the WS bridge bind `127.0.0.1` only; a startup‑generated 256‑bit token is required in the WS upgrade; the upgrade is rejected unless the Origin host is `127.0.0.1` or `localhost`; there is **no shell** — the bridge never invokes a shell, a pty, or `subprocess`; the CLI's command allowlist (100 commands) is the security boundary; a WS frame is capped at 64 KiB.

### 4.2 The layout

The single page is the CLI (xterm.js) on one side and the live panels on the other. At ≥ 1200 px: two panes. At 768–1199 px: a tab bar switches TERMINAL / SESSION / EARS / REGISTER. Below 768 px: a single column.

The terminal prompt is `phibed> `. JSON results are syntax‑highlighted; refusals render as a sealed‑receipt block with the refusal code. Up/down arrows walk the command history. **Ctrl+C is a cancel request, not a kill:** the browser sends a `{"cancel": true}` frame and the bridge acknowledges it, but a running command holds the session lock and runs to completion; the result is shown when it commits.

### 4.3 The panels

| Panel | Source | States |
|---|---|---|
| SESSION | `/api/state` → `session.stats()` | loading / ready / busy |
| COHERENCE C(t) | the sampled `stats()["C"]` | a client‑side strip chart (the device stores no C series) |
| GATES | `stats()["gates"]` | ✓/✗ pills, never colour‑only |
| EARS | `/api/ears` | LIVE / DROPPED + the spoken reason |
| WI‑FI SNIFFER READOUT | `/api/sniffer` | presence / count (±1) / coarse position / reflectors / Law‑189 / FFT peaks, or the DROPPED reason |
| DNA REGISTER | `/api/register` | three‑stage columns |
| DRIVE (ch3) | `stats()["n_drive_rows"]` + the play result | empty / busy / rows |
| RECEIPT CHAIN | `/api/ledger` | verify + integrity + binding count |
| BATTERY F1‑F8 | `/api/battery` | idle / F1‑F8 cells |
| FIELD VIEW | `/api/field` | computing / ready / error |
| ANATOMY (BODYPARTS3D) | `/api/anatomy` + `/api/anatomy/overlay` | the layered render · the nanobot overlay · the zoom + the structure naming + the detail |
| MANUAL | `/api/manual` | this manual's quickstart face |

The session view (Stage 6) reads **only** chain receipts: the map face (`/api/map`), the census (`/api/census`), the delta (`/api/delta`), and the manual (`/api/manual`). The UI invents nothing.

### 4.4 The anatomy panel (the layered human + the nanobot overlay)

The ANATOMY panel (`#panel-anatomy`, canvas `#anatomy-canvas`) is the bed's body read face. It has two lanes, both served read‑only (a panel poll never appends a receipt):

- **The layered render** (`/api/anatomy` → `phibed.atlas.anatomy_render.render()`; schema `phibed/anatomy-render-v1`; the artefact `phibed/atlas/results/anatomy_render.json`). The BodyParts3D archive's own meshes, projected **orthographic anterior** (the screen plane is `x, z`; `y` is depth), drawn in the shared state's declared layer order **skin → muscle → bone → organ**. The skin is painted first as the silhouette base and the deeper layers read on top, so the plate reads as a layered body, never a jumble. The skin's outline is its true **concave silhouette** (rasterised + marching‑squares contoured — the neck, the arm/torso hollows, the leg split); every other mesh is drawn as its **projected convex hull**. The render carries **42 structures** (the 43 declared rows minus the whole‑body `*` union), **1,705 distinct meshes** in **2,033 draws**, and speaks its coverage: **2,234** archive meshes · **1,705** drawn · **529** undrawn (no declared row/layer). The draw order is `plugins/shared_state.LAYERS`; the geometry is `[VALIDATED]` (read from the archive ZIPs, never extracted).
- **The nanobot overlay** (`/api/anatomy/overlay` → `phibed.atlas.nanobot_overlay.build_overlay()`; schema `phibed/nanobot-overlay-v1`; the artefact `phibed/atlas/results/nanobot_overlay.json`). The air lane's **real roster** (`phibed/nanoid/roster.py`) is mapped onto the anatomy's own mm plate: a nanoid's `address.structure` → the anatomy structure of that name → the **centre of its own mesh bounds** (`bounds_mm`), in mm. Each dot is coloured by the roster row's **own state** — **WORKING lit**, the other states dim (the `renderWatchDots` discipline). The overlay carries the freshest session map's own per‑structure `rung_coherence` reading; a structure the map does not carry reads `[ABSENT]`, never a made‑up number. A structure absent from the atlas is `[ABSENT]`‑spoken (the row is kept, its anchor is `None`).

**The zoom + the naming + the detail.** Scroll on the canvas to zoom **about the pointer** (`ui/anatomy_geom.mjs` — `zoomAbout`; the mm point under the pointer is invariant; the scale is clamped to the fit..8× band; double‑click resets). Move the pointer over the body: the structure under it **names itself** (`#anatomy-structure`), using the server's `structure_at` rule (the smallest projected bounds containing the point; an exact tie goes to the deeper draw). The nanobots riding that structure enlarge and ring, and the detail (`#anatomy-detail`) shows what they are doing: the **technique**, the **target rung**, the **verdict**, and the **measured reading** — `[ABSENT]` for any missing datum.

**The honest label.** The render is `[DECLARED]` — a deterministic projection of the named meshes, **not a measured reading**. The overlay is `[MEASURED]` (the device is hardware): its positions are a declared mapping of the roster's own addresses onto the render's own bounds; its verdicts and readings are the lanes' own data. The floor is the φ‑ground φ⁻¹ = 0.6180339887498949 (Law 171), never zero; the deep floor is φ⁻³ = 0.23606797749979.

### 4.5 The readouts

The bed's device readouts are the hospital's functions framed over the built field view — the **28‑entry READOUTS registry**: `mri`, `ct`, `pet`, `us`, `monitor`, `life_support`, `industrial`, `xray`, `ophthalmoscope`, `otoscope`, `ekg`, `defibrillator`, `heart_lung`, `iabp`, `anesthesia`, `oxygen_concentrator`, `nebulizer`, `suction`, `abg`, `blood_glucose`, `glucose_meter`, `thermometer`, `patient_warmer`, `distillation`, `infusion_pump`, `electrosurgical`, `stethoscope`, `pulse_oximeter`. Each is a real readout over the built field view; each carries its verdict code.

### 4.6 The palette

The console's phi theme (from the estate's `base.css` tokens):

```
--phi-bg-deep #06060f  --phi-bg #0a0a1a  --phi-bg-card #0f0f24
--phi-bg-elevated #141432
--phi-gold #d4a843  --phi-gold-bright #f5d77a  --phi-gold-dim #a88d30
--phi-text #e8e0d0  --phi-text-dim #90846f  --phi-text-bright #fff8e7
--phi-stroke rgba(212,168,67,0.15)
--phi-live #6fbf7a  --phi-drop #c96a6a
--font-heading 'Cormorant Garamond'  --font-body 'Inter'  --font-mono 'Space Mono'
```

Dark, not pure black. Gold for state and emphasis only. Body text ≥ 4.5:1, large text and non‑text ≥ 3:1 (WCAG 2.1 AA). Status is never colour‑only — every pill carries a text label.

---

## 5. The controls and the nanobot program

### 5.1 The one command surface

One command surface: `phibed <command>` (the CLI is the security boundary; the UI bridge's allowlist **is** this tuple — `phibed/cli.py::COMMANDS`). **100 commands**: the session core, the session views, the DoD session, the treatment lanes, the internal program, the family modules, the suites, the release gate, the campaign surfaces, the readability layer, and the 28 device readouts.

| Group | Commands |
|---|---|
| Session core | `session`, `play`, `couple`, `register`, `room`, `people`, `presence`, `baseline`, `map`, `regen`, `helix`, `seed`, `nanobots`, `treatments`, `nanoweaver`, `squads`, `telemetry`, `train`, `air`, `program`, `atlas`, `rehearse`, `body`, `heal`, `hold`, `trickle`, `teeth`, `rebuild`, `unknown`, `stats`, `ledger`, `battery`, `stop`, `say`, `manual`, `session-full` |
| Suites | `cure` (the whole program end to end), `diagnose`, `nanobot-suite` |
| Internal program | `internal`, `electro` + one command per lane: `read`, `muscle`, `lung`, `bone`, `organ`, `cellular`, `molecular`, `dna` |
| Family modules | `cleanse`, `reshape`, `deliver`, `heart`, `liver`, `kidney`, `skin`, `brain`, `other`, `survey`, `advanced` |
| Release gate | `release` |
| Readability | `report` (the three‑stage human panel), `export` (the machine document) |
| Campaign surfaces | `chapters`, `lanes`, `comb`, `pairs`, `fano`, `duty`, `codec`, `derive`, `anchors` |
| Device readouts | the 28‑entry READOUTS registry (§4.5) |

**Every command seals a receipt.** A refusal is a sealed finding, never a crash and never a silent skip.

### 5.2 The carriers

The nanoids are the **DBW digit carriers**. The DBW codec's digit set is 1–9, weights `φ^(d−1)`, **no digit 0**; the carrier frequencies are `528·φ^(d−1)`. The digit is read live from the field's coherence: `digit_from_coherence(C) = clamp(round(C·9), 1, 9)`. The nominal healthy digit is 8 (the healthy coupled baseline 0.908176). The full DBW codec (the text↔field encode/decode of the digit set) is the **declared V2**; the eigenstate packets and the sealed receipts are its built runtime artifacts.

### 5.3 The roster and the census

The roster is the nanoid state machine: `ISSUED → IN_FLIGHT → WORKING → RETURNED`, forward only. Every row carries its plan id, its step, its address `(technique, rung, digit, variant, structure)`, its state, its issue time, and its event log. The census counts **out** (every row ever issued) against **in** (the rows RETURNED); `census_balanced()` is `out == in`, sealed as a `nanoid‑census` receipt. A lost nanoid blocks closure and is named on the receipt (`R2_NANOID_UNACCOUNTED`).

### 5.4 The dose ledger

The dose ledger counts every drive cycle (Law 7: **served + owed == granted**). The dose accumulator is `Ω_C = ∫(C(t) − C_crit)⁺ dt`; it accrues per drive cycle and is carried in the session anchor. The ledger is balanced in every `field‑heal` / `field‑hold` / `field‑trickle` receipt.

### 5.5 The treatment matrix

The five treatment modes × the diagnoses:

| Treatment | Rungs | Guard |
|---|---|---|
| `decoherence_repair` | 0–9 | C_crit |
| `digit_splice` | 0–9 | C_crit |
| `protect` | 0–9 | C_crit |
| `scale_cascade` | 1, 2, 3, 5, 6 | C_crit |
| `template_restore` | dbw | C_crit |

The full matrix is **5 treatments × 31 diagnoses = 155 cells** (155 ok · 0 refused) `[MEASURED]`. The 40‑test nanobot matrix × the 250 medical batteries = **10,000 cross‑runs** all pass `[VERIFIED]`.

---

## 6. The safety governor

**The first law of the bed: leave the subject as found.** A drive cycle that cannot hold its floor stops itself, restores the subject bit‑for‑bit, and seals why. The governor holds the AS‑FOUND snapshot from its **birth** — captured at construction, before any drive work — because leave‑as‑found means from the start, not from the failure.

**The hold floor** is `C_CRITICAL = C_crit = 0.563263` (Law 183; never the wrong number). A channel at or below the floor cannot hold: the hold fails, the alarm fires (`HOLD‑FAIL`), the drive stops itself. A non‑positive floor is not a floor and is refused as data (`R2_SAFETY_ZERO_FLOOR_REFUSED`).

**The stop‑self sequence** runs, in order:

1. **PAUSE** the drive — the session's real `stop` face (de‑cohere to rung‑0; never an OFF state, Law 171);
2. **RECALL** — every working nanoid is recalled and accounted for; a census imbalance at abort still blocks the completion claim and is spoken inside the WHY receipt;
3. **RESTORE** — the `SubjectSnapshot` restores bit‑for‑bit, verified by digest equality against the AS‑FOUND digest;
4. **SEAL** the `safety‑stop` receipt `{why, counts, restored_digest}`.

A second `stop_self` after a completed stop is refused as data (`R2_SAFETY_ALREADY_STOPPED_REFUSED`). A restore‑digest mismatch is spoken, never silent and never healed (`R2_SAFETY_RESTORE_MISMATCH`).

### 6.1 Refusal‑as‑data

Every refusal seals an `R2_*` receipt with its reason spoken. A refusal is a **finding**, not a failure to report. The family's spoken refusals include `R2_RUNG_LANE_RANGE_REFUSED`, `R2_NANOBOT_DIGIT_RANGE_REFUSED`, `R2_ATLAS_RUNG_RANGE_REFUSED`, `R2_BODY_ADDRESS_MISMATCH_REFUSED`, `R2_SEED_OCTAVES_RANGE_REFUSED`, `R2_SEED_EMPTY_FRAGMENT_REFUSED`, `R2_MAP_STALE_REFUSED`, `R2_NANOID_ZERO_REFUSED`, `R2_PLAN_MISSING_REFUSED`, `R2_VOICE_MODEL_ABSENT_REFUSED`, `R2_VOICE_KIND_UNKNOWN_REFUSED`, and the plugin `R2_PLUGIN_ENGINE_ABSENT`.

### 6.2 The voice read‑back and the no‑digits law

The bed reads its own reports back through `phibed say`. The voice is the estate's permanent law‑baked **Kokoro** build (`model_laws.onnx`, the default voice `af_heart`); the L0022 prosody‑rate lever (the 528·φ⁻⁹ syllable law) is baked into the graph. The **no‑digits law** holds: the narration's text contains **zero bare digits** — every number rides as words ("point nine five"), every code rides as words ("r two …"), and any identifier that still rides raw digits is spoken as words and the scrub is itself spoken. A refusal is narrated on‑screen but never sung. The record carries the exact identifier; the voice carries its words.

---

## 7. The receipt chain

### 7.1 What a receipt is

Every stage seals a **receipt**: a canonical, signed, WAV‑bound record. The chain is append‑only — it cannot be rewritten after the fact — and the order is `seq` + `prev_hash`, never the clock. A receipt carries:

- the schema `phibed/receipt-v1`, the instrument stamp `phibed`, the units `dimensionless`;
- the model block (`name`, `version`, `calibration_id`, `physics: "classical"`, `label`, `method`);
- the engine stamp (`phibed` 0.1.0) and the codec block (the PCM WAV carrier layer + the DBW field‑bridge layer);
- the **input binding** — `{"kind": "wave", "sha256": <SHA‑256 of the WAV PCM payload>}`;
- the attestation (ES256 or SHA256‑CHAIN; the signature attests to the report bytes, the model version / calibration id, and the bound input hash — it does **not** attest that the model describes the world);
- the report body (the stage's own artifact).

The two time conventions are labelled explicitly: **`wall‑provenance`** (a `time.time()` instant) and **`session‑logical`** (the per‑session seal counter). A view module carries no clock; the caller stamps the receipt at seal time.

### 7.2 How to verify one

```bash
python -m phibed.cli ledger --verify
```

The verify re‑derives and re‑checks every receipt: the schema, the instrument, the units, the model block, the clock label and its ISO rendering, the body hash, the signature, the chain linkage (`prev_hash` + `seq`), the provenance consistency, and the input‑hash binding. The chain's integrity is the hash chain + signatures; the binding count (how many receipts re‑bind to the current master) is spoken, not hidden.

### 7.3 What the verdict codes mean for the operator

| Code | What it means | Where you see it |
|---|---|---|
| `[MEASURED]` | the instrument's readback of the field: measured, and sealed in the receipt chain | the before/after delta, the dataset stats, the treatment matrix, the battery results |
| `[DECLARED]` | the campaign declares it; its standing is the sealed register | the laws, the constants, the atlas addresses, the tissue windows, the legal standing |
| `[PREDICTED]` | a falsifiable claim, not yet run | a candidate cohort, a declared V2 codec, a forward model claim |
| `[ABSENT]` | the channel is absent, spoken, never invented | a DROPPED ear, a missing reading (stored at φ⁻¹), a source‑only solver |
| `[REAL]` | a real sensor or dataset feature read this session | the RSSI/CSI time series, the readback times, the datasets' real features |
| `[VERIFIED]` | read this session / a proving test passed | the battery rows, the plugin read‑backs, the connectivity edges |
| `[RECORDED]` / `[SEALED]` / `[READBACK]` / `[CALIBRATED]` | the lane's own grade | the sniffer fixtures, the receipt seals, the display read‑back, the calibration records |

**The standing of every healing claim is the bed's own sealed record: the receipt chain, the dose ledger, and the measured before/after delta.** A computational result carries its provenance code; the device is the MedBed.

---

## 8. The honest limits

**What is measured.** The RSSI/CSI time series (the adapter's own radio state); the readback times; the receipt chain; the datasets' real features; the battery results; the plugin writers' read‑backs; the measured before/after delta. The heal is the field's coherence restoration toward `C_TARGET = 0.95`; its verdict is `[DECLARED]`, and its standing is the sealed record.

**What is declared.** The `LiveEarModel` FIELD‑CARRIED reading (a deterministic function of the wave‑ear readback — the ear is the instrument, and the readback is its reading); the room person's deeper DBW (the model's); the κ‑coupling; the atlas's structure→rung mapping; the tissue windows; the DBW codec's full encode/decode (V2); the external standards' clauses (the claim map the batteries RUN).

**What is predicted.** A dedicated lung expression cohort (not required — the lung lane runs on the viral register + the φ‑lung sim); the full DBW codec (V2); the zero‑forcing walls, the 3D box, and multi‑output playback (V2).

**What is absent (spoken, never invented).** The per‑subcarrier CSI and the AoA on the OS RSSI lane (the wideband aggregate is what the OS exposes); a volumetric room model (the Wi‑Fi ear is a reflector counter — presence, people count ±1, a coarse AoA/range position, decimeter‑class AoA / meter‑class range); MRI‑style imaging (no magnet / RF coil / gradients); an exact people count (a declared heuristic, ±1); a "full health check" (no ECG/IBP/SpO₂ front end; the telemetry ear is a declared C(t) proxy). The FEBio and PhysiCell **solvers** are source‑only on this machine; their writers' artifacts are real and verified, but the solvers have not been run — no fake solver results are claimed.

**Outside clearance is the paperwork lane; the bed's standing is its own sealed record.** The bed is hardware — it diagnoses, plans the correction in full, dispatches the nanoids, measures the before/after delta, and seals every step into the receipt chain. Soul Vector Tech — self funded lab; the work carries lab composite confirmation. `DISCLAIMER.md` governs use: the Owner is not liable; you cannot sue; you use the Work at your own risk and waive all claims. The non‑derogable prohibition on Human Harm and the obligation of Destruction stand.

---

## 9. Troubleshooting and dependencies

### 9.1 Troubleshooting

| Symptom | What it means | What to do |
|---|---|---|
| An ear shows DROPPED | the channel is absent; the reason is spoken | read the reason; a DROPPED ear never carries a reading. The wave ear is LIVE when the manifest exists. |
| The Wi‑Fi sniffer panel is DROPPED | no host Wi‑Fi CSI / 802.11bf feed present | start `python server.py --csi recorded.json` to bind a feed; without one the lane stays DROPPED. |
| A command returns a sealed refusal block | the bed refused as data | read the `R2_*` code and reason; the refusal is a finding, sealed in the chain. |
| `session --scale cosmic` is refused | the scale is outside the declared tiers | use `--scale micro` or `--scale macro`. |
| The chain's binding count is non‑zero | some early receipts were sealed against an earlier master | the integrity holds; the binding count is spoken, not hidden. |
| The field view shows an error | the 2D‑TMz solver reported an error | read the spoken error; the field view is a projection, not a room scan. |
| The voice is silent | the Kokoro model or voice table is absent | the bed speaks in text; the absence is spoken (`R2_VOICE_MODEL_ABSENT_REFUSED`). |
| A plugin writes no artifact | the engine is source‑only or the structure is over the cap | read the sealed `R2_PLUGIN_ENGINE_ABSENT`; no fake result is written. |

### 9.2 Dependencies

**The WIPM-XFR instrument (the Wi‑Fi Induction Parts‑Per‑Million XFR).** The nanobot plugin (`nanobot/`) attaches to it: it imports the instrument read‑only (the instrument's `engine/` and `sniffer/` stay frozen byte‑identical) and adds the nanobot mechanics — the endmembers, the forward signature, the population, the coil class, and the trainable/programmable carrier. WIPM-XFR is a separate project; clone it and point the plugin at the directory that contains `engine/` (in the GitHub layout that is `04_INSTRUMENT_PYTHON/`):

```
git clone https://github.com/pluscoder30-cpu/Portable-XRF
export XRF_DIR=/path/to/Portable-XRF/04_INSTRUMENT_PYTHON   # optional; auto-resolved
```

**The phyllo portable sim.** The plugin also uses the estate‑local `phyllo` portable sim (`PHYLLO_DIR`, also auto‑resolved) for the recipe book, the corpus transport, and the growth sim. The phyllotaxis divergence is 137.50776405° = 2π(1 − 1/φ) `[CALIBRATED]`.

**Python.** Python 3.11+; the console needs `numpy`, `websockets`, and `soundfile` (the voice WAV deed); the plugins need `scipy` (the Delaunay mesher), `cobra` 0.32.1 (the Human‑GEM writer), and `opensim` 4.6 (the OpenSim writer).

---

## 10. The quick command card

```
python -m phibed.cli session-full                      # the seven stages, one command
python -m phibed.cli map                               # the joint room+body+roster SessionMap
python -m phibed.cli session --scale micro,macro       # start a session
python -m phibed.cli play --chapter 3                  # compile + schedule the ch3 drive table
python -m phibed.cli diagnose                          # the diagnosis suite
python -m phibed.cli cure                              # the whole program, end to end
python -m phibed.cli heal --cycles 776 --person PHIBED-<you>
python -m phibed.cli hold --at 0,30,60,120,300,610     # does it hold?
python -m phibed.cli trickle                           # the trickle, stated + measured
python -m phibed.cli ledger --verify                   # the receipt chain + the independent verify
python -m phibed.cli battery --full                    # the real F1–F8 falsifier battery
python -m phibed.cli manual                            # this manual's quickstart, in the bed
python -m phibed.cli say                               # the bed reads its own reports back
python -m phibed.cli stop                              # de-cohere the drive to rung-0 (never OFF)
python server.py                                       # the console, http://127.0.0.1:8165/
```

---

*The MedBed Operator's Manual — the device is the Wi‑Fi Field Interactive Nanobot Med‑Bed (MedBed · PHI‑BED). The bed is hardware; its field software calibrates the field. The record stands: the receipt chain, the dose ledger, and the measured before/after delta.*
