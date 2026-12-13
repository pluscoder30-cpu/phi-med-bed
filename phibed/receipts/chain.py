# -*- coding: utf-8 -*-
"""
phibed/receipts/chain.py — the phibed receipt chain (PT7a; BUILD_PLAN Task 7).

EXTEND, not import raw (MAP.md §1 PT2 / R4; PLAN.md PT7). The XRF
``sniffer/receipt.py`` hardcodes nine things that must be overridden for the
phi-bed instrument:

 RECEIPT_SCHEMA  -> "phibed/receipt-v1"
 instrument stamp  -> "phibed"
 units stamp   -> "dimensionless" (the console carries no ug_cm2)
 Signer.entity_id  -> "phibed"
 ReceiptChain.entity_id -> "phibed"
 GENESIS_HASH   -> sha256(b"PHIBED-GENESIS-phi-bed-1")
 SHA256-CHAIN prefix -> b"phibed-sha256-chain-v1\\0"
 engine stamp   -> {"name": "phibed", "version":...}
 verify_receipt's schema re-check -> the phibed schema

The primitives (canonical_json, receipt_hash, body_bytes, _body,
_constant_time_equals, _read_last_receipt, _append_receipt) are reused from
the XRF module unchanged. ``physics`` stays "classical" — the meter stacks are
classical and the phi-motion rides inside the report body, exactly as in the
XRF discipline.

INPUT-HASH BINDING (the gate-4(b) closure, restored): every receipt carries

 input = {"kind": "wave", "sha256": <SHA-256 of the WAV PCM payload>}

and ``verify_receipt`` re-checks the binding against the expected hash. The
SIMS extension dropped this binding (SIMS §6 item 8); this module restores it.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
import wave
from datetime import datetime, timezone
from pathlib import Path

#: Direct-run bootstrap (the package import already resolves these via
#: ``phibed/__init__.py``; this makes ``python phibed/receipts/chain.py`` work).
_CAMPAIGN = Path(__file__).resolve().parents[2]
_PHI_PHYSICS = _CAMPAIGN.parent.parent
for _p in (str(_CAMPAIGN), str(_PHI_PHYSICS / "em-feild"),
            str(_PHI_PHYSICS / "XRF")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sniffer import receipt as _xrf
from sniffer.spectrum import canonical_json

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

# ---------------------------------------------------------------------------
# The two receipt-clock conventions (the D7 deferral)
# ---------------------------------------------------------------------------
#: A receipt's ``t`` is EITHER the per-session seal counter (an integer on the
#: 1700000000 epoch, ``session._t = 1700000000 + n``) OR a wall-clock
#: provenance instant (``time.time``). The two were mixed unlabelled in the
#: chain (79 logical + 209 wall). Every receipt sealed after the fix carries
#: an explicit ``clock`` field; the ORDER is always ``seq`` + ``prev_hash``,
#: never ``t`` (the counters are per-session and restart at the epoch).
CLOCK_SESSION_LOGICAL = "session-logical"
CLOCK_WALL_PROVENANCE = "wall-provenance"
CLOCK_KEYS = (CLOCK_SESSION_LOGICAL, CLOCK_WALL_PROVENANCE)
#: The session seal counter's epoch (``Session._t`` starts here).
LOGICAL_EPOCH = 1700000000
#: The legacy derivation's epoch band: a session counter is an INTEGER on the
#: epoch; a wall instant is fractional (or far past the band). Used ONLY to
#: label the receipts sealed before the ``clock`` field existed.
_LOGICAL_BAND = 1_000_000


def render_t_iso(t, clock: str) -> str:
    """The ``t_iso`` rendering CONSISTENT with the labelled clock.

 ``wall-provenance``: the UTC ISO instant of ``t`` (a real wall clock).
 ``session-logical``: the counter itself, labelled — never a fake wall
 instant (the counter is not a date).
 """
    if clock == CLOCK_WALL_PROVENANCE:
        return datetime.fromtimestamp(float(t), tz=timezone.utc).isoformat()
    if clock == CLOCK_SESSION_LOGICAL:
        return f"{CLOCK_SESSION_LOGICAL}:{int(float(t))}"
    raise ValueError(f"unknown clock convention {clock!r}")


def clock_convention(receipt: dict) -> str:
    """Label a receipt's clock convention.

 The explicit ``clock`` field wins (every receipt sealed after the D7 fix
 carries one). A legacy receipt (no field) is labelled by the DECLARED
 derivation: an integer ``t`` inside the logical epoch band is the
 per-session seal counter; anything else is a wall instant. The derivation
 is a reader-side label, never a rewrite of the signed body.
 """
    c = receipt.get("clock")
    if c in CLOCK_KEYS:
        return c
    t = receipt.get("t")
    if (isinstance(t, (int, float)) and not isinstance(t, bool)
            and float(t).is_integer()
            and LOGICAL_EPOCH <= float(t) < LOGICAL_EPOCH + _LOGICAL_BAND):
        return CLOCK_SESSION_LOGICAL
    return CLOCK_WALL_PROVENANCE


_receipt_hash = _xrf.receipt_hash
_body = _xrf._body
_constant_time_equals = _xrf._constant_time_equals
_sha256_payload = _xrf._sha256_payload
_read_last_receipt = _xrf._read_last_receipt
_append_receipt = _xrf._append_receipt


# ---------------------------------------------------------------------------
# WAV PCM payload hash (the input-hash binding's value)
# ---------------------------------------------------------------------------
def pcm_payload_sha256(path: str | Path) -> str:
    """SHA-256 of the WAV data chunk only (the PCM payload, no RIFF header)."""
    with wave.open(str(path), "rb") as w:
        raw = w.readframes(w.getnframes())
    return hashlib.sha256(raw).hexdigest()


def file_sha256(path: str | Path) -> str:
    """SHA-256 of the WHOLE.wav file bytes (RIFF header + PCM payload)."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ---------------------------------------------------------------------------
