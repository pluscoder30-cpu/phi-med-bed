# -*- coding: utf-8 -*-
"""phibed/atlas/address_book.py — the BODYPARTS3D ADDRESS BOOK.

The address book is a **declared, curated table** that maps each named
BodyParts3D structure onto the bed's ``(rung, digit, variant)`` dispatch
address. It is the field's own DECLARED address map — not a fitted map, not
a training set — the same discipline as ``phibed/datasets/coupling.py`` (the
DECLARED feature -> rung-coherence map; "no training, no parameters, no
held-out set").

The chain (the archive is self-describing; every OBJ header carries its own
address, ``docs/2026-11-19-H-bodyparts3d-and-display.md`` §2.2):

 FMA concept id -> representation id (BPxxxx) -> element file id (FJxxxx) -> FJxxxx.obj

  * the **mesh key** is the ``FJ`` file id (unique across both archives; the
    union is 2,234; the PART-OF set of 1,258 is a strict subset);
  * the **concept key** is the ``FMA`` id (a concept may be carried by both
    trees, with a different ``BP`` id in each);
  * the **English name** is the human handle (a display label; the build
    addresses by id, never by name).

The **static** part of the address is ``(structure -> rung, variant)``. The
**digit** is the live DBW digit read at run time by the built codec
``digit_from_coherence(C) = clamp(round(C·9), 1, 9)``
(``nanobots/registry.py:108-116``); the book carries a **nominal** digit (the
digit a healthy structure reads — the healthy coupled baseline 0.908176 ->
digit 8, ``docs/2026-11-18-internal-healing-design.md:296``).

The rung comes from the COMPENDIUM_LADDER roles
(``register/gene_tables.py:151-182``); the variant defaults to the built
``squads.assign_type(rung)`` (``nanobots/squads.py:62-76``); the op is the
waver's ``VARIANTS[variant]["op"]`` (``nanobots/waver.py:91-168``).

The honesty: the archive's counts/headers are ``[VALIDATED]`` (read from the
ZIPs + the metadata tables this session); the structure -> rung mapping is
``[DECLARED]`` (the curated starter table, the design's §3.4). A curated row
whose concept/name/tree/meshes do NOT match the archive is a FAIL (the book
carries ``ok=False`` + the problem list) — never a silent override, never an
invented address. The floor is the φ-ground φ⁻¹ = 0.6180339887 (Law 171).
"""
from __future__ import annotations

import csv
import json
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path

from phibed import C_CRIT, C_TARGET, F_BASE, PHI, PHI_INV, VOID_GUARD
from phibed.datasets.registry import DATASET_ROOT
from phibed.nanobots.registry import (
 DBW_DIGITS,
 LADDER_INVARIANT_HZ,
 digit_from_coherence,
)
from phibed.register.gene_tables import COMPENDIUM_LADDER
from phibed.register.helix import ladder_depth, ladder_rung_hz

#: The address book's schema tag (the record's format).
SCHEMA = "phibed/atlas-address-book-v1"

#: The BodyParts3D archive directory (the ``DATASET_ROOT`` of
#: ``phibed/datasets/registry.py:36`` + ``bodyparts3d``).
ARCHIVE_DIR = DATASET_ROOT / "bodyparts3d"

#: The results dir (the declared table artefact).
RESULTS_DIR = Path(__file__).resolve().parent / "results"

#: The two archives (the IS-A mesh set + the PART-OF hierarchy organisation).
ISA_ZIP = "isa_BP3D_4.0_obj_99.zip"
PARTOF_ZIP = "partof_BP3D_4.0_obj_99.zip"

#: The metadata tables (the README's items 2-7).
PARTS_LISTS = {"isa": "isa_parts_list_e.txt", "partof": "partof_parts_list_e.txt"}
ELEMENT_TABLES = {"isa": "isa_element_parts.txt",
 "partof": "partof_element_parts.txt"}
INCLUSION_TABLES = {"isa": "isa_inclusion_relation_list.txt",
 "partof": "partof_inclusion_relation_list.txt"}

#: The healthy coupled baseline (the healthy_control category,
#: ``docs/2026-11-18-internal-healing-design.md:296``): the nominal digit is
#: ``digit_from_coherence(0.908176) = clamp(round(8.173),1,9) = 8``.
HEALTHY_BASELINE = 0.908176

#: The whole-body concept key (the union of all meshes; the field's ground).
WHOLE_BODY = "*"

#: The declared aliases (a name -> a concept id). Only declared, never guessed.
ALIASES = {
 "body": WHOLE_BODY,
 "whole body": WHOLE_BODY,
 "whole-body": WHOLE_BODY,
}

#: The refusal codes (the sealed refusal receipts).
R2_ATLAS_NO_ARCHIVE_REFUSED = "R2_ATLAS_NO_ARCHIVE_REFUSED"
R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED = "R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED"
R2_ATLAS_AMBIGUOUS_NAME_REFUSED = "R2_ATLAS_AMBIGUOUS_NAME_REFUSED"
R2_ATLAS_NO_DECLARED_ADDRESS_REFUSED = "R2_ATLAS_NO_DECLARED_ADDRESS_REFUSED"
R2_ATLAS_RUNG_RANGE_REFUSED = "R2_ATLAS_RUNG_RANGE_REFUSED"
R2_ATLAS_ARCHIVE_MISMATCH_REFUSED = "R2_ATLAS_ARCHIVE_MISMATCH_REFUSED"

#: The exact constants (asserted; the module never binds a rounded copy).
assert PHI == 1.618033988749895
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert F_BASE == 528.0
assert PHI_INV == 0.6180339887498949
assert VOID_GUARD == PHI_INV ** 3
assert LADDER_INVARIANT_HZ == F_BASE * PHI ** 9


