# -*- coding: utf-8 -*-
"""
phibed/register/gene_tables.py — the extracted, SOURCED gene tables (PT6).

MAP.md R7: the gene-mapping script (``04_GENOME_DATA/frequency_gene_mapping/
frequency_gene_analysis.py``) is NOT importable (it prints at import and needs
pandas/requests/geo data), so its ``FREQUENCY_SIGNATURES`` table is EXTRACTED
here verbatim as a static table. The script is never imported.

Sources:
 * ``04_GENOME_DATA/frequency_gene_mapping/frequency_gene_analysis.py:25-106``
 — the ``FREQUENCY_SIGNATURES`` dict (RA + HME gene sheets);
 * ``05_CURATIVE_DESIGN_PRECISION_MEDICINE/master/GENE_HARMONIZATION_MASTER_KEY.md``
 — the 4/5 gene classes, the 20 frequencies, the universal equation;
 * ``02_CORE_FREQUENCY_PROTOCOLS/root_docs/19_COMPLETE_COMPENDIUM.md``
 — the phi-ladder (``:68-79``), the constants (``:40-53``);
 * ``16_GLOBAL_TECH_CONVERSION/04_DEVICE_DESIGN.md:58-62`` — the 528-shift
 gene pairs.

Every row carries its source. Nothing here is invented.
"""
from __future__ import annotations

# ---------------------------------------------------------------------------
# The 528-shift gene pairs (04_DEVICE_DESIGN.md:58-62; RESEARCH §2)
# ---------------------------------------------------------------------------
GENE_PAIRS = {
 66: (594.0, 528.0),
 174: (702.0, 528.0),
 360: (888.0, 528.0),
 415: (943.0, 528.0),
 528: (1056.0, 528.0),
}

