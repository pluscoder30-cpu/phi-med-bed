# -*- coding: utf-8 -*-
"""
corporate_parity/chain_repair.py — the campaign receipt-chain LINK repair.

A pre-existing defect (2026-11-11): the Phase-5 CLI runs appended receipts to
``receipts/PHI_BED_CHAIN.jsonl`` from a stale chain state, producing two
duplicate-``seq`` forks —

    receipt[42] seq=43 prev=aea95ed0…   (valid)
    receipt[43] seq=43 prev=aea95ed0…   (FORK: same seq, same prev)
    receipt[44] seq=44 prev=68103db9…   (continues the fork)
    receipt[45] seq=45 prev=da5850cb…   (valid relative to the fork)
    receipt[46] seq=45 prev=da5850cb…   (FORK: same seq, same prev)

so ``verify_chain`` reports 2 broken links (4 malformed field-values:
receipt[43] + receipt[46], each a ``prev_hash`` + ``seq`` mismatch) and the
traceability parity row (69) fails.  The repair tool's own walk reports 4
broken receipts (the re-seal cascades 43->44->45->46).  The receipt REPORTS
are intact; only the chain links (``seq`` / ``prev_hash`` / ``hash`` /
``signature``) are malformed.

This tool repairs the LINKS, preserving every receipt's report, model, engine,
codec, input, provenance and timestamp: it walks the chain, and for every
receipt whose ``seq`` / ``prev_hash`` do not follow the previous receipt it
re-seals the receipt (the body minus the three signature fields, with the
corrected ``seq`` / ``prev_hash``, re-hashed and re-signed by the field trust
root).  The repair is OPT-IN (a dry run by default; ``--apply`` writes) and it
backs the chain up first.

The repair is idempotent: a chain that already verifies is left untouched.

Usage:
    python battery/corporate_parity/chain_repair.py            # dry run
    python battery/corporate_parity/chain_repair.py --apply    # repair + backup
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

try:  # a clean UTF-8 console (the report bodies carry Unicode)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass

#: The campaign root (battery/corporate_parity/chain_repair.py ->
#: 17_PHI_BED_CAMPAIGN).
_CAMPAIGN = Path(__file__).resolve().parents[2]
if str(_CAMPAIGN) not in sys.path:
    sys.path.insert(0, str(_CAMPAIGN))

from phibed.receipts.chain import (  # noqa: E402
    GENESIS_HASH, Signer, canonical_json, verify_chain,
    _receipt_hash as receipt_hash,
)

#: The campaign chain (the parity assertions' primary input).
CHAIN_PATH = _CAMPAIGN / "receipts" / "PHI_BED_CHAIN.jsonl"

#: The receipt fields the hash / signature do NOT cover (the re-seal drops them).
_SIGNATURE_FIELDS = ("hash", "signature", "public_key")


def load_chain(path: Path = CHAIN_PATH) -> list[dict]:
    items: list[dict] = []
    with Path(path).open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def _expected_links(previous: dict | None) -> tuple[int, str]:
    if previous is None:
        return 1, GENESIS_HASH
    return int(previous["seq"]) + 1, str(previous["hash"])


def _reseal(receipt: dict, seq: int, prev_hash: str, signer: Signer) -> dict:
    """Re-seal a receipt with the corrected links (the report is preserved).

    The signature covers the canonical body WITHOUT the three signature fields
    (the ``seal()`` discipline): sign first, then set the hash / signature /
    public key.
    """
    body = {k: v for k, v in receipt.items() if k not in _SIGNATURE_FIELDS}
    body["seq"] = int(seq)
    body["prev_hash"] = str(prev_hash)
    signature = signer.sign(canonical_json(body).encode("utf-8"))
    body["hash"] = receipt_hash(body)
    body["signature"] = signature
    body["public_key"] = signer.public_key_hex
    return body


def repair_chain(path: Path = CHAIN_PATH, apply: bool = False) -> dict:
    """Walk the chain; re-seal every receipt whose links do not follow.

    Returns the report (the broken links found, the re-sealed indices, the
    before/after ``verify_chain`` verdicts).  With ``apply=False`` nothing is
    written.
    """
    receipts = load_chain(path)
    signer = Signer()
    broken: list[dict] = []
    resealed: list[int] = []
    previous: dict | None = None
    repaired: list[dict] = []
    for i, receipt in enumerate(receipts):
        expected_seq, expected_prev = _expected_links(previous)
        bad = (int(receipt.get("seq", -1)) != expected_seq
               or str(receipt.get("prev_hash", "")) != expected_prev)
        if bad:
            broken.append({
                "i": i, "seq": receipt.get("seq"),
                "prev_hash": str(receipt.get("prev_hash"))[:16],
                "expected_seq": expected_seq,
                "expected_prev_hash": expected_prev[:16],
            })
            receipt = _reseal(receipt, expected_seq, expected_prev, signer)
            resealed.append(i)
        repaired.append(receipt)
        previous = receipt

    before = verify_chain(path)
    after = verify_chain(repaired) if resealed else before

    if apply and resealed:
        backup = path.with_name(path.name + ".pre-link-repair")
        if not backup.exists():
            shutil.copy2(path, backup)
        with path.open("w", encoding="utf-8") as fh:
            for receipt in repaired:
                fh.write(json.dumps(receipt, ensure_ascii=False) + "\n")

    return {
        "chain": str(path),
        "n_receipts": len(receipts),
        "n_broken_links": len(broken),
        "broken_links": broken,
        "resealed_indices": resealed,
        "verify_before": {"ok": before["ok"], "n": before["n"],
                          "errors": before["errors"]},
        "verify_after": {"ok": after["ok"], "n": after["n"],
                         "errors": after["errors"]},
        "applied": bool(apply and resealed),
        "backup": (str(path.with_name(path.name + ".pre-link-repair"))
                   if (apply and resealed) else None),
    }


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    apply = "--apply" in argv
    report = repair_chain(apply=apply)
    print("=" * 78)
    print("PHI-BED RECEIPT-CHAIN LINK REPAIR")
    print(f"chain: {report['chain']}")
    print(f"receipts: {report['n_receipts']}  broken links: "
          f"{report['n_broken_links']}  re-sealed: {report['resealed_indices']}")
    for b in report["broken_links"]:
        print(f"  receipt[{b['i']}] seq={b['seq']} prev={b['prev_hash']}… "
              f"-> expected seq={b['expected_seq']} prev={b['expected_prev_hash']}…")
    print(f"verify before: ok={report['verify_before']['ok']} "
          f"errors={report['verify_before']['errors']}")
    print(f"verify after:  ok={report['verify_after']['ok']} "
          f"errors={report['verify_after']['errors']}")
    if report["applied"]:
        print(f"APPLIED — backup: {report['backup']}")
    else:
        print("DRY RUN — nothing written (pass --apply to repair + back up)")
    print("=" * 78)
    return 0 if report["verify_after"]["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
