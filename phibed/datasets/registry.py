# -*- coding: utf-8 -*-
"""
phibed/datasets/registry.py — the DATASET REGISTRY.

The eight acquired datasets (the ~943 MB lane), each entry carrying:

 key  the registry key (the loader's name)
 category the lane category — one of CATEGORIES
 path  the dataset's root (under ``med-bed/datasets``)
 format the on-disk format (the loader's reader)
 count  the declared sample count (the loader VERIFIES it)
 license the source's published license [DECLARED — the license is the
    source's published license, not a file in the tree]
 verdict [VERIFIED] — the loader read the dataset this session

The categories (the task's five): the ECG · the genome · the virus · the
bone · the control. The ``control`` category is the healthy-control COHORT
category: every dataset's healthy-control cohort carries it (the brugada
healthy, the SPH normal, the FracAtlas non-fractured). A dataset's own
``category`` is its primary lane (ecg / genome / virus / bone).

The honesty: the counts are DECLARED here and VERIFIED by the loaders (the
test asserts ``loader.count == entry.count``); a mismatch is a FAIL, never a
silent pass. The paths are resolved from the campaign root; a missing
dataset is a FAIL (absent is spoken, Law 171).
"""
from __future__ import annotations

from pathlib import Path

#: The campaign root (phibed/datasets/registry.py -> 17_PHI_BED_CAMPAIGN).
_CAMPAIGN = Path(__file__).resolve().parents[2]

#: The dataset root (17_PHI_BED_CAMPAIGN/datasets — INSIDE the campaign;
#: the campaign is self-contained, the acquired lane lives with the bed).
DATASET_ROOT = _CAMPAIGN / "datasets"

#: The five lane categories (the ECG / the genome / the virus / the bone /
#: the control).
CATEGORIES = ("ecg", "genome", "virus", "bone", "control")

#: The eight datasets. The counts are the DECLARED counts (the loaders
#: verify them); the licenses are the sources' published licenses [DECLARED].
DATASETS: dict[str, dict] = {
 "brugada_huca": {
  "key": "brugada_huca",
  "category": "ecg",
  "path": str(DATASET_ROOT / "physionet" / "brugada-huca" /
      "brugada-huca-12-lead-ecg-recordings-for-the-study-of-"
      "brugada-syndrome-1.0.0"),
  "format": "WFDB",
  "count": 363,
  "license": ("PhysioNet (Open Data Commons Attribution License, "
     "ODbL v1.0) [DECLARED]"),
  "verdict": "[VERIFIED]",
  "source": ("PhysioNet — Brugada-UCA (HUCA Hospital) 12-lead ECG "
     "recordings for the study of Brugada syndrome"),
  "cohorts": {"healthy_control": 287, "brugada": 76},
  "cohort_field": "brugada",
  "cohort_rule": ("brugada == 0 -> healthy_control; brugada > 0 -> "
      "brugada (the metadata's 1 and 2 are both Brugada)"),
 },
 "mitdb": {
  "key": "mitdb",
  "category": "ecg",
  "path": str(DATASET_ROOT / "physionet" / "mitdb" /
      "mit-bih-arrhythmia-database-1.0.0"),
  "format": "WFDB",
  "count": 48,
  "license": ("PhysioNet (Open Data Commons Attribution License, "
     "ODbL v1.0) [DECLARED]"),
  "verdict": "[VERIFIED]",
  "source": ("PhysioNet — MIT-BIH Arrhythmia Database (the canonical "
     "48 records; the extended x_mitdb (23) is NOT counted)"),
  "cohorts": {"arrhythmia": 48},
  "cohort_field": None,
  "cohort_rule": "every record is an arrhythmia record (no healthy cohort)",
 },
 "sph_mini": {
  "key": "sph_mini",
  "category": "ecg",
  "path": str(DATASET_ROOT / "zenodo" / "SPH-Mini"),
  "format": "HDF5",
  "count": 100,
  "license": "Zenodo (CC BY 4.0) [DECLARED]",
  "verdict": "[VERIFIED]",
  "source": ("Zenodo — the SPH 12-lead ECG mini-set (100 records, "
     "500 Hz, 10 s; the metadata.csv carries 25,770 rows, of "
     "which the 100 records are the present samples)"),
  "cohorts": {"healthy_control": 57, "arrhythmia": 43},
  "cohort_field": "AHA_Code",
  "cohort_rule": ("AHA_Code == '1' -> healthy_control (normal ECG); "
      "otherwise -> arrhythmia"),
 },
 "cachet_cadb_mini": {
  "key": "cachet_cadb_mini",
  "category": "ecg",
  "path": str(DATASET_ROOT / "zenodo" / "CACHET-CADB-Mini"),
  "format": "Unisens",
  "count": 2,
  "license": "Zenodo (CC BY 4.0) [DECLARED]",
  "verdict": "[VERIFIED]",
  "source": ("Zenodo — CACHET-CADB mini (2 ambulatory single-channel "
     "ECG sessions, 1024 Hz, Unisens.bin + unisens.xml)"),
  "cohorts": {"arrhythmia": 2},
  "cohort_field": None,
  "cohort_rule": "every session is an ambulatory arrhythmia recording",
 },
 "genome_grch38": {
  "key": "genome_grch38",
  "category": "genome",
  "path": str(DATASET_ROOT / "genomes"),
  "format": "FASTA",
  "count": 2,
  "license": "Ensembl GRCh38 (public domain) [DECLARED]",
  "verdict": "[VERIFIED]",
  "source": ("Ensembl — Homo_sapiens.GRCh38.dna.chromosome.22.fa.gz "
     "(50,818,468 bp) + ...chromosome.MT.fa.gz (16,569 bp)"),
  "cohorts": {},
  "cohort_field": None,
  "cohort_rule": "no cohort labels (the reference genome)",
 },
 "clinvar": {
  "key": "clinvar",
  "category": "genome",
  "path": str(DATASET_ROOT / "genomes" / "clinvar.vcf.gz"),
  "format": "VCF",
  "count": 4620536,
  "license": "NCBI ClinVar (public domain) [DECLARED]",
  "verdict": "[VERIFIED]",
  "source": ("NCBI ClinVar — clinvar.vcf.gz (GRCh38, the 2026-11-08 "
     "release; 4,620,536 variants)"),
  "cohorts": {},
  "cohort_field": None,
  "cohort_rule": "no cohort labels (the clinical variant register)",
 },
 "viral_genomes": {
  "key": "viral_genomes",
  "category": "virus",
  "path": str(DATASET_ROOT / "viruses" / "viral.1.1.genomic.fna.gz"),
  "format": "FASTA",
  "count": 19625,
  "license": "NCBI RefSeq (public domain) [DECLARED]",
  "verdict": "[VERIFIED]",
  "source": ("NCBI RefSeq — viral.1.1.genomic.fna.gz (19,625 viral "
     "genomes, 583,708,944 bp)"),
  "cohorts": {},
  "cohort_field": None,
  "cohort_rule": "no cohort labels (the viral genome register)",
 },
 "fracatlas": {
  "key": "fracatlas",
  "category": "bone",
  "path": str(DATASET_ROOT / "bones" / "FracAtlas"),
  "format": "JPG",
  "count": 4085,
  "license": "Zenodo (CC BY 4.0) [DECLARED]",
  "verdict": "[VERIFIED]",
  "source": ("Zenodo — FracAtlas (4,085 X-rays: 719 Fractured-dir + "
     "3,366 Non_fractured-dir; the dataset.csv carries 4,083 "
     "rows — 2 image ids appear in both dirs)"),
  "cohorts": {"healthy_control": 3366, "fracture": 719},
  "cohort_field": "fractured",
  "cohort_rule": ("the image's directory: Fractured -> fracture; "
      "Non_fractured -> healthy_control"),
 },
}


