# phibed/nanobots/tests/test_matrix.py
# -*- coding: utf-8 -*-
"""The TREATMENT x DIAGNOSIS MATRIX — the proving tests.

The matrix: the five treatment modes (the rows) x every diagnosis source (the
columns) — the 22 ICD-10-CM chapters + the ClinVar pathogenic/benign + the five
dataset cohorts + the viral lane + the unknown signature. Every cell carries
the healed digits + the heal delta + the never-zero floor + the guard's refusal.
"""
from __future__ import annotations

import pytest

from phibed import PHI_INV
from phibed.nanobots import matrix, treatments
from phibed.register.dna_register import LiveEarModel
from phibed.register.seed import build_seed_readout


def _person() -> dict:
 return build_seed_readout(live_ear=LiveEarModel())["person"]


def test_matrix_spans_the_five_treatments_x_every_diagnosis():
 """The matrix is the five treatments x the 31 diagnoses (155 cells)."""
 person = _person()
 dxs = treatments.diagnosis_set()
 mx = matrix.build_treatment_matrix(person, dxs)
 assert mx["refused"] is False
 assert tuple(t["treatment"] for t in mx["treatments"]) == \
  treatments.TREATMENT_KEYS
 assert len(mx["diagnoses"]) == 31
 assert mx["n_diagnoses"] == 31
 assert mx["n_treatments"] == 5
 assert mx["n_cells"] == 155
 for row in mx["treatments"]:
  assert len(row["cells"]) == 31
  assert row["treatment"] in treatments.TREATMENTS


def test_every_cell_carries_the_floor_and_the_guard():
 """Every cell carries the healed digits + the delta + the floor + the guard."""
 person = _person()
 mx = matrix.build_treatment_matrix(person, treatments.diagnosis_set())
 for row in mx["treatments"]:
  for cell in row["cells"]:
   assert cell["floor"] == PHI_INV > 0.0
   assert cell["treatment"] == row["treatment"]
   assert "diagnosis" in cell
   assert "ok" in cell
   assert "n_refused" in cell
   assert isinstance(cell["healed_digits"], list)
   assert all(1 <= d <= 9 for d in cell["healed_digits"])


def test_the_icd10cm_column_is_complete():
 """The 22 ICD-10-CM chapters each carry a cell in every treatment row."""
 person = _person()
 mx = matrix.build_treatment_matrix(person, treatments.diagnosis_set())
 for row in mx["treatments"]:
  codes = [c["diagnosis"]["key"] for c in row["cells"]
     if c["diagnosis"]["source"] == "icd10cm"]
  assert len(codes) == 22
  assert len(set(codes)) == 22


def test_matrix_report_builds():
 """The report carries the matrix + the verdict + the declarations."""
 person = _person()
 mx = matrix.build_treatment_matrix(person, treatments.diagnosis_set())
 rep = matrix.build_matrix_report(mx)
 assert rep["id"] == "nanobot-treatment-matrix"
 assert rep["verdict"] == "[DECLARED]"
 assert rep["n_cells"] == 155
 assert "DECLARED" in rep["declaration"]
 assert rep["floor"] == PHI_INV > 0.0
 assert len(rep["rows"]) == 155


def test_matrix_markdown_renders_the_full_matrix():
 """The markdown renders the full treatment x diagnosis matrix."""
 person = _person()
 mx = matrix.build_treatment_matrix(person, treatments.diagnosis_set())
 md = matrix.build_matrix_markdown(mx)
 assert md.startswith("# PHI-BED NANOBOT TREATMENT MATRIX")
 for key in treatments.TREATMENT_KEYS:
  assert key in md
 assert "[DECLARED]" in md
 assert "phi^-1" in md or "φ⁻¹" in md


def test_matrix_is_deterministic():
 """The same person -> the same matrix (the lane is a register reading)."""
 person = _person()
 a = matrix.build_treatment_matrix(person, treatments.diagnosis_set())
 b = matrix.build_treatment_matrix(person, treatments.diagnosis_set())
 assert a["n_cells"] == b["n_cells"] == 155
 for ra, rb in zip(a["treatments"], b["treatments"]):
  for ca, cb in zip(ra["cells"], rb["cells"]):
   assert ca["heal_delta"] == pytest.approx(cb["heal_delta"], abs=1e-15)
   assert ca["healed_digits"] == cb["healed_digits"]
