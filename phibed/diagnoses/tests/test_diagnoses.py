# -*- coding: utf-8 -*-
"""The diagnoses lane — the ICD-10-CM register + the genome link + the readout.

TDD: the tests are the spec.

 Part A — the register: every ICD-10-CM code -> the chapter + the
   description -> the rung (the COMPENDIUM_LADDER's role). The
   register's count + a known code's chapter + rung.
 Part B — the link: the ClinVar variant (the gene + the CLNSIG) -> the
   register's gene<->rung row + the rung; the pathogenic -> the
   decoherence, the benign -> the coherence.
 Part C — the readout: the rung's coherence + the register's genes + the
   ClinVar CLNSIG distribution + the field's restoration -> the heal
   delta; the floor never zero.
 Part D — the report: the register's stats + the links + the readouts + the
   honest verdict.

EVERY fixture is the CMS's FY 2027 file (bundled) + the real ClinVar VCF
(the NCBI's 2026-11-08 release); the coherence is the field's DECLARED
reading.
"""
from __future__ import annotations

import pytest

from phibed import C_CRIT, C_TARGET, PHI_INV
from phibed.datasets.coupling import COUPLED_FLOOR, coupled_coherence
from phibed.datasets.features import clnsig_score, parse_clnsig
from phibed.diagnoses.icd10cm import (
 CHAPTERS,
 CHAPTER_INDEX,
 CHAPTER_RANGES,
 ICD10CM_COUNT,
 ICD10CM_SHA256,
 ICD10CM_SOURCE,
 ICD10CM_VERSION,
 chapter_for_code,
 chapter_stats,
 codes_for_chapter,
 declaration as register_declaration,
 get_register,
 load_register,
 lookup,
 normalize_code,
 rung_for_code,
 rung_role,
 rungs_for_code,
 rung_stats,
 stats,
 tab_code,
)
from phibed.diagnoses.links import (
 clndn_parts,
 gene_index,
 icd_index,
 link_clinvar,
 match_diagnosis,
 parse_clndn,
 parse_geneinfo,
 register_genes,
 variant_link,
 _iter_clinvar,
)
from phibed.diagnoses.readout import (
 CHAPTER_CALIBRATION,
 clinvar_channel,
 diagnosis_readout,
 load_calibration,
)
from phibed.register.dna_register import build_sourced_register


# ---------------------------------------------------------------------------
# Part A — the ICD-10-CM register
# ---------------------------------------------------------------------------
def test_register_count_matches_the_declared_fy2027_file():
 """The register carries the DECLARED FY 2027 count (74,879), every code
 unique, every code with a chapter + a description."""
 reg = get_register()
 assert len(reg) == ICD10CM_COUNT == 74879
 codes = [r["code"] for r in reg]
 assert len(set(codes)) == len(codes)
 for row in reg:
  assert row["chapter"] in CHAPTER_INDEX
  assert row["description"]
  assert row["system"]
  assert 0 <= row["rung"] < 10
  assert row["rungs"]
  assert row["rung_role"]


def test_register_provenance_is_declared():
 """The register's version + source + sha256 are the CMS's FY 2027 file."""
 s = stats()
 assert s["version"] == ICD10CM_VERSION
 assert "FY 2027" in ICD10CM_VERSION
 assert "CMS" in ICD10CM_SOURCE
 assert s["sha256"] == ICD10CM_SHA256
 assert s["n_codes"] == ICD10CM_COUNT
 assert s["n_chapters"] == 22
 assert register_declaration()


def test_normalize_code_inserts_the_decimal_after_the_3rd_char():
 assert normalize_code("A000") == "A00.0"
 assert normalize_code("I2510") == "I25.10"
 assert normalize_code("I10") == "I10"
 assert normalize_code("M17.10") == "M17.10"
 assert tab_code("A00.0") == "A000"
 assert tab_code("I25.10") == "I2510"


