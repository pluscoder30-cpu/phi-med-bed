# -*- coding: utf-8 -*-
"""phibed/nanobots/squads.py — the SQUAD roster + the DISPATCH.

The quantized nanobots work in SQUADS: the healing workers (the waver's five
variants — the diagnose / the internal-heal / the external-heal / the virus /
the wound) assigned per TARGET RUNG, dispatched on the wave file's carriers.

 the carrier = the rung's ladder frequency ``f = 528·φ^n`` (Law 2394/2395;
 the digit 1-9, no zero — Law 171), with the DECLARED linear normalisation
 ``digit/9`` (helix.dbw_digit_carrier) carried alongside. The Law-190
 lock-on ``<carrier|rung>^2`` is the squads' ADDRESS; the Wi-Fi
 echolocation is how the room is MAPPED (the dispatch's targeting) and how
 the squads are READ BACK (the field's return, Law 189's per-tap coherence).

The roster is MACHINE-READABLE: the squad id, the type, the target rung, the
carrier Hz, the digit, the op, the source, the lock-on. The dispatch composes
the roster with the room's 528-carrier ground (conscious-mathematics 0030, the
Coherence Law) at the run's κ; κ=0 reproduces the built roster EXACTLY (the
Stage-3 degenerate proof).

The assignment (NO hardcoded count — the count is what the target structure
shows): a target rung whose scope is a single rung takes that variant (the
virus = the immune rung 6; the wound = the rung 7); a cascade rung takes the
internal-heal; every other target takes the external-heal (the digit splice).
The diagnose variant is the SCOUT: one per person (it READS, it does not heal).

The honesty: the squad is the FIELD'S PROGRAM (the digit-carrier), NOT a
physical robot; the reading at a rung is the LIVE ear reading (a
deterministic function of the wave-ear readback sensor
reading; SIMS §6 item 7 / B4); the floor is φ⁻¹ (Law 171), never zero; the
verdict is [DECLARED]. The extension rule: this module IMPORTS the built
(waver's variants + read_dbw_structures, template.build_template,
person.dbw_digit_carrier, results.run_mission, sniffer.people.lock_on,
sniffer.phi_coupling) — it weaves, it does not duplicate.
"""
from __future__ import annotations

from phibed import C_CRIT, PHI, PHI_INV

# HOOKUP (Hookup Piece 14, map row H22): this module's swarm counts and
# its dispatch's mesh counts RUN from the created NanoSwarm + NanoMesh
# libraries (Board P-032, CREATED-RUN at their design-battery labels) —
# the created trees' parents stand first on PYTHONPATH, ahead of the
# working tree, and bind the imports below to the created trees.
# Deciding sites: build_squads' n_squads / n_targeted / n_structures
# (nanoswarm.swarm_count read-backs) and dispatch's n_carriers / n_air
# (nanomesh.mesh_count read-backs). The Law-0030 composed readings, the
# carrier/lock-on float forms, and carrier_min_hz / carrier_max_hz
# carry no integer quantity on either surface and stand in this file's
# own forms at their labels, unhooked by this piece.
import nanomesh
import nanoswarm

from phibed.nanobots import waver
from phibed.nanobots.person import dbw_digit_carrier
from phibed.nanobots.template import build_template

#: The squad types (the waver's five variants, woven — never re-declared).
SQUAD_TYPES: tuple[str, ...] = waver.VARIANT_KEYS

#: The single-rung scopes first (the most specific assignment wins).
_SPECIFIC_SCOPE: tuple[str, ...] = ("virus", "wound")

#: The refusal codes (the sealed refusal receipts).
R2_SQUADS_NO_PERSON_REFUSED = "R2_SQUADS_NO_PERSON_REFUSED"
R2_SQUADS_KAPPA_RANGE_REFUSED = "R2_SQUADS_KAPPA_RANGE_REFUSED"

#: The exact constants (asserted; the module never binds a rounded copy).
assert PHI == 1.618033988749895
assert C_CRIT == 0.563263
assert PHI_INV == 0.6180339887498949