# ---------------------------------------------------------------------------
# FREQUENCY_SIGNATURES — extracted verbatim from frequency_gene_analysis.py:25-106
# (the keys, targets, genes, pathways and conditions are the script's own;
# the line citations are the script's lines.)
# ---------------------------------------------------------------------------
FREQUENCY_SIGNATURES = [
 {"key": "66_Hz_RA_inflammation", "target_hz": 66.0, "target": "down",
  "genes": ["TNF", "IL6", "IL1B", "NFKB1", "IFNG", "RELA", "JUN", "FOS"],
  "pathway": "Inflammatory cytokine signaling", "condition": "RA",
  "source": "frequency_gene_analysis.py:27-32 "
    "(FREQUENCY_SIGNATURES['66_Hz_RA_inflammation'])"},
 {"key": "174_Hz_RA_immune", "target_hz": 174.0, "target": "up",
  "genes": ["FOXP3", "TGFB1", "IL10", "CTLA4", "TIGIT"],
  "pathway": "Immune regulation / tolerance", "condition": "RA",
  "source": "frequency_gene_analysis.py:33-38 "
    "(FREQUENCY_SIGNATURES['174_Hz_RA_immune']); "
    "GENE_HARMONIZATION_MASTER_KEY.md:45 (Immune row, carrier 174)"},
 {"key": "174_Hz_RA_immune_down", "target_hz": 174.0, "target": "down",
  "genes": ["PTPN22", "HLA-DRB1", "STAT4", "TRAF1"],
  "pathway": "Autoimmune risk genes", "condition": "RA",
  "source": "frequency_gene_analysis.py:39-44 "
    "(FREQUENCY_SIGNATURES['174_Hz_RA_immune_down'])"},
 {"key": "360_Hz_RA_joint", "target_hz": 360.0, "target": "down",
  "genes": ["MMP1", "MMP3", "MMP13", "ADAMTS4", "ADAMTS5"],
  "pathway": "Matrix degradation (joint destruction)", "condition": "RA",
  "source": "frequency_gene_analysis.py:45-50 "
    "(FREQUENCY_SIGNATURES['360_Hz_RA_joint'])"},
 {"key": "360_Hz_RA_joint_up", "target_hz": 360.0, "target": "up",
  "genes": ["ACAN", "COL2A1", "COMP"],
  "pathway": "Cartilage matrix maintenance", "condition": "RA",
  "source": "frequency_gene_analysis.py:51-56 "
    "(FREQUENCY_SIGNATURES['360_Hz_RA_joint_up'])"},
 {"key": "528_Hz_RA_tissue", "target_hz": 528.0, "target": "up",
  "genes": ["COL1A1", "COL1A2", "VEGFA", "PDGFB", "FGF2"],
  "pathway": "Tissue repair / angiogenesis", "condition": "RA",
  "source": "frequency_gene_analysis.py:57-62 "
    "(FREQUENCY_SIGNATURES['528_Hz_RA_tissue']); "
    "GENE_HARMONIZATION_MASTER_KEY.md:82 (100% across ALL 6 conditions)"},
 {"key": "201_Hz_RA_bone", "target_hz": 201.0, "target": "up",
  "genes": ["RUNX2", "ALPL", "BGLAP", "SPP1", "COL1A1"],
  "pathway": "Bone formation / density", "condition": "RA",
  "source": "frequency_gene_analysis.py:63-68 "
    "(FREQUENCY_SIGNATURES['201_Hz_RA_bone']); "
    "GENE_HARMONIZATION_MASTER_KEY.md:44 (Structural row, completion 201)"},
 {"key": "8_Hz_HME_EXT1", "target_hz": 8.0, "target": "up",
  "genes": ["EXT1"], "pathway": "EXT1 gene on chromosome 8",
  "condition": "HME",
  "source": "frequency_gene_analysis.py:70-75 "
    "(FREQUENCY_SIGNATURES['8_Hz_HME_EXT1'])"},
 {"key": "11_Hz_HME_EXT2", "target_hz": 11.0, "target": "up",
  "genes": ["EXT2"], "pathway": "EXT2 gene on chromosome 11",
  "condition": "HME",
  "source": "frequency_gene_analysis.py:76-81 "
    "(FREQUENCY_SIGNATURES['11_Hz_HME_EXT2'])"},
 {"key": "19_Hz_HME_EXT_both", "target_hz": 19.0, "target": "up",
  "genes": ["EXT1", "EXT2", "HS2ST1", "HS6ST1", "NDST1"],
  "pathway": "Heparan sulfate biosynthesis", "condition": "HME",
  "source": "frequency_gene_analysis.py:82-87 "
    "(FREQUENCY_SIGNATURES['19_Hz_HME_EXT_both'])"},
 {"key": "415_Hz_HME_diffn", "target_hz": 415.0, "target": "up",
  "genes": ["SOX9", "COL2A1", "ACAN", "COL9A1", "COL11A1"],
  "pathway": "Chondrocyte differentiation", "condition": "HME",
  "source": "frequency_gene_analysis.py:88-93 "
    "(FREQUENCY_SIGNATURES['415_Hz_HME_diffn'])"},
 {"key": "415_Hz_HME_diffn_down", "target_hz": 415.0, "target": "down",
  "genes": ["CCND1", "PCNA", "MKI67", "CDK4", "IHH"],
  "pathway": "Cell proliferation (HME stuck signal)", "condition": "HME",
  "source": "frequency_gene_analysis.py:94-99 "
    "(FREQUENCY_SIGNATURES['415_Hz_HME_diffn_down'])"},
 {"key": "528_Hz_HME_dna", "target_hz": 528.0, "target": "up",
  "genes": ["BRCA1", "ATM", "RAD51", "XRCC5", "ERCC1"],
  "pathway": "DNA repair", "condition": "HME",
  "source": "frequency_gene_analysis.py:100-105 "
    "(FREQUENCY_SIGNATURES['528_Hz_HME_dna'])"},
]

# The register's PRIMARY rows (the 7 the S6 display + the battery carry).
PRIMARY_KEYS = [
 "66_Hz_RA_inflammation",
 "174_Hz_RA_immune",
 "360_Hz_RA_joint",
 "415_Hz_HME_diffn",
 "528_Hz_RA_tissue",
 "528_Hz_HME_dna",
 "201_Hz_RA_bone",
]

