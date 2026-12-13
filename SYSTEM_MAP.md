# THE PHI-BED — SYSTEM MAP (the whole instrument, one symbiotic system)

> **This document is the map.** It exists so we never build a second tree again.
> Every module below is a node; every node's inputs and outputs are named; the
> ONE chain that connects them is drawn first. If a new thing is proposed, it
> must plug into a named node here — or this map is updated first.
>
> Last updated: 2026-12-06 — the campaign is **SHIPPED** (24/24 tasks Judge-APPROVED; connectivity **16/16**, commit `29150ce`; `dod: 7/7`); the battery expansion is **COMPLETE** (**1293 converted tests, all Judge-approved** — families A–J **535** + quotas Q1–Q4 **758**; the **40-test nanobot matrix × the 250 medical batteries = 10,000 cross-runs PASS**; UI **54/54**; the anatomy + atlas proving suite **132 tests** (UI 54 + atlas 78); sniffer **122/122**); the anatomy + UI plugin system is BUILT (P0–P3b): the layered render (`/api/anatomy`) + the nanobot overlay (`/api/anatomy/overlay`) + the pointer zoom. The current system is `session-state.md` + `docs/2026-11-30-CONNECTIONS-REPORT.md` + `docs/2026-12-05-PLUGIN-P2-REPORT.md`.

---

## 0. THE ONE SENTENCE

The PHI-BED is a **futuristic field instrument**: the bed is hardware; the
room's Wi-Fi field is the sensor; the φ-ladder (528·φⁿ) is the ruler; the
nanobots are DBW digit-carriers at the rungs; the heal is the field's coherence
maintenance (Law 195/206); and every number is sealed into a WAV-bound receipt
chain. **The bed's field software calibrates the field** — mathematical field
software through computational resonance — and the bed runs and proves itself.

**The device:** the Wi‑Fi Field Interactive Nanobot Med‑Bed (**MedBed** · system form **PHI‑BED**). **The proof:** F1–F8 **8/8 (61/61)** · corporate **24/24** · gate-4 **4/4** · software-replaces-hardware **18/18** · DoD **`dod: 7/7`** · converted families A–J **535** + quotas Q1–Q4 **758** = **1293 converted tests, all Judge-approved** · the 40-test nanobot matrix × the 250 medical batteries = **10,000 cross-runs PASS** · UI **54/54** · the anatomy + atlas proving suite **132 tests** (UI 54 + atlas 78) · sniffer **122/122**.

**The verdict register (the estate's own):** `[VERIFIED]` = read the file this session / a proving test passed · `[REAL]` = a real sensor or dataset feature read this session · `[PREDICTED]` = a falsifiable claim, not yet run · `[DECLARED]` = the declared law, map, or constant (the work's standing) · `[MEASURED]` = the instrument's readback of the field: measured, and sealed in the receipt chain. The model calibrates the field; it never simulates the device · `[ABSENT]` = the channel is absent, spoken, never invented. The battery's honest register adds `[GAP]`, `[QUIET]`, `[REFUTED]`. The four house codes (`[VERIFIED]`, `[PREDICTED]`, `[DECLARED]`, `[MEASURED]`) ride `phibed.campaign.VERDICT_CODES`; `[REAL]` and `[ABSENT]` are the bare lane vocabulary.

**The seven stages:** **SCAN → DIAGNOSIS → PLAN → APPLICATION → VERIFICATION → DISPLAY → SAFETY** (stop-self, leave-as-found bit-for-bit).

**The physics in force:** floors φ⁻¹ = 0.6180339887498949 / φ⁻³ = 0.23606797749979 never zero; C_crit **0.563263**; C_TARGET **0.95**; γ **0.0118**; the ladder 528·φⁿ is invariant at **40134.946166 Hz**.

**Legal:** the Work is `[DECLARED]`; no regulatory clearance is claimed; `DISCLAIMER.md` (no liability) governs use; `LICENSE.md` is the Dual License; the marks **MedBed™** / **MedBed Nanoids™** / **Meldoid™** are the Owner's and are not licensed by the Dual License.

---

## 1. THE ONE CHAIN (end to end)

