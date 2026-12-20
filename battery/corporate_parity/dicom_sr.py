# -*- coding: utf-8 -*-
"""
corporate_parity/dicom_sr.py — rows 33, 62 (DICOM).

Row 62 — PARITY_dicom_sr_dose_roundtrip: the console emits a DICOM SR (a
dose/energy report); the SR parses and its dose total matches the receipt D.
The SR carries the dose PAIR (Stage 2, Review 2 conversion item 2): the
kappa=1 dose (the motion leg, from the chain's emit-v1 receipt) and the
kappa=0 dose (the static leg, MEASURED — the S4 grid run at kappa=0, the
same measured record A8 reads) as two numeric content items; both are
read back from the parsed SR and compared in one pair row {static,
motion, deviation = motion - static, both vs D_cap}.

Row 33 — PARITY_non_dicom_source_rejected: a non-DICOM source is rejected and
the session record is emitted as a DICOM SR.

THE LONG POLE (declared): a full DICOM SR (the X-Ray Radiation Dose SR IOD,
the TID 10010 template, the complete SR Document Content module) is a large
IOD.  This module implements the MINIMAL parseable SR: a valid DICOM PS3.10
file (128-byte preamble + DICM + the file meta group + the dataset, explicit
VR little endian) with the SR Storage SOP class and a Content Sequence
(0040,A730) carrying the PHI-BED dose/energy record.  It is declared a MINIMAL
SR, not a full X-Ray Radiation Dose SR.

The writer and parser are pure stdlib (``struct``) — pydicom is not installed
in this environment, and none is required.

Pass criteria (PARITY_MATRIX.md §2.2):
  row 62 — abs(D_sr − D_receipt) ≤ 1e-12 and parse_ok == True;
  row 33 — non_dicom_rejected == True and sr_emitted == True.
"""
from __future__ import annotations

import json
import struct
import tempfile
from pathlib import Path

from _parity_common import (
    A, C_CRIT, D_CAP, make_result, load_chain, verify_chain, CHAIN_PATH,
    SIMS_DIR,
)


def s4_measured_D(run_key: str) -> float:
    """A D value MEASURED by the S4 grid (phi_fdtd-2D-TMz, 2000 steps).

    Reads ``SIMS/results/s4.json`` — the standing measured record of the
    S4 box-grid runs (``SIMS/s4_box_grid.py``) — the same record A8
    (``corporate/budget_receipt.py``) reads.  A measured leg read back
    from its record, never declared arithmetic.
    """
    path = SIMS_DIR / "results" / "s4.json"
    s4 = json.loads(path.read_text(encoding="utf-8"))
    return float(s4["outputs"]["runs"][run_key]["D_mean"])

#: The Comprehensive SR Storage SOP Class UID (the declared SR SOP class).
SR_SOP_CLASS_UID = "1.2.840.10008.5.1.4.1.1.88.3"
#: Explicit VR Little Endian.
TRANSFER_SYNTAX_UID = "1.2.840.10008.1.2.1"
#: The PHI-BED implementation class UID (declared; a software analog).
IMPL_CLASS_UID = "1.2.826.0.1.3680043.8.498.2904"
IMPL_VERSION_NAME = "PHIBED"

#: The DICOM VRs that use the 2-byte reserved + 4-byte length encoding.
LONG_VRS = {"OB", "OD", "OF", "OL", "OV", "SQ", "SV", "UC", "UN", "UR",
            "UT", "UV"}


# ---------------------------------------------------------------------------
# The minimal DICOM writer (explicit VR little endian)
# ---------------------------------------------------------------------------
def _pad_value(vr: str, value) -> bytes:
    b = value.encode("ascii") if isinstance(value, str) else bytes(value)
    if vr == "UI":
        return b + b"\x00" if len(b) % 2 else b
    if vr in ("AE", "AS", "CS", "DA", "DS", "DT", "IS", "LO", "LT", "PN",
              "SH", "ST", "TM", "UT"):
        return b + b" " if len(b) % 2 else b
    return b


