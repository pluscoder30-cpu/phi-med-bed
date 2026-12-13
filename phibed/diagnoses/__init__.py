# -*- coding: utf-8 -*-
"""
phibed/diagnoses/ — the PHI-BED DIAGNOSES lane.

The diagnoses register: every ICD-10-CM diagnosis (the CMS's FY 2027 release,
74,879 codes) -> its chapter (the category) + its description, mapped to the
field's coherence equivalents (the physiological system -> the rung of the
COMPENDIUM_LADDER).

 icd10cm.py the register (the codes + the chapter map + the rung map)
 links.py  the diagnosis <-> genome link (the ClinVar gene + CLNSIG ->
     the register's gene<->rung rows + the coherence + the
     ICD-10-CM candidates)
 readout.py the diagnosis readout (the rung's coherence + the register's
     genes + the ClinVar CLNSIG distribution + the field's
     restoration -> the heal delta) + the calibration
 report.py the DIAGNOSES_REPORT.md (the stats + the links + the readouts
     + the honest verdict)

The honesty: the ICD-10-CM is a classification (a billing nomenclature), NOT
a physiology model; the chapter -> system -> rung map is the campaign's
DECLARED correspondence; the coherence numbers are the field's DECLARED
readings (the LiveEarModel / the coupling's saturating map). The floor is never zero (Law 171).
"""
from __future__ import annotations

from phibed.diagnoses.icd10cm import (
 CHAPTERS,
 CHAPTER_INDEX,
 CHAPTER_RANGES,
 ICD10CM_COUNT,
 ICD10CM_FILE,
 ICD10CM_SHA256,
 ICD10CM_SOURCE,
 ICD10CM_URL,
 ICD10CM_VERSION,
 chapter_for_code,
 chapter_stats,
 codes_for_chapter,
 codes_for_system,
 declaration,
 get_register,
 load_register,
 lookup,
 normalize_code,
 rung_for_code,
 rung_role,
 rungs_for_code,
 rung_stats,
 stats,
 system_stats,
 tab_code,
)
from phibed.diagnoses.links import (
 clndn_parts,
 declaration as links_declaration,
 gene_index,
 icd_idf,
 icd_index,
 link_clinvar,
 link_for_gene,
 match_diagnosis,
 parse_clndn,
 parse_geneinfo,
 register_genes,
 tokenize,
 variant_link,
)

#: The readout names (the LAZY import — ``python -m phibed.diagnoses.readout``
#: must not re-execute an already-imported module, so the package does not
#: import the readout at package-import time; PEP 562's ``__getattr__``).
_READOUT_NAMES = ("CHAPTER_CALIBRATION", "CLINVAR_SAMPLE", "build_readout",
     "clinvar_channel", "diagnosis_readout", "load_calibration")


def __getattr__(name):
 """The lazy readout import (PEP 562)."""
 if name in _READOUT_NAMES:
  from phibed.diagnoses import readout as _readout
  return getattr(_readout, name)
 raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
 # the register
 "CHAPTERS", "CHAPTER_INDEX", "CHAPTER_RANGES", "ICD10CM_COUNT",
 "ICD10CM_FILE", "ICD10CM_SHA256", "ICD10CM_SOURCE", "ICD10CM_URL",
 "ICD10CM_VERSION", "chapter_for_code", "chapter_stats",
 "codes_for_chapter", "codes_for_system", "declaration", "get_register",
 "load_register", "lookup", "normalize_code", "rung_for_code",
 "rung_role", "rungs_for_code", "rung_stats", "stats", "system_stats",
 "tab_code",
 # the links
 "links_declaration", "clndn_parts", "gene_index", "icd_idf", "icd_index",
 "link_clinvar", "link_for_gene", "match_diagnosis", "parse_clndn",
 "parse_geneinfo", "register_genes", "tokenize", "variant_link",
 # the readout (the lazy import)
 *_READOUT_NAMES,
]
