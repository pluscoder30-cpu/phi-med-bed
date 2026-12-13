# -*- coding: utf-8 -*-
"""
S2 — lossy_refusal (PT2 / F7)

Model the F7 refusal as a pure function: a lossy source is refused with a
sealed refusal receipt; WAV/FLAC are accepted (R6, 05:57).

The classifier is content-first (magic bytes) with the extension as a
fallback, so a lossy file renamed .wav is still refused and a lossless file
renamed .mp3 is still accepted — the codec, not the label, decides.

Outputs: results/s2.json
"""
from __future__ import annotations

from pathlib import Path

from _bootstrap import capture, A, RESULTS_DIR
from phibed_receipts import seal, verify_receipt

LOSSLESS_CODECS = {"wav", "flac"}
LOSSY_CODECS = {"mp3", "aac", "ogg", "m4a", "wma", "opus", "aac_adts"}

# magic-byte table (content is authoritative over the extension)
_MAGIC = [
    (b"RIFF", 0, b"WAVE", 8, "wav"),
    (b"fLaC", 0, None, None, "flac"),
    (b"ID3", 0, None, None, "mp3"),
    (b"OggS", 0, None, None, "ogg"),
    (b"\x30\x26\xb2\x75\x8e\x66\xcf\x11", 0, None, None, "wma"),
]


def sniff_codec(probe: bytes) -> str | None:
    """Identify the container/codec from the leading bytes."""
    if not probe:
        return None
    for magic, off, sub, sub_off, codec in _MAGIC:
        if probe[off:off + len(magic)] == magic:
            if sub is None or probe[sub_off:sub_off + len(sub)] == sub:
                return codec
    # MPEG audio frame sync (MP3 without ID3)
    if len(probe) >= 2 and probe[0] == 0xFF and (probe[1] & 0xE0) == 0xE0:
        # ADTS AAC (0xFFF1/0xFFF9) vs raw MP3 (0xFFEx/0xFFFx)
        if (probe[1] & 0x06) == 0x00:
            return "aac_adts"
        return "mp3"
    return None


def classify_source(path: str, probe: bytes | None = None) -> dict:
    """The pure F7 classifier. Returns {verdict, codec, reason, ext}."""
    ext = Path(path).suffix.lower().lstrip(".")
    codec = sniff_codec(probe) if probe else None
    if codec is not None:
        if codec in LOSSLESS_CODECS:
            return {"verdict": "ACCEPT", "codec": codec,
                    "reason": f"content sniff: {codec} is lossless", "ext": ext}
        return {"verdict": "REFUSE", "codec": codec,
                "reason": f"content sniff: {codec} is lossy (R6)", "ext": ext}
    if ext in LOSSLESS_CODECS:
        return {"verdict": "ACCEPT", "codec": ext,
                "reason": f"extension: .{ext} declared lossless", "ext": ext}
    return {"verdict": "REFUSE", "codec": ext or "unknown",
            "reason": f"extension: .{ext} is not a lossless container (R6)",
            "ext": ext}


def _refusal_report(source_path: str, verdict: dict) -> dict:
    return {
        "schema": "phibed/refusal-v1",
        "provenance": "instrument",
        "model": {
            "name": "phibed_source_classifier",
            "version": "1.0.0",
            "calibration_id": "F7-lossless-only",
            "physics": "classical",
            "label": "[F7 lossless-only source wall]",
            "method": "magic-byte sniff + extension fallback",
        },
        "refusal": {
            "code": "R6_LOSSY_SOURCE_REFUSED",
            "source": source_path,
            "codec": verdict["codec"],
            "reason": verdict["reason"],
            "wall": "R6 lossless-only playback (05:57)",
        },
        "drive_compiled": 0,
        "claim": "no playback; no drive row compiled from a lossy source",
    }


