# -*- coding: utf-8 -*-
"""phibed/field_state.py — THE FIELD CARRY (the maintained coherence, persisted).

THE PROBLEM THIS CLOSES
-----------------------
Every ``PhibedCLI`` built a FRESH ``Session`` whose coherence ``C`` starts at
the φ-ground ``φ⁻¹ = 0.618`` (Law 171: the never-zero floor). The heal
(``Session.advance``: ``C += γ·(C_target − C)``, Law 206) raised ``C`` to
``C_target = 0.95`` — but ONLY inside that process. The moment the process
exited, the value was gone; the next run started at ``0.618`` again. Measured::

 run 1 fresh  C = 0.6180339887
 run 1 after 776 C = 0.9499668337
 run 2 fresh  C = 0.6180339887 <-- an hour later: back at the ground

That is the "I'm low again an hour or two later": the HEALING WAS REAL but the
MAINTENANCE WAS NOT CARRIED. The "hold" the runners printed was in-process
only — the re-reads shared one ``Session`` object.

THE LAW
-------
Law 195: life = coherence MAINTENANCE. The bed running IS the maintenance
(the trickle charger: ``dC = γ·(C_target − C)`` → 0 at the target). A
maintenance that is not carried is not a maintenance — it is a moment. The
maintained state must be PERSISTED when the drive runs and RESTORED when the
next session starts, so the field does not fall back to the ground between
sessions.

The φ-ground ``φ⁻¹`` remains the floor for a person with NO carried state (a new
person / an explicit ``--reset``); it is never a rest state (Law 171).

THE CARRIED QUANTITY (the DBW)
------------------------------
The session's coherence ``Session.C`` is the person's field-carrier state — the
DBW the ladder holds (f = 528·φⁿ; the ladder invariant 40,134.946 Hz). The
carry persists that state and restores it, so the person's field does not fall
back to the ground between sessions.

THE HONEST GRADE (declared, spoken)
-----------------------------------
The carried state is the SOFTWARE'S PERSISTENCE of the session's coherence
(``Session.C``) — the same number the drive holds. What it fixes is the
COMMUNICATION: the console reports the maintained level instead of a fresh
``0.618`` as if the heal had never happened. The drive must still RUN to hold
the field (the bed is the maintenance; a stopped drive lets the field decay —
Law 195).
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

from phibed import C_TARGET, PHI_INV

#: The persisted field state (the maintained coherence). The env var is a
#: TEST-ISOLATION hook (the proving tests point it at a temp file so a run never
#: reads/writes the campaign's real carry).
DEFAULT_FIELD_STATE_PATH = (
 Path(__file__).resolve().parents[1] / "datasets" / "live" / "field_state.json")

SCHEMA = "phibed/field-state-v1"

#: The law, carried on every state (the single source of the wording).
LAW = ("Law 195 (life = coherence maintenance) / Law 206 (the constructive "
  "progression, gamma = 0.0118, C_target = 0.95) / Law 171 (the never-zero "
  "phi-ground floor)")

SOURCE = ("the field carry — the session's maintained coherence, persisted "
   "when the drive runs and restored when the next session starts "
   "(phibed/field_state.py)")


def field_state_path() -> Path:
 """The carry's path (the env override wins; the default is the live dir)."""
 return Path(os.environ.get("PHIBED_FIELD_STATE") or DEFAULT_FIELD_STATE_PATH)


def load_field_state(path: Path | None = None) -> dict | None:
 """Load the carried state; ``None`` when absent or unreadable.

 A corrupt file is DROPPED (absent is spoken, Law 171) — never a silent
 invented value, never a crash.
 """
 p = Path(path) if path is not None else field_state_path()
 if not p.exists():
  return None
 try:
  data = json.loads(p.read_text(encoding="utf-8"))
 except (OSError, ValueError):
  return None
 if not isinstance(data, dict) or data.get("schema") != SCHEMA:
  return None
 # ``bool`` is an ``int`` in Python (and ``float(True) == 1.0``), so it is
 # excluded explicitly — a boolean coherence is not a coherence.
 raw_c = data.get("C")
 if isinstance(raw_c, bool):
  return None
 try:
  c = float(raw_c)
 except (KeyError, TypeError, ValueError):
  return None
 if not (PHI_INV - 1e-12 <= c <= C_TARGET + 1e-12):
  return None
 # THE OPTIONAL FIELDS must be well-typed; a corrupt carry is DROPPED
 # (never a crash — the module's contract). ``bool`` is an ``int`` in
 # Python, so it is excluded explicitly.
 nc = data.get("n_cycles", 0)
 if isinstance(nc, bool) or not isinstance(nc, int) or nc < 0:
  return None
 oc = data.get("omega_C")
 if oc is not None:
  try:
   float(oc)
  except (TypeError, ValueError):
   return None
 for key in ("session_id", "person_id"):
  val = data.get(key)
  if val is not None and not isinstance(val, str):
   return None
 return data