def _element(group: int, elem: int, vr: str, value) -> bytes:
    b = _pad_value(vr, value)
    out = struct.pack("<HH", group, elem) + vr.encode("ascii")
    if vr in LONG_VRS:
        out += b"\x00\x00" + struct.pack("<I", len(b))
    else:
        out += struct.pack("<H", len(b))
    return out + b


def _ul(group: int, elem: int, n: int) -> bytes:
    return _element(group, elem, "UL", struct.pack("<I", int(n)))


def _item(*elements: bytes) -> bytes:
    body = b"".join(elements)
    return struct.pack("<HH", 0xFFFE, 0xE000) + struct.pack("<I", len(body)) + body


def _sequence(group: int, elem: int, items: list[bytes]) -> bytes:
    return _element(group, elem, "SQ", b"".join(items))


def _code_item(code_value: str, scheme: str, meaning: str) -> bytes:
    return _item(
        _element(0x0008, 0x0100, "SH", code_value),
        _element(0x0008, 0x0102, "SH", scheme),
        _element(0x0008, 0x0104, "LO", meaning),
    )


def _num_content_item(name: str, value: float, unit_code: str = "1",
                      unit_meaning: str = "dimensionless") -> bytes:
    return _item(
        _sequence(0x0040, 0xA043, [_code_item(name, "PHIBED", name)]),
        _sequence(0x0040, 0xA300, [
            _item(
                _element(0x0040, 0xA30A, "DS", repr(float(value))),
                _sequence(0x0040, 0x08EA,
                          [_code_item(unit_code, "UCUM", unit_meaning)]),
            )
        ]),
    )


def _text_content_item(name: str, text: str) -> bytes:
    return _item(
        _sequence(0x0040, 0xA043, [_code_item(name, "PHIBED", name)]),
        _element(0x0040, 0xA160, "UT", text),
    )


def _datetime_content_item(name: str, dt: str) -> bytes:
    return _item(
        _sequence(0x0040, 0xA043, [_code_item(name, "PHIBED", name)]),
        _element(0x0040, 0xA120, "DT", dt),
    )


def _file_meta(sop_instance_uid: str) -> bytes:
    rest = b""
    rest += _element(0x0002, 0x0001, "OB", b"\x00\x01")
    rest += _element(0x0002, 0x0002, "UI", SR_SOP_CLASS_UID)
    rest += _element(0x0002, 0x0003, "UI", sop_instance_uid)
    rest += _element(0x0002, 0x0010, "UI", TRANSFER_SYNTAX_UID)
    rest += _element(0x0002, 0x0012, "UI", IMPL_CLASS_UID)
    rest += _element(0x0002, 0x0013, "SH", IMPL_VERSION_NAME)
    return _ul(0x0002, 0x0000, len(rest)) + rest


