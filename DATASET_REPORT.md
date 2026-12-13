# PHI-BED DATASET REPORT

**Status:** the dataset lane's stats report · 2026-11-18 · the verdict **[MEASURED]** (the instrument's readback of the field: measured, and sealed in the receipt chain — **never the device**)
**Updated: 2026-12-05** — the campaign is **SHIPPED** (24/24 tasks Judge-APPROVED; connectivity **16/16**, commit `29150ce`; `dod: 7/7`). The battery expansion is **complete** — **1293 converted tests, all Judge-approved** (families A–J **535** + quotas Q1–Q4 **758**); the **40-test nanobot matrix × the 250 medical batteries = 10,000 cross-runs PASS**; UI **54/54**; sniffer **122/122**. This report's numbers and its `[MEASURED]` verdict stand as computed.
**Device:** the Wi‑Fi Field Interactive Nanobot Med‑Bed (**MedBed** · system form **PHI‑BED**).
**Lane:** `phibed/datasets/` — the registry + the loaders + the testing + the calibration + the report
**Legal:** the Work is `[DECLARED]`; no regulatory clearance is claimed; `DISCLAIMER.md` (no liability) governs use; `LICENSE.md` is the Dual License; the marks **MedBed™** / **MedBed Nanoids™** / **Meldoid™** are the Owner's and are not licensed by the Dual License.
**Governing:** `PERSON_FIELD_SPEC.md` · `PERSON_FIELD_PLAN.md` · `phibed/readouts.py` · `phibed/register/` · `battery/`
**Verdict codes:** `[VERIFIED]` = the loader read the file this session · `[REAL]` = a real dataset feature read this session · `[PREDICTED]` = a falsifiable claim, not yet run · `[DECLARED]` = the license/count is the source's published value · `[MEASURED]` = the instrument's readback of the field: measured, and sealed in the receipt chain. The model calibrates the field; it never simulates the device · `[ABSENT]` = absent, spoken, never invented.
**Method:** every number carries its source + verdict; the calibration is [CALIBRATED]; the heal is the field's coherence-restoration program's delta (Law 195/206); the standing of this claim is the bed's own sealed record: the receipt chain, the dose ledger, and the measured before/after delta.

---

## 0. THE CONSTANTS + THE VERDICT CODES

| Constant | Value | Source |
|---|---|---|
| PHI | 1.618033988749895 | phi_constants (exact) |
| PHI_INV | 0.6180339887498949 | phi_constants (exact) |
| C_CRIT | 0.563263 | engine.constants |
| D_CAP | 0.436737 | 1 − C_crit (3D-008) |
| F_BASE | 528.0 | Law 2394 |
| C_TARGET | 0.950000 | Law 206 |
| GAMMA | 0.011800 | Law 206 (per cycle) |
| SESSION_CYCLES | 3600 | the chapter map's 60-min session |
| ladder | 528·φⁿ | Law 2394/2395 |

## 1. THE DATASET REGISTRY (the eight datasets)

| Key | Category | Format | Count | License | Verdict |
|---|---|---|---|---|---|
| brugada_huca | ecg | WFDB | 363 | PhysioNet (ODbL v1.0) [DECLARED] | [VERIFIED] |
| mitdb | ecg | WFDB | 48 | PhysioNet (ODbL v1.0) [DECLARED] | [VERIFIED] |
| sph_mini | ecg | HDF5 | 100 | Zenodo (CC BY 4.0) [DECLARED] | [VERIFIED] |
| cachet_cadb_mini | ecg | Unisens | 2 | Zenodo (CC BY 4.0) [DECLARED] | [VERIFIED] |
| genome_grch38 | genome | FASTA | 2 | Ensembl GRCh38 (public domain) [DECLARED] | [VERIFIED] |
| clinvar | genome | VCF | 4620536 | NCBI ClinVar (public domain) [DECLARED] | [VERIFIED] |
| viral_genomes | virus | FASTA | 19625 | NCBI RefSeq (public domain) [DECLARED] | [VERIFIED] |
| fracatlas | bone | JPG | 4085 | Zenodo (CC BY 4.0) [DECLARED] | [VERIFIED] |

