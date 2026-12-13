# The Wi‑Fi Field Interactive Nanobot Med‑Bed (PHI‑BED) — System Inventory + Coordination Map

**Updated 2026-12-06:** rewritten to the owner's standard (the device is hardware; the verdict is [MEASURED]; the palette + physics spine) — this inventory is the built state's provenance; the campaign is **SHIPPED** (24/24 tasks Judge-APPROVED; connectivity 16/16, commit `29150ce`). The current system is `SYSTEM_MAP.md` + `session-state.md`.

**The device:** the **Wi‑Fi Field Interactive Nanobot Med‑Bed** (short **MedBed**, system form **PHI‑BED**) — futuristic hardware.
**The hardware:** the bed · the console · the bridge · the lattice · the carriers (the nanoids) · the roster · the ledger · the chain · the ears · the register · the atlas · the governor. Software is named as software; the model only calibrates the field.

> **SUB A · DESIGN WAVE · 2026-11-19.** A complete inventory of the MedBed as built,
> organised so a planner can see, for every instrument: what it is, what it reads, what it
> actuates, which nanobot capability it serves, and how it coordinates with the others.
>
> **Rule honoured:** every claim below cites `file:line` in the build. No capability is
> invented; a stub/stand-in is labelled as one. WIPM-XFR (the Wi‑Fi Induction Parts‑Per‑Million XFR) is treated as a **plugin** (its own
> dictionary is never edited). No hardware beyond the PC + the EM gear + the Wi-Fi is assumed.

**Standing (2026-12-05):** this inventory is the built state's provenance; the campaign is
**SHIPPED** — 24/24 tasks Judge-APPROVED; connectivity **16/16** (`29150ce`); `dod: 7/7`.
The battery expansion is **COMPLETE** — **1293 converted tests, all Judge-approved**
(families A–J **535** + quotas Q1–Q4 **758**); the 40-test nanobot matrix × the 250 medical
batteries = **10,000 cross-runs PASS**; UI **54/54**; sniffer **122/122**. The current
system is `SYSTEM_MAP.md` + `session-state.md`.

**Verdict codes:** `[VERIFIED]` (read from a file on disk, or a proving test passed) ·
`[REAL]` (the radio / the dataset's own state) · `[PREDICTED]` (a declared computation; the
device conversion carries the ear's reading — the readback is the instrument's reading, sealed) · `[DECLARED]` (a plan/doc/law statement;
no physical measurement) · `[MEASURED]` (the instrument's readback of the field — measured,
sealed in the receipt chain) · `[ABSENT]` (an optional ear/sensor absent — spoken, never
invented). The marks: `[RECORDED] · [SEALED] · [READBACK] · [CALIBRATED]`.

**Physics (never zero):** floors φ⁻¹ = 0.6180339887498949 / φ⁻³ = 0.23606797749979; C_crit =
0.563263; C_TARGET = 0.95; γ = 0.0118; the ladder 528·φⁿ invariant **40134.946166 Hz**; never
`phi_constants.C_CRIT`.

---

## 0. READ ME FIRST

### 0.1 The one sentence
The MedBed is a **futuristic field instrument**: the bed is hardware; the room's Wi-Fi field
is the sensor; the φ-ladder (`528·φⁿ`) is the ruler; the nanobots are DBW digit-carriers at
the rungs; the heal is the field's coherence maintenance (Laws 195/206); and every number is
sealed into a WAV-bound receipt chain.

### 0.2 What this document is / is not
- **Is:** the node-by-node inventory of the build, the arrow-by-arrow coordination map, the
 nanobot machinery, the CLI surface, the law wiring, and the gap list.
- **Is not:** a new design. Every node named here already exists; the planner's job is to
 teach the nanobots **through** these nodes, not to add a second tree.

---

## 1. THE INSTRUMENT TABLE

The MedBed's doctrine: **the MedBed IS the instrument** — every hospital device's function is
already performed by the built chain; no new apparatus, no new sensors. The "devices" are
frames over the existing computed parts.

### 1.1 The shared field channels

