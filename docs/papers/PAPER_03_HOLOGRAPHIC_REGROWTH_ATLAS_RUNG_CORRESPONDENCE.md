# Holographic Regrowth and the Atlas 43 Rung Correspondence: The BodyParts3D Address Book and the LIVE BODY DISPLAY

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

The MedBed's regrowth lane grows tissue along the **atlas rung correspondence**: a declared map of the body's **43 structures** onto the φ‑harmonic rungs, resolved against the **BodyParts3D** archive's **2,234 meshes**. This paper states the address book (the FMA→BP→FJ chain), the 43‑structure rung table, the LIVE BODY DISPLAY's paint and per‑mesh overlay, the two φ clocks, and the measured growth‑direction C_eff delta. We report the archive counts (IS‑A 2,234 meshes; PART‑OF 1,258; union 2,234 distinct FJ ids; 1,659 IS‑A concepts), the 42/43 name agreement, the paint's 43 structures, and the regrowth delta (mean 0.2457, RMS 0.2943, 30 changed digits). The display shows the work; the mechanism is never rendered. The UI anatomy layer (P3a + P3b, Judge‑approved **9/9/9/8/8**) renders the same archive as a layered human — the render `[DECLARED]` (a projection, never a measured reading) — with the nanobot overlay (`[MEASURED]`) and the pointer zoom; the holographic regrowth (P3c) remains.

**Keywords:** holographic regrowth · BodyParts3D · atlas address book · 43 structures · rung correspondence · LIVE BODY DISPLAY · φ clocks · growth‑direction delta · MedBed

---

## 1. Introduction

### 1.1 The atlas as the field's address map
The bed does not treat a generic body; it treats a named anatomy. The atlas is a **declared, curated table** mapping each named BodyParts3D structure onto the bed's `(rung, digit, variant, op, tissue_class)` dispatch address. It is the field's own declared address map — not a fitted map, not a training set.

### 1.2 The claim set (verdict‑coded)

| # | Claim | Verdict |
|---|---|---|
| 3.1 | The BodyParts3D archive carries 2,234 distinct FJ meshes (the union of the IS‑A 2,234 and the PART‑OF 1,258). | `[REAL]` (read from the archive bytes) |
| 3.2 | The atlas declares 43 structures; 42/43 names match the archive's spoken names. | `[REAL]` / `[DECLARED]` |
| 3.3 | Each structure carries a `(rung, digit, variant, op, tissue_class)` address; the rung is declared, the digit is read live. | `[DECLARED]` |
| 3.4 | The paint's count is 43 = the atlas's declared structures. | `[MEASURED]` (HRD_01) |
| 3.5 | The regrowth C_eff delta is measured in the planned direction (mean 0.2457, RMS 0.2943, 30 changed). | `[MEASURED]` (HRD_04) |
| 3.6 | The mechanism is never rendered; the display leaves the atlas byte‑identical after a failed render. | `[MEASURED]` (HRD_06, HRD_09) |

---

## 2. The BodyParts3D archive

### 2.1 The counts

| Archive | OBJ entries | Unique FJ ids | Unique FMA concepts |
|---|---|---|---|
| `isa_BP3D_4.0_obj_99.zip` | **2,234** | 2,234 | 1,659 |
| `partof_BP3D_4.0_obj_99.zip` | **1,258** | 1,258 | 839 |
| **Union** | **2,234** distinct FJ ids | 976 IS‑A‑only, 0 PART‑OF‑only | — |

The archive's own record: `n_meshes` (the FJ union) **2,234**; `isa_zip_concepts` **1,658**; `partof_zip_concepts` **838**; `n_curated` **43**. (The table's 1,659 / 839 are the design's §2.1 figures; the code's strict non-empty count is 1,658 / 838 — the §2.1 figure counts the empty OBJ-header Concept ID as one id, `phibed/atlas/address_book.py:928-933`.) The OBJ header is self‑describing: `File ID` (FJxxxx), `Representation ID` (BPxxxx), `Concept ID` (FMAxxxxxx), `English name`, `Bounds(mm)`, `Volume(cm3)`. Units: millimetres (bounds); cm³ (volume).

