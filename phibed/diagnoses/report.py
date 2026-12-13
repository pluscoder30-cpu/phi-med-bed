# -*- coding: utf-8 -*-
"""
phibed/diagnoses/report.py — the DIAGNOSES REPORT (the markdown).

Writes ``17_PHI_BED_CAMPAIGN/DIAGNOSES_REPORT.md``: the register's stats (the
codes / the chapters / the systems / the rungs), the chapter -> system -> rung
map (the DECLARED basis), the diagnosis <-> genome links (the genes + the
ClinVar variants + the CLNSIG distribution + the ICD-10-CM coverage), the
readouts (the per-chapter coherences + the heal deltas), and the HONEST
verdict on the coverage + the gaps.

The honesty: every number carries its source + verdict; the ICD-10-CM is a
classification (a billing nomenclature); the chapter -> rung correspondence is
DECLARED and its standing is the sealed register; the coherence is the field's
LIVE reading; the heal is the field's restoration; the floor is never zero
(Law 171).
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from phibed.diagnoses.icd10cm import (
 CHAPTERS, CHAPTER_INDEX, ICD10CM_COUNT, ICD10CM_SHA256, ICD10CM_SOURCE,
 ICD10CM_URL, ICD10CM_VERSION, declaration as register_declaration, stats)
from phibed.diagnoses.links import (
 declaration as links_declaration, gene_index, link_clinvar,
 register_genes)
from phibed.diagnoses.readout import (
 CHAPTER_CALIBRATION, CLINVAR_SAMPLE, build_readout, load_calibration)

#: The campaign root (phibed/diagnoses/report.py -> 17_PHI_BED_CAMPAIGN).
_CAMPAIGN = Path(__file__).resolve().parents[2]

#: The report path (the task's deliverable).
REPORT_PATH = _CAMPAIGN / "DIAGNOSES_REPORT.md"

#: The DECLARED ClinVar link sample (the report's link lane). The ClinVar
#: VCF is chromosome-sorted; a 1M sample spans ~10 chromosomes (10 of the 37
#: sourced genes) — the full 4.6M-variant link is the predicted extension.
LINK_SAMPLE = 1000000


def _fmt(value, digits=6) -> str:
 if value is None:
  return "absent"
 if isinstance(value, float):
  return f"{value:.{digits}f}"
 return str(value)


def _markdown_table(headers: list[str], rows: list[list[str]]) -> str:
 out = ["| " + " | ".join(headers) + " |",
   "|" + "|".join("---" for _ in headers) + "|"]
 for row in rows:
  out.append("| " + " | ".join(str(c) for c in row) + " |")
 return "\n".join(out)


def build_report(link_results: dict | None = None,
     readouts: dict | None = None) -> str:
 """The markdown report (the register + the links + the readouts + the
 honest verdict)."""
 now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
 s = stats()
 lines: list[str] = []
 add = lines.append

 add("# PHI-BED DIAGNOSES REPORT")
 add("")
 add(f"**Status:** the diagnoses lane's stats() report · {now} · the verdict "
  f"**[DECLARED]**")
 add("**Lane:** `phibed/diagnoses/` — the ICD-10-CM register + the "
  "diagnosis<->genome link + the readout + the calibration + the report")
 add("**Governing:** `PERSON_FIELD_SPEC.md` · `PERSON_FIELD_PLAN.md` · "
  "`phibed/register/` · `phibed/datasets/`")
 add("**Method:** every number carries its source + verdict; the chapter "
  "-> rung map is DECLARED; the coherence is the field's DECLARED "
  "reading; the heal is the field's coherence-restoration program's "
  "delta (Law 195/206).")
 add("")
 add("---")
 add("")

 # ------------------------------------------------------------------
 # 0. The provenance + the constants
 # ------------------------------------------------------------------
 add("## 0. THE PROVENANCE + THE CONSTANTS")
 add("")
 add(_markdown_table(
  ["Field", "Value"],
  [["ICD-10-CM version", s["version"]],
   ["Source", s["source"]],
   ["URL", s["url"]],
   ["File", s["file"]],
   ["SHA-256", s["sha256"]],
   ["Declared count", str(ICD10CM_COUNT)],
   ["Read count", str(s["n_codes"])],
   ["Addenda present", str(s["addenda_present"])],
   ["PHI", "1.618033988749895"],
   ["C_CRIT", "0.563263"],
   ["C_TARGET", "0.95"],
   ["GAMMA", "0.0118"],
   ["F_BASE", "528.0"],
   ["Session cycles", "3600 (the chapter map's 60-min session)"]]))
 add("")
 add("**Verdict codes:** [VERIFIED] = the file/record read this session · "
  "[DECLARED] = the map/license/count is the campaign's declared "
  "correspondence · [DECLARED] = the computation ran and is recorded · "
  "[PREDICTED] = a falsifiable claim, not yet run.")
 add("")

 # ------------------------------------------------------------------
 # 1. The register's stats
 # ------------------------------------------------------------------
 add("## 1. THE ICD-10-CM REGISTER (the codes / the chapters / the rungs)")
 add("")
 add(f"The register carries **{s['n_codes']:,} codes** across "
  f"**{s['n_chapters']} chapters** and **{s['n_systems']} "
  f"physiological systems**. Every code -> its chapter (the category) "
  f"+ its description + the DECLARED system + the rung(s).")
 add("")
 add("### 1.1 The chapter -> the system -> the rung map (DECLARED)")
 add("")
 rows = []
 for c in CHAPTERS:
  rungs = ", ".join(str(r) for r in c["rungs"])
  rows.append([str(c["chapter"]), c["range"], c["system"],
      rungs, c["title"][:55], c["basis"]])
 add(_markdown_table(
  ["Ch", "Range", "System", "Rung(s)", "Title", "Basis (the "
   "COMPENDIUM_LADDER role)"], rows))
 add("")
 add("**NOTE (the honesty).** The ICD-10-CM's musculoskeletal chapter is "
  "**13** (M00-M99); the chapter **14** is the **genitourinary** "
  "(N00-N99). The register carries the CMS's own numbering — the "
  "campaign's spec's 'Ch.14 -> the musculoskeletal' is the ICD-10-CM's "
  "Ch.13, declared here rather than silently renumbered.")
 add("")
 add("### 1.2 The per-chapter code counts")
 add("")
 rows = []
 for num in sorted(s["per_chapter"]):
  c = CHAPTER_INDEX[num]
  rows.append([str(num), c["range"], c["system"],
      str(s["per_chapter"][num]),
      ", ".join(str(r) for r in c["rungs"]),
      c["title"][:50]])
 add(_markdown_table(
  ["Ch", "Range", "System", "Codes", "Rung(s)", "Title"], rows))
 add("")
 add("### 1.3 The per-rung code counts")
 add("")
 from phibed.diagnoses.icd10cm import rung_role
 rows = []
 for r in sorted(s["per_rung"]):
  rows.append([str(r), str(s["per_rung"][r]), rung_role(r)])
 add(_markdown_table(["Rung", "Codes", "COMPENDIUM_LADDER role"], rows))
 add("")
 add(f"The declared basis: {s['declared_basis']}")
 add("")

 # ------------------------------------------------------------------
 # 2. The diagnosis <-> genome links
 # ------------------------------------------------------------------
 add("## 2. THE DIAGNOSIS <-> GENOME LINKS (the genes + the variants)")
 add("")
 add(f"The sourced genome's gene<->rung rows: **{len(register_genes())} "
  f"genes** across the register's 7 PRIMARY rows.")
 add("")
 rows = []
 for gene in register_genes():
  for entry in gene_index().get(gene, []):
   rows.append([gene, entry["key"], _fmt(entry["target_hz"], 1),
       str(entry["rung"]), entry["rung_role"][:45],
       entry["pathway"][:40]])
 add(_markdown_table(
  ["Gene", "Register row", "Target (Hz)", "Rung", "Rung role",
   "Pathway"], rows))
 add("")
 if link_results is None:
  link_results = link_clinvar(limit=LINK_SAMPLE)
 add("### 2.1 The ClinVar link (the DECLARED sample)")
 add("")
 add(_markdown_table(
  ["Metric", "Value"],
  [["ClinVar sample scanned", f"{link_results['n_scanned']:,}"],
   ["Gene-linked variants", f"{link_results['n_gene_linked']:,}"],
   ["Pathogenic / Likely_pathogenic",
   str(link_results["n_pathogenic"])],
   ["Benign", str(link_results["n_benign"])],
   ["Mean pathogenicity",
   _fmt(link_results["mean_pathogenicity"])],
   ["Mean coupled coherence",
   _fmt(link_results["mean_coherence"])],
   ["ICD-10-CM named variants", str(link_results["icd_named"])],
   ["ICD-10-CM matched variants (full coverage)",
   str(link_results["icd_matched"])],
   ["ICD-10-CM coverage (full)",
   f"{link_results['icd_coverage'] * 100.0:.2f}%"],
   ["ICD-10-CM partial-coverage variants (>= 50%, not full)",
   str(link_results["icd_partial"])],
   ["ICD-10-CM partial coverage",
   f"{link_results['icd_partial_coverage'] * 100.0:.2f}%"]]))
 add("")
 add("The CLNSIG distribution (the gene-linked variants):")
 add("")
 rows = [[k, str(v)] for k, v in
   link_results["clnsig_distribution"].items()]
 add(_markdown_table(["CLNSIG", "Variants"], rows))
 add("")
 add("The per-gene linked-variant counts:")
 add("")
 rows = [[k, str(v)] for k, v in link_results["gene_counts"].items()]
 add(_markdown_table(["Gene", "Variants"], rows))
 add("")
 add("### 2.2 The link's preview (the first 20 gene-linked variants)")
 add("")
 rows = []
 for v in link_results["preview"]:
  icd = (", ".join(c["code"] for c in v["icd10cm"])
    if v["icd10cm"] else v["icd_match"])
  rows.append([str(v["id"])[:28], ", ".join(v["genes"]), v["clnsig"],
      _fmt(v["pathogenicity_score"], 2),
      _fmt(v["coherence"]), str(v["rungs"]), icd])
 add(_markdown_table(
  ["Variant", "Gene(s)", "CLNSIG", "Pathogenicity", "Coherence",
   "Rung(s)", "ICD-10-CM"], rows))
 add("")

 # ------------------------------------------------------------------
 # 3. The readouts
 # ------------------------------------------------------------------
 add("## 3. THE DIAGNOSIS READOUTS (the coherences + the heal deltas)")
 add("")
 if readouts is None:
  readouts = build_readout()
 cal = load_calibration()
 cal_txt = "present" if cal else "absent (the declared baseline)"
 n_cv_linked = next(
  (r["clinvar"]["n_variants"] for r in readouts["readouts"]
   if not r.get("refused") and r.get("clinvar")), None)
 if n_cv_linked is not None:
  add(f"The calibration: **{cal_txt}**. The ClinVar channel scans "
   f"**{CLINVAR_SAMPLE:,}** variants and keeps **{n_cv_linked:,}** "
   f"gene-linked (the register's genes).")
 else:
  add(f"The calibration: **{cal_txt}**. The ClinVar channel's sample: "
   f"**{CLINVAR_SAMPLE:,}** variants (the register's genes).")
 add("")
 rows = []
 for r in readouts["readouts"]:
  if r.get("refused"):
   rows.append([r["code"], "REFUSED", "—", "—", "—", "—", "—"])
   continue
  rows.append([
   r["code"], f"ch{r['chapter']} {r['system']}",
   str(r["rung"]),
   _fmt(r["rung_coherence"]),
   _fmt(r["clinvar_coherence"]),
   _fmt(r["coherence"]),
   f"{r['heal_delta']:+.6f}",
   _fmt(r["baseline"])])
 add(_markdown_table(
  ["Code", "System", "Rung", "Rung coherence", "ClinVar coherence",
   "Diagnosis coherence", "Heal delta", "Baseline"], rows))
 add("")
 add("The heal delta is the field's coherence-restoration program's delta "
  "(`C_restored - C_dx`, Law 195/206); the baseline is the dataset "
  "cohort's baseline where the chapter maps to a cohort, the declared "
  "rung coherence otherwise.")
 add("")

 # ------------------------------------------------------------------
 # 4. The honest verdict
 # ------------------------------------------------------------------
 add("## 4. THE HONEST VERDICT — THE COVERAGE + THE GAPS")
 add("")
 n_codes = s["n_codes"]
 n_ch = s["n_chapters"]
 n_sys = s["n_systems"]
 cov = link_results["icd_coverage"] * 100.0
 pcov = link_results["icd_partial_coverage"] * 100.0
 add(f"**The coverage.** The register covers **{n_codes:,} ICD-10-CM "
  f"codes** — every FY 2027 diagnosis in the CMS's free file — across "
  f"{n_ch} chapters and {n_sys} physiological systems, every one mapped "
  f"to the field's rungs. The sourced genome's link covers "
  f"**{len(register_genes())} genes** (the register's 7 PRIMARY rows), "
  f"every one linked to its register row + rung; the ClinVar link's "
  f"ICD-10-CM name matcher covers **{cov:.2f}%** of the named disease "
  f"variants at the FULL-coverage rule ({pcov:.2f}% partial at the "
  f"50%-coverage rule, not full) in the {LINK_SAMPLE:,}-variant sample "
  f"— the ICD-10-CM does not carry the rare disease names.")
 add("")
 add("**The gaps (spoken, never hidden).**")
 add("")
 add("- The ICD-10-CM is a **classification** (a billing nomenclature); "
  "the chapter -> system -> rung correspondence is DECLARED and its "
  "standing is the sealed register (the system's dominant process -> "
  "the COMPENDIUM_LADDER's rung role).")
 add("- The chapter -> rung map's **primary rung** is the system's "
  "dominant process; the secondary rungs are carried but not every "
  "chapter's full multi-system coupling is resolved (e.g. the injury "
  "chapter's bone vs soft-tissue split).")
 add("- The ClinVar link's ICD-10-CM name matcher is a **DECLARED token "
  "matcher** (the exact-token overlap with the FULL-coverage rule), a "
  "DECLARED name correspondence whose standing is the sealed register; "
  "the ICD-10-CM does not carry every ClinVar "
  "disease name (e.g. `Hypophosphatasia`, `Retinitis_pigmentosa` are "
  "unmapped) — an unmatched name is reported as `unmapped`, never an "
  "invented code.")
 add("- The sourced genome is the register's **7 PRIMARY rows (37 genes)**; "
  "the FULL genome's link is the PREDICTED self-similar extension "
  "(Law 184) — the corpus does not carry the full gene<->rung mapping.")
 add("- The ClinVar channel is a DECLARED sample "
  f"({CLINVAR_SAMPLE:,} variants); the full 4,620,536-variant link is "
  "the predicted extension.")
 add("- The coherence numbers are the field's LIVE readings (the "
  "LiveEarModel / the coupling's saturating map); the heal is the "
  "field's restoration.")
 add("")
 add("**The line.** The register is COMPLETE (every FY 2027 ICD-10-CM "
  "code, chapter, description, rung). The genome link is COMPLETE for "
  "the SOURCED genome (the 7 PRIMARY rows) and DECLARED for the full "
  "ClinVar register. The readouts are the field's DECLARED coherence "
  "readings — the heal delta is the field's restoration toward "
  "C_target = 0.95. The floor is never zero "
  "(Law 171). The verdict is [DECLARED].")
 add("")
 add("---")
 add("")
 add("## 5. THE DECLARATIONS")
 add("")
 add(f"**The register:** {register_declaration()}")
 add("")
 add(f"**The links:** {links_declaration()}")
 add("")
 add(footer_declaration())
 add("")
 return "\n".join(lines)


def footer_declaration() -> str:
 """The report's footer (the numbers' provenance + THE BINDING LAW in
 words). The verdicts ride the SEALED one-scan law
 (``phibed/regen/coherence.py`` — LC-06, T19): the effective coherence is
 deficit + channel-over-ground × fold-weight, computed through the sealed
 function, never re-derived inline; the proof verdict is COMPUTED
 (``reconstruction_demo``), never asserted."""
 from phibed.regen.coherence import reconstruction_demo
 proof = reconstruction_demo()
 return (
  f"**The report:** the numbers are computed by "
  f"`python -m phibed.diagnoses.report` — the register's stats + the "
  f"ClinVar link + the readouts, never hand-written. The verdicts ride "
  f"the ONE-SCAN binding law — the effective coherence is deficit + "
  f"channel-over-ground × fold-weight: "
  f"C_eff = C_deficit + (C_channel − φ⁻¹)·w(fold) — computed through "
  f"`phibed.regen.coherence.effective_coherence` (the sealed one-scan "
  f"law + its dataset proof: the heart's deficit walked to C_target = "
  f"0.95 as the fold spends work, equality_proven="
  f"{proof['equality_proven']}) — the verdicts: NEEDS FOLD (the fold's "
  f"spent work w < 1; the deficit is structural — run the cassette), "
  f"CHANNEL LOW (the channel below the prepared band C_target − 5e-3 — "
  f"prepare the field first), RECONSTRUCTED (the fold complete at the "
  f"prepared channel — the owner's equality at 95 %); an absent channel "
  f"is SPOKEN (a fresh session starts at the phi-ground φ⁻¹, the floor "
  f"never zero, Law 171), a fold-less structure speaks w = 0.0 — never "
  f"a silent zero.")


def main() -> int:
 """Generate the report (the register + the links + the readouts)."""
 print("=" * 78)
 print("PHI-BED DIAGNOSES LANE — the report")
 print("=" * 78)
 s = stats()
 print(f"register: {s['n_codes']} codes, {s['n_chapters']} chapters")
 print(f" the ClinVar link (the {LINK_SAMPLE:,}-variant sample)...")
 link_results = link_clinvar(limit=LINK_SAMPLE)
 print(f" gene-linked: {link_results['n_gene_linked']} "
   f"pathogenic: {link_results['n_pathogenic']} "
   f"ICD coverage: {link_results['icd_coverage'] * 100.0:.2f}%")
 print(" the readouts (one per chapter)...")
 readouts = build_readout()
 md = build_report(link_results=link_results, readouts=readouts)
 REPORT_PATH.write_text(md, encoding="utf-8")
 print(f"wrote {REPORT_PATH}")
 return 0


if __name__ == "__main__": # pragma: no cover
 raise SystemExit(main())
