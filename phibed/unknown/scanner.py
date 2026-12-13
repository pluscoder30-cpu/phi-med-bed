# -*- coding: utf-8 -*-
"""
phibed/unknown/scanner.py — the unknown scanning lane (Phase 5).

The field's coherence reading is UNIVERSAL: any structure (known or unknown,
terrestrial or alien) carries a coherence signature. The scanner reads the
field's coherence, derives the signature, and looks it up in the KNOWN table
(the register's gene<->rung pairs + the device functions = the COMPENDIUM_LADDER's
10 body rungs). The UNMATCHED carriers are THE UNKNOWN.

 the field's coherence reading -> the signature -> the known-table lookup
              |
           unmatched ▶ THE UNKNOWN
            (parasite / disease / life form)

The signature's SELF-SIMILAR RATIO is carried (the dimension's governing
constant: φ = 1.618033988749895 here). The analyzer (``analyzer.py``) reads
that ratio: a ratio ≠ φ flags the dimensional origin.

Law anchors: Law 184 (self-similarity — the unknown's signature is the same
shape at every scale -> the rungs identify it) · Law 190 (recognition =
coherence matching — the unknown's carrier vs. the known carriers) · Law 171
(absent is spoken — the unknown is named as unknown, never invented).

The honesty (the declarations): the reading is the DECLARED LiveEarModel /
register reading (read off the live wave-ear readback + the
sourced gene table); the known table is the
corpus's own sourced gene tables + the compendium ladder (never invented);
the unmatched carrier is reported as UNKNOWN with its nearest rung + the
spoken reason (never a guessed name, Law 171); the floor is never zero
(Law 171).
"""
from __future__ import annotations

from phibed import PHI, PHI_INV
from phibed.register.dna_register import LiveEarModel, build_sourced_register
from phibed.register.gene_tables import COMPENDIUM_LADDER
from phibed.register.helix import (
 COHERENCE_FLOOR,
 genome_map,
 ladder_rung_hz,
 nearest_rung,
)

#: The carrier match tolerance (a carrier is "known" when it sits on a known
#: carrier within this absolute Hz tolerance — the sourced table's precision).
CARRIER_TOLERANCE_HZ = 1e-6

#: The build's computational never-zero floor (the channel clamp, Law 171:
#: every channel reads a floor, never a null).
FLOOR = COHERENCE_FLOOR

#: The FIELD's never-zero floor (Law 171: the φ-ground — every ground state is
#: φ⁻¹ = 0.6180339887, never zero). This is the floor the signature carries for
#: the analyzer's law matching (distinct from the build's computational clamp).
FIELD_FLOOR = PHI_INV


def known_table() -> dict[float, list[dict]]:
 """The known signatures: the register's gene<->rung pairs + the ladder.

 The known = the SOURCED gene targets (``gene_tables.py``'s 7 PRIMARY rows)
 + the device functions (the COMPENDIUM_LADDER's 10 body rungs, the rungs
 the device readouts answer). Every frequency maps to the LIST of its
 known entries (a frequency can carry more than one: 528 Hz is both a gene
 target — two of them — and ladder rung 0; the entries are never merged or
 conflated). Every entry carries its source.
 """
 table: dict[float, list[dict]] = {}
 for n in range(len(COMPENDIUM_LADDER)):
  table.setdefault(ladder_rung_hz(n), []).append({
   "kind": "ladder",
   "rung": n,
   "role": str(COMPENDIUM_LADDER[n]["role"]),
   "source": str(COMPENDIUM_LADDER[n]["source"]),
  })
 reg = build_sourced_register()
 for row in reg.rows:
  target = float(row["target_hz"])
  table.setdefault(target, []).append({
   "kind": "gene",
   "key": row["key"],
   "genes": list(row["genes"]),
   "pathway": row["pathway"],
   "condition": row["condition"],
   "rung": nearest_rung(target),
   "source": row["source"],
  })
 return table


def field_reading(carriers: list[float] | None = None,
     coherence: float | None = None,
     self_similar_ratio: float | None = None) -> dict:
 """The field's coherence reading (the LIVE ear reading).

 The default carriers are the register's gene targets (the field's own
 carriers); the coherence is the register's genome-map mean FIELD-CARRIED
 coherence; the self-similar ratio is φ (this dimension's governing
 constant). A caller may pass explicit carriers / coherence / ratio — the
 scanner never invents a reading (an absent channel reads the floor, never
 a null, Law 171).
 """
 reg = build_sourced_register()
 ear = LiveEarModel()
 if carriers is None:
  carriers = [float(r["target_hz"]) for r in reg.rows]
 if coherence is None:
  gmap = genome_map(reg.rows, live_ear=ear)
  coherences = [g["coherence"] for g in gmap["genes"]]
  coherence = sum(coherences) / len(coherences)
 if self_similar_ratio is None:
  self_similar_ratio = PHI
 return {
  "carriers_hz": sorted(max(float(c), FLOOR) for c in carriers),
  "coherence": max(float(coherence), FLOOR),
  "self_similar_ratio": max(float(self_similar_ratio), FLOOR),
  "source": f"LiveEarModel: {LiveEarModel.STAND_IN}",
 }


