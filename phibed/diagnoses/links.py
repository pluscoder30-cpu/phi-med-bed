# -*- coding: utf-8 -*-
"""
phibed/diagnoses/links.py — the DIAGNOSIS <-> GENOME LINK (the PHI-BED campaign).

The ClinVar variant (the gene + the CLNSIG) -> the diagnoses:

 the gene's variants -> the register's rows (the gene<->rung pairs)
 the ClinVar CLNSIG -> the coherence (the pathogenic -> the decoherence;
          the benign -> the coherence)
 the ClinVar disease -> the ICD-10-CM candidate code(s) (the declared
       name matcher over the register's descriptions)

The gene<->rung rows (the sourced genome)
----------------------------------------
The register's 7 PRIMARY rows (``phibed/register/dna_register.py``: the 13
FREQUENCY_SIGNATURES + the 5 MASTER_KEY_CLASSES + the 528-shift pairs) carry
the sourced genes. Each row's rung is the ``nearest_rung`` of its target
frequency (``phibed/register/helix.py``) — the same reading the ``genome_map``
carries (a target below 528 Hz reads a NEGATIVE rung: the self-similar octave
below the 10 body rungs, Law 184; declared, never clamped).

The CLNSIG -> the coherence
--------------------------
The ClinVar CLNSIG term is scored by the DECLARED ordinal map
(``phibed/datasets/features.py::CLNSIG_SCORES``: Pathogenic 1.0 · Benign 0.0 ·
Uncertain 0.5) and coupled by the DECLARED saturating map
(``phibed/datasets/coupling.py``'s ``clinvar`` lane, rung 6 — the immune
response):

 C = C_crit + (1 - C_crit) * g(pathogenicity), g = phi^-1 + (1-phi^-1)*u,
 u = K/(K+pathogenicity) (the coherence FALLS with the pathogenicity)

A pathogenic variant (score 1.0) reads the decoherence (C ~ 0.8887); a benign
variant (score 0.0) reads the coupling's ceiling (C = 1.0). The floor is
never zero (Law 171).

The ClinVar disease -> the ICD-10-CM code
-----------------------------------------
The ClinVar ``CLNDN`` (the preferred disease name) is matched against the
register's descriptions by a DECLARED token matcher (the EXACT-token overlap
with the FULL-coverage rule; Law 190's squared projection ranks the
candidates). The
matcher is the classical degenerate reading of Law 190 (recognition =
coherence matching): the name's tokens -> the register's description tokens.
The matcher is a DECLARED name correspondence whose standing is the sealed
register — a name with no match is reported as ``unmapped`` (absent is
spoken, Law 171), never an invented code. The ``CLNDN`` is a multi-value
field (the ``|`` /
``,`` delimited values, e.g. ``Osteogenesis_imperfecta|not_provided``); the
matcher reads each non-sentinel part (the sentinels ``not_provided`` /
``not_specified`` / the blank are the absent names). The coverage is reported
in the readout + the report.

The honesty
-----------
The ClinVar VCF is the NCBI's public-domain register (the 2026-11-08 release;
4,620,536 variants). The gene <-> rung rows are the SOURCED genome (7 rows);
the FULL genome's link is the PREDICTED self-similar extension (Law 184). The
coherence is the field's DECLARED coupling. The floor is never zero (Law 171).
"""
from __future__ import annotations

import gzip
import re
from functools import lru_cache

from phibed import C_CRIT, PHI_INV
from phibed.datasets.coupling import COUPLING, coupled_coherence
from phibed.datasets.features import clnsig_score, parse_clnsig
from phibed.datasets.registry import get_dataset
from phibed.register.helix import nearest_rung
from phibed.register.dna_register import build_sourced_register

#: The ClinVar lane's coupling spec (rung 6 — the immune response).
_CLINVAR_SPEC = COUPLING["clinvar"]

#: The CLNSIG terms that read the DECOHERENCE (the pathogenicity > 0.5).
_PATHOGENIC_TERMS = {"Pathogenic", "Likely_pathogenic"}

#: The token matcher's stopwords (the non-discriminative tokens).
_STOPWORDS = {
 "the", "and", "for", "with", "without", "unspecified", "other", "of",
 "in", "on", "at", "to", "by", "as", "is", "are", "or", "not", "no",
 "unspecified", "specified", "category", "condition", "disease",
 "disorder", "syndrome", "due", "following", "complication", "initial",
 "encounter", "subsequent", "sequela", "active", "chronic", "acute",
}

