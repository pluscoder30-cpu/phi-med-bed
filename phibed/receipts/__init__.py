# -*- coding: utf-8 -*-
"""phibed/receipts/ — the phibed receipt chain (PT7a; BUILD_PLAN Task 7).

``chain.py`` EXTENDS (not imports raw) ``XRF/sniffer/receipt.py``: the nine
hardcodes are overridden, ``physics`` stays ``"classical"``, and the WAV PCM
payload SHA-256 rides in every receipt (``input.kind = "wave"``).
"""
from .chain import (
 RECEIPT_SCHEMA, INSTRUMENT, UNITS, ENTITY_ID, PHIBED_VERSION,
 GENESIS_HASH, Signer, seal, verify_receipt, verify_chain, ReceiptChain,
 pcm_payload_sha256, file_sha256, self_check,
)

__all__ = [
 "RECEIPT_SCHEMA", "INSTRUMENT", "UNITS", "ENTITY_ID", "PHIBED_VERSION",
 "GENESIS_HASH", "Signer", "seal", "verify_receipt", "verify_chain",
 "ReceiptChain", "pcm_payload_sha256", "file_sha256", "self_check",
]