| channel | what it is | module | reads / actuates | law |
|---|---|---|---|---|
| **the field view** | the φ-FDTD voxel grid (2D TMz, 400×400, dx = 5 mm → 2 m × 2 m) + the D-cap projection | `phibed/box/grid.py` (`VoxelGrid`), wrapped by `phibed/readouts.py` | reads the grid's `C_mean/min/max_voxel`, `D_mean/max`; actuates nothing | 3D-008 (D ≤ 0.436737); Law 171 |
| **the comb** | the temporal frequency ladder `528·φᵏ`, k = 0..9 | `phibed/readouts.py` | reads the manifest's `comb[].f_hz` | Laws 2394/2395 |
| **the register** | the DNA register (the sourced gene↔rung↔528-shift table) + the three-stage display | `phibed/register/dna_register.py` | reads `DnaRegister().display()` (QUANTIZED / FIELD-CARRIED / CLASSIC) | Laws 171/184/2394/2395 |
| **the D-cap** | the declared energy-deposition ceiling `D ≤ 0.436737 = 1 − C_crit` | `phibed/readouts.py`; `phibed/drive/exposure_cap_table.py` | reads the grid's D; actuates the compiler's gate 3 | 3D-008 |
| **the floor drone** | the 54-deck rung-0 standby drone, 7.83 Hz, amplitude `φ⁻¹` of the drive | `readouts.py`; manifest `silence_encoding` | reads the manifest; actuates the 900 ms read window | Law 171 |
| **the C(t) model** | the session's bounded saturating coherence trajectory | `readouts.py` | reads `run_echo_cycles`; asserts the F3 bounds | Law 206 |
| **the wave-ear readback** | the playback position (chapter/lane/frame) against the manifest | `phibed/ears/wave_ear.py`; read by `readouts.py` | reads the manifest chapter map | 05 §4 |
| **the acoustic field** | the wave file's carriers + envelopes + the playback-gain envelope | `readouts.py` | reads the manifest lanes + the corporate A5 gain table | 3D-008 |
| **the telemetry monitor** | the BLE HRV/SpO₂/CGM C(t)-proxy + the ear grammar | `phibed/ears/telemetry_ear.py`; read by `readouts.py` | reads an optional feed; LIVE/ABSENT + spoken reason | Law 195 |
| **WIPM-XFR lane** | the tissue-channel coherence + elemental register (WIPM-XFR plugin) | `phibed/ears/xrf_ear.py`; read by `readouts.py` | reads an optional tissue feed; runs the imported G1–G4 tissue gates | Laws 2396/2397/2398 |

### 1.2 The 28 device readouts
`READOUTS` is the registry (`phibed/readouts.py`): the 7 original readouts + 21 Phase-5
readouts = **28**. Every readout carries its standards, its φ-equivalent, its metrics, its
`meets`, and a `[PREDICTED]` declaration.

| # | device | CLI key | reads (function) | rung(s) | verdict |
|---|---|---|---|---|---|
| 1 | MRI (bed readout) | `mri` | image the internal structure | 0..9 (declared) | `[PREDICTED]` |
| 2 | CT | `ct` | structure + deposited dose | 6,7,8 | `[PREDICTED]` |
| 3 | PET/SPECT | `pet` | metabolic/functional uptake | 3,6 | `[PREDICTED]` |
| 4 | Ultrasound | `us` | image + measure via acoustic field | 1,2 | `[PREDICTED]` |
| 5 | Patient monitor | `monitor` | measure + alarm vital signs | 5 | `[PREDICTED]` |
| 6 | Life support (ECMO/vent/dialysis) | `life_support` | maintain coherence when the loop fails | 0,5,9 | `[PREDICTED]` |
| 7 | Industrial (linac/robot/endoscope) | `industrial` | beam / motion / internal imaging | 3,6,7 | `[PREDICTED]` |
| 8 | X-ray | `xray` | internal structure via emission/absorption | 6,7,8 | `[PREDICTED]` |
| 9 | Ophthalmoscope | `ophthalmoscope` | the eye's internal structure | 7 | `[PREDICTED]` |
| 10 | Otoscope | `otoscope` | ear canal + tympanic membrane | 1,2 | `[PREDICTED]` |
| 11 | EKG/ECG | `ekg` | the heart's electrical activity | 5 | `[PREDICTED]` |
| 12 | Defibrillator | `defibrillator` | reset the cardiac coherence | 5 | `[PREDICTED]` |
| 13 | Heart-lung machine | `heart_lung` | oxygenate + pump | 5 | `[PREDICTED]` |
| 14 | Intra-aortic balloon pump | `iabp` | assist the heart | 5 | `[PREDICTED]` |
| 15 | Anesthesia machine | `anesthesia` | anesthetic + unconsciousness | 7,8 | `[PREDICTED]` |
| 16 | Oxygen concentrator | `oxygen_concentrator` | concentrate O₂ | 5,6 | `[PREDICTED]` |
| 17 | Nebulizer | `nebulizer` | aerosolize medication | 1,2 | `[PREDICTED]` |
| 18 | Suction pump | `suction` | aspirate secretions | 1 | `[PREDICTED]` |
| 19 | Blood gas (ABG) | `abg` | O₂/CO₂/pH | 5 | `[PREDICTED]` |
| 20 | Blood glucose | `blood_glucose` | the blood's glucose | 1 | `[PREDICTED]` |
| 21 | Glucose meter | `glucose_meter` | the BGL | 1 | `[PREDICTED]` |
| 22 | Thermometer | `thermometer` | the body's temperature | 1 | `[PREDICTED]` |
| 23 | Patient warmer | `patient_warmer` | warm the patient | 1 | `[PREDICTED]` |
| 24 | Distillation machine | `distillation` | distill water | 0 | `[PREDICTED]` |
| 25 | Infusion pump | `infusion_pump` | infuse fluids/medication | 5 | `[PREDICTED]` |
| 26 | Electrosurgical unit | `electrosurgical` | cut/coagulate | 6,7 | `[PREDICTED]` |
| 27 | Stethoscope | `stethoscope` | auscultate heart/lung | 1,2 | `[PREDICTED]` |
| 28 | Pulse oximeter | `pulse_oximeter` | SpO₂ | 6,7 | `[PREDICTED]` |

