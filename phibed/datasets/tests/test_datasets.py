# -*- coding: utf-8 -*-
"""The dataset lane — the registry + the loaders + the testing + the calibration.

TDD: the tests are the spec. Every loader reads its dataset (the counts match
the registry; a sample's shape/dtype is real); the testing runs the med-bed's
readouts on EVERY dataset (the per-sample readings + the per-category
aggregates); the calibration is dataset-driven + the verdict is [MEASURED];
the report carries the honest heal/help verdict, never oversold.
"""
from __future__ import annotations

import numpy as np
import pytest

from phibed import C_TARGET, GAMMA
from phibed.datasets.registry import CATEGORIES, DATASETS, get_dataset
from phibed.datasets.loaders import (
 LOADERS,
 load_brugada_huca,
 load_cachet_cadb_mini,
 load_clinvar_vcf,
 load_fracatlas,
 load_genome_fasta,
 load_mitdb,
 load_sph_mini,
 load_viral_genomes,
)


# ---------------------------------------------------------------------------
# Part A — the registry
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("key", sorted(DATASETS))
def test_registry_entry_is_complete(key):
 e = DATASETS[key]
 for field in ("key", "category", "path", "format", "count", "license",
     "verdict"):
  assert field in e, (key, field)
 assert e["key"] == key
 assert e["category"] in CATEGORIES
 assert isinstance(e["count"], int) and e["count"] > 0
 assert e["verdict"] == "[VERIFIED]"
 assert e["license"]


def test_registry_covers_the_eight_datasets():
 assert len(DATASETS) == 8
 assert set(DATASETS) == {
  "brugada_huca", "mitdb", "sph_mini", "cachet_cadb_mini",
  "genome_grch38", "clinvar", "viral_genomes", "fracatlas",
 }
 # the five categories (the ECG / the genome / the virus / the bone /
 # the control — the control is the healthy-control cohort category)
 assert set(CATEGORIES) == {"ecg", "genome", "virus", "bone", "control"}
 assert get_dataset("brugada_huca")["category"] == "ecg"


# ---------------------------------------------------------------------------
# Part A — the loaders (the counts + a sample's shape/dtype)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("key", sorted(DATASETS))
def test_loader_counts_match_the_registry(key):
 ds = LOADERS[key]()
 assert ds.count == DATASETS[key]["count"], key
 assert len(ds.samples) == ds.count, key
 assert ds.category == DATASETS[key]["category"], key
 assert ds.format == DATASETS[key]["format"], key


def test_brugada_huca_reads_a_real_12_lead_ecg():
 ds = load_brugada_huca()
 sig = ds.get_signal(0)
 assert sig.shape == (1200, 12)
 assert sig.dtype == np.float64
 s = ds.samples[0]
 assert s.fs == 100.0 and s.n_channels == 12
 assert s.metadata["brugada"] in (0, 1, 2)
 assert ds.metadata["cohorts"] == {"healthy_control": 287, "brugada": 76}


def test_mitdb_reads_the_48_record_arrhythmia_set():
 ds = load_mitdb()
 sig = ds.get_signal(0)
 assert sig.shape == (650000, 2)
 assert sig.dtype == np.float64
 assert ds.samples[0].fs == 360.0
 # the extended x_mitdb (23) is NOT part of the canonical 48
 assert ds.count == 48


def test_sph_mini_reads_a_real_hdf5_ecg():
 ds = load_sph_mini()
 sig = ds.get_signal(0)
 assert sig.shape == (12, 5000)
 assert sig.dtype == np.float16
 assert ds.samples[0].fs == 500.0
 assert ds.metadata["cohorts"] == {"healthy_control": 57, "arrhythmia": 43}


def test_cachet_cadb_mini_reads_the_unisens_bin():
 ds = load_cachet_cadb_mini()
 sig = ds.get_signal(0)
 assert sig.dtype == np.int16
 assert sig.shape == (47006720,)
 assert ds.samples[0].fs == 1024.0
 assert ds.metadata["n_sessions"] == 2


def test_genome_fasta_reads_the_two_chromosomes():
 ds = load_genome_fasta()
 seq = ds.get_signal(0)
 assert isinstance(seq, str)
 assert len(seq) == 50818468
 assert set(seq) <= set("ACGTN")
 assert ds.metadata["n_sequences"] == 2
 assert ds.metadata["total_bases"] == 50818468 + 16569


def test_clinvar_vcf_reads_the_variants():
 ds = load_clinvar_vcf()
 assert ds.count == 4620536
 s = ds.samples[0]
 assert set(s.metadata) >= {"chrom", "pos", "ref", "alt"}
 assert isinstance(s.metadata["pos"], int)


def test_viral_genomes_reads_the_fasta():
 ds = load_viral_genomes()
 assert ds.count == 19625
 seq = ds.get_signal(0)
 assert isinstance(seq, str) and len(seq) > 0
 assert set(seq) <= set("ACGTN")
 assert ds.metadata["total_bases"] == 583708944


def test_fracatlas_reads_a_real_xray():
 ds = load_fracatlas()
 img = ds.get_signal(0)
 assert img.shape == (2880, 2304)
 assert img.dtype == np.uint8
 assert ds.metadata["cohorts"] == {"healthy_control": 3366, "fracture": 719}


# ---------------------------------------------------------------------------
# Part B — the testing (the med-bed's readouts on every dataset)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def testing_results():
 from phibed.datasets.testing import run_all, RESULTS_DIR
 # the full battery is a separate verify command; the testing's battery
 # lane (the per-device batteries) still runs here. The results land in
 # the package's results dir so the calibration/report reads them.
 return run_all(output_dir=RESULTS_DIR, skip_full_battery=True)