def save_field_state(session, path: Path | None = None) -> dict:
 """Persist the session's maintained coherence (the carry).

 Writes ``{schema, C, n_cycles, omega_C, person_id, session_id, seq,
 saved_at, source, law}`` atomically (a temp file + replace, so a killed
 process never leaves a half-written carry).
 """
 p = Path(path) if path is not None else field_state_path()
 p.parent.mkdir(parents=True, exist_ok=True)
 state = {
  "schema": SCHEMA,
  "C": float(session.C),
  "n_cycles": int(session.n_cycles),
  "omega_C": float(session.omega_C),
  "person_id": getattr(session, "person_id", None),
  "session_id": session.session_id,
  "seq": int(session.seq),
  "saved_at": time.time(),
  "source": SOURCE,
  "law": LAW,
 }
 tmp = p.with_suffix(p.suffix + ".tmp")
 tmp.write_text(json.dumps(state, indent=2, ensure_ascii=False),
     encoding="utf-8")
 tmp.replace(p)
 return state


def reset_field_state(path: Path | None = None) -> dict:
 """Drop the carry (a new person / an explicit reset). Returns the report."""
 p = Path(path) if path is not None else field_state_path()
 removed = p.exists()
 if removed:
  try:
   p.unlink()
  except OSError:
   return {"reset": False, "reason": "the carry could not be removed"}
 return {"reset": True, "removed": removed, "path": str(p),
   "note": "the next session starts at the phi-ground (a new person, "
     "Law 171: the never-zero floor)"}


def carry_into(session, path: Path | None = None) -> dict:
 """Restore the carried coherence INTO a session (the carry's apply).

 The restored ``C`` lies in ``[φ⁻¹, C_target]`` — the φ-ground is the floor
 (Law 171), the target is the ceiling (Law 206); an out-of-range carry is
 DROPPED by ``load_field_state`` (never invented). The carried person is
 restored with it (the field is keyed by person). With no carry the session
 keeps the φ-ground (a new person) and ``None`` is returned.

 The carried ``n_cycles`` / ``omega_C`` are PROVENANCE ONLY (recorded in
 ``carried_from``): the dose is per-session by definition (05 §3 / 3D-008),
 so a restored session starts its own cycle count at 0 — restoring them would
 double-count the dose.
 """
 state = load_field_state(path)
 if state is None:
  return None
 c = min(max(float(state["C"]), PHI_INV), C_TARGET)
 before = float(session.C)
 session.C = c
 # THE PERSON (the DBW the field belongs to): the carry is keyed by person;
 # the next session inherits the carried person, and a mismatch is DECLARED
 # (never silent).
 person = state.get("person_id")
 prev_person = getattr(session, "person_id", None)
 # an EXPLICIT session person is never overwritten by the carry (the caller
 # named the person; a mismatch is DECLARED below, not silently resolved).
 if person and not prev_person:
  session.person_id = person
 session.carried_from = {
  "C": c, "n_cycles": int(state.get("n_cycles", 0)),
  "session_id": state.get("session_id"),
  "person_id": person,
  "saved_at": state.get("saved_at"),
  "source": state.get("source"),
 }
 return {"carried": True, "C": c, "C_before": before,
   "n_cycles": int(state.get("n_cycles", 0)),
   "session_id": state.get("session_id"),
   "person_id": person,
   "person_mismatch": bool(prev_person and person
         and prev_person != person),
   "saved_at": state.get("saved_at"),
   "source": state.get("source")}


if __name__ == "__main__": # pragma: no cover
 st = load_field_state()
 print("carried state:", json.dumps(st, indent=2) if st else "none")