# ---------------------------------------------------------------------------
# The declared, CURATED structure classes (the design's §3.4 starter table)
# ---------------------------------------------------------------------------
# Each row: the concept id, the English name, the tree(s), the declared
# primary rung + secondaries, the tissue class, an optional variant override
# (None = the built ``squads.assign_type(primary_rung)``), the override reason,
# and the spoken note. The ids/names are VALIDATED against the archive at
# load; the rung/variant are DECLARED.
DECLARED_STRUCTURE_CLASSES: tuple[dict, ...] = (
 {"concept_id": "FMA7088", "name": "heart", "tree": "partof", "primary_rung": 5,
  "rungs": (5, 6, 7), "tissue_class": "rhythmic", "variant": None,
  "variant_reason": None,
  "note": "the rhythmic organ; the cascade rung 5 (heart rhythm)"},
 {"concept_id": "FMA7309", "name": "right lung", "tree": "partof",
  "primary_rung": 6, "rungs": (1, 2, 6), "tissue_class": "immune",
  "variant": None, "variant_reason": None,
  "note": "the immune rung 6 + the clearance/ciliary rungs 1-2"},
 {"concept_id": "FMA7310", "name": "left lung", "tree": "partof",
  "primary_rung": 6, "rungs": (1, 2, 6), "tissue_class": "immune",
  "variant": None, "variant_reason": None,
  "note": "the immune rung 6 + the clearance/ciliary rungs 1-2"},
 {"concept_id": "FMA50801", "name": "brain", "tree": "partof", "primary_rung": 4,
  "rungs": (4, 7), "tissue_class": "axonal", "variant": None,
  "variant_reason": None,
  "note": "the axonal rung 4 + the consciousness rung 7"},
 {"concept_id": "FMA67944", "name": "cerebellum", "tree": "both",
  "primary_rung": 4, "rungs": (4,), "tissue_class": "axonal", "variant": None,
  "variant_reason": None, "note": "the axonal rung 4"},
 {"concept_id": "FMA78497", "name": "central canal of spinal cord", "tree": "both",
  "primary_rung": 4, "rungs": (4,), "tissue_class": "axonal", "variant": None,
  "variant_reason": None, "note": "the axonal rung 4"},
 {"concept_id": "FMA50863", "name": "optic nerve", "tree": "isa",
  "primary_rung": 4, "rungs": (4,), "tissue_class": "axonal", "variant": None,
  "variant_reason": None, "note": "the axonal rung 4"},
 {"concept_id": "FMA9611", "name": "femur", "tree": "isa", "primary_rung": 3,
  "rungs": (3,), "tissue_class": "mineral", "variant": None,
  "variant_reason": None, "note": "the mineralised rung 3 (bone healing)"},
 {"concept_id": "FMA13303", "name": "humerus", "tree": "isa", "primary_rung": 3,
  "rungs": (3,), "tissue_class": "mineral", "variant": None,
  "variant_reason": None, "note": "the mineralised rung 3"},
 {"concept_id": "FMA24476", "name": "tibia", "tree": "isa", "primary_rung": 3,
  "rungs": (3,), "tissue_class": "mineral", "variant": None,
  "variant_reason": None, "note": "the mineralised rung 3"},
 {"concept_id": "FMA7574", "name": "rib", "tree": "isa", "primary_rung": 3,
  "rungs": (3,), "tissue_class": "mineral", "variant": None,
  "variant_reason": None, "note": "the mineralised rung 3"},
 {"concept_id": "FMA52748", "name": "mandible", "tree": "both",
  "primary_rung": 3, "rungs": (3,), "tissue_class": "mineral", "variant": None,
  "variant_reason": None, "note": "the mineralised rung 3"},
 {"concept_id": "FMA5018", "name": "bone organ", "tree": "isa",
  "primary_rung": 3, "rungs": (3,), "tissue_class": "mineral", "variant": None,
  "variant_reason": None, "note": "the mineralised rung 3 (203 meshes)"},
 {"concept_id": "FMA7163", "name": "skin", "tree": "both", "primary_rung": 7,
  "rungs": (1, 7), "tissue_class": "sensory", "variant": None,
  "variant_reason": None,
  "note": "the sensory/wound rung 7 + the epithelial rung 1"},
 {"concept_id": "FMA58238", "name": "cornea", "tree": "isa", "primary_rung": 7,
  "rungs": (7,), "tissue_class": "sensory", "variant": "external-heal",
  "variant_reason": ("a declared override of the rung-7 default 'wound': the "
   "cornea is a photon-sensing tissue at rung 7, not a wound; its op is the "
   "digit splice"),
  "note": "the photon-sensing rung 7 (override)"},
 {"concept_id": "FMA58604", "name": "optic part of retina", "tree": "isa",
  "primary_rung": 7, "rungs": (7,), "tissue_class": "sensory",
  "variant": "external-heal",
  "variant_reason": ("a declared override of the rung-7 default 'wound': the "
   "retina is a photon-sensing tissue at rung 7, not a wound; its op is the "
   "digit splice"),
  "note": "the photon-sensing rung 7 (override)"},
 {"concept_id": "FMA7203", "name": "kidney", "tree": "isa", "primary_rung": 1,
  "rungs": (1, 5), "tissue_class": "cell", "variant": None,
  "variant_reason": None, "note": "the cell/membrane rung 1 + the organ rung 5"},
 {"concept_id": "FMA7196", "name": "spleen", "tree": "isa", "primary_rung": 6,
  "rungs": (6,), "tissue_class": "immune", "variant": None,
  "variant_reason": None, "note": "the immune/haematopoietic rung 6"},
 {"concept_id": "FMA7148", "name": "stomach", "tree": "both", "primary_rung": 1,
  "rungs": (1, 5), "tissue_class": "cell", "variant": None,
  "variant_reason": None, "note": "the cell/membrane rung 1 + the organ rung 5"},
 {"concept_id": "FMA7198", "name": "pancreas", "tree": "both", "primary_rung": 1,
  "rungs": (1, 5), "tissue_class": "cell", "variant": None,
  "variant_reason": None, "note": "the cell/membrane rung 1 + the organ rung 5"},
 {"concept_id": "FMA7394", "name": "trachea", "tree": "both", "primary_rung": 1,
  "rungs": (1, 2, 6), "tissue_class": "cell", "variant": None,
  "variant_reason": None,
  "note": "the cell/membrane rung 1 + the molecular/immune rungs 2,6"},
 {"concept_id": "FMA49893", "name": "coronary artery", "tree": "isa",
  "primary_rung": 5, "rungs": (5,), "tissue_class": "rhythmic", "variant": None,
  "variant_reason": None, "note": "the rhythmic rung 5 (the heart's vessel)"},
 {"concept_id": "FMA50720", "name": "artery", "tree": "isa", "primary_rung": 5,
  "rungs": (5,), "tissue_class": "rhythmic", "variant": None,
  "variant_reason": None, "note": "the rhythmic rung 5 (562 meshes)"},
 {"concept_id": "FMA50723", "name": "vein", "tree": "isa", "primary_rung": 5,
  "rungs": (5,), "tissue_class": "rhythmic", "variant": None,
  "variant_reason": None, "note": "the rhythmic rung 5 (342 meshes)"},
 {"concept_id": "FMA65132", "name": "nerve", "tree": "isa", "primary_rung": 4,
  "rungs": (4,), "tissue_class": "axonal", "variant": None,
  "variant_reason": None, "note": "the axonal rung 4 (26 meshes)"},
 {"concept_id": "FMA9721", "name": "tendon", "tree": "isa", "primary_rung": 2,
  "rungs": (2, 3), "tissue_class": "molecular", "variant": None,
  "variant_reason": None,
  "note": "the molecular rung 2 (collagen) + the mineral rung 3"},
 {"concept_id": "FMA5022", "name": "muscle organ", "tree": "isa",
  "primary_rung": 1, "rungs": (1, 2), "tissue_class": "cell", "variant": None,
  "variant_reason": None, "note": "the cell/membrane rung 1 (323 meshes)"},
 {"concept_id": "FMA13365", "name": "caudate lobe of liver", "tree": "both",
  "primary_rung": 1, "rungs": (1, 5), "tissue_class": "cell", "variant": None,
  "variant_reason": None, "note": "the cell/membrane rung 1 + the organ rung 5"},
 {"concept_id": "FMA13295", "name": "diaphragm", "tree": "both",
  "primary_rung": 1, "rungs": (1, 5), "tissue_class": "cell", "variant": None,
  "variant_reason": None, "note": "the cell/membrane rung 1 + the organ rung 5"},
 {"concept_id": "FMA7131", "name": "esophagus", "tree": "both", "primary_rung": 1,
  "rungs": (1, 5), "tissue_class": "cell", "variant": None,
  "variant_reason": None, "note": "the cell/membrane rung 1 + the organ rung 5"},
 {"concept_id": "FMA54640", "name": "tongue", "tree": "both", "primary_rung": 1,
  "rungs": (1, 2), "tissue_class": "cell", "variant": None,
  "variant_reason": None,
  "note": "the cell/membrane rung 1 + the molecular rung 2"},
 # -- the UROGENITAL + DENTAL extension (2026-11-24, dataset-driven):
 # these FMA ids exist in the BodyParts3D-4.0 archives (parts lists +
 # mesh zips); the declared book had not addressed them. Assigned the
 # field's rungs: cell/membrane 1, immune/haematopoietic 6, organ 5,
 # wound/sensory 7, mineral 3 (the bone precedent).
 {"concept_id": "FMA9600", "name": "prostate", "tree": "isa",
  "primary_rung": 1, "rungs": (1, 5), "tissue_class": "cell",
  "variant": None, "variant_reason": None,
  "note": "the acinar registry: cell rung 1 + organ rung 5"},
 {"concept_id": "FMA7211", "name": "right testis", "tree": "isa",
  "primary_rung": 1, "rungs": (1, 6), "tissue_class": "cell",
  "variant": None, "variant_reason": None,
  "note": "the seminiferous registry: cell 1 + immune 6"},
 {"concept_id": "FMA7212", "name": "left testis", "tree": "isa",
  "primary_rung": 1, "rungs": (1, 6), "tissue_class": "cell",
  "variant": None, "variant_reason": None,
  "note": "the seminiferous registry: cell 1 + immune 6"},
 {"concept_id": "FMA19618", "name": "corpus cavernosum of penis",
  "tree": "isa", "primary_rung": 1, "rungs": (1, 5),
  "tissue_class": "cell", "variant": None, "variant_reason": None,
  "note": "the sinusoidal weave: cell 1 + the vessel rung 5"},
 {"concept_id": "FMA18247", "name": "glans penis", "tree": "isa",
  "primary_rung": 1, "rungs": (1, 7), "tissue_class": "cell",
  "variant": None, "variant_reason": None,
  "note": "the sensory mantle: cell 1 + the wound/sensory rung 7"},
 {"concept_id": "FMA18255", "name": "epididymis", "tree": "isa",
  "primary_rung": 1, "rungs": (1, 6), "tissue_class": "cell",
  "variant": None, "variant_reason": None,
  "note": "the maturation registry: cell 1 + immune 6"},
 {"concept_id": "FMA59762", "name": "gingiva", "tree": "isa",
  "primary_rung": 1, "rungs": (1, 7), "tissue_class": "cell",
  "variant": None, "variant_reason": None,
  "note": "the sulcus collar: cell 1 + wound 7"},
 {"concept_id": "FMA12823", "name": "incisor tooth", "tree": "isa",
  "primary_rung": 3, "rungs": (3,), "tissue_class": "mineral",
  "variant": None, "variant_reason": None,
  "note": "the HAP registry: the mineral rung 3 (the mandible's kin)"},
 {"concept_id": "FMA55636", "name": "canine tooth", "tree": "isa",
  "primary_rung": 3, "rungs": (3,), "tissue_class": "mineral",
  "variant": None, "variant_reason": None,
  "note": "the HAP registry: the mineral rung 3"},
 {"concept_id": "FMA55637", "name": "premolar tooth", "tree": "isa",
  "primary_rung": 3, "rungs": (3,), "tissue_class": "mineral",
  "variant": None, "variant_reason": None,
  "note": "the HAP registry: the mineral rung 3"},
 {"concept_id": "FMA55638", "name": "molar tooth", "tree": "isa",
  "primary_rung": 3, "rungs": (3,), "tissue_class": "mineral",
  "variant": None, "variant_reason": None,
  "note": "the HAP registry: the mineral rung 3"},
 {"concept_id": WHOLE_BODY, "name": "whole body", "tree": "both",
  "primary_rung": 0, "rungs": (0,), "tissue_class": "whole",
  "variant": "diagnose", "variant_reason": (
   "the whole body is the field's ground (the vacuum return, rung 0); its op "
   "is the SCOUT — it reads, it does not heal"),
  "note": "the union of all 2,234 meshes; the field's ground"},
)