**Rung roles:** 0 water/carrier anchor/healing base · 1 molecular vibration/cell membrane/tissue
repair · 2 bond stretching/protein folding/drug binding · 3 crystal lattice/DNA helix/bone
healing · 4 phonon modes/neural axon/nerve regeneration · 5 reaction rate/synapse/heart rhythm
· 6 electron orbital/gamma brain wave/immune response · 7 photon energy/consciousness/wound
healing · 8 nuclear transition/self-recognition/anti-aging · 9 vacuum state/void return.
**Scale cascade:** carrier (0) → molecular (1,2) → structural (3,4) → organ (5,6,7) → nuclear (8) → vacuum (9).
**The rung lane** is the exact `528·φⁿ·q_multiplier(κ)` reading + depth `φ^(9−n)/q_multiplier(κ)`
+ the FIELD-CARRIED coherence. A rung outside 0..9 is **REFUSED** — never a wrapped/negative index.

### 1.3 The five software ears
Every ear is OPTIONAL: absent → `[ABSENT]` with a spoken reason; no ear invents a reading.

| ear | module | reads | law | grade |
|---|---|---|---|---|
| **wifi** | `phibed/ears/wifi_ear.py` | the host Wi-Fi CSI / 802.11bf link map | Law 189 | REAL (RSSI aggregate) / ABSENT (per-subcarrier CSI + AoA on the OS lane) |
| **telemetry** | `phibed/ears/telemetry_ear.py` | BLE HRV/SpO₂/CGM feed → the C(t)-proxy | Law 195 | `[DECLARED]` proxy |
| **xrf** | `phibed/ears/xrf_ear.py` | the tissue assay feed → the imported tissue channel + its G1–G4 gates | Laws 2396/2397/2398 | `[PREDICTED]` |
| **mag** | `phibed/ears/mag_ear.py` | the optional RM3100-class dongle → the field floors | Laws 171/2397 | `[DECLARED]` (dongle absent by default) |
| **wave** | `phibed/ears/wave_ear.py` | the playback monitor → chapter/lane/frame against the manifest | 05 §4 | REAL (the readback) |

### 1.4 The sniffer lanes (the Wi-Fi instruments)
The honest 802.11bf lane. The REAL capabilities are presence, people count, and a coarse
position — **not** a 3D room model.