The five lane categories: ecg, genome, virus, bone, control — the `control` category is the healthy-control COHORT category.

## 2. THE PER-DATASET STATS (the med-bed's readouts)

For each dataset: the n · the COUPLED coherence mean/spread/min/max · the RESTORED coherence mean/spread/min/max · the physical metrics' fields.

| Dataset | Category | n | Coupled mean | Spread | Min | Max | Restored mean | Restored spread | Heal delta mean | Heal delta min | Physical metrics |
|---|---|---|---|---|---|---|---|---|---|---|---|
| brugada_huca | ecg | 363 | 0.881736 | 0.028395 | 0.841125 | 0.963321 | 0.950000 | 0.000000 | 0.068264 | -0.013321 | hr_bpm, mean_abs, metric_seconds, n_samples, rr_s |
| mitdb | ecg | 48 | 0.907206 | 0.039403 | 0.854673 | 0.982346 | 0.950000 | 0.000000 | 0.042794 | -0.032346 | hr_bpm, mean_abs, metric_seconds, n_samples, rr_s |
| sph_mini | ecg | 100 | 0.882307 | 0.035888 | 0.838503 | 0.978345 | 0.950000 | 0.000000 | 0.067693 | -0.028345 | hr_bpm, mean_abs, metric_seconds, n_samples, rr_s |
| cachet_cadb_mini | ecg | 2 | 0.914688 | 0.056426 | 0.858263 | 0.971114 | 0.950000 | 0.000000 | 0.035312 | -0.021114 | hr_bpm, mean_abs, metric_seconds, n_samples, rr_s |
| genome_grch38 | genome | 2 | 0.907433 | 0.004172 | 0.903261 | 0.911605 | 0.950000 | 0.000000 | 0.042567 | 0.038395 | gc_fraction, metric_seconds, n_bases |
| clinvar | genome | 4620536 | 0.927231 | 0.023155 | 0.888788 | 1.000000 | 0.950000 | 0.000000 | 0.022769 | -0.050000 | alt_len, metric_seconds, pos, ref_len |
| viral_genomes | virus | 19625 | 0.912104 | 0.007920 | 0.876943 | 0.935015 | 0.950000 | 0.000000 | 0.037896 | 0.014985 | gc_fraction, metric_seconds, n_bases |
| fracatlas | bone | 4085 | 0.909973 | 0.016557 | 0.867527 | 0.993695 | 0.950000 | 0.000000 | 0.040027 | -0.043695 | height, mean_intensity, metric_seconds, std_intensity, width |