# ---------------------------------------------------------------------------
# The records
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Mesh:
 """One BodyParts3D mesh (the geometry the address paints)."""

 file_id: str
 concept_id: str
 tree: str
 repr_id: str
 name: str
 bounds: tuple | None
 volume_cm3: float | None
 bytes: int
 source: str


@dataclass(frozen=True)
class AddressRow:
 """One CURATED address (the declared structure -> dispatch address)."""

 concept_id: str
 name: str
 tree: str
 repr_ids: tuple[str, ...]
 file_ids: tuple[str, ...]
 primary_rung: int
 rungs: tuple[int, ...]
 digit_nominal: int
 variant: str
 op: str
 tissue_class: str
 source: str
 grade: str
 note: str
 variant_reason: str | None
 law: str
 validated: bool = True


# ---------------------------------------------------------------------------
# The OBJ header (the self-describing address)
# ---------------------------------------------------------------------------
_OBJ_PATTERNS = {
 "file_id": re.compile(r"^#\s*File ID\s*:\s*(\S+)"),
 "repr_id": re.compile(r"^#\s*Representation ID\s*:\s*(\S+)"),
 "build_up": re.compile(r"^#\s*Build-up logic\s*:\s*(.+?)\s*$"),
 "concept_id": re.compile(r"^#\s*Concept ID\s*:\s*(\S+)"),
 "name": re.compile(r"^#\s*English name\s*:\s*(.+?)\s*$"),
 "bounds": re.compile(
  r"^#\s*Bounds\(mm\)\s*:\s*\(([^)]*)\)\s*-\s*\(([^)]*)\)"),
 "volume": re.compile(r"^#\s*Volume\(cm3\)\s*:\s*([0-9.eE+-]+)"),
}


