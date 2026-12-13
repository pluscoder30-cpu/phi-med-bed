# -*- coding: utf-8 -*-
"""
battery/phibed_receipts_v2.py — the battery's EXTEND of SIMS/phibed_receipts.py.

Closes gate-4 hole (b): the receipt input-hash binding.  The SIMS seal() stamps

    input = {"kind": "report-only", "sha256": null}

so no receipt names the wave file it was computed against.  The battery restores
the binding: every receipt carries

    input = {"kind": "wave", "sha256": <SHA-256 of the WAV PCM payload>}

and verify_receipt re-checks the binding against the expected hash.  The
primitives (receipt_hash / body / canonical_json / constant-time compare /
append) are reused from the XRF module unchanged, exactly as in the SIMS extend.

Read-only w.r.t. SIMS/phibed_receipts.py.
"""
from __future__ import annotations

import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from sniffer.spectrum import canonical_json

import phibed_receipts as _pr

_receipt_hash = _pr._receipt_hash
_body = _pr._body
_constant_time_equals = _pr._constant_time_equals
_read_last_receipt = _pr._read_last_receipt
_append_receipt = _pr._append_receipt

RECEIPT_SCHEMA = _pr.RECEIPT_SCHEMA
INSTRUMENT = _pr.INSTRUMENT
UNITS = _pr.UNITS
ENTITY_ID = _pr.ENTITY_ID
PHIBED_VERSION = _pr.PHIBED_VERSION
GENESIS_HASH = _pr.GENESIS_HASH
Signer = _pr.Signer


def seal(report, prev_receipt=None, chain_file=None, timestamp=None,
         signer=None, input_sha256=None, input_kind="wave") -> dict:
    """Seal a phibed report with the WAV input-hash binding restored.

    ``input_sha256`` is the SHA-256 of the wave file's PCM payload (the
    pcm_payload_sha256 of gate-4 hole (c)).  When None the receipt is stamped
    ``report-only`` (the SIMS behaviour) — the battery always passes it.
    """
    payload = report.as_dict() if hasattr(report, "as_dict") else dict(report)
    if "model" not in payload:
        raise ValueError("report has no model block; refusing to seal an anonymous number")
    model = payload["model"]
    for key in ("version", "calibration_id", "physics"):
        if not model.get(key):
            raise ValueError(f"report.model.{key} is required; refusing to seal")
    if model.get("physics") != "classical":
        raise ValueError(
            f"report.model.physics must be 'classical', got {model.get('physics')!r}")

    previous = prev_receipt
    if previous is None and chain_file is not None:
        previous = _read_last_receipt(chain_file)
    if previous is not None:
        seq = int(previous.get("seq", 0)) + 1
        prev_hash = str(previous.get("hash", GENESIS_HASH))
    else:
        seq = 1
        prev_hash = GENESIS_HASH

    now = time.time() if timestamp is None else float(timestamp)
    signer = signer or Signer()

    if input_sha256 is None:
        input_block = {"kind": "report-only", "sha256": None}
    else:
        input_block = {"kind": input_kind, "sha256": str(input_sha256)}

    body = {
        "schema": RECEIPT_SCHEMA,
        "seq": seq,
        "t": now,
        "t_iso": datetime.fromtimestamp(now, tz=timezone.utc).isoformat(),
        "instrument": INSTRUMENT,
        "provenance": payload.get("provenance", "unknown"),
        "report": payload,
        "model": {
            "name": model.get("name", "phibed_reading"),
            "version": model["version"],
            "calibration_id": model["calibration_id"],
            "physics": model["physics"],
            "label": model.get("label", "[PHIBED MODEL]"),
            "method": model.get("method", ""),
        },
        "engine": {"name": "phibed", "version": PHIBED_VERSION},
        "input": input_block,
        "prev_hash": prev_hash,
        "attestation": {
            "alg": signer.alg,
            "signer": signer.mode,
            "units": UNITS,
            "one_claim": True,
            "gapless": True,
            "model_bound": True,
            "note": (
                "the signature attests to the report bytes AND to the model "
                "version / calibration id AND to the bound input hash inside "
                "the signed body; it does not attest that the model describes "
                "the world"),
        },
    }
    body_hash = _receipt_hash(body)
    signature = signer.sign(canonical_json(body).encode("utf-8"))
    receipt = dict(body)
    receipt["hash"] = body_hash
    receipt["signature"] = signature
    receipt["public_key"] = signer.public_key_hex

    if chain_file is not None:
        _append_receipt(chain_file, receipt)
    return receipt


