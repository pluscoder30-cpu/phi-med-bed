# -*- coding: utf-8 -*-
"""
corporate_parity/traceability.py — row 69 (NIST / ISO 17025 traceability).

PARITY_traceability_chain_is_unbroken: the campaign receipt chain's prev_hash
links are intact (the unbroken record) and the same session seed rebuilds the
same drive-table hash (SHA-256 determinism).

Real computations (no placeholder):
  * the chain is walked receipt-by-receipt; every ``prev_hash`` must equal the
    previous receipt's ``hash`` and every ``seq`` must be gapless —
    ``n_broken_links``;
  * ``phibed.receipts.chain.verify_chain`` re-derives every body hash and
    signature — ``ok``;
  * a ``Session`` is built from one seed, its drive table is generated from the
    seed (the exact function ``Session.rebuild`` uses), the anchor is
    persisted, and the session is REBUILT twice from that anchor — the two
    rebuilds' drive-table hashes must be identical AND equal to the persisted
    anchor's hash (``hash_match``).

Pass criterion (PARITY_MATRIX.md §2.2, row 69):
``n_broken_links == 0`` and ``hash_match == True`` and ``verify_chain`` ok
and ``n_receipts > 0`` (an empty chain is a FAIL, not a vacuous pass).
"""
from __future__ import annotations

from _parity_common import (
    A, make_result, load_chain, verify_chain, GENESIS_HASH, CHAIN_PATH, S1_WAV,
)


def walk_chain(receipts: list[dict]) -> list[dict]:
    """Count the broken prev_hash / seq links in a receipt list."""
    broken: list[dict] = []
    previous: dict | None = None
    for i, r in enumerate(receipts):
        if previous is None:
            if r.get("prev_hash") != GENESIS_HASH:
                broken.append({"i": i, "seq": r.get("seq"),
                               "kind": "genesis_link",
                               "expected": GENESIS_HASH,
                               "stored": r.get("prev_hash")})
        else:
            if r.get("prev_hash") != previous.get("hash"):
                broken.append({"i": i, "seq": r.get("seq"),
                               "kind": "prev_hash",
                               "expected": previous.get("hash"),
                               "stored": r.get("prev_hash")})
            try:
                expected_seq = int(previous.get("seq", -2)) + 1
                if int(r.get("seq", -1)) != expected_seq:
                    broken.append({"i": i, "seq": r.get("seq"),
                                   "kind": "seq_gap",
                                   "expected": expected_seq,
                                   "stored": r.get("seq")})
            except (TypeError, ValueError):
                broken.append({"i": i, "seq": r.get("seq"),
                               "kind": "seq_noninteger"})
        previous = r
    return broken


def run_traceability() -> dict:
    from phibed.session import Session

    receipts = load_chain()
    broken = walk_chain(receipts)
    v = verify_chain(CHAIN_PATH)

    # -- the seed determinism: build once, rebuild twice ---------------------
    session_id = "PHIBED-PARITY-TRACE-0001"
    s = Session(wav_path=S1_WAV, session_id=session_id)
    # the exact function Session.rebuild() regenerates the table from; using it
    # here makes the anchor's hash the seed's drive-table hash (not the empty
    # pre-emit table).
    s.drive_table = s._drive_rows_from_seed()
    anchor = s.persist()
    s2 = Session.rebuild(anchor, wav_path=S1_WAV)
    s3 = Session.rebuild(anchor, wav_path=S1_WAV)
    h_anchor = anchor["drive_table_sha256"]
    h2 = s2.persist()["drive_table_sha256"]
    h3 = s3.persist()["drive_table_sha256"]
    hash_match = (h2 == h3 == h_anchor)
    seed_match = (anchor["seed"] == s2.seed == s3.seed)

    n_receipts = len(receipts)
    # a vacuous pass is a FAIL: an empty/unverified chain must not satisfy the
    # headline (walk_chain([]) == [] and all([]) == True would otherwise pass)
    headline = (len(broken) == 0 and hash_match and v["ok"]
                and n_receipts > 0)

    assertions = [
        A("PARITY_traceability_chain_is_unbroken",
          "n_broken_links == 0 and hash_match == True and verify_chain ok "
          "and n_receipts > 0",
          {"n_broken_links": len(broken), "hash_match": hash_match,
           "chain_verify_ok": v["ok"], "n_receipts": n_receipts},
          headline,
          f"{n_receipts} receipts walked; {len(broken)} broken "
          f"prev_hash/seq links; drive-table hash_match={hash_match}; "
          f"verify_chain ok={v['ok']}"),
        A("PARITY_chain_verify_ok", True, v["ok"], v["ok"],
          f"verify_chain: n={v['n']} genesis_ok={v['genesis_ok']} "
          f"errors={v['errors'][:2]}"),
        A("PARITY_drive_table_hash_match", True, hash_match, hash_match,
          f"anchor={h_anchor[:16]}... rebuild1={h2[:16]}... "
          f"rebuild2={h3[:16]}..."),
        A("PARITY_rebuild_hash_equals_anchor", True, h2 == h_anchor,
          h2 == h_anchor,
          "the rebuild regenerates the drive table from the persisted seed; "
          "its hash equals the anchor's"),
        A("PARITY_rebuild_deterministic_two_passes", True, h2 == h3, h2 == h3,
          "two independent rebuilds from the same anchor produce the same "
          "drive-table SHA-256"),
        A("PARITY_seed_is_persisted", True, seed_match, seed_match,
          f"seed={anchor['seed']} survives the persist/rebuild"),
    ]
    outputs = {
        "n_receipts": len(receipts),
        "n_broken_links": len(broken),
        "broken_links": broken,
        "chain_verify_ok": v["ok"],
        "chain_genesis_ok": v["genesis_ok"],
        "seed": anchor["seed"],
        "drive_table_sha256_anchor": h_anchor,
        "drive_table_sha256_rebuild_1": h2,
        "drive_table_sha256_rebuild_2": h3,
        "hash_match": hash_match,
        "n_drive_rows": len(s.drive_table),
    }
    findings = [
        f"Row 69 (NIST/ISO 17025): the campaign chain's {len(receipts)} "
        f"receipts carry {len(broken)} broken prev_hash/seq links; "
        f"verify_chain ok={v['ok']}.",
        f"The same seed ({anchor['seed']}) rebuilds the same drive-table "
        f"SHA-256 ({h_anchor[:16]}...) across two independent rebuilds and "
        f"matches the persisted anchor — the record is unbroken and "
        f"reproducible.",
    ]
    return make_result(
        "parity_traceability",
        "row 69 — NIST traceability: the unbroken chain + SHA-256 determinism",
        assertions, outputs, findings,
        inputs={"chain": str(CHAIN_PATH), "wav": str(S1_WAV),
                "session_id": session_id},
    )


if __name__ == "__main__":   # pragma: no cover
    from _parity_common import finalize
    r = finalize(run_traceability())
    print(f"[parity_traceability] {'PASS' if r['pass'] else 'FAIL'}  "
          f"({r['n_pass']}/{r['n_assertions']})")
    for a in r["assertions"]:
        print(f"  {'OK ' if a['pass'] else 'FAIL'} {a['name']}: {a['actual']}")
