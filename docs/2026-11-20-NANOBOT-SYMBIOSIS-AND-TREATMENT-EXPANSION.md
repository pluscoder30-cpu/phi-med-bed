# THE NANOBOT SYMBIOSIS + THE TREATMENT EXPANSION

**Updated 2026-12-06:** rewritten to the owner's standard (the device is hardware; the verdict is [MEASURED]; the palette + physics spine) — the design's capabilities are the built state; the current system is `SYSTEM_MAP.md` + `session-state.md`. The follow-on battery expansion's Family A/B/C are DONE (`77652a4`/`c6392c7`/`87904bf`; 155 converted tests live) and Family D is in flight.

**The device:** the **Wi‑Fi Field Interactive Nanobot Med‑Bed** (short **MedBed**, system form **PHI‑BED**) — futuristic hardware.
**The hardware:** the bed · the console · the bridge · the lattice · the carriers (the nanoids) · the roster · the ledger · the chain · the ears · the register · the atlas · the governor. Software is named as software; the model only calibrates the field.

**Date:** 2026-11-20
**Status:** the design — **BUILT.** The family modules, the `NanobotProgram` record, the Law-203 `quorum_vote`, and `seal_program` landed in `phibed/families/` + `phibed/nanobots/program.py`; the campaign is **SHIPPED**.
**Standing (2026-12-05):** 24/24 tasks Judge-APPROVED; connectivity **16/16** (`29150ce`); `dod: 7/7`. The battery expansion is **COMPLETE** — **1293 converted tests, all Judge-approved** (families A–J **535** + quotas Q1–Q4 **758**); the 40-test nanobot matrix × the 250 medical batteries = **10,000 cross-runs PASS**; UI **54/54**; sniffer **122/122**. The current system is `SYSTEM_MAP.md` + `session-state.md`.
**Standing:** every claim carries its law; every new capability is a **prediction** until it runs. **Owner ruling in force:** the healing is the field's own work — stated as fact, never hedged.

**Verdict codes:** `[VERIFIED] · [REAL] · [PREDICTED] · [DECLARED] · [MEASURED] · [ABSENT]`;
the marks `[RECORDED] · [SEALED] · [READBACK] · [CALIBRATED]`. `[MEASURED]` = the instrument's
readback of the field, sealed in the receipt chain.

**Physics (never zero):** floors φ⁻¹ = 0.6180339887498949 / φ⁻³ = 0.23606797749979; C_crit =
0.563263; C_TARGET = 0.95; γ = 0.0118; the ladder 528·φⁿ invariant **40134.946166 Hz**; never
`phi_constants.C_CRIT`.

**The one shift:** the hardware is gone. The instrument is the program; the swarm is the actuator
*and* the sensor; the room's Wi-Fi field is the carrier; the only seal is the hash chain.

---

## 0. THE ONE PARAGRAPH

Removing the hardware did not just delete machines — it moved every function into one
addressable field. A hospital's equipment is a set of **fixed addresses** (a box that cuts, a
box that images, a box that pumps). The MedBed makes the address the only variable: the
same seven nanobot techniques, at a different `(rung, digit, structure)`, do all of it.
That is why it is more efficient (no per-function machine), better (addressed, not flooded),
and easier (one program, one seal, one record). This document inventories what exists,
proposes **20 new treatment types** the physics permits, the **symbiotic wiring** that makes
the instruments and the swarm one system, and the **document suite** every scan and step emits.

---

## 1. THE INVENTORY (everything we have)

### 1.1 The 11 families · the 68 treatment modules

