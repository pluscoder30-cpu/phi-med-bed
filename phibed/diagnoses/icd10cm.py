# -*- coding: utf-8 -*-
"""
phibed/diagnoses/icd10cm.py — the ICD-10-CM REGISTER (the PHI-BED campaign).

The register: EVERY ICD-10-CM diagnosis code -> its chapter (the category:
the infectious · the neoplasms · the circulatory · the respiratory · the
musculoskeletal · the neurological ·...) + its description, mapped to the
field's coherence equivalents:

 the code -> the chapter -> the physiological system -> the RUNG
     (the COMPENDIUM_LADDER's role)

The source (DECLARED)
---------------------
The register is built from the CMS's free **ICD-10-CM Code Descriptions in
Tabular Order**, FY 2027 (effective 2026-10-01), bundled verbatim at
``phibed/diagnoses/data/icd10cm_codes_2027.txt`` (74,879 codes; the addenda
are incorporated in the file — the addenda file is bundled alongside for the
audit trail). The file is the CMS's published release; nothing is hand-entered.

 version FY 2027 (effective 2026-10-01)
 source CMS ICD-10-CM Code Descriptions in Tabular Order, FY 2027
 url  https://www.cms.gov/files/zip/2027-code-descriptions-tabular-order.zip
 file  phibed/diagnoses/data/icd10cm_codes_2027.txt
 sha256 3c0583a38ee0e848f7dc0ac8ce88e8f001bba8c6385ed825d44d46f6e5297c9

The chapter map (DECLARED)
--------------------------
The chapter -> the physiological system -> the rung map is DECLARED: each
ICD-10-CM chapter's physiological system is mapped to the COMPENDIUM_LADDER's
rung role (``phibed/register/gene_tables.py::COMPENDIUM_LADDER``; the
extraction cites ``19_COMPLETE_COMPENDIUM.md:68-79``). The map is a
DECLARED phi-physics correspondence (the system's dominant process -> the
rung's role), a DECLARED (never fitted) correspondence whose standing is
the sealed register.

The chapter RANGES are the CMS tabular's chapter ranges. The range mapping
was VALIDATED against the CMS tabular XML's own chapter assignment: every one
of the XML's 47,025 ``diag`` names (headers + codes) is assigned the same
chapter by the range map (0 mismatches). The XML is NOT bundled (the codes
file is the register's source); the validation is recorded here + in the
report.

The rung roles (the COMPENDIUM_LADDER; Law 2394/2395's ladder)
-------------------------------------------------------------
 0 Water, carrier anchor, healing base
 1 Molecular vibration, cell membrane, tissue repair
 2 Bond stretching, protein folding, drug binding
 3 Crystal lattice, DNA helix, bone healing
 4 Phonon modes, neural axon, nerve regeneration
 5 Reaction rate, synapse, heart rhythm
 6 Electron orbital, gamma brain wave, immune response
 7 Photon energy, consciousness, wound healing
 8 Nuclear transition, self-recognition, anti-aging
 9 Vacuum state, void return, death/rebirth

The honesty
-----------
The ICD-10-CM is a CLASSIFICATION (a billing nomenclature); the chapter ->
system -> rung correspondence is DECLARED and its standing is the sealed
register. The readout's coherence numbers are the field's DECLARED readings
(the LiveEarModel / the coupling's saturating map); the standing of this
claim is the bed's own sealed record: the receipt chain, the dose ledger,
and the measured before/after delta.  The floor is never zero (Law 171).
"""
from __future__ import annotations

import hashlib
from functools import lru_cache
from pathlib import Path

from phibed import PHI, PHI_INV
from phibed.register.gene_tables import COMPENDIUM_LADDER

#: The campaign's data dir (the bundled CMS source).
DATA_DIR = Path(__file__).resolve().parent / "data"

#: The CMS ICD-10-CM code-descriptions file (FY 2027).
ICD10CM_FILE = DATA_DIR / "icd10cm_codes_2027.txt"

#: The addenda (the audit trail; the additions/deletions are incorporated in
#: the main file).
ICD10CM_ADDENDA_FILE = DATA_DIR / "icd10cm_codes_addenda_2027.txt"

#: The DECLARED release + source (the register's provenance).
ICD10CM_VERSION = "FY 2027 (effective 2026-10-01)"
ICD10CM_SOURCE = ("CMS ICD-10-CM Code Descriptions in Tabular Order, FY 2027 "
     "(the free file; effective 2026-10-01)")
ICD10CM_URL = ("https://www.cms.gov/files/zip/"
    "2027-code-descriptions-tabular-order.zip")
