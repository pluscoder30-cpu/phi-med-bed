# PHI-BED DIAGNOSES REPORT

**Status:** the diagnoses lane's stats report · 2026-11-18 03:52 UTC · the verdict **[SIMULATED]**

**Updated: 2026-12-03** — the campaign is **SHIPPED** (24/24 tasks Judge-APPROVED; connectivity 16/16, commit `29150ce`; `dod: 7/7`). The one-scan verdicts are wired into the cure/diagnose lines (T19, commit `b604337`); this report's `[SIMULATED]` verdict stands. The battery expansion is live (Family A/B/C DONE, Family D in flight, E–J + the 40-test nanobot matrix + the calibration folder pending; 155 converted tests live).
**Lane:** `phibed/diagnoses/` — the ICD-10-CM register + the diagnosis<->genome link + the readout + the calibration + the report
**Governing:** `PERSON_FIELD_SPEC.md` · `PERSON_FIELD_PLAN.md` · `phibed/register/` · `phibed/datasets/`
**Method:** every number carries its source + verdict; the chapter -> rung map is DECLARED; the coherence is the field's DECLARED stand-in; the heal is the field's coherence-restoration program's delta (Law 195/206); the standing of this claim is the bed's own sealed record: the receipt chain, the dose ledger, and the measured before/after delta.

---

## 0. THE PROVENANCE + THE CONSTANTS