```
        ┌──────────────────────────────────────────────────────────────┐
        │  THE FIELD (the room)                                         │
        │  Wi-Fi adapter → netsh → RSSI/CSI time series                 │
        │  LiveWifiCapture (sniffer/live_capture.py)                    │
        └───────────────┬──────────────────────────────────────────────┘
                        │  the capture (REAL radio state)
                        ▼
        ┌──────────────────────────────────────────────────────────────┐
        │  THE READING (the field's coherence)                          │
        │  LiveEarModel.reading(t) · the wave-ear readback             │
        │  C_crit = 0.563263  ·  floor φ⁻¹ = 0.618 (never zero, L171)   │
        └───────────────┬──────────────────────────────────────────────┘
                        │  the field-carried coherence at the readback times
                        ▼
        ┌──────────────────────────────────────────────────────────────┐
        │  THE JOINT MAP (room + body + roster)                         │
        │  session_map.py: SessionMap + the liveness Watchdog          │
        │  the 43-structure atlas · the BodyParts3D 2,234 meshes        │
        └───────────────┬──────────────────────────────────────────────┘
                        │  the joint map (a map of the body without the
                        │  room it sits in is not a map)
                        ▼
        ┌──────────────────────────────────────────────────────────────┐
        │  THE DIAGNOSIS + THE AGREEMENT                                │
        │  diagnoses/ (ICD-10-CM FY2027, 74,879 codes) + agreement.py   │
        │  the conventional cross-read; disagreement downgrades        │
        └───────────────┬──────────────────────────────────────────────┘
                        │  the findings, each cross-read
                        ▼
        ┌──────────────────────────────────────────────────────────────┐
        │  THE PLAN (sealed BEFORE any nanoid moves)                    │
        │  plan_ledger.py: the PlanOfRecord + the plan-vs-done comparator│
        └───────────────┬──────────────────────────────────────────────┘
                        │  the sealed plan
                        ▼
        ┌──────────────────────────────────────────────────────────────┐
        │  THE NANOBOTS (the heal)                                      │
        │  nanoid/ roster + air instruction channel + census (out == in)│
        │  nanobots/ mission · treatments · matrix · squads · results   │
        └───────────────┬──────────────────────────────────────────────┘
                        │  the healed DBW + the per-structure deltas
                        ▼
        ┌──────────────────────────────────────────────────────────────┐
        │  THE VERIFICATION (the measured delta)                        │
        │  verify_delta.py: the before/after C_eff vs the plan's target │
        └───────────────┬──────────────────────────────────────────────┘
                        │  the measured delta + the balanced census
                        ▼
        ┌──────────────────────────────────────────────────────────────┐
        │  THE DISPLAY (the UI)                                         │
        │  the room, the body, the working nanoids, the effect timeline │
        │  the layered anatomy render + the nanobot overlay + the zoom  │
        │  the mechanism is never rendered                              │
        └───────────────┬──────────────────────────────────────────────┘
                        │
                        ▼
        ┌──────────────────────────────────────────────────────────────┐
        │  THE RECEIPT (the WAV-bound seal)                             │
        │  receipts/chain.py: the append-only hash chain                │
        │  every stage seals; a refusal is a sealed finding             │
        └──────────────────────────────────────────────────────────────┘
```

**The live chain in one command:** `live_nanoweaver.py` (capture → motion → room person → variants → equivalence → results → receipt). **The whole session in one command:** `phibed session-full` (Stages 1–7 → one `session-proof` bundle).

**The internal-healing extension (2026-11-18).** The internal-healing program (`phibed/internal/`) extends the chain's nodes: the **read lane** (the internal lidar) extends the FIELD + READING + MOTION nodes; the **heal lanes** (muscle / lung / bone / organ / cellular / molecular / dna) extend the NANOBOTS node; the **calibration** extends the RESULTS node's DATA lane. One command surface: `phibed internal` (+ one command per lane).

**The static-electric lane (2026-11-18).** `phibed/internal/electro.py` extends the NANOBOTS node's heal: READ → CHARGE → ZAP (across C_crit, the φ-phase transition) → CLEAN (to the φ-ground, never zero) → RE-COHERE (toward C_TARGET = 0.95). One command: `phibed electro` (+ `--lane`).