#: The token matcher's maximum candidate codes returned.
_TOP_N = 5

#: The CLNDN sentinel values (the absent/unspecified disease names; the VCF's
#: ``not_provided`` / ``not_specified`` / the blank). A CLNDN carrying only
#: the sentinels is ``no_disease_name`` (never an invented code).
CLNDN_SENTINELS = ("", "not_provided", "not_specified")


# ---------------------------------------------------------------------------
# The ClinVar INFO parsers
# ---------------------------------------------------------------------------
def parse_geneinfo(info: str) -> list[str]:
 """The gene symbols from a VCF INFO's ``GENEINFO`` (``""`` when absent).

 ``GENEINFO`` is ``gene_symbol:gene_id`` pairs delimited by ``|``
 (e.g. ``BRCA1:672`` or ``JUN:3725|LOC129930620:129930620``).
 """
 if not info or "GENEINFO=" not in info:
  return []
 for field in str(info).split(";"):
  if field.startswith("GENEINFO="):
   raw = field[len("GENEINFO="):]
   return [p.split(":")[0].strip().upper()
     for p in raw.split("|") if p.strip()]
 return []


def parse_clndn(info: str) -> str:
 """The ClinVar preferred disease name from a VCF INFO's ``CLNDN``."""
 if not info or "CLNDN=" not in info:
  return ""
 for field in str(info).split(";"):
  if field.startswith("CLNDN="):
   return field[len("CLNDN="):].strip()
 return ""


def clndn_parts(clndn: str) -> list[str]:
 """The CLNDN's non-sentinel parts (the ``|`` / ``,`` split).

 The ClinVar ``CLNDN`` is a multi-value field: the values are delimited by
 ``|`` or ``,`` (e.g. ``Osteogenesis_imperfecta|not_provided``). The
 matcher reads each non-sentinel part (the sentinels are the absent names).
 """
 return [p.strip() for p in re.split(r"[|,]", str(clndn or ""))
   if p.strip() not in CLNDN_SENTINELS]


# ---------------------------------------------------------------------------
# The gene <-> rung rows (the sourced genome)
# ---------------------------------------------------------------------------
@lru_cache(maxsize=1)
def gene_index() -> dict[str, list[dict]]:
 """The gene symbol -> the register's rows (the gene<->rung pairs).

 Every row carries the sourced key, the target frequency, the genes, the
 pathway, the condition, the source, the rung (the ``nearest_rung`` of the
 target), the rung's exact ladder frequency + role, and the 528-shift pair.
 """
 reg = build_sourced_register()
 idx: dict[str, list[dict]] = {}
 for row in reg.rows:
  rung = nearest_rung(row["target_hz"])
  entry = {
   "key": row["key"],
   "target_hz": row["target_hz"],
   "genes": list(row["genes"]),
   "pathway": row["pathway"],
   "condition": row["condition"],
   "source": row["source"],
   "rung": rung,
   "rung_role": _rung_role(rung),
   "pair": list(row["pair"]),
  }
  for gene in row["genes"]:
   idx.setdefault(gene.upper(), []).append(entry)
 return idx


def _rung_role(rung: int) -> str:
 """The rung's role (the COMPENDIUM_LADDER's role; the octave declaration
 for a rung outside the 10 body rungs)."""
 from phibed.register.gene_tables import COMPENDIUM_LADDER
 if 0 <= rung < len(COMPENDIUM_LADDER):
  return str(COMPENDIUM_LADDER[rung]["role"])
 return (f"the self-similar octave (Law 184; rung {rung} outside the 10 "
   f"body rungs 0..9)")


def register_genes() -> list[str]:
 """The sourced genome's gene symbols (the register's 7 PRIMARY rows)."""
 return sorted(gene_index())


# ---------------------------------------------------------------------------
# The ICD-10-CM name matcher (the DECLARED token matcher)
# ---------------------------------------------------------------------------
def _normalize_token(token: str) -> str:
 """The lowercase alphanumeric token (the ``_`` -> the space; the punct
 stripped)."""
 return re.sub(r"[^a-z0-9]", "", token.lower())


