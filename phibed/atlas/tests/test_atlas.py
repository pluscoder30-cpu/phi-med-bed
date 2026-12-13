# phibed/atlas/tests/test_atlas.py
# -*- coding: utf-8 -*-
"""The ADDRESS BOOK + the REHEARSAL GATE — the proving tests.

The contract (each claim carries its falsified-if):

 (a) the ARCHIVE COUNTS are the REAL bytes on disk (the ZIPs' central
     directories + the OBJ headers + the metadata tables) — FALSIFIED IF a
     count differs from the archive;
 (b) the ADDRESS BOOK resolves a known structure by FMA id / BP id / FJ id /
     exact English name and REFUSES an unknown name (never invented) —
     FALSIFIED IF an unknown name resolves or a known one is refused;
 (c) the RUNG / DIGIT / VARIANT / LAW are consistent (the COMPENDIUM_LADDER
     role + the DBW codec + the waver's variant + the legality table) —
     FALSIFIED IF a row's rung is off the ladder, its digit is not the codec
     reading, its variant is not the built assignment, or its op is illegal
     on its tissue class;
 (d) the REHEARSAL PASSES a legal program and REFUSES an illegal one (the
     five checks), with a SEALED receipt — FALSIFIED IF the gate passes an
     illegal program or fails a legal one;
 (e) the NO-MUTATION rule: a rehearsal leaves the atlas + the program
     byte-identical — FALSIFIED IF any byte changes.

EVERY fixture is the build's own (the archive / seed / mission / program /
waver / healing / receipts); nothing is invented.
"""
from __future__ import annotations

import copy
import json

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, PHI, PHI_INV, VOID_GUARD
from phibed.atlas import address_book as atlas_mod
from phibed.atlas import rehearse as rehearse_mod
from phibed.atlas.address_book import DECLARED_STRUCTURE_CLASSES
from phibed.datasets.healing import SESSION_CYCLES, restore
from phibed.nanobots import program as prog_mod
from phibed.nanobots import waver
from phibed.nanobots.registry import (
 DBW_DIGITS,
 LADDER_INVARIANT_HZ,
 digit_from_coherence,
)
from phibed.nanobots.results import run_mission
from phibed.register.dna_register import LiveEarModel
from phibed.register.gene_tables import COMPENDIUM_LADDER
from phibed.register.helix import ladder_depth, ladder_rung_hz
from phibed.register.seed import build_seed_readout


# ---------------------------------------------------------------------------
# The fixtures (the build's own)
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def book():
 """The address book (the module-scoped cache; the archive is read once)."""
 return atlas_mod.load_address_book()


@pytest.fixture(scope="module")
def person():
 return build_seed_readout(live_ear=LiveEarModel())["person"]


@pytest.fixture(scope="module")
def mission(person):
 return run_mission(person)


@pytest.fixture(scope="module")
def program(person, mission):
 """A legal NanobotProgram aimed at the femur (rung 3, digit 8)."""
 return prog_mod.build_program(person, mission=mission,
  technique="signature_match", rung=3, digit=8,
  name="PHIBED-PROG-LEFT-FEMUR-001")


# ---------------------------------------------------------------------------
# (a) the archive counts — the real bytes
# ---------------------------------------------------------------------------
def test_the_archive_counts_come_from_the_real_bytes():
 """H1 — the archive's real counts, quoted from the bytes on disk.

 FALSIFIED IF a count differs from the archive. The IS-A archive is the mesh
 set (2,234); the PART-OF archive is a strict subset (1,258); the union is
 2,234. The ZIPs' distinct non-empty Concept IDs are 1,658 / 838 (the 17 / 2
 meshes whose headers carry an EMPTY Concept ID are reported separately —
 the design's §2.1 figure of 1,659/839 counts the empty header as one id).
 """
 b = atlas_mod.AddressBook()  # a FRESH read of the real archive bytes
 c = b.archive_counts()
 assert b.ok is True, b.problems
 assert c["isa"]["zip_entries"] == 2234
 assert c["isa"]["distinct_fj"] == 2234
 assert c["isa"]["zip_concepts"] == 1658
 assert c["isa"]["zip_unassigned_meshes"] == 17
 assert c["isa"]["parts_rows"] == 2905
 assert c["isa"]["element_rows"] == 29549
 assert c["isa"]["inclusion_rows"] == 2904
 assert c["partof"]["zip_entries"] == 1258
 assert c["partof"]["distinct_fj"] == 1258
 assert c["partof"]["zip_concepts"] == 838
 assert c["partof"]["zip_unassigned_meshes"] == 2
 assert c["partof"]["parts_rows"] == 1368
 assert c["partof"]["element_rows"] == 17943
 assert c["partof"]["inclusion_rows"] == 1367
 assert c["union"]["distinct_fj"] == 2234
 assert c["union"]["isa_only_fj"] == 976
 assert c["union"]["partof_only_fj"] == 0
 assert c["union"]["partof_subset_of_isa"] is True
 # the source paths are quoted (the honest grade)
 assert c["source_paths"]["isa_zip"].endswith("isa_BP3D_4.0_obj_99.zip")
 assert c["bytes"]["isa_zip"] == 142903898
 assert c["bytes"]["partof_zip"] == 64888505


