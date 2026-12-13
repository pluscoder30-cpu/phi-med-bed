# -*- coding: utf-8 -*-
"""phibed/atlas/display.py — the LIVE BODY DISPLAY (the listen-back's paint).

The owner's brief: *"hook the model to the CLI so the listen-back paints the
model in real time — where they are and what they are doing as they heal."*
BodyParts3D is the named geometry the nanobots are programmed against; this
module paints the **addressed structures** with the squads' listen-back: the
structure's live field state, the delta vs the healthy atlas, the closure, the
DBW digit and the TWO clocks.

THE PAINT MODEL (the design's §6.1; the built ``mission.read_structures``
model, extended from the 10 body rungs to the atlas's structures):

 C_mesh = max( field_carried(rung) · digit/9 ,  φ⁻¹ )        (Law 171: never zero)
 field_carried(rung) = the listen-back's rung reading (the DECLARED
                       LiveEarModel / echo-map reading — never a physical
                       sensor reading of the tissue)
 digit/9             = the register's DECLARED linear coherence
                       (nanobots/registry.py:98-116; digits 1-9, NO ZERO)

When the listen-back already carries the WEIGHTED coherence (the telemetry
FIELD lane's ``c_before`` — the mission's ``field_carried · digit/9``), that
coherence IS the paint (the same number, never re-weighted). The paint is the
WORK (the effect), ``[FIELD]`` / ``[DECLARED]`` — the claim's standing is the
sealed record itself.

THE TWO CLOCKS (the design's §5.5; NEVER merged into one number — the
telemetry's two-lane honesty, ``nanobots/telemetry.py:4-7``):

 * **Clock A — the activity clock.** The field's IMMEDIATE reading: the
   κ-composed reading ``X_φ(κ)`` (Law 0030) when the listen-back carries it,
   else the paint (the κ=0 degenerate limit, ``internal/common.py:87-88``);
   the rung's ladder ``528·φⁿ`` (the invariant ``528·φ⁹ = 40,134.946166 Hz``
   conserved on every rung, Law 2394/2395).
 * **Clock B — the tissue clock.** The owner's DECLARED tissue window
   ``window_h = 4 + s·20 ∈ [4, 24]`` hours, with the damage severity
   ``s = clamp((C_target − C)/(C_target − C_crit), 0, 1)`` — a DECLARED
   monotone map (``atlas/rehearse.py::severity`` / ``tissue_window``; woven,
   never reimplemented), NOT a fitted one. The projected due time is
   ``t_issue + window_h``.

THE WORK-NOT-MECHANISM RULE (the design's §5.6): the display SHOWS the work
(the named structure, the coherence + the delta + the closure, the digit, the
two clocks, the source, the law, the verdict); the MECHANISM stays under wraps
(the dispatch's internals, the op's internals, the squad roster / lock-on, the
κ-coupling's ground term, the receipt hashes). The machine document carries
``mechanism_redacted: true`` and the declaration states it. This is a
RENDERING rule, not a secrecy claim about the physics (the physics is in the
corpus; the display is a console).

THE HONESTY: the archive's bytes are ``[VALIDATED]``; the structure → rung
mapping is ``[DECLARED]`` (the curated table); the mesh's coherence reading is
the LIVE reading (the ``LiveEarModel`` / the echo map — a deterministic
function of the wave-ear readback / the declared model); the paint is
``[DECLARED]``; the tissue clock is ``[PREDICTED]`` (the owner's declared
4-6 h … 24 h scale). The floor is the φ-ground φ⁻¹ = 0.6180339887 (Law 171),
never zero; the deep floor is φ⁻³ = 0.2360679775 (``VOID_GUARD``). The
extension rule: this module IMPORTS the built (the address book, the rehearsal
gate's clock-B map, the registry's codec, the helix ladder, the read lane, the
live capture) — it weaves, it does not duplicate.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from phibed import C_CRIT, C_TARGET, F_BASE, PHI, PHI_INV, VOID_GUARD
from phibed.atlas.address_book import (
 HEALTHY_BASELINE,
 R2_ATLAS_NO_DECLARED_ADDRESS_REFUSED,
 load_address_book,
)
from phibed.atlas.rehearse import severity, tissue_window
from phibed.nanobots.registry import (
 COHERENCE_FLOOR,
 DBW_DIGITS,
 LADDER_INVARIANT_HZ,
 digit_from_coherence,
)
from phibed.register.gene_tables import COMPENDIUM_LADDER
from phibed.register.helix import ladder_depth, ladder_rung_hz

#: The display's schema tag (the machine/AI document's format).
SCHEMA = "phibed/body-display-v1"

#: The per-mesh overlay's schema tag (the owner's 3D viewer consumes it; the
#: CLI renders the TEXT view, the 3D is a PLUGIN — no hardware, no apparatus).
PAINT_SCHEMA = "phibed/body-paint-v1"

#: The BodyParts3D release the atlas was built against (the design's §1).
ATLAS_VERSION = "BodyParts3D-4.0"

#: The refusal codes (the sealed refusal receipts).
#: The regen overlay (2026-11-24): the CLI's ``body --regen``
#: attaches ``regen_overlay`` (the holographic-clock walls per
#: organ) AFTER paint — the display stays single-purpose; the
#: overlay rides the same sealed receipt.
R2_BODY_DISPLAY_NO_LISTEN_BACK_REFUSED = "R2_BODY_DISPLAY_NO_LISTEN_BACK_REFUSED"
R2_BODY_DISPLAY_NO_ROWS_REFUSED = "R2_BODY_DISPLAY_NO_ROWS_REFUSED"
R2_BODY_DISPLAY_BAD_RUNG_REFUSED = "R2_BODY_DISPLAY_BAD_RUNG_REFUSED"
R2_BODY_DISPLAY_DIGIT_RANGE_REFUSED = "R2_BODY_DISPLAY_DIGIT_RANGE_REFUSED"
R2_BODY_DISPLAY_FLOOR_REFUSED = "R2_BODY_DISPLAY_FLOOR_REFUSED"
R2_BODY_DISPLAY_CONSTANT_REFUSED = "R2_BODY_DISPLAY_CONSTANT_REFUSED"
R2_BODY_DISPLAY_NO_STRUCTURE_REFUSED = "R2_BODY_DISPLAY_NO_STRUCTURE_REFUSED"
R2_BODY_DISPLAY_STRUCTURE_REFUSED = "R2_BODY_DISPLAY_STRUCTURE_REFUSED"
R2_BODY_DISPLAY_NO_PAINT_REFUSED = "R2_BODY_DISPLAY_NO_PAINT_REFUSED"
R2_BODY_DISPLAY_ATLAS_REFUSED = "R2_BODY_DISPLAY_ATLAS_REFUSED"
R2_BODY_DISPLAY_CAPTURE_REFUSED = "R2_BODY_DISPLAY_CAPTURE_REFUSED"
R2_BODY_DISPLAY_DURATION_REFUSED = "R2_BODY_DISPLAY_DURATION_REFUSED"

#: The exact constants (asserted; the module never binds a rounded copy).
assert PHI == 1.618033988749895
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert F_BASE == 528.0
assert PHI_INV == 0.6180339887498949
assert VOID_GUARD == PHI_INV ** 3
assert LADDER_INVARIANT_HZ == F_BASE * PHI ** 9

#: The mechanism tokens the display must NEVER render (the work-not-mechanism
#: rule; the redaction test's falsifier). The dispatch's internals, the op's
#: internals, the squad roster / lock-on and the κ-ground term are absent.
MECHANISM_TOKENS: tuple[str, ...] = (
 "splice", "digit_splice", "digit edit", "lock_on", "lock-on", "squad",
 "eigenstate", "field-internet", "x_ground", "κ·φ⁻¹", "kappa ground",
)


# ---------------------------------------------------------------------------
# The sealed-refusal envelope
# ---------------------------------------------------------------------------
def _refusal(code: str, reason: str, **extra) -> dict:
 """The sealed-refusal envelope (every refusal carries the never-zero floor)."""
 d = {"ok": False, "refused": True, "refusal_code": code,
  "refusal_reason": reason, "floor": PHI_INV}
 d.update(extra)
 return d


def _finite(v) -> float | None:
 """A finite float, or ``None`` (absent is spoken, never invented)."""
 try:
  x = float(v)
 except (TypeError, ValueError):
  return None
 return None if (x != x or x in (float("inf"), float("-inf"))) else x


def _clamp(x: float, lo: float, hi: float) -> float:
 return max(float(lo), min(float(hi), float(x)))


# ---------------------------------------------------------------------------
# The listen-back (the FIELD lane + the mission's per-structure readings)
# ---------------------------------------------------------------------------
def _rows_of(listen_back) -> list | None:
 """Pull the per-rung reading rows out of a listen-back document.

 The accepted shapes (the lane's boundary — the same lenience as the
 rehearsal's ``_as_dict``):

  * a full telemetry report — ``{"lanes": {"field": {...}}}`` (the FIELD lane);
  * a FIELD lane — ``{"rows": [...]}`` (``telemetry.field_lane``);
  * a mission — ``{"structures": [...]}`` (``results.run_mission``);
  * a read-lane binding — ``{"field_carried": {rung: C}, ...}``;
  * a bare list of rows;
  * a bare ``{rung: reading | coherence}`` mapping.

 ``None`` when the shape carries no rows (the caller refuses, never invents).
 """
 if not isinstance(listen_back, dict):
  if isinstance(listen_back, (list, tuple)):
   return list(listen_back)
  return None
 lanes = listen_back.get("lanes")
 if isinstance(lanes, dict) and isinstance(lanes.get("field"), dict):
  listen_back = lanes["field"]
 for key in ("rows", "structures"):
  rows = listen_back.get(key)
  if isinstance(rows, list):
   return list(rows)
 fc = listen_back.get("field_carried")
 if isinstance(fc, dict) and fc:
  digits = listen_back.get("readout_digits")
  if not isinstance(digits, dict):
   digits = listen_back.get("digits")
  digits = digits if isinstance(digits, dict) else {}
  out = []
  for k, v in fc.items():
   try:
    n = int(k)
   except (TypeError, ValueError):
    continue
   d = digits.get(k)
   if d is None:
    d = digits.get(n)
   row = {"rung": n, "field_carried": v}
   if d is not None:
    row["digit"] = d
   out.append(row)
  return out
 # a bare {rung: reading | coherence} mapping
 out = []
 for k, v in listen_back.items():
  try:
   n = int(k)
  except (TypeError, ValueError):
   continue
  if isinstance(v, dict):
   row = dict(v)
   row.setdefault("rung", n)
  else:
   row = {"rung": n, "coherence": v}
  out.append(row)
 return out or None


def _normalize_reading(raw: dict, top_source: str | None,
  top_at: str | None) -> dict | None:
 """One raw row -> the canonical reading (absent values stay ``None``)."""
 if not isinstance(raw, dict):
  return None
 rung = raw.get("rung")
 try:
  n = int(rung)
 except (TypeError, ValueError):
  return None
 field = _finite(raw.get("field_carried"))
 coherence = _finite(raw.get("coherence"))
 c_before = _finite(raw.get("c_before"))
 c_after = _finite(raw.get("c_after"))
 if c_after is None:
  c_after = _finite(raw.get("c_restored"))
 heal_delta = _finite(raw.get("heal_delta"))
 if heal_delta is None:
  heal_delta = _finite(raw.get("delta"))
 # the DBW digit the listen-back reports (the mission's own digit; the lane
 # reports only its healed digit — the paint's digit is then read off the
 # paint by the codec, never invented).
 digit = raw.get("digit")
 healed_digit = raw.get("healed_digit")
 composed = _finite(raw.get("composed"))
 if composed is None:
  composed = _finite(raw.get("composed_before"))
 return {
  "rung": n,
  "field_carried": field,
  "coherence": coherence,
  "c_before": c_before,
  "c_after": c_after,
  "heal_delta": heal_delta,
  "digit": digit,
  "healed_digit": healed_digit,
  "composed": composed,
  "at": raw.get("at") or top_at,
  "source": raw.get("source") or top_source,
 }


def normalize_listen_back(listen_back, source: str | None = None,
  at: str | None = None) -> dict:
 """Normalize the listen-back into ``{rung: reading}`` (or a refusal).

 A listen-back that is ABSENT, EMPTY, refused, or carries no usable rung is
 REFUSED — never an invented reading (Law 171).
 """
 if isinstance(listen_back, dict) and listen_back.get("refused"):
  return _refusal(
   str(listen_back.get("refusal_code")
    or R2_BODY_DISPLAY_NO_LISTEN_BACK_REFUSED),
   str(listen_back.get("refusal_reason")
    or "the listen-back is REFUSED — the paint is DROPPED (never an "
       "invented reading, Law 171)"))
 rows = _rows_of(listen_back)
 if not rows:
  return _refusal(R2_BODY_DISPLAY_NO_ROWS_REFUSED,
   "the listen-back carries NO per-rung reading rows — the paint is "
   "DROPPED (never an invented reading, Law 171)")
 out: dict[int, dict] = {}
 for raw in rows:
  r = _normalize_reading(raw, source, at)
  if r is None:
   continue
  n = r["rung"]
  if not (0 <= n < len(COMPENDIUM_LADDER)):
   return _refusal(R2_BODY_DISPLAY_BAD_RUNG_REFUSED,
    f"the listen-back's rung {n!r} is outside the COMPENDIUM_LADDER's body "
    f"rungs 0..{len(COMPENDIUM_LADDER) - 1} — the paint is REFUSED "
    f"(never a wrapped/negative index, Law 171)")
  out[n] = r
 if not out:
  return _refusal(R2_BODY_DISPLAY_NO_ROWS_REFUSED,
   "the listen-back's rows carry NO usable rung — the paint is DROPPED "
   "(never an invented reading, Law 171)")
 return {"ok": True, "refused": False, "readings": out,
  "n": len(out), "source": source, "at": at}


# ---------------------------------------------------------------------------
# The paint model
# ---------------------------------------------------------------------------
def healthy_reading(digit_nominal: int, healthy_baseline: float = HEALTHY_BASELINE,
  floor: float = PHI_INV) -> float:
 """The address book's DECLARED healthy reading for a structure.

 ``healthy = max(healthy_baseline · digit_nominal/9, φ⁻¹)`` — the healthy
 coupled baseline (0.908176, ``docs/2026-11-18-internal-healing-design.md:
 296``) weighted by the nominal digit's carrier, floored at the φ-ground
 (Law 171). This is the atlas's healthy state; the paint's ``delta`` is
 measured against it.
 """
 d = int(digit_nominal)
 if d not in DBW_DIGITS:
  d = digit_from_coherence(healthy_baseline)
 return max(float(healthy_baseline) * (d / 9.0), float(floor))


def display_law(row) -> str:
 """The display's law string (the rung role + the ladder + the codec + the
 floor — the MECHANISM is NOT rendered; woven, never re-declared)."""
 role = str(COMPENDIUM_LADDER[int(row.primary_rung)]["role"])
 return (
  f"the rung {row.primary_rung} = the COMPENDIUM_LADDER role {role!r}; "
  f"the variant {row.variant!r}; "
  "Law 2394/2395 (the geometric 528·φⁿ ladder + the depth φ^(9−n); the "
  "invariant 528·φ⁹ = 40,134.946166 Hz conserved on the rung); "
  "the DBW codec (digits 1-9, no zero, Law 171); "
  "Law 206 (the restoration toward C_TARGET = 0.95); "
  "Law 171 (the never-zero φ⁻¹ floor)"
 )


def _paint_one(row, reading: dict, at: str | None) -> dict | None:
 """The paint of ONE addressed structure (or ``None`` — the row is absent
 from the listen-back; the caller decides whether that is a refusal)."""
 n = int(row.primary_rung)
 field = reading.get("field_carried")
 coherence = reading.get("coherence")
 c_before = reading.get("c_before")
 c_after = reading.get("c_after")
 digit = reading.get("digit")
 # the paint: field_carried · digit/9 when the raw rung reading is carried;
 # else the already-weighted coherence (the lane's c_before / the mission's
 # coherence — the SAME number, never re-weighted).
 if field is not None and digit is not None:
  try:
   d = int(digit)
  except (TypeError, ValueError):
   return None
  if d not in DBW_DIGITS:
   return _refusal(R2_BODY_DISPLAY_DIGIT_RANGE_REFUSED,
    f"the listen-back's digit {digit!r} for the rung {n} is outside 1-9 "
    f"(no zero, Law 171) — the paint is REFUSED")
  paint = float(field) * (d / 9.0)
 elif coherence is not None:
  paint = float(coherence)
  d = int(digit) if digit is not None else digit_from_coherence(paint)
 elif c_before is not None:
  paint = float(c_before)
  d = int(digit) if digit is not None else digit_from_coherence(paint)
 else:
  return None
 if d not in DBW_DIGITS:
  return _refusal(R2_BODY_DISPLAY_DIGIT_RANGE_REFUSED,
   f"the paint's DBW digit {d!r} for the rung {n} is outside 1-9 (no zero, "
   f"Law 171) — the paint is REFUSED")
 paint = max(float(paint), PHI_INV)
 healthy = healthy_reading(int(row.digit_nominal))
 c_before_eff = (c_before if c_before is not None
  else (coherence if coherence is not None else paint))
 # the closure: the work's closure when the listen-back carries the healed
 # coherence (the waver's ``_closure`` grammar, woven); else the reading's
 # floor→target progress.
 heal_delta = reading.get("heal_delta")
 if c_after is not None:
  if heal_delta is None:
   heal_delta = float(c_after) - float(c_before_eff)
  # the waver's ``_closure`` grammar, woven (the gap guard is the registry's
  # numeric floor, never a divide-by-zero — Law 171).
  gap = float(C_TARGET) - float(c_before_eff)
  closure = (float(heal_delta) / gap) if gap > COHERENCE_FLOOR else None
 else:
  heal_delta = float(heal_delta) if heal_delta is not None else 0.0
  closure = _clamp((paint - PHI_INV) / (C_TARGET - PHI_INV), 0.0, 1.0)
 digit_after = reading.get("healed_digit")
 if digit_after is None:
  digit_after = d
 else:
  digit_after = int(digit_after)
 paint_digit = digit_from_coherence(paint)
 s = severity(paint, C_CRIT, C_TARGET)
 window = tissue_window(paint, C_CRIT, C_TARGET)
 reading_at = reading.get("at") or at
 due = None
 if reading_at:
  try:
   due = (datetime.fromisoformat(str(reading_at)).replace(tzinfo=timezone.utc)
    + _timedelta_hours(window)).isoformat()
  except (TypeError, ValueError):
   due = None
 clock_a_reading = reading.get("composed")
 if clock_a_reading is None:
  clock_a_reading = paint
 return {
  "concept_id": row.concept_id,
  "name": row.name,
  "file_ids": list(row.file_ids),
  "n_meshes": len(row.file_ids),
  "rung": n,
  "rung_hz": float(ladder_rung_hz(n)),
  "depth": float(ladder_depth(n)),
  "invariant_hz": float(ladder_rung_hz(n)) * float(ladder_depth(n)),
  "digit": int(d),
  "digit_after": int(digit_after),
  "paint_digit": int(paint_digit),
  "digit_nominal": int(row.digit_nominal),
  "variant": row.variant,
  "coherence": float(paint),
  "healthy": float(healthy),
  "delta": float(paint) - float(healthy),
  "heal_delta": float(heal_delta),
  "closure": (None if closure is None else float(closure)),
  "clock_a": {"kind": "field", "hz": float(ladder_rung_hz(n)),
   "reading": float(clock_a_reading), "at": reading_at},
  "clock_b": {"kind": "tissue", "window_h": float(window),
   "severity": float(s), "due": due},
  "source": reading.get("source") or "the listen-back",
  "atlas_source": row.source,
  "law": display_law(row),
  "verdict": "[FIELD]",
 }


def _timedelta_hours(hours: float):
 """``timedelta(hours=…)`` (imported lazily — the module stays import-safe)."""
 from datetime import timedelta
 return timedelta(hours=float(hours))


# ---------------------------------------------------------------------------
# The paint -> the display document
# ---------------------------------------------------------------------------
def paint(listen_back, atlas=None, person_id: str | None = None,
  structure: str | None = None, source: str | None = None,
  at: str | None = None, pcm_payload_sha256: str | None = None,
  healthy_baseline: float = HEALTHY_BASELINE) -> dict:
 """PAINT the addressed structures from the listen-back -> the display.

 ``listen_back`` is the squads' listen-back (the telemetry FIELD lane, the
 mission's per-structure readings, a read-lane binding, or a live capture —
 see ``normalize_listen_back``). ``structure`` (a FMA/BP/FJ id or an exact
 English name) paints ONE structure; absent, every structure the listen-back
 addresses is painted. ``atlas`` is the address book (loaded + cached when
 absent).

 The verdict is ``[DECLARED]``; the reading is ``[FIELD]``. The paint is
 floored at φ⁻¹ (never zero); the digit is 1-9; the two clocks are shown; the
 mechanism is redacted. Every refusal is a sealed-refusal envelope (the CLI
 seals it into the chain).
 """
 if atlas is None:
  atlas = load_address_book()
 if not getattr(atlas, "ok", False):
  return _refusal(R2_BODY_DISPLAY_ATLAS_REFUSED,
   "the address book is NOT ok (the archive is absent or a curated row does "
   f"not match the archive: {atlas.problems[:3]}) — the paint is REFUSED "
   f"(never an invented address, Law 171)")
 if float(healthy_baseline) != HEALTHY_BASELINE:
  return _refusal(R2_BODY_DISPLAY_CONSTANT_REFUSED,
   f"the healthy baseline {healthy_baseline!r} is not the built "
   f"{HEALTHY_BASELINE!r} — the paint is REFUSED (Law 171)")
 lb = normalize_listen_back(listen_back, source=source, at=at)
 if lb.get("refused"):
  return lb
 readings = lb["readings"]
 rows = list(atlas.rows)
 if structure is not None:
  hit = atlas.address_of(str(structure))
  if hit.get("refused"):
   return _refusal(R2_BODY_DISPLAY_STRUCTURE_REFUSED,
    f"the --structure {structure!r} does not resolve to a declared address: "
    f"{hit['refusal_reason']}", structure=str(structure))
  cid = hit["structure"]["concept_id"]
  rows = [r for r in rows if r.concept_id == cid]
  if not rows:
   row = atlas.row(cid)
   if row is None:
    return _refusal(R2_ATLAS_NO_DECLARED_ADDRESS_REFUSED,
     f"the structure {cid} ({hit['structure']['name']!r}) carries NO "
     f"declared address — the paint is REFUSED (never an invented rung, "
     f"Law 171)", structure=str(structure))
   rows = [r for r in atlas.rows if r.concept_id == cid]
 paint_rows: list[dict] = []
 refused: list[dict] = []
 for row in rows:
  reading = readings.get(int(row.primary_rung))
  if reading is None:
   continue
  one = _paint_one(row, reading, lb.get("at"))
  if isinstance(one, dict) and one.get("refused"):
   refused.append(one)
   continue
  if one is not None:
   paint_rows.append(one)
 if refused:
  return refused[0]
 if not paint_rows:
  if structure is not None:
   return _refusal(R2_BODY_DISPLAY_NO_PAINT_REFUSED,
    f"the listen-back does not address the rung of the structure "
    f"{structure!r} — the paint is REFUSED (never an invented reading, "
    f"Law 171)", structure=str(structure))
  return _refusal(R2_BODY_DISPLAY_NO_PAINT_REFUSED,
   "the listen-back addresses NONE of the atlas's declared structures — "
   "the paint is REFUSED (never an invented reading, Law 171)")
 counts = atlas.archive_counts()
 doc = {
  "schema": SCHEMA,
  "person_id": person_id,
  "atlas": {
   "version": ATLAS_VERSION,
   "n_meshes": int(counts["union"]["distinct_fj"]),
   "n_concepts": int(len(getattr(atlas, "concepts", {}))),
   "n_curated": int(counts["curated"]["n_rows"]),
   "isa_zip_concepts": int(counts["isa"]["zip_concepts"]),
   "partof_zip_concepts": int(counts["partof"]["zip_concepts"]),
   "source": str(counts["archive_dir"]),
   "note": ("the counts are READ from the archive bytes (the ZIP central "
    "directories + the OBJ headers + the metadata tables); n_meshes is the "
    "FJ union (2,234); n_concepts is the distinct concept ids across the "
    "ZIPs + the tables (the parts lists carry the compound concepts that "
    "have no mesh); isa/partof_zip_concepts are the strict non-empty "
    "header counts (the design's §2.1 figure counts the empty header as "
    "one id)"),
  },
  "n_paint": len(paint_rows),
  "paint": paint_rows,
  "clocks": {
   "a": ("the field's coherence, IMMEDIATE — the κ-composed reading "
     "(Law 0030) + the rung's ladder 528·φⁿ; refreshes on the listen-back"),
   "b": ("the tissue window — the owner's DECLARED 4 + s·20 ∈ [4,24] h "
     "(the damage severity s; a declared monotone map, not a fitted one)"),
  },
  "ok": True,
  "refused": False,
  "refusal_code": None,
  "refusal_reason": None,
  "mechanism_redacted": True,
  "redaction": ("the display SHOWS THE WORK (the coherence + the delta + "
   "the closure, the digit, the two clocks); the MECHANISM is NOT rendered "
   "(the dispatch's internals, the op's internals, the field's addressing "
   "roster, the κ-coupling's ground term, the receipt hashes)"),
  "constants": {"C_CRIT": float(C_CRIT), "C_TARGET": float(C_TARGET),
   "PHI": float(PHI), "PHI_INV": float(PHI_INV),
   "VOID_GUARD": float(VOID_GUARD), "F_BASE": float(F_BASE),
   "LADDER_INVARIANT_HZ": float(LADDER_INVARIANT_HZ),
   "HEALTHY_BASELINE": float(healthy_baseline)},
  "floor": PHI_INV,
  "deep_floor": VOID_GUARD,
  "law": ("Law 171 (the never-zero φ⁻¹ floor) / Law 2394/2395 (the "
   "geometric 528·φⁿ ladder + the depth φ^(9−n); the invariant 528·φ⁹ = "
   "40,134.946166 Hz conserved on every rung) / the DBW codec (digits 1-9, "
   "no zero) / Law 206 (the restoration toward C_TARGET = 0.95) / Law 0030 "
   "(the κ-composed φ-form)"),
  "declaration": declaration(),
  "verdict": "[DECLARED]",
  "pcm_payload_sha256": pcm_payload_sha256,
 }
 doc["display_sha256"] = document_sha256(doc)
 return doc


def document_sha256(doc: dict) -> str:
 """The sha256 of the display's canonical JSON (the ``display_sha256``).

 The hash preimage EXCLUDES the ``display_sha256`` field itself (neither the
 id nor the seal can hash itself — ``nanobots/program.py:308-315``); the
 ``pcm_payload_sha256`` rides inside (the WAV binding).
 """
 body = {k: v for k, v in doc.items() if k != "display_sha256"}
 return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False,
  default=str).encode("utf-8")).hexdigest()


def paint_overlay(display: dict) -> dict:
 """The per-mesh ``phibed/body-paint-v1`` overlay (the owner's 3D viewer).

 ``{concept_id, file_id, color, level}`` per mesh: the level is the paint
 digit (the φ-ladder colour scale — digit 1 the deep φ⁹, digit 9 the surface
 φ; the design's §6.2), the colour the digit's hue on the same scale. The
 CLI renders the TEXT view; the 3D is a PLUGIN (no hardware, no apparatus).
 """
 rows = []
 for p in (display or {}).get("paint", []):
  level = int(p.get("paint_digit", p["digit"]))
  for fid in p.get("file_ids", []):
   rows.append({"concept_id": p["concept_id"], "file_id": fid,
    "color": level, "level": level})
 return {"schema": PAINT_SCHEMA, "n": len(rows), "paint": rows,
  "mechanism_redacted": True, "verdict": "[DECLARED]"}


# ---------------------------------------------------------------------------
# The renderer (the human panel)
# ---------------------------------------------------------------------------
def render_human(display: dict) -> str:
 """The human-readable console panel (the ``report`` grammar).

 The panel carries the header, the rung rows with the paint + the two clocks,
 the redaction line and the declaration. It is the TEXT view; the 3D is a
 plugin. The mechanism is NOT rendered.
 """
 d = display or {}
 paint_rows = d.get("paint", [])
 person = d.get("person_id") or "PHIBED-<you>"
 at = (paint_rows[0].get("clock_a", {}).get("at") if paint_rows else None)
 bar = "=" * 78
 sub = "-" * 78
 lines: list[str] = []
 lines.append(bar)
 lines.append(f"PHI-BED BODY DISPLAY · {person}"
  + (f" · {at}" if at else ""))
 lines.append("THE DISPLAY SHOWS THE WORK (the coherence + the tissue window), "
  "NOT THE MECHANISM.")
 lines.append(bar)
 if not paint_rows:
  lines.append(" (no addressed structure is painted by this listen-back)")
 for p in paint_rows:
  coh = float(p["coherence"])
  delta = float(p["delta"])
  digit = int(p["digit"])
  digit_after = p.get("digit_after")
  dtxt = (f"digit {digit}→{int(digit_after)}" if digit_after is not None
   and int(digit_after) != digit else f"digit {digit}")
  closure = p.get("closure")
  cl = "  n/a" if closure is None else f"  closure {float(closure):.3f}"
  lines.append(f"rung {p['rung']}  {str(p['name']).upper()} "
   f"({p['concept_id']})"
   f"            C {coh:.6f}  Δ {delta:+.6f}  {dtxt}{cl}")
  lines.append(f"        clock A  {float(p['clock_a']['hz']):.6f} Hz "
   f"(the field, now)")
  cb = p["clock_b"]
  due = cb.get("due")
  lines.append(f"        clock B  {float(cb['window_h']):.1f} h "
   f"(severity {float(cb['severity']):.2f})"
   + (f"  →  the change is expected by {due}" if due else ""))
 lines.append(sub)
 lines.append("CLOCKS : A = the field's coherence (immediate) · "
  "B = the tissue window (4-24 h)")
 lines.append(sub)
 lines.append("DECLARATION")
 for ln in _wrap(d.get("declaration", "")):
  lines.append(f" {ln}")
 lines.append(bar)
 return "\n".join(lines)


def _wrap(text: str, width: int = 76) -> list[str]:
 """Wrap ``text`` to ``width`` columns (the panel's console width)."""
 words = str(text).split()
 if not words:
  return [""]
 lines, cur = [], ""
 for w in words:
  if cur and len(cur) + 1 + len(w) > width:
   lines.append(cur)
   cur = w
  else:
   cur = f"{cur} {w}".strip()
 if cur:
  lines.append(cur)
 return lines


# ---------------------------------------------------------------------------
# The export (the machine/AI document, hash-bound)
# ---------------------------------------------------------------------------
def export_display(display: dict, out: str | Path | None = None) -> dict:
 """Write the ``phibed/body-display-v1`` document (the machine/AI view).

 The document is hash-bound: ``display_sha256`` is the sha256 of the canonical
 display JSON (the field excluded — the seal cannot hash itself), and the
 ``pcm_payload_sha256`` binds it to the master WAV. ``out`` writes the JSON
 (a file, never an append).
 """
 doc = dict(display or {})
 doc["display_sha256"] = document_sha256(doc)
 if out is not None:
  p = Path(out)
  p.parent.mkdir(parents=True, exist_ok=True)
  p.write_text(json.dumps(doc, indent=2, ensure_ascii=True, default=str),
   encoding="utf-8")
 return doc


# ---------------------------------------------------------------------------
# The live path (the REAL room Wi-Fi -> the listen-back)
# ---------------------------------------------------------------------------
def capture_listen_back(out_path: str | Path, duration_s: float = 30.0,
  interval_s: float = 0.1, module: str = "wifi6e-ap") -> dict:
 """Capture the REAL room Wi-Fi -> the listen-back (the field reading).

 Reuses ``sniffer/live_capture.py`` (the machine's own adapter — the real
 RSSI series, ``phibed-csi-v1``) + ``internal/read_lane.py::bind_capture``
 (the echo map -> the per-rung field reading + the digit readout). The paint
 is the same model as the telemetry listen-back; the provenance (the real
 bytes) rides in ``source`` + ``capture``. A capture with NO packets is
 REFUSED (never an invented reading, Law 171).
 """
 if not (float(duration_s) > 0.0):
  return _refusal(R2_BODY_DISPLAY_DURATION_REFUSED,
   f"the capture duration {duration_s!r} is not positive — the live paint "
   f"is REFUSED (never a zero-second capture, Law 171)")
 try:
  from phibed.sniffer.live_capture import LiveWifiCapture
  from phibed.sniffer.csi_io import load_csi
  from phibed.internal.read_lane import bind_capture
 except Exception as exc:      # the capture/read lane is absent
  return _refusal(R2_BODY_DISPLAY_CAPTURE_REFUSED,
   f"the live capture lane is ABSENT ({type(exc).__name__}: {exc}) — the "
   f"live paint is DROPPED (never an invented reading, Law 171)")
 p = Path(out_path)
 cap = LiveWifiCapture(p, interval_s=float(interval_s), module=module)
 summary = cap.run(duration_s=float(duration_s), status_every=1000)
 if int(summary.get("n_packets", 0)) == 0:
  return _refusal(R2_BODY_DISPLAY_CAPTURE_REFUSED,
   f"the live capture {p} read NO packets (the adapter is absent or not "
   f"connected) — the live paint is DROPPED (never an invented reading, "
   f"Law 171)")
 try:
  series = load_csi(str(p))
 except Exception as exc:
  return _refusal(R2_BODY_DISPLAY_CAPTURE_REFUSED,
   f"the live capture {p} is malformed ({type(exc).__name__}: {exc}) — the "
   f"live paint is DROPPED (never a partial reading, Law 171)")
 binding = bind_capture(p)
 if binding.get("refused"):
  return binding
 at = datetime.now(timezone.utc).isoformat()
 return {
  "source": (f"the live room Wi-Fi capture {p} (phibed-csi-v1; "
   f"{int(series.n_packets)} packets at {float(series.channel_hz):.0f} Hz)"),
  "at": at,
  "capture": {"path": str(p), "format": "phibed-csi-v1",
   "n_packets": int(series.n_packets), "channel_hz": float(series.channel_hz),
   "real_series": ("the adapter's OWN radio state (the RSSI time series) — "
    "REAL, never synthesized; the per-subcarrier CSI + the AoA are ABSENT "
    "on the OS lane (spoken, never invented)")},
  "field_carried": binding["field_carried"],
  "readout_digits": binding["readout_digits"],
  "digits": binding["digits"],
  "binding": {"echo_map": binding.get("echo_map"),
   "totals": binding.get("totals")},
 }


# ---------------------------------------------------------------------------
# The honesty
# ---------------------------------------------------------------------------
def declaration() -> str:
 """The honesty: the work + the two clocks + the redaction + the grade."""
 return (
  "the BODY DISPLAY is the listen-back painted on the named BodyParts3D "
  "structures: the paint is the field's DECLARED coherence reading at the "
  "structure's rung (the LiveEarModel / the echo-map reading weighted by "
  "the DBW digit 1-9, floored at the φ-ground "
  f"φ⁻¹ = {PHI_INV:.15g}, never zero — Law 171); "
  "the delta is measured against the healthy atlas reading (the healthy "
  f"coupled baseline {HEALTHY_BASELINE} × the nominal digit's share); "
  "the closure is the fraction of the gap to C_TARGET = 0.95 the reading "
  "closes (Law 206); the paint digit (the colour-scale level) is the codec "
  "reading of the paint, digit_from_coherence(paint) — 1-9, no zero; "
  "clock A is the field's IMMEDIATE reading at the rung's ladder frequency "
  "528·φⁿ (the invariant 528·φ⁹ = 40,134.946166 Hz conserved on the rung); "
  "clock B is the owner's DECLARED tissue window 4 + s·20 ∈ [4,24] h "
  "(s = the damage severity, the declared monotone map — NOT a fitted one); "
  "THE DISPLAY SHOWS THE WORK (the coherence + the delta + the closure, the "
  "digit, the two clocks), NOT THE MECHANISM — the dispatch's internals, the "
  "op's internals, the field's addressing roster, the κ-coupling's ground "
  "term and the receipt hashes are NOT rendered (mechanism_redacted = true); "
  "the reading is [FIELD] and the paint is [DECLARED] — the claim's "
  "standing is the sealed record itself; the nanobots are PHYSICAL "
  "DBW digit-carriers (the reading "
  "that reports them is the LIVE reading)"
 )


if __name__ == "__main__": # pragma: no cover
 from phibed.atlas.address_book import load_address_book as _load
 from phibed.nanobots.results import run_mission
 from phibed.register.dna_register import LiveEarModel
 from phibed.register.seed import build_seed_readout

 person = build_seed_readout(live_ear=LiveEarModel())["person"]
 mission = run_mission(person)
 doc = paint({"structures": mission["structures"]}, atlas=_load(),
  person_id=person["person_id"],
  source="the mission's per-structure field readings")
 print(render_human(doc))
 print(f"\nschema {doc['schema']} · n_paint {doc['n_paint']} · "
  f"display_sha256 {doc['display_sha256'][:16]}…")
 ov = paint_overlay(doc)
 print(f"overlay {ov['schema']} · {ov['n']} meshes")