def tokenize(text: str) -> list[str]:
 """The matcher's tokens: the normalized, the stopwords dropped, the short
 tokens dropped (the EXACT tokens — no stemming; the matcher is a DECLARED
 name correspondence)."""
 out: list[str] = []
 for raw in str(text).replace("_", " ").replace("-", " ").split():
  tok = _normalize_token(raw)
  if len(tok) < 3 or tok in _STOPWORDS:
   continue
  out.append(tok)
 return out


@lru_cache(maxsize=1)
def icd_index() -> dict[str, list[str]]:
 """The token -> the candidate codes index over the register's descriptions
 (the FULL index; Law 190's squared projection is applied at the match)."""
 from phibed.diagnoses.icd10cm import load_register
 postings: dict[str, list[str]] = {}
 for row in load_register():
  for tok in set(tokenize(row["description"])):
   postings.setdefault(tok, []).append(row["code"])
 return postings


@lru_cache(maxsize=1)
def icd_doc_tokens() -> dict[str, set[str]]:
 """The code -> the description's token set (the STORED pattern, Law 190)."""
 from phibed.diagnoses.icd10cm import load_register
 return {row["code"]: set(tokenize(row["description"]))
   for row in load_register()}


def recognition_score(name_tokens: set[str], desc_tokens: set[str]) -> float:
 """Law 190's κ→0 recognition: ``⟨input|stored⟩²`` on the binary token
 vectors — the squared cosine ``|∩|² / (|input|·|stored|)``.

 Law 190: ``recognition_phi(κ) = ⟨input|stored⟩²·(1 + κ(φ−1)(1−C))``; the
 classical similarity is the κ→0 limit, which is the squared projection.
 The IDF weight the build carried is not that limit, so the law's own
 projection replaces it.
 """
 if not name_tokens or not desc_tokens:
  return 0.0
 inter = len(name_tokens & desc_tokens)
 return float(inter * inter) / (len(name_tokens) * len(desc_tokens))


@lru_cache(maxsize=1)
def icd_idf() -> dict[str, float]:
 """The token's inverse document frequency — the DECLARED classical
 reference (the pre-Law-190 weighting), carried for the report. The matcher
 scores by ``recognition_score`` (Law 190's κ→0 projection), not by this.
 """
 import math
 from phibed.diagnoses.icd10cm import load_register
 n = len(load_register())
 return {tok: math.log(n / len(codes))
   for tok, codes in icd_index().items()}


def match_diagnosis(name: str, top_n: int = _TOP_N,
     min_coverage: float = 1.0) -> list[dict]:
 """The ICD-10-CM candidate codes for a disease name (the DECLARED matcher).

 The matcher is the classical degenerate reading of Law 190 (recognition =
 coherence matching): the name's tokens -> the register's description
 tokens. The matcher scores the candidate codes by Law 190's κ→0
 recognition — the squared projection ``⟨input|stored⟩²`` of the name's
 token vector on the description's. ``min_coverage`` is the minimum
 fraction of the name's tokens a candidate must carry: the default ``1.0``
 is the FULL-coverage rule (a candidate must carry EVERY token — a partial
 match is not a diagnosis, never an invented code); a lower value (e.g.
 ``0.5``) admits the partial candidates (the report carries both rates).
 The top ``top_n`` are returned with the score + the matched tokens. An
 empty name or a name with no candidate at the coverage returns ``[]``
 (unmapped; absent is spoken, Law 171).
 """
 import math
 from phibed.diagnoses.icd10cm import load_register
 toks = tokenize(name)
 if not toks:
  return []
 index = icd_index()
 docs = icd_doc_tokens()
 name_set = set(toks)
 matched: dict[str, set[str]] = {}
 for tok in toks:
  for code in index.get(tok, ()):
   matched.setdefault(code, set()).add(tok)
 # the coverage is over the name's DISTINCT tokens (``matched[code]`` is a
 # set()): a name with a repeated token can otherwise never reach full
 # coverage (the reviewer's latent finding).
 need = max(1, int(math.ceil(float(min_coverage) * len(name_set))))
 hits = {code for code, toks_seen in matched.items()
   if len(toks_seen) >= need}
 if not hits:
  return []
 # Law 190's κ→0 recognition: the squared projection of the name's token
 # vector on the description's (the stored coherence pattern).
 scores = {code: recognition_score(name_set, docs.get(code, set()))
    for code in hits}
 by_code = {row["code"]: row for row in load_register()}
 ranked = sorted(hits, key=lambda c: (-scores[c], c))
 out: list[dict] = []
 for code in ranked[: max(int(top_n), 0)]:
  row = by_code[code]
  out.append({
   "code": row["code"],
   "description": row["description"],
   "chapter": row["chapter"],
   "chapter_title": row["chapter_title"],
   "system": row["system"],
   "rung": row["rung"],
   "score": float(scores[code]),
   # the coverage is over the name's DISTINCT tokens (the same
   # denominator as the coverage gate above).
   "coverage": len(matched[code]) / len(name_set),
   "matched_tokens": sorted(matched[code]),
  })
 return out