def parse_obj_header(text: str) -> dict:
 """Parse an OBJ header's self-describing address (the ``# `` comment lines).

 Every BodyParts3D OBJ carries its own address in its header comments
 (``docs/2026-11-19-H-bodyparts3d-and-display.md`` §2.2). The parse is
 lenient: an absent field is ``None`` (never invented).
 """
 out: dict = {}
 for line in text.splitlines():
  for key, pat in _OBJ_PATTERNS.items():
   if key == "bounds" or key in out:
    continue
   m = pat.match(line)
   if m:
    out[key] = m.group(1).strip() if m.groups() else True
  m = _OBJ_PATTERNS["bounds"].match(line)
  if m and "bounds" not in out:
   try:
    lo = tuple(float(x) for x in m.group(1).split(","))
    hi = tuple(float(x) for x in m.group(2).split(","))
    out["bounds"] = (lo, hi)
   except (TypeError, ValueError):
    out["bounds"] = None
 if "volume" in out:
  try:
   out["volume"] = float(out["volume"])
  except (TypeError, ValueError):
   out["volume"] = None
 return out


def _read_obj_header(zf: zipfile.ZipFile, name: str) -> dict:
 """Read + parse one OBJ's header from the archive (never extracted)."""
 with zf.open(name) as f:
  data = f.read(4096).decode("utf-8", "replace")
 return parse_obj_header(data)


def _read_tsv(path: Path) -> list[dict] | None:
 """Read a tab-separated metadata table (the header row + the data rows).

 An absent file is ``None`` (absent is spoken, Law 171) — the loader marks
 the rows that depend on it ``[DECLARED]`` rather than inventing them.
 """
 if not path.exists():
  return None
 lines = path.read_text(encoding="utf-8").splitlines()
 if not lines:
  return None
 hdr = lines[0].split("\t")
 rows: list[dict] = []
 for line in lines[1:]:
  if not line.strip():
   continue
  parts = line.split("\t")
  parts += [""] * (len(hdr) - len(parts))
  rows.append(dict(zip(hdr, parts)))
 return rows


def _refusal(code: str, reason: str, **extra) -> dict:
 """The sealed-refusal envelope (every refusal carries the never-zero floor)."""
 d = {"ok": False, "refused": True, "refusal_code": code,
  "refusal_reason": reason, "floor": PHI_INV}
 d.update(extra)
 return d


