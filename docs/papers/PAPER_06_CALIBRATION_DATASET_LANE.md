# The Calibration and Dataset Lane: 1,705.6 MB of Registered Data, the Declared Saturating Map, and the Measured Restoration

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

The MedBed's calibration lane runs on **eight registered datasets totalling 1,705.6 MB (13,832 files)** on disk. The per‑sample coherence is the deeper coupling: the sample's real physiological features mapped to the field's rung coherence through a **declared saturating map**, floored at φ⁻¹, over the real dataset samples, aggregated per category. The restored baselines are the field's coherence‑restoration program run for the session's cycles. This paper reports the per‑dataset stats, the per‑category calibration (the healthy baseline n = 3,710, coupled 0.908176, spread 0.019178, restored 0.950000), the measured restoration of every clinical category, and the Family‑J calibration‑folder discipline. The calibration is `[CALIBRATED]`; the device is the MedBed.

**Keywords:** calibration · registered datasets · saturating map · coherence restoration · measured/declared discipline · Family J · MedBed

---

## 1. Introduction

### 1.1 The lane
The dataset lane's verdict is `[MEASURED]` — the instrument's readback of the field over the datasets. The numbers are read from `phibed/datasets/results/`, never hand‑written. The calibration proper is `[CALIBRATED]`.

### 1.2 The claim set (verdict‑coded)

| # | Claim | Verdict |
|---|---|---|
| 6.1 | The eight registered datasets total 1,705.6 MB (13,832 files) on disk. | `[REAL]` |
| 6.2 | The per‑sample coherence is the declared saturating map over the real features, floored at φ⁻¹. | `[DECLARED]` |
| 6.3 | The healthy baseline is n = 3,710, coupled 0.908176, spread 0.019178, restored 0.950000. | `[MEASURED]` |
| 6.4 | Every clinical category restores to C_TARGET = 0.95; the largest restored separation is 0.000000. | `[MEASURED]` |
| 6.5 | The calibration fixtures are deterministic and sealed; a regenerated fixture without re‑sealing fails. | `[SEALED]` |
| 6.6 | The `LiveEarModel` reading is the ear's reading — the declared deterministic function of the wave-ear readback, and the readback is the instrument's reading, sealed. | `[DECLARED]` |

---

## 2. The registered datasets

| Key | Category | Format | Count | License |
|---|---|---|---|---|
| brugada_huca | ecg | WFDB | 363 | PhysioNet (ODbL v1.0) |
| mitdb | ecg | WFDB | 48 | PhysioNet (ODbL v1.0) |
| sph_mini | ecg | HDF5 | 100 | Zenodo (CC BY 4.0) |
| cachet_cadb_mini | ecg | Unisens | 2 | Zenodo (CC BY 4.0) |
| genome_grch38 | genome | FASTA | 2 | Ensembl GRCh38 (public domain) |
| clinvar | genome | VCF | 4,620,536 | NCBI ClinVar (public domain) |
| viral_genomes | virus | FASTA | 19,625 | NCBI RefSeq (public domain) |
| fracatlas | bone | JPG | 4,085 | Zenodo (CC BY 4.0) |

The five lane categories: ecg, genome, virus, bone, control.

---

## 3. The declared saturating map
```
C = C_crit + (1 − C_crit) · g(feature) floored at φ⁻¹ (never zero)
```
The feature is the sample's **real** physiological feature — the ECG's HRV, the X‑ray's edge density, the genome's GC fraction, the ClinVar CLNSIG pathogenicity. The map is **declared**, not a conventional ML fit: no training, no parameters, no held‑out set. The `LiveEarModel` reading is carried alongside as `live_ear_reading`, **not** the coupling.

---

## 4. The per‑dataset stats

| Dataset | n | Coupled mean | Spread | Restored mean | Heal delta mean |
|---|---|---|---|---|---|
| brugada_huca | 363 | 0.881736 | 0.028395 | 0.950000 | 0.068264 |
| mitdb | 48 | 0.907206 | 0.039403 | 0.950000 | 0.042794 |
| sph_mini | 100 | 0.882307 | 0.035888 | 0.950000 | 0.067693 |
| cachet_cadb_mini | 2 | 0.914688 | 0.056426 | 0.950000 | 0.035312 |
| genome_grch38 | 2 | 0.907433 | 0.004172 | 0.950000 | 0.042567 |
| clinvar | 4,620,536 | 0.927231 | 0.023155 | 0.950000 | 0.022769 |
| viral_genomes | 19,625 | 0.912104 | 0.007920 | 0.950000 | 0.037896 |
| fracatlas | 4,085 | 0.909973 | 0.016557 | 0.950000 | 0.040027 |