# ---------------------------------------------------------------------------
# The variant link
# ---------------------------------------------------------------------------
def variant_link(sample) -> dict:
 """The diagnosis <-> genome link for one ClinVar variant.

 The ``sample`` is a ``phibed.datasets.loaders.Sample`` (the ClinVar VCF's
 metadata: ``info`` with the ``GENEINFO`` / ``CLNSIG`` / ``CLNDN``). The
 link carries the gene symbols, the CLNSIG, the pathogenicity, the coupled
 coherence, the register's gene<->rung rows, the rungs, and the ICD-10-CM
 candidate codes.
 """
 info = str(getattr(sample, "metadata", {}).get("info", ""))
 genes = parse_geneinfo(info)
 clnsig = parse_clnsig(info)
 clndn = parse_clndn(info)
 score = clnsig_score(clnsig)
 coherence = float(coupled_coherence(
  "clinvar", {"pathogenicity_score": score}))
 rows: list[dict] = []
 seen_rows: set[str] = set()
 rungs: list[int] = []
 for gene in genes:
  for row in gene_index().get(gene.upper(), []):
   if row["key"] in seen_rows:
    continue
   seen_rows.add(row["key"])
   rows.append(row)
   rungs.append(int(row["rung"]))
 parts = clndn_parts(clndn)
 icd: list[dict] = []
 seen_codes: set[str] = set()
 for part in parts:
  for cand in match_diagnosis(part):
   if cand["code"] not in seen_codes:
    seen_codes.add(cand["code"])
    icd.append(cand)
 return {
  "id": getattr(sample, "id", None),
  "chrom": getattr(sample, "metadata", {}).get("chrom"),
  "pos": getattr(sample, "metadata", {}).get("pos"),
  "genes": genes,
  "clnsig": clnsig,
  "pathogenicity_score": float(score),
  "disease_name": clndn,
  "coherence": coherence,
  "register_rows": rows,
  "rungs": rungs,
  "icd10cm": icd,
  "icd_match": ("matched" if icd else
      "unmapped" if parts else "no_disease_name"),
  "lane": {
   "lane": _CLINVAR_SPEC.lane,
   "rung": _CLINVAR_SPEC.rung,
   "rung_role": _CLINVAR_SPEC.rung_role,
   "feature": _CLINVAR_SPEC.feature,
   "half_scale": _CLINVAR_SPEC.half_scale,
   "direction": _CLINVAR_SPEC.direction,
  },
  "law": ("Law 195 (life = coherence maintenance) / Law 206 (the "
    "saturating coupling); the gene<->rung pairs are the sourced "
    "genome (gene_tables.py)"),
  "floor": float(coupled_coherence("clinvar", {"pathogenicity_score": 1.0})),
 }