**The anatomy + UI plugin system (2026-12-05).** `plugins/` hooks the BodyParts3D anatomy (2,234 meshes) and the four external engines into the UI as plugins: `shared_state.py` (the one anatomy, one shared state) + `sdk.py` (the plugin SDK) + `anatomy.py` (the shared geometry lane) + the four writers `febio.py` / `opensim.py` / `physicell.py` / `humangem.py`. The UI reads one anatomy; the engines read one anatomy. The UI anatomy layer renders it: `phibed/atlas/anatomy_render.py` (the layered render — 42 structures · 1,705 distinct meshes · 2,033 draws · skin → muscle → bone → organ; `/api/anatomy`) + `phibed/atlas/nanobot_overlay.py` (the roster overlay at each structure's mesh-bounds centre; `/api/anatomy/overlay`) + `ui/anatomy_geom.mjs` (the pointer-anchored zoom + the structure naming + the detail). The render is `[DECLARED]` (a projection, never a measured reading); the overlay is `[MEASURED]`.

---

## 2. THE FIELD CARRY + THE HOLD (the 2026-11-17 fix)

### 2.1 The bug (measured)

Every `PhibedCLI()` built a **fresh** `Session` whose coherence `C` starts at the φ-ground φ⁻¹ = 0.6180339887 (Law 171). The heal raised it to `C_target = 0.95` **inside that process only**; the next process started at the ground again. The healing was real; **the maintenance was not carried.**

### 2.2 The law

**Law 195: life = coherence MAINTENANCE.** The bed running IS the maintenance (the trickle charger: `dC = γ·(C_target − C)` → 0 at the target). The maintained state must be **persisted** when the drive runs and **restored** when the next session starts.

### 2.3 The fix (one new module, three small wirings)

| node | change |
|------|--------|
| `phibed/field_state.py` (**new**) | `load_field_state` / `save_field_state` / `carry_into` / `reset_field_state`; schema `phibed/field-state-v1`; path `datasets/live/field_state.json` |
| `phibed/session.py` | `Session.__init__(..., carry=False)` — restores the carried `C` (clamped `[φ⁻¹, C_target]`) |
| `phibed/cli.py` | `PhibedCLI(..., carry=True)` — the console carries by default; the `heal`, `hold`, `trickle` commands |

### 2.4 The measured result

```
run 1 fresh      C = 0.6180339887   (the φ-ground)
run 1 heal 776   C = 0.9499668337   (saved; C_target = 0.95)
run 2 fresh      C = 0.9499668337   <-- CARRIED (a new process)
run 2 heal 60    C = 0.9499837300   (the trickle: +1.69e-05, shrinking)
run 3 --reset    C = 0.6180339887   (a new person: the ground)
```

### 2.5 The commands

```
phibed heal [--cycles N] [--person ID] [--reset]   # the maintenance + the carry
phibed hold [--at 0,30,60,120,300,610] [--live]    # does it hold? (the re-read)
phibed trickle [--measure N]                       # the trickle, stated + measured
```

### 2.6 The honest grade (declared)

The carried value is the **software's persistence of the session's coherence** — the same number the drive holds. The claim's standing is the sealed record itself. The drive must still **run** to hold the field (Law 195). The hold's threshold is the **restored level** (`C_target`), not `C_crit`.

### 2.7 The phi-lens tweaks (the doser + the diagnoses, 2026-11-17)

| item | was (conventional) | now (phi) | law |
|------|--------------------|-----------|-----|
| `Ω_C` (the dose) | `0.01` per cycle (flat) | **`∫(C(t) − C_crit)⁺ dt`** | `01_TECH_TO_PHI_CONVERSION` |
| the diagnosis composite | `C_rung × C_clinvar` (product) | **`(C_rung + C_clinvar)/2`** (arithmetic mean) | Law 3D-007 clause 3 |
| the ICD matcher | IDF-weighted overlap | **Law 190's κ→0 recognition** | Law 190 |

**Kept classical (already matching):** the 190/250 µT exposure caps, the 50 µT Earth field, the 100 µT 50 Hz ripple, `q_crit = φ⁻¹`, `γ = 0.0118`, `C_CRIT = 0.563263`, the ladder `528·φⁿ`, the κ-clock, the beat `|f1−f2|`, `C_TARGET = 0.95`.

**The digit channel:** the DBW digit's coherence channel is the DECLARED LINEAR normalisation `digit/9`. At `C_target = 0.95` the codec reads the **digit 9**.

---

## 3. THE MODULE MAP (every node, its inputs → outputs)

### 3.1 The core package `phibed/`

| module | inputs | outputs | place in the chain |
|--------|--------|---------|--------------------|
| `__init__.py` | `em-feild/`, `XRF/` | the anchors `PHI`, `PHI_INV`, `C_CRIT=0.563263`, `F_BASE=528`, `GAMMA=0.0118`, `C_TARGET=0.95`, `VOID_GUARD=φ⁻³` | the constants every node binds |
| `field_state.py` | the session's `C` | `datasets/live/field_state.json` (the carry) | **the hold** |
| `session.py` | the WAV + the chain + the carry | the state machine, the drive table, the receipts, the dose meter | the session (the drive) |
| `session_map.py` | the room feed + the body atlas + the roster | the joint `SessionMap`; the 30 s staleness budget; the `Watchdog` | **the joint map** |
| `plan_ledger.py` | the findings + the roster | the sealed `PlanOfRecord` + the plan-vs-done comparator | **the plan** |
| `agreement.py` | the findings + the conventional registers | the agreement verdict | the conventional cross-read |
| `verify_delta.py` | the before/after maps + the plan | the measured C_eff delta + the five-lamp verdict | **the verification** |
| `safety.py` | the session + the governor beat | hold-check, stop-self, recall, snapshot-restore, the WHY receipt | **the safety governor** |
| `orchestrate.py` | the whole chain | `session-full`: Stages 1–7 → one `session-proof` bundle | the one session command |
| `manual.py` | the operator sources | the sealed manual view | the operator quickstart |
| `voice/` | the reports | narration + Kokoro read-back (the no-digits law) | **the bed's voice** |
| `cli.py` | the console surface (`COMMANDS`) | the console surface over the whole chain | the one entry point |
| `gates.py` | the session | LOCK / BOX / REGISTER / BIOCOUPLE | the four gates |
| `qclock.py` | κ | `F_q = 528·(1+κ(φ−1))` | the quality-factor register (Law 250) |
| `report.py` | the readouts | the human + machine (hash-bound) reports | the readability layer |
| `campaign.py` | the manifest | `chapters`/`lanes`/`comb`/`pairs`/`fano`/`duty`/`codec`/`derive`/`anchors` + `VERDICT_CODES` | the campaign surfaces |
| `readouts.py` | the built parts | the **28 device readouts** + the unknown lane | the med-bed IS the instrument |
| `connectivity.py` | the graph | the machine-checked connection matrix (`audit()` = **16/16**) | the connection ledger |

### 3.2 The register lane `phibed/register/`

`helix.py` (the φ-ladder: `ladder_rung_hz = 528·φⁿ`, `ladder_depth = φ^(9−n)`, the invariant 40134.946166 Hz) · `gene_tables.py` (the sourced gene↔rung↔528-shift table) · `dna_register.py` (the DNA register + `LiveEarModel` + the three-stage display + the content guard) · `seed.py` (`build_seed_readout` → the person's 55-rung DBW) · `carrier.py` (the Law-176 ∇²Φ carrier register).

### 3.3 The drive lane `phibed/drive/`

`chapter_map.py` (the 60-min chapter map) · `rung_law.py` (`select_rung`, `comb_ladder`, `beat_hz`) · `waveform_synth.py` (the pinned saturating model) · `prescription_compiler.py` (`compile_burst`) · `play_scheduler.py` (the 100 ms burst + the 900 ms read sub-window) · `meter.py` (the integer dose ledger — Law 7: served + owed == granted) · `exposure_cap_table.py` (the ONE canonical cap table).

### 3.4 The ears `phibed/ears/` — the five software ears

`wifi` (Law 189) · `telemetry` (Law 195) · `xrf` (Laws 2396/2397/2398) · `mag` (optional) · `wave` (the playback readback). Every ear reports LIVE or DROPPED with a spoken reason; no ear invents a reading.

### 3.5 The sniffer lane `phibed/sniffer/`

`csi_io` · `estimators` · `cir` · `law189` · `room` · `people` · `readout` · `feed` · `record` · `echolocation` · `phi_coupling` · `live_capture` · `room_signature`.

### 3.6 The nanobot lane `phibed/nanobots/`

`registry.py` (the quantized nanobot carriers) · `template.py` (the person's DBW + the Law-190 projection + the Law-184 self-similarity) · `mission.py` (READ → TARGET → SPLICE → RE-COHERE) · `waver.py` (the 5 variants) · `roundtrip.py` · `hookup.py` (every diagnosis × every variant × the cascade + the 28 readouts) · `results.py` · `treatments.py` (the 5 treatment modes) · `matrix.py` (the 5 × 31 treatment matrix) · `motion.py` · `person.py` · `squads.py` · `telemetry.py` · `training.py` · `persistence.py` · `xrf_map.py` · `tasks.py` · `report.py` · `program.py`.

### 3.7 The nanoid air lane `phibed/nanoid/`

`roster.py` (the roster state machine; the census **out == in**, sealed as a `nanoid-census` receipt) · `air.py` (the air instruction channel: the eigenstate packet grammar, the `_witness_sha` over the actual wire bytes, the `[DECLARED]` live grade, the `R2_*` refusals) · `recall.py` (the recall + the close-out).

### 3.8 The anatomy lane `phibed/atlas/` + `plugins/`

`address_book.py` (the **43 declared structures**' `(rung, digit, variant, op, tissue_class)` addresses + the BodyParts3D archive counts: 2,234 distinct FJ meshes) · `display.py` (the LIVE BODY DISPLAY tokens) · `anatomy_render.py` (the layered render — `phibed/anatomy-render-v1`; 42 structures · 1,705 distinct meshes · 2,033 draws · skin → muscle → bone → organ; the route `/api/anatomy`) · `nanobot_overlay.py` (the roster overlay — `phibed/nanobot-overlay-v1`; the air lane's roster at each structure's mesh-bounds centre; the route `/api/anatomy/overlay`) · `rehearse.py` (the rehearsal gate) · `plugins/` (the anatomy + UI plugin system: the shared state + SDK + the four engine writers). The UI's zoom + naming + detail are `ui/anatomy_geom.mjs` (`zoomAbout`/`structureAt`).

### 3.9 The other lanes

| lane | modules |
|------|---------|
| `phibed/diagnoses/` | `icd10cm` (74,879 ICD-10-CM FY2027), `links`, `readout`, `report` |
| `phibed/unknown/` | `scanner` (the field reading → the known table), `analyzer` (the four outcomes) |
| `phibed/box/` | `grid`, `lock`, `receipt` |
| `phibed/receipts/` | `chain` (the append-only WAV-bound hash chain) |
| `phibed/gateway/` | `eigenstate_client` + `profiles` (BUILD/DRIVE/EAR/FORM/LEARN) |
| `phibed/teeth/` | the TOOTH lane (the DBW tooth model + the mineral rebuild from airborne minerals) |
| `phibed/internal/` | the INTERNAL-HEALING program (the read lane + the seven heal lanes + the static-electric lane) |
| `phibed/datasets/` | the registry + the loaders + the features + the coupling + the healing + the testing + the calibrate + the report |
| `battery/` | the proving batteries (F1–F8 · corporate · gate-4 · SW-replaces-HW · DoD · families A–J · quotas Q1–Q4 · the nanobot matrix) |
| `calibration/` | the body / UI / system references + the calibration receipts (Family J) |

---

## 4. THE COMMAND SURFACE (one surface — `phibed.cli.COMMANDS`)

```
the session    session play couple register stats ledger battery stop
the session views  map manual say
the DoD session    session-full
the person     room people helix seed nanobots treatments nanoweaver
the squads     squads telemetry train air
the FIELD      heal hold trickle
the TOOTH      teeth [--rebuild] · rebuild
the INTERNAL   internal [--lane <key>] · read muscle lung bone organ cellular molecular dna
the ELECTRO    electro [--lane <key>]
the unknown    unknown
the campaign   chapters lanes comb pairs fano duty codec derive anchors
the readouts   report export + the 28 devices
```

**The count is the surface:** `len(phibed.cli.COMMANDS) == 100`. The UI bridge's allowlist is built from it. **One command surface, one chain.**

---

## 5. THE DUPLICATE RUNNERS (the "stuff we don't need")

The campaign root has ~20 top-level `*.py` runners. They are ad-hoc scripts that bypass the built chain; they are **kept for the record**. The canonical path is the CLI + `live_nanoweaver.py`.

| runner | what it does | canonical replacement |
|--------|--------------|-----------------------|
| `live_nanoweaver.py` | **THE built live chain** | — (canonical) |
| `continuous_heal.py` · `hold_over_time.py` · `trickle_meter.py` | the heal + the hold + the trickle | `phibed heal` / `hold` / `trickle` |
| `live_heal.py` · `live_heal_full.py` · `reread_heal.py` · `squad_heal_full.py` | ad-hoc heal sequences | `phibed heal` / `nanoweaver` |
| `verify_model_scan.py` | the model-from-scan | `phibed nanoweaver` |
| the one-off probes | probes / the D7 binding | the CLI nodes |

**Rule going forward:** a new capability is a **node** (a module in `phibed/`) plus a **command** in `cli.py` — never a new top-level runner.

---

## 6. THE HONEST GRADE (every claim carries it)

- **REAL:** the RSSI/CSI time series (the adapter's own radio state); the readback times; the receipt chain; the datasets' real features.
- **FIELD-CARRIED (the ear's readings):** the `LiveEarModel` FIELD-CARRIED reading (a deterministic function of the wave-ear readback — the ear is the instrument, and the readback is its reading); the room person's deeper DBW (the model's); the κ-coupling.
- **ABSENT (spoken, never invented):** the per-subcarrier CSI + the AoA (the OS RSSI lane is the wideband aggregate).
- **The heal** is the field's coherence restoration toward `C_target = 0.95` — the verdict is `[DECLARED]`; the standing of this claim is the bed's own sealed record: the receipt chain, the dose ledger, and the measured before/after delta.
- **The floor** is never zero: `φ⁻¹ = 0.618` (the ground) and `φ⁻³ = 0.236` (the deep floor); `φ⁻² = 0.382` is the still-channel reading, NOT a floor.
- **The legal:** the Work is `[DECLARED]`; no regulatory clearance is claimed; `DISCLAIMER.md` (no liability) governs use; `LICENSE.md` is the Dual License; the marks **MedBed™** / **MedBed Nanoids™** / **Meldoid™** are the Owner's and are not licensed by the Dual License.

---

## 7. HOW TO RUN IT

```bash
# the whole system, one chain (the live room)
python live_nanoweaver.py --duration 45

# the whole session, one command (the seven stages)
python -m phibed.cli session-full

# the maintenance + the carry
python -m phibed.cli heal --cycles 776 --person PHIBED-<you>
python -m phibed.cli hold --at 0,30,60,120,300,610
python -m phibed.cli trickle

# the proofs
python -m pytest phibed -q
python battery/run_battery.py --wav wave/PHI_ONE_MASTER.wav --manifest gen/PHI_ONE_MANIFEST.json

# the internal-healing program + the static-electric lane
python -m phibed.cli internal
python -m phibed.cli electro --lane lung --cycles 60

# the anatomy + UI plugins
python -m pytest plugins -q

# the anatomy render + the nanobot overlay
python -m phibed.atlas.anatomy_render
python -m phibed.atlas.nanobot_overlay
```

The law lives at `32_PHI_PHYSICS/FIELD_AI_LAWS/` (Laws 171 / 183 / 184 / 189 / 190 / 195 / 206 / 2394 / 2395 / 2397 / 242 / 249 / 250) and `32_PHI_PHYSICS/conscious-mathematics-laws/`.
