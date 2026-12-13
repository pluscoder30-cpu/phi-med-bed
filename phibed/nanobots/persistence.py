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
 try:
  p.parent.mkdir(parents=True, exist_ok=True)
  with p.open("a", encoding="utf-8") as fh:
   fh.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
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
  "chars": len(json.dumps(record, ensure_ascii=False, default=str)),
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
  "n_records": len(records),
  "n_corrupt": len(bad),
  "corrupt_indices": bad,
  "n_torn": len(torn),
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