def test_known_codes_chapter_and_rung():
 """The task's known codes: the Ch.9 -> the circulatory -> rung 5; the
 Ch.10 -> the respiratory -> rungs 5/6; the musculoskeletal -> rung 3.

 NOTE (the honesty): the ICD-10-CM's musculoskeletal chapter is **13**
 (M00-M99); the chapter 14 is the genitourinary (N00-N99). The task's
 "Ch.14 -> the musculoskeletal" is the ICD-10-CM's Ch.13 — the register
 carries the CMS's own numbering, and the discrepancy is declared in the
 report.
 """
 # the Ch.9 -> the circulatory -> rung 5
 assert chapter_for_code("I10") == 9
 assert rung_for_code("I10") == 5
 assert rungs_for_code("I10") == (5,)
 assert lookup("I10")["system"] == "circulatory"
 # the Ch.10 -> the respiratory -> rungs 5/6
 assert chapter_for_code("J18.9") == 10
 assert rungs_for_code("J18.9") == (5, 6)
 assert lookup("J18.9")["system"] == "respiratory"
 # the musculoskeletal chapter (the ICD-10-CM's Ch.13) -> rung 3
 msk = [c for c in CHAPTERS if c["system"] == "musculoskeletal"]
 assert len(msk) == 1
 assert msk[0]["chapter"] == 13
 assert chapter_for_code("M17.10") == 13
 assert rung_for_code("M17.10") == 3
 # the Ch.14 is the genitourinary (the task's "Ch.14 -> musculoskeletal"
 # discrepancy, declared)
 assert chapter_for_code("N18.9") == 14
 assert lookup("N18.9")["system"] == "genitourinary"


def test_chapter_map_covers_the_22_chapters_and_the_declared_rungs():
 """The 22 chapters carry the DECLARED system + rung(s) + the COMPENDIUM
 role; the task's stated mappings hold."""
 assert len(CHAPTERS) == 22
 by_system = {c["system"]: c for c in CHAPTERS}
 # the task's stated mappings
 assert by_system["infectious"]["rungs"] == [6]
 assert by_system["neoplasms"]["rungs"] == [3, 6]
 assert by_system["circulatory"]["rungs"] == [5]
 assert by_system["respiratory"]["rungs"] == [5, 6]
 assert by_system["musculoskeletal"]["rungs"] == [3]
 assert by_system["neurological"]["rungs"] == [4]
 assert by_system["metabolic"]["rungs"] == [1]
 for c in CHAPTERS:
  assert c["basis"]
  assert all(0 <= r < 10 for r in c["rungs"])


def test_chapter_ranges_cover_every_register_code():
 """Every register code matches a chapter range (the mapping is total)."""
 for row in load_register():
  assert chapter_for_code(row["code"]) == row["chapter"], row["code"]


def test_codes_for_chapter_and_system():
 assert codes_for_chapter(9) == [r["code"] for r in load_register()
         if r["chapter"] == 9]
 assert "I10" in codes_for_chapter(9)
 assert len(codes_for_chapter(1)) == chapter_stats()[1]
 assert len(codes_for_chapter(13)) == 6687


def test_lookup_unknown_code_is_none():
 assert lookup("NOT_A_CODE") is None
 assert lookup("ZZZZZ") is None
 assert chapter_for_code("ZZZZZ") is None


def test_rung_role_is_the_compendium_role():
 assert "heart rhythm" in rung_role(5)
 assert "bone healing" in rung_role(3)
 assert "immune response" in rung_role(6)
 with pytest.raises(ValueError, match="rung"):
  rung_role(10)
 with pytest.raises(ValueError, match="rung"):
  rung_role(-1)


def test_register_stats_carry_the_per_chapter_and_per_rung_counts():
 s = stats()
 assert sum(s["per_chapter"].values()) == ICD10CM_COUNT
 assert sum(s["per_rung"].values()) == ICD10CM_COUNT
 assert s["per_chapter"][13] == 6687
 assert s["per_rung"][3] == 11798
 assert s["per_rung"][7] == 46063