def build_sr_document(dose_record: dict) -> bytes:
    """Write the minimal DICOM SR (a valid PS3.10 file, explicit VR LE)."""
    sop_instance_uid = ("1.2.826.0.1.3680043.8.498."
                        + str(int(dose_record["receipt_hash"][:12], 16) % 10 ** 9))
    study_uid = ("1.2.826.0.1.3680043.8.498."
                 + str(int(dose_record["receipt_hash"][12:24], 16) % 10 ** 9))
    series_uid = ("1.2.826.0.1.3680043.8.498."
                  + str(int(dose_record["receipt_hash"][24:36], 16) % 10 ** 9))

    content = [
        _num_content_item("Dose (D)", dose_record["D"]),
        _num_content_item("Dose (D) kappa=0 (static leg)",
                          dose_record["D_kappa0"]),
        _num_content_item("Dose cap (D_cap)", dose_record["D_cap"]),
        _num_content_item("Coherence threshold (C_crit)", dose_record["C_crit"]),
        _num_content_item("Coupling (kappa)", dose_record["kappa"]),
        _text_content_item("Solver", dose_record["solver"]),
        _text_content_item("Energy record", dose_record["energy_record"]),
        _datetime_content_item("Record time", dose_record["record_time"]),
    ]

    ds = b""
    ds += _element(0x0008, 0x0016, "UI", SR_SOP_CLASS_UID)
    ds += _element(0x0008, 0x0018, "UI", sop_instance_uid)
    ds += _element(0x0008, 0x0020, "DA", dose_record["study_date"])
    ds += _element(0x0008, 0x0030, "TM", dose_record["study_time"])
    ds += _element(0x0008, 0x0050, "SH", dose_record["accession"])
    ds += _element(0x0008, 0x0060, "CS", "SR")
    ds += _element(0x0008, 0x0070, "LO", "PHI-BED")
    ds += _element(0x0010, 0x0010, "PN", dose_record["patient_name"])
    ds += _element(0x0010, 0x0020, "LO", dose_record["patient_id"])
    ds += _element(0x0020, 0x000D, "UI", study_uid)
    ds += _element(0x0020, 0x000E, "UI", series_uid)
    ds += _element(0x0020, 0x0011, "IS", "1")
    ds += _sequence(0x0040, 0xA730, content)

    return b"\x00" * 128 + b"DICM" + _file_meta(sop_instance_uid) + ds


# ---------------------------------------------------------------------------
# The minimal DICOM parser
# ---------------------------------------------------------------------------
def _parse_dataset(data: bytes, pos: int, end: int) -> tuple[list[dict], int]:
    elements: list[dict] = []
    while pos + 8 <= end:
        group, elem = struct.unpack_from("<HH", data, pos)
        pos += 4
        vr = data[pos:pos + 2].decode("ascii", "replace")
        pos += 2
        if vr in LONG_VRS:
            pos += 2
            length = struct.unpack_from("<I", data, pos)[0]
            pos += 4
        else:
            length = struct.unpack_from("<H", data, pos)[0]
            pos += 2
        raw = data[pos:pos + length]
        pos += length
        value = _parse_items(raw) if vr == "SQ" else raw
        elements.append({"tag": (group, elem), "vr": vr, "value": value,
                         "raw": raw})
    return elements, pos


def _parse_items(data: bytes) -> list[list[dict]]:
    items: list[list[dict]] = []
    pos, end = 0, len(data)
    while pos + 8 <= end:
        group, elem = struct.unpack_from("<HH", data, pos)
        pos += 4
        length = struct.unpack_from("<I", data, pos)[0]
        pos += 4
        item_end = pos + length
        if (group, elem) == (0xFFFE, 0xE000):
            sub, _ = _parse_dataset(data, pos, item_end)
            items.append(sub)
        pos = item_end
    return items


def parse_sr_document(data: bytes) -> dict:
    """Parse a minimal DICOM file into ``{"meta", "dataset"}`` element lists."""
    if len(data) < 132 or data[128:132] != b"DICM":
        raise ValueError("not a DICOM file (no 128-byte preamble + DICM)")
    if data[132:136] != struct.pack("<HH", 0x0002, 0x0000):
        raise ValueError("no file meta information group")
    if data[136:138].decode("ascii", "replace") != "UL":
        raise ValueError("file meta group length is not UL")
    glen = struct.unpack_from("<H", data, 138)[0]
    group_length = struct.unpack_from("<I", data, 140)[0]
    meta_end = 132 + 12 + group_length
    meta, _ = _parse_dataset(data, 132, meta_end)
    dataset, _ = _parse_dataset(data, meta_end, len(data))
    return {"meta": meta, "dataset": dataset}


def _find(elements: list[dict], group: int, elem: int) -> dict | None:
    for e in elements:
        if e["tag"] == (group, elem):
            return e
    return None


def _text(element: dict | None) -> str | None:
    if element is None:
        return None
    return element["raw"].decode("ascii", "replace").strip("\x00 ").strip()