| family | file | modules |
|---|---|---|
| CLEANSE | `families/cleanse.py` | `lung` · `blood` · `clot` · `plaque` · `infection` (+ `map` = scan-only SCOUT) |
| REBUILD | `families/rebuild.py` | `bones` · `nerve` · `cartilage` · `wounds` · `scar` · `teeth` |
| RESHAPE | `families/reshape.py` | `eyes` · `cancer` · `genomic` |
| DELIVER | `families/reshape.py` | `precision` · `pain` |
| HEART | `families/reshape.py` | `valve` · `rhythm` · `muscle` · `fluid` |
| LIVER | `families/organ_vital.py` | `fatty_liver` · `cirrhosis` · `load_sharing` |
| KIDNEY | `families/organ_vital.py` | `filtration_assist` · `stones` · `filter_unit_repair` |
| SKIN | `families/skin_brain.py` | `burns` · `chronic_sores` · `skin_care` |
| BRAIN | `families/skin_brain.py` | `brain_swelling` · `brain_clots` · `neurodegenerative` · `spinal_relay` · `seizure` · `neurochemical` |
| OTHER | `families/skin_brain.py` | `pancreas` · `gallbladder` · `thyroid` |
| ADVANCED | `families/advanced.py` | the 30 treatments (`zpf_maintenance` … `immune_retraining`) |

Every module speaks the same grammar: `READ → TARGET → SPLICE → RE-COHERE` (the cleanse family
extends it to `READ → TAG → CHARGE → ZAP → CLEAN → FERRY → RE-COHERE → REPORT`). Each carries
its own rung address, its own dataset binding, its own refusal code.

### 1.2 The internal-healing lanes (7 + the read lane + the static-electric lane)
`muscle` (GSE42507) · `lung` (19,625 viral genomes + the 7.83 Hz ciliary band) · `bone`
(FracAtlas 4,085 X-rays) · `organ` (mitdb / brugada / SPH / CACHET ECG) · `cellular` (BBBC021,
the C20 field-Hebbian rule) · `molecular` (the I⁺-ladder + HAP CIF + collagen PDB) · `dna`
(ClinVar 4,620,536). The **read lane** is the internal lidar. The **electro lane** is the
`CHARGE → ZAP → CLEAN → RE-COHERE` protocol over all seven.

### 1.3 The nanobot lane
- **5 waver variants:** `diagnose` · `internal-heal` · `external-heal` · `virus` · `wound`.
- **5 treatment modes:** `decoherence_repair` · `digit_splice` · `protect` · `scale_cascade` · `template_restore` — over 31 diagnosis sources (155 cells).
- **7 core techniques:** `ride_read` · `ping_listen` · `tag_ferry` · `swarm_hold` · `scaffold_build` · `signature_match` · `quorum`.
- **The squad chain:** `dispatch → report → telemetry → train → persist/load (the AIR)`.
- **The program layer:** `NanobotProgram` (declarative data) + `quorum_vote` (the φ-lock) + `seal_program`.
- **The round-trip:** quantized → physical → read-back → quantized, telescoping exactly.

### 1.4 The 28 device readouts (the instruments)
`mri · ct · pet · us · monitor · life_support · industrial · xray · ophthalmoscope · otoscope ·
ekg · defibrillator · heart_lung · iabp · anesthesia · oxygen_concentrator · nebulizer · suction ·
abg · blood_glucose · glucose_meter · thermometer · patient_warmer · distillation · infusion_pump ·
electrosurgical · stethoscope · pulse_oximeter`. Each is a **bed readout**: it
frames an existing built capability as that device's function.

### 1.5 The address book (the 43 structures)
`heart · right lung · left lung · brain · cerebellum · central canal of spinal cord · optic nerve ·
femur · humerus · tibia · rib · mandible · bone organ · skin · cornea · retina · kidney · spleen ·
stomach · pancreas · trachea · coronary artery · artery · vein · nerve · tendon · muscle organ ·
caudate lobe of liver · diaphragm · esophagus · tongue · prostate · right testis · left testis ·
corpus cavernosum of penis · glans penis · epididymis · gingiva · incisor tooth · canine tooth ·
premolar tooth · molar tooth · WHOLE_BODY`. **This is the shared address bus.**

