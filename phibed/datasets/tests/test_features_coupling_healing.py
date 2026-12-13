# -*- coding: utf-8 -*-
"""Parts A/B/C — the feature extractors, the coupling, the healing program.

TDD: the tests are the spec. Part A reads the datasets' REAL physiological
features (the healthy vs the Brugada's HRV; the fracture's density); Part B
couples the feature -> the rung coherence (the DECLARED saturating map, the
floor phi^-1, never zero); Part C runs the field's coherence-restoration
program (Law 195/206) on the sample's baseline.
"""
from __future__ import annotations

import numpy as np
import pytest

from phibed import C_CRIT, C_TARGET, GAMMA, PHI_INV
from phibed.datasets.coupling import (
 COUPLING, COUPLED_FLOOR, coupled_coherence, couple, g_map,
 normalized_feature,
)
from phibed.datasets.features import (
 CLNSIG_DEFAULT,
 clnsig_score,
 ecg_features,
 extract_features,
 parse_clnsig,
 sequence_features,
 variant_features,
 xray_features,
)
from phibed.datasets.healing import (
 SESSION_CYCLES,
 chapter_cycles,
 declaration,
 restore,
 restore_iterative,
)
from phibed.datasets.loaders import load_brugada_huca, load_fracatlas


# ---------------------------------------------------------------------------
# Part A — the feature extractors (the REAL physiological features)
# ---------------------------------------------------------------------------

def _cohort_feature_rows(ds, key, cohort_fn):
 """The per-sample feature dicts, bucketed by the cohort fn."""
 rows: dict[str, list[dict]] = {}
 for s in ds.samples:
  signal = ds.get_signal(s.index)
  rows.setdefault(cohort_fn(s), []).append(
   extract_features(key, s, signal))
 return rows


def test_ecg_features_read_the_hrv_on_the_known_samples():
 """The healthy vs the Brugada's HRV (the REAL features, from the files)."""
 ds = load_brugada_huca()
 rows = _cohort_feature_rows(
  ds, "brugada_huca",
  lambda s: "healthy" if int(s.metadata.get("brugada", 0)) == 0
  else "brugada")
 healthy, brugada = rows["healthy"], rows["brugada"]
 # the fields are the declared HRV/rate/rhythm/QRS set
 for row in healthy + brugada:
  for field in ("hr_bpm", "rr_s", "rmssd_ms", "sdnn_ms", "pnn50",
      "cv_rr", "qrs_width_ms", "n_rr"):
   assert field in row, field
  assert row["n_rr"] > 0
  assert row["hr_bpm"] > 0.0
 h_rmssd = float(np.mean([r["rmssd_ms"] for r in healthy]))
 b_rmssd = float(np.mean([r["rmssd_ms"] for r in brugada]))
 h_sdnn = float(np.mean([r["sdnn_ms"] for r in healthy]))
 b_sdnn = float(np.mean([r["sdnn_ms"] for r in brugada]))
 # the Brugada cohort's HRV is LOWER than the healthy cohort's (the real
 # physiological separation the coupling reads)
 assert b_rmssd < h_rmssd, (b_rmssd, h_rmssd)
 assert b_sdnn < h_sdnn, (b_sdnn, h_sdnn)
 assert h_rmssd > 0.0 and b_rmssd > 0.0


def test_xray_features_read_the_density_on_the_known_samples():
 """The fracture vs the healthy density (the REAL features, the pixels)."""
 ds = load_fracatlas()
 rows = _cohort_feature_rows(
  ds, "fracatlas", lambda s: s.metadata["cohort"])
 healthy, fracture = rows["healthy_control"], rows["fracture"]
 for row in healthy + fracture:
  for field in ("mean_intensity", "std_intensity", "bone_density",
      "edge_density", "grad_mean", "grad_std", "grad_p90",
      "grad_p99", "dark_frac", "bright_frac"):
   assert field in row, field
 f_edge = float(np.mean([r["edge_density"] for r in fracture]))
 h_edge = float(np.mean([r["edge_density"] for r in healthy]))
 # the fracture cohort's edge density is HIGHER (the fracture-line proxy)
 assert f_edge > h_edge, (f_edge, h_edge)