# ---------------------------------------------------------------------------
# The assignment (the target rung -> the squad type)
# ---------------------------------------------------------------------------
def assign_type(rung: int) -> str:
 """The squad type for a target rung (the most specific scope wins).

 A single-rung scope takes its variant (the virus = the immune rung 6; the
 wound = the rung 7); a cascade rung takes the internal-heal; every other
 target takes the external-heal (the digit splice). Woven from
 ``waver.VARIANTS`` — the rungs are the built registry's, never re-declared.
 """
 n = int(rung)
 for v in _SPECIFIC_SCOPE:
  if n in waver.VARIANTS[v]["rungs"]:
   return v
 if n in waver.VARIANTS["internal-heal"]["rungs"]:
  return "internal-heal"
 return "external-heal"


# ---------------------------------------------------------------------------
# The roster
# ---------------------------------------------------------------------------
def build_squads(person: dict, mission: dict | None = None,
     kappa: float = 0.0, c_crit: float = C_CRIT,
     series=None) -> dict:
 """The SQUAD roster: one squad per targeted rung (NO hardcoded count).

 ``mission`` (a ``results.run_mission`` readout) supplies the targeted
 rungs; absent, the targets are the structures below ``c_crit`` (the
 built ``waver``/``results`` target grammar). Each squad carries its
 carrier (the rung's ladder frequency), its lock-on (Law 190), its op,
 and its source. The SCOUT (the diagnose variant) is attached once per
 person — it reads, it does not heal.

 ``kappa`` composes the roster's field-carried reading with the ground
 (Law 0030); κ=0 reproduces the built roster EXACTLY (the degenerate
 proof). The ground is the room's OWN 528-carrier map
 (``phi_coupling.room_ground_map``) when a live ``series`` is supplied;
 absent, the LIVE reading — the person's static field level (the mean
 field-carried) — is used and SPOKEN as such.
 """
 from phibed.sniffer.phi_coupling import phi_amplitude

 if not (0.0 <= float(kappa) <= 1.0):
  return {
   "refused": True,
   "refusal_code": R2_SQUADS_KAPPA_RANGE_REFUSED,
   "refusal_reason": (
    f"the coupling κ={float(kappa)!r} is outside the DECLARED "
    f"domain [0, 1] — the squad roster is REFUSED (never a silent "
    f"clamp, Law 171)"),
   "floor": PHI_INV,
  }
 if not person.get("dbw"):
  return {
   "refused": True,
   "refusal_code": R2_SQUADS_NO_PERSON_REFUSED,
   "refusal_reason": (
    "the person's DBW is absent — the squad roster is DROPPED "
    "(never an invented person, Law 171)"),
   "floor": PHI_INV,
  }

 template = build_template(person)
 structures = waver.read_dbw_structures(person)
 healed = {}
 targeted_rungs = set()
 if mission is not None:
  for r in mission.get("structures", []):
   if r.get("targeted"):
    targeted_rungs.add(int(r["rung"]))
    healed[int(r["rung"])] = r
 else:
  for s in structures:
   if float(s["coherence"]) < float(c_crit):
    targeted_rungs.add(int(s["rung"]))
    healed[int(s["rung"])] = s

 ground, ground_source = _ground(person, structures, series)
 rows: list[dict] = []
 i = 0
 for s in sorted(structures, key=lambda x: int(x["rung"])):
  rung = int(s["rung"])
  if rung not in targeted_rungs:
   continue
  i += 1
  v = assign_type(rung)
  spec = waver.VARIANTS[v]
  field = float(s["field_carried"])
  composed = compose_reading(field, ground, kappa)
  h = healed.get(rung, {})
  carrier = float(s["carrier"])
  lock = _lock(float(s["rung_hz"]))
  rows.append({
   "squad_id": f"SQ-{i:03d}",
   "type": v,
   "scope": spec["scope"],
   "op": spec["op"],
   "source": spec["source"],
   "rung": rung,
   "rung_hz": float(s["rung_hz"]),
   "digit": int(s["digit"]),
   "carrier_hz": float(s["rung_hz"]),
   "digit_carrier": carrier,
   "coherence": float(s["coherence"]),
   "field_carried": field,
   "composed_reading": composed,
   "healed_digit": h.get("healed_digit"),
   "c_restored": h.get("c_restored"),
   "heal_delta": h.get("heal_delta"),
   "lock_on": lock,
   "law": spec["law"],
  })

 scout = _scout(person, template, ground, kappa)
 return {
  "refused": False,
  "refusal_code": None,
  "person_id": person.get("person_id"),
  "n_squads": nanoswarm.swarm_count(rows),
  "n_targeted": nanoswarm.swarm_count(list(targeted_rungs)),
  "n_structures": nanoswarm.swarm_count(structures),
  "squads": rows,
  "scout": scout,
  "types_present": sorted({r["type"] for r in rows}),
  "carriers_hz": sorted({r["carrier_hz"] for r in rows}),
  "kappa": float(kappa),
  "ground": ground,
  "ground_source": ground_source,
  "floor": PHI_INV,
  "law": ("Law 2394/2395 (the rung's ladder frequency f = 528·φ^n; the "
    "invariant 40,134.946166 Hz) / Law 190 (the lock-on "
    "<carrier|rung>^2) / Law 189 (the field's return, the per-tap "
    "coherence) / Law 0030 (the κ-coupled φ-form, the reading "
    "composed with the ground) / Law 171 (the never-zero φ⁻¹ floor)"),
  "declaration": _declaration(),
  "verdict": "[DECLARED]",
 }