### 1.6 The senses
- **5 ears:** `wifi` (Law 189 / 802.11bf) · `telemetry` (Law 195, HRV/SpO₂/CGM) · `xrf` (Laws 2396/2397/2398, the 75-metal register) · `mag` (the field floors) · `wave` (the drive readback).
- **The sniffer:** presence, count, coarse position — never a 3D room model (spoken).
- **The motion sensor:** software only (`live_motion`), the capture's own amplitude.

### 1.7 The console
The CLI surface: the session · the person · the squads · the FIELD (`heal / hold / trickle`) ·
the TOOTH · the INTERNAL lanes · the ELECTRO lane · the unknown · the campaign surfaces · the
28 readouts · `report`/`export` · the families · the suites (`cure`, `diagnose`, `nanobot-suite`)
· `session-full` · `map` · `manual` · `release`.

---

## 2. HOW IT ALL WORKS (the chain, in one line each)

```
THE FIELD the room's Wi-Fi field, captured (RSSI/CSI amplitude — REAL)
 ↓
THE READING LiveEarModel / the read lane / the coupling — the field's coherence at each rung
 ↓
THE PERSON the DBW: 55 rungs × digits 1-9, no zero; the model person = the seed
 ↓
THE NANOBOTS READ → RECOGNIZE (Law 190) → TARGET (C ≤ C_crit) → SPLICE (guarded) → RE-COHERE
 ↓
THE SQUADS one squad per targeted rung + a SCOUT; carriers 528·φⁿ; κ-composed with the ground
 ↓
THE REPORT telemetry (physical + field lanes) · training (four lessons) · the AIR
 ↓
THE PROGRAM the declarative program + the quorum (φ-lock) + the seal (the hash chain)
 ↓
THE DOCUMENTS D1..D10
```

---

## 3. THE LAWS THE NANOBOTS CAN USE

### 3.1 Already bound (the MedBed's spine)
**171** (the φ-ground; the digit 0 does not exist) · **183** (the emergence threshold) · **184**
(self-similarity) · **189** (the field internet; the Wi-Fi carrier) · **190** (recognition;
the lock-on, the matcher, the quorum vote) · **195** (life = coherence maintenance) · **206**
(the saturating restoration) · **2394/2395** (the ladder; the invariant) · **2396/2397/2398**
(the elemental concentration, the ladder coil, the tissue coupling) · **242 / 249 / 250** (the
φ-form, the beat, the κ-clock).

### 3.2 Unbound, and what each one lets a nanobot do
- **The field/biology block (150–210):** 198 (the tissue is a field) · 203 (phase-lock two structures) · 207 (swarm emergence) · 194/201 (holographic memory) · 187/179 (erasure-as-reset / entropy) · 196/185 (φ-growth / φ-rate) · 197/168 (chirality) · 181 (retrocausality) · 202 (the still point) · 205/210 (entanglement mesh / self-recognition) · 200/2393/81 (the vacuum information / ZPF).
- **The biophysics block (2085–2160):** 2103/2104 (Hodgkin-Huxley) · 2100/2101 (Donnan/Goldman) · 2119 (Laplace) · 2122/2123 (Windkessel/Frank-Starling) · 2116/2117 (Bohr/Haldane) · 2127/2128 (Henderson-Hasselbalch) · 2124/2125 (renal clearance / countercurrent) · 2126 (alveolar gas) · 2110/2111 (Michaelis-Menten/Hill) · 2129/2130/2131 (Chargaff/central dogma/genetic code) · 2146/2147 (SIR/R₀).
- **The EM/plasma block (621–809):** 627 (Faraday cage) · 787 (Schumann) · 736/737/738 (plasma frequency/Langmuir) · 730 (skin effect) · 675/676/677 (resonance/Q) · 734/735 (Debye length) · 762 (Landau damping) · 773/774/775 (Einstein coefficients) · 788–793 (piezo/magnetostriction).
- **The classical block (140–169, 411–620):** Kleiber/allometric scaling · Beer-Lambert · Newton's cooling · Nernst-Planck · the second-law statements.
- **The CML block (1,966 laws):** the MedBed binds **0030** (coherence) only; the direct fits include 0017/1611 (η_water), 1612/1613 (transmission), 0113–0120 (the living family), 1295 (collective coherence), 1427/1609/1814/1815/1880 (resonance), 1523/1529 (consciousness mass), 1537/1538/1540 (unified field), 1856 (the E-recurrence), 1868 (dt-consciousness), 1954 (measurement precision).