def test_sequence_features_read_the_gc():
 seq = "ACGT" * 100
 f = sequence_features(seq)
 assert f["n_bases"] == 400
 assert f["length_kb"] == 0.4
 assert f["gc_fraction"] == pytest.approx(0.5)
 assert f["acgt_fraction"] == pytest.approx(1.0)
 # the GC-rich sequence reads the higher GC fraction
 gc_rich = sequence_features("GGCC" * 100)
 assert gc_rich["gc_fraction"] == pytest.approx(1.0)
 # the empty sequence reads the floor (None), never a synthesized value
 empty = sequence_features("")
 assert empty["n_bases"] == 0
 assert empty["gc_fraction"] is None


def test_variant_features_read_the_clnsig_pathogenicity():
 assert parse_clnsig("CLNSIG=Pathogenic") == "Pathogenic"
 assert parse_clnsig("DB=xyz;CLNSIG=Likely_benign;FOO=1") == "Likely_benign"
 assert parse_clnsig("DB=xyz") == ""
 assert clnsig_score("Pathogenic") == 1.0
 assert clnsig_score("Benign") == 0.0
 assert clnsig_score("Uncertain_significance") == 0.5
 assert clnsig_score("") == CLNSIG_DEFAULT
 assert clnsig_score("Pathogenic,Benign") == 1.0


def test_extract_features_dispatches_every_lane():
 from phibed.datasets.features import lane_for_dataset
 assert lane_for_dataset("brugada_huca") == "ecg"
 assert lane_for_dataset("fracatlas") == "bone"
 assert lane_for_dataset("genome_grch38") == "genome"
 assert lane_for_dataset("clinvar") == "clinvar"
 assert lane_for_dataset("viral_genomes") == "virus"
 with pytest.raises(KeyError):
  lane_for_dataset("not_a_dataset")


# ---------------------------------------------------------------------------
# Part A2 — the malformed inputs (the floor, never a crash)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("shape", [(0, 0), (1, 1), (1, 8), (8, 1), (0, 5)])
def test_xray_features_guard_empty_and_degenerate_images(shape):
 """A truncated X-ray (a dimension < 2) reads the floor, never a crash.

 The loader reads a truncated JPG as far as its bytes go, so a 0x0 / 1x1 /
 1xN / Nx1 read must not abort the run: ``np.gradient`` raises on any
 dimension < 2, and the extractor returns the floor dict instead.
 """
 f = xray_features(np.zeros(shape, dtype=np.uint8))
 for field in ("mean_intensity", "std_intensity", "bone_density",
     "edge_density", "grad_mean", "grad_std", "grad_p90",
     "grad_p99", "dark_frac", "bright_frac"):
  assert f[field] is None, (shape, field)
 # the coupling reads the floor (the declared minimum coherence)
 assert coupled_coherence("bone", f) == COUPLED_FLOOR


def test_xray_features_guard_a_one_dimensional_read():
 """A 1-D degenerate read (a truncated single-row image) reads the floor."""
 f = xray_features(np.zeros(8, dtype=np.uint8))
 assert f["edge_density"] is None
 assert f["width"] == 0
 assert coupled_coherence("bone", f) == COUPLED_FLOOR


def test_xray_features_guard_through_the_dispatch():
 """The dispatch + the coupling read the floor for an empty image."""
 f = extract_features("fracatlas", None, np.zeros((1, 1), dtype=np.uint8))
 assert f["edge_density"] is None
 assert coupled_coherence("bone", f) == COUPLED_FLOOR