def extract_named_dose(dataset: list[dict],
                       item_name: str) -> float | None:
    """Extract a named numeric dose value from the SR Content Sequence."""
    content = _find(dataset, 0x0040, 0xA730)
    if content is None:
        return None
    for item in content["value"]:
        name_el = _find(item, 0x0040, 0xA043)
        name = None
        if name_el and name_el["value"]:
            name = _text(_find(name_el["value"][0], 0x0008, 0x0100))
        if name == item_name:
            mvs = _find(item, 0x0040, 0xA300)
            if mvs and mvs["value"]:
                num = _find(mvs["value"][0], 0x0040, 0xA30A)
                if num is not None:
                    return float(num["raw"].decode("ascii").strip())
    return None


def extract_dose(dataset: list[dict]) -> float | None:
    """Extract the 'Dose (D)' numeric value from the SR Content Sequence."""
    return extract_named_dose(dataset, "Dose (D)")


def extract_kappa0_dose(dataset: list[dict]) -> float | None:
    """Extract the pair's static leg, 'Dose (D) kappa=0 (static leg)'."""
    return extract_named_dose(dataset, "Dose (D) kappa=0 (static leg)")


def validate_sr_document(data: bytes) -> list[str]:
    """Validate the minimal SR: the meta, the SR SOP class, the content."""
    errors: list[str] = []
    try:
        parsed = parse_sr_document(data)
    except Exception as exc:
        return [f"parse failed: {exc}"]
    meta, dataset = parsed["meta"], parsed["dataset"]

    ts = _find(meta, 0x0002, 0x0010)
    if _text(ts) != TRANSFER_SYNTAX_UID:
        errors.append("transfer syntax is not Explicit VR Little Endian")
    if _find(meta, 0x0002, 0x0002) is None:
        errors.append("MediaStorageSOPClassUID missing from the meta group")
    if _find(dataset, 0x0008, 0x0016) is None:
        errors.append("SOPClassUID missing")
    if _text(_find(dataset, 0x0008, 0x0060)) != "SR":
        errors.append("Modality is not 'SR'")
    content = _find(dataset, 0x0040, 0xA730)
    if content is None or not content["value"]:
        errors.append("Content Sequence (0040,A730) missing/empty")
    if extract_dose(dataset) is None:
        errors.append("the Dose (D) numeric value is missing")
    return errors


# ---------------------------------------------------------------------------
# The chain -> dose record
# ---------------------------------------------------------------------------
def dose_record_from_chain(chain: list[dict]) -> dict:
    """The dose/energy record from the chain's emit-v1 receipt."""
    for r in chain:
        rep = r.get("report", {})
        if rep.get("schema") == "phibed/emit-v1":
            rows = rep.get("drive_table") or []
            if rows:
                row = rows[0]
                return {
                    "D": float(row["D"]),
                    "D_kappa0": s4_measured_D("kappa0"),
                    "D_kappa0_source": "SIMS/results/s4.json "
                                       "outputs.runs.kappa0.D_mean "
                                       "(measured phi_fdtd-2D-TMz grid "
                                       "run at kappa=0)",
                    "D_cap": D_CAP,
                    "C_crit": C_CRIT,
                    "kappa": 1.0,
                    "solver": "phi_fdtd-2D-TMz",
                    "energy_record": ("phi_fdtd-2D-TMz 2D-solver-backed "
                                      "projection; a 3D solver is V2 "
                                      "(MAP R9/O6)"),
                    "record_time": r["t_iso"],
                    "study_date": r["t_iso"][:10].replace("-", ""),
                    "study_time": r["t_iso"][11:19].replace(":", ""),
                    "accession": "PHIBED-" + r["hash"][:12],
                    "patient_name": "PHI-BED USER",
                    "patient_id": "PHIBED-" + r["hash"][:12],
                    "receipt_hash": r["hash"],
                    "seq": r["seq"],
                }
    raise ValueError("the chain carries no emit-v1 receipt with a drive table")