def test_the_curated_rows_all_validate_against_the_archive(book):
 """Every declared row's concept/name/tree/meshes match the archive.

 FALSIFIED IF a curated row is unvalidated (the book would be not-ok).
 """
 assert book.ok is True, book.problems
 c = book.archive_counts()
 assert c["curated"]["n_rows"] == len(DECLARED_STRUCTURE_CLASSES)
 assert c["curated"]["n_validated"] == c["curated"]["n_rows"]
 assert c["curated"]["n_validated"] == len(DECLARED_STRUCTURE_CLASSES)


# ---------------------------------------------------------------------------
# (b) the resolution
# ---------------------------------------------------------------------------
def test_a_known_structure_resolves_by_id_and_name(book):
 """H2 — a known structure resolves by FMA id / BP id / FJ id / exact name.

 FALSIFIED IF any key fails to resolve to the same concept.
 """
 by_name = book.lookup("femur")
 assert by_name["ok"] is True
 cid = by_name["structure"]["concept_id"]
 assert cid == "FMA9611"
 assert book.lookup("FMA9611")["structure"]["concept_id"] == cid
 assert book.lookup(cid)["structure"]["concept_id"] == cid
 repr_id = by_name["structure"]["repr_ids"][0]
 assert repr_id == "BP8921"
 assert book.lookup(repr_id)["structure"]["concept_id"] == cid
 file_id = by_name["structure"]["file_ids"][0]
 fj_hit = book.lookup(file_id)
 assert fj_hit["ok"] is True
 # the FJ resolves to the mesh's OWN header concept (the precise answer)
 assert fj_hit["structure"]["concept_id"] == book.mesh_header(file_id).concept_id
 # the address is carried on the hit
 assert by_name["address"]["rung"] == 3
 assert by_name["address"]["variant"] == "internal-heal"


def test_an_unknown_name_is_refused_never_invented(book):
 """H2 — an unknown name/id is REFUSED (never an invented structure).

 FALSIFIED IF an unknown key resolves.
 """
 for key in ("not a structure", "FMA99999999", "BP999999", "FJ99999",
             "the left femur of a giraffe"):
  hit = book.lookup(key)
  assert hit["refused"] is True, key
  assert hit["refusal_code"] == atlas_mod.R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED
  assert hit["floor"] == PHI_INV
  addr = book.address_of(key)
  assert addr["refused"] is True
  assert addr["refusal_code"] == atlas_mod.R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED


def test_an_ambiguous_name_is_refused_never_a_silent_first_hit():
 """H2 — a name matching two structures is REFUSED (never a silent first hit).

 FALSIFIED IF the lookup returns one of the two. The real archive's names are
 unique; the ambiguity is injected on a FRESH book (the rule's falsifier).
 """
 b = atlas_mod.AddressBook()  # a FRESH book (the module cache is untouched)
 b._by_name["femur"] = ["FMA9611", "FMA13303"]
 hit = b.lookup("femur")
 assert hit["refused"] is True
 assert hit["refusal_code"] == atlas_mod.R2_ATLAS_AMBIGUOUS_NAME_REFUSED
 assert set(hit["matches"]) == {"FMA9611", "FMA13303"}


def test_a_known_structure_without_a_declared_address_is_refused(book):
 """A structure known to the archive but NOT curated has no address.

 FALSIFIED IF the book invents a rung for an uncurated structure.
 """
 hit = book.lookup("FMA3710")  # 'vascular tree' — in the archive, not curated
 assert hit["ok"] is True
 assert hit["address"] is None
 addr = book.address_of("FMA3710")
 assert addr["refused"] is True
 assert addr["refusal_code"] == atlas_mod.R2_ATLAS_NO_DECLARED_ADDRESS_REFUSED