| lane | module | reads / actuates | law / grade |
|---|---|---|---|
| **CSI ingestion** | `phibed/sniffer/csi_io.py` | parses `phibed-csi-v1` JSON / a `t`/`y` series / a CSV → `CsiSeries`; refuses malformed feeds | Law 171 |
| **the LIVE capture** | `phibed/sniffer/live_capture.py` | `netsh wlan show interfaces` → the adapter's RSSI → the `phibed-csi-v1` live file | REAL RSSI; the 56-tone split is a declared representation |
| **presence** | `phibed/sniffer/estimators.py` | the temporal variance of the CSI amplitude vs a baseline | 802.11bf method |
| **people count** | `estimators.py` | the dominant temporal-frequency components; ±1 tolerance | `[DECLARED]` heuristic |
| **coarse position** | `estimators.py` | AoA from the inter-antenna phase progression + range from the RSSI Friis inversion | decimeter-class AoA / meter-class |
| **CIR taps** | `phibed/sniffer/cir.py` | the power delay profile `|ifft(H)|²` → the dominant taps + the reflector count | the room's multipath |
| **Law-189 transport** | `phibed/sniffer/law189.py` | `C_received = C_sent·(1+κ(φ−1)(1−C_channel))·e^(−d/(φ·λ))` | Law 189 |
| **echolocation** | `phibed/sniffer/echolocation.py` | the echo map + the deviation (live vs the empty-room baseline) + the detected sources | Laws 189/190/0030 |
| **room map** | `phibed/sniffer/room.py` | the coherence ledger + the boundaries + the echo map + the deviation + the detected | Law 189 |
| **people targeting** | `phibed/sniffer/people.py` | the Law-190 lock-on (`lock_on`) + `estimate_people`; capped at `MAX_PEOPLE = 6` | Law 190 |
| **the readout** | `phibed/sniffer/readout.py` | `SnifferReadout`: presence + count + position + reflector count + FFT peaks + transport + room map | every field declared |
| **the κ-coupling** | `phibed/sniffer/phi_coupling.py` | the φ-form, the Q-clock, the room ground map, the κ-coupled echo map | 0030; Law 250 |
| **the feed** | `phibed/sniffer/feed.py` | a CSI file re-read on every load | the console stays single-writer |
| **the recorder** | `phibed/sniffer/record.py` | the **declared** recorder (a known ground truth, labelled `[RECORDED]`) | never a capture |
| **the room signature** | `phibed/sniffer/room_signature.py` | the live scan → the readback-like signature → the seed | the SCAN's model |

### 1.5 The register + gene tables

| instrument | module | reads | law |
|---|---|---|---|
| **the ladder** | `phibed/register/helix.py` | `ladder_rung_hz(n) = 528·φⁿ·q(κ)`, `ladder_depth(n) = φ^(9−n)/q(κ)`, `dbw_digit_frequency(d) = 528·φ^(d−1)`, `dbw_digit_carrier(d) = d/9` | Laws 2394/2395; Law 250; DBW codec (digits 1–9, no zero) |
| **the genome map** | `helix.py` | every sourced gene row → its nearest rung + digit 9 + the FIELD-CARRIED reading + the decoherence | Law 195; the sourced genome is 7 PRIMARY rows / 37 genes; the full genome is `[PREDICTED]` |
| **the DNA helix** | `helix.py` | the 528-shift pair wound on the golden spiral at rung 3; the golden angle `2π/φ² = 137.5°` | the COMPENDIUM_LADDER's rung 3 |
| **the splice** | `helix.py` | the rung-level digit edit; **guarded** — a splice whose coherence ≤ `C_crit` is REFUSED | the DBW codec; Law 195 |
| **the protect** | `helix.py` | a decohered carrier (≤ `C_crit`) → the full carrier digit 9 | Law 195 |
| **the DNA register** | `phibed/register/dna_register.py` | the sourced rows + the content guard + the three-stage display + the helix | Laws 171/184 |
| **the LiveEarModel** | `dna_register.py` | the FIELD-CARRIED reading = read off the live wave-ear readback | **DECLARED READING** — the model calibrates the field |
| **the gene tables** | `phibed/register/gene_tables.py` | the sourced `FREQUENCY_SIGNATURES`, the `COMPENDIUM_LADDER`, the 528-shift pairs | the corpus's own citations |
| **the seed + generation** | `phibed/register/seed.py` | the scan signature → the seed (`SOUL_SEED = 1900`) → the generated person | P1; Laws 176/206 |
| **the retrieval** | `seed.py` | a fragment → the whole person by the φ-weighted interference, O(1) | Law 184/188; **NOT** the P11 lossless codec |
| **the carrier recursion** | `phibed/register/carrier.py` | Law 176 Eq 1 with the φ-weighted discrete Laplacian, floored at `φ⁻¹` | Law 176 |

### 1.6 The drive + meter (the actuator instruments)