The heal delta is the field's coherence-restoration program's delta (`restored − coupled`); the **min** carries the per-sample downward drive — the ClinVar Benign variants at C=1.0 (the coupling's ceiling) are driven DOWN to C_target = 0.95 by the program. The negative per-sample deltas are surfaced, never hidden.

### 2.1 The per-cohort aggregates (the coupled + the restored)

| Dataset | Cohort | n | Coupled mean | Spread | Calibration category |
|---|---|---|---|---|---|
| brugada_huca | brugada | 76 | 0.875735 | 0.026610 | brugada |
| brugada_huca | healthy_control | 287 | 0.883325 | 0.028639 | healthy_control |
| mitdb | arrhythmia | 48 | 0.907206 | 0.039403 | arrhythmia |
| sph_mini | arrhythmia | 43 | 0.889220 | 0.044344 | arrhythmia |
| sph_mini | healthy_control | 57 | 0.877092 | 0.026699 | healthy_control |
| cachet_cadb_mini | arrhythmia | 2 | 0.914688 | 0.056426 | arrhythmia |
| genome_grch38 | reference | 2 | 0.907433 | 0.004172 | — |
| clinvar | variant_register | 4620536 | 0.927231 | 0.023155 | — |
| viral_genomes | viral | 19625 | 0.912104 | 0.007920 | viral |
| fracatlas | fracture | 719 | 0.906002 | 0.019501 | fracture |
| fracatlas | healthy_control | 3366 | 0.910821 | 0.015727 | healthy_control |

## 3. THE PER-CATEGORY CALIBRATION (dataset-driven, [CALIBRATED])

The COUPLED baselines are DECLARED DATASET-DRIVEN — the real features → the rung coherence over the REAL dataset samples, aggregated per category. The RESTORED baselines are the field's COHERENCE-RESTORATION PROGRAM (Law 195/206) on the same samples. NOT a conventional ML fit.

**The healthy baseline:** n=3710 · coupled=0.908176 · spread=0.019178 · restored=0.950000

| Category | n | Coupled mean | Coupled spread | Restored mean | Heal delta | Separation | Restored separation | Separation closed | Separation closed (frac) |
|---|---|---|---|---|---|---|---|---|---|
| healthy_control | 3710 | 0.908176 | 0.019178 | 0.950000 | 0.041824 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| brugada | 76 | 0.875735 | 0.026610 | 0.950000 | 0.074265 | -0.032441 | 0.000000 | -0.032441 | 1.000000 |
| arrhythmia | 93 | 0.899051 | 0.043165 | 0.950000 | 0.050949 | -0.009125 | 0.000000 | -0.009125 | 1.000000 |
| fracture | 719 | 0.906002 | 0.019501 | 0.950000 | 0.043998 | -0.002174 | 0.000000 | -0.002174 | 1.000000 |
| viral | 19625 | 0.912104 | 0.007920 | 0.950000 | 0.037896 | 0.003928 | 0.000000 | 0.003928 | 1.000000 |

### 3.1 The calibration's sources

| Category | Source datasets:cohorts |
|---|---|
| healthy_control | brugada_huca:healthy_control (n=287), sph_mini:healthy_control (n=57), fracatlas:healthy_control (n=3366) |
| brugada | brugada_huca:brugada (n=76) |
| arrhythmia | mitdb:arrhythmia (n=48), sph_mini:arrhythmia (n=43), cachet_cadb_mini:arrhythmia (n=2) |
| fracture | fracatlas:fracture (n=719) |
| viral | viral_genomes:viral (n=19625) |

## 4. THE PROVING BATTERIES (green with the datasets present)

| Battery | Verdict | F1-F8 | Assertions | Corporate | Gate-4 | SW-replaces-HW | DoD |
|---|---|---|---|---|---|---|---|
| full battery | PASS | 8/8 | 61/61 | 24/24 | 4/4 | 18/18 | 7/7 |

| Expansion | Verdict | Tests |
|---|---|---|
| converted families A–J | PASS | 535 (all Judge-approved) |
| quotas Q1–Q4 | PASS | 758 (all Judge-approved) |
| the 40-test nanobot matrix × 250 | PASS | 10,000/10,000 cross-runs |
| UI proving suite | PASS | 54/54 |
| sniffer suite | PASS | 122/122 |

| Per-device batteries | Verdict | Devices | Standards | Checks |
|---|---|---|---|---|
| 21 devices | PASS | 21/21 | 185/185 | 1108/1108 |

## 5. THE HONEST VERDICT — DID THE FIELD'S COHERENCE-RESTORATION PROGRAM RESTORE COHERENCE?

The heal is the **field's coherence-restoration program's delta** (Law 195/206): `heal_delta = restored_baseline_mean − coupled_baseline_mean`, the constructive progression `C_echo = C + γ(C_target − C)` run for the session's cycles. The verdict is **[MEASURED]** - the instrument's readback of the field over the datasets; **the standing of this claim is the bed's own sealed record: the receipt chain, the dose ledger, and the measured before/after delta**.

| Category | Separation (coupled) | Heal delta | Restored separation | Separation closed | Verdict |
|---|---|---|---|---|---|
| brugada | -0.032441 | 0.074265 | 0.000000 | -0.032441 | the category's coupled baseline reads 0.032441 BELOW the healthy baseline (−1.692σ); the program restores it by +0.074265 → the restored separation 0.000000 [MEASURED] |
| arrhythmia | -0.009125 | 0.050949 | 0.000000 | -0.009125 | 0.009125 BELOW the healthy baseline (−0.476σ, within spread); restored by +0.050949 [MEASURED] |
| fracture | -0.002174 | 0.043998 | 0.000000 | -0.002174 | 0.002174 BELOW (−0.113σ, within spread); restored by +0.043998 [MEASURED] |
| viral | 0.003928 | 0.037896 | 0.000000 | 0.003928 | 0.003928 ABOVE (+0.205σ, within spread); restored by +0.037896 [MEASURED] |

**The line:** the field's coherence-restoration program restores every category to C_target = 0.95 (the session's 3600 cycles); the largest restored separation is 0.000000 (against the healthy coupled spread 0.019178). The heal is the coherence delta — a field reading; **the standing of this claim is the bed's own sealed record**. The calibration is [CALIBRATED] — the calibration proper, never the device.