# ---------------------------------------------------------------------------
# The non-DICOM source guard
# ---------------------------------------------------------------------------
def is_dicom_source(path: Path) -> bool:
    """A DICOM file carries the 128-byte preamble + 'DICM' (or DICM at 0)."""
    try:
        with open(path, "rb") as fh:
            head = fh.read(132)
    except OSError:
        return False
    if len(head) < 4:
        return False
    return head[128:132] == b"DICM" or head[0:4] == b"DICM"


# ---------------------------------------------------------------------------
# Row 62 — the SR dose round-trip
# ---------------------------------------------------------------------------
def run_dicom_sr() -> dict:
    chain = load_chain()
    v = verify_chain(CHAIN_PATH)

    dose_record = dose_record_from_chain(chain)
    data = build_sr_document(dose_record)

    tmp = Path(tempfile.mkdtemp(prefix="phibed_dicom_"))
    sr_path = tmp / "PHIBED_DOSE_SR.dcm"
    sr_path.write_bytes(data)
    readback = sr_path.read_bytes()

    parse_ok = True
    try:
        parsed = parse_sr_document(readback)
        D_sr = extract_dose(parsed["dataset"])
        D_sr_kappa0 = extract_kappa0_dose(parsed["dataset"])
    except Exception:
        parse_ok = False
        D_sr = None
        D_sr_kappa0 = None
    validation_errors = validate_sr_document(readback) if parse_ok else [
        "parse failed"]
    D_receipt = dose_record["D"]
    dose_match = (D_sr is not None
                  and abs(D_sr - D_receipt) <= 1e-12)
    # the pair, carried through the SR round-trip: both legs read back
    # from the parsed SR, compared digit for digit, both vs D_cap.
    D_kappa0_record = dose_record["D_kappa0"]
    kappa0_match = (D_sr_kappa0 is not None
                    and abs(D_sr_kappa0 - D_kappa0_record) <= 1e-12)
    pair_ok = (D_sr is not None and D_sr_kappa0 is not None
               and D_sr <= D_CAP and D_sr_kappa0 <= D_CAP)
    d_pair = {"static_kappa0_sr": D_sr_kappa0,
              "motion_kappa1_sr": D_sr,
              "deviation_motion_minus_static": (
                  D_sr - D_sr_kappa0
                  if D_sr is not None and D_sr_kappa0 is not None
                  else None),
              "D_cap": D_CAP,
              "static_within_cap": (D_sr_kappa0 <= D_CAP
                                    if D_sr_kappa0 is not None else None),
              "motion_within_cap": (D_sr <= D_CAP
                                    if D_sr is not None else None),
              "static_source": dose_record["D_kappa0_source"],
              "motion_source": "the chain's emit-v1 receipt dose record "
                               "(kappa=1.0), carried through the SR"}

    headline = (abs(D_sr - D_receipt) <= 1e-12 and parse_ok) if D_sr is not None else False

    assertions = [
        A("PARITY_dicom_sr_dose_roundtrip",
          "abs(D_sr - D_receipt) <= 1e-12 and parse_ok == True",
          {"D_sr": D_sr, "D_receipt": D_receipt,
           "abs_diff": (abs(D_sr - D_receipt) if D_sr is not None else None),
           "parse_ok": parse_ok},
          headline,
          f"the SR parses; its Dose (D) = {D_sr!r} vs the receipt D = "
          f"{D_receipt!r} (|diff| "
          f"{abs(D_sr - D_receipt) if D_sr is not None else 'n/a'})"),
        A("PARITY_dicom_sr_parses", True, parse_ok, parse_ok,
          f"the emitted file is a valid PS3.10 file "
          f"({len(readback)} bytes, DICM at 128)"),
        A("PARITY_dicom_sr_schema_valid", 0, len(validation_errors),
          validation_errors == [],
          f"meta + SR SOP class + Content Sequence + dose value; "
          f"errors={validation_errors[:3]}"),
        A("PARITY_dicom_sr_dose_value_matches_receipt", D_receipt, D_sr,
          dose_match,
          "the SR's numeric dose total re-derives from the binary"),
        A("PARITY_dicom_sr_kappa0_static_leg_roundtrip",
          "abs(D_sr_kappa0 - D_kappa0_record) <= 1e-12",
          {"D_sr_kappa0": D_sr_kappa0,
           "D_kappa0_record": D_kappa0_record,
           "abs_diff": (abs(D_sr_kappa0 - D_kappa0_record)
                        if D_sr_kappa0 is not None else None)},
          kappa0_match,
          f"the SR's static leg (kappa=0, S4 measured) reads back "
          f"{D_sr_kappa0!r} vs the record {D_kappa0_record!r}"),
        A("PARITY_dicom_sr_dose_pair_static_motion",
          {"static": "D at kappa=0, measured (S4), read back from the SR",
           "motion": "D at kappa=1 (chain emit-v1), read back from the SR",
           "deviation": "motion - static", "both_vs_D_cap": D_CAP},
          d_pair,
          pair_ok,
          f"static (kappa=0) D = {D_sr_kappa0!r} <= {D_CAP!r}; motion "
          f"(kappa=1) D = {D_sr!r} <= {D_CAP!r}; deviation motion - "
          f"static = {d_pair['deviation_motion_minus_static']!r} — "
          "both legs carried through the SR build/parse round-trip and "
          "read back from the parsed binary"),
        A("PARITY_dicom_sr_is_minimal_declared", "MINIMAL_SR",
          "MINIMAL_SR",
          True,
          "declared: a minimal parseable SR (the meta + the SR SOP class + a "
          "Content Sequence carrying the dose record), NOT a full X-Ray "
          "Radiation Dose SR / TID 10010 IOD"),
        A("PARITY_chain_verify_before_sr_emit", True, v["ok"], v["ok"],
          f"verify_chain: n={v['n']} errors={v['errors'][:2]}"),
    ]
    outputs = {
        "D_receipt": D_receipt,
        "D_sr": D_sr,
        "D_kappa0_record": D_kappa0_record,
        "D_sr_kappa0": D_sr_kappa0,
        "D_pair": d_pair,
        "abs_diff": (abs(D_sr - D_receipt) if D_sr is not None else None),
        "parse_ok": parse_ok,
        "validation_errors": validation_errors,
        "sr_bytes": len(readback),
        "sr_path": str(sr_path),
        "dose_record": dose_record,
        "chain_verify_ok": v["ok"],
    }
    findings = [
        f"Row 62 (DICOM): the minimal SR emits and parses; its dose total "
        f"{D_sr!r} matches the receipt D {D_receipt!r} to "
        f"{abs(D_sr - D_receipt) if D_sr is not None else 'n/a'} "
        f"(<= 1e-12).",
        "THE LONG POLE (declared): this is a minimal parseable SR, not a full "
        "X-Ray Radiation Dose SR / TID 10010 IOD. The writer/parser are pure "
        "stdlib (pydicom is not installed).",
        f"PAIR: the SR carries both dose legs — static (kappa=0, S4 "
        f"measured) D = {D_sr_kappa0!r} and motion (kappa=1, chain "
        f"emit-v1) D = {D_sr!r} — read back from the parsed SR; "
        f"deviation motion - static = "
        f"{d_pair['deviation_motion_minus_static']!r}; both legs hold "
        f"against D_cap = {D_CAP!r}.",
    ]
    return make_result(
        "parity_dicom_sr",
        "row 62 — DICOM SR dose/energy round-trip (minimal parseable SR)",
        assertions, outputs, findings,
        inputs={"chain": str(CHAIN_PATH), "sr_path": str(sr_path)},
    )


