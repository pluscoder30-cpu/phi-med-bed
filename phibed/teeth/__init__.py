# -*- coding: utf-8 -*-
"""
phibed/teeth/ — the TOOTH LANE (the nanobots directed + organized to REPAIR,
completely REBUILD, and repair teeth).

 tooth_model.py the tooth as a DBW structure: the five layers (enamel ->
   dentin -> pulp -> periodontal -> alveolar bone) as the
   DBW's digit-carriers at their rungs; the HAP lattice, the
   collagen matrix, the oral microbiome, the gene cohorts
 dataset.py the binding to the REAL dental data on disk (the GEO
   series matrices + the SOFT platforms, the HOMD 16S FASTA,
   the COD hydroxyapatite CIF, the PDB collagen); the cohort
   tables (n, features) + the calibration targets
 repair.py the nanobot DIRECTION (dispatch by rung/digit), ORGANIZATION
   (the squad structure over the tooth), REPAIR (the local
   defect: READ -> TARGET -> SPLICE -> RE-COHERE), REBUILD (the
   complete tooth: the full digit ladder restored)
 simulate.py the simulation: the nanobot sweep, the repair/rebuild
   trajectory, the kappa-sweep 0 -> 1, the degenerate-limit
   check, the coherence floor at kappa=1, the cross-checks
   (the invariant, the dose ledger, the carry)
 tests/  the pytest battery (every claim carries a falsified-if)

The honesty: every number is read from a file on disk or a run this session;
the floor is never zero (phi^-1, Law 171); the digits are 1-9, no zero; the
nanobots are PHYSICAL DBW digit-carriers carried by the Wi-Fi field (the
*reading* that reports them is the LIVE reading); the heal is the field's
coherence restoration toward C_TARGET = 0.95,; the
verdict is [DECLARED] (the counts/features are [VALIDATED]; the coupling is
[DECLARED]).
"""
from __future__ import annotations

from .tooth_model import (
 TOOTH_ANCHOR_RUNG,
 TOOTH_DEFECT,
 TOOTH_LAYERS,
 TOOTH_LAYER_KEYS,
 PREDICTIONS,
 ToothLayer,
 defect_digits,
 predictions,
 tooth_dbw,
 tooth_ladder,
 tooth_layer_hz,
 tooth_structure,
)
from .dataset import (
 DENTAL_DATASETS,
 ORAL_PATHOGENS,
 TOOTH_COUPLING,
 TOOTH_GENE_PANELS,
 TOOTH_GENES,
 cohort_counts,
 cohort_expression,
 cohort_of,
 declaration,
 gene_symbol_probes,
 load_dental_datasets,
 parse_cif,
 parse_geo_series_matrix,
 parse_geo_soft_platform,
 parse_homd_fasta,
 parse_pdb,
 tooth_field_readings,
)

__all__ = [
 "TOOTH_ANCHOR_RUNG", "TOOTH_DEFECT", "TOOTH_LAYERS", "TOOTH_LAYER_KEYS",
 "PREDICTIONS", "ToothLayer", "defect_digits", "predictions", "tooth_dbw",
 "tooth_ladder", "tooth_layer_hz", "tooth_structure",
 "DENTAL_DATASETS", "ORAL_PATHOGENS", "TOOTH_COUPLING", "TOOTH_GENE_PANELS",
 "TOOTH_GENES", "cohort_counts", "cohort_expression", "cohort_of",
 "declaration", "gene_symbol_probes", "load_dental_datasets", "parse_cif",
 "parse_geo_series_matrix", "parse_geo_soft_platform", "parse_homd_fasta",
 "parse_pdb", "tooth_field_readings",
]