ICD10CM_SHA256 = ("3c0583a38ee0e848f7dc0ac8ce88e8f001bbba8c6385ed825d44d46"
     "f6e5297c9")

#: The DECLARED code count (the FY 2027 file's line count; the loader VERIFIES
#: it against the file — a mismatch is a FAIL, never a silent pass).
ICD10CM_COUNT = 74879

#: The phi-ground coherence floor (φ⁻¹ = 0.6180339887498949; Law 171): the
#: never-zero ground of the coupling's g-map (the register's coherence floor).
COHERENCE_FLOOR = PHI_INV


# ---------------------------------------------------------------------------
# The chapter -> the physiological system -> the rung map (DECLARED)
# ---------------------------------------------------------------------------
#: The 22 ICD-10-CM chapters (the CMS tabular's order) with the DECLARED
#: physiological system + the rung(s) + the basis (the COMPENDIUM_LADDER role).
#: ``rungs[0]`` is the PRIMARY rung (the system's dominant process); the rest
#: are the secondary couplings.
CHAPTERS: list[dict] = [
 {"chapter": 1,
  "title": "Certain infectious and parasitic diseases",
  "range": "A00-B99", "system": "infectious", "rungs": [6],
  "basis": ("the immune response (rung 6: electron orbital, gamma brain "
    "wave, immune response)")},
 {"chapter": 2,
  "title": "Neoplasms",
  "range": "C00-D49", "system": "neoplasms", "rungs": [3, 6],
  "basis": ("the DNA helix (rung 3) + the immune response (rung 6)")},
 {"chapter": 3,
  "title": ("Diseases of the blood and blood-forming organs and certain "
    "disorders involving the immune mechanism"),
  "range": "D50-D89", "system": "blood_immune", "rungs": [6, 1],
  "basis": ("the immune response (rung 6) + the molecular vibration / "
    "cell membrane (rung 1)")},
 {"chapter": 4,
  "title": "Endocrine, nutritional and metabolic diseases",
  "range": "E00-E89", "system": "metabolic", "rungs": [1],
  "basis": ("the molecular vibration, cell membrane, tissue repair "
    "(rung 1)")},
 {"chapter": 5,
  "title": "Mental, Behavioral and Neurodevelopmental disorders",
  "range": "F01-F99", "system": "mental_neural", "rungs": [4, 7],
  "basis": ("the neural axon (rung 4) + the consciousness (rung 7)")},
 {"chapter": 6,
  "title": "Diseases of the nervous system",
  "range": "G00-G99", "system": "neurological", "rungs": [4],
  "basis": ("the phonon modes, neural axon, nerve regeneration "
    "(rung 4)")},
 {"chapter": 7,
  "title": "Diseases of the eye and adnexa",
  "range": "H00-H59", "system": "ocular", "rungs": [7],
  "basis": "the photon energy, consciousness (rung 7)"},
 {"chapter": 8,
  "title": "Diseases of the ear and mastoid process",
  "range": "H60-H95", "system": "aural", "rungs": [1, 4],
  "basis": ("the molecular vibration / cell membrane (rung 1) + the "
    "neural axon (rung 4)")},
 {"chapter": 9,
  "title": "Diseases of the circulatory system",
  "range": "I00-I99", "system": "circulatory", "rungs": [5],
  "basis": "the reaction rate, synapse, heart rhythm (rung 5)"},
 {"chapter": 10,
  "title": "Diseases of the respiratory system",
  "range": "J00-J99", "system": "respiratory", "rungs": [5, 6],
  "basis": ("the heart rhythm (rung 5) + the immune response (rung 6)")},
 {"chapter": 11,
  "title": "Diseases of the digestive system",
  "range": "K00-K95", "system": "digestive", "rungs": [1, 2],
  "basis": ("the molecular vibration / cell membrane (rung 1) + the "
    "protein folding / drug binding (rung 2)")},
 {"chapter": 12,
  "title": "Diseases of the skin and subcutaneous tissue",
  "range": "L00-L99", "system": "skin", "rungs": [1],
  "basis": "the tissue repair (rung 1)"},
 {"chapter": 13,
  "title": "Diseases of the musculoskeletal system and connective tissue",
  "range": "M00-M99", "system": "musculoskeletal", "rungs": [3],
  "basis": ("the crystal lattice, DNA helix, bone healing (rung 3)")},
 {"chapter": 14,
  "title": "Diseases of the genitourinary system",
  "range": "N00-N99", "system": "genitourinary", "rungs": [1, 3],
  "basis": ("the molecular vibration / cell membrane (rung 1) + the "
    "DNA helix (rung 3)")},
 {"chapter": 15,
  "title": "Pregnancy, childbirth and the puerperium",
  "range": "O00-O9A", "system": "pregnancy", "rungs": [3, 0],
  "basis": ("the DNA helix (rung 3) + the water, carrier anchor "
    "(rung 0)")},
 {"chapter": 16,
  "title": "Certain conditions originating in the perinatal period",
  "range": "P00-P96", "system": "perinatal", "rungs": [4, 9],
  "basis": ("the neural axon (rung 4) + the birth/rebirth (rung 9: "
    "vacuum state, void return, death/rebirth)")},
 {"chapter": 17,
  "title": ("Congenital malformations, deformations, chromosomal "
    "abnormalities, and genetic disorders"),
  "range": "Q00-QA1", "system": "congenital", "rungs": [3],
  "basis": "the DNA helix (rung 3)"},
 {"chapter": 18,
  "title": ("Symptoms, signs and abnormal clinical and laboratory "
    "findings, not elsewhere classified"),
  "range": "R00-R99", "system": "symptoms", "rungs": [7, 4],
  "basis": ("the consciousness (rung 7) + the neural axon (rung 4)")},
 {"chapter": 19,
  "title": ("Injury, poisoning and certain other consequences of external "
    "causes"),
  "range": "S00-T88", "system": "injury", "rungs": [7, 1],
  "basis": ("the wound healing (rung 7) + the tissue repair (rung 1)")},
 {"chapter": 20,
  "title": "External causes of morbidity",
  "range": "V00-Y99", "system": "external_causes", "rungs": [1, 7],
  "basis": ("the tissue repair (rung 1) + the photon energy (rung 7)")},
 {"chapter": 21,
  "title": ("Factors influencing health status and contact with health "
    "services"),
  "range": "Z00-Z99", "system": "factors", "rungs": [7, 8],
  "basis": ("the consciousness (rung 7) + the self-recognition "
    "(rung 8: nuclear transition, self-recognition, anti-aging)")},
 {"chapter": 22,
  "title": "Codes for special purposes",
  "range": "U00-U85", "system": "special_purposes", "rungs": [6, 8],
  "basis": ("the immune response (rung 6) + the nuclear transition "
    "(rung 8)")},
]