def test_register_floor_is_the_phi_ground():
 """The register's coherence floor is the phi-ground (φ⁻¹; Law 171) — the
 never-zero ground of the coupling's g-map, never a numerical guard."""
 from phibed import PHI_INV

 from phibed.diagnoses.icd10cm import COHERENCE_FLOOR
 assert COHERENCE_FLOOR == PHI_INV
 assert stats()["floor"] == PHI_INV


# ---------------------------------------------------------------------------
# Part B — the diagnosis <-> genome link
# ---------------------------------------------------------------------------
def test_parse_geneinfo_and_clndn():
 info = ("ALLELEID=1;CLNDN=Hypophosphatasia;CLNSIG=Pathogenic;"
   "GENEINFO=ALPL:249")
 assert parse_geneinfo(info) == ["ALPL"]
 assert parse_clndn(info) == "Hypophosphatasia"
 assert parse_clnsig(info) == "Pathogenic"
 assert parse_geneinfo("GENEINFO=JUN:3725|LOC129930620:129930620") == [
  "JUN", "LOC129930620"]
 assert parse_geneinfo("DB=xyz") == []
 assert parse_clndn("DB=xyz") == ""


def test_gene_index_carries_the_sourced_genome():
 """The sourced genome's gene<->rung rows (the register's 7 PRIMARY rows)."""
 idx = gene_index()
 assert len(register_genes()) == len(idx) == 37
 # the sourced rows + their nearest rungs (the self-similar octaves)
 assert idx["BRCA1"][0]["key"] == "528_Hz_HME_dna"
 assert idx["BRCA1"][0]["rung"] == 0
 assert idx["ALPL"][0]["key"] == "201_Hz_RA_bone"
 assert idx["ALPL"][0]["rung"] == -2
 assert idx["TNF"][0]["key"] == "66_Hz_RA_inflammation"
 assert idx["TNF"][0]["rung"] == -4
 # the sourced genome's rows are the register's own (no invented gene)
 reg = build_sourced_register()
 assert {g for row in reg.rows for g in row["genes"]} == set(idx)


@ pytest.fixture(scope="module")
def clinvar_alpl():
 """The real ClinVar ALPL variants (the register's 201_Hz_RA_bone gene)."""
 out: dict = {}
 for s in _iter_clinvar(limit=100000):
  info = str(s.metadata.get("info", ""))
  genes = [g.upper() for g in parse_geneinfo(info)]
  if "ALPL" not in genes:
   continue
  clnsig = parse_clnsig(info)
  if clnsig == "Pathogenic":
   out["pathogenic"] = s
  elif clnsig == "Likely_pathogenic" and "pathogenic" not in out:
   out.setdefault("likely_pathogenic", s)
  elif clnsig == "Benign":
   out.setdefault("benign", s)
  if "pathogenic" in out and "benign" in out:
   break
 assert "pathogenic" in out and "benign" in out
 return out


def test_pathogenic_variant_links_to_the_register_row_and_rung(clinvar_alpl):
 """The ClinVar pathogenic variant -> its gene's register row + the rung
 + the decoherence (the low coherence)."""
 link = variant_link(clinvar_alpl["pathogenic"])
 assert link["genes"] == ["ALPL"]
 assert link["clnsig"] == "Pathogenic"
 keys = [r["key"] for r in link["register_rows"]]
 assert "201_Hz_RA_bone" in keys
 assert link["rungs"] == [-2]
 # the pathogenic decoherence: the clinvar coupling's low reading
 expected = coupled_coherence(
  "clinvar", {"pathogenicity_score": clnsig_score(link["clnsig"])})
 assert link["coherence"] == pytest.approx(expected, abs=1e-12)
 assert link["coherence"] == pytest.approx(0.888788, abs=1e-3)
 assert link["coherence"] < 0.9
 assert link["floor"] == pytest.approx(0.888788, abs=1e-3)