def test_ecg_features_short_record_reads_the_floor():
 """A record shorter than the 2 s window reads the floor, never a crash."""
 for n in (0, 1, 10):
  f = ecg_features(np.zeros(n), fs=100.0, n_channels=1)
  assert f["n_rr"] == 0, n
  assert f["hr_bpm"] is None, n
  assert f["rmssd_ms"] is None, n
  assert f["n_samples"] == n
 # the coupling reads the floor
 assert coupled_coherence(
  "ecg", ecg_features(np.zeros(10), fs=100.0, n_channels=1)) \
  == COUPLED_FLOOR


def test_sequence_features_empty_reads_the_floor():
 f = sequence_features("")
 assert f["n_bases"] == 0
 assert f["length_kb"] == 0.0
 assert f["gc_fraction"] is None
 assert coupled_coherence("genome", f) == COUPLED_FLOOR


def test_variant_features_missing_metadata_reads_the_default():
 """A VCF record with no INFO/CLNSIG reads the declared default score."""
 from types import SimpleNamespace
 f = variant_features(SimpleNamespace(metadata={}))
 assert f["clnsig"] == ""
 assert f["pathogenicity_score"] == CLNSIG_DEFAULT
 assert f["pos"] == 0 and f["ref_len"] == 0 and f["alt_len"] == 0
 # the coupling reads the uncertain midpoint (0.5), never a null
 assert coupled_coherence("clinvar", f) == couple(
  CLNSIG_DEFAULT, COUPLING["clinvar"].half_scale,
  COUPLING["clinvar"].direction)


# ---------------------------------------------------------------------------
# Part B — the coupling (the feature -> the rung coherence, the phi laws)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("lane", sorted(COUPLING))
def test_coupled_coherence_is_monotone_in_the_feature(lane):
 spec = COUPLING[lane]
 values = np.linspace(0.0, 4.0 * spec.half_scale, 81)
 cs = [couple(float(v), spec.half_scale, spec.direction) for v in values]
 if spec.direction > 0:
  assert all(b >= a for a, b in zip(cs, cs[1:])), lane
 else:
  assert all(b <= a for a, b in zip(cs, cs[1:])), lane


@pytest.mark.parametrize("lane", sorted(COUPLING))
def test_coupled_floor_is_never_zero(lane):
 spec = COUPLING[lane]
 for v in (0.0, 1e-9, 1e-3, 1.0, 1e3, 1e9):
  c = couple(v, spec.half_scale, spec.direction)
  assert c >= COUPLED_FLOOR - 1e-12, (lane, v, c)
  assert c > 0.0, (lane, v, c)
  assert c <= 1.0 + 1e-12, (lane, v, c)
 # the g map is floored at phi^-1 (Law 171), never zero
 assert g_map(0.0, spec.half_scale, spec.direction) >= PHI_INV
 assert normalized_feature(0.0, spec.half_scale, +1) == 0.0


@pytest.mark.parametrize("lane", sorted(COUPLING))
def test_coupled_coherence_reads_the_floor_when_the_feature_is_absent(lane):
 spec = COUPLING[lane]
 assert coupled_coherence(lane, {}) == COUPLED_FLOOR
 assert coupled_coherence(lane, {spec.feature: None}) == COUPLED_FLOOR
 assert coupled_coherence(lane, {spec.feature: float("nan")}) == COUPLED_FLOOR
 assert coupled_coherence(lane, {spec.feature: "absent"}) == COUPLED_FLOOR


def test_coupled_coherence_matches_the_declared_form():
 # C = C_crit + (1 - C_crit) * g, g = phi^-1 + (1 - phi^-1) * u
 for lane, spec in COUPLING.items():
  for v in (0.0, spec.half_scale, 10.0 * spec.half_scale):
   u = normalized_feature(v, spec.half_scale, spec.direction)
   g = PHI_INV + (1.0 - PHI_INV) * u
   expected = C_CRIT + (1.0 - C_CRIT) * g
   assert couple(v, spec.half_scale, spec.direction) == \
    pytest.approx(expected, abs=1e-15), lane


