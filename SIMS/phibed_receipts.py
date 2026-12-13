# -*- coding: utf-8 -*-
"""
SIMS/phibed_receipts.py — phibed receipt chain.

EXTEND, not import raw (MAP.md §1 PT2 / R4; PLAN.md PT7).  The XRF
``sniffer/receipt.py`` hardcodes nine things that must be overridden for the
phi-bed instrument:

  RECEIPT_SCHEMA       -> "phibed/receipt-v1"
  instrument stamp     -> "phibed"
  units stamp          -> "dimensionless"   (the console carries no µg/cm²)
  Signer.entity_id     -> "phibed"
  ReceiptChain.entity_id -> "phibed"
  GENESIS_HASH         -> sha256(b"PHIBED-GENESIS-phi-bed-1")
  SHA256-CHAIN prefix  -> b"phibed-sha256-chain-v1\\0"
  engine stamp         -> {"name": "phibed", "version": ...}
  verify_receipt's schema re-check -> the phibed schema

The primitives (canonical_json, receipt_hash, body_bytes, _body,
_constant_time_equals, _sha256_payload, _read_last_receipt, _append_receipt)
are reused from the XRF module unchanged.  ``physics`` stays "classical" — the
meter stacks are classical and the phi-motion rides inside the report body,
exactly as in the XRF discipline.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

# --- bootstrap the XRF tree -------------------------------------------------
_XRF = Path(r"C:\Users\delta\brain\v6\research\32_PHI_PHYSICS\XRF")
if str(_XRF) not in sys.path:
    sys.path.insert(0, str(_XRF))

from sniffer import receipt as _xrf                       # noqa: E402
from sniffer.spectrum import canonical_json              # noqa: E402

# ---------------------------------------------------------------------------
# The nine overrides
# ---------------------------------------------------------------------------
RECEIPT_SCHEMA = "phibed/receipt-v1"
INSTRUMENT = "phibed"
UNITS = "dimensionless"
ENTITY_ID = "phibed"
PHIBED_VERSION = "0.1.0"
GENESIS_HASH = hashlib.sha256(b"PHIBED-GENESIS-phi-bed-1").hexdigest()
_CHAIN_PREFIX = b"phibed-sha256-chain-v1\0"

_receipt_hash = _xrf.receipt_hash
_body = _xrf._body
_constant_time_equals = _xrf._constant_time_equals
_sha256_payload = _xrf._sha256_payload
_read_last_receipt = _xrf._read_last_receipt
_append_receipt = _xrf._append_receipt


class Signer(_xrf.Signer):
    """phibed signer: same trust root / fallback grammar, phibed stamps."""

    def __init__(self, entity_id: str = ENTITY_ID):
        super().__init__(entity_id=entity_id)

    def sign(self, body_bytes: bytes) -> str:
        if self.module is not None and self._entity is not None:
            return self.module.sign_data(self._entity, body_bytes).hex()
        return hashlib.sha256(_CHAIN_PREFIX + body_bytes).hexdigest()

    def verify(self, body_bytes: bytes, signature_hex: str,
               public_key_hex: str) -> bool:
        if self.alg == "ES256":
            return super().verify(body_bytes, signature_hex, public_key_hex)
        expected = hashlib.sha256(_CHAIN_PREFIX + body_bytes).hexdigest()
        return _constant_time_equals(expected, signature_hex)


# ---------------------------------------------------------------------------
# Seal
# ---------------------------------------------------------------------------
def seal(report, prev_receipt=None, chain_file=None, timestamp=None,
         signer=None) -> dict:
    """Seal a phibed report into a canonical, signed receipt."""
    payload = report.as_dict() if hasattr(report, "as_dict") else dict(report)
    if "model" not in payload:
        raise ValueError("report has no model block; refusing to seal an anonymous number")
    model = payload["model"]
    for key in ("version", "calibration_id", "physics"):
        if not model.get(key):
            raise ValueError(f"report.model.{key} is required; refusing to seal")
    if model.get("physics") != "classical":
        raise ValueError(
            f"report.model.physics must be 'classical', got {model.get('physics')!r}"
        )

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

    input_block = {"kind": "report-only", "sha256": None}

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
                "version / calibration id inside the signed body; it does not "
                "attest that the model describes the world"
            ),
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


# ---------------------------------------------------------------------------
# Verify
# ---------------------------------------------------------------------------
def verify_receipt(receipt, prev_receipt=None, require_model=True) -> dict:
    """Re-derive and re-check a phibed receipt.  Returns a structured verdict."""
    checks: dict = {}
    errors: list = []

    def check(name, ok, detail=None):
        checks[name] = {"ok": bool(ok), "detail": detail}
        if not ok:
            errors.append(name)

    for key in ("schema", "hash", "signature", "public_key", "prev_hash", "report"):
        check(f"field:{key}", key in receipt, None)
    if errors:
        return {"ok": False, "checks": checks, "errors": errors,
                "alg": None, "model": None}

    check("schema", receipt.get("schema") == RECEIPT_SCHEMA,
          receipt.get("schema"))
    check("instrument", receipt.get("instrument") == INSTRUMENT,
          receipt.get("instrument"))
    check("units", (receipt.get("attestation") or {}).get("units") == UNITS,
          (receipt.get("attestation") or {}).get("units"))
    model = receipt.get("model") or {}
    check("model.version", bool(model.get("version")), model.get("version"))
    check("model.calibration_id", bool(model.get("calibration_id")),
          model.get("calibration_id"))
    check("model.physics", model.get("physics") == "classical",
          model.get("physics"))

    # 1. body hash
    expected_hash = _receipt_hash(receipt)
    check("hash", _constant_time_equals(str(receipt.get("hash", "")), expected_hash),
          {"expected": expected_hash, "stored": receipt.get("hash")})

    # 2. signature
    att = receipt.get("attestation") or {}
    alg = att.get("alg")
    if alg == "ES256":
        module = _xrf.load_trust_module()
        if module is None:
            check("signature", False, "field trust root unavailable")
        else:
            try:
                ok = bool(module.verify_signature(
                    bytes.fromhex(str(receipt["public_key"])),
                    canonical_json(_body(receipt)).encode("utf-8"),
                    bytes.fromhex(str(receipt["signature"])),
                ))
            except Exception as exc:
                ok = False
                checks["signature_error"] = str(exc)
            check("signature", ok, "ECDSA P-256 / SHA-256")
    elif alg == "SHA256-CHAIN":
        expected_sig = hashlib.sha256(
            _CHAIN_PREFIX + canonical_json(_body(receipt)).encode("utf-8")
        ).hexdigest()
        check("signature", _constant_time_equals(
            str(receipt.get("signature", "")), expected_sig),
            "SHA-256 hash chain (not a signature)")
    else:
        check("signature", False, f"unknown attestation algorithm {alg!r}")

    # 3. chain linkage
    if prev_receipt is not None:
        check("prev_hash", receipt.get("prev_hash") == prev_receipt.get("hash"),
              {"expected": prev_receipt.get("hash"),
               "stored": receipt.get("prev_hash")})
        try:
            check("seq", int(receipt.get("seq", -1))
                  == int(prev_receipt.get("seq", -2)) + 1,
                  {"stored": receipt.get("seq"), "previous": prev_receipt.get("seq")})
        except (TypeError, ValueError):
            check("seq", False, "non-integer seq")

    # 4. provenance consistency
    report = receipt.get("report") or {}
    check("provenance",
          receipt.get("provenance") == report.get("provenance", "unknown"),
          {"receipt": receipt.get("provenance"),
           "report": report.get("provenance", "unknown")})
    check("input.sha256", bool((receipt.get("input") or {}).get("sha256")
                               or (receipt.get("input") or {}).get("kind") == "report-only"),
          (receipt.get("input") or {}).get("kind"))

    return {
        "ok": all(c["ok"] for c in checks.values()),
        "checks": checks,
        "errors": errors,
        "alg": alg,
        "signer": att.get("signer"),
        "model": {
            "version": model.get("version"),
            "calibration_id": model.get("calibration_id"),
            "physics": model.get("physics"),
        },
        "hash": receipt.get("hash"),
        "prev_hash": receipt.get("prev_hash"),
        "seq": receipt.get("seq"),
        "provenance": receipt.get("provenance"),
    }


def verify_chain(receipts) -> dict:
    """Verify a list of receipts (or a JSONL chain file) end to end."""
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
        verdict = verify_receipt(receipt, prev_receipt=previous)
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
    """A JSONL append-only phibed receipt chain on disk."""

    def __init__(self, path, entity_id: str = ENTITY_ID):
        self.path = Path(path)
        self.entity_id = entity_id
        self._signer = None

    @property
    def signer(self) -> Signer:
        if self._signer is None:
            self._signer = Signer(self.entity_id)
        return self._signer

    def last(self):
        return _read_last_receipt(self.path)

    def append(self, report, timestamp=None) -> dict:
        return seal(report, chain_file=self.path, timestamp=timestamp,
                    signer=self.signer)

    def verify(self) -> dict:
        if not self.path.exists():
            return {"ok": True, "n": 0, "errors": [], "results": [],
                    "genesis_ok": True}
        return verify_chain(self.path)


def self_check() -> list:
    problems = []
    try:
        s = Signer()
        body = b'{"a":1}'
        sig = s.sign(body)
        if not s.verify(body, sig, s.public_key_hex):
            problems.append("signer round trip failed")
    except Exception as exc:
        problems.append(f"signer failed: {exc}")
    if not GENESIS_HASH:
        problems.append("genesis hash missing")
    return problems


if __name__ == "__main__":
    print("phibed receipts self_check:", self_check() or "clean")
    print("schema:", RECEIPT_SCHEMA, "| instrument:", INSTRUMENT,
          "| units:", UNITS, "| genesis:", GENESIS_HASH[:16])