def test_benign_variant_reads_the_coherence(clinvar_alpl):
 """The ClinVar benign variant -> the coherence (the coupling's ceiling)."""
 link = variant_link(clinvar_alpl["benign"])
 assert link["clnsig"] == "Benign"
 assert link["coherence"] == pytest.approx(1.0, abs=1e-12)
 assert link["pathogenicity_score"] == 0.0
 assert link["rungs"] == [-2]


def test_variant_link_carries_the_icd10cm_candidates(clinvar_alpl):
 """The ClinVar disease name -> the ICD-10-CM candidate codes (the
 DECLARED matcher); an unmatched name is reported as unmapped."""
 link = variant_link(clinvar_alpl["pathogenic"])
 assert link["disease_name"]
 # the matcher's verdict is carried honestly (matched / unmapped)
 assert link["icd_match"] in ("matched", "unmapped", "no_disease_name")
 if link["icd_match"] == "matched":
  assert link["icd10cm"]
  for cand in link["icd10cm"]:
   assert cand["code"]
   assert cand["chapter"] in CHAPTER_INDEX


def test_match_diagnosis_declared_matcher():
 """The DECLARED token matcher: the full-coverage rule (a partial match is
 not a diagnosis)."""
 # an exact full-coverage name -> the register's code
 m = match_diagnosis("Essential (primary) hypertension")
 assert m and m[0]["code"] == "I10"
 # a name the ICD-10-CM does not carry -> unmapped (never invented)
 assert match_diagnosis("Hypophosphatasia") == []
 assert match_diagnosis("Retinitis_pigmentosa") == []
 # the empty name -> unmapped
 assert match_diagnosis("") == []
 # the index is the register's descriptions
 assert "hypertension" in icd_index()


def test_law_190_is_cited_in_the_matcher():
 """The matcher is the classical degenerate reading of Law 190 (recognition
 = coherence matching) — the citation is carried in the module + matcher."""
 import phibed.diagnoses.links as links_mod
 assert "Law 190" in (links_mod.__doc__ or "")
 assert "Law 190" in (match_diagnosis.__doc__ or "")


def test_matcher_score_is_law_190s_squared_projection():
 """The matcher's score is Law 190's κ→0 recognition: the squared cosine
 ``|∩|²/(|input|·|stored|)`` of the name's token vector on the description's
 (the stored coherence pattern). The IDF weighting is not that limit — it
 is carried as the declared classical reference only."""
 from phibed.diagnoses.links import icd_doc_tokens, recognition_score, tokenize
 name_str = "Essential (primary) hypertension"
 m = match_diagnosis(name_str)
 assert m and m[0]["code"] == "I10"
 name = set(tokenize(name_str))
 desc = icd_doc_tokens()["I10"]
 expected = len(name & desc) ** 2 / (len(name) * len(desc))
 assert m[0]["score"] == pytest.approx(expected, rel=1e-12)
 # a squared projection: bounded by 1, and 1 only at identity
 assert 0.0 < m[0]["score"] <= 1.0
 assert recognition_score(name, name) == pytest.approx(1.0)
 assert recognition_score(name, set()) == 0.0


def test_the_coverage_denominator_is_the_distinct_token_count():
 """A repeated token does not dilute the coverage: the gate AND the reported
 coverage both use the name's DISTINCT tokens (the reviewer's latent finding).
 """
 from phibed.diagnoses.links import tokenize
 name = "hypertension hypertension essential primary"
 assert len(tokenize(name)) == 4    # the raw list repeats a token
 m = match_diagnosis(name)
 assert m and m[0]["code"] == "I10"
 assert m[0]["coverage"] == pytest.approx(1.0)