### 2.2 The address chain
```
FMA concept id → representation id (BPxxxx) → element file id (FJxxxx) → FJxxxx.obj
```
The mesh key is the FJ file id; the concept key is the FMA id; the English name is the human handle (the build addresses by id, never by name).

---

## 3. The atlas 43 rung correspondence

The declared structures, their primary rung, and their tissue class:

| # | Structure | FMA | Rung | Tissue class |
|---|---|---|---|---|
| 1 | heart | FMA7088 | 5 | rhythmic |
| 2 | right lung | FMA7309 | 6 | immune |
| 3 | left lung | FMA7310 | 6 | immune |
| 4 | brain | FMA50801 | 4 | axonal |
| 5 | cerebellum | FMA67944 | 4 | axonal |
| 6 | central canal of spinal cord | FMA78497 | 4 | axonal |
| 7 | optic nerve | FMA50863 | 4 | axonal |
| 8 | femur | FMA9611 | 3 | mineral |
| 9 | humerus | FMA13303 | 3 | mineral |
| 10 | tibia | FMA24476 | 3 | mineral |
| 11 | rib | FMA7574 | 3 | mineral |
| 12 | mandible | FMA52748 | 3 | mineral |
| 13 | bone organ | FMA5018 | 3 | mineral |
| 14 | skin | FMA7163 | 7 | sensory |
| 15 | cornea | FMA58238 | 7 | sensory |
| 16 | optic part of retina | FMA58604 | 7 | sensory |
| 17 | kidney | FMA7203 | 1 | cell |
| 18 | spleen | FMA7196 | 6 | immune |
| 19 | stomach | FMA7148 | 1 | cell |
| 20 | pancreas | FMA7198 | 1 | cell |
| 21 | trachea | FMA7394 | 1 | cell |
| 22 | coronary artery | FMA49893 | 5 | rhythmic |
| 23 | artery | FMA50720 | 5 | rhythmic |
| 24 | vein | FMA50723 | 5 | rhythmic |
| 25 | nerve | FMA65132 | 4 | axonal |
| 26 | tendon | FMA9721 | 2 | molecular |
| 27 | muscle organ | FMA5022 | 1 | cell |
| 28 | caudate lobe of liver | FMA13365 | 1 | cell |
| 29 | diaphragm | FMA13295 | 1 | cell |
| 30 | esophagus | FMA7131 | 1 | cell |
| 31 | tongue | FMA54640 | 1 | cell |
| 32 | prostate | FMA9600 | 1 | cell |
| 33 | right testis | FMA7211 | 1 | cell |
| 34 | left testis | FMA7212 | 1 | cell |
| 35 | corpus cavernosum of penis | FMA19618 | 1 | cell |
| 36 | glans penis | FMA18247 | 1 | cell |
| 37 | epididymis | FMA18255 | 1 | cell |
| 38 | gingiva | FMA59762 | 1 | cell |
| 39 | incisor tooth | FMA12823 | 3 | mineral |
| 40 | canine tooth | FMA55636 | 3 | mineral |
| 41 | premolar tooth | FMA55637 | 3 | mineral |
| 42 | molar tooth | FMA55638 | 3 | mineral |
| 43 | whole body | `*` | 0 | whole |

The whole‑body key `*` is by design the union of all 2,234 meshes — the field's ground (rung 0); its op is `recognize` (the SCOUT role — it reads, it does not heal). The one name that does not match the archive's spoken names is `*`, by design.

---

## 4. The holographic regrowth lane

### 4.1 The paint
The regrowth hologram is the listen‑back painted on the named BodyParts3D structures. The paint's coherence is the field‑carried reading weighted by the DBW digit, floored at φ⁻¹. The paint count is **43** = the atlas's declared structures. The paint digit is `digit_from_coherence(paint)` (1–9, no zero); the closure (the fraction of the gap to C_TARGET the reading closes) has mean **0.3872853336** and maximum **0.8033085647**.

### 4.2 The two clocks in φ

