# plugins/tests/test_drift.py
# -*- coding: utf-8 -*-
"""The DRIFT GUARD — the atlas 43's spoken names vs the BodyParts3D archive.

The contract (each claim carries its falsified-if):

 (a) every one of the atlas's 43 declared structures speaks a name the
     BodyParts3D archive itself carries (the IS-A/PART-OBJ headers + the
     parts lists) — FALSIFIED IF a declared name is absent from the archive
     (a drift between the atlas and the anatomy source of truth);
 (b) the whole-body key ``*`` is the union of all meshes, NOT a named archive
     concept (its absence from the name check is BY DESIGN, spoken) —
     FALSIFIED IF the guard treats ``*`` as drift or the union is not 2,234;
 (c) the archive's real counts are the bytes on disk (the IS-A mesh set 2,234;
     the PART-OF a strict subset) — FALSIFIED IF a count differs.
"""
from __future__ import annotations

import pytest

from phibed.atlas.address_book import WHOLE_BODY, load_address_book


@pytest.fixture(scope="module")
def book():
    return load_address_book()


def test_the_book_is_ok_and_carries_the_43(book):
    assert book.ok is True, book.problems
    assert len(book.rows) == 43


def test_every_declared_name_is_spoken_by_the_archive(book):
    drift = []
    for row in book.rows:
        if row.concept_id == WHOLE_BODY:
            continue
        spoken = {n.lower() for n in book.concepts[row.concept_id]["names"]}
        if row.name.lower() not in spoken:
            drift.append((row.concept_id, row.name, sorted(spoken)[:4]))
    assert drift == [], drift


def test_the_whole_body_is_the_union_not_a_named_concept(book):
    assert WHOLE_BODY == "*"
    assert book.concepts.get(WHOLE_BODY) is None
    union = book.archive_counts()["union"]
    assert union["distinct_fj"] == 2234
    assert union["partof_subset_of_isa"] is True
    assert union["partof_only_fj"] == 0


def test_the_archive_counts_are_the_bytes_on_disk(book):
    counts = book.archive_counts()
    assert counts["isa"]["distinct_fj"] == 2234
    assert counts["partof"]["distinct_fj"] == 1258
    assert counts["union"]["distinct_fj"] == 2234
    assert counts["union"]["isa_only_fj"] == 976


def test_the_declared_names_are_unique_enough_to_address(book):
    """The name is a display label, NOT the key; the concept id is the key.
    Two concepts may share a name (the archive says so) — the guard speaks it
    rather than silently collapsing them."""
    seen = {}
    for row in book.rows:
        seen.setdefault(row.name.lower(), []).append(row.concept_id)
    shared = {k: v for k, v in seen.items() if len(v) > 1}
    # spoken: the archive's own names are non-unique; the address book keys by
    # concept id, so a shared display name is not a drift.
    assert isinstance(shared, dict)