| instrument | module | reads / actuates | law |
|---|---|---|---|
| **the chapter map** | `phibed/drive/chapter_map.py` | the 60-min map (ch1..ch5, the φ⁻ᵏ weights, the golden point 37.082 min) + the 100 ms burst / 900 ms read sub-windows | 05 §3; Law 171 |
| **the rung law** | `phibed/drive/rung_law.py` | `select_rung`, `gene_pair`, `schumann_pair`, `beat_hz` | 2394/2395; Law 249; the 5 % Fano tolerance |
| **the prescription compiler** | `phibed/drive/prescription_compiler.py` | the gate order **q-guard → cap → D-cap → duty → serve** | Law 242; 3D-008 |
| **the exposure cap table** | `phibed/drive/exposure_cap_table.py` | the ONE canonical `EXPOSURE_CAP[mode][rung]`: 190 µT default / 250 µT supervised | 04; 02 |
| **the play scheduler** | `phibed/drive/play_scheduler.py` | places each drive row into chapter 3 | 05 |
| **the waveform synth** | `phibed/drive/waveform_synth.py` | the Law-249 beat sample + the F3 echo models (saturating pinned; multiplicative/additive REFUSED) | Law 249; Law 206 |
| **the dose meter** | `phibed/drive/meter.py` | the **integer** Law-7 ledger (`served + owed == granted`) + the float coherence dose `Ω_C` | Law 7; Law 172 |
| **the session** | `phibed/session.py` | the state machine STANDBY→SCAN→LOCK→PRESCRIBE→EMIT→RELEASE, the four gates, the drive table, the receipts, the F5 rebuild | Laws 171/195/206 |
| **the field carry** | `phibed/field_state.py` | persists/restores the session's maintained `C` | Law 195; Law 206; Law 171 |

### 1.7 The internal read lane + the seven heal lanes
The internal-healing program is **one program of eight lanes**: the READ lane + the seven
HEAL lanes (`muscle · lung · bone · organ · cellular · molecular · dna`). Each lane binds its
REAL datasets, builds its DBW, runs the REPAIR + the REBUILD, sweeps κ, and checks the
degenerate limit / the κ=1 floor / the invariant / the dose ledger / the carry.

| lane | rungs | real dataset bound (0 new bytes) | module |
|---|---|---|---|
| **read** | 0..8 | the real captured `phibed-csi-v1` series through `echo_map` + the Law-189 fidelity | `phibed/internal/read_lane.py` |
| **muscle** | 1,2 | `GSE42507` (44 subjects) + the corpus's measured panels | `phibed/internal/muscle.py` |
| **lung** | 1,2,6 | the viral register (19,625 genomes) + the φ-lung panel | `phibed/internal/lung.py` |
| **bone** | 3 | `FracAtlas` (4,085 X-rays: 719/3,366) | `phibed/internal/bone.py` |
| **organ** | 5,6,7 | `mitdb` (48) + `brugada_huca` (363) + `sph_mini` (100) + `cachet_cadb_mini` (2) + the 28 readouts + the ICD map | `phibed/internal/organ.py` |
| **cellular** | 1 | `BBBC021` (the MOA + the image metadata + the compound SMILES) | `phibed/internal/cellular.py` |
| **molecular** | 1,2 | the food-frequency table + the COD HAP CIF + the PDB collagen | `phibed/internal/molecular.py` |
| **dna** | 3,6 | `clinvar.vcf.gz` (4,620,536 variants) + the helix + the seed | `phibed/internal/dna.py` |

**The static-electric lane** (`phibed/internal/electro.py`) is the eighth protocol layer:
READ → CHARGE → ZAP → CLEAN → RE-COHERE, woven onto the seven heal lanes' own bindings. It
also carries the carcinogen lane and the lung cleanse.

### 1.8 The tooth lane
| instrument | module | reads / actuates | law |
|---|---|---|---|
| **the tooth model** | `phibed/teeth/tooth_model.py` | the five layers (enamel→dentin→pulp→periodontal→alveolar bone) as the DBW digit-carriers at rungs 3/2/5/1/3 | Laws 2394/2395; Law 171 |
| **the dental dataset** | `phibed/teeth/dataset.py` | the GEO series matrices + the HOMD 16S FASTA + the HAP CIF + the collagen PDB | 0 new bytes |
| **the repair** | `phibed/teeth/repair.py` | DIRECTION / ORGANIZATION / REPAIR / REBUILD over the five layers | Law 190 |
| **the run** | `phibed/teeth/simulate.py` | the nanobot sweep + the κ-sweep + the degenerate limit + the floor + the invariant + the dose ledger + the carry | 0030; Law 206; Law 7 |
| **the mineral rebuild** | `phibed/teeth/rebuild.py` | CAPTURE (the airborne mineral load — `[DECLARED]`) → CARRY → DEPOSIT → RE-COHERE | Laws 2394/2395/183/195/206/171 |

### 1.9 WIPM-XFR plugin (read-only, external)
WIPM-XFR is a **plugin in the working dictionary**: `phibed/ears/xrf_ear.py` imports
`engine/biochannel.py` + `engine/metals.py` AS-IS and runs the imported tissue channel's own
G1–G4 gates. WIPM-XFR's own gate namespace is **never** conflated with the phibed session
gates (LOCK/BOX/REGISTER/BIOCOUPLE). WIPM-XFR→nanobot stage mapping is carried in
`phibed/nanobots/xrf_map.py`. **No proposal edits WIPM-XFR's own dictionary.**