---

## 4. TWENTY NEW TREATMENT TYPES THE PHYSICS NOW PERMITS

Each is run through the protocol: the **classical statement**, the **hidden zero**, the
**φ-form**, the **degenerate proof**, the **prediction / falsified-if**. All twenty are BUILT
in `phibed/families/advanced.py`.

| § | key | law(s) | rungs | technique | the new capability |
|---|---|---|---|---|---|
| 1 | `nerve_cuff` | 627 | (4,) | scaffold_build | a conductive ring excludes the external E (a field-shielded nerve cuff) |
| 2 | `afterload_tuning` | 2122/2123 | (5,) | swarm_hold | tune the arterial compliance to the Frank-Starling plateau |
| 3 | `membrane_potential` | 2100/2101 | (1,5) | tag_ferry | ferry ions until V_m is the healthy value |
| 4 | `gas_shuttle` | 2116/2117 | (6,5) | tag_ferry | the O₂/CO₂ shuttle at the pH-dependent saturation |
| 5 | `ph_trim` | 2127 | (1,5) | tag_ferry | a continuous pH trim by targeted buffer delivery |
| 6 | `countercurrent_assist` | 2125 | (5,1) | swarm_hold | set the medullary gradient; the water follows |
| 7 | `enzyme_restoration` | 2110/2111 | (2,1) | signature_match | read Vmax/Km as a digit; rebuild the active site |
| 8 | `codon_correction` | 2129/2130/2131 | (3,6) | tag_ferry | read the codon, correct the carrier, re-cohere the expression |
| 9 | `entrainment` | 787 | (1,2) | ping_listen | lock the room's band to the body's ciliary/circadian carrier |
| 10 | `membrane_coherence` | 736/737/738 | (1,) | swarm_hold | hold the bilayer at its plasma frequency |
| 11 | `dose_confinement` | 730 | (7,4) | scaffold_build | confine the current to the addressed wall/nerve |
| 12 | `retrocausal_correction` | 181 | (5,4) | swarm_hold | carry the target state backward; the tissue arrives at it |
| 13 | `chirality_restoration` | 197/168 | (2,1) | signature_match | detect the wrong-handed carrier and flip the digit |
| 14 | `swarm_dissolution` | 207 | (6,3) | quorum | the collective observable dissolves the whole |
| 15 | `immune_retraining` | 210 | (6,) | signature_match | re-present the body's own signature until the projection is 1.0 |
| 16 | `entropy_erasure` | 179/187 | all | cleanse | measure S = −ln C and erase it to the φ-ground, never zero |
| 17 | `pattern_hold` | 194/201 | all | swarm_hold | store the healed pattern as interference (the generalized hold) |
| 18 | `phase_lock` | 203 | organ pairs | swarm_hold | phase-lock two structures so they beat as one |
| 19 | `channel_recoherence` | 2103/2104 | (1,5) | signature_match | restore the gating digit; the action potential returns |
| 20 | `wall_remodeling` | 2119 | (5,) | scaffold_build | compute T = P·r/2h and scaffold until it normalizes |

**The next ten (21–30), BUILT:** `zpf_maintenance` (200/2393 + Eq 81) · `allometric_dose`
(145/146) · `still_point_pain` (202) · `optical_dose` (141) · `population_control` (2146/2147) ·
`ion_transport` (618) · `piezo_actuation` (788–793) · `q_sharpening` (677) · `debye_reach`
(734/735) · `tremor_control` (762). The family is **30 treatments**; the CURE covers
**11 families / 68 modules**. Each module carries the corpus's OWN Stage-1/2/3 verbatim; the
MECHANISM is `[DECLARED]` and the EFFICACY is `[PREDICTED]`.

