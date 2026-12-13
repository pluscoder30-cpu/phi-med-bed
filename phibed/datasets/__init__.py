# -*- coding: utf-8 -*-
"""
phibed/datasets/ — the PHI-BED DATASET LANE.

The acquired datasets (~943 MB) → the registry → the loaders → the med-bed's
readouts on every dataset → the dataset-driven phi-physics calibration → the
stats report.

 registry.py the eight datasets + the five categories + the licenses
 loaders.py  the WFDB / HDF5 / Unisens / FASTA / VCF / JPG loaders
 features.py the REAL physiological feature extractors (the HRV / the
     GC / the density / the CLNSIG pathogenicity)
 coupling.py the feature -> the rung coherence (the DECLARED saturating
     map, floored at phi^-1)
 healing.py  the field's coherence-restoration program (Law 195/206)
 testing.py  the med-bed's readouts on every dataset + the batteries
 calibrate.py the dataset-driven coherence baselines + the deviations
 report.py  the markdown stats report (the honest heal/help verdict)

The honesty: every number carries its source + verdict; the calibration is
[DECLARED]; the heal claim is the coherence delta toward the healthy
baseline. The floor is never zero (Law 171).
"""
from __future__ import annotations

from .registry import CATEGORIES, DATASETS, DATASET_ROOT, categories, \
 dataset_keys, get_dataset, validate_registry
from .loaders import (
 Dataset, LazySamples, Sample, LOADERS,
 load_brugada_huca, load_mitdb, load_sph_mini, load_cachet_cadb_mini,
 load_genome_fasta, load_clinvar_vcf, load_viral_genomes, load_fracatlas,
)
from .features import (
 CLNSIG_SCORES, ecg_features, extract_features, lane_for_dataset,
 parse_clnsig, sequence_features, variant_features, xray_features,
)
from .coupling import (
 COUPLING, COUPLED_FLOOR, CouplingSpec, coupled_coherence, couple,
 declaration as coupling_declaration, g_map, normalized_feature,
)
from .healing import (
 SESSION_CYCLES, chapter_cycles, declaration as healing_declaration,
 restore,
)

__all__ = [
 "CATEGORIES", "DATASETS", "DATASET_ROOT", "categories", "dataset_keys",
 "get_dataset", "validate_registry",
 "Dataset", "LazySamples", "Sample", "LOADERS",
 "load_brugada_huca", "load_mitdb", "load_sph_mini",
 "load_cachet_cadb_mini", "load_genome_fasta", "load_clinvar_vcf",
 "load_viral_genomes", "load_fracatlas",
 "CLNSIG_SCORES", "ecg_features", "extract_features", "lane_for_dataset",
 "parse_clnsig", "sequence_features", "variant_features", "xray_features",
 "COUPLING", "COUPLED_FLOOR", "CouplingSpec", "coupled_coherence",
 "couple", "coupling_declaration", "g_map", "normalized_feature",
 "SESSION_CYCLES", "chapter_cycles", "healing_declaration", "restore",
]