def test_coupling_floor_is_the_phi_ground():
 assert COUPLED_FLOOR == pytest.approx(C_CRIT + (1.0 - C_CRIT) * PHI_INV)
 assert COUPLED_FLOOR > 0.0
 # every lane's rung is a declared COMPENDIUM_LADDER rung (0..9)
 for lane, spec in COUPLING.items():
  assert 0 <= spec.rung <= 9, lane
  assert spec.rung_role


# ---------------------------------------------------------------------------
# Part C — the field's coherence-restoration program (Law 195/206)
# ---------------------------------------------------------------------------

def test_session_cycles_match_the_chapter_map():
 from phibed.drive.chapter_map import compute_chapter_map
 cmap = compute_chapter_map(60.0)
 counts = chapter_cycles()
 assert SESSION_CYCLES == 3600
 assert len(counts) == len(cmap["chapters"]) == 5
 assert sum(counts) == SESSION_CYCLES
 # the per-chapter cycles carry the chapter map's phi^-k weights
 weights = [c / SESSION_CYCLES for c in counts]
 for w, ch in zip(weights, cmap["chapters"]):
  assert w == pytest.approx(ch["weight_exact"], abs=1e-3)


def test_restoration_is_monotone_in_gamma():
 c0 = 0.88
 gammas = [0.001, 0.005, GAMMA, 0.02, 0.05]
 for n in (5, 100, SESSION_CYCLES):
  restored = [restore(c0, n_cycles=n, gamma=g)["c_restored"]
     for g in gammas]
  assert all(b >= a for a, b in zip(restored, restored[1:])), n
  # a larger gamma drives the coherence further toward C_target
  assert restored[-1] >= restored[0], n


def test_restoration_closed_form_matches_the_iterative():
 for c0 in (COUPLED_FLOOR, 0.88, C_TARGET, 1.0):
  for n in (1, 5, 100):
   closed = restore(c0, n_cycles=n)["c_restored"]
   it = restore_iterative(c0, n_cycles=n)
   # the model's intrinsic bounds hold for every starting point
   assert it["bounded"], (c0, n, it["intrinsic_violations"])
   assert closed == pytest.approx(it["c_restored"], abs=1e-12)
 # the domain bound (<= C_target) is a starting-point property: the samples
 # at/below the target are in the domain; the above-target samples (the
 # coupling's ceiling 1.0) are driven DOWN toward C_target
 for c0 in (COUPLED_FLOOR, 0.88, C_TARGET):
  assert restore_iterative(c0, n_cycles=100)["domain_ok"]
 assert not restore_iterative(1.0, n_cycles=100)["domain_ok"]
 assert restore(1.0)["heal_delta"] < 0.0


def test_restoration_floor_is_never_zero():
 for c0 in (COUPLED_FLOOR, 0.88, C_TARGET, 1.0):
  r = restore(c0)
  assert r["c_restored"] > 0.0
  assert r["above_c_crit"], c0
  # the restored coherence never leaves [min(C, target), max(C, target)]
  lo, hi = min(c0, C_TARGET), max(c0, C_TARGET)
  assert lo - 1e-12 <= r["c_restored"] <= hi + 1e-12, c0
  assert r["heal_delta"] == pytest.approx(r["c_restored"] - c0,
            abs=1e-15)


def test_restoration_verdict_is_declared():
 r = restore(0.88)
 assert "Law 195" in r["verdict"]
 assert "Law 206" in r["verdict"]
 assert "C_crit" in r["verdict"]
 assert "C_target" in r["verdict"]
 assert "[DECLARED]" in r["verdict"]
 # the floor / the law / the formula are declared
 assert r["law"]
 assert r["floor"] == COUPLED_FLOOR
 assert r["n_cycles"] == SESSION_CYCLES
 assert declaration()


def test_restoration_matches_the_closed_form():
 # C_n = C_target - (C_target - C_0)*(1 - gamma)^n
 c0, n, gamma = 0.88, SESSION_CYCLES, GAMMA
 expected = C_TARGET - (C_TARGET - c0) * (1.0 - gamma) ** n
 assert restore(c0)["c_restored"] == pytest.approx(expected, abs=1e-12)