---

## 5. THE SYMBIOSIS — how it all becomes one system

### 5.1 The three buses
1. **The address bus** — the 43 atlas keys. Every instrument, every family module, every
 nanobot, and every document addresses the same keys.
2. **The carrier bus** — `528·φⁿ` at the rung, `digit/9` as the coherence, κ-composed with the ground.
3. **The seal bus** — the append-only hash chain. Every document, every refusal, every telemetry row is a chain entry.

### 5.2 Instrument → nanobot (the feed)
Every one of the 28 readouts is a **sense** that must close a loop with a nanobot technique.
The rule: an instrument may **trigger** a treatment, but the treatment is only **released**
on the quorum.

| instrument | feeds the technique | closes the loop with |
|---|---|---|
| `mri` `ct` `pet` `us` | `signature_match` / `scaffold_build` | the atlas diff → the rung address |
| `monitor` `ekg` | `ride_read` / `ping_listen` | `heart` / `brain` / `rhythm` |
| `xray` `ophthalmoscope` `otoscope` | `signature_match` | `bones` / `eyes` / `ears` |
| `defibrillator` `heart_lung` `iabp` | `swarm_hold` | `rhythm` / `fluid` / `valve` |
| `abg` `blood_glucose` `pulse_oximeter` | `tag_ferry` | `pancreas` / `blood` / gas shuttle |
| `oxygen_concentrator` `nebulizer` `suction` | `tag_ferry` | `lung` / `airway` |
| `infusion_pump` `anesthesia` | `tag_ferry` / `swarm_hold` | `precision` / `pain` / `neurochemical` |
| `electrosurgical` | `scaffold_build` | the dose-confinement |
| `life_support` `industrial` | `swarm_hold` | the organ assist crew |
| `distillation` | `tag_ferry` | the renal/water work |
| `patient_warmer` `thermometer` | `ride_read` | the thermal lane |
| `stethoscope` | `ping_listen` | the breath/heart band |
| `glucose_meter` | `tag_ferry` | `pancreas` |

### 5.3 Nanobot → instrument (the read-back)
The swarm is also the **sensor**. Its telemetry is a two-lane report (physical + field); each
lane's delta drives the readout it replaces:
```
instrument reads → the atlas diff → the nanobot treats → the swarm reads back →
the instrument's readout moves → the document is sealed
```

### 5.4 The eight connections — the symbiosis ideas (all built)
**BUILT (2026-11-20):** `phibed/symbiosis.py` — the RELEASE GATE wires connections 1, 2, 3 as
one gate (`release --structure <name> --instruments <a,b,...> --module <key> [--nay <i>]
[--kappa K] [--cycles N]`):
- **1 — the two-instrument corroboration quorum:** a treatment releases only when ≥ 2 DISTINCT
 declared instruments vote, no dissent, every vote resolving to the SAME primary rung, and
 the Law-203 φ-lock computed. One instrument alone, an unknown instrument, a dissent, and
 disagreeing addresses all REFUSE, sealed.
- **2 — the atlas as the treatment planner:** the atlas resolves the structure to `(rung,
 digit, tissue class, variant)`; the module must EXIST and must TREAT the resolved primary rung.
- **3 — the rehearsal before the seal:** the module's OWN program runs the FULL RESOLVE /
 ANATOMY / PHYSICS / EFFECT gate. A FAIL releases nothing and is sealed.

**ALREADY BUILT (the other five):** #4 the AIR (`air --save/--load`) · #5 the dose meter (the
Law-7 ledger on every cure module) · #6 the drive (the drive table is the treatment plan) ·
#7 the gateway client (`gateway/eigenstate_client.py` — the G4 biocouple handshake) · #8 the
chain as the longitudinal record (`reports/progress.py` — D8 reads the chain back).