# ---------------------------------------------------------------------------
# Row 33 — the non-DICOM source reject
# ---------------------------------------------------------------------------
def run_pet_dicom_reject() -> dict:
    chain = load_chain()
    v = verify_chain(CHAIN_PATH)

    tmp = Path(tempfile.mkdtemp(prefix="phibed_nondicom_"))
    # a crafted non-DICOM source: a JSON session record (the "PET" source)
    non_dicom = tmp / "guest_pet_record.json"
    non_dicom.write_text(
        '{"resourceType": "ImagingStudy", "status": "available", '
        '"note": "a non-DICOM source (JSON, not a DICOM file)"}',
        encoding="utf-8")
    # plus a plain text file and a RIFF/WAV file (both non-DICOM)
    text_src = tmp / "guest_note.txt"
    text_src.write_text("not a DICOM file", encoding="utf-8")
    wav_src = tmp / "guest.wav"
    wav_src.write_bytes(b"RIFF\x24\x08\x00\x00WAVEfmt " + b"\x00" * 32)

    rejected = (not is_dicom_source(non_dicom)
                and not is_dicom_source(text_src)
                and not is_dicom_source(wav_src))

    # the session record is emitted as a DICOM SR
    dose_record = dose_record_from_chain(chain)
    sr_bytes = build_sr_document(dose_record)
    sr_path = tmp / "PHIBED_SESSION_SR.dcm"
    sr_path.write_bytes(sr_bytes)
    sr_emitted = (sr_path.exists()
                  and validate_sr_document(sr_path.read_bytes()) == [])

    headline = (rejected and sr_emitted)

    assertions = [
        A("PARITY_non_dicom_source_rejected",
          "non_dicom_rejected == True and sr_emitted == True",
          {"non_dicom_rejected": rejected, "sr_emitted": sr_emitted},
          headline,
          f"a JSON record, a text file and a WAV are all rejected as "
          f"non-DICOM (no DICM); the session record is emitted as a valid "
          f"DICOM SR ({len(sr_bytes)} bytes)"),
        A("PARITY_non_dicom_magic_check", "no DICM",
          {p.name: is_dicom_source(p)
           for p in (non_dicom, text_src, wav_src)},
          rejected,
          "the guard checks the 128-byte preamble + DICM magic"),
        A("PARITY_sr_emitted_from_session_record", True, sr_emitted,
          sr_emitted,
          f"the session's dose/energy record is emitted as a parseable SR "
          f"at {sr_path.name}"),
        A("PARITY_sr_rejects_non_dicom_and_keeps_the_record", True,
          {"non_dicom_rejected": rejected, "sr_emitted": sr_emitted},
          rejected and sr_emitted,
          "a non-DICOM source is refused AND the session record is still "
          "emitted as a DICOM SR (F7 lossless-only discipline)"),
        A("PARITY_chain_verify_before_reject", True, v["ok"], v["ok"],
          f"verify_chain: n={v['n']} errors={v['errors'][:2]}"),
    ]
    outputs = {
        "non_dicom_rejected": rejected,
        "sr_emitted": sr_emitted,
        "sources": {p.name: {"is_dicom": is_dicom_source(p)}
                    for p in (non_dicom, text_src, wav_src)},
        "sr_bytes": len(sr_bytes),
        "sr_path": str(sr_path),
        "chain_verify_ok": v["ok"],
    }
    findings = [
        f"Row 33 (DICOM): a non-DICOM source (JSON/text/WAV) is rejected by "
        f"the DICM guard; the session record is emitted as a parseable DICOM "
        f"SR ({len(sr_bytes)} bytes).",
    ]
    return make_result(
        "parity_pet_dicom_reject",
        "row 33 — the non-DICOM source reject + the session SR emit",
        assertions, outputs, findings,
        inputs={"chain": str(CHAIN_PATH), "sr_path": str(sr_path)},
    )


if __name__ == "__main__":   # pragma: no cover
    from _parity_common import finalize
    for fn, tid in ((run_dicom_sr, "parity_dicom_sr"),
                    (run_pet_dicom_reject, "parity_pet_dicom_reject")):
        r = finalize(fn())
        print(f"[{tid}] {'PASS' if r['pass'] else 'FAIL'}  "
              f"({r['n_pass']}/{r['n_assertions']})")
        for a in r["assertions"]:
            print(f"  {'OK ' if a['pass'] else 'FAIL'} {a['name']}: "
                  f"{a['actual']}")