def test_testing_runs_the_readouts_on_every_dataset(testing_results):
 for key in DATASETS:
  d = testing_results["datasets"][key]
  assert d["count"] == DATASETS[key]["count"], key
  assert d["aggregate"]["n"] == d["count"], key
  assert d["aggregate"]["coherence_mean"] > 0.0, key
  assert d["aggregate"]["coherence_spread"] >= 0.0, key
  assert d["readouts"], key
  assert d["samples"], key


def test_testing_carries_the_sources_and_the_verdict(testing_results):
 assert testing_results["verdict"] == "[MEASURED]"
 assert testing_results["declaration"]
 for key in DATASETS:
  d = testing_results["datasets"][key]
  assert d["source"]
  assert d["category"]


# ---------------------------------------------------------------------------
# Part C - the calibration (dataset-driven, [CALIBRATED])
# ---------------------------------------------------------------------------

def test_calibration_is_dataset_driven_and_simulated(testing_results):
 from phibed.datasets.calibrate import calibrate
 cal = calibrate(testing_results)
 assert cal["verdict"] == "[CALIBRATED]"
 for cat in ("healthy_control", "brugada", "arrhythmia", "fracture",
    "viral"):
  assert cat in cal["categories"], cat
  c = cal["categories"][cat]
  assert c["n"] > 0, cat
  assert c["baseline_mean"] > 0.0, cat
  assert c["baseline_spread"] >= 0.0, cat
  assert c["source_datasets"], cat


def test_calibration_deviation_is_the_sample_vs_its_baseline(testing_results):
 from phibed.datasets.calibrate import calibrate
 cal = calibrate(testing_results)
 for cat, c in cal["categories"].items():
  assert "mean_deviation" in c, cat
  assert "spread_deviation" in c, cat


def test_calibration_carries_the_coupled_and_restored_baselines(testing_results):
 from phibed.datasets.calibrate import calibrate
 cal = calibrate(testing_results)
 for cat in ("healthy_control", "brugada", "arrhythmia", "fracture",
    "viral"):
  c = cal["categories"][cat]
  assert "restored_baseline_mean" in c, cat
  assert "restored_baseline_spread" in c, cat
  assert "heal_delta" in c, cat
  assert "separation" in c, cat
  assert "restored_separation" in c, cat
  assert c["restored_baseline_mean"] > 0.0, cat
  assert c["heal_delta"] == pytest.approx(
   c["restored_baseline_mean"] - c["baseline_mean"], abs=1e-12), cat


def test_calibration_heal_delta_closes_the_separation(testing_results):
 from phibed.datasets.calibrate import calibrate
 cal = calibrate(testing_results)
 for cat in ("brugada", "arrhythmia", "fracture", "viral"):
  c = cal["categories"][cat]
  # the field's program restores the category toward C_target
  assert c["heal_delta"] == pytest.approx(
   c["restored_baseline_mean"] - c["baseline_mean"], abs=1e-12)
  # the restored separation is never larger than the coupled separation
  assert abs(c["restored_separation"]) <= abs(c["separation"]) + 1e-12
  assert c["heal_verdict"]


def test_testing_carries_the_healing_program(testing_results):
 for key, d in testing_results["datasets"].items():
  h = d["healing"]
  assert h["session_cycles"] > 0, key
  assert sum(h["chapter_cycles"]) == h["session_cycles"], key
  assert h["gamma"] == GAMMA, key
  assert h["c_target"] == C_TARGET, key
  assert d["restored_aggregate"]["n"] == d["count"], key
  assert d["restored_aggregate"]["coherence_mean"] > 0.0, key


# ---------------------------------------------------------------------------
# Part D — the report (the honest verdict)
# ---------------------------------------------------------------------------

def test_report_generates_markdown(testing_results):
 from phibed.datasets.calibrate import calibrate
 from phibed.datasets.report import build_report
 cal = calibrate(testing_results)
 md = build_report(testing_results, cal)
 assert md.startswith("# PHI-BED DATASET REPORT")
 assert "[MEASURED]" in md
 assert "heal" in md.lower()
 for key in DATASETS:
  assert key in md
 # the report carries the ACTUAL numbers, not just the keys
 hb = cal["healthy_baseline"]
 brugada = cal["categories"]["brugada"]
 expected = {
  "the healthy baseline": f"{hb['mean']:.6f}",
  "the Brugada separation": f"{brugada['separation']:.6f}",
  "the Brugada heal delta": f"{brugada['heal_delta']:.6f}",
  "the Brugada restored mean": f"{brugada['restored_baseline_mean']:.6f}",
  "the separation-closed fraction":
   f"{brugada['separation_closed_frac']:.6f}",
 }
 for label, value in expected.items():
  assert value in md, (label, value)
 # the signed heal delta is carried in the verdict
 assert f"{brugada['heal_delta']:+.6f}" in md
 # the declared numbers (the lane's recorded values)
 assert hb["mean"] == pytest.approx(0.908176, abs=5e-7)
 assert brugada["separation"] == pytest.approx(-0.032441, abs=5e-7)
 assert brugada["heal_delta"] == pytest.approx(0.074265, abs=5e-7)
 assert brugada["restored_baseline_mean"] == pytest.approx(0.95, abs=5e-7)
 assert brugada["separation_closed_frac"] == pytest.approx(1.0, abs=1e-6)