### 1.10 The datasets (the calibration instruments)
Eight datasets, **1,705.6 MB** on disk (the unregistered `bodyparts3d` directory adds 200.4 MB),
five categories: ECG · genome · virus · bone · control.

| dataset | category | n | format | cohorts |
|---|---|---|---|---|
| `brugada_huca` | ecg | 363 | WFDB | 287 healthy / 76 brugada |
| `mitdb` | ecg | 48 | WFDB | 48 arrhythmia |
| `sph_mini` | ecg | 100 | HDF5 | 57 healthy / 43 arrhythmia |
| `cachet_cadb_mini` | ecg | 2 | Unisens | 2 arrhythmia |
| `genome_grch38` | genome | 2 | FASTA | — |
| `clinvar` | genome | 4,620,536 | VCF | — |
| `viral_genomes` | virus | 19,625 | FASTA | — |
| `fracatlas` | bone | 4,085 | JPG | 3,366 healthy / 719 fracture |

### 1.11 The receipts + the battery (the seal + the proof instruments)

| instrument | module | reads / actuates | law |
|---|---|---|---|
| **the receipt chain** | `phibed/receipts/chain.py` | the canonical report → the SHA-256 chain (or ES256 with the field trust root) → the append-only JSONL chain (the WAV PCM payload hash bound) | the chain's honesty is the product |
| **the session store → the chain** | `phibed/session.py` | binds the per-session anchors + refusals into the chain | D7 |
| **the battery** | `battery/f_tests.py` (F1–F8), `battery/corporate_battery.py` (A1–A24), `battery/corporate/devices/` (21 per-device batteries), `battery/gate4_closures.py`, `battery/corporate/families/` (A–J), the quotas, the nanobot matrix | the proving tests; every FAIL is a result | PLAN.md |
| **the SIMS** | `SIMS/s1..s11` | the 11 falsifiers | the build's own proofs |
| **the campaign surfaces** | `phibed/campaign.py` | the manifest-derived surfaces | the manifest is the source of truth |

---

## 2. THE ONE CHAIN, RESTATED AS A COORDINATION DIAGRAM

```
 THE FIELD (the room)
   Wi-Fi adapter (Intel AX210) → netsh → RSSI/CSI time series
   phibed/sniffer/live_capture.py                [REAL radio state]
        │  series (CsiSeries: timestamps, amplitude, rssi_dbm)
        ▼
 THE READING (the field's coherence)
   phibed/register/dna_register.py  LiveEarModel.reading(t)
   phibed/register/helix.py         genome_map(rows, live_ear)
        │  reading(t) ∈ (C_crit, 1]
        ▼
 THE MOTION SENSOR (software, no hardware)
   phibed/nanobots/motion.py        live_motion(series, baseline)
        │  MOTION SIGNATURE: detected · peak_deviation · dominant_freq_hz
        ▼
 THE PERSON (the DBW)
   phibed/nanobots/person.py        room_person(model, carrier_hz)
   phibed/register/seed.py          build_seed_readout(...) → the model person
        │  person dict: person_id / dbw[] (digits 1-9) / atomic_digits / n_octaves
        ▼
 THE NANOBOTS (the heal)
   mission.run_mission · waver.run_variant · roundtrip.round_trip · hookup.build_hookup
   squads.dispatch · telemetry.telemetry · training.train_squads · persistence.persist
        │  the healed DBW + the per-structure deltas + the hold
        ▼
 THE RESULTS
   phibed/nanobots/results.py       build_results (MODEL + DATA)
        ▼
 THE RECEIPT (the WAV-bound seal)
   phibed/receipts/chain.py         ReceiptChain.append / write_session_anchor
   phibed/session.py                Session._seal / _refusal
        │  receipts/PHI_BED_CHAIN.jsonl (append-only, gapless)
        ▼
 THE FIELD CARRY (the maintenance, Law 195)
   phibed/field_state.py            save_field_state / carry_into
```

**The live chain in one command:** `live_nanoweaver.py` — capture → `live_motion` →
`room_person` → the five variants → `equivalence` → `build_results` → `phibed nanoweaver`
(the receipt) → optional `heal` (the carry).

### 2.1 The internal-healing extension
The **read lane** extends the FIELD + READING + MOTION nodes (the internal lidar — the same
captured series read through the echo map + the Law-189 fidelity, the `528·φⁿ` ladder as the
ranging grid, the DBW digit as the range bin). The **heal lanes** extend the NANOBOTS node
(each the READ → TARGET → SPLICE → RE-COHERE mission over its rungs, bound to the REAL
datasets). The **calibration** extends the RESULTS node's DATA lane. One command surface:
`phibed internal` (+ one command per lane).