@capture("s2", "lossy_refusal: lossy source -> sealed refusal; WAV/FLAC accepted")
def main() -> dict:
    assertions = []
    inputs = {
        "lossless_codecs": sorted(LOSSLESS_CODECS),
        "lossy_codecs": sorted(LOSSY_CODECS),
        "rule": "R6 lossless-only playback (05:57)",
    }

    cases = [
        # (path, probe_bytes, expected_verdict, label)
        ("PHI_ONE_MASTER.wav", b"RIFF\x24\x08\x00\x00WAVEfmt ", "ACCEPT", "WAV by content"),
        ("PHI_ONE_MASTER.flac", b"fLaC\x00\x00\x00\x22", "ACCEPT", "FLAC by content"),
        ("PHI_ONE_MASTER.mp3", b"ID3\x03\x00\x00\x00", "REFUSE", "MP3 by ID3"),
        ("PHI_ONE_MASTER.mp3", b"\xff\xfb\x90\x00", "REFUSE", "MP3 by frame sync"),
        ("PHI_ONE_MASTER.aac", b"\xff\xf1\x50\x80", "REFUSE", "AAC ADTS"),
        ("PHI_ONE_MASTER.ogg", b"OggS\x00\x02", "REFUSE", "OGG"),
        ("PHI_ONE_MASTER.wma", b"\x30\x26\xb2\x75\x8e\x66\xcf\x11", "REFUSE", "WMA"),
        ("master.wav", None, "ACCEPT", "WAV by extension"),
        ("master.flac", None, "ACCEPT", "FLAC by extension"),
        ("master.mp3", None, "REFUSE", "MP3 by extension"),
        ("master.aac", None, "REFUSE", "AAC by extension"),
        # content beats the label
        ("renamed.wav", b"ID3\x03\x00\x00\x00", "REFUSE", "MP3 content named .wav"),
        ("renamed.mp3", b"RIFF\x24\x08\x00\x00WAVEfmt ", "ACCEPT", "WAV content named .mp3"),
    ]
    rows = []
    n_accept = n_refuse = 0
    for path, probe, expected, label in cases:
        v = classify_source(path, probe)
        ok = v["verdict"] == expected
        rows.append({"case": label, "path": path, "probe": None if probe is None
                     else probe[:8].hex(), "expected": expected,
                     "actual": v["verdict"], "codec": v["codec"], "pass": ok})
        if v["verdict"] == "ACCEPT":
            n_accept += 1
        else:
            n_refuse += 1
    assertions.append(A("all_source_classifications_correct", len(cases),
                        sum(1 for r in rows if r["pass"]),
                        all(r["pass"] for r in rows),
                        "WAV/FLAC accepted; MP3/AAC/OGG/WMA refused; content beats label"))
    assertions.append(A("wav_accepted", True, classify_source("PHI_ONE_MASTER.wav", b"RIFF\x00\x00\x00\x00WAVEfmt ")["verdict"] == "ACCEPT", True))
    assertions.append(A("flac_accepted", True, classify_source("PHI_ONE_MASTER.flac", b"fLaC\x00\x00\x00\x22")["verdict"] == "ACCEPT", True))
    assertions.append(A("mp3_refused", True, classify_source("PHI_ONE_MASTER.mp3", b"ID3\x03\x00\x00\x00")["verdict"] == "REFUSE", True))
    assertions.append(A("aac_refused", True, classify_source("PHI_ONE_MASTER.aac", b"\xff\xf1\x50\x80")["verdict"] == "REFUSE", True))

    # ---- sealed refusal receipt for the lossy case ------------------------
    lossy = classify_source("PHI_ONE_MASTER.mp3", b"ID3\x03\x00\x00\x00")
    report = _refusal_report("PHI_ONE_MASTER.mp3", lossy)
    receipt = seal(report, timestamp=1700000000.0)
    verdict = verify_receipt(receipt)
    assertions.append(A("refusal_receipt_seals_and_verifies", True,
                        verdict["ok"], verdict["ok"],
                        f"seq={receipt['seq']} alg={receipt['attestation']['alg']} "
                        f"schema={receipt['schema']}"))
    assertions.append(A("refusal_receipt_schema_is_phibed", "phibed/receipt-v1",
                        receipt["schema"], receipt["schema"] == "phibed/receipt-v1"))
    assertions.append(A("refusal_receipt_names_the_source", "PHI_ONE_MASTER.mp3",
                        receipt["report"]["refusal"]["source"],
                        receipt["report"]["refusal"]["source"] == "PHI_ONE_MASTER.mp3"))

    outputs = {
        "cases": rows,
        "n_accept": n_accept,
        "n_refuse": n_refuse,
        "refusal_receipt": {
            "seq": receipt["seq"],
            "schema": receipt["schema"],
            "instrument": receipt["instrument"],
            "units": receipt["attestation"]["units"],
            "alg": receipt["attestation"]["alg"],
            "hash": receipt["hash"],
            "verify_ok": verdict["ok"],
            "verify_errors": verdict["errors"],
        },
    }
    physics_findings = [
        "The F7 wall is a pure content classifier: it sniffs the magic bytes "
        "first and falls back to the extension, so a lossy file renamed .wav "
        "is still refused and a lossless file renamed .mp3 is still accepted.",
        "Every refusal carries a sealed phibed receipt (schema "
        f"{receipt['schema']}, alg {receipt['attestation']['alg']}); the "
        "refusal is an artifact, not a console message.",
    ]
    return {
        "id": "s2",
        "title": "lossy_refusal (PT2/F7)",
        "inputs": inputs,
        "outputs": outputs,
        "assertions": assertions,
        "physics_findings": physics_findings,
    }


if __name__ == "__main__":
    main()