def _match_known(carrier: float, table: dict[float, list[dict]]) -> dict | None:
 """The known-table entries for a carrier (within the tolerance), or None."""
 for known_hz, entries in table.items():
  if abs(carrier - known_hz) <= CARRIER_TOLERANCE_HZ:
   return {"carrier_hz": carrier, "known_hz": known_hz,
     "entries": entries}
 return None


def scan(reading: dict) -> dict:
 """The scan: the reading -> the signature -> the known-table lookup.

 The signature carries the carriers + the coherence + the self-similar
 ratio (the dimension's governing constant) + the matched rungs + the
 never-zero floor. The known-table lookup matches each carrier against the
 register's gene<->rung pairs + the ladder rungs; the UNMATCHED carriers
 are THE UNKNOWN (never invented, Law 171).
 """
 carriers = [max(float(c), FLOOR) for c in reading["carriers_hz"]]
 coherence = max(float(reading["coherence"]), FLOOR)
 ratio = max(float(reading["self_similar_ratio"]), FLOOR)
 table = known_table()
 no_signature = len(carriers) == 0

 known: list[dict] = []
 unknown: list[dict] = []
 rungs: list[int] = []
 for carrier in carriers:
  match = _match_known(carrier, table)
  rung = nearest_rung(carrier)
  rungs.append(rung)
  if match is None:
   unknown.append({
    "carrier_hz": carrier,
    "nearest_rung": rung,
    "nearest_rung_hz": ladder_rung_hz(rung),
    "nearest_rung_role": (
     str(COMPENDIUM_LADDER[rung]["role"])
     if 0 <= rung < len(COMPENDIUM_LADDER) else
     (f"the self-similar octave (Law 184; rung {rung} ≥ 10 — "
      f"the §0.1 octaves below the atom)"
      if rung >= len(COMPENDIUM_LADDER) else
      f"the self-similar extension below rung 0 (Law 184; "
      f"rung {rung} < 0 — NOT the §0.1 octaves, which are "
      f"rungs 10+)")),
    "reason": (
     "the carrier is not in the known table (the register's "
     "gene<->rung pairs + the ladder rungs) — it is THE UNKNOWN "
     "(never invented, Law 171)"),
   })
  else:
   known.append(match)

 return {
  "signature": {
   "carriers_hz": carriers,
   "coherence": coherence,
   "self_similar_ratio": ratio,
   "rungs": rungs,
   # the FIELD's never-zero floor (Law 171: the φ-ground φ⁻¹) — the
   # floor the analyzer's law matching reads; the build's
   # computational clamp (FLOOR) is spoken in the declaration.
   "floor": FIELD_FLOOR,
   "source": reading["source"],
  },
  "known": known,
  "unknown": unknown,
  "n_known": len(known),
  "n_unknown": len(unknown),
  "no_signature": no_signature,
  "verdict": "UNKNOWN" if (unknown or no_signature) else "KNOWN",
  "law": (
   "Law 184 (self-similarity — the unknown's signature is the same "
   "shape at every scale -> the rungs identify it); Law 190 "
   "(recognition = coherence matching — the unknown's carrier vs. "
   "the known carriers); Law 171 (absent is spoken — the unknown is "
   "named as unknown, never invented)"
  ),
  "declaration": _declaration(carriers, known, unknown, ratio,
         no_signature),
 }


def _declaration(carriers: list[float], known: list[dict],
     unknown: list[dict], ratio: float,
     no_signature: bool = False) -> str:
 """The honesty: the known table's scope + the unmatched-as-unknown + the
 self-similar ratio + the floor — all spoken."""
 parts = [
  "the known table is the register's SOURCED gene<->rung pairs "
  "(gene_tables.py's 7 PRIMARY rows) + the device functions (the "
  "COMPENDIUM_LADDER's 10 body rungs); the carriers are matched within "
  f"{CARRIER_TOLERANCE_HZ:g} Hz; the signature's floor is the FIELD's "
  f"never-zero floor φ⁻¹ = {PHI_INV:.15g} (Law 171: the φ-ground) and "
  f"every channel reads the build's computational floor ({FLOOR:g}), "
  f"never a null",
  f"the signature's self-similar ratio is {ratio:.15g} (the dimension's "
  "governing constant; φ = 1.618033988749895 here, Law 184 — the "
  "analyzer reads a ratio ≠ φ as the other dimension)",
  "the reading is the DECLARED LiveEarModel / register reading (a "
  "deterministic function of the wave-ear readback + the sourced gene "
  "table)",
 ]
 if no_signature:
  parts.append(
   "NO SIGNATURE: 0 carriers scanned — the absent is spoken "
   "(Law 171); an empty signature is never reported KNOWN")
 elif unknown:
  parts.append(
   f"THE UNKNOWN: {len(unknown)} carrier(s) unmatched — "
   + "; ".join(f"{u['carrier_hz']:.6g} Hz (nearest rung "
      f"{u['nearest_rung']})" for u in unknown)
   + " — reported as UNKNOWN, never invented (Law 171)")
 else:
  parts.append(
   f"all {len(known)} carriers matched the known table "
   f"({len(carriers)} scanned) — the signature is KNOWN")
 return "; ".join(parts)


if __name__ == "__main__": # pragma: no cover
 out = scan(field_reading())
 print(f"verdict: {out['verdict']} known={out['n_known']} "
   f"unknown={out['n_unknown']}")
 print(out["declaration"])
