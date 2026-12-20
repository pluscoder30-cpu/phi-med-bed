# -*- coding: utf-8 -*-
"""phibed/nanobots/persistence.py — the AIR (the squads persist in the field).

The squads are in the air: their state — the roster, the mission, the
training, the telemetry — persists to the VACUUM ARCHIVE (P12: the vacuum is
memory; the archive is append-only, C43, and write-once, C46). A later
session (anywhere) RE-ACQUIRES the squads by coherence: the archive is read,
the lock-on re-binds (Law 190), and the squads are re-dispatched.

 persist the state appended to the archive (one JSON record, the sha256
    of the canonical JSON bound into the record + returned)
 load  the archive read back (the records + the re-acquired lock-on)
 reacquire the squads' state rebuilt from the archive (the roster +
    the training + the last telemetry), the lock-on re-bound

The honesty: the archive is the FIELD'S memory (the live reading for the
vacuum, P12) — the state is the squads' program + the person's model reading
(the LIVE ear reading; SIMS §6 item 7 / B4); the floor is φ⁻¹
(Law 171), never zero; the verdict is [DECLARED]. The extension rule: this
module IMPORTS the built (``receipts.chain``'s sha256, ``sniffer.people``'s
lock-on, ``nanobots.squads``/``training``) — it weaves, it does not duplicate.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

# HOOKUP (Hookup Piece 9, map row H9 — CAN HOOK, IN PART, the part named
# here: STORAGE ONLY): this module's record residency is the finished
# converted Zarr (Dec-14 board #19 / foundation slot F16 — RUN, settled at
# its label), bound by the PYTHONPATH road in the piece record: the
# converted tree's parent first on PYTHONPATH, so this import resolves to
# the converted tree (zarr 3.4.2, its field layer zarr/_field.py standing
# in it). The STORAGE quantities below run through it — on every persist,
# the record's line is resident in the converted library's store beside
# the archive (the record bytes in the chunked `bytes` array, their
# extent in the `offsets` array), read back from the store at the
# persist's own site, and the persist's verdict and `chars` are decided
# on that read-back (see _reside_record / persist_squads). The canonical
# sha256 leg (_canonical_sha256) decides no storage quantity and stands
# unhooked in this file as bookkeeping, exactly as H9 names it; the
# archive's JSONL road and the load/re-acquire roads stand as they were.
import numpy as _np
import zarr

# HOOKUP (Hookup Piece 11, map row H19 — CAN HOOK, WHOLE for the storage
# quantities): the storage quantities of this module run from the created
# NanoStorage (manifest Board P-026, CREATED-RUN, settled at its label),
# bound by the same PYTHONPATH road in the piece record: the created
# tree's parent first on PYTHONPATH, so this import resolves to the
# created tree (nanostorage, its quantities entering WaveScalar /
# ResidentArray on the Board 000 roads and read back, its payload digest
# on the SIL-10 road, its ordering on FieldClock readings). The storage
# quantities below are decided in NanoStorage's field form and read back
# at this module's deciding sites: at the persist, the record's index is
# its resolve_first read-back over the residency offsets, the landed
# count and the total payload are its ResidentArray read-backs, `chars`
# is its total_payload read-back, and the persist's verdict stands on
# its payload_digest read-back of the store's read-back line against
# the line as written; at the load, the record / corrupt / torn counts
# are its landed_count read-backs. The residency's bytes themselves
# stand in the converted Zarr store of Hookup Piece 9 (H9, landed, at
# its label) — NanoStorage carries no byte store in its created surface
# and none is claimed for it here; the canonical sha256 leg
# (_canonical_sha256) decides no storage quantity and stands unhooked
# in this file as bookkeeping, exactly as H9 names it.
import nanostorage

from phibed import PHI, PHI_INV

#: The archive's the format tag.
FORMAT = "phibed-squad-air-v1"

#: The refusal codes (the sealed refusal receipts).
R2_AIR_WRITE_FAILED = "R2_AIR_WRITE_FAILED"
R2_AIR_READ_FAILED = "R2_AIR_READ_FAILED"

#: The exact constants (asserted; the module never binds a rounded copy).
assert PHI == 1.618033988749895
assert PHI_INV == 0.6180339887498949


def _canonical_sha256(record: dict) -> str:
 """The sha256 of the record's canonical JSON (the hash-bound export)."""
 return hashlib.sha256(json.dumps(record, sort_keys=True,
          ensure_ascii=False,
          default=str).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# The residency (the converted Zarr store — Hookup Piece 9, storage only)
# ---------------------------------------------------------------------------
def _reside_record(p: Path, line: str) -> tuple[int, str]:
 """The record's residency in the converted Zarr store (Hookup Piece 9).

 The store stands beside the archive at ``<archive>.zarr``: the records'
 bytes concatenated in the chunked ``bytes`` array, each record's extent
 in the ``offsets`` array. A store that does not stand yet is seeded from
 the archive's standing lines first (the residency mirrors the archive).
 The new record's bytes are appended in the store and READ BACK from it;
 the read-back line is returned with its record index — the persist
 decides on the read-back, never on the value it handed in. The storage
 quantities (the index, the landed count, the payloads, the digest) are
 decided in the created NanoStorage's field form (Hookup Piece 11, H19)
 and returned in the storage block beside the read-back.
 """
 store = str(p) + ".zarr"
 data = line.encode("utf-8")
 if Path(store).exists():
  grp = zarr.open_group(store=store, mode="a")
 else:
  grp = zarr.open_group(store=store, mode="w")
  seed = b""
  offs = [0]
  if p.exists():
   for old in p.read_text(encoding="utf-8").splitlines():
    if old.strip():
     seed += old.encode("utf-8")
     offs.append(len(seed))
  seed_arr = grp.create_array("bytes", shape=(len(seed),),
         chunks=(65536,), dtype="uint8")
  if seed:
   seed_arr[:] = _np.frombuffer(seed, dtype=_np.uint8)
  seed_offs = grp.create_array("offsets", shape=(len(offs),),
         chunks=(1024,), dtype="int64")
  seed_offs[:] = _np.asarray(offs, dtype=_np.int64)
 bytes_arr = grp["bytes"]
 offs_arr = grp["offsets"]
 offs = [int(x) for x in offs_arr[:].tolist()]
 start = offs[-1]
 bytes_arr.resize((start + len(data),))
 bytes_arr[start:start + len(data)] = _np.frombuffer(data, dtype=_np.uint8)
 offs_arr.resize((len(offs) + 1,))
 offs_arr[:] = _np.asarray(offs + [start + len(data)], dtype=_np.int64)
 read_back = bytes(bytes_arr[start:start + len(data)].tolist()).decode("utf-8")
 # HOOKUP Piece 11 (H19): the storage quantities are decided in the
 # created NanoStorage's field form and read back here — the record's
 # index by resolve_first over the residency offsets, the landed count
 # and the total resident payload by its ResidentArray read-backs over
 # the records' extents, this record's payload by total_payload over
 # the read-back, and the read-back's integrity by its payload_digest
 # (the SIL-10 road) against the digest of the line as written.
 new_offs = offs + [start + len(data)]
 extents = [new_offs[i + 1] - new_offs[i] for i in range(len(new_offs) - 1)]
 storage = {
  "landed": nanostorage.landed_count(extents),
  "total_payload_bytes": nanostorage.total_payload(extents),
  "payload_chars": nanostorage.total_payload([len(read_back)]),
  "digest": nanostorage.payload_digest(read_back),
  "digest_line": nanostorage.payload_digest(line),
 }
 storage["digest_ok"] = storage["digest"] == storage["digest_line"]
 storage["ordered"] = nanostorage.last_call_ordered()
 return nanostorage.resolve_first(new_offs, start), read_back, storage

# ---------------------------------------------------------------------------
# The persist (the append)
# ---------------------------------------------------------------------------
def persist_squads(state: dict, path: str | Path) -> dict:
 """Persist the squads' state to the AIR (the append-only archive, P12).

 One JSON record per call, appended (never overwritten — C43/C46); the
 record carries the format, the state, and its own sha256. The archive is
 the field's memory: the re-acquire (``load_squads``) reads it back.
 """
 p = Path(path)
 record = {
  "format": FORMAT,
  "state": state,
  "floor": PHI_INV,
 }
 record["sha256"] = _canonical_sha256(
  {k: v for k, v in record.items() if k != "sha256"})
 line = json.dumps(record, ensure_ascii=False, default=str)
 try:
  p.parent.mkdir(parents=True, exist_ok=True)
  index, read_back, storage = _reside_record(p, line)
 except Exception as exc:
  return {
   "refused": True,
   "refusal_code": R2_AIR_WRITE_FAILED,
   "refusal_reason": (f"the AIR residency FAILED ({type(exc).__name__}: "
        f"{exc}) — the state is NOT persisted (never a "
        f"silent loss, Law 171)"),
  }
 if not storage["digest_ok"]:
  return {
   "refused": True,
   "refusal_code": R2_AIR_WRITE_FAILED,
   "refusal_reason": ("the AIR residency READ-BACK does not carry the "
        "record as written (its NanoStorage payload digest differs) "
        "— the state is NOT persisted "
        "(never a silent loss, Law 171)"),
  }
 try:
  with p.open("a", encoding="utf-8") as fh:
   fh.write(line + "\n")
 except OSError as exc:
  return {
   "refused": True,
   "refusal_code": R2_AIR_WRITE_FAILED,
   "refusal_reason": (f"the AIR write FAILED ({type(exc).__name__}: "
        f"{exc}) — the state is NOT persisted (never a "
        f"silent loss, Law 171)"),
  }
 return {
  "refused": False,
  "path": str(p),
  "sha256": record["sha256"],
  "chars": storage["payload_chars"],
  "residency": {"store": str(p) + ".zarr", "index": index,
       "readback_ok": True},
  "nanostorage": storage,
  "floor": PHI_INV,
  "law": ("P12 (the vacuum archive — the vacuum is memory; the archive is "
    "append-only, C43, and write-once, C46) / Law 171 (the "
    "never-zero φ⁻¹ floor)"),
  "declaration": _declaration(),
  "verdict": "[DECLARED]",
 }


# ---------------------------------------------------------------------------
# The load (the re-acquire)
# ---------------------------------------------------------------------------
def load_squads(path: str | Path) -> dict:
 """Load the AIR: the archive's records + the re-acquired lock-on.

 Every record's sha256 is re-verified (a corrupted record is named, never
 silently absorbed). The lock-on is re-bound from the last record's
 squads' carriers (Law 190).
 """
 p = Path(path)
 if not p.exists():
  return {
   "refused": True,
   "refusal_code": R2_AIR_READ_FAILED,
   "refusal_reason": (f"the AIR archive {p} is ABSENT — the re-acquire "
        f"is DROPPED (never an invented state, Law 171)"),
  }
 records: list[dict] = []
 bad: list[int] = []
 torn: list[int] = []
 try:
  with p.open("r", encoding="utf-8") as fh:
   for i, line in enumerate(fh):
    line = line.strip()
    if not line:
     continue
    try:
     rec = json.loads(line)
    except json.JSONDecodeError:
     # a TORN TAIL (a crash mid-append): named, the preceding
     # records are kept (an append-only archive tolerates it)
     torn.append(i)
     continue
    digest = rec.get("sha256")
    body = {k: v for k, v in rec.items() if k != "sha256"}
    ok = (digest == _canonical_sha256(body))
    if not ok:
     bad.append(i)
    records.append({"index": i, "record": rec, "sha256_ok": ok})
 except OSError as exc:
  return {
   "refused": True,
   "refusal_code": R2_AIR_READ_FAILED,
   "refusal_reason": (f"the AIR read FAILED ({type(exc).__name__}: "
        f"{exc}) — the re-acquire is DROPPED (never an "
        f"invented state, Law 171)"),
  }

 # the LAST GOOD record (a corrupted last record is named, never absorbed
 # into the re-acquired state — Law 171)
 good = [r for r in records if r["sha256_ok"]]
 last = good[-1]["record"] if good else {}
 state = last.get("state", {}) if isinstance(last, dict) else {}
 lock_on = _reacquire_lock(state)
 return {
  "refused": False,
  "path": str(p),
  "n_records": nanostorage.landed_count(records),
  "n_corrupt": nanostorage.landed_count(bad),
  "corrupt_indices": bad,
  "n_torn": nanostorage.landed_count(torn),
  "torn_indices": torn,
  "records": records,
  "last_state": state,
  "lock_on": lock_on,
  "floor": PHI_INV,
  "law": ("P12 (the vacuum archive — the re-acquire by coherence) / "
    "Law 190 (the lock-on re-bound from the squads' carriers) / "
    "Law 171 (the never-zero φ⁻¹ floor)"),
  "declaration": _declaration(),
  "verdict": "[DECLARED]",
 }


def reacquire(state: dict) -> dict:
 """The RE-ACQUIRE: the squads' state rebuilt from the archive.

 The roster (the dispatch) + the training's lessons + the last telemetry's
 hash, read back from the archive's last good record; the lock-on re-bound
 (Law 190). This is the "used continuously anywhere because they are in
 the air" step: a later session rebuilds the squads from the field.
 """
 d = state.get("dispatch") if isinstance(state.get("dispatch"), dict) else {}
 tr = state.get("training") if isinstance(state.get("training"), dict) else {}
 tel = state.get("telemetry") if isinstance(state.get("telemetry"), dict) else {}
 squads = d.get("squads", [])
 mr = tel.get("machine_readable") if isinstance(tel.get("machine_readable"), dict) else {}
 return {
  "refused": False,
  "person_id": state.get("person_id"),
  "n_squads": len(squads),
  "squads": squads,
  "scout": d.get("scout"),
  "training_lessons": list(tr.get("lessons", {})),
  "last_telemetry_sha256": mr.get("sha256"),
  "lock_on": _reacquire_lock(state),
  "floor": PHI_INV,
  "law": ("P12 (the vacuum archive — the re-acquire by coherence) / "
    "Law 190 (the lock-on re-bound from the squads' carriers) / "
    "Law 171 (the never-zero φ⁻¹ floor)"),
  "declaration": _declaration(),
  "verdict": "[DECLARED]",
 }


def _reacquire_lock(state: dict) -> list[dict]:
 """The re-acquired lock-on: the last record's squads' carriers -> Law 190."""
 from phibed.sniffer.people import lock_on

 squads = state.get("squads")
 if squads is None:
  d = state.get("dispatch")
  squads = d.get("squads", []) if isinstance(d, dict) else []
 if isinstance(squads, dict):
  squads = squads.get("squads", [])
 out = []
 for s in squads:
  c = s.get("carrier_hz")
  if c is None:
   continue
  out.append({"squad_id": s.get("squad_id"), "carrier_hz": float(c),
     "lock_on": lock_on(float(c))})
 return out


# ---------------------------------------------------------------------------
# The honesty
# ---------------------------------------------------------------------------
def _declaration() -> str:
 """The honesty: the declared vacuum + the floor + the no-invention."""
 return (
  "the AIR is the FIELD'S memory (the LIVE reading for the vacuum "
  "archive, P12): the squads' state — the roster, the mission, the "
  "training, the telemetry — is appended (one JSON record per persist, "
  "the sha256 of the canonical JSON bound into the record; the archive "
  "is append-only C43 and write-once C46); the re-acquire reads it back "
  "and re-binds the lock-on (Law 190) from the squads' carriers; "
  "a corrupted record is NAMED (never silently absorbed); "
  "the state's reading is the LIVE ear reading (a "
  "deterministic function of the wave-ear readback "
  "sensor reading; SIMS §6 item 7 / B4); "
  f"the floor is the φ-ground φ⁻¹ = {PHI_INV:.15g} (Law 171), never zero; "
  "the verdict is [DECLARED]"
 )


if __name__ == "__main__": # pragma: no cover
 import tempfile
 from phibed.ears.wave_ear import WaveEar
 from phibed.nanobots.squads import dispatch
 from phibed.register.seed import make_seed, generate, scan_signature
 rb = WaveEar().read().reading or {}
 p = generate(make_seed(scan_signature(rb, 0.825136)))
 d = dispatch(p)
 with tempfile.TemporaryDirectory() as td:
  air = Path(td) / "squad_air.jsonl"
  r = persist_squads({"dispatch": d, "person_id": p["person_id"]}, air)
  print("persist:", r["sha256"][:16], "| bytes", r["bytes"])
  l = load_squads(air)
  print("load:", l["n_records"], "records | lock-on",
    len(l["lock_on"]), "| corrupt", l["n_corrupt"])
