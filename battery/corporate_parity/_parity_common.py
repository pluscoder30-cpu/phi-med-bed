# -*- coding: utf-8 -*-
"""
battery/corporate_parity/_parity_common.py — the shared bootstrap + helpers.

The parity modules import the built ``phibed/`` tree, the battery's own
``_common`` (the A/finalize harness + the corrected anchors), the corporate
battery modules (A18 for the PM ledger) and the campaign receipt chain.  This
module resolves the campaign root, the battery dir, the SIMS dir and the
``em-feild/`` + ``XRF/`` trees on ``sys.path`` in one place (the same
bootstrap the build uses, MAP.md R14).

Every parity assertion returns the battery's result shape —
``{"id", "title", "assertions", "outputs", "findings", "inputs"}`` with the
``finalize``-computed ``n_pass``/``n_fail``/``pass``.  A FAIL is a result,
reported honestly.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
BATTERY_DIR = _HERE.parent
CAMPAIGN_DIR = BATTERY_DIR.parent
SIMS_DIR = CAMPAIGN_DIR / "SIMS"
RESULTS_DIR = BATTERY_DIR / "results"
_PHI_PHYSICS = Path(r"C:\Users\delta\brain\v6\research\32_PHI_PHYSICS")

#: The campaign receipt chain (the parity assertions' primary input).
CHAIN_PATH = CAMPAIGN_DIR / "receipts" / "PHI_BED_CHAIN.jsonl"


#: The campaign's OWN engine copy first; the estate's em-feild is the
#: fallback when the copy is absent (the campaign is self-contained).
_EM_FEILD = CAMPAIGN_DIR / "em-feild"
if not _EM_FEILD.is_dir():
    _EM_FEILD = _PHI_PHYSICS / "em-feild"


def bootstrap() -> None:
    """Resolve the import roots (idempotent)."""
    for _p in (str(_HERE), str(BATTERY_DIR), str(CAMPAIGN_DIR), str(SIMS_DIR),
               str(_EM_FEILD), str(_PHI_PHYSICS / "XRF")):
        if _p not in sys.path:
            sys.path.insert(0, _p)


bootstrap()

from _common import (  # noqa: E402
    A, finalize, write_result, pcm_payload_sha256, S1_WAV, S1_MANIFEST,
)
from phibed.receipts.chain import (  # noqa: E402
    ReceiptChain, GENESIS_HASH, seal, verify_receipt, verify_chain,
)
from phibed import (  # noqa: E402
    C_CRIT, D_CAP, PHI_INV, C_TARGET, GAMMA, F_BASE,
)


def make_result(test_id: str, title: str, assertions: list,
                outputs: dict | None = None,
                findings: list | None = None,
                inputs: dict | None = None) -> dict:
    """Assemble a battery-shaped result and compute the verdict."""
    data = {
        "id": test_id,
        "title": title,
        "assertions": assertions,
        "outputs": outputs or {},
        "findings": findings or [],
        "inputs": inputs or {},
    }
    return finalize(data)


def load_chain(path: Path | None = None) -> list[dict]:
    """Load the campaign receipt chain as a list of receipts."""
    p = Path(path) if path else CHAIN_PATH
    items: list[dict] = []
    with p.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items
