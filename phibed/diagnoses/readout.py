# -*- coding: utf-8 -*-
"""
phibed/diagnoses/readout.py — the DIAGNOSIS READOUT + the CALIBRATION.

The readout: a diagnosis (an ICD-10-CM code) ->

 the RUNG's coherence (the field's reading at the diagnosis's rung)
 + the register's genes (the sourced gene<->rung pairs)
 + the ClinVar variants' CLNSIG distribution (the genetic decoherence)
 + the field's COHERENCE-RESTORATION PROGRAM (the C_echo progression)
 -> the heal delta

The rung's coherence
--------------------
The diagnosis's chapter -> the physiological system -> the rung (the
COMPENDIUM_LADDER's role; ``icd10cm.py``'s DECLARED map). The rung's
coherence is the ``_rung_lane`` reading (``phibed/readouts.py``: the exact
``528*phi^n`` ladder + the depth ``phi^(9-n)`` + the FIELD-CARRIED coherence —
the ``LiveEarModel``, a DECLARED MODEL READING — the wave-ear readback's own
coherence, COMPUTED from the readback's chapter/lane/frame (the declared LANE_FACTOR + the 7.83 Hz frame phase), never a measured tissue value; SIMS §6 item 7 / B4).

The ClinVar channel
-------------------
The ClinVar variants in the register's genes (the sourced genome) carry the
genetic decoherence: the CLNSIG distribution + the mean pathogenicity + the
mean coupled coherence (``links.py``; the ``clinvar`` lane's saturating map,
rung 6 — the immune response). The channel is computed over a DECLARED
sample of the ClinVar VCF (the full 4.6M-variant link is the predicted
extension).

The diagnosis's coherence
-------------------------
The diagnosis's coherence is the TWO-FIELD COMPOSITE of the rung's field
coherence and the genetic decoherence:

 C_dx = (C_rung + C_clinvar) / 2

(Law 3D-007 clause 3: for two fields of coherence the composite is the
ARITHMETIC MEAN, not the product — measured RMSE 4.26e-17 mean vs 0.214704
product. The genetic decoherence pulls the field's reading at the rung toward
the mean.) The floor is never zero (Law 171).

The heal delta
--------------
The field's COHERENCE-RESTORATION PROGRAM (Law 195/206,
``phibed/datasets/healing.py``: ``C_echo = C + gamma*(C_target - C)``,
gamma = 0.0118, C_target = 0.95) is run for the session's cycles (the chapter
map's 60-min session at the 1 s duty cycle = 3600 cycles) on the diagnosis's
coherence -> the restored coherence + the heal delta
(``C_restored - C_dx``). The heal is the field's restoration, The verdict is [DECLARED].

The calibration
---------------
The diagnosis's baseline is the DATASET COHORT's baseline where the chapter
maps to a cohort (the declared CHAPTER_CALIBRATION map: the circulatory ->
the ECG arrhythmia cohort; the musculoskeletal / the injury -> the FracAtlas
fracture cohort; the infectious -> the viral cohort; the factors -> the
healthy control) and the DECLARED baseline (the rung's coherence) otherwise.
The calibration is read from ``phibed/datasets/results/dataset_calibration.json``
when present; absent, the declared baseline is used (absent is spoken).

The ONE-SCAN VERDICT FACE (LC-06, DoD S2 deepening, T19)
-------------------------------------------------------
The verdict face IMPORTS the sealed one-scan law
(``phibed/regen/coherence.py`` — the binding law + its dataset proof) and
COMPUTES through it, never re-deriving inline:

 C_eff = C_deficit + (C_channel − φ⁻¹) · w(fold)

(the effective coherence is deficit + channel-over-ground × fold-weight).
C_deficit is the structure's existing readout C; C_channel is the session
carry (a fresh session's phi-ground is the ABSENT channel — SPOKEN, and
its verdict is CHANNEL LOW, prepare the field first); w(fold) is the
fold's WITNESSED spent work from the regen estate's own records, else
0.0 SPOKEN. The verdicts are the sealed law's own three (NEEDS FOLD /
CHANNEL LOW / RECONSTRUCTED — each with its threshold law cited); the
dataset proof's verdict (``reconstruction_demo``:
equality_proven=True at C_target = 0.95) is COMPUTED, never asserted.
Every absence is spoken (Law 171); the floor is never zero.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from phibed import C_CRIT, C_TARGET, GAMMA, PHI_INV
from phibed.datasets.coupling import COUPLED_FLOOR, coupled_coherence
from phibed.regen import coherence as _COH
from phibed.datasets.healing import SESSION_CYCLES, restore
from phibed.diagnoses.icd10cm import (CHAPTER_INDEX, CHAPTERS, lookup,
          rung_role, stats as register_stats)
from phibed.diagnoses.links import gene_index, parse_clndn, parse_geneinfo, \
 parse_clnsig, _iter_clinvar

#: The campaign root (phibed/diagnoses/readout.py -> 17_PHI_BED_CAMPAIGN).
_CAMPAIGN = Path(__file__).resolve().parents[2]

#: The calibration results (the dataset-driven baselines).
CALIBRATION_PATH = _CAMPAIGN / "phibed" / "datasets" / "results" / \
 "dataset_calibration.json"

#: The DECLARED chapter -> the calibration category map (the dataset cohorts
#: where available; ``None`` = the declared baseline).
CHAPTER_CALIBRATION: dict[int, str | None] = {
 1: "viral",   # the infectious -> the viral genomes cohort
 2: None,    # the neoplasms -> no cohort (the declared baseline)
 3: None,    # the blood/immune -> no cohort
 4: None,    # the metabolic -> no cohort
 5: None,    # the mental/neural -> no cohort
 6: None,    # the neurological -> no cohort
 7: None,    # the ocular -> no cohort
 8: None,    # the aural -> no cohort
 9: "arrhythmia",  # the circulatory -> the ECG arrhythmia cohort
 10: None,   # the respiratory -> no cohort
 11: None,   # the digestive -> no cohort
 12: None,   # the skin -> no cohort
 13: "fracture",  # the musculoskeletal -> the FracAtlas fracture cohort
 14: None,   # the genitourinary -> no cohort
 15: None,   # the pregnancy -> no cohort
 16: None,   # the perinatal -> no cohort
 17: None,   # the congenital -> no cohort
 18: None,   # the symptoms -> no cohort
 19: "fracture",  # the injury -> the FracAtlas fracture cohort
 20: None,   # the external causes -> no cohort
 21: "healthy_control", # the factors -> the healthy control
 22: None,   # the special purposes -> no cohort
}

#: The DECLARED ClinVar sample size for the readout's genetic channel (the
#: full 4.6M-variant link is the predicted extension).
CLINVAR_SAMPLE = 200000


# ---------------------------------------------------------------------------
# The calibration (the dataset cohorts where available)
# ---------------------------------------------------------------------------
@lru_cache(maxsize=1)
def load_calibration() -> dict | None:
 """The dataset-driven calibration (the categories' baselines); ``None``
 when the results are absent (the declared baseline is used)."""
 if not CALIBRATION_PATH.exists():
  return None
 try:
  return json.loads(CALIBRATION_PATH.read_text(encoding="utf-8"))
 except (OSError, json.JSONDecodeError):
  return None


def _baseline(row: dict, calibration: dict | None,
    rung_coherence: float) -> tuple[float, str]:
 """The diagnosis's baseline: the dataset cohort's baseline where the
 chapter maps to a cohort; the declared baseline (the rung's coherence)
 otherwise."""
 cat = CHAPTER_CALIBRATION.get(row["chapter"])
 if calibration and cat and cat in calibration.get("categories", {}):
  c = calibration["categories"][cat]
  return float(c["baseline_mean"]), f"dataset_cohort:{cat}"
 return float(rung_coherence), "declared_rung_coherence"


# ---------------------------------------------------------------------------
# The ClinVar channel (the sourced genome's decoherence)
# ---------------------------------------------------------------------------
@lru_cache(maxsize=1)
def clinvar_channel(limit: int = CLINVAR_SAMPLE) -> dict:
 """The ClinVar channel: the register's genes' variants' CLNSIG
 distribution + the mean pathogenicity + the mean coupled coherence.

 The channel is the genetic decoherence of the SOURCED genome (the
 register's 7 PRIMARY rows' 37 genes) over a DECLARED sample of the ClinVar
 VCF. The floor is never zero (Law 171).
 """
 idx = gene_index()
 n = 0
 clnsig_counts: dict[str, int] = {}
 scores: list[float] = []
 cohs: list[float] = []
 gene_counts: dict[str, int] = {}
 preview: list[dict] = []
 for sample in _iter_clinvar(limit=limit):
  info = str(sample.metadata.get("info", ""))
  genes = parse_geneinfo(info)
  hit = [g for g in genes if g.upper() in idx]
  if not hit:
   continue
  n += 1
  for g in hit:
   gene_counts[g] = gene_counts.get(g, 0) + 1
  clnsig = parse_clnsig(info)
  from phibed.datasets.features import clnsig_score
  score = float(clnsig_score(clnsig))
  coh = float(coupled_coherence(
   "clinvar", {"pathogenicity_score": score}))
  clnsig_counts[clnsig] = clnsig_counts.get(clnsig, 0) + 1
  scores.append(score)
  cohs.append(coh)
  if len(preview) < 20:
   preview.append({
    "id": sample.id, "genes": genes, "clnsig": clnsig,
    "pathogenicity_score": score, "coherence": coh,
    "disease_name": parse_clndn(info),
   })
 return {
  "n_variants": n,
  "clnsig_distribution": dict(sorted(clnsig_counts.items())),
  "gene_counts": dict(sorted(gene_counts.items())),
  "mean_pathogenicity": (sum(scores) / len(scores)) if scores else None,
  "mean_coherence": (sum(cohs) / len(cohs)) if cohs else None,
  "min_coherence": min(cohs) if cohs else None,
  "max_coherence": max(cohs) if cohs else None,
  "preview": preview,
  "limit": int(limit),
  "floor": COUPLED_FLOOR,
 }


# ---------------------------------------------------------------------------
# The readout
# ---------------------------------------------------------------------------
def diagnosis_readout(code: str, calibration: dict | None = None,
      clinvar_limit: int = CLINVAR_SAMPLE) -> dict:
 """The diagnosis readout: the rung's coherence + the register's genes +
 the ClinVar CLNSIG distribution + the field's restoration -> the heal
 delta.

 An unknown code is REFUSED (``refused=True``; never an invented
 diagnosis, Law 171).
 """
 from phibed.readouts import _rung_lane
 row = lookup(code)
 if row is None:
  return {
   "refused": True,
   "refusal_code": "R2_DIAGNOSIS_UNKNOWN_CODE_REFUSED",
   "refusal_reason": (
    f"the code {code!r} is not in the ICD-10-CM register "
    f"({register_stats()['n_codes']} codes, FY 2027) — the "
    f"diagnosis readout is DROPPED (never an invented diagnosis, "
    f"Law 171)"),
   "code": code,
  }
 rung = int(row["rung"])
 lane = _rung_lane(rung)
 rung_coherence = float(lane["coherence"])
 channel = clinvar_channel(limit=clinvar_limit)
 clinvar_coherence = (float(channel["mean_coherence"])
       if channel["mean_coherence"] is not None
       else COUPLED_FLOOR)
 # the diagnosis's coherence: the COMPOSITE of the rung's field coherence
 # and the genetic decoherence. Law 3D-007 clause 3: for two fields of
 # coherence the composite is the ARITHMETIC MEAN, not the product
 # (measured RMSE 4.26e-17 mean vs 0.214704 product).
 coherence = float(0.5 * (rung_coherence + clinvar_coherence))
 restoration = restore(coherence)
 heal_delta = float(restoration["heal_delta"])
 baseline, baseline_source = _baseline(row, calibration, rung_coherence)
 return {
  "code": row["code"],
  "code_tab": row["code_tab"],
  "description": row["description"],
  "chapter": row["chapter"],
  "chapter_title": row["chapter_title"],
  "system": row["system"],
  "rung": rung,
  "rungs": list(row["rungs"]),
  "rung_role": row["rung_role"],
  "rung_lane": lane,
  "rung_coherence": rung_coherence,
  "register_genes": _register_gene_rows(),
  "clinvar": channel,
  "clinvar_coherence": clinvar_coherence,
  "coherence": coherence,
  "baseline": baseline,
  "baseline_source": baseline_source,
  "restoration": restoration,
  "heal_delta": heal_delta,
  "floor": COUPLED_FLOOR,
  "constants": {
   "C_CRIT": C_CRIT, "C_TARGET": C_TARGET, "GAMMA": GAMMA,
   "PHI_INV": PHI_INV, "SESSION_CYCLES": SESSION_CYCLES,
  },
  "verdict": "[DECLARED]",
  "law": ("Law 195 (life = coherence maintenance) / Law 206 (the "
    "constructive progression); the rung's coherence is the "
    "COMPENDIUM_LADDER's rung (Law 2394/2395)"),
  "declaration": _declaration(row, rung_coherence, clinvar_coherence),
 }


@lru_cache(maxsize=1)
def _register_gene_rows() -> list[dict]:
 """The sourced genome's gene<->rung rows (the register's 7 PRIMARY rows)."""
 rows: list[dict] = []
 for gene, entries in sorted(gene_index().items()):
  for entry in entries:
   rows.append({
    "gene": gene,
    "key": entry["key"],
    "target_hz": entry["target_hz"],
    "rung": entry["rung"],
    "rung_role": entry["rung_role"],
    "pathway": entry["pathway"],
    "condition": entry["condition"],
    "pair": entry["pair"],
    "source": entry["source"],
   })
 # dedupe by (gene, key)
 seen: set[tuple] = set()
 out: list[dict] = []
 for r in rows:
  key = (r["gene"], r["key"])
  if key in seen:
   continue
  seen.add(key)
  out.append(r)
 return out


def _declaration(row: dict, rung_coherence: float,
     clinvar_coherence: float) -> str:
 """The honesty: the rung's coherence + the ClinVar channel + the heal."""
 return (
  f"the diagnosis {row['code']} ({row['description'][:60]}) is the "
  f"{row['system']} system (the ICD-10-CM chapter {row['chapter']}: "
  f"{row['chapter_title']}); its rung is {row['rung']} "
  f"({row['rung_role']}); the rung's coherence "
  f"{rung_coherence:.6f} is the FIELD-CARRIED reading (the "
  f"LiveEarModel — a DECLARED MODEL READING, the wave-ear readback's own "
  f"coherence, COMPUTED from the readback's chapter/lane/frame (the declared LANE_FACTOR + the 7.83 Hz frame phase), never a measured tissue value); the ClinVar "
  f"channel's mean coherence {clinvar_coherence:.6f} is the genetic "
  f"decoherence of the SOURCED genome (the register's 7 PRIMARY rows' "
  f"37 genes) over a DECLARED sample of the ClinVar VCF "
  f"({CLINVAR_SAMPLE} variants); the diagnosis's coherence is the "
  f"TWO-FIELD COMPOSITE C_dx = (C_rung + C_clinvar)/2 = "
  f"({rung_coherence:.6f} + {clinvar_coherence:.6f})/2 (Law 3D-007 "
  f"clause 3: the arithmetic mean, not the product); the field's "
  f"COHERENCE-RESTORATION PROGRAM "
  f"(Law 195/206, C_echo = C + gamma*(C_target - C), gamma = 0.0118, "
  f"C_target = 0.95) is run for the session's {SESSION_CYCLES} cycles "
  f"-> the restored coherence {C_TARGET:.6f} + the heal delta; "
  f"the heal is the field's restoration; "
  f"the floor is never zero (Law 171); the verdict is [DECLARED]"
 )


def build_readout(codes: list[str] | None = None,
     calibration: dict | None = None,
     clinvar_limit: int = CLINVAR_SAMPLE) -> dict:
 """The readout for a list of codes (the default: one code per chapter —
 the register's chapter representatives)."""
 if codes is None:
  codes = _chapter_representatives()
 cal = calibration if calibration is not None else load_calibration()
 rows = [diagnosis_readout(c, calibration=cal, clinvar_limit=clinvar_limit)
   for c in codes]
 return {
  "id": "diagnoses_readout",
  "title": "the diagnosis readouts (the rung's coherence + the heal)",
  "n": len(rows),
  "n_refused": sum(1 for r in rows if r.get("refused")),
  "readouts": rows,
  "register_stats": register_stats(),
  "verdict": "[DECLARED]",
  "declaration": (
   "the readouts are the field's LIVE readings (the rung's "
   "coherence + the ClinVar genetic decoherence + the field's "
   "coherence-restoration program, Law 195/206); the rung's "
   "coherence is the LiveEarModel reading; the heal is the field's "
   "restoration; the floor is never zero "
   "(Law 171); the verdict is [DECLARED]"
  ),
 }


def _chapter_representatives() -> list[str]:
 """One representative code per chapter (the chapter's first code)."""
 from phibed.diagnoses.icd10cm import load_register
 seen: set[int] = set()
 out: list[str] = []
 for row in load_register():
  if row["chapter"] in seen:
   continue
  seen.add(row["chapter"])
  out.append(row["code"])
 return out


# ---------------------------------------------------------------------------
# THE ONE-SCAN VERDICT FACE (LC-06, DoD S2 deepening, T19)
#
# The SEALED one-scan law (``phibed/regen/coherence.py`` — the binding law
# + its dataset proof) is IMPORTED here and the verdict face COMPUTES
# through it: ``C_eff = C_deficit + (C_channel − φ⁻¹)·w(fold)``, never
# re-derived inline. The three quantities are the sealed module's own
# declared three (C_deficit = what needs rebuilding — the structure's
# existing readout C; C_channel = the session carry, the field's support;
# w(fold) = the fold's completed work fraction — the work it has SPENT).
# Every absence is SPOKEN (the channel, the fold's evidence), never a
# silent zero, never an invented fact (Law 171).
# ---------------------------------------------------------------------------
#: THE BINDING LAW (the sealed one-scan's own words, the contract verbatim).
ONE_SCAN_LAW = (
 "C_eff = C_deficit + (C_channel − φ⁻¹)·w(fold) — the effective "
 "coherence is deficit + channel-over-ground × fold-weight, computed "
 "through phibed.regen.coherence.effective_coherence (the sealed one-scan "
 "law + its dataset proof), never re-derived inline")

#: The structure -> regen organ map (DECLARED: the atlas address book's
#: names -> the regen estate's ``regen_organs.CATALOG`` keys; the session
#: chain's fold records — the cassette/watch receipts — are keyed by the
#: regen organ). An unmapped structure SPEAKS the absence.
STRUCTURE_ORGAN: dict[str, str] = {
 "heart": "heart",
 "left lung": "lung", "right lung": "lung",
 "brain": "brain", "cerebellum": "brain",
 "skin": "skin", "kidney": "kidney",
 "stomach": "stomach", "spleen": "spleen",
 "pancreas": "pancreas", "caudate lobe of liver": "liver",
 "femur": "femur", "gingiva": "gingiva",
 "central canal of spinal cord": "spinal_cord",
 "left testis": "testis", "right testis": "testis",
 "prostate": "prostate",
 "corpus cavernosum of penis": "corpus_cavernosum",
}

#: The verdict vocabulary — the SEALED law's three verdicts, reconciled to
#: the bare lane names (each rule carries its threshold law; T10's
#: disjointness: the bare one-scan verdicts vs the campaign's provenance
#: codes — ``[DECLARED]`` & co — stay disjoint families).
VERDICT_VOCABULARY: tuple[dict, ...] = (
 {"verdict": "NEEDS FOLD",
  "rule": ("the fold's completed work w < 1 (deficit-driven: the deficit "
           "is structural; run the cassette)"),
  "law": ("the sealed one-scan verdict (phibed/regen/coherence.py::"
          "verdict); the fold's spent-work law — w is the fold's "
          "COMPLETED work fraction, not its dispatch")},
 {"verdict": "CHANNEL LOW",
  "rule": ("the channel C_channel < CHANNEL_PREPARED = C_target − 5e-3 "
           "(the honest landing band — the saturating climb never reaches "
           "C_target exactly in finite cycles): prepare the field first"),
  "law": ("Law 206 (the constructive progression, gamma = 0.0118, "
          "C_target = 0.95) + the sealed CHANNEL_PREPARED landing band "
          "(phibed/regen/coherence.py::verdict)")},
 {"verdict": "RECONSTRUCTED",
  "rule": ("the fold complete (w >= 1) AND the channel at/above the "
           "prepared band — the owner's equality: at 95 % coherence the "
           "organ reads fully reconstructed"),
  "law": ("Law 195/206 + the sealed one-scan's dataset proof "
          "(reconstruction_demo: equality_proven)")},
)


def _require_sealed_verdict_stems() -> None:
 """The sealed-law drift guard, RAISED at import (house discipline).

 A bare ``assert`` is strippable under ``python -O`` — the module would
 then import silently with a drifted sealed verdict, exactly the silent
 drift the face forbids. A raised guard cannot be optimized away.
 """
 probes = ((0.0, C_TARGET, "NEEDS FOLD"),
     (0.5, PHI_INV, "CHANNEL LOW"),
     (1.0, C_TARGET, "RECONSTRUCTED"))
 for w, ch, stem in probes:
  eff = _COH.effective_coherence(0.84, ch, w)
  full = _COH.verdict(eff, ch, w)
  if full.split(" (")[0] != stem:
   raise ImportError(
    f"the sealed one-scan verdict drifted: expected stem {stem!r}, "
    f"got {full!r} — the verdict face speaks the sealed law's "
    "vocabulary, never a silent drift (Law 171)")


_require_sealed_verdict_stems()


def fold_sense() -> dict:
 """The fold's DECLARED sense — the symbiosis feed's ``foundry`` row.

 The seam (the T02 harvest's diagnos–symbiosis pair, closed at code
 level): the verdict face IMPORTS the symbiosis face and consumes the
 feed's foundry row as the fold's declared sense. T15's feed rows are
 DECLARATIONS — consumed as declarations (cited, drift-guarded), never
 turned into runtime calls.
 """
 from phibed import symbiosis as _sym
 row = _sym.INSTRUMENT_FEED.get("foundry")
 if row is None:
  raise ImportError(
   "the symbiosis feed drifted: the foundry row (the fold's declared "
   "sense) is absent — the one-scan verdict face consumes the feed's "
   "declarations, never an invented sense (Law 171)")
 return {"instrument": "foundry", "techniques": list(row["techniques"]),
  "targets": list(row["targets"]),
  "law": ("T15's feed rows are DECLARATIONS — the one-scan verdict face "
   "consumes the foundry row as the fold's declared sense (the "
   "regrowth cast / the spiral fold), never a runtime call")}


def binding_law_spoken(proof: dict) -> str:
 """The binding-law citation (names the sealed function + its proof)."""
 return (f"{ONE_SCAN_LAW}; the sealed law's dataset proof "
  f"(reconstruction_demo): equality_proven="
  f"{proof.get('equality_proven')} at C_target = {C_TARGET} "
  "(the owner's equality, measured)")


def _fold_spoken(face: dict, w: float) -> tuple[str, str]:
 """The fold weight's spoken face (absent is spoken, never silent)."""
 cas = face.get("cassette")
 if face.get("evidence") == "regen-watch":
  src = (f"the regen-watch receipt seq {face.get('seq')} (the overseer's "
   f"witnessed fold-work fraction, {face.get('n_beats')} beats)")
  return (f"w_fold = {w:.6f} — the fold's SPENT work as the regen watch "
   "witnessed it", src)
 if cas:
  src = (f"the regen-cassette receipt seq {face.get('seq')} (the fold's "
   f"work ORDER laid: {cas.get('n_lots')} lots, "
   f"Σ {cas.get('lots_sum_g')} g, cascade {cas.get('cascade_hours')} h)")
  return ("the fold's work order is LAID — no fold spend is witnessed "
   "yet; w_fold = 0.0 SPOKEN (the fold's completed work is what it "
   "has SPENT — the sealed one-scan law's own honesty; a dispatch is "
   "not a spend)", src)
 return ("no cassette laid and no watch witnessed for this organ in the "
  "session record (the fold's evidence is ABSENT, spoken, Law 171) — "
  "w_fold = 0.0, never a silent zero",
  "no fold evidence in the session record")


#: The distinct unmapped-organ face (the review's Minor 2): a structure
#: outside the DECLARED ``STRUCTURE_ORGAN`` map NAMES its own absence —
#: never the generic no-evidence speech (which absence is which).
UNMAPPED_SPOKEN = (
 "this structure is not yet mapped to a regen organ — its fold face is "
 "ABSENT-spoken (Law 171); the DECLARED structure->regen-organ map "
 "(readout.STRUCTURE_ORGAN) carries no row for it")
UNMAPPED_SOURCE = (
 "no regen-organ mapping (the DECLARED map has no row for this "
 "structure)")


def structure_verdict(*, structure: str, c_deficit: float,
   deficit_source: str, c_channel: float, channel_carried: bool,
   fold_face: dict | None, proof: dict) -> dict:
 """ONE structure's one-scan verdict row (the ADDITIVE keys).

 c_eff is computed THROUGH the sealed law (import, call, cite — never
 inline); the verdict is the sealed verdict's, reconciled to the bare
 lane name with the sealed full string carried as ``verdict_rule``; the
 channel and the fold weight are SPOKEN (every absence spoken), and the
 inputs are rounded to the sealed law's own grain BEFORE the call so the
 row's identity holds exactly.
 """
 deficit = round(float(c_deficit), 9)
 channel = round(float(c_channel), 9)
 face = fold_face or {}
 w = round(min(max(float(face.get("w", 0.0)), 0.0), 1.0), 9)
 eff = _COH.effective_coherence(deficit, channel, w)
 full = _COH.verdict(eff, channel, w)
 bare = full.split(" (")[0]
 if channel_carried:
  channel_spoken = (
   f"the channel is the session's CARRIED coherence {channel:.6f} "
   "(the field carry restored the maintained state, Law 195)")
 else:
  channel_spoken = (
   f"the channel is the phi-ground {PHI_INV:.10f} — the carry has not "
   "restored a maintained field (a fresh session): the channel is "
   "ABSENT-spoken (Law 171, the floor is never zero) — the verdict is "
   "CHANNEL LOW (prepare the field first)")
 # the distinct unmapped-organ face (the review's Minor 2): a structure
 # outside the DECLARED map NAMES its own absence — a distinct spoken
 # line + the marker, never the generic no-evidence speech.
 organ = STRUCTURE_ORGAN.get(structure)
 if organ is None:
  unmapped = True
  w_spoken, w_source = UNMAPPED_SPOKEN, UNMAPPED_SOURCE
 else:
  unmapped = False
  w_spoken, w_source = _fold_spoken(face, w)
 return {
  "structure": structure,
  "organ": organ,
  "unmapped_to_regen_organ": unmapped,
  "c_deficit": deficit, "deficit_source": deficit_source,
  "c_channel": channel, "channel_spoken": channel_spoken,
  "w_fold": w, "w_source": w_source, "w_spoken": w_spoken,
  "c_eff": eff, "verdict": bare, "verdict_rule": full,
  "binding_law": binding_law_spoken(proof),
  "cassette": face.get("cassette"),
 }


def main() -> int:
 """The CLI: ``python -m phibed.diagnoses.readout`` — the register's stats
 + one readout per chapter (green)."""
 s = register_stats()
 print("=" * 78)
 print("PHI-BED DIAGNOSES REGISTER — the readout")
 print("=" * 78)
 print(f"register: {s['n_codes']} codes, {s['n_chapters']} chapters, "
   f"{s['n_systems']} systems")
 print(f" version: {s['version']}")
 print(f" source: {s['source']}")
 print(f" sha256: {s['sha256']}")
 cal = load_calibration()
 print(f"calibration: {'present' if cal else 'absent (the declared baseline)'}")
 reps = _chapter_representatives()
 print(f"\nreadouts: {len(reps)} chapter representatives")
 for code in reps:
  r = diagnosis_readout(code, calibration=cal)
  if r.get("refused"):
   print(f" {code:<10} REFUSED: {r['refusal_reason']}")
   continue
  print(f" {r['code']:<10} ch{r['chapter']:>2} {r['system']:<16} "
    f"rung {r['rung']} C_rung {r['rung_coherence']:.6f} "
    f"C_cv {r['clinvar_coherence']:.6f} "
    f"C_dx {r['coherence']:.6f} heal {r['heal_delta']:+.6f} "
    f"baseline {r['baseline']:.6f} ({r['baseline_source']})")
 print(f"\nverdict: [DECLARED] — the heal is the field's restoration "
   f"— the floor is never zero (Law 171)")
 return 0


if __name__ == "__main__": # pragma: no cover
 raise SystemExit(main())