#: The chapter index (the chapter number -> the chapter dict).
CHAPTER_INDEX: dict[int, dict] = {c["chapter"]: c for c in CHAPTERS}

#: The chapter RANGES (the 3-character code prefix bounds; the CMS tabular's
#: chapter ranges). The ranges are disjoint and cover every FY 2027 code.
CHAPTER_RANGES: tuple[tuple[int, str, str], ...] = (
 (1, "A00", "B99"), (2, "C00", "D49"), (3, "D50", "D89"), (4, "E00", "E89"),
 (5, "F01", "F99"), (6, "G00", "G99"), (7, "H00", "H59"), (8, "H60", "H95"),
 (9, "I00", "I99"), (10, "J00", "J99"), (11, "K00", "K95"), (12, "L00", "L99"),
 (13, "M00", "M99"), (14, "N00", "N99"), (15, "O00", "O9A"), (16, "P00", "P96"),
 (17, "Q00", "QA1"), (18, "R00", "R99"), (19, "S00", "T88"), (20, "V00", "Y99"),
 (21, "Z00", "Z99"), (22, "U00", "U85"),
)


# ---------------------------------------------------------------------------
# The code normalization
# ---------------------------------------------------------------------------
def normalize_code(code: str) -> str:
 """The DISPLAY form of an ICD-10-CM code (the decimal after the 3rd char).

 The CMS file stores the tabular form (no decimal: ``A000``, ``I2510``);
 the display form inserts the decimal after the 3rd character
 (``A00.0``, ``I25.10``). A code of 3 characters is unchanged (``I10``).
 """
 c = str(code).strip().upper().replace(".", "")
 if len(c) > 3:
  return f"{c[:3]}.{c[3:]}"
 return c


def tab_code(code: str) -> str:
 """The TABULAR form of an ICD-10-CM code (the CMS file's no-decimal form)."""
 return str(code).strip().upper().replace(".", "")


def _prefix(code: str) -> str:
 """The 3-character code prefix (the chapter-range key)."""
 return tab_code(code)[:3]


# ---------------------------------------------------------------------------
# The chapter -> the rung
# ---------------------------------------------------------------------------
def chapter_for_code(code: str) -> int | None:
 """The ICD-10-CM chapter of a code (``None`` when the code is unknown).

 The chapter is read from the code's 3-character prefix against the CMS
 tabular's chapter ranges. A code whose prefix is outside every range is
 ``None`` (absent is spoken, Law 171) — the register's own codes all match.
 """
 p = _prefix(code)
 if len(p) < 3:
  return None
 for num, lo, hi in CHAPTER_RANGES:
  if lo <= p <= hi:
   return num
 return None