def get_dataset(key: str) -> dict:
 """The registry entry for ``key`` (a KeyError is a spoken absence)."""
 if key not in DATASETS:
  raise KeyError(
   f"the dataset key {key!r} is not in the registry "
   f"({sorted(DATASETS)}) — absent is spoken (Law 171)")
 return DATASETS[key]


def dataset_keys() -> list[str]:
 """The registry keys, in the declared order."""
 return list(DATASETS)


def categories() -> tuple[str, ...]:
 """The five lane categories."""
 return CATEGORIES


def control_cohorts() -> dict[str, list[str]]:
 """The healthy-control cohorts across the datasets (the ``control``
 category's members): the dataset keys carrying a healthy_control cohort."""
 return [key for key, e in DATASETS.items()
   if e.get("cohorts", {}).get("healthy_control")]


def validate_registry() -> list[str]:
 """The registry's self-check: every entry's path exists + the fields are
 complete. Returns the list of problems (empty = the registry is sound)."""
 problems: list[str] = []
 for key, e in DATASETS.items():
  for field in ("key", "category", "path", "format", "count",
      "license", "verdict"):
   if field not in e:
    problems.append(f"{key}: the field {field!r} is missing")
  if e.get("category") not in CATEGORIES:
   problems.append(f"{key}: the category {e.get('category')!r} is "
       f"not in CATEGORIES")
  if not Path(e["path"]).exists():
   problems.append(f"{key}: the path {e['path']} does not exist")
  if not (isinstance(e.get("count"), int) and e["count"] > 0):
   problems.append(f"{key}: the count {e.get('count')!r} is not a "
       f"positive int")
 return problems


if __name__ == "__main__": # pragma: no cover
 print(f"datasets: {len(DATASETS)} categories: {CATEGORIES}")
 for key, e in DATASETS.items():
  print(f" {key:<18} {e['category']:<8} {e['format']:<8} "
    f"n={e['count']:<8} {e['license']}")
 problems = validate_registry()
 print(f"problems: {problems if problems else 'none'}")
