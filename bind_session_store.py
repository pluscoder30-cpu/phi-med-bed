# -*- coding: utf-8 -*-
"""Bind the session store (receipts/sessions/) into the campaign chain.

The D7 fix: the chain is the record; the per-session store is the cache.
``Session.persist_to_disk`` / ``Session.bind_chain`` bind every session they
run; this one-time pass binds the store's EXISTING anchors + refusals so the
whole store is recoverable from the chain.  Append-only and idempotent (an
anchor whose payload is already bound is skipped; a refusal whose original
receipt hash is already bound is skipped).

    python bind_session_store.py            # dry run (report only)
    python bind_session_store.py --apply    # append to the chain
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

CAMPAIGN = Path(__file__).resolve().parent
sys.path.insert(0, str(CAMPAIGN))

from phibed.receipts.chain import ReceiptChain  # noqa: E402
from phibed.session import CHAIN_PATH, bind_session_store  # noqa: E402


def main(argv: list[str]) -> int:
    apply = "--apply" in argv
    chain = ReceiptChain(CHAIN_PATH)
    before = {
        "anchors": chain.count_anchors(),
        "refusals": len(chain.session_refusal_receipts()),
        "receipts": len(chain._receipts()),
    }
    print("=" * 78)
    print("PHI-BED SESSION STORE -> CHAIN BINDING (D7)")
    print(f"chain: {CHAIN_PATH}")
    print(f"before: anchors={before['anchors']} refusals={before['refusals']} "
          f"receipts={before['receipts']}")
    if not apply:
        print("DRY RUN — nothing written (pass --apply to bind)")
        print("=" * 78)
        return 0
    report = bind_session_store(chain)
    after = {
        "anchors": chain.count_anchors(),
        "refusals": len(chain.session_refusal_receipts()),
        "receipts": len(chain._receipts()),
    }
    print(f"after:  anchors={after['anchors']} refusals={after['refusals']} "
          f"receipts={after['receipts']}")
    print(f"bound:  anchors={report['anchors_bound']} "
          f"(skipped {report['anchors_skipped']})  "
          f"refusals={report['refusals_bound']} "
          f"(skipped {report['refusals_skipped']})")
    print(f"store:  {report['n_anchor_files']} anchor files, "
          f"{report['n_refusal_files']} refusal files")
    print(f"chain verify: ok={report['chain_verify_ok']} "
          f"n={report['chain_receipts']}")
    print("=" * 78)
    return 0 if report["chain_verify_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