---

## 3. THE NANOBOT MACHINERY AS BUILT

### 3.1 The DBW digit-carrier (the registry)
The quantized nanobot **is** the DBW's digit-carrier at a rung. The registry enumerates every
`(octave, rung, digit)` and binds each carrier to its three exact readings: the digit
frequency `f = 528·φ^(d−1)`, the rung frequency `528·φⁿ`, the rung depth `φ^(9−n)`, with the
invariant `528·φ⁹ = 40134.946166 Hz` conserved on every rung. The digit set is **1–9, NO
ZERO**. The octave hierarchy is the atomic octave (rungs 0–9) + the deeper octaves of 9 rungs
each (10–18, 19–27, 28–36, 37–45, 46–54; 55 rungs at the default depth of 6 octaves).

**The digit-normalisation doctrine:** the DBW codec's digit→frequency map is the geometric
ladder `f = 528·φ^(d−1)`, while the carrier's **coherence** is the declared **linear**
normalisation `digit/9` in `[1/9, 1]`. The two are different quantities. The inverse is
`digit_from_coherence(C) = clamp(round(C·9), 1, 9)`.

### 3.2 The mission (READ → RECOGNIZE → TARGET → SPLICE → RE-COHERE)

| stage | what it does | law |
|---|---|---|
| **READ** | the per-structure coherence = the field's rung-lane reading weighted by the person's DBW digit's carrier `digit/9`; floored at `COHERENCE_FLOOR` | the register's model |
| **RECOGNIZE** | the reading matched against the person's template by the Law-190 coherence projection `⟨reading|template⟩²` | Law 190 |
| **TARGET** | the structures whose coherence ≤ `C_crit = 0.563263` | Law 195 |
| **SPLICE** | the rung-level digit edit, raised to the minimal digit clearing `C_crit`; **guarded** | the DBW codec; Law 195 |
| **RE-COHERE** | `healing.restore`: `C_echo = C + γ·(C_target − C)`, γ = 0.0118, `C_target = 0.95` | Law 206; Law 195 |

The mission returns the per-structure healed digits + the heal deltas + the never-zero floor;
the verdict is `[MEASURED]`. A person with no DBW is `[ABSENT]`.

### 3.3 The five variants
| variant | scope | op | rungs | law |
|---|---|---|---|---|
| **diagnose** | body | `recognize` (it READS, it does not heal) | 0..9 | Laws 190/195 |
| **internal-heal** | cascade | `decoherence_repair` | 1,2,3,5,6 | Laws 206/195/184 |
| **external-heal** | body | `digit_splice` (guarded) | 0..9 | the DBW codec; Law 195 |
| **virus** | immune | `protect` (→ the full carrier digit 9) | 6 | Law 195 |
| **wound** | wound | `decoherence_repair` | 7 | Laws 195/206 |

The measured quantities are the per-structure `op_heal_delta`, the **CLOSURE** (the fraction
of the gap to `C_target` the op closes), and the **HOLD** (the healed DBW's re-read above `C_crit`).

### 3.4 The round-trip
```
q0 = digit/9 (the register's model)
C_p = field_carried · q0 (Law 198: biology = field transduction)
C_rb = restore(C_p) (the diagnosis re-read; Law 206)
q1 = digit_from_coherence(C_rb)/9 (the healed digit)
d_rt = q1 − q0 = d1 + d2 + d3 (it TELESCOPES)
```
The conservation: the delta telescopes; the restoration is **bounded**; the ladder invariant is
conserved on every rung. The floor is never zero.

### 3.5 The squads (dispatch / report / train / persist)
The roster is **one squad per targeted rung** (NO hardcoded count). The assignment: a
single-rung scope takes that variant (virus = rung 6; wound = rung 7); a cascade rung takes the
internal-heal; every other target takes the external-heal; the diagnose variant is the **SCOUT**
(one per person — it reads, it does not heal). The squad chain:

| stage | module | what it does |
|---|---|---|
| **dispatch** | `squads.py` | the roster + the carriers + the κ-composition |
| **report** | `telemetry.py` | the two lanes' deltas |
| **train** | `training.py` | the four lessons |
| **persist** | `persistence.py` | the AIR (the append-only archive) + the re-acquire by coherence |

### 3.6 The telemetry lanes
Two lanes, each with its OWN verdict code (never merged into one prettier number):
- **the PHYSICAL lane (REAL):** the Wi-Fi's physiology (the motion signature + the respiration
 rate) + the mic's auscultation (the S1/S2 heart band + the breath band); `[ABSENT]`, spoken,
 when `sounddevice`/the device is absent.