def test_clndn_parts_split_and_sentinels():
 """The CLNDN's multi-value split: the ``|`` / ``,`` parts, the sentinels
 dropped (the absent names — ``not_provided`` / ``not_specified`` / blank)."""
 assert clndn_parts("") == []
 assert clndn_parts("not_provided") == []
 assert clndn_parts("not_specified") == []
 assert clndn_parts("not_specified|not_provided") == []
 assert clndn_parts("not_provided|Hypophosphatasia") == ["Hypophosphatasia"]
 assert clndn_parts("Osteogenesis_imperfecta|not_provided") == [
  "Osteogenesis_imperfecta"]
 assert clndn_parts(
  "Childhood_hypophosphatasia|Adult_hypophosphatasia|Infantile_hypophosphatasia"
 ) == ["Childhood_hypophosphatasia", "Adult_hypophosphatasia",
   "Infantile_hypophosphatasia"]
 assert clndn_parts("Hearing_loss,_autosomal_dominant_37") == [
  "Hearing_loss", "_autosomal_dominant_37"]


def test_variant_link_matches_multi_value_clndn():
 """A multi-value CLNDN is split; the non-sentinel part matches the
 register's code (the sentinel-only name is ``no_disease_name``)."""
 from phibed.datasets.loaders import Sample

 def _sample(info: str) -> Sample:
  return Sample(
   id="1:1:C:A", index=0, path=None, fs=None, n_samples=1,
   n_channels=1, channels=("VARIANT",),
   metadata={"chrom": "1", "pos": 1, "id": "1", "ref": "C",
      "alt": "A", "qual": ".", "filter": ".",
      "info": info})

 link = variant_link(_sample(
  "GENEINFO=ALPL:249;CLNSIG=Pathogenic;"
  "CLNDN=Osteogenesis_imperfecta|not_provided"))
 assert link["disease_name"] == "Osteogenesis_imperfecta|not_provided"
 assert link["icd_match"] == "matched"
 assert [c["code"] for c in link["icd10cm"]] == ["Q78.0"]
 # the sentinel-only name -> no_disease_name (never an invented code)
 s2 = _sample("GENEINFO=ALPL:249;CLNSIG=Pathogenic;CLNDN=not_specified")
 assert variant_link(s2)["icd_match"] == "no_disease_name"
 assert variant_link(s2)["icd10cm"] == []


def test_link_clinvar_streams_the_real_vcf():
 """The FULL link (the declared sample): the gene-linked variants + the
 CLNSIG distribution + the ICD coverage."""
 res = link_clinvar(limit=100000)
 assert res["n_scanned"] == 100000
 assert res["n_gene_linked"] > 0
 assert res["n_pathogenic"] > 0
 assert res["n_benign"] > 0
 assert res["clnsig_distribution"]
 assert res["mean_coherence"] > 0.0
 assert 0.0 <= res["icd_coverage"] <= 1.0
 assert res["preview"]


# ---------------------------------------------------------------------------
# Part C — the diagnosis readout + the calibration
# ---------------------------------------------------------------------------
def test_readout_carries_the_numbers():
 """The readout: the rung's coherence + the register's genes + the ClinVar
 CLNSIG distribution + the field's restoration -> the heal delta."""
 r = diagnosis_readout("I10")
 assert r["code"] == "I10"
 assert r["description"]
 assert r["chapter"] == 9
 assert r["system"] == "circulatory"
 assert r["rung"] == 5
 assert r["rung_role"]
 assert r["rung_coherence"] > 0.0
 assert r["register_genes"]
 assert r["clinvar"]["n_variants"] >= 0
 assert r["clinvar"]["clnsig_distribution"] is not None
 assert r["clinvar_coherence"] > 0.0
 assert r["coherence"] > 0.0
 assert r["heal_delta"] is not None
 assert r["floor"] == COUPLED_FLOOR
 assert r["verdict"] == "[DECLARED]"
 assert "Law 195" in r["law"]


def test_readout_coherence_is_the_two_field_composite():
 """The diagnosis's coherence is the two-field COMPOSITE (Law 3D-007
 clause 3): the arithmetic mean of the rung's and the genetic coherence,
 not the product (measured RMSE 4.26e-17 mean vs 0.214704 product)."""
 r = diagnosis_readout("I10")
 assert r["coherence"] == pytest.approx(
  0.5 * (r["rung_coherence"] + r["clinvar_coherence"]), abs=1e-12)