# Signer
# ---------------------------------------------------------------------------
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
            signer=None, input_sha256=None, input_kind: str = "wave",
            clock: str = CLOCK_WALL_PROVENANCE) -> dict:
    """Seal a phibed report into a canonical, signed, WAV-bound receipt.

 ``clock`` labels the receipt's ``t`` convention explicitly (the D7 fix):
 ``"wall-provenance"`` (a ``time.time()`` instant; the default - a timestamp
 is a wall clock unless declared otherwise) or ``"session-logical"`` (the
 per-session seal counter). ``t_iso`` is rendered CONSISTENT with the
 label. The chain ORDER is ``seq`` + ``prev_hash``, never ``t``.
 """
    payload = report.as_dict() if hasattr(report, "as_dict") else dict(report)
    if "model" not in payload:
        raise ValueError("report has no model block; refusing to seal an "
                            "anonymous number")
    model = payload["model"]
    for key in ("version", "calibration_id", "physics"):
        if not model.get(key):
            raise ValueError(f"report.model.{key} is required; refusing to seal")
    if model.get("physics") != "classical":
        raise ValueError(
            f"report.model.physics must be 'classical', got "
            f"{model.get('physics')!r}")
    if clock not in CLOCK_KEYS:
        raise ValueError(f"unknown clock convention {clock!r}; refusing to "
                            f"seal an unlabelled clock")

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
        "t_iso": render_t_iso(now, clock),
        "clock": clock,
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
        "codec": {
            "carrier_layer": "PCM WAV (classical carrier)",
            "field_bridge_layer": "DBW codec (digits 1-9, phi^(d-1) weights, "
                                    "no digit 0) — declared V2",
            "declaration": "the PCM WAV is the classical carrier layer; the "
                            "DBW codec is the field bridge layer (D1/D2). "
                            "See DBW_BRIDGE.md.",
        },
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