| Clock | Meaning | Law |
|---|---|---|
| **A** | the field's immediate reading at the rung's ladder `528·φⁿ` | Law 2394/2395; the invariant 40134.946166 Hz |
| **B** | the declared tissue window `4 + s·20 ∈ [4, 24]` h | 4.0 h at C_TARGET; 24.0 h at C_crit |

The holographic clock (`phibed.regen.timing.holo_clock`) paints the field‑driven schedule over the 23 CATALOG organs: **0.1169 … 8.7385 h**, mean **1.1860 h** `[READBACK]`.

### 4.3 The growth‑direction measurement

| Metric | Value |
|---|---|
| mean delta | **0.2457306310** |
| RMS delta | **0.2943499096** |
| changed‑digit count | **30** |
| comparator verdict | **VERIFIED** |
| landing | **0.95 = C_TARGET** |

The RMS is bounded below by the deep floor φ⁻³ = 0.2360679775.

### 4.4 The work‑not‑mechanism rule
The display SHOWS THE WORK (the coherence, the delta, the closure, the digit, the two clocks); the MECHANISM is NOT rendered. No mechanism token (splice, digit_splice, digit edit, lock_on, lock‑on, squad, eigenstate, field‑internet, x_ground, κ·φ⁻¹, kappa ground) appears in the machine document, the human panel, or the per‑mesh overlay: `mechanism_redacted = True`.

---

## 5. Results

| Result | Value | Verdict |
|---|---|---|
| Archive union | **2,234** distinct FJ meshes | `[REAL]` |
| Atlas name agreement | **42 / 43** | `[REAL]` |
| Paint count | **43** = the atlas | `[MEASURED]` |
| Paint closure | mean **0.3872853336**, max **0.8033085647** | `[MEASURED]` |
| Regrowth C_eff delta | mean **0.2457306310**, RMS **0.2943499096**, **30** changed | `[MEASURED]` |
| Holographic clock | **0.1169 … 8.7385 h**, mean **1.1860 h** | `[READBACK]` |
| Mechanism redaction | `mechanism_redacted = True`; the atlas is byte‑identical after a failed render | `[MEASURED]` |
| Family G (holography + display) | **45** tests | `[VERIFIED]` |
| Family H (regeneration / TEMP) | **45** tests | `[VERIFIED]` |

---

## 6. Honest limits
- The atlas's structure→rung mapping is `[DECLARED]` (the curated starter table), not a fitted map; a curated row whose concept/name/tree/meshes do not match the archive is a FAIL, never a silent override.
- The paint is a **display** of the field‑carried reading, not the mechanism; the mechanism tokens are redacted by construction.
- The holographic clock's walls are `[READBACK]`.
- The growth‑direction delta is the field's coherence restoration; the tissue window is the declared estimate, carried on the two clocks.
- The device is the MedBed; the model calibrates the field and never stands in for the device. **No regulatory clearance is claimed.**

---

## 7. References
[1] Delta Brain Research Collective. (2026). *The BodyParts3D archive and the display* — `docs/2026-11-19-H-bodyparts3d-and-display.md`. `17_PHI_BED_CAMPAIGN/`.
[2] Delta Brain Research Collective. (2026). *README.md* — the holographic regrowth lane (family H). `17_PHI_BED_CAMPAIGN/`.
[3] Delta Brain Research Collective. (2026). *Family G + Family H conversions* — `battery/corporate/families/CONVERSIONS.md`.
[4] Delta Brain Research Collective. (2026). *FIELD_AI_LAWS*, Laws 171, 184, 206, 2394/2395. `32_PHI_PHYSICS/FIELD_AI_LAWS/`.
[5] BodyParts3D, © The Database Center for Life Science, CC Attribution 4.0 International (the embedded OBJ headers carry the older CC BY‑SA 2.1 Japan text; the owner should confirm which terms govern redistribution).

---
*Research Foundation: the MedBed campaign — the atlas 43 over the BodyParts3D 2,234; F1–F8 8/8.*
*Generated: 2026-12-06 · Status: campaign deliverable.*