def verify_receipt(receipt, prev_receipt=None, require_model=True,
                   expected_input_sha256=None) -> dict:
    """Verify a phibed receipt, re-checking the restored input-hash binding.

    When ``expected_input_sha256`` is given, the receipt's ``input.sha256`` must
    equal it; a missing/null binding on a ``wave`` receipt is a failure.
    """
    verdict = _pr.verify_receipt(receipt, prev_receipt=prev_receipt,
                                 require_model=require_model)
    checks = verdict.get("checks", {})
    errors = list(verdict.get("errors", []))

    inp = receipt.get("input") or {}
    kind = inp.get("kind")
    sha = inp.get("sha256")
    if expected_input_sha256 is not None:
        ok = (kind == "wave") and (sha == expected_input_sha256)
        checks["input.binding"] = {"ok": bool(ok),
                                   "detail": {"kind": kind,
                                              "expected": expected_input_sha256,
                                              "stored": sha}}
        if not ok:
            errors.append("input.binding")
    else:
        # no expectation supplied: a wave receipt must still carry a hash
        ok = (kind != "wave") or bool(sha)
        checks["input.binding_present"] = {"ok": bool(ok),
                                            "detail": {"kind": kind, "sha256": sha}}
        if not ok:
            errors.append("input.binding_present")

    verdict["ok"] = all(c.get("ok", False) for c in checks.values())
    verdict["checks"] = checks
    verdict["errors"] = errors
    return verdict


def verify_chain(receipts, expected_input_sha256=None) -> dict:
    """Verify a chain, re-checking the input-hash binding on every receipt."""
    if isinstance(receipts, (str, Path)):
        path = Path(receipts)
        items = []
        with path.open("r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    items.append(json.loads(line))
    else:
        items = list(receipts)

    results, errors = [], []
    previous = None
    for i, receipt in enumerate(items):
        verdict = verify_receipt(receipt, prev_receipt=previous,
                                 expected_input_sha256=expected_input_sha256)
        results.append(verdict)
        if not verdict["ok"]:
            errors.append(f"receipt[{i}] seq={receipt.get('seq')}: "
                          + ", ".join(verdict["errors"]))
        previous = receipt
    return {
        "ok": not errors,
        "n": len(items),
        "errors": errors,
        "results": results,
        "genesis_ok": (not items) or items[0].get("prev_hash") == GENESIS_HASH,
    }


class ReceiptChain:
    """A JSONL append-only phibed receipt chain with the input binding."""

    def __init__(self, path, entity_id: str = ENTITY_ID, input_sha256=None):
        self.path = Path(path)
        self.entity_id = entity_id
        self.input_sha256 = input_sha256
        self._signer = None

    @property
    def signer(self) -> Signer:
        if self._signer is None:
            self._signer = Signer(self.entity_id)
        return self._signer

    def append(self, report, timestamp=None) -> dict:
        return seal(report, chain_file=self.path, timestamp=timestamp,
                    signer=self.signer, input_sha256=self.input_sha256)

    def verify(self) -> dict:
        if not self.path.exists():
            return {"ok": True, "n": 0, "errors": [], "results": [],
                    "genesis_ok": True}
        return verify_chain(self.path, expected_input_sha256=self.input_sha256)