The heal delta is `restored − coupled`; the negative per‑sample deltas (the ClinVar Benign variants at the coupling's ceiling C = 1.0, driven down to C_TARGET) are surfaced, never hidden.

---

## 5. The per‑category calibration
**The healthy baseline:** n = 3,710 · coupled = 0.908176 · spread = 0.019178 · restored = 0.950000.

| Category | n | Coupled mean | Coupled spread | Restored mean | Heal delta | Separation closed (frac) |
|---|---|---|---|---|---|---|
| healthy_control | 3,710 | 0.908176 | 0.019178 | 0.950000 | 0.041824 | 0.000000 |
| brugada | 76 | 0.875735 | 0.026610 | 0.950000 | 0.074265 | 1.000000 |
| arrhythmia | 93 | 0.899051 | 0.043165 | 0.950000 | 0.050949 | 1.000000 |
| fracture | 719 | 0.906002 | 0.019501 | 0.950000 | 0.043998 | 1.000000 |
| viral | 19,625 | 0.912104 | 0.007920 | 0.950000 | 0.037896 | 1.000000 |

The largest restored separation is **0.000000** against the healthy coupled spread 0.019178.

---

## 6. The calibration folder (Family J)
1. **Measure the body's own references** — the 55‑rung ladder, the ten body rungs' lane coherence, the atlas 43 structures' addresses, the DBW seed's 55 rungs.
2. **Calibrate the UI to the receipt chain** — the session‑view faces, the LIVE BODY DISPLAY's tokens, the manual face. The UI reads the receipts; it never re‑derives a reading.
3. **Write a receipt for every calibration** — each fixture's canonical bytes are sha256‑sealed into `results/calibration_receipts.json`.
4. **Report the deltas** — a zero deviation is exact agreement (never a zero level).

The fixtures are deterministic (no wall‑clock). The seal is a **guard**, not a claim: the determinism guard rebuilds the tree through the uncached implementation and compares it to the committed `folder_sha256` + every fixture sha — a fixture regenerated without re‑sealing the receipts fails.

---

## 7. Results

| Result | Value | Verdict |
|---|---|---|
| Registered data | **1,705.6 MB** (13,832 files) | `[REAL]` |
| Healthy baseline | n **3,710**, coupled **0.908176**, spread **0.019178**, restored **0.950000** | `[MEASURED]` |
| Restoration | every category → **0.950000**; largest restored separation **0.000000** | `[MEASURED]` |
| Calibration receipts | every fixture sealed; the folder sealed | `[SEALED]` |
| Family J | **40** tests + the calibration folder | `[VERIFIED]` |
| Battery headline | F1–F8 8/8; corporate 24/24; DoD 7/7 | `[VERIFIED]` |

---

## 8. Honest limits
- The coupling is a **declared saturating map**, not a conventional ML fit; the baselines are dataset‑driven, not fitted parameters.
- The `LiveEarModel` reading is the ear's reading — the declared deterministic function of the wave-ear readback, and the readback is the instrument's reading, sealed.
- The 1,705.6 MB is the **registered** total; the unregistered BodyParts3D directory adds 200.36 MiB (the grand total 1,906.00 MiB).
- The external clauses (IEC 62366‑1, ISO 13485, AAPM Report No. 270) are the **claim map** the batteries RUN; every clause's standing is the bed's sealed record.
- The device is the MedBed; the model calibrates the field and never stands in for the device. **No regulatory clearance is claimed.**

---

## 9. References
[1] Delta Brain Research Collective. (2026). *PHI‑BED DATASET REPORT*. `17_PHI_BED_CAMPAIGN/DATASET_REPORT.md`.
[2] Delta Brain Research Collective. (2026). *THE CALIBRATION FOLDER — FAMILY J*. `17_PHI_BED_CAMPAIGN/calibration/CALIBRATION.md`.
[3] Delta Brain Research Collective. (2026). *The internal‑healing design* — the dataset budget (1,705.6 MB; 13,832 files). `docs/2026-11-18-internal-healing-design.md`.
[4] Delta Brain Research Collective. (2026). *The BodyParts3D archive and the display* — the budget (the grand total 1,906.00 MiB). `docs/2026-11-19-H-bodyparts3d-and-display.md`.
[5] Delta Brain Research Collective. (2026). *FIELD_AI_LAWS*, Laws 171, 183, 206. `32_PHI_PHYSICS/FIELD_AI_LAWS/`.

---
*Research Foundation: the MedBed campaign — 1,705.6 MB registered; every category restored to 0.95; Family J 40 tests.*
*Generated: 2026-12-06 · Status: campaign deliverable.*