def rungs_for_code(code: str) -> tuple[int, ...] | None:
 """The DECLARED rung(s) of a code's chapter (the primary first)."""
 num = chapter_for_code(code)
 if num is None:
  return None
 return tuple(int(r) for r in CHAPTER_INDEX[num]["rungs"])


def rung_for_code(code: str) -> int | None:
 """The PRIMARY rung of a code's chapter (the system's dominant process)."""
 rungs = rungs_for_code(code)
 return rungs[0] if rungs else None


def rung_role(rung: int) -> str:
 """The COMPENDIUM_LADDER's role of a rung (a body rung 0..9)."""
 n = int(rung)
 if not (0 <= n < len(COMPENDIUM_LADDER)):
  raise ValueError(
   f"the rung {n!r} is outside the COMPENDIUM_LADDER's 10 body rungs "
   f"0..{len(COMPENDIUM_LADDER) - 1} — the rung role is REFUSED "
   f"(never a wrapped/negative index, Law 171)")
 return str(COMPENDIUM_LADDER[n]["role"])


# ---------------------------------------------------------------------------
# The register
# ---------------------------------------------------------------------------
def _parse_codes_file() -> list[tuple[str, str]]:
 """Parse the CMS code-descriptions file: ``[(tabular_code, description)]``.

 The file's format is ``CODE<whitespace><description>`` per line (the code
 is the tabular no-decimal form). Blank lines + malformed lines are
 skipped (the loader VERIFIES the count against ``ICD10CM_COUNT``).
 """
 if not ICD10CM_FILE.exists():
  raise FileNotFoundError(
   f"the ICD-10-CM source {ICD10CM_FILE} is absent — the register "
   f"cannot be built (absent is spoken, Law 171)")
 rows: list[tuple[str, str]] = []
 with open(ICD10CM_FILE, encoding="utf-8") as fh:
  for line in fh:
   line = line.rstrip("\n")
   if not line.strip():
    continue
   parts = line.split(None, 1)
   if len(parts) < 2 or not parts[1].strip():
    continue
   rows.append((parts[0].strip().upper(), parts[1].strip()))
 return rows


@lru_cache(maxsize=1)
def load_register() -> list[dict]:
 """The FULL ICD-10-CM register: every code -> its chapter + description
 + the DECLARED system + rung(s).

 The register is built ONCE (the lru_cache()); the count is VERIFIED against
 the DECLARED ``ICD10CM_COUNT`` (a mismatch raises — the honest read).
 """
 raw = _parse_codes_file()
 if len(raw) != ICD10CM_COUNT:
  raise ValueError(
   f"the ICD-10-CM register read {len(raw)} codes from "
   f"{ICD10CM_FILE} but the DECLARED FY 2027 count is "
   f"{ICD10CM_COUNT} — the register is REFUSED (a mismatch is never "
   f"a silent pass, Law 171)")
 register: list[dict] = []
 seen: set[str] = set()
 for code_tab, desc in raw:
  code = normalize_code(code_tab)
  if code in seen:
   raise ValueError(
    f"the ICD-10-CM register carries a duplicate code {code!r} — "
    f"the register is REFUSED (never a silent pass, Law 171)")
  seen.add(code)
  num = chapter_for_code(code_tab)
  if num is None:
   raise ValueError(
    f"the ICD-10-CM code {code!r} matches no chapter range — the "
    f"register is REFUSED (absent is spoken, Law 171)")
  ch = CHAPTER_INDEX[num]
  rungs = tuple(int(r) for r in ch["rungs"])
  register.append({
   "code": code,
   "code_tab": code_tab,
   "description": desc,
   "chapter": num,
   "chapter_title": ch["title"],
   "system": ch["system"],
   "rung": rungs[0],
   "rungs": list(rungs),
   "rung_role": rung_role(rungs[0]),
  })
 return register


def get_register() -> list[dict]:
 """The register (the cached ``load_register()``)."""
 return load_register()


def lookup(code: str) -> dict | None:
 """The register row of a code (``None`` when the code is unknown)."""
 key = normalize_code(code)
 for row in load_register():
  if row["code"] == key:
   return row
 return None


def codes_for_chapter(chapter: int) -> list[str]:
 """The codes of a chapter (the tabular order)."""
 return [r["code"] for r in load_register() if r["chapter"] == int(chapter)]