# ---------------------------------------------------------------------------
# The archive loader
# ---------------------------------------------------------------------------
class AddressBook:
 """The BodyParts3D address book: the archive index + the declared mapping.

 ``ok`` is False when a curated row does not match the archive (or the
 archive is absent) — the book is then UNUSABLE as an address surface (the
 CLI refuses); the ``problems`` list speaks every mismatch.
 """

 def __init__(self, archive_dir: Path | None = None,
   declared: tuple[dict, ...] = DECLARED_STRUCTURE_CLASSES):
  self.archive_dir = Path(archive_dir) if archive_dir is not None else ARCHIVE_DIR
  self.problems: list[str] = []
  self.mesh_index: dict[str, Mesh] = {}
  self.mesh_trees: dict[str, set[str]] = {}
  self.zip_concepts: dict[str, set[str]] = {"isa": set(), "partof": set()}
  self.zip_unassigned: dict[str, list[str]] = {"isa": [], "partof": []}
  self.concepts: dict[str, dict] = {}
  self.hierarchy: dict[str, list[str]] = {}
  self.rows: list[AddressRow] = []
  self._by_concept: dict[str, AddressRow] = {}
  self._by_repr: dict[str, str] = {}
  self._by_file: dict[str, str] = {}
  self._by_name: dict[str, list[str]] = {}
  self._load_archive()
  self._load_tables()
  self._build_rows(declared)
  self._index_rows()

 # -- the archive ---------------------------------------------------------
 def _load_archive(self) -> None:
  """Read the two ZIPs' OBJ headers (the mesh set + the self-describing
  address). The IS-A archive is the mesh set; the PART-OF archive is a
  strict subset (the same ``FJ`` ids, a different ``BP`` id)."""
  for tree, zname in (("partof", PARTOF_ZIP), ("isa", ISA_ZIP)):
   zpath = self.archive_dir / zname
   if not zpath.exists():
    self.problems.append(f"the archive {zname} is absent "
     f"({zpath}) — the mesh set is INCOMPLETE (absent is spoken, Law 171)")
    continue
   with zipfile.ZipFile(zpath) as zf:
    for name in zf.namelist():
     if not name.lower().endswith(".obj"):
      continue
     info = zf.getinfo(name)
     hdr = _read_obj_header(zf, name)
     fid = hdr.get("file_id") or Path(name).stem
     cid = hdr.get("concept_id") or ""
     mesh = Mesh(
      file_id=fid, concept_id=cid, tree=tree,
      repr_id=hdr.get("repr_id") or "",
      name=hdr.get("name") or "",
      bounds=hdr.get("bounds"), volume_cm3=hdr.get("volume"),
      bytes=int(info.file_size),
      source=f"{zname}:{name}",
     )
     # the IS-A archive is the mesh set: it WINS over the PART-OF entry
     # (the same FJ id; the IS-A repr id is the canonical one). The per-tree
     # membership is tracked separately (the PART-OF subset finding, §2.5).
     self.mesh_trees.setdefault(fid, set()).add(tree)
     if cid:
      self.zip_concepts[tree].add(cid)
     else:
      # a mesh whose header carries an EMPTY Concept ID (the archive's
      # unassigned meshes; the design's §2.1 count treats the empty header
      # as one id — the strict non-empty count is reported separately).
      self.zip_unassigned[tree].append(fid)
     prev = self.mesh_index.get(fid)
     if prev is None or (prev.tree == "partof" and tree == "isa"):
      self.mesh_index[fid] = mesh
     self._concept_acc(cid, name=hdr.get("name") or "",
      tree=tree, repr_id=hdr.get("repr_id") or "", file_id=fid,
      source=f"{zname}:{name}")

 def _concept_acc(self, concept_id: str, name: str, tree: str,
   repr_id: str, file_id: str, source: str) -> None:
  """Accumulate one concept's archive facts (the merge point)."""
  if not concept_id:
   return
  c = self.concepts.setdefault(concept_id, {
   "name": name, "trees": set(), "repr": {}, "file_ids": set(),
   "sources": set(), "names": set()})
  c["trees"].add(tree)
  if repr_id:
   c["repr"][tree] = repr_id
  if file_id:
   c["file_ids"].add(file_id)
  if name:
   c["names"].add(name)
  c["sources"].add(source)

 def _load_tables(self) -> None:
  """Read the metadata tables (the parts lists + the element tables + the
  inclusion relations). An absent table is spoken; the rows that depend on
  it are marked ``[DECLARED]``."""
  self._tables: dict[str, list[dict] | None] = {}
  for tree in ("isa", "partof"):
   parts = _read_tsv(self.archive_dir / PARTS_LISTS[tree])
   self._tables[PARTS_LISTS[tree]] = parts
   if parts is None:
    self.problems.append(f"the table {PARTS_LISTS[tree]} is absent "
     f"({self.archive_dir / PARTS_LISTS[tree]}) — the concept list is "
     f"INCOMPLETE (the rows are [DECLARED], Law 171)")
   else:
    for r in parts:
     self._concept_acc(r.get("concept id", ""),
      name=r.get("en", ""), tree=tree,
      repr_id=r.get("representation id", ""), file_id="",
      source=PARTS_LISTS[tree])
   elem = _read_tsv(self.archive_dir / ELEMENT_TABLES[tree])
   self._tables[ELEMENT_TABLES[tree]] = elem
   if elem is None:
    self.problems.append(f"the table {ELEMENT_TABLES[tree]} is absent "
     f"({self.archive_dir / ELEMENT_TABLES[tree]}) — the mesh expansion is "
     f"INCOMPLETE (the rows are [DECLARED], Law 171)")
   else:
    for r in elem:
     self._concept_acc(r.get("concept id", ""),
      name=r.get("name", ""), tree=tree, repr_id="",
      file_id=r.get("element file id", ""),
      source=ELEMENT_TABLES[tree])
   inc = _read_tsv(self.archive_dir / INCLUSION_TABLES[tree])
   self._tables[INCLUSION_TABLES[tree]] = inc
   if inc is None:
    self.problems.append(f"the table {INCLUSION_TABLES[tree]} is absent "
     f"({self.archive_dir / INCLUSION_TABLES[tree]}) — the hierarchy is "
     f"INCOMPLETE (the rows are [DECLARED], Law 171)")
   else:
    for r in inc:
     self.hierarchy.setdefault(r.get("parent id", ""), []).append(
      r.get("child id", ""))

 # -- the declared rows ---------------------------------------------------
 def _build_rows(self, declared: tuple[dict, ...]) -> None:
  """Build the curated address rows, VALIDATING each against the archive."""
  from phibed.nanobots import squads
  from phibed.nanobots import waver

  for d in declared:
   cid = str(d["concept_id"])
   if cid == WHOLE_BODY:
    file_ids = tuple(sorted(self.mesh_index))
    row = AddressRow(
     concept_id=cid, name=str(d["name"]), tree=str(d["tree"]),
     repr_ids=(), file_ids=file_ids,
     primary_rung=int(d["primary_rung"]),
     rungs=tuple(int(r) for r in d["rungs"]),
     digit_nominal=digit_from_coherence(HEALTHY_BASELINE),
     variant=str(d["variant"] or squads.assign_type(int(d["primary_rung"]))),
     op=waver.VARIANTS[str(d["variant"] or
      squads.assign_type(int(d["primary_rung"])))]["op"],
     tissue_class=str(d["tissue_class"]),
     source=("docs/2026-11-19-H-bodyparts3d-and-display.md §3.4 (the "
      "starter table) + register/gene_tables.py:151-182 (the rung role)"),
     grade="[DECLARED]", note=str(d["note"]),
     variant_reason=d.get("variant_reason"),
     law=_law(int(d["primary_rung"]),
      str(d["variant"] or squads.assign_type(int(d["primary_rung"]))),
      str(d["tissue_class"])),
     validated=True)
    self.rows.append(row)
    continue
   c = self.concepts.get(cid)
   if c is None:
    self.problems.append(f"the declared structure {cid} ({d['name']!r}) is "
     f"ABSENT from the archive — the address is REFUSED (never an invented "
     f"address, Law 171)")
    continue
   name = str(d["name"])
   names = {n.lower() for n in c["names"]} | {c["name"].lower()}
   if name.lower() not in names:
    self.problems.append(f"the declared structure {cid} is named "
     f"{sorted(c['names'])!r} in the archive, not {name!r} — the row is "
     f"REFUSED (never a silent rename, Law 171)")
    continue
   tree = str(d["tree"])
   if tree != "both" and tree not in c["trees"]:
    self.problems.append(f"the declared structure {cid} ({name!r}) is in the "
     f"tree(s) {sorted(c['trees'])}, not {tree!r} — the row is REFUSED "
     f"(never a silent re-tree, Law 171)")
    continue
   file_ids = tuple(sorted(c["file_ids"]))
   missing = [f for f in file_ids if f not in self.mesh_index]
   if missing:
    self.problems.append(f"the declared structure {cid} ({name!r}) carries "
     f"{len(missing)} mesh id(s) absent from the archive (e.g. "
     f"{missing[:3]}) — the row is REFUSED (never an invented mesh, "
     f"Law 171)")
    continue
   variant = str(d["variant"] or squads.assign_type(int(d["primary_rung"])))
   row = AddressRow(
    concept_id=cid, name=name, tree=tree,
    repr_ids=tuple(sorted(c["repr"].values())), file_ids=file_ids,
    primary_rung=int(d["primary_rung"]),
    rungs=tuple(int(r) for r in d["rungs"]),
    digit_nominal=digit_from_coherence(HEALTHY_BASELINE),
    variant=variant, op=waver.VARIANTS[variant]["op"],
    tissue_class=str(d["tissue_class"]),
    source=("docs/2026-11-19-H-bodyparts3d-and-display.md §3.4 (the "
     "starter table) + register/gene_tables.py:151-182 (the rung role) + "
     "nanobots/waver.py:91-168 (the variant)"),
    grade="[DECLARED]", note=str(d["note"]),
    variant_reason=d.get("variant_reason"),
    law=_law(int(d["primary_rung"]), variant, str(d["tissue_class"])),
    validated=True)
   self.rows.append(row)

 def _index_rows(self) -> None:
  """Index the curated rows by concept / repr / file / name.

  The mesh's OWN header concept is the precise ``FJ`` answer; the curated
  rows fill the gaps (the meshes whose header Concept ID is empty). The
  whole-body row (the union of all meshes) is NEVER allowed to shadow a
  specific concept.
  """
  for row in self.rows:
   self._by_concept[row.concept_id] = row
   for r in row.repr_ids:
    self._by_repr.setdefault(r, row.concept_id)
   for f in row.file_ids:
    self._by_file.setdefault(f, row.concept_id)
   self._by_name.setdefault(row.name.lower(), []).append(row.concept_id)
  # the archive's full name index (every concept; the curated subset is the
  # address surface, the rest is the named geometry without a declared rung)
  for cid, c in self.concepts.items():
   for n in c["names"]:
    self._by_name.setdefault(n.lower(), []).append(cid)
  # the mesh's own header concept WINS (the precise FJ answer)
  for fid, mesh in self.mesh_index.items():
   if mesh.concept_id:
    self._by_file[fid] = mesh.concept_id

 # -- the resolution ------------------------------------------------------
 def _resolve(self, name: str) -> dict:
  """The resolve chain: FMA id -> BP id -> FJ id -> exact name -> alias.

  A name that is not unique is REFUSED (never a silent first hit); an
  unknown key is REFUSED (never an invented structure).
  """
  key = str(name).strip()
  if not key:
   return _refusal(R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED,
    "the structure key is EMPTY — the lookup is REFUSED (never an invented "
    "structure, Law 171)")
  up = key.upper()
  if up.startswith("FMA") and up[3:].isdigit():
   if up in self.concepts:
    return self._structure_hit(up)
   return _refusal(R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED,
    f"the concept id {key!r} is not in the BodyParts3D archive — the "
    f"lookup is REFUSED (never an invented structure, Law 171)")
  if up.startswith("BP") and up[2:].isdigit():
   cid = self._by_repr.get(up)
   if cid:
    return self._structure_hit(cid)
   return _refusal(R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED,
    f"the representation id {key!r} is not in the BodyParts3D archive — "
    f"the lookup is REFUSED (never an invented structure, Law 171)")
  if up.startswith("FJ") and up[2:].isdigit():
   cid = self._by_file.get(up)
   # the mesh's OWN header concept is the precise answer
   mesh = self.mesh_index.get(up)
   if mesh is not None:
    return self._mesh_hit(mesh)
   if cid:
    return self._structure_hit(cid)
   return _refusal(R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED,
    f"the mesh id {key!r} is not in the BodyParts3D archive — the lookup "
    f"is REFUSED (never an invented structure, Law 171)")
  if key in ALIASES:
   return self._structure_hit(ALIASES[key])
  if key == WHOLE_BODY:
   return self._structure_hit(WHOLE_BODY)
  hits = self._by_name.get(key.lower(), [])
  # de-duplicate (a concept may be indexed under several names)
  uniq = sorted(set(hits))
  if len(uniq) == 1:
   return self._structure_hit(uniq[0])
  if len(uniq) > 1:
   return _refusal(R2_ATLAS_AMBIGUOUS_NAME_REFUSED,
    f"the name {key!r} matches {len(uniq)} structures "
    f"({[self._label(c) for c in uniq[:6]]}) — the lookup is REFUSED "
    f"(never a silent first hit, Law 171)", matches=uniq)
  return _refusal(R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED,
   f"the structure {key!r} is not in the BodyParts3D archive — the lookup "
   f"is REFUSED (never an invented structure, Law 171)")

 def _label(self, concept_id: str) -> str:
  if concept_id == WHOLE_BODY:
   return "whole body (*)"
  c = self.concepts.get(concept_id) or {}
  return f"{concept_id} {c.get('name', '')!r}".strip()

 def _structure_hit(self, concept_id: str) -> dict:
  """The hit envelope: the archive structure + the curated address (if any)."""
  if concept_id == WHOLE_BODY:
   structure = {
    "concept_id": WHOLE_BODY, "name": "whole body", "tree": "both",
    "repr_ids": [], "file_ids": sorted(self.mesh_index),
    "n_meshes": len(self.mesh_index), "grade": "[VALIDATED]",
    "source": "the union of the IS-A + PART-OF archives",
   }
  else:
   c = self.concepts.get(concept_id)
   if c is None:
    return _refusal(R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED,
     f"the concept {concept_id!r} is not in the archive — the lookup is "
     f"REFUSED (never an invented structure, Law 171)")
   structure = {
    "concept_id": concept_id, "name": c["name"],
    "tree": ("both" if len(c["trees"]) > 1 else sorted(c["trees"])[0]),
    "repr_ids": sorted(c["repr"].values()),
    "file_ids": sorted(c["file_ids"]),
    "n_meshes": len(c["file_ids"]),
    "grade": "[VALIDATED]",
    "source": sorted(c["sources"]),
   }
  row = self._by_concept.get(concept_id)
  address = None if row is None else _address_dict(row)
  return {"ok": True, "refused": False, "structure": structure,
   "address": address, "grade": structure["grade"]}

 def _mesh_hit(self, mesh: Mesh) -> dict:
  """A hit on a mesh id that is not in a curated row (the named geometry
  without a declared address)."""
  return {"ok": True, "refused": False,
   "structure": {
    "concept_id": mesh.concept_id, "name": mesh.name, "tree": mesh.tree,
    "repr_ids": [mesh.repr_id], "file_ids": [mesh.file_id],
    "n_meshes": 1, "grade": "[VALIDATED]",
    "source": [mesh.source]},
   "address": None, "grade": "[VALIDATED]"}

 def lookup(self, name: str) -> dict:
  """Resolve a structure by FMA id | BP id | FJ id | exact name | alias.

  Returns ``{"ok": True, "structure": {...}, "address": {...}|None}`` or a
  sealed refusal. ``address`` is None when the structure is known to the
  archive but carries NO declared address (use ``address_of`` for the
  dispatch address; it refuses rather than inventing one).
  """
  return self._resolve(name)

 def address_of(self, name: str, coherence: float | None = None) -> dict:
  """The ``(rung, digit, variant, law)`` dispatch address of a structure.

  The rung is the declared primary rung; the digit is the LIVE DBW digit
  ``digit_from_coherence(C)`` (the nominal digit at the healthy baseline
  when no coherence is supplied); the variant is the declared variant (the
  built ``squads.assign_type(rung)`` by default). A structure with no
  declared address is REFUSED — never an invented rung.
  """
  hit = self._resolve(name)
  if hit.get("refused"):
   return hit
  addr = hit.get("address")
  if addr is None:
   s = hit["structure"]
   return _refusal(R2_ATLAS_NO_DECLARED_ADDRESS_REFUSED,
    f"the structure {s['concept_id']} ({s['name']!r}) is known to the "
    f"archive but carries NO declared address — the address is REFUSED "
    f"(never an invented rung, Law 171)",
    structure=s)
  c = float(HEALTHY_BASELINE if coherence is None else coherence)
  out = dict(addr)
  out["digit"] = digit_from_coherence(c)
  out["coherence"] = c
  out["structure"] = hit["structure"]
  return {"ok": True, "refused": False, **out}

 def row(self, concept_id: str) -> dict | None:
  """The curated address row's dict (or None — absent is spoken)."""
  r = self._by_concept.get(str(concept_id))
  return None if r is None else _address_dict(r)

 def structures_at_rung(self, rung: int) -> dict:
  """The curated structures whose PRIMARY rung is ``rung`` (the dispatch
  address's rung; the secondaries ride in the row's ``rungs``)."""
  try:
   n = int(rung)
  except (TypeError, ValueError):
   return _refusal(R2_ATLAS_RUNG_RANGE_REFUSED,
    f"the rung {rung!r} is not an integer — the query is REFUSED "
    f"(never a wrapped/negative index, Law 171)")
  if n not in range(len(COMPENDIUM_LADDER)):
   return _refusal(R2_ATLAS_RUNG_RANGE_REFUSED,
    f"the rung {n!r} is outside the COMPENDIUM_LADDER's body rungs 0.."
    f"{len(COMPENDIUM_LADDER) - 1} — the query is REFUSED (Law 171)")
  rows = [r for r in self.rows if r.primary_rung == n]
  return {"ok": True, "refused": False, "rung": n,
   "role": str(COMPENDIUM_LADDER[n]["role"]),
   "rung_hz": float(ladder_rung_hz(n)),
   "depth": float(ladder_depth(n)),
   "invariant_hz": float(ladder_rung_hz(n)) * float(ladder_depth(n)),
   "n": len(rows),
   "structures": [_address_dict(r) for r in rows]}

 def list_addresses(self) -> dict:
  """Every curated address (the declared table)."""
  return {"ok": True, "refused": False, "schema": SCHEMA,
   "n": len(self.rows), "addresses": [_address_dict(r) for r in self.rows]}

 # -- the expansion -------------------------------------------------------
 def children(self, concept_id: str) -> list[str]:
  """The direct children of a concept in the PART-OF hierarchy."""
  return list(self.hierarchy.get(str(concept_id), []))

 def expand(self, concept_id: str) -> dict:
  """The whole -> its meshes: the concept + its descendant concepts
  (transitive over the PART-OF inclusion relation)."""
  cid = ALIASES.get(str(concept_id), str(concept_id))
  if cid == WHOLE_BODY:
   structures = []
   for c, cc in sorted(self.concepts.items()):
    if not cc["file_ids"]:
     continue
    structures.append({
     "concept_id": c, "name": cc["name"],
     "tree": ("both" if len(cc["trees"]) > 1 else sorted(cc["trees"])[0]),
     "repr_ids": sorted(cc["repr"].values()),
     "file_ids": sorted(cc["file_ids"]),
     "n_meshes": len(cc["file_ids"]), "grade": "[VALIDATED]",
     "source": sorted(cc["sources"])})
   return {"ok": True, "refused": False, "concept_id": cid,
    "n_descendants": len(structures), "structures": structures}
  seen: list[str] = []
  stack = [cid]
  while stack:
   cur = stack.pop(0)
   if cur in seen:
    continue
   seen.append(cur)
   stack = self.children(cur) + stack
  structures = []
  for c in seen:
   if c == WHOLE_BODY:
    continue
   cc = self.concepts.get(c)
   if cc is None:
    continue
   structures.append({
    "concept_id": c, "name": cc["name"],
    "tree": ("both" if len(cc["trees"]) > 1 else sorted(cc["trees"])[0]),
    "repr_ids": sorted(cc["repr"].values()),
    "file_ids": sorted(cc["file_ids"]),
    "n_meshes": len(cc["file_ids"]), "grade": "[VALIDATED]",
    "source": sorted(cc["sources"])})
  return {"ok": True, "refused": False, "concept_id": cid,
   "n_descendants": len(seen) - 1, "structures": structures}

 def meshes(self, concept_id: str) -> dict:
  """The geometry a concept's address paints: the union of its own +
  its descendants' element meshes. The whole-body key ``*`` is the union
  of the whole archive (2,234)."""
  cid = ALIASES.get(str(concept_id), str(concept_id))
  if cid == WHOLE_BODY:
   out = sorted(self.mesh_index)
   return {"ok": True, "refused": False, "concept_id": cid,
    "n_meshes": len(out), "file_ids": out}
  ex = self.expand(concept_id)
  if ex.get("refused"):
   return ex
  out: set[str] = set()
  for s in ex["structures"]:
   out.update(s["file_ids"])
  return {"ok": True, "refused": False, "concept_id": str(concept_id),
   "n_meshes": len(out), "file_ids": sorted(out)}

 def mesh_header(self, file_id: str) -> dict | None:
  """The parsed OBJ header of a mesh (the bounds/volume the anatomy check
  reads); None when the mesh is absent (absent is spoken)."""
  return self.mesh_index.get(str(file_id).upper())

 # -- the counts + the artefact ------------------------------------------
 def archive_counts(self) -> dict:
  """The REAL archive counts, quoted from the bytes on disk + the source
  paths. This is the honest grade ``[VALIDATED]``."""
  isa_zp = self.archive_dir / ISA_ZIP
  po_zp = self.archive_dir / PARTOF_ZIP
  isa_mesh = {f for f, trees in self.mesh_trees.items() if "isa" in trees}
  po_mesh = {f for f, trees in self.mesh_trees.items() if "partof" in trees}
  # the per-tree mesh sets (the PART-OF subset finding, §2.5)
  isa_only = isa_mesh - po_mesh
  source_paths = {"isa_zip": str(isa_zp), "partof_zip": str(po_zp)}
  for tree in ("isa", "partof"):
   for kind, table in (("parts_list", PARTS_LISTS[tree]),
    ("element_parts", ELEMENT_TABLES[tree]),
    ("inclusion_relation", INCLUSION_TABLES[tree])):
    source_paths[f"{tree}__{kind}"] = str(self.archive_dir / table)
  return {
   "schema": SCHEMA,
   "archive_dir": str(self.archive_dir),
   "source_paths": source_paths,
   "bytes": {"isa_zip": (isa_zp.stat().st_size if isa_zp.exists() else None),
    "partof_zip": (po_zp.stat().st_size if po_zp.exists() else None)},
   "isa": _tree_counts(self, "isa"),
   "partof": _tree_counts(self, "partof"),
   "union": {
    "distinct_fj": len(self.mesh_index),
    "isa_only_fj": len(isa_only),
    "partof_only_fj": len(po_mesh - isa_mesh),
    "partof_subset_of_isa": po_mesh <= isa_mesh,
    "distinct_concepts": len(self.concepts),
   },
   "curated": {
    "n_rows": len(self.rows),
    "n_validated": sum(1 for r in self.rows if r.validated),
    "by_rung": {str(n): sum(1 for r in self.rows if r.primary_rung == n)
     for n in range(len(COMPENDIUM_LADDER))},
   },
   "ok": self.ok,
   "problems": list(self.problems),
   "note": ("the design's §2.1 quotes 1,659 / 839 unique Concept IDs for the "
    "two ZIPs; the STRICT non-empty count is 1,658 / 838 — the 17 / 2 "
    "meshes whose OBJ headers carry an EMPTY Concept ID are reported as "
    "zip_unassigned_meshes (the §2.1 figure counts the empty header as one "
    "id). The parts lists carry MORE concepts (2,905 / 1,368) because they "
    "include the compound concepts that have no mesh."),
   "grade": "[VALIDATED]",
   "law": ("the archive's counts are READ from the bytes on disk (the ZIP "
    "central directories + the OBJ headers + the metadata tables); the "
    "curated mapping is [DECLARED] (the design's §3.4); Law 171 (the "
    "never-zero floor)"),
  }

 @property
 def ok(self) -> bool:
  """True when the archive is present + every curated row validated."""
  return (not self.problems) and bool(self.mesh_index)

 def write_declared(self, path: Path | None = None) -> dict:
  """Write the ``declared`` table artefact (the curated mapping, CSV)."""
  p = Path(path) if path is not None else RESULTS_DIR / "address_book_declared.csv"
  p.parent.mkdir(parents=True, exist_ok=True)
  cols = ("concept_id", "name", "tree", "repr_ids", "file_ids",
   "primary_rung", "rungs", "digit_nominal", "variant", "op",
   "tissue_class", "source", "grade", "variant_reason", "note", "law")
  with p.open("w", encoding="utf-8", newline="") as f:
   w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
   w.writeheader()
   for r in self.rows:
    w.writerow({
     "concept_id": r.concept_id, "name": r.name, "tree": r.tree,
     "repr_ids": ";".join(r.repr_ids),
     "file_ids": ";".join(r.file_ids),
     "primary_rung": r.primary_rung,
     "rungs": ";".join(str(x) for x in r.rungs),
     "digit_nominal": r.digit_nominal, "variant": r.variant, "op": r.op,
     "tissue_class": r.tissue_class, "source": r.source, "grade": r.grade,
     "variant_reason": (r.variant_reason or ""), "note": r.note,
     "law": r.law})
  return {"ok": True, "path": str(p), "n_rows": len(self.rows)}

 def write_counts(self, path: Path | None = None) -> dict:
  """Write the real archive counts (JSON; the source of the honest grade)."""
  p = Path(path) if path is not None else RESULTS_DIR / "address_book_counts.json"
  p.parent.mkdir(parents=True, exist_ok=True)
  p.write_text(json.dumps(self.archive_counts(), indent=2,
   ensure_ascii=False, default=str), encoding="utf-8")
  return {"ok": True, "path": str(p)}

 def write_artefacts(self) -> dict:
  """Write both declared artefacts under ``phibed/atlas/results/``."""
  return {"declared": self.write_declared(), "counts": self.write_counts()}