def test_the_whole_body_row_is_the_field_ground(book):
 """The whole-body row (concept '*') is rung 0 + the diagnose SCOUT.

 FALSIFIED IF the row is absent or its rung/variant differ.
 """
 addr = book.address_of("body")
 assert addr["ok"] is True
 assert addr["rung"] == 0
 assert addr["variant"] == "diagnose"
 assert addr["op"] == "recognize"
 assert addr["structure"]["n_meshes"] == 2234
 # the whole-body expansion is the union of the whole archive
 assert book.meshes("body")["n_meshes"] == 2234
 assert book.expand("body")["n_descendants"] == len(
  [c for c in book.concepts.values() if c["file_ids"]])


# ---------------------------------------------------------------------------
# (c) the rung / digit / variant / law consistency
# ---------------------------------------------------------------------------
def test_every_rows_rung_digit_variant_law_are_consistent(book):
 """H2 — the rung/digit/variant/op/law are consistent with the built modules.

 FALSIFIED IF a row's rung is off the ladder, its digit is not the codec
 reading of the healthy baseline, its variant is not a waver variant, its op
 is not the variant's op, or its op is illegal on the row's tissue class.
 """
 assert digit_from_coherence(atlas_mod.HEALTHY_BASELINE) == 8
 for row in book.list_addresses()["addresses"]:
  n = row["rung"]
  assert n in range(len(COMPENDIUM_LADDER))
  assert row["digit_nominal"] == 8
  assert row["digit_nominal"] == digit_from_coherence(
   atlas_mod.HEALTHY_BASELINE)
  assert row["variant"] in waver.VARIANT_KEYS
  assert row["op"] == waver.VARIANTS[row["variant"]]["op"]
  assert n in tuple(waver.VARIANTS[row["variant"]]["rungs"])
  assert row["tissue_class"] in rehearse_mod.TISSUE_CLASSES
  assert row["tissue_class"] in rehearse_mod.OP_LEGALITY.get(
   row["variant"], frozenset())
  # the law names the rung role + the variant's op
  assert str(COMPENDIUM_LADDER[n]["role"]) in row["law"]
  assert row["op"] in row["law"]
  # the ladder invariant is conserved on the row's rung
  assert abs(row["invariant_hz"] - LADDER_INVARIANT_HZ) <= (
   1e-9 * LADDER_INVARIANT_HZ)


def test_the_declared_variant_overrides_are_legal(book):
 """The cornea / retina overrides (rung 7 -> external-heal) are declared.

 FALSIFIED IF an override is absent or its reason is missing.
 """
 for name in ("cornea", "optic part of retina"):
  row = next(a for a in book.list_addresses()["addresses"]
   if a["name"] == name)
  assert row["variant"] == "external-heal"
  assert row["variant_reason"]
  assert row["tissue_class"] == "sensory"


def test_the_ladder_invariant_is_conserved_on_every_rung():
 """The invariant 528·φ⁹ = 40,134.946166 Hz is conserved on every rung.

 FALSIFIED IF a rung's ladder × depth differs from the invariant.
 """
 assert abs(LADDER_INVARIANT_HZ - 40134.946166) <= 1e-6
 for n in range(10):
  inv = float(ladder_rung_hz(n)) * float(ladder_depth(n))
  assert abs(inv - LADDER_INVARIANT_HZ) <= 1e-9 * LADDER_INVARIANT_HZ


# ---------------------------------------------------------------------------
# (d) the rehearsal gate
# ---------------------------------------------------------------------------
def test_the_rehearsal_passes_a_legal_program(program, person):
 """H3 — a legal program PASSes all five checks.

 FALSIFIED IF the gate fails a legal program.
 """
 v = rehearse_mod.rehearse(program, structure="femur", person=person)
 assert v["ok"] is True
 assert v["refused"] is False
 assert v["verdict_code"] == "PASS"
 assert v["n_passed"] == v["n_steps"]
 assert all(v["checks"].values())
 assert v["steps"][0]["detail"]["address"]["concept_id"] == "FMA9611"
 assert v["steps"][0]["detail"]["invariant_hz"] == pytest.approx(
  LADDER_INVARIANT_HZ, rel=1e-9)
 assert v["floor"] == PHI_INV


def test_the_rehearsal_seals_a_failure(program, person):
 """H3 — a FAIL carries the first failing code + a sealed receipt.

 FALSIFIED IF a failure has no code or no seal.
 """
 sealed = {}
 def seal(code, reason):
  sealed["code"] = code
  sealed["reason"] = reason
  return {"code": code, "reason": reason, "sealed": True}
 v = rehearse_mod.rehearse(program, structure="not a structure",
  person=person, seal=seal)
 assert v["refused"] is True
 assert v["verdict_code"] == "FAIL"
 assert v["refusal_code"] == atlas_mod.R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED
 assert v["receipt"]["sealed"] is True
 assert sealed["code"] == v["refusal_code"]