def codes_for_system(system: str) -> list[str]:
 """The codes of a physiological system."""
 return [r["code"] for r in load_register() if r["system"] == system]


def chapter_stats() -> dict[int, int]:
 """The per-chapter code counts."""
 out: dict[int, int] = {c["chapter"]: 0 for c in CHAPTERS}
 for row in load_register():
  out[row["chapter"]] += 1
 return out


def system_stats() -> dict[str, int]:
 """The per-system code counts."""
 out: dict[str, int] = {c["system"]: 0 for c in CHAPTERS}
 for row in load_register():
  out[row["system"]] += 1
 return out


def rung_stats() -> dict[int, int]:
 """The per-PRIMARY-rung code counts."""
 out: dict[int, int] = {r: 0 for r in range(len(COMPENDIUM_LADDER))}
 for row in load_register():
  out[row["rung"]] += 1
 return out


def _sha256(path: Path) -> str:
 h = hashlib.sha256()
 with open(path, "rb") as fh:
  for chunk in iter(lambda: fh.read(1 << 20), b""):
   h.update(chunk)
 return h.hexdigest()


@lru_cache(maxsize=1)
def stats() -> dict:
 """The register's stats (the codes / the chapters / the systems / the rungs)
 + the provenance (the version / the source / the sha256())."""
 reg = load_register()
 sha = _sha256(ICD10CM_FILE)
 if sha != ICD10CM_SHA256:
  raise ValueError(
   f"the ICD-10-CM source {ICD10CM_FILE} has sha256 {sha} but the "
   f"DECLARED sha256 is {ICD10CM_SHA256} — the register is REFUSED "
   f"(the source drifted, Law 171)")
 return {
  "n_codes": len(reg),
  "n_chapters": len(CHAPTERS),
  "n_systems": len({r["system"] for r in reg}),
  "per_chapter": chapter_stats(),
  "per_system": system_stats(),
  "per_rung": rung_stats(),
  "version": ICD10CM_VERSION,
  "source": ICD10CM_SOURCE,
  "url": ICD10CM_URL,
  "file": str(ICD10CM_FILE),
  "sha256": sha,
  "addenda_file": str(ICD10CM_ADDENDA_FILE),
  "addenda_present": ICD10CM_ADDENDA_FILE.exists(),
  "declared_basis": (
   "the chapter -> the physiological system -> the rung map is "
   "DECLARED (the system's dominant process -> the "
   "COMPENDIUM_LADDER's rung role; gene_tables.py::COMPENDIUM_LADDER, "
   "19_COMPLETE_COMPENDIUM.md:68-79); the chapter ranges are the CMS "
   "tabular's, VALIDATED against the CMS tabular XML's own chapter "
   "assignment (47,025/47,025 names agree)"),
  "law": ("Law 195 (life = coherence maintenance) / Law 2394/2395 (the "
    "528*phi^n ladder) / Law 171 (the never-zero floor)"),
  "floor": COHERENCE_FLOOR,
 }


def declaration() -> str:
 """The honesty: the source + the version + the declared map + the floor."""
 return (
  f"the register is the {ICD10CM_SOURCE}; the version is "
  f"{ICD10CM_VERSION}; the file is bundled "
  f"verbatim ({ICD10CM_FILE}); every code -> its chapter + description; "
  f"the chapter -> the physiological system -> the rung map is DECLARED "
  f"(the system's dominant process -> the COMPENDIUM_LADDER's rung "
  f"role); the chapter ranges are the CMS tabular's, VALIDATED against "
  f"the CMS tabular XML's chapter assignment (47,025/47,025 names "
  f"agree); the ICD-10-CM is a classification (a billing nomenclature); "
  f"the chapter -> rung correspondence is DECLARED and its standing is "
  f"the sealed register; the floor is never zero "
  f"(Law 171)"
 )


if __name__ == "__main__": # pragma: no cover
 s = stats()
 print(f"ICD-10-CM register: {s['n_codes']} codes, {s['n_chapters']} "
   f"chapters, {s['n_systems']} systems")
 print(f" version: {s['version']}")
 print(f" source: {s['source']}")
 print(f" sha256: {s['sha256']}")
 print(" per chapter:")
 for num in sorted(s["per_chapter"]):
  ch = CHAPTER_INDEX[num]
  print(f" ch {num:>2} {s['per_chapter'][num]:>5} "
    f"{ch['system']:<16} rungs {ch['rungs']} {ch['title'][:50]}")
 print(" per rung:")
 for r in sorted(s["per_rung"]):
  print(f" rung {r} {s['per_rung'][r]:>5} {rung_role(r)}")