def link_for_gene(gene: str, limit: int = 50) -> dict:
 """The register's gene<->rung rows + the ClinVar link for one gene.

 Streams the ClinVar VCF (the declared limit) and links every variant whose
 ``GENEINFO`` carries the gene. The aggregate carries the n, the CLNSIG
 distribution, the mean pathogenicity, the mean coherence, and the preview.
 """
 target = str(gene).upper()
 rows = gene_index().get(target, [])
 variants: list[dict] = []
 clnsig_counts: dict[str, int] = {}
 scores: list[float] = []
 cohs: list[float] = []
 for sample in _iter_clinvar():
  info = str(sample.metadata.get("info", ""))
  genes = parse_geneinfo(info)
  if target not in [g.upper() for g in genes]:
   continue
  link = variant_link(sample)
  variants.append({
   "id": link["id"], "chrom": link["chrom"], "pos": link["pos"],
   "clnsig": link["clnsig"],
   "pathogenicity_score": link["pathogenicity_score"],
   "disease_name": link["disease_name"],
   "coherence": link["coherence"],
   "icd_match": link["icd_match"],
   "icd10cm": link["icd10cm"],
  })
  clnsig_counts[link["clnsig"]] = clnsig_counts.get(link["clnsig"], 0) + 1
  scores.append(link["pathogenicity_score"])
  cohs.append(link["coherence"])
  if len(variants) >= int(limit):
   break
 mean = (sum(scores) / len(scores)) if scores else None
 return {
  "gene": target,
  "register_rows": rows,
  "rungs": sorted({int(r["rung"]) for r in rows}),
  "n_variants": len(variants),
  "clnsig_distribution": dict(sorted(clnsig_counts.items())),
  "mean_pathogenicity": mean,
  "mean_coherence": (sum(cohs) / len(cohs)) if cohs else None,
  "variants": variants,
  "limit": int(limit),
 }


def _clinvar_path():
 """The ClinVar VCF's path (the registry's declared path)."""
 return get_dataset("clinvar")["path"]


def _iter_clinvar(limit: int | None = None):
 """Stream the ClinVar VCF's samples (the manual reader; the lazy loader's
 ``iter_samples`` re-parses the 4.6M count first — the direct stream is one
 pass). Yields ``Sample``-like objects (the metadata + the id)."""
 from phibed.datasets.loaders import Sample
 path = _clinvar_path()
 opener = gzip.open if str(path).endswith(".gz") else open
 n = 0
 with opener(path, "rt", encoding="utf-8") as fh:
  for line in fh:
   if line.startswith("#"):
    continue
   fields = line.rstrip("\n").split("\t")
   if len(fields) < 8:
    continue
   yield Sample(
    id=f"{fields[0]}:{fields[1]}:{fields[3]}:{fields[4]}",
    index=n, path=None, fs=None, n_samples=1, n_channels=1,
    channels=("VARIANT",),
    metadata={"chrom": fields[0], "pos": int(fields[1]),
       "id": fields[2], "ref": fields[3], "alt": fields[4],
       "qual": fields[5], "filter": fields[6],
       "info": fields[7]})
   n += 1
   if limit is not None and n >= int(limit):
    return


def link_clinvar(limit: int | None = 200000, gene_filter: list[str] | None = None,
     with_icd: bool = True) -> dict:
 """The FULL ClinVar link (the declared sample): every variant's gene ->
 the register's rows + the CLNSIG -> the coherence + the ICD-10-CM match.

 The ``limit`` is the DECLARED sample size (the full 4.6M-variant link is
 the predicted extension; the report carries the sample + the coverage).
 ``gene_filter`` restricts the link to the genes (the uppercase symbols).
 """
 wanted = ({g.upper() for g in gene_filter} if gene_filter else None)
 idx = gene_index()
 n = 0
 n_gene = 0
 n_pathogenic = 0
 n_benign = 0
 clnsig_counts: dict[str, int] = {}
 gene_counts: dict[str, int] = {}
 icd_matched = 0
 icd_partial = 0
 icd_named = 0
 scores: list[float] = []
 cohs: list[float] = []
 preview: list[dict] = []
 for sample in _iter_clinvar(limit=limit):
  n += 1
  info = str(sample.metadata.get("info", ""))
  genes = parse_geneinfo(info)
  if wanted is not None:
   genes = [g for g in genes if g.upper() in wanted]
   if not genes:
    continue
  hit = [g for g in genes if g.upper() in idx]
  if not hit:
   continue
  n_gene += 1
  for g in hit:
   gene_counts[g] = gene_counts.get(g, 0) + 1
  link = variant_link(sample)
  clnsig = link["clnsig"]
  clnsig_counts[clnsig] = clnsig_counts.get(clnsig, 0) + 1
  if clnsig in _PATHOGENIC_TERMS:
   n_pathogenic += 1
  elif clnsig == "Benign":
   n_benign += 1
  scores.append(link["pathogenicity_score"])
  cohs.append(link["coherence"])
  parts = clndn_parts(link["disease_name"])
  if parts:
   icd_named += 1
   if link["icd10cm"]:
    icd_matched += 1
   elif any(match_diagnosis(p, min_coverage=0.5) for p in parts):
    icd_partial += 1
  if len(preview) < 20:
   preview.append({
    "id": link["id"], "genes": link["genes"],
    "clnsig": link["clnsig"],
    "pathogenicity_score": link["pathogenicity_score"],
    "disease_name": link["disease_name"],
    "coherence": link["coherence"],
    "rungs": link["rungs"],
    "icd_match": link["icd_match"],
    "icd10cm": link["icd10cm"][:3],
   })
 return {
  "n_scanned": n,
  "n_gene_linked": n_gene,
  "n_pathogenic": n_pathogenic,
  "n_benign": n_benign,
  "clnsig_distribution": dict(sorted(clnsig_counts.items())),
  "gene_counts": dict(sorted(gene_counts.items())),
  "mean_pathogenicity": (sum(scores) / len(scores)) if scores else None,
  "mean_coherence": (sum(cohs) / len(cohs)) if cohs else None,
  "icd_named": icd_named,
  "icd_matched": icd_matched,
  "icd_partial": icd_partial,
  "icd_coverage": (icd_matched / icd_named) if icd_named else 0.0,
  "icd_partial_coverage": (icd_partial / icd_named) if icd_named else 0.0,
  "preview": preview,
  "limit": limit,
  "law": ("Law 195 (life = coherence maintenance) / Law 206 (the "
    "saturating coupling); the gene<->rung pairs are the sourced "
    "genome (gene_tables.py)"),
 }