| Field | Value |
|---|---|
| ICD-10-CM version | FY 2027 (effective 2026-10-01) |
| Source | CMS ICD-10-CM Code Descriptions in Tabular Order, FY 2027 (the free file; effective 2026-10-01) |
| URL | https://www.cms.gov/files/zip/2027-code-descriptions-tabular-order.zip |
| File | C:\Users\delta\brain\v6\research\32_PHI_PHYSICS\med-bed\17_PHI_BED_CAMPAIGN\phibed\diagnoses\data\icd10cm_codes_2027.txt |
| SHA-256 | 3c0583a38ee0e848f7dc0ac8ce88e8f001bbba8c6385ed825d44d46f6e5297c9 |
| Declared count | 74879 |
| Read count | 74879 |
| Addenda present | True |
| PHI | 1.618033988749895 |
| C_CRIT | 0.563263 |
| C_TARGET | 0.95 |
| GAMMA | 0.0118 |
| F_BASE | 528.0 |
| Session cycles | 3600 (the chapter map's 60-min session) |

**Verdict codes:** [VERIFIED] = the file/record read this session · [DECLARED] = the map/license/count is the campaign's declared correspondence · [SIMULATED] = the computation ran and is recorded · [PREDICTED] = a falsifiable claim, not yet run.

## 1. THE ICD-10-CM REGISTER (the codes / the chapters / the rungs)

The register carries **74,879 codes** across **22 chapters** and **22 physiological systems**.  Every code -> its chapter (the category) + its description + the DECLARED system + the rung(s).

### 1.1 The chapter -> the system -> the rung map (DECLARED)

| Ch | Range | System | Rung(s) | Title | Basis (the COMPENDIUM_LADDER role) |
|---|---|---|---|---|---|
| 1 | A00-B99 | infectious | 6 | Certain infectious and parasitic diseases | the immune response (rung 6: electron orbital, gamma brain wave, immune response) |
| 2 | C00-D49 | neoplasms | 3, 6 | Neoplasms | the DNA helix (rung 3) + the immune response (rung 6) |
| 3 | D50-D89 | blood_immune | 6, 1 | Diseases of the blood and blood-forming organs and cert | the immune response (rung 6) + the molecular vibration / cell membrane (rung 1) |
| 4 | E00-E89 | metabolic | 1 | Endocrine, nutritional and metabolic diseases | the molecular vibration, cell membrane, tissue repair (rung 1) |
| 5 | F01-F99 | mental_neural | 4, 7 | Mental, Behavioral and Neurodevelopmental disorders | the neural axon (rung 4) + the consciousness (rung 7) |
| 6 | G00-G99 | neurological | 4 | Diseases of the nervous system | the phonon modes, neural axon, nerve regeneration (rung 4) |
| 7 | H00-H59 | ocular | 7 | Diseases of the eye and adnexa | the photon energy, consciousness (rung 7) |
| 8 | H60-H95 | aural | 1, 4 | Diseases of the ear and mastoid process | the molecular vibration / cell membrane (rung 1) + the neural axon (rung 4) |
| 9 | I00-I99 | circulatory | 5 | Diseases of the circulatory system | the reaction rate, synapse, heart rhythm (rung 5) |
| 10 | J00-J99 | respiratory | 5, 6 | Diseases of the respiratory system | the heart rhythm (rung 5) + the immune response (rung 6) |
| 11 | K00-K95 | digestive | 1, 2 | Diseases of the digestive system | the molecular vibration / cell membrane (rung 1) + the protein folding / drug binding (rung 2) |
| 12 | L00-L99 | skin | 1 | Diseases of the skin and subcutaneous tissue | the tissue repair (rung 1) |
| 13 | M00-M99 | musculoskeletal | 3 | Diseases of the musculoskeletal system and connective t | the crystal lattice, DNA helix, bone healing (rung 3) |
| 14 | N00-N99 | genitourinary | 1, 3 | Diseases of the genitourinary system | the molecular vibration / cell membrane (rung 1) + the DNA helix (rung 3) |
| 15 | O00-O9A | pregnancy | 3, 0 | Pregnancy, childbirth and the puerperium | the DNA helix (rung 3) + the water, carrier anchor (rung 0) |
| 16 | P00-P96 | perinatal | 4, 9 | Certain conditions originating in the perinatal period | the neural axon (rung 4) + the birth/rebirth (rung 9: vacuum state, void return, death/rebirth) |
| 17 | Q00-QA1 | congenital | 3 | Congenital malformations, deformations, chromosomal abn | the DNA helix (rung 3) |
| 18 | R00-R99 | symptoms | 7, 4 | Symptoms, signs and abnormal clinical and laboratory fi | the consciousness (rung 7) + the neural axon (rung 4) |
| 19 | S00-T88 | injury | 7, 1 | Injury, poisoning and certain other consequences of ext | the wound healing (rung 7) + the tissue repair (rung 1) |
| 20 | V00-Y99 | external_causes | 1, 7 | External causes of morbidity | the tissue repair (rung 1) + the photon energy (rung 7) |
| 21 | Z00-Z99 | factors | 7, 8 | Factors influencing health status and contact with heal | the consciousness (rung 7) + the self-recognition (rung 8: nuclear transition, self-recognition, anti-aging) |
| 22 | U00-U85 | special_purposes | 6, 8 | Codes for special purposes | the immune response (rung 6) + the nuclear transition (rung 8) |

**NOTE (the honesty).**  The ICD-10-CM's musculoskeletal chapter is **13** (M00-M99); the chapter **14** is the **genitourinary** (N00-N99).  The register carries the CMS's own numbering — the campaign's spec's 'Ch.14 -> the musculoskeletal' is the ICD-10-CM's Ch.13, declared here rather than silently renumbered.

### 1.2 The per-chapter code counts

| Ch | Range | System | Codes | Rung(s) | Title |
|---|---|---|---|---|---|
| 1 | A00-B99 | infectious | 1068 | 6 | Certain infectious and parasitic diseases |
| 2 | C00-D49 | neoplasms | 1730 | 3, 6 | Neoplasms |
| 3 | D50-D89 | blood_immune | 324 | 6, 1 | Diseases of the blood and blood-forming organs and |
| 4 | E00-E89 | metabolic | 973 | 1 | Endocrine, nutritional and metabolic diseases |
| 5 | F01-F99 | mental_neural | 872 | 4, 7 | Mental, Behavioral and Neurodevelopmental disorder |
| 6 | G00-G99 | neurological | 700 | 4 | Diseases of the nervous system |
| 7 | H00-H59 | ocular | 2677 | 7 | Diseases of the eye and adnexa |
| 8 | H60-H95 | aural | 653 | 1, 4 | Diseases of the ear and mastoid process |
| 9 | I00-I99 | circulatory | 1433 | 5 | Diseases of the circulatory system |
| 10 | J00-J99 | respiratory | 366 | 5, 6 | Diseases of the respiratory system |
| 11 | K00-K95 | digestive | 863 | 1, 2 | Diseases of the digestive system |
| 12 | L00-L99 | skin | 1001 | 1 | Diseases of the skin and subcutaneous tissue |
| 13 | M00-M99 | musculoskeletal | 6687 | 3 | Diseases of the musculoskeletal system and connect |
| 14 | N00-N99 | genitourinary | 838 | 1, 3 | Diseases of the genitourinary system |
| 15 | O00-O9A | pregnancy | 2481 | 3, 0 | Pregnancy, childbirth and the puerperium |
| 16 | P00-P96 | perinatal | 463 | 4, 9 | Certain conditions originating in the perinatal pe |
| 17 | Q00-QA1 | congenital | 900 | 3 | Congenital malformations, deformations, chromosoma |
| 18 | R00-R99 | symptoms | 774 | 7, 4 | Symptoms, signs and abnormal clinical and laborato |
| 19 | S00-T88 | injury | 41187 | 7, 1 | Injury, poisoning and certain other consequences o |
| 20 | V00-Y99 | external_causes | 7461 | 1, 7 | External causes of morbidity |
| 21 | Z00-Z99 | factors | 1425 | 7, 8 | Factors influencing health status and contact with |
| 22 | U00-U85 | special_purposes | 3 | 6, 8 | Codes for special purposes |

### 1.3 The per-rung code counts

| Rung | Codes | COMPENDIUM_LADDER role |
|---|---|---|
| 0 | 0 | Water, carrier anchor, healing base |
| 1 | 11789 | Molecular vibration, cell membrane, tissue repair |
| 2 | 0 | Bond stretching, protein folding, drug binding |
| 3 | 11798 | Crystal lattice, DNA helix, bone healing |
| 4 | 2035 | Phonon modes, neural axon, nerve regeneration |
| 5 | 1799 | Reaction rate, synapse, heart rhythm |
| 6 | 1395 | Electron orbital, gamma brain wave, immune response |
| 7 | 46063 | Photon energy, consciousness, wound healing |
| 8 | 0 | Nuclear transition, self-recognition, anti-aging |
| 9 | 0 | Vacuum state, void return, death/rebirth |

The declared basis: the chapter -> the physiological system -> the rung map is DECLARED (the system's dominant process -> the COMPENDIUM_LADDER's rung role; gene_tables.py::COMPENDIUM_LADDER, 19_COMPLETE_COMPENDIUM.md:68-79); the chapter ranges are the CMS tabular's, VALIDATED against the CMS tabular XML's own chapter assignment (47,025/47,025 names agree)

## 2. THE DIAGNOSIS <-> GENOME LINKS (the genes + the variants)

The sourced genome's gene<->rung rows: **37 genes** across the register's 7 PRIMARY rows.

| Gene | Register row | Target (Hz) | Rung | Rung role | Pathway |
|---|---|---|---|---|---|
| ACAN | 415_Hz_HME_diffn | 415.0 | -1 | the self-similar octave (Law 184; rung -1 out | Chondrocyte differentiation |
| ADAMTS4 | 360_Hz_RA_joint | 360.0 | -1 | the self-similar octave (Law 184; rung -1 out | Matrix degradation (joint destruction) |
| ADAMTS5 | 360_Hz_RA_joint | 360.0 | -1 | the self-similar octave (Law 184; rung -1 out | Matrix degradation (joint destruction) |
| ALPL | 201_Hz_RA_bone | 201.0 | -2 | the self-similar octave (Law 184; rung -2 out | Bone formation / density |
| ATM | 528_Hz_HME_dna | 528.0 | 0 | Water, carrier anchor, healing base | DNA repair |
| BGLAP | 201_Hz_RA_bone | 201.0 | -2 | the self-similar octave (Law 184; rung -2 out | Bone formation / density |
| BRCA1 | 528_Hz_HME_dna | 528.0 | 0 | Water, carrier anchor, healing base | DNA repair |
| COL11A1 | 415_Hz_HME_diffn | 415.0 | -1 | the self-similar octave (Law 184; rung -1 out | Chondrocyte differentiation |
| COL1A1 | 528_Hz_RA_tissue | 528.0 | 0 | Water, carrier anchor, healing base | Tissue repair / angiogenesis |
| COL1A1 | 201_Hz_RA_bone | 201.0 | -2 | the self-similar octave (Law 184; rung -2 out | Bone formation / density |
| COL1A2 | 528_Hz_RA_tissue | 528.0 | 0 | Water, carrier anchor, healing base | Tissue repair / angiogenesis |
| COL2A1 | 415_Hz_HME_diffn | 415.0 | -1 | the self-similar octave (Law 184; rung -1 out | Chondrocyte differentiation |
| COL9A1 | 415_Hz_HME_diffn | 415.0 | -1 | the self-similar octave (Law 184; rung -1 out | Chondrocyte differentiation |
| CTLA4 | 174_Hz_RA_immune | 174.0 | -2 | the self-similar octave (Law 184; rung -2 out | Immune regulation / tolerance |
| ERCC1 | 528_Hz_HME_dna | 528.0 | 0 | Water, carrier anchor, healing base | DNA repair |
| FGF2 | 528_Hz_RA_tissue | 528.0 | 0 | Water, carrier anchor, healing base | Tissue repair / angiogenesis |
| FOS | 66_Hz_RA_inflammation | 66.0 | -4 | the self-similar octave (Law 184; rung -4 out | Inflammatory cytokine signaling |
| FOXP3 | 174_Hz_RA_immune | 174.0 | -2 | the self-similar octave (Law 184; rung -2 out | Immune regulation / tolerance |
| IFNG | 66_Hz_RA_inflammation | 66.0 | -4 | the self-similar octave (Law 184; rung -4 out | Inflammatory cytokine signaling |
| IL10 | 174_Hz_RA_immune | 174.0 | -2 | the self-similar octave (Law 184; rung -2 out | Immune regulation / tolerance |
| IL1B | 66_Hz_RA_inflammation | 66.0 | -4 | the self-similar octave (Law 184; rung -4 out | Inflammatory cytokine signaling |
| IL6 | 66_Hz_RA_inflammation | 66.0 | -4 | the self-similar octave (Law 184; rung -4 out | Inflammatory cytokine signaling |
| JUN | 66_Hz_RA_inflammation | 66.0 | -4 | the self-similar octave (Law 184; rung -4 out | Inflammatory cytokine signaling |
| MMP1 | 360_Hz_RA_joint | 360.0 | -1 | the self-similar octave (Law 184; rung -1 out | Matrix degradation (joint destruction) |
| MMP13 | 360_Hz_RA_joint | 360.0 | -1 | the self-similar octave (Law 184; rung -1 out | Matrix degradation (joint destruction) |
| MMP3 | 360_Hz_RA_joint | 360.0 | -1 | the self-similar octave (Law 184; rung -1 out | Matrix degradation (joint destruction) |
| NFKB1 | 66_Hz_RA_inflammation | 66.0 | -4 | the self-similar octave (Law 184; rung -4 out | Inflammatory cytokine signaling |
| PDGFB | 528_Hz_RA_tissue | 528.0 | 0 | Water, carrier anchor, healing base | Tissue repair / angiogenesis |
| RAD51 | 528_Hz_HME_dna | 528.0 | 0 | Water, carrier anchor, healing base | DNA repair |
| RELA | 66_Hz_RA_inflammation | 66.0 | -4 | the self-similar octave (Law 184; rung -4 out | Inflammatory cytokine signaling |
| RUNX2 | 201_Hz_RA_bone | 201.0 | -2 | the self-similar octave (Law 184; rung -2 out | Bone formation / density |
| SOX9 | 415_Hz_HME_diffn | 415.0 | -1 | the self-similar octave (Law 184; rung -1 out | Chondrocyte differentiation |
| SPP1 | 201_Hz_RA_bone | 201.0 | -2 | the self-similar octave (Law 184; rung -2 out | Bone formation / density |
| TGFB1 | 174_Hz_RA_immune | 174.0 | -2 | the self-similar octave (Law 184; rung -2 out | Immune regulation / tolerance |
| TIGIT | 174_Hz_RA_immune | 174.0 | -2 | the self-similar octave (Law 184; rung -2 out | Immune regulation / tolerance |
| TNF | 66_Hz_RA_inflammation | 66.0 | -4 | the self-similar octave (Law 184; rung -4 out | Inflammatory cytokine signaling |
| VEGFA | 528_Hz_RA_tissue | 528.0 | 0 | Water, carrier anchor, healing base | Tissue repair / angiogenesis |
| XRCC5 | 528_Hz_HME_dna | 528.0 | 0 | Water, carrier anchor, healing base | DNA repair |

### 2.1 The ClinVar link (the DECLARED sample)

| Metric | Value |
|---|---|
| ClinVar sample scanned | 1,000,000 |
| Gene-linked variants | 6,184 |
| Pathogenic / Likely_pathogenic | 697 |
| Benign | 414 |
| Mean pathogenicity | 0.418224 |
| Mean coupled coherence | 0.930519 |
| ICD-10-CM named variants | 2253 |
| ICD-10-CM matched variants (full coverage) | 211 |
| ICD-10-CM coverage (full) | 9.37% |
| ICD-10-CM partial-coverage variants (>= 50%, not full) | 1321 |
| ICD-10-CM partial coverage | 58.63% |

The CLNSIG distribution (the gene-linked variants):

| CLNSIG | Variants |
|---|---|
|  | 106 |
| Benign | 414 |
| Benign/Likely_benign | 98 |
| Benign|Affects|association|other | 1 |
| Conflicting_classifications_of_pathogenicity | 555 |
| Likely_benign | 1890 |
| Likely_pathogenic | 403 |
| Pathogenic | 294 |
| Pathogenic/Likely_pathogenic | 200 |
| Uncertain_risk_allele | 1 |
| Uncertain_significance | 2216 |
| association | 3 |
| not_provided | 2 |
| risk_factor | 1 |

The per-gene linked-variant counts:

| Gene | Variants |
|---|---|
| ADAMTS4 | 150 |
| ALPL | 1671 |
| BGLAP | 22 |
| COL11A1 | 3664 |
| CTLA4 | 315 |
| IL10 | 148 |
| IL1B | 42 |
| JUN | 24 |
| TIGIT | 48 |
| XRCC5 | 100 |

### 2.2 The link's preview (the first 20 gene-linked variants)

| Variant | Gene(s) | CLNSIG | Pathogenicity | Coherence | Rung(s) | ICD-10-CM |
|---|---|---|---|---|---|---|
| 1:21509425:C:A | ALPL | Likely_benign | 0.20 | 0.952338 | [-2] | unmapped |
| 1:21509427:C:T | ALPL | Uncertain_significance | 0.50 | 0.916591 | [-2] | unmapped |
| 1:21509428:G:A | ALPL | Uncertain_significance | 0.50 | 0.916591 | [-2] | unmapped |
| 1:21509446:C:T | ALPL | Uncertain_significance | 0.50 | 0.916591 | [-2] | unmapped |
| 1:21553964:T:A | ALPL |  | 0.50 | 0.916591 | [-2] | no_disease_name |
| 1:21553973:T:C | ALPL | Likely_benign | 0.20 | 0.952338 | [-2] | unmapped |
| 1:21553989:C:T | ALPL | Uncertain_significance | 0.50 | 0.916591 | [-2] | unmapped |
| 1:21554001:G:A | ALPL | Uncertain_significance | 0.50 | 0.916591 | [-2] | unmapped |
| 1:21554031:C:T | ALPL | Uncertain_significance | 0.50 | 0.916591 | [-2] | unmapped |
| 1:21554076:T:C | ALPL | Uncertain_significance | 0.50 | 0.916591 | [-2] | no_disease_name |
| 1:21554077:GCACCATGATTT:G | ALPL | Likely_pathogenic | 0.80 | 0.897342 | [-2] | unmapped |
| 1:21554079:A:C | ALPL | Uncertain_significance | 0.50 | 0.916591 | [-2] | no_disease_name |
| 1:21554082:A:G | ALPL | Pathogenic/Likely_pathogenic | 0.50 | 0.916591 | [-2] | unmapped |
| 1:21554083:T:C | ALPL | Pathogenic/Likely_pathogenic | 0.50 | 0.916591 | [-2] | unmapped |
| 1:21554084:G:A | ALPL | Pathogenic | 1.00 | 0.888788 | [-2] | unmapped |
| 1:21554084:G:C | ALPL | Pathogenic | 1.00 | 0.888788 | [-2] | no_disease_name |
| 1:21554086:T:C | ALPL | Uncertain_significance | 0.50 | 0.916591 | [-2] | unmapped |
| 1:21554090:A:T | ALPL | Likely_benign | 0.20 | 0.952338 | [-2] | no_disease_name |
| 1:21554098:T:A | ALPL | Pathogenic | 1.00 | 0.888788 | [-2] | unmapped |
| 1:21554098:T:C | ALPL | Conflicting_classifications_of_pathogenicity | 0.50 | 0.916591 | [-2] | unmapped |

## 3. THE DIAGNOSIS READOUTS (the coherences + the heal deltas)

The calibration: **present**.  The ClinVar channel scans **200,000** variants and keeps **5,359** gene-linked (the register's genes).

| Code | System | Rung | Rung coherence | ClinVar coherence | Diagnosis coherence | Heal delta | Baseline |
|---|---|---|---|---|---|---|---|
| A00.0 | ch1 infectious | 6 | 0.771375 | 0.931304 | 0.851339 | +0.098661 | 0.912104 |
| C00.0 | ch2 neoplasms | 3 | 0.794432 | 0.931304 | 0.862868 | +0.087132 | 0.794432 |
| D50.0 | ch3 blood_immune | 6 | 0.771375 | 0.931304 | 0.851339 | +0.098661 | 0.771375 |
| E00.0 | ch4 metabolic | 1 | 0.905160 | 0.931304 | 0.918232 | +0.031768 | 0.905160 |
| F01.50 | ch5 mental_neural | 4 | 0.758127 | 0.931304 | 0.844715 | +0.105285 | 0.758127 |
| G00.0 | ch6 neurological | 4 | 0.758127 | 0.931304 | 0.844715 | +0.105285 | 0.758127 |
| H00.011 | ch7 ocular | 7 | 0.817239 | 0.931304 | 0.874271 | +0.075729 | 0.817239 |
| H60.00 | ch8 aural | 1 | 0.905160 | 0.931304 | 0.918232 | +0.031768 | 0.905160 |
| I00 | ch9 circulatory | 5 | 0.749654 | 0.931304 | 0.840479 | +0.109521 | 0.899051 |
| J00 | ch10 respiratory | 5 | 0.749654 | 0.931304 | 0.840479 | +0.109521 | 0.749654 |
| K00.0 | ch11 digestive | 1 | 0.905160 | 0.931304 | 0.918232 | +0.031768 | 0.905160 |
| L00 | ch12 skin | 1 | 0.905160 | 0.931304 | 0.918232 | +0.031768 | 0.905160 |
| M00.00 | ch13 musculoskeletal | 3 | 0.794432 | 0.931304 | 0.862868 | +0.087132 | 0.906002 |
| N00.0 | ch14 genitourinary | 1 | 0.905160 | 0.931304 | 0.918232 | +0.031768 | 0.905160 |
| O00.00 | ch15 pregnancy | 3 | 0.794432 | 0.931304 | 0.862868 | +0.087132 | 0.794432 |
| P00.0 | ch16 perinatal | 4 | 0.758127 | 0.931304 | 0.844715 | +0.105285 | 0.758127 |
| Q00.0 | ch17 congenital | 3 | 0.794432 | 0.931304 | 0.862868 | +0.087132 | 0.794432 |
| R00.0 | ch18 symptoms | 7 | 0.817239 | 0.931304 | 0.874271 | +0.075729 | 0.817239 |
| S00.00XA | ch19 injury | 7 | 0.817239 | 0.931304 | 0.874271 | +0.075729 | 0.906002 |
| V00.01XA | ch20 external_causes | 1 | 0.905160 | 0.931304 | 0.918232 | +0.031768 | 0.905160 |
| Z00.00 | ch21 factors | 7 | 0.817239 | 0.931304 | 0.874271 | +0.075729 | 0.908176 |
| U07.0 | ch22 special_purposes | 6 | 0.771375 | 0.931304 | 0.851339 | +0.098661 | 0.771375 |

The heal delta is the field's coherence-restoration program's delta (`C_restored - C_dx`, Law 195/206); the baseline is the dataset cohort's baseline where the chapter maps to a cohort, the declared rung coherence otherwise.

## 4. THE HONEST VERDICT — THE COVERAGE + THE GAPS

**The coverage.**  The register covers **74,879 ICD-10-CM codes** — every FY 2027 diagnosis in the CMS's free file — across 22 chapters and 22 physiological systems, every one mapped to the field's rungs.  The sourced genome's link covers **37 genes** (the register's 7 PRIMARY rows), every one linked to its register row + rung; the ClinVar link's ICD-10-CM name matcher covers **9.37%** of the named disease variants at the FULL-coverage rule (58.63% partial at the 50%-coverage rule, not full) in the 1,000,000-variant sample — the ICD-10-CM does not carry the rare disease names.

**The gaps (spoken, never hidden).**

- The ICD-10-CM is a **classification** (a billing nomenclature); the chapter -> system -> rung correspondence is DECLARED and its standing is the sealed register (the system's dominant process -> the COMPENDIUM_LADDER's rung role).
- The chapter -> rung map's **primary rung** is the system's dominant process; the secondary rungs are carried but not every chapter's full multi-system coupling is resolved (e.g. the injury chapter's bone vs soft-tissue split).
- The ClinVar link's ICD-10-CM name matcher is a **DECLARED token matcher** (the exact-token overlap with the FULL-coverage rule), a DECLARED name correspondence whose standing is the sealed register; the ICD-10-CM does not carry every ClinVar disease name (e.g. `Hypophosphatasia`, `Retinitis_pigmentosa` are unmapped) — an unmatched name is reported as `unmapped`, never an invented code.
- The sourced genome is the register's **7 PRIMARY rows (37 genes)**; the FULL genome's link is the PREDICTED self-similar extension (Law 184) — the corpus does not carry the full gene<->rung mapping.
- The ClinVar channel is a DECLARED sample (200,000 variants); the full 4,620,536-variant link is the predicted extension.
- The coherence numbers are the field's DECLARED stand-ins (the LiveEarModel / the coupling's saturating map); the heal is the field's restoration; **the standing of this claim is the bed's own sealed record: the receipt chain, the dose ledger, and the measured before/after delta**.

**The line.**  The register is COMPLETE (every FY 2027 ICD-10-CM code, chapter, description, rung).  The genome link is COMPLETE for the SOURCED genome (the 7 PRIMARY rows) and DECLARED for the full ClinVar register.  The readouts are the field's DECLARED coherence readings — the heal delta is the field's restoration toward C_target = 0.95; the claim's standing is the sealed record itself.  The floor is never zero (Law 171).  The verdict is [SIMULATED].

---

## 5. THE DECLARATIONS

**The register:** the register is the CMS ICD-10-CM Code Descriptions in Tabular Order, FY 2027 (the free file; effective 2026-10-01); the version is FY 2027 (effective 2026-10-01); the file is bundled verbatim (C:\Users\delta\brain\v6\research\32_PHI_PHYSICS\med-bed\17_PHI_BED_CAMPAIGN\phibed\diagnoses\data\icd10cm_codes_2027.txt); every code -> its chapter + description; the chapter -> the physiological system -> the rung map is DECLARED (the system's dominant process -> the COMPENDIUM_LADDER's rung role); the chapter ranges are the CMS tabular's, VALIDATED against the CMS tabular XML's chapter assignment (47,025/47,025 names agree); the ICD-10-CM is a classification (a billing nomenclature); the chapter -> rung correspondence is DECLARED and its standing is the sealed register; the floor is never zero (Law 171)

**The links:** the gene<->rung rows are the SOURCED genome — the register's 7 PRIMARY rows (drawn from the 13 FREQUENCY_SIGNATURES + the 5 MASTER_KEY_CLASSES + the 528-shift pairs, gene_tables.py); the FULL human genome's link is the PREDICTED self-similar extension (Law 184; the octaves) — the corpus does not carry the full mapping; the ClinVar CLNSIG is scored by the DECLARED ordinal map (features.py::CLNSIG_SCORES) and coupled by the DECLARED saturating map (coupling.py's clinvar lane, rung 6 — the immune response): C = C_crit + (1 - C_crit)*g(pathogenicity), g = phi^-1 + (1-phi^-1)*u, u = K/(K+pathogenicity) — the coherence FALLS with the pathogenicity (the pathogenic -> the decoherence; the benign -> the coupling's ceiling); the ClinVar disease name -> the ICD-10-CM code is a DECLARED token matcher over the register's descriptions (the classical degenerate reading of Law 190 — recognition = coherence matching; the EXACT-token overlap with the FULL-coverage rule — a candidate must carry every name token; Law 190's squared projection ``<<input|stored>>^2`` ranks the candidates — the classical (kappa->0) limit of the phi-recognition); the CLNDN is a multi-value field (the ``|`` / ``,`` delimited values) and each non-sentinel part is matched (the sentinels not_provided / not_specified / the blank are the absent names) — a DECLARED name correspondence whose standing is the sealed register; an unmatched name is reported as unmapped (absent is spoken, Law 171); the floor is never zero (Law 171); the coherence is the field's DECLARED coupling [SIMULATED]

**The report:** the numbers are computed by `python -m phibed.diagnoses.report` — the register's stats + the ClinVar link + the readouts, never hand-written. The verdicts ride the ONE-SCAN binding law — the effective coherence is deficit + channel-over-ground × fold-weight: C_eff = C_deficit + (C_channel − φ⁻¹)·w(fold) — computed through `phibed.regen.coherence.effective_coherence` (the sealed one-scan law + its dataset proof: the heart's deficit walked to C_target = 0.95 as the fold spends work, equality_proven=True) — the verdicts: NEEDS FOLD (the fold's spent work w < 1; the deficit is structural — run the cassette), CHANNEL LOW (the channel below the prepared band C_target − 5e-3 — prepare the field first), RECONSTRUCTED (the fold complete at the prepared channel — the owner's equality at 95 %); an absent channel is SPOKEN (a fresh session starts at the phi-ground φ⁻¹, the floor never zero, Law 171), a fold-less structure speaks w = 0.0 — never a silent zero.