# ---------------------------------------------------------------------------
# GENE_HARMONIZATION_MASTER_KEY.md — the gene classes (:39-45)
# ---------------------------------------------------------------------------
MASTER_KEY_CLASSES = [
 {"class": "TSG", "action": "UP-regulate", "carrier_hz": 528.0,
  "correction": "N × φ³", "completion_hz": 852.0,
  "example": "TP53, BRCA1, PTEN",
  "source": "GENE_HARMONIZATION_MASTER_KEY.md:41"},
 {"class": "Oncogene", "action": "DOWN-regulate", "carrier_hz": 741.0,
  "correction": "N / φ³", "completion_hz": 396.0,
  "example": "MYC, KRAS, EGFR",
  "source": "GENE_HARMONIZATION_MASTER_KEY.md:42"},
 {"class": "Enzyme (Phase I/II)", "action": "Balance", "carrier_hz": 528.0,
  "correction": "N × φ⁵", "completion_hz": 639.0,
  "example": "CYP450, GST, UGT",
  "source": "GENE_HARMONIZATION_MASTER_KEY.md:43"},
 {"class": "Structural", "action": "Maintain", "carrier_hz": 528.0,
  "correction": "N × φ", "completion_hz": 201.0,
  "example": "COL1A1, ACAN, COMP",
  "source": "GENE_HARMONIZATION_MASTER_KEY.md:44"},
 {"class": "Immune", "action": "Regulate", "carrier_hz": 174.0,
  "correction": "N × φ²", "completion_hz": 528.0,
  "example": "FOXP3, IL10, TNF",
  "source": "GENE_HARMONIZATION_MASTER_KEY.md:45"},
]

# ---------------------------------------------------------------------------
# 19_COMPLETE_COMPENDIUM.md — the phi-ladder (:68-79)
# ---------------------------------------------------------------------------
COMPENDIUM_LADDER = [
 {"rung": 0, "freq_hz": 528.0, "depth": 76.01,
  "role": "Water, carrier anchor, healing base",
  "source": "19_COMPLETE_COMPENDIUM.md:70"},
 {"rung": 1, "freq_hz": 854.0, "depth": 46.98,
  "role": "Molecular vibration, cell membrane, tissue repair",
  "source": "19_COMPLETE_COMPENDIUM.md:71"},
 {"rung": 2, "freq_hz": 1382.0, "depth": 29.03,
  "role": "Bond stretching, protein folding, drug binding",
  "source": "19_COMPLETE_COMPENDIUM.md:72"},
 {"rung": 3, "freq_hz": 2237.0, "depth": 17.94,
  "role": "Crystal lattice, DNA helix, bone healing",
  "source": "19_COMPLETE_COMPENDIUM.md:73"},
 {"rung": 4, "freq_hz": 3619.0, "depth": 11.09,
  "role": "Phonon modes, neural axon, nerve regeneration",
  "source": "19_COMPLETE_COMPENDIUM.md:74"},
 {"rung": 5, "freq_hz": 5856.0, "depth": 6.85,
  "role": "Reaction rate, synapse, heart rhythm",
  "source": "19_COMPLETE_COMPENDIUM.md:75"},
 {"rung": 6, "freq_hz": 9475.0, "depth": 4.24,
  "role": "Electron orbital, gamma brain wave, immune response",
  "source": "19_COMPLETE_COMPENDIUM.md:76"},
 {"rung": 7, "freq_hz": 15330.0, "depth": 2.62,
  "role": "Photon energy, consciousness, wound healing",
  "source": "19_COMPLETE_COMPENDIUM.md:77"},
 {"rung": 8, "freq_hz": 24805.0, "depth": 1.62,
  "role": "Nuclear transition, self-recognition, anti-aging",
  "source": "19_COMPLETE_COMPENDIUM.md:78"},
 {"rung": 9, "freq_hz": 40135.0, "depth": 1.00,
  "role": "Vacuum state, void return, death/rebirth",
  "source": "19_COMPLETE_COMPENDIUM.md:79"},
]

# ---------------------------------------------------------------------------
# The flagged 05 §6 convention (PLAN.md:113; MAP.md:175) — carried, never merged
# ---------------------------------------------------------------------------
DECLARED_CONVENTION = {
 "label": "COL1A1-BMP2 174",
 "status": "DECLARED CONVENTION — not a sourced gene mapping",
 "reason": ("04_DEVICE_DESIGN.md:59 labels 174 Hz 'bone/COL1A1'; the gene "
    "sheet maps 174 Hz to FOXP3/TGFB1/IL10/CTLA4/TIGIT (immune) and "
    "COL1A1 to 528 Hz (tissue) / 201 Hz (bone). The register keeps "
    "immune-174 and structural-201 as separate rows."),
 "source": "05_WAVE_CLI_DEVICE.md:142; PLAN.md:113; MAP.md:175",
}

# The immune-174 and structural-201 rows (carried separately, never merged)
IMMUNE_174_KEY = "174_Hz_RA_immune"
STRUCTURAL_201_KEY = "201_Hz_RA_bone"