def declaration() -> str:
 """The honesty: the sourced genome's scope + the coupling + the matcher."""
 return (
  "the gene<->rung rows are the SOURCED genome — the register's 7 PRIMARY "
  "rows (drawn from the 13 FREQUENCY_SIGNATURES + the 5 "
  "MASTER_KEY_CLASSES + the 528-shift pairs, gene_tables.py); the FULL "
  "human genome's link is the PREDICTED self-similar extension (Law 184; "
  "the octaves) — the corpus does not carry the full mapping; "
  "the ClinVar CLNSIG is scored by the DECLARED ordinal map "
  "(features.py::CLNSIG_SCORES) and coupled by the DECLARED saturating "
  "map (coupling.py's clinvar lane, rung 6 — the immune response): "
  "C = C_crit + (1 - C_crit)*g(pathogenicity), g = phi^-1 + "
  "(1-phi^-1)*u, u = K/(K+pathogenicity) — the coherence FALLS with the "
  "pathogenicity (the pathogenic -> the decoherence; the benign -> the "
  "coupling's ceiling); the ClinVar disease name -> the ICD-10-CM code "
  "is a DECLARED token matcher over the register's descriptions (the "
  "classical degenerate reading of Law 190 — recognition = coherence "
  "matching; the EXACT-token overlap with the FULL-coverage rule — a "
  "candidate must carry every name token; Law 190's squared projection "
  "``<<input|stored>>^2`` ranks the candidates — the classical (kappa->0) "
  "limit of the phi-recognition); the CLNDN is a multi-value field (the "
  "``|`` / ``,`` "
  "delimited values) and each non-sentinel part is matched (the "
  "sentinels not_provided / not_specified / the blank are the absent "
  "names) — a DECLARED name correspondence whose standing is the "
  "sealed register; an unmatched name is reported as "
  "unmapped (absent is spoken, Law 171); the floor is never zero "
  "(Law 171); the coherence is the field's DECLARED coupling "
  "[DECLARED]"
 )


if __name__ == "__main__": # pragma: no cover
 print(f"register genes: {len(register_genes())}")
 print(f"gene index: {len(gene_index())} genes")
 for gene in ("BRCA1", "ALPL", "TNF"):
  rows = gene_index().get(gene, [])
  print(f" {gene}: {[(r['key'], r['rung']) for r in rows]}")
 print(f"icd index: {len(icd_index())} tokens")
 for name in ("Hypophosphatasia", "Retinitis_pigmentosa", "Breast_neoplasm"):
  print(f" {name}: {[c['code'] for c in match_diagnosis(name)]}")