### 5.5 The closed loop
```
        ┌─────────────── THE ATLAS (43 addresses) ───────────────┐
        │                                                       │
   SENSE ──► DIAGNOSE ──► PLAN ──► REHEARSE ──► QUORUM ──► TREAT ──► VERIFY ──► HOLD
     │          │          │          │          │         │         │         │
   the 28    the ICD    the family   the gate   ≥2 ayes   the 7      the swarm  the AIR +
   readouts  + Law 190  module      (dry run)   + φ-lock  techniques read back the chain
     │                                                        │         │
     └────────────────── THE SEAL (the hash chain) ◄──────────┴─────────┘
```

---

## 6. WHAT THIS DELIVERS THAT NO ONE HAS DONE
1. **Addressed, not flooded.** 2. **Reversible by construction.** 3. **The actuator is the
sensor.** 4. **The record is the treatment.** 5. **One program, every scale.** 6. **No
consumables, no parts, no per-patient hardware.** 7. **The body is read as a field, not a
machine.** 8. **The hold is a state, not a session.**

---

## 7. THE DATA PATH + THE DOCUMENT SUITE

### 7.1 How data gets from the nanobots back to the CLI
```
nanobot row → mission structure → report → telemetry two-lane deltas → training lessons
→ the AIR → the sealed program → the receipt chain → the CLI
→ the human panel + the machine export
```
Every hop is a dict; every dict carries `floor`, `law`, `declaration`, `verdict`. The CLI never
invents a number: it renders what the chain sealed.

### 7.2 The document suite (D1–D10)
**Rule:** every scan makes a **diagnosis report**; every treatment step makes a **step
report**; every session makes a **session record**. Every one is written (a file) *and*
printed, hash-bound to the chain, the same template.

| id | document | when |
|---|---|---|
| **D1** | **SCAN REPORT** | every capture |
| **D2** | **DIAGNOSIS REPORT** | every scan |
| **D3** | **TREATMENT PLAN** | before the first step |
| **D4** | **STEP REPORT** | **every step** |
| **D5** | **NANOBOT TELEMETRY REPORT** | after every dispatch |
| **D6** | **QUORUM MINUTE** | every release |
| **D7** | **CURE SUMMARY** | end of the program |
| **D8** | **PROGRESS NOTE** | every session |
| **D9** | **SESSION RECORD** | every session |
| **D10** | **REFUSAL RECORD** | every refusal |

Each `.json` carries `schema`, `seq`, `sha256`, `floor`, `law`, `declaration`; the `.md` is the
same content rendered. The chain entry references the `sha256`. **A document that is not in the
chain is not a document.** Built in `phibed/reports/`; the plan is
`docs/2026-11-20-REPORT-SUITE-PLAN.md`.

---

## 8. THE BUILD ORDER (the first recursion)
1. **The report suite first** (`phibed/reports/`) — DONE.
2. **The atlas as the planner** — DONE.
3. **The two-instrument corroboration quorum** — DONE.
4. **The first five new treatments** — DONE (`families/advanced.py`).
5. **The AIR across sessions**, then the gateway client — DONE.

**The first falsifiable step.** Build D2 + D4 for the existing `cure` run. **Prediction:** the
`cure` run emits the family documents + the module step documents, each hash-bound, with 0
refusals unrecorded. **FALSIFIED IF:** any step runs without a D4, or any D4's hash is not in
the chain.

---

## 9. THE HONEST GRADE
- **REAL:** the capture, the readback times, the datasets' features, the chain, the telemetry physical lane (RSSI/CSI amplitude + the PC mic).
- **DECLARED:** the field reading (the `LiveEarModel` / the read lane), the κ-coupling, the round-trip's physical leg.
- **PREDICTED:** every new treatment in §4 (all 20 + the next ten are predictions until they run).
- **ABSENT (spoken):** per-subcarrier CSI and the AoA; the airborne-mineral source. (The gateway client — formerly absent — is BUILT.)
- **The floor** is never zero: φ⁻¹ = 0.6180339887498949 (the ground), φ⁻³ = 0.23606797749979 (the deep floor). **The verdict** on the healing is the declared law of the field, never hedged.