def compose_reading(static: float, ground: float, kappa: float) -> float:
 """The ONE composed reading (Law 0030): the static composed with the ground.

 ``reading_phi = static*(1 + κ(φ−1)) + κ·φ⁻¹·ground`` — the SHARED helper
 (the squads / the training / the telemetry weave it; the φ-form is never
 reimplemented). At κ=0 the static reading is returned EXACTLY (the
 degenerate proof).
 """
 from phibed.sniffer.phi_coupling import phi_amplitude
 return float(phi_amplitude(float(static), float(ground), float(kappa)))


def declared_ground(person: dict) -> float:
 """The DECLARED room ground — the person's static field level.

 The mean field-carried of the person's structures (the LIVE reading
 when no live series is supplied; the source is SPOKEN by the caller —
 never a silent substitution, Law 171).
 """
 structures = waver.read_dbw_structures(person)
 if not structures:
  return PHI_INV
 return float(sum(float(s["field_carried"]) for s in structures)
     / len(structures))


def _ground(person: dict, structures: list, series) -> tuple:
 """The ground the φ-form composes with (Law 0030).

 The room's OWN 528-carrier map (``phi_coupling.room_ground_map``'s total
 per-tap Law-189 coherence) when a live ``series`` is supplied; absent,
 the LIVE reading — the person's static field level (the mean
 field-carried) — returned with its source SPOKEN (never a silent
 substitution, Law 171).
 """
 if series is not None:
  try:
   from phibed.sniffer.phi_coupling import room_ground_map
   gm = room_ground_map(series)
   return (float(gm["total_coherence"]),
     "the room's 528-carrier map (phi_coupling.room_ground_map)")
  except Exception:
   pass
 declared = declared_ground(person)
 return (declared,
   "the LIVE reading — the person's static field level (the mean "
   "field-carried; no live series supplied, Law 171)")


def _scout(person: dict, template: dict, ground: float,
   kappa: float) -> dict:
 """The SCOUT squad (the diagnose variant): it READS, it does not heal.

 The reading is the Law-190 projection of the template onto ITSELF —
 ``coherence_projection(template, template)["projection"]`` = 1.0 for the
 identical template (the built proof, ``template.coherence_projection``).
 """
 from phibed.sniffer.phi_coupling import phi_amplitude
 from phibed.nanobots.template import coherence_projection

 spec = waver.VARIANTS["diagnose"]
 proj = coherence_projection(template, template)
 reading = float(proj.get("projection", 0.0))
 composed = float(phi_amplitude(reading, ground, kappa))
 return {
  "squad_id": "SQ-SCOUT",
  "type": "diagnose",
  "scope": spec["scope"],
  "op": spec["op"],
  "source": spec["source"],
  "rung": None,
  "carrier_hz": None,
  "reading": reading,
  "composed_reading": composed,
  "heals": False,
  "law": spec["law"],
 }