def test_readout_heal_delta_matches_the_restoration():
 """The heal delta is the field's coherence-restoration program's delta;
 the restored coherence is C_target (the session's 3600 cycles)."""
 r = diagnosis_readout("I10")
 rest = r["restoration"]
 assert rest["c_sample"] == pytest.approx(r["coherence"], abs=1e-12)
 assert rest["heal_delta"] == pytest.approx(
  rest["c_restored"] - rest["c_sample"], abs=1e-15)
 assert r["heal_delta"] == pytest.approx(rest["heal_delta"], abs=1e-15)
 assert rest["c_restored"] == pytest.approx(C_TARGET, abs=1e-6)
 assert rest["n_cycles"] == 3600
 assert rest["gamma"] == 0.0118


def test_readout_floor_never_zero():
 """The floor is never zero (Law 171) — the exact coupled floor
 C_crit + (1 - C_crit)*phi^-1 = 0.8331813101446628 — for every chapter's
 representative and the edge codes."""
 assert COUPLED_FLOOR == 0.8331813101446628
 for code in ("A00.0", "I10", "J18.9", "M17.10", "N18.9", "E11.9",
     "F32.9", "G47.33", "H35.52", "Z28.310", "U07.1"):
  r = diagnosis_readout(code)
  assert not r.get("refused"), code
  assert r["floor"] == 0.8331813101446628, code
  assert r["coherence"] > 0.0, code
  assert r["rung_coherence"] > 0.0, code
  assert r["clinvar_coherence"] > 0.0, code


def test_readout_unknown_code_is_refused():
 r = diagnosis_readout("NOT_A_CODE")
 assert r["refused"] is True
 assert r["refusal_code"] == "R2_DIAGNOSIS_UNKNOWN_CODE_REFUSED"
 assert "not in the ICD-10-CM register" in r["refusal_reason"]


def test_readout_calibration_is_the_dataset_cohort_where_available():
 """The baseline is the dataset cohort's baseline where the chapter maps
 to a cohort; the declared rung coherence otherwise."""
 cal = load_calibration()
 r = diagnosis_readout("I10", calibration=cal)
 if cal and "arrhythmia" in cal.get("categories", {}):
  assert r["baseline_source"] == "dataset_cohort:arrhythmia"
  assert r["baseline"] == pytest.approx(
   cal["categories"]["arrhythmia"]["baseline_mean"], abs=1e-12)
 else:
  assert r["baseline_source"] == "declared_rung_coherence"
  assert r["baseline"] == pytest.approx(r["rung_coherence"], abs=1e-12)
 # a chapter with no cohort -> the declared baseline
 r2 = diagnosis_readout("F32.9", calibration=cal)
 assert r2["baseline_source"] == "declared_rung_coherence"
 assert CHAPTER_CALIBRATION[5] is None


def test_readout_declaration_is_honest():
 r = diagnosis_readout("I10")
 d = r["declaration"]
 assert "DECLARED MODEL READING" in d
 assert "never a measured tissue value" in d
 assert "Law 171" in d
 assert "[DECLARED]" in d


# ---------------------------------------------------------------------------
# Part D — the report
# ---------------------------------------------------------------------------
def test_report_generates_markdown():
 from phibed.diagnoses.report import build_report
 md = build_report(link_results=link_clinvar(limit=20000),
      readouts=None)
 assert md.startswith("# PHI-BED DIAGNOSES REPORT")
 assert "74,879" in md
 assert "FY 2027" in md
 assert "the circulatory" in md
 assert "the musculoskeletal" in md
 assert "[DECLARED]" in md
 assert "" in md
 # the register's actual numbers are carried
 s = stats()
 assert f"{s['n_codes']:,}" in md
 assert str(s["per_chapter"][13]) in md
 # the chapter map is carried
 for c in CHAPTERS:
  assert c["system"] in md