def _tree_counts(book: "AddressBook", tree: str) -> dict:
 """The per-tree counts (the files / the concepts / the meshes / the rows)."""
 parts = book._tables.get(PARTS_LISTS[tree])
 elem = book._tables.get(ELEMENT_TABLES[tree])
 inc = book._tables.get(INCLUSION_TABLES[tree])
 mesh_ids = {f for f, trees in book.mesh_trees.items() if tree in trees}
 concepts = {cid for cid, c in book.concepts.items() if tree in c["trees"]}
 return {
  "zip_entries": len(mesh_ids),
  "zip_concepts": len(book.zip_concepts.get(tree, set())),
  "zip_unassigned_meshes": len(book.zip_unassigned.get(tree, [])),
  "parts_concepts": len(concepts),
  "parts_rows": (len(parts) if parts is not None else None),
  "element_rows": (len(elem) if elem is not None else None),
  "inclusion_rows": (len(inc) if inc is not None else None),
  "distinct_fj": len(mesh_ids),
 }


def _address_dict(row: AddressRow) -> dict:
 """The curated row as a JSON-safe dict (the dispatch address)."""
 return {
  "concept_id": row.concept_id, "name": row.name, "tree": row.tree,
  "repr_ids": list(row.repr_ids), "file_ids": list(row.file_ids),
  "n_meshes": len(row.file_ids),
  "primary_rung": row.primary_rung, "rung": row.primary_rung,
  "rungs": list(row.rungs),
  "digit_nominal": row.digit_nominal, "variant": row.variant,
  "op": row.op, "tissue_class": row.tissue_class,
  "rung_hz": float(ladder_rung_hz(row.primary_rung)),
  "depth": float(ladder_depth(row.primary_rung)),
  "invariant_hz": (float(ladder_rung_hz(row.primary_rung))
   * float(ladder_depth(row.primary_rung))),
  "source": row.source, "grade": row.grade, "note": row.note,
  "variant_reason": row.variant_reason, "law": row.law,
  "validated": row.validated,
 }