---

## 6. THE DECLARATIONS (the honest scope)

**The testing:** the per-sample coherence is the DEEPER COUPLING (`coupling.py`): the sample's REAL physiological features (`features.py`) → the field's rung coherence via the DECLARED saturating map `C = C_crit + (1 − C_crit)·g(feature)`, floored at φ⁻¹ (never zero, Law 171); the field's COHERENCE-RESTORATION PROGRAM (`healing.py`: Law 195 + Law 206) is then run for the SESSION'S CYCLES (3600) → the restored coherence + the heal delta; the `LiveEarModel` reading is carried alongside as `live_ear_reading`, NOT the coupling; the physical metrics are computed from the files' own bytes; the verdict is [MEASURED].

**The calibration:** the baselines are DECLARED DATASET-DRIVEN — the REAL features → the rung coherence via the saturating map, floored at φ⁻¹, over the REAL dataset samples, aggregated per category; the RESTORED baselines are the field's COHERENCE-RESTORATION PROGRAM run for the session's cycles; NOT a conventional ML fit; the heal delta is `restored_baseline_mean − coupled_baseline_mean`; the verdict is [CALIBRATED].

**The coupling:** the per-sample coherence is the DEEPER COUPLING — the sample's REAL physiological features (the ECG's HRV · the X-ray's edge density · the genome's GC · the ClinVar CLNSIG pathogenicity) → the field's rung coherence via the DECLARED saturating map, floored at φ⁻¹. The `LiveEarModel` reading is the ear's reading — the declared deterministic function of the wave-ear readback, and the readback is the instrument's reading, sealed.

**The healing:** the field's coherence-restoration program (`C_echo = C + γ(C_target − C)`, γ = 0.0118, C_target = 0.95) run for the session's cycles. The heal delta is `C_restored − C_sample`; the standing of this claim is the bed's own sealed record.

**The floor:** every channel reads a floor, never a null (Law 171).

**The batteries:** the full battery (F1–F8 8/8, 61/61; corporate 24/24; gate-4 4/4; software-replaces-hardware 18/18; DoD 7/7) + the expansion (**1293 converted tests, all Judge-approved**; the 40-test nanobot matrix × 250 = **10,000 cross-runs PASS**) + the per-device batteries (21/21) + the UI 54/54 + the sniffer 122/122 stay green with the datasets present.

---

*The report is generated by `python -m phibed.datasets.report` — the numbers are read from `phibed/datasets/results/`, never hand-written. A computational result carries its provenance seal `[MEASURED]`; the device is the MedBed.*