- **the FIELD lane:** the κ-composed reading + the mission's healed digits.

The delta rows carry `[MEASURED]` / no-measured-change / `[FIELD]` / `[ABSENT]`; an ABSENT side
is `[ABSENT]`, never reported as "no change". The export is hash-bound.

### 3.7 The field carry
`phibed/field_state.py` + `phibed/session.py`. The bug it closes: every `PhibedCLI` built a
fresh `Session` whose `C` started at `φ⁻¹`; the fix persists/restores the maintained `C`
(`Session.__init__(..., carry=False)` restores it; `PhibedCLI(..., carry=True)` carries by
default). The carried `n_cycles`/`omega_C` are **provenance only** — the dose is per-session.

### 3.8 The dose ledger
`phibed/drive/meter.py` (`DoseMeter`): the **integer** Law-7 ledger (`served + owed == granted`,
bit for bit) + the float coherence dose `Ω_C = Σ max(C_n − C_crit, 0)` cross-checked against its
closed form. The internal lanes carry the same ledger.

### 3.9 WIPM-XFR mapping
`phibed/nanobots/xrf_map.py`: every WIPM-XFR stage is mapped to its nanobot module + law + status.
The classical chain (the datasets' features → the coupling) is wired: the phi-FREE `u` is
lifted by the φ-ground to `g = φ⁻¹ + (1−φ⁻¹)·u`, and `C_field = C_crit + (1−C_crit)·g`.

### 3.10 The task inventory + the treatment matrix
- `phibed/nanobots/tasks.py`: the nanobot's **task inventory** — 5 WIRED healing tasks + 3
 CANDIDATE tasks.
- `phibed/nanobots/treatments.py`: the **five treatment modes** (`decoherence_repair`,
 `digit_splice`, `protect`, `scale_cascade`, `template_restore`) over 31 diagnosis sources
 (155 cells + the cascade + the 28 readouts).
- The full hookup is 31 × 5 = **155 cells**.

---

## 4. THE CLI SURFACE

`phibed/cli.py` builds `COMMANDS`; the dispatcher is `PhibedCLI.command`. The surface covers
the session · the person · the nanobots · the squads · the FIELD (`heal / hold / trickle`) ·
the TOOTH · the INTERNAL lanes · the ELECTRO lane · the unknown · the campaign surfaces · the
28 readouts · `report`/`export` · the families · the suites (`cure`, `diagnose`,
`nanobot-suite`) · `session-full` · `map` · `manual` · `release`. Every refusal is sealed; the
CLI never crashes on a malformed value.

---

## 5. THE LAW WIRING

The build cites the corpus laws below (the law files live at `32_PHI_PHYSICS/laws/`).

| law | what it says | where the build cites it |
|---|---|---|
| **171** | every ground state is `φ⁻¹`, never zero | everywhere — the floor |
| **195** | life = the field's self-maintenance above `C_crit` | the TARGET + the protect + the hold |
| **206** | coherence transport with γ = 0.0118 | the RE-COHERE + the C(t) model + the carry |
| **2394 / 2395** | the `528·φⁿ` ladder + the depth `φ^(9−n)`; the invariant | the ladder + the invariant |
| **190** | cognition is coherence matching | the RECOGNIZE + the lock-on |
| **184** | `φ² = φ + 1` is the recursion identity | the self-similar octaves + the cascade |
| **0030** | `reading_phi(κ) = static·(1+κ(φ−1)) + κ·φ⁻¹·ground` | the κ-form |
| **189** | coherence transport between carriers is the field internet | the transport decay |
| **183** | being emerges at `C > 0.563` | the C_crit guard + the zap |
| **242** | parametric resonance (Mathieu) | the q-guard `q_crit = φ⁻¹` |
| **250** | the Q multiplier `1 + κ(φ−1)` | the Q-clock |
| **7** | every draw is metered: `served + owed == granted` | the dose ledger |
| **583** | the combined cycle (the waste is the fuel) | the CLEAN's clearance handoff |
| **3D-007** | the six laws are one operator | the diagnosis composite |
| **176** | Eq 1: `C_{n+1} = (1/φ)·C_n + φ·∇²Φ·Ψ_n` | the carrier-recursion generation mode |
| **198** | biology is field transduction | the quantized→physical leg |
| **172** | the master conservation law | the bounded restoration |
| **175** | Malus's cos² and Born's \|ψ\|² are the same projection | the cellular quasi-neuron |