def _law(primary_rung: int, variant: str, tissue_class: str) -> str:
 """The row's law string (the rung role + the variant + the ladder + the
 never-zero floor; woven from the built modules, never re-declared)."""
 from phibed.nanobots import waver
 role = str(COMPENDIUM_LADDER[int(primary_rung)]["role"])
 role_src = str(COMPENDIUM_LADDER[int(primary_rung)]["source"])
 return (
  f"the rung {primary_rung} = the COMPENDIUM_LADDER role "
  f"{role!r} ({role_src}) — the tissue class {tissue_class!r}; "
  f"the variant {variant!r} ({waver.VARIANTS[variant]['op']}) / "
  f"{waver.VARIANTS[variant]['law']}; "
  "Law 2394/2395 (the geometric 528·φⁿ ladder + the depth φ^(9−n); the "
  "invariant 528·φ⁹ = 40,134.946166 Hz conserved on the rung); "
  "the DBW codec (digits 1-9, no zero, Law 171); "
  "Law 171 (the never-zero φ⁻¹ floor)"
 )


# ---------------------------------------------------------------------------
# The loader (a module-level cache — the archive is read once per process)
# ---------------------------------------------------------------------------
_BOOK_CACHE: dict[str, AddressBook] = {}


def load_address_book(archive_dir: Path | None = None,
  declared: tuple[dict, ...] = DECLARED_STRUCTURE_CLASSES,
  reload: bool = False) -> AddressBook:
 """Load the address book (the archive + the declared mapping).

 The book is cached per ``archive_dir`` (the archive read is ~1 s); pass
 ``reload=True`` for a fresh read (the count test's falsifier).
 """
 key = str(Path(archive_dir) if archive_dir is not None else ARCHIVE_DIR)
 if not reload and key in _BOOK_CACHE:
  return _BOOK_CACHE[key]
 book = AddressBook(archive_dir=archive_dir, declared=declared)
 _BOOK_CACHE[key] = book
 return book