def test_the_rehearsal_refuses_each_illegal_class(program, person):
 """H3 — each illegal class FAILs with its named code.

 FALSIFIED IF the gate passes an illegal program.
 """
 def run(p, structure="femur", **kw):
  v = rehearse_mod.rehearse(p, structure=structure, person=person, **kw)
  return v["refusal_code"]

 # a legal baseline
 assert run(copy.deepcopy(program)) is None

 p = copy.deepcopy(program)
 p["steps"][0]["target"]["digit"] = 0
 assert run(p) == rehearse_mod.R2_BODY_DIGIT_RANGE_REFUSED

 p = copy.deepcopy(program)
 p["steps"][0]["target"]["rung"] = 5
 assert run(p) == rehearse_mod.R2_BODY_ADDRESS_MISMATCH_REFUSED

 p = copy.deepcopy(program)
 p["steps"][0]["target"]["variant"] = "wound"
 assert run(p) == rehearse_mod.R2_BODY_ADDRESS_MISMATCH_REFUSED

 p = copy.deepcopy(program)
 p["steps"][0]["expected"]["coherence_after"] = 0.80
 assert run(p) == rehearse_mod.R2_BODY_DELTA_MISMATCH_REFUSED

 p = copy.deepcopy(program)
 p["steps"][0]["expected"]["coherence_before"] = 0.0
 assert run(p) == rehearse_mod.R2_BODY_FLOOR_REFUSED

 p = copy.deepcopy(program)
 p["steps"][0]["expected"]["tissue_window_h"] = 3.0
 assert run(p) == rehearse_mod.R2_BODY_WINDOW_REFUSED

 p = copy.deepcopy(program)
 p["steps"][0]["expected"]["severity"] = 2.0
 assert run(p) == rehearse_mod.R2_BODY_SEVERITY_REFUSED

 p = copy.deepcopy(program)
 p["steps"][0]["expected"]["closure"] = 1.5
 assert run(p) == rehearse_mod.R2_BODY_CLOSURE_REFUSED

 # no structure at all
 v = rehearse_mod.rehearse(copy.deepcopy(program), person=person)
 assert v["refusal_code"] == rehearse_mod.R2_BODY_NO_STRUCTURE_REFUSED

 # an empty step list
 p = copy.deepcopy(program)
 p["steps"] = []
 assert run(p) == rehearse_mod.R2_BODY_NO_STEPS_REFUSED


def test_the_rehearsal_refuses_an_illegal_op_on_a_tissue(person, mission):
 """H3 — an op illegal for the tissue class is REFUSED.

 FALSIFIED IF the gate passes an illegal op. The curated rows are all legal;
 the falsifier builds a book whose femur row carries the virus variant (the
 immune op) on the mineral tissue.
 """
 declared = tuple(
  {**d, "variant": "virus", "variant_reason": "the falsifier"}
  if d["concept_id"] == "FMA9611" else d
  for d in DECLARED_STRUCTURE_CLASSES)
 b = atlas_mod.AddressBook(declared=declared)
 assert b.ok is True, b.problems
 prog = prog_mod.build_program(person, mission=mission,
  technique="signature_match", rung=3, digit=8, variant="virus")
 v = rehearse_mod.rehearse(prog, structure="femur", person=person, atlas=b)
 assert v["refused"] is True
 assert v["refusal_code"] == rehearse_mod.R2_BODY_OP_ILLEGAL_REFUSED


def test_the_rehearsal_refuses_an_absent_mesh(program, person):
 """H3 — a mesh absent from the archive is REFUSED (never invented).

 FALSIFIED IF the gate passes a program whose addressed mesh is absent.
 """
 b = atlas_mod.AddressBook()  # a FRESH book (the module cache is untouched)
 femur = b.address_of("femur")["structure"]
 victim = femur["file_ids"][0]
 del b.mesh_index[victim]
 v = rehearse_mod.rehearse(program, structure="femur", person=person, atlas=b)
 assert v["refused"] is True
 assert v["refusal_code"] == rehearse_mod.R2_BODY_MESH_ABSENT_REFUSED