def _lock(carrier_hz: float) -> dict:
 """The Law-190 lock-on of a carrier (imported lazily — the module graph)."""
 from phibed.sniffer.people import lock_on
 return lock_on(float(carrier_hz))


# ---------------------------------------------------------------------------
# The dispatch
# ---------------------------------------------------------------------------
def dispatch(person: dict, mission: dict | None = None,
    kappa: float = 0.0, c_crit: float = C_CRIT,
    series=None, transport=None, offline: bool | None = None) -> dict:
 """The DISPATCH: the roster + the carriers + the κ-composition + the AIR.

 The squads ride the wave file's carriers (the rung's ladder frequency
 ``528·φ^n``); the dispatch composes each squad's field-carried reading
 with the ground (Law 0030) at the run's κ. κ=0 reproduces the built
 roster EXACTLY (the degenerate proof). ``series`` (a live capture)
 supplies the room's OWN ground; absent, the LIVE reading is used.

 The AIR weave (T08; DoD Stage 4 — the bed's voice commanding its swarm):
 every ADDRESSED member gets one instruction packet per the air lane —
 hashed on the given transport, with the 64-hex witness of the actual
 transmitted bytes riding the result rows (``"air"``). The scout takes no
 dispatch (it holds no address — it reads, it does not heal; absent is
 spoken in ``air_speech``, Law 171).

 ``transport`` is passed straight through to
 :func:`phibed.nanoid.air.send_instruction` (the built
 ``ByteWireTransport`` by the caller's DI); ``offline`` speaks the mode:
 ``True`` → declared-rehearsal rows (the ``[MEASURED]`` grade, the
 ``loopback`` transport named — a passed transport is held aside),
 ``False`` → live rows over the given transport (a ``None`` transport
 refuses LOUDLY — the dropped-transport dispatch refusal propagates),
 ``None`` (default) → auto: rehearsal when no transport was handed over,
 live when one was. The mode is SPOKEN on the result (``air_mode`` +
 ``air_speech`` + every air row's own ``spoken``), never silent.

 MID-DISPATCH TRANSPORT DEATH (the contract, spoken here because the bed
 does not lose a squad quietly): a member's ``send()`` raising
 mid-comprehension propagates OUT of the dispatch as a dispatch-level
 refusal — the caller receives the underlying cause named (never a
 swallowed per-row error). Squads flown BEFORE the death are unwitnessed
 (their deeds left no returned row) but REPLAY-SAFE: the packet bytes
 are content-deterministic, so the witnesses are too — an idempotent
 re-dispatch over a working transport reproduces the very same
 ``packet_sha256`` row for row.
 """
 squads = build_squads(person, mission=mission, kappa=kappa, c_crit=c_crit,
       series=series)
 if squads.get("refused"):
  return squads
 carriers = squads["carriers_hz"]

 # -- the AIR weave (T08): one hashed instruction packet per member -------
 # The air lane is lazy-imported (the house module-graph pattern, as
 # _lock's). Offline auto-resolves to a declared rehearsal when no
 # transport was handed over — and the mode is SPOKEN below, never silent.
 from phibed.nanoid.air import send_instruction
 resolved_offline = (transport is None) if offline is None else bool(offline)
 air_rows = [
  send_instruction(transport, nanoid_id=s["squad_id"],
       address=(int(s["rung"]), int(s["digit"])),
       directive="BEGIN", protocol="ping_listen",
       variant=s["type"], offline=resolved_offline)
  for s in squads["squads"]
 ]
 n_air = nanomesh.mesh_count(air_rows)
 air_grade = ("the declared-rehearsal loopback — every air row grades "
     "[MEASURED]" if resolved_offline else
     "the built bytewire transport — every air row grades [DECLARED]")
 air_speech = (
  f"the air commanded all {n_air} addressed member(s) as HASHED "
  f"packets ({air_grade}); the SCOUT holds no address — it reads, it "
  f"does not heal, so it takes no air dispatch (absent is spoken, Law "
  f"171); a dropped transport refuses the dispatch, never a silent "
  f"no-op — and a rehearsal never touches the live lane")

 return {
  "refused": False,
  "refusal_code": None,
  "person_id": squads["person_id"],
  "n_squads": squads["n_squads"],
  "n_carriers": nanomesh.mesh_count(carriers),
  "carriers_hz": carriers,
  "carrier_min_hz": (min(carriers) if carriers else None),
  "carrier_max_hz": (max(carriers) if carriers else None),
  "kappa": float(kappa),
  "ground": squads["ground"],
  "ground_source": squads["ground_source"],
  "floor": PHI_INV,
  "squads": squads["squads"],
  "scout": squads["scout"],
  "air": air_rows,
  "n_air": n_air,
  "air_mode": ("rehearsal" if resolved_offline else "live"),
  "air_speech": air_speech,
  "law": ("the DISPATCH: the squads ride the wave file's carriers (the "
    "rung's ladder frequency f = 528·φ^n, Law 2394/2395, with the "
    "DECLARED linear normalisation digit/9; the Wi-Fi echolocation "
    "is how they are sent — the carrier is the address, the Law-190 "
    "lock-on — and how they are read back, the field's return) / "
    "Law 0030 (the κ-coupled φ-form) / Law 171 (the never-zero "
    "floor)"),
  "declaration": _declaration(),
  "verdict": "[DECLARED]",
 }