# ---------------------------------------------------------------------------
# Verify
# ---------------------------------------------------------------------------
def verify_receipt(receipt, prev_receipt=None, require_model=True,
                    expected_input_sha256=None) -> dict:
    """Re-derive and re-check a phibed receipt, re-checking the input binding."""
    checks: dict = {}
    errors: list = []

    def check(name, ok, detail=None):
        checks[name] = {"ok": bool(ok), "detail": detail}
        if not ok:
            errors.append(name)

    for key in ("schema", "hash", "signature", "public_key", "prev_hash",
                "report"):
        check(f"field:{key}", key in receipt, None)
    if errors:
        return {"ok": False, "checks": checks, "errors": errors,
                "alg": None, "model": None}

    # the verify-side schema re-check is the PHIBED schema (the ninth override)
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

    # 0. the clock convention (the D7 label). Only the receipts that CARRY the
    # field are checked — the legacy receipts (no field) are labelled by the
    # declared derivation (``clock_convention``), never rewritten.
    if "clock" in receipt:
        clock = receipt.get("clock")
        check("clock", clock in CLOCK_KEYS, clock)
        if clock in CLOCK_KEYS:
            expected_iso = render_t_iso(receipt.get("t"), clock)
            check("t_iso", receipt.get("t_iso") == expected_iso,
                    {"stored": receipt.get("t_iso"), "expected": expected_iso})

    # 1. body hash
    expected_hash = _receipt_hash(receipt)
    check("hash", _constant_time_equals(str(receipt.get("hash", "")),
                                        expected_hash),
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
                    {"stored": receipt.get("seq"),
                    "previous": prev_receipt.get("seq")})
        except (TypeError, ValueError):
            check("seq", False, "non-integer seq")

    # 4. provenance consistency
    report = receipt.get("report") or {}
    check("provenance",
            receipt.get("provenance") == report.get("provenance", "unknown"),
            {"receipt": receipt.get("provenance"),
            "report": report.get("provenance", "unknown")})

    # 5. input-hash binding (gate-4(b))
    inp = receipt.get("input") or {}
    kind = inp.get("kind")
    sha = inp.get("sha256")
    if expected_input_sha256 is not None:
        ok = (kind == "wave") and (sha == expected_input_sha256)
        check("input.binding", ok,
                {"kind": kind, "expected": expected_input_sha256,
                "stored": sha})
    else:
        # The binding's INTEGRITY: a wave-bound receipt carries a present,
        # valid 64-hex hash; a report-only receipt carries no wave binding.
        ok = (kind != "wave") or (isinstance(sha, str)
                                    and len(sha) == 64
                                    and all(c in "0123456789abcdef"
                                            for c in sha.lower()))
        check("input.binding_present", ok,
                {"kind": kind, "sha256": sha})

    return {
        "ok": all(c.get("ok", False) for c in checks.values()),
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


def verify_chain(receipts, expected_input_sha256=None) -> dict:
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


# ---------------------------------------------------------------------------
# Chain helper
# ---------------------------------------------------------------------------
class ReceiptChain:
    """A JSONL append-only phibed receipt chain on disk (WAV-bound)."""

    def __init__(self, path, entity_id: str = ENTITY_ID,
                    input_sha256: str | None = None):
        self.path = Path(path)
        self.entity_id = entity_id
        self.input_sha256 = input_sha256
        self._signer = None

    @property
    def signer(self) -> Signer:
        if self._signer is None:
            self._signer = Signer(self.entity_id)
        return self._signer

    def last(self):
        return _read_last_receipt(self.path)

    def append(self, report, timestamp=None,
                clock: str = CLOCK_WALL_PROVENANCE) -> dict:
        return seal(report, chain_file=self.path, timestamp=timestamp,
                    signer=self.signer, input_sha256=self.input_sha256,
                    clock=clock)

    def verify(self) -> dict:
        if not self.path.exists():
            return {"ok": True, "n": 0, "errors": [], "results": [],
                    "genesis_ok": True}
        # The chain is MULTI-ERA: receipts bind to the WAV of their session
        # (the current master OR a superseded dev master). The verify checks
        # each receipt's binding INTEGRITY (the kind + a present valid hash);
        # the strict single-hash check is available to callers via
        # verify_chain(path, expected_input_sha256=...).
        return verify_chain(self.path, expected_input_sha256=None)

    # -- the session-store binding (the D7 deferral) --------------------------
    def _receipts(self) -> list[dict]:
        """The chain's receipts, in order (empty when the file is absent)."""
        if not self.path.exists():
            return []
        return [json.loads(line) for line in
                self.path.read_text(encoding="utf-8").splitlines()
                if line.strip()]

    def session_anchor_receipts(self, session_id: str | None = None) -> list[dict]:
        """The bound session-anchor receipts, in chain order.

  The anchor payload is ``receipt["report"]["anchor"]``; the receipts are
  the chain's record of the session store (recoverable from the chain).
  """
        out = []
        for r in self._receipts():
            rep = r.get("report") or {}
            if rep.get("schema") != "phibed/session-anchor-v1":
                continue
            anchor = rep.get("anchor") or {}
            if session_id is not None and anchor.get("session_id") != session_id:
                continue
            out.append(r)
        return out

    def session_refusal_receipts(self) -> list[dict]:
        """The bound session-refusal receipts, in chain order."""
        return [r for r in self._receipts()
                if (r.get("report") or {}).get("schema") == "phibed/refusal-v1"]

    def latest_anchor(self) -> dict | None:
        """The anchor payload of the LAST bound session anchor (or None)."""
        receipts = self.session_anchor_receipts()
        if not receipts:
            return None
        return receipts[-1]["report"]["anchor"]

    def find_anchor(self, session_id: str, seed: int | None = None) -> dict | None:
        """The latest bound anchor for ``session_id`` (optionally pinned to a
  seed). ``None`` when the chain carries no such anchor."""
        found = None
        for r in self.session_anchor_receipts(session_id):
            anchor = r["report"]["anchor"]
            if seed is not None and int(anchor.get("seed", -1)) != int(seed):
                continue
            found = anchor
        return found

    def count_anchors(self) -> int:
        """The number of anchor receipts bound into the chain."""
        return len(self.session_anchor_receipts())

    def write_session_anchor(self, anchor: dict, timestamp=None,
                                clock: str = CLOCK_WALL_PROVENANCE,
                                binding: dict | None = None) -> dict:
        """Seal a per-session anchor (the persisted session state) into the chain.

  ``binding`` (optional) is a declared annotation carried in the report
  (e.g. ``{"rebound_from_store": True, "original_receipt_hash":...}``);
  it never alters the anchor payload.
  """
        report = {
            "schema": "phibed/session-anchor-v1",
            "provenance": "instrument",
            "model": {"name": "phibed_session_anchor", "version": "1.0.0",
                        "calibration_id": "F5-reboot-from-floor",
                        "physics": "classical",
                        "label": "[session anchor]"},
            "anchor": anchor,
        }
        if binding:
            report["binding"] = dict(binding)
        return self.append(report, timestamp=timestamp, clock=clock)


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


if __name__ == "__main__": # pragma: no cover
    print("phibed receipts self_check():", self_check() or "clean")
    print("schema:", RECEIPT_SCHEMA, "| instrument:", INSTRUMENT,
            "| units:", UNITS, "| genesis:", GENESIS_HASH[:16])