def test_the_rehearsal_reads_the_anatomy_from_the_archive(book, program, person):
 """The anatomy check reads the real OBJ header (the bounds/volume).

 FALSIFIED IF the detail's bounds/volume are absent.
 """
 v = rehearse_mod.rehearse(program, structure="femur", person=person,
  atlas=book)
 detail = v["steps"][0]["detail"]
 assert detail["n_meshes"] == 2
 assert detail["bounds"] is not None and len(detail["bounds"]) == 6
 assert detail["volume_cm3"] is not None and detail["volume_cm3"] >= 0.0
 hdr = book.mesh_header(detail["mesh_ids"][0])
 assert hdr is not None
 assert hdr.file_id == detail["mesh_ids"][0]
 assert hdr.bounds is not None and hdr.volume_cm3 is not None


def test_the_rehearsal_uses_the_built_heal_closed_form(program, person):
 """The physics check compares the declared effect with the built closed form.

 FALSIFIED IF the closed form does not re-derive from the declared before.
 """
 v = rehearse_mod.rehearse(program, structure="femur", person=person)
 detail = v["steps"][0]["detail"]
 c0 = max(float(detail["coherence_before"]), PHI_INV)
 rec = restore(c0, n_cycles=SESSION_CYCLES)
 assert detail["closed_form_after"] == pytest.approx(rec["c_restored"],
  abs=rehearse_mod.DELTA_TOL)
 assert detail["lawful_outcome"] in ("restore", "carry")
 assert detail["coherence_before_floored"] == pytest.approx(c0)


def test_the_tissue_window_map_is_the_declared_4_24_scale():
 """Clock B — the severity/window map is the owner's declared 4-24 h scale.

 FALSIFIED IF a window falls outside [4,24] or the map is not monotone.
 """
 for c in (C_TARGET, 0.9, 0.8, 0.7, C_CRIT, 0.4, 0.0):
  s = rehearse_mod.severity(c)
  w = rehearse_mod.tissue_window(c)
  assert 0.0 <= s <= 1.0
  assert 4.0 <= w <= 24.0
  assert w == pytest.approx(4.0 + s * 20.0)
 assert rehearse_mod.tissue_window(C_TARGET) == pytest.approx(4.0)
 assert rehearse_mod.tissue_window(C_CRIT) == pytest.approx(24.0)


# ---------------------------------------------------------------------------
# (e) the no-mutation rule
# ---------------------------------------------------------------------------
def test_the_rehearsal_mutates_nothing(book, program, person):
 """H6 — the rehearsal leaves the atlas + the program byte-identical.

 FALSIFIED IF any byte changes.
 """
 before_rows = json.dumps(book.list_addresses(), sort_keys=True, default=str)
 before_meshes = json.dumps({k: (v.concept_id, v.tree, v.name, v.bytes)
  for k, v in book.mesh_index.items()}, sort_keys=True, default=str)
 prog_before = json.dumps(program, sort_keys=True, default=str)
 rehearse_mod.rehearse(program, structure="femur", person=person, atlas=book)
 assert json.dumps(book.list_addresses(), sort_keys=True,
  default=str) == before_rows
 assert json.dumps({k: (v.concept_id, v.tree, v.name, v.bytes)
  for k, v in book.mesh_index.items()}, sort_keys=True,
  default=str) == before_meshes
 assert json.dumps(program, sort_keys=True, default=str) == prog_before


# ---------------------------------------------------------------------------
# The declared artefact
# ---------------------------------------------------------------------------
def test_the_declared_artefact_is_written(book, tmp_path):
 """The declared table artefact is written under phibed/atlas/results/.

 FALSIFIED IF the CSV is absent or its row count differs.
 """
 out = tmp_path / "declared.csv"
 res = book.write_declared(out)
 assert res["ok"] is True
 text = out.read_text(encoding="utf-8")
 lines = text.strip().splitlines()
 assert lines[0].startswith("concept_id,name,tree")
 assert len(lines) - 1 == len(DECLARED_STRUCTURE_CLASSES)
 assert "FMA9611,femur,isa" in text
 counts = book.write_counts(tmp_path / "counts.json")
 assert counts["ok"] is True
 doc = json.loads((tmp_path / "counts.json").read_text(encoding="utf-8"))
 assert doc["union"]["distinct_fj"] == 2234
 assert doc["grade"] == "[VALIDATED]"


def test_the_default_artefacts_exist():
 """The module's own results/ artefacts are present (the CLI writes them)."""
 results = atlas_mod.RESULTS_DIR
 assert (results / "address_book_declared.csv").exists()
 assert (results / "address_book_counts.json").exists()