def declaration() -> str:
 """The honesty: the DECLARED mapping + the VALIDATED archive + the floor."""
 return (
  "the ADDRESS BOOK is a DECLARED, CURATED table mapping each named "
  "BodyParts3D structure onto the bed's (rung, digit, variant) dispatch "
  "address — the field's own DECLARED map, not a fitted map, not a training "
  "set; "
  "the archive's bytes (the ZIPs + the OBJ headers + the metadata tables) "
  "are [VALIDATED] (read this session); the structure -> rung mapping is "
  "[DECLARED] (the curated starter table, the design's §3.4; the rule is "
  "the COMPENDIUM_LADDER role that names the structure's dominant "
  "tissue/scale); "
  "the rung is the COMPENDIUM_LADDER role (register/gene_tables.py:151-182); "
  "the digit is the LIVE DBW digit digit_from_coherence(C) = "
  "clamp(round(C·9),1,9) (the nominal digit at the healthy coupled baseline "
  f"{HEALTHY_BASELINE} is {digit_from_coherence(HEALTHY_BASELINE)}); "
  "the variant defaults to squads.assign_type(rung) (nanobots/squads.py:"
  "62-76) and the op is the waver's VARIANTS[variant]['op']; "
  "a structure that is known to the archive but carries NO declared address "
  "is REFUSED (never an invented rung); an unknown/ambiguous name is "
  "REFUSED (never a silent first hit); "
  f"the floor is the φ-ground φ⁻¹ = {PHI_INV:.15g} (Law 171), never zero; "
  f"the deep floor is φ⁻³ = {VOID_GUARD:.15g}"
 )


if __name__ == "__main__": # pragma: no cover
 book = load_address_book()
 c = book.archive_counts()
 print(f"atlas: {c['union']['distinct_fj']} meshes · "
  f"{c['isa']['concepts']} IS-A concepts · "
  f"{c['partof']['concepts']} PART-OF concepts · "
  f"{c['curated']['n_rows']} curated rows · ok={book.ok}")
 print(book.address_of("femur"))
 print(book.address_of("not a structure"))