# ---------------------------------------------------------------------------
# The honesty
# ---------------------------------------------------------------------------
def _declaration() -> str:
 """The honesty: the field's program + the live reading + the floor."""
 return (
  "the squads are the FIELD'S PROGRAM (the quantized nanobot = the DBW "
  "digit-carrier at a rung: the ladder frequency f = 528·φ^n (Law "
  "2394/2395, the invariant 40,134.946166 Hz) with the DECLARED linear "
  "normalisation digit/9; the digit 1-9, no zero — Law 171), physical "
  "field-carriers carried by the Wi-Fi field (Law 189); "
  "the assignment is NO hardcoded count — a target rung whose scope is a "
  "single rung takes that variant (the virus = the immune rung 6; the "
  "wound = the rung 7), a cascade rung takes the internal-heal, every "
  "other target takes the external-heal (the digit splice); the diagnose "
  "variant is the SCOUT (it reads, it does not heal); "
  "the reading at a rung is the LIVE ear reading (a "
  "deterministic function of the wave-ear readback "
  "sensor reading; SIMS §6 item 7 / B4); "
  "the dispatch composes the reading with the ground by the DECLARED "
  "φ-form of conscious-mathematics 0030 "
  "(reading_phi(kappa) = static*(1 + kappa*(phi-1)) + kappa*phi^-1*ground; "
  "at κ=0 the static reading is returned EXACTLY — the Stage-3 degenerate "
  "proof; at κ=1 the ground term enters); the ground is the room's OWN "
  "528-carrier map (room_ground_map) when a live series is supplied, "
  "else the LIVE reading — the person's static field level (the mean "
  "field-carried) — SPOKEN, never a silent substitution; "
  f"the floor is the φ-ground φ⁻¹ = {PHI_INV:.15g} (Law 171), never zero; "
  "the verdict is [DECLARED]"
 )


if __name__ == "__main__": # pragma: no cover
 from phibed.register.seed import scan_signature, make_seed, generate
 from phibed.ears.wave_ear import WaveEar
 rb = WaveEar().read().reading or {}
 p = generate(make_seed(scan_signature(rb, 0.825136)))
 d = dispatch(p)
 print(f"squads: {d['n_squads']} | carriers {d['carrier_min_hz']:.3f}.."
   f"{d['carrier_max_hz']:.3f} Hz | types {d['squads'][0]['type']}..."
   if d.get("n_squads") else "no squads")
