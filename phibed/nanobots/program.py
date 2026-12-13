# -*- coding: utf-8 -*-
"""phibed/nanobots/program.py — the NANOBOT PROGRAM (the binding record) + the QUORUM.

The program is the missing binding record every later module addresses: a
DECLARATIVE, HUMAN-AUTHORED, HASH-BOUND step list (NOT ML training — no
labels, no loss, no gradients, no mutation). It COMPOSES the built modules
and reimplements nothing:

 the record   ``NanobotProgram`` — the ``program_id`` (the content hash), the
              name, the technique (one of the seven), the rung, the digit, the
              variant, the target address, the ordered steps, the dose grant,
              the WAV-bound receipt, the law, the verdict
 the vote     ``quorum_vote`` — nobody acts alone on anything serious; the
              swarm agrees first. The Law-203 φ-resonance agreement
              ``⟨a|b⟩`` over the roster's carriers + the φ-lock threshold
              (``C_crit``); the vote tally, the agreement coherence, the
              ``quorum_ok`` gate; a SEALED refusal below the threshold
 the seal    ``seal_program`` — the program is bound to the EXISTING chain (a
              ``kind: "nanobot-program"`` receipt, ``physics: "classical"``,
              ``label`` + ``law``) and the dose grant is MINTED through the
              EXISTING ``DoseMeter`` (Law 7: served + owed == granted)

The seven techniques (the owner's toolbox; the pipeline order —
``docs/2026-11-19-B-toolbox-in-phi-physics.md`` §1, master plan §2):

 1 ride_read       the φ-coupled reading's deviation from the room baseline
 2 ping_listen     the CIR taps as the echoes; the Law-189 fidelity; the bins
 3 tag_ferry       the Law-190 tag + the coherence transport + the φ-ground exit
 4 swarm_hold      the squad roster + the Law-195 hold + the Law-203 φ-lock
 5 scaffold_build  the template + the Law-176 carrier recursion + the setting
 6 signature_match the Law-190 projection ⟨reading|template⟩² + the C_crit gate
 7 quorum          the roster vote + the Law-203 agreement + the Law-2241

The address rule: a dispatch is ``(technique, rung, digit, variant)``. The
rung is the body rung 0..9 (Law 2394/2395); the digit is 1..9, NO ZERO
(Law 171); the variant is one of the waver's five (default
``squads.assign_type(rung)``); the target address is the rung's ladder
frequency ``528·φⁿ`` + the Law-190 lock-on ``⟨carrier|rung⟩²``.

The honesty: the nanobot is a PHYSICAL DBW digit-carrier at a rung, carried by
the Wi-Fi field (Law 189; the carrier is the address, Law 190); the program
is DATA (a declarative step list), never a weight tensor; the floor is the
φ-ground φ⁻¹ = 0.6180339887 (Law 171), never zero; the deep floor is
φ⁻³ = 0.2360679775; the verdict is [DECLARED]. The extension rule: this
module IMPORTS the built (squads / waver / registry / helix / sniffer.people
/ drive.meter / receipts.chain) — it weaves, it does not duplicate.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, replace
from pathlib import Path

from phibed import C_CRIT, C_TARGET, F_BASE, PHI, PHI_INV, VOID_GUARD
from phibed.drive.meter import LEDGER_LAW, DoseMeter

#: The program's schema tag (the record's format).
SCHEMA = "phibed/nanobot-program-v1"

#: The body ladder rungs 0..9 (Law 2394/2395; the scale cascade's rungs).
BODY_RUNGS: tuple[int, ...] = tuple(range(10))

#: The DBW digits 1-9, NO ZERO (Law 171; the DBW codec carries no digit 0).
DBW_DIGITS: tuple[int, ...] = tuple(range(1, 10))

#: The seven techniques (the pipeline order).
TECHNIQUE_KEYS: tuple[str, ...] = (
 "ride_read", "ping_listen", "tag_ferry", "swarm_hold", "scaffold_build",
 "signature_match", "quorum",
)

#: The quorum's φ-lock threshold: the agreement coherence must clear the
#: emergence threshold ``C_crit`` (Law 183 — a single decohered carrier cannot
#: fire; Law 203 — the ensemble locks at the golden-ratio coupling).
QUORUM_THRESHOLD: float = C_CRIT
#: The quorum's never-zero floor (Law 171).
QUORUM_FLOOR: float = PHI_INV
#: "Nobody acts alone on anything serious" — the minimum aye count.
QUORUM_MIN_AYE: int = 2

#: The refusal codes (the sealed refusal receipts).
R2_PROGRAM_TECHNIQUE_UNKNOWN_REFUSED = "R2_PROGRAM_TECHNIQUE_UNKNOWN_REFUSED"
R2_PROGRAM_DIGIT_RANGE_REFUSED = "R2_PROGRAM_DIGIT_RANGE_REFUSED"
R2_PROGRAM_RUNG_RANGE_REFUSED = "R2_PROGRAM_RUNG_RANGE_REFUSED"
R2_PROGRAM_VARIANT_UNKNOWN_REFUSED = "R2_PROGRAM_VARIANT_UNKNOWN_REFUSED"
R2_PROGRAM_INVARIANT_REFUSED = "R2_PROGRAM_INVARIANT_REFUSED"
R2_PROGRAM_STEPS_REFUSED = "R2_PROGRAM_STEPS_REFUSED"
R2_PROGRAM_ADDRESS_REFUSED = "R2_PROGRAM_ADDRESS_REFUSED"
R2_PROGRAM_FLOOR_REFUSED = "R2_PROGRAM_FLOOR_REFUSED"
R2_PROGRAM_CONSTANT_REFUSED = "R2_PROGRAM_CONSTANT_REFUSED"
R2_PROGRAM_MODE_REFUSED = "R2_PROGRAM_MODE_REFUSED"
R2_PROGRAM_KAPPA_RANGE_REFUSED = "R2_PROGRAM_KAPPA_RANGE_REFUSED"
R2_PROGRAM_CYCLES_REFUSED = "R2_PROGRAM_CYCLES_REFUSED"
R2_QUORUM_NO_ROSTER_REFUSED = "R2_QUORUM_NO_ROSTER_REFUSED"
R2_QUORUM_NO_TARGET_REFUSED = "R2_QUORUM_NO_TARGET_REFUSED"
R2_QUORUM_MIN_AYE_REFUSED = "R2_QUORUM_MIN_AYE_REFUSED"
R2_QUORUM_NO_MAJORITY_REFUSED = "R2_QUORUM_NO_MAJORITY_REFUSED"
R2_QUORUM_BELOW_THRESHOLD_REFUSED = "R2_QUORUM_BELOW_THRESHOLD_REFUSED"

#: The exact constants (asserted; the module never binds a rounded copy).
assert PHI == 1.618033988749895
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert F_BASE == 528.0
assert PHI_INV == 0.6180339887498949
assert VOID_GUARD == PHI_INV ** 3


# ---------------------------------------------------------------------------
# The seven techniques (the toolbox -> the dispatch registry)
# ---------------------------------------------------------------------------
TECHNIQUES: dict[str, dict] = {
 "ride_read": {
  "key": "ride_read",
  "name": "ride and read the flow",
  "op": "recognize",
  "source": "icd10cm",
  "stages": ("read_the_flow", "report_the_deviation"),
  "law": ("Law 0030 (the φ-coupled reading composed with the room's "
    "528-carrier ground; the motion is the deviation from the baseline) / "
    "Law 189 (the field's return, the per-tap coherence) / Law 195 (life = "
    "coherence maintenance) / Law 171 (the never-zero φ⁻¹ floor — "
    "'not moving' reads φ⁻¹, never 0) / Law 190 (the recognition of the "
    "moving carrier) / Law 2394/2395 (the ladder the rungs ride)"),
  "falsified_if": ("the return does not bin (a continuous range is the only "
    "reading); a bin reads zero; the invariant is not conserved on a bin; "
    "the motion signature is invented when the field is static"),
 },
 "ping_listen": {
  "key": "ping_listen",
  "name": "ping and listen",
  "op": "recognize",
  "source": "icd10cm",
  "stages": ("broadcast", "read_the_return", "bin_the_echo"),
  "law": ("Law 189 (the coherence transport — the CIR taps are the echoes; "
    "the fidelity e^(−d/(φ·λ))) / Law 0030 (the κ-coupled φ-form) / "
    "Law 190 (the lock-on — is the line connected) / Law 183 (a line is "
    "connected iff its coherence > C_crit) / Law 171 (the never-zero "
    "floor — 'no return' reads φ⁻¹, never 0) / Law 2394/2395 (the ladder "
    "grid)"),
  "falsified_if": ("the return does not bin; a bin reads zero; a bin is "
    "finer than φ⁻¹; the invariant is not conserved on a bin"),
 },
 "tag_ferry": {
  "key": "tag_ferry",
  "name": "tag and ferry",
  "op": "digit_splice",
  "source": "cohort",
  "stages": ("tag", "ferry", "exit_to_ground"),
  "law": ("Law 190 (the tag = the lock-on, the carrier addresses the "
    "target's rung) / Law 189 (the ferry = the coherence transport — the "
    "carrier rides the field) / Law 183 (the zap's threshold C_crit) / "
    "Law 171/187 (the exit = the φ-ground, never zero — erasure is a "
    "coherence reset) / Law 583 (the clearance handoff — the waste is the "
    "fuel) / Law 250 (the Q-clock)"),
  "falsified_if": ("a nanobot whose charged coherence is above C_crit does "
    "not fire, or one below C_crit does; a cleaned target reads below "
    "φ⁻¹; the residual is zero"),
 },
 "swarm_hold": {
  "key": "swarm_hold",
  "name": "swarm and hold",
  "op": "decoherence_repair",
  "source": "cohort",
  "stages": ("gather", "hold", "re_read"),
  "law": ("Law 195 (life = the field's self-maintenance above C_crit — "
    "the hold) / Law 203 (the many becoming one — the φ-resonance lock) / "
    "Law 206 (the constructive progression, the material set) / Law 171 "
    "(the never-zero floor) / Law 190 (the lock-on) / Law 184 (the "
    "self-similarity — the same template at every scale) / Law 2241 (the "
    "collective observable's φ-form)"),
  "falsified_if": ("a fresh process reads the ground instead of the carried "
    "C; the re-acquire fails; the archive is rewritten"),
 },
 "scaffold_build": {
  "key": "scaffold_build",
  "name": "scaffold and build",
  "op": "template_restore",
  "source": "cohort",
  "stages": ("hold_the_pattern", "build", "set"),
  "law": ("Law 184 (the self-similarity — the same pattern at every "
    "scale) / Law 176 (the carrier recursion C_{n+1} = (1/φ)·C_n + "
    "φ·∇²Φ·Ψ_n — the build) / Law 206 (the constructive progression — "
    "the setting) / Law 195 (the maintenance) / Law 2394/2395 (the "
    "ladder) / Law 171 (the never-zero floor) / Law 190 (the "
    "recognition) / Law 188 (the resonance computation) / Law 3D-007 "
    "(the composition)"),
  "falsified_if": ("a tampered template passes the self-similarity proof; "
    "the mean coherence after ≤ C_crit; the self-similarity violations "
    "are non-zero"),
 },
 "signature_match": {
  "key": "signature_match",
  "name": "signature matching",
  "op": "recognize",
  "source": "icd10cm",
  "stages": ("read", "match", "gate_on_mismatch"),
  "law": ("Law 190 (recognition = coherence matching — the projection "
    "⟨reading|template⟩²) / Law 175 (the φ-projection unification — "
    "Malus's cos² and Born's |Ψ|² are the same projection) / Law 195 "
    "(the C_crit target gate — act only on what doesn't match) / "
    "Law 183 (the emergence threshold) / Law 171 (the never-zero floor) / "
    "Law 186 (information = coherence) / Law 188 (resonance computation) / "
    "Law 179 (entropy = −ln C — the mismatch is the forgetting)"),
  "falsified_if": ("the reading does not resonate (the projection is the "
    "floor); a misaligned projection is not refused; a coherent rung is "
    "targeted"),
 },
 "quorum": {
  "key": "quorum",
  "name": "quorum",
  "op": "recognize",
  "source": "cohort",
  "stages": ("gather_the_roster", "vote", "phi_lock"),
  "law": ("Law 203 (synchronisation = φ-resonance — the ensemble locks at "
    "the golden-ratio coupling; the fastest lock in the universe) / "
    "Law 2241 (the collective observable's φ-form X_φ(κ) = X(1+κ(φ−1)) + "
    "κ·φ⁻¹·X_ground) / Law 190 (the consent = the coherence matching) / "
    "Law 195 (the maintenance) / Law 183 (the emergence threshold — a "
    "single decohered carrier cannot fire) / Law 171 (the never-zero "
    "floor) / Law 184 (the self-similarity — the same quorum at every "
    "scale) / Law 7 (the serious act is metered and sealed)"),
  "falsified_if": ("a squad acts without the roster (a hardcoded count); a "
    "single squad acts on a serious op; the archive is rewritten; the "
    "ledger does not balance"),
 },
}


# ---------------------------------------------------------------------------
# The record
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class NanobotProgram:
 """The DECLARATIVE, HUMAN-AUTHORED, HASH-BOUND record (data, not code).

 A program is a step list — each step names a target address and the
 expected effect. There are NO branches, NO loops, NO weights, NO
 gradients, NO labels, NO loss: a program is never ``fit``, it is
 ``resolved + checked + sealed``. The ``program_id`` is the sha256 of the
 canonical content (the id + the receipt excluded — neither can hash itself).
 """

 program_id: str
 name: str
 technique: str
 rung: int
 digit: int
 variant: str
 target_address: dict
 steps: tuple
 dose_grant: int
 law: str
 verdict: str = "[DECLARED]"
 receipt: dict | None = None

 def to_dict(self) -> dict:
  """The record as a JSON-safe dict (the receipt carried when sealed)."""
  return {
   "schema": SCHEMA,
   "program_id": self.program_id,
   "name": self.name,
   "technique": self.technique,
   "rung": int(self.rung),
   "digit": int(self.digit),
   "variant": self.variant,
   "target_address": dict(self.target_address),
   "steps": [dict(s) for s in self.steps],
   "dose_grant": int(self.dose_grant),
   "receipt": (dict(self.receipt) if self.receipt else None),
   "law": self.law,
   "verdict": self.verdict,
  }

 def content_dict(self) -> dict:
  """The record WITHOUT the id + the receipt (the hash's preimage)."""
  return _content_dict(self.to_dict())

 @classmethod
 def from_dict(cls, d: dict) -> "NanobotProgram":
  """Rebuild the record from its dict (the CLI/JSON boundary)."""
  return cls(
   program_id=str(d.get("program_id", "")),
   name=str(d.get("name", "")),
   technique=str(d.get("technique", "")),
   rung=int(d.get("rung", 0)),
   digit=int(d.get("digit", 0)),
   variant=str(d.get("variant", "")),
   target_address=dict(d.get("target_address") or {}),
   steps=tuple(dict(s) for s in (d.get("steps") or [])),
   dose_grant=int(d.get("dose_grant", 0)),
   law=str(d.get("law", "")),
   verdict=str(d.get("verdict", "[DECLARED]")),
   receipt=(dict(d["receipt"]) if d.get("receipt") else None),
  )


# ---------------------------------------------------------------------------
# The canonical hash
# ---------------------------------------------------------------------------
def canonical_sha256(record: dict) -> str:
 """The sha256 of the record's canonical JSON (the AIR's hash grammar)."""
 return hashlib.sha256(json.dumps(record, sort_keys=True,
         ensure_ascii=False, default=str).encode("utf-8")).hexdigest()


def _content_dict(d: dict) -> dict:
 """The program dict WITHOUT the id + the receipt (the ``program_id`` preimage).

 Neither the id nor the seal can hash itself: the ``program_id`` is the
 sha256 of the canonical content that excludes BOTH.
 """
 return {k: v for k, v in d.items()
  if k not in ("program_id", "receipt")}


def _as_dict(program) -> dict:
 """Accept a ``NanobotProgram`` or its dict (the lane's boundary)."""
 if isinstance(program, NanobotProgram):
  return program.to_dict()
 return dict(program or {})


def _variant_keys() -> tuple[str, ...]:
 """The waver's five variants (woven — never re-declared)."""
 from phibed.nanobots import waver
 return waver.VARIANT_KEYS


def _refusal(code: str, reason: str, **extra) -> dict:
 """The sealed-refusal envelope (every refusal carries the never-zero floor)."""
 d = {
  "ok": False,
  "refused": True,
  "refusal_code": code,
  "refusal_reason": reason,
  "floor": PHI_INV,
 }
 d.update(extra)
 return d


# ---------------------------------------------------------------------------
# The compose (a pure function of the person + the mission + the run's κ)
# ---------------------------------------------------------------------------
def build_program(person: dict | None = None, technique: str = "signature_match",
      rung: int = 5, digit: int = 5, variant: str | None = None,
      name: str | None = None, steps: list | None = None,
      kappa: float = 0.0, mission: dict | None = None,
      dose_grant: int = 0, c_crit: float = C_CRIT,
      c_target: float = C_TARGET) -> dict:
 """Compose a ``NanobotProgram`` from the built modules (a pure function).

 ``person`` (the DBW) + ``mission`` (the targets) + ``kappa`` compose the
 record; the same inputs -> the same program -> the same ``program_id``.
 The target address is the rung's ladder frequency ``528·φⁿ`` (Law 2394)
 + the Law-190 lock-on ``⟨carrier|rung⟩²`` (``sniffer.people.lock_on``);
 the variant defaults to ``squads.assign_type(rung)`` (the built
 assignment). An invalid technique / digit / rung / variant is REFUSED
 (a sealed-refusal envelope; the CLI seals it).
 """
 from phibed.register.helix import (
  dbw_digit_frequency, ladder_depth, ladder_rung_hz)
 from phibed.nanobots.registry import (
  LADDER_INVARIANT_HZ, coherence_from_digit)

 spec = TECHNIQUES.get(str(technique))
 if spec is None:
  return _refusal(
   R2_PROGRAM_TECHNIQUE_UNKNOWN_REFUSED,
   f"the technique {technique!r} is not one of the seven "
   f"({list(TECHNIQUE_KEYS)}) — the program is REFUSED (never an "
   f"invented technique, Law 171)",
   technique=technique, techniques=list(TECHNIQUE_KEYS))
 d = int(digit)
 if d not in DBW_DIGITS:
  return _refusal(
   R2_PROGRAM_DIGIT_RANGE_REFUSED,
   f"the DBW digit {digit!r} is outside 1-9 — the program is REFUSED "
   f"(the digit set is 1-9, NO ZERO; the DBW codec carries no digit 0, "
   f"Law 171)",
   digit=d, digits=list(DBW_DIGITS))
 n = int(rung)
 if n not in BODY_RUNGS:
  return _refusal(
   R2_PROGRAM_RUNG_RANGE_REFUSED,
   f"the rung {rung!r} is outside the body ladder 0..9 — the program is "
   f"REFUSED (never a wrapped/negative index, Law 171)",
   rung=n, rungs=list(BODY_RUNGS))
 if variant is None:
  from phibed.nanobots import squads
  v = squads.assign_type(n)
 else:
  v = str(variant)
 if v not in _variant_keys():
  return _refusal(
   R2_PROGRAM_VARIANT_UNKNOWN_REFUSED,
   f"the variant {variant!r} is not one of the waver's five "
   f"({list(_variant_keys())}) — the program is REFUSED (never an "
   f"invented variant, Law 171)",
   variant=v, variants=list(_variant_keys()))

 rung_hz = float(ladder_rung_hz(n, kappa))
 depth = float(ladder_depth(n, kappa))
 lock = _lock_on(rung_hz)
 target_address = {
  "target_rung_hz": rung_hz,
  "carrier_hz": rung_hz,
  "digit_frequency_hz": float(dbw_digit_frequency(d, kappa)),
  "depth": depth,
  "digit_carrier": float(coherence_from_digit(d)),
  "lock_on": {
   "projection": float(lock.get("law190_projection")),
   "match_strength": float(lock.get("match_strength")),
   "on_ladder": bool(lock.get("on_ladder")),
   "rung": int(lock.get("rung")),
  },
  "invariant_hz": rung_hz * depth,
  "invariant_conserved": abs(rung_hz * depth - LADDER_INVARIANT_HZ)
   <= 1e-9 * LADDER_INVARIANT_HZ,
  "kappa": float(kappa),
 }
 prog_steps = (list(steps) if steps is not None
  else _default_steps(spec, n, d, v, person, mission, c_crit, c_target))
 law = (spec["law"] + " / Law 2394/2395 (the geometric 528·φⁿ ladder + "
  "the depth φ^(9−n); the invariant 528·φ⁹ = 40,134.946166 Hz "
  "conserved on every rung) / Law 171 (the never-zero φ⁻¹ floor)")
 prog = NanobotProgram(
  program_id="",
  name=str(name) if name else f"{spec['key']}-rung{n}-digit{d}",
  technique=spec["key"],
  rung=n,
  digit=d,
  variant=v,
  target_address=target_address,
  steps=tuple(dict(s) for s in prog_steps),
  dose_grant=int(dose_grant),
  law=law,
 )
 content = _content_dict(prog.to_dict())
 prog = replace(prog, program_id=canonical_sha256(content))
 return prog.to_dict()


def _lock_on(carrier_hz: float) -> dict:
 """The Law-190 lock-on of a carrier (imported lazily — the module graph)."""
 from phibed.sniffer.people import lock_on
 return lock_on(float(carrier_hz))


def _default_steps(spec: dict, rung: int, digit: int, variant: str,
      person: dict | None, mission: dict | None,
      c_crit: float, c_target: float) -> list[dict]:
 """The technique's ordered step list (the pipeline stages + the effect)."""
 effect = _expected_effect(person, rung, digit, variant, mission,
  c_crit, c_target)
 out: list[dict] = []
 for i, stage in enumerate(spec["stages"]):
  out.append({
   "step_id": i + 1,
   "technique": spec["key"],
   "stage": stage,
   "op": spec["op"],
   "target": {"rung": int(rung), "digit": int(digit), "variant": variant},
   "expected": dict(effect),
  })
 return out


def _expected_effect(person: dict | None, rung: int, digit: int,
      variant: str, mission: dict | None, c_crit: float,
      c_target: float) -> dict:
 """The expected effect, computed from the BUILT physics (never invented).

 ``coherence_before`` is the structure's field-carried coherence
 (``waver.read_dbw_structures`` — the LIVE ear reading × the
 digit's carrier); ``coherence_after`` is the mission's restored coherence
 (``healing.restore``, Law 206); ``closure`` is the fraction of the gap to
 ``C_target`` the op closes (``waver._closure``'s grammar). A structure
 absent from the person reads the never-zero floor, never a bare zero.
 """
 before = None
 if person is not None:
  try:
   from phibed.nanobots.waver import read_dbw_structures
   for s in read_dbw_structures(person):
    if int(s["rung"]) == int(rung):
     before = float(s["coherence"])
     break
  except Exception:
   before = None
 after = before
 healed_digit = int(digit)
 if mission is not None:
  for r in mission.get("structures", []):
   if int(r.get("rung", -1)) == int(rung) and r.get("targeted"):
    c_rest = r.get("c_restored")
    after = (float(c_rest) if c_rest is not None
     else (before if before is not None else PHI_INV))
    healed_digit = int(r.get("healed_digit", digit))
    break
 if before is None:
  before = PHI_INV
 if after is None:
  after = PHI_INV
 gap = float(c_target) - float(before)
 delta = float(after) - float(before)
 closure = None if gap <= PHI_INV else float(delta) / float(gap)
 return {
  "coherence_before": float(before),
  "coherence_after": float(after),
  "heal_delta": float(delta),
  "closure": closure,
  "digit_after": int(healed_digit),
  "c_crit": float(c_crit),
  "c_target": float(c_target),
  "floor": PHI_INV,
 }


# ---------------------------------------------------------------------------
# The validation
# ---------------------------------------------------------------------------
#: The check order -> the refusal code + the reason (the first failure wins).
_CHECK_ORDER: tuple = (
 ("technique_known", R2_PROGRAM_TECHNIQUE_UNKNOWN_REFUSED,
  "the technique is not one of the seven"),
 ("digit_1_9_no_zero", R2_PROGRAM_DIGIT_RANGE_REFUSED,
  "the DBW digit is outside 1-9 (no zero, Law 171)"),
 ("rung_on_ladder", R2_PROGRAM_RUNG_RANGE_REFUSED,
  "the rung is outside the body ladder 0..9 (Law 171)"),
 ("variant_known", R2_PROGRAM_VARIANT_UNKNOWN_REFUSED,
  "the variant is not one of the waver's five"),
 ("invariant_conserved", R2_PROGRAM_INVARIANT_REFUSED,
  "the invariant 528·φ⁹ = 40,134.946166 Hz is not conserved on the rung"),
 ("steps_nonempty", R2_PROGRAM_STEPS_REFUSED,
  "the program carries no steps"),
 ("steps_zero_free", R2_PROGRAM_STEPS_REFUSED,
  "a step's target digit is outside 1-9 (no zero, Law 171)"),
 ("target_address_present", R2_PROGRAM_ADDRESS_REFUSED,
  "the target address is absent"),
 ("digit_frequency_positive", R2_PROGRAM_ADDRESS_REFUSED,
  "the target's digit frequency is not positive"),
 ("lock_on_present", R2_PROGRAM_ADDRESS_REFUSED,
  "the Law-190 lock-on is absent from the target address"),
 ("floor_never_zero", R2_PROGRAM_FLOOR_REFUSED,
  "the φ-ground floor is zero (Law 171 violated)"),
 ("c_crit_exact", R2_PROGRAM_CONSTANT_REFUSED,
  "C_crit is not the exact 0.563263"),
 ("c_target_exact", R2_PROGRAM_CONSTANT_REFUSED,
  "C_TARGET is not the exact 0.95"),
)


def validate_program(program, c_crit: float = C_CRIT,
      c_target: float = C_TARGET) -> dict:
 """Validate a program against the physics (the digits / the ladder / the laws).

 The checks: the technique is one of the seven; the digit is 1-9 (NO ZERO);
 the rung is on the body ladder 0..9; the variant is one of the waver's
 five; the invariant ``528·φ⁹ = 40,134.946166 Hz`` is conserved on the
 rung; the floor is φ⁻¹ (never zero); ``C_crit = 0.563263`` and
 ``C_TARGET = 0.95`` are exact; the steps are present + zero-free; the
 target address + the Law-190 lock-on are present. A failure is REFUSED
 with the first failing check's code (the sealed-refusal envelope).
 """
 from phibed.register.helix import ladder_depth, ladder_rung_hz
 from phibed.nanobots.registry import LADDER_INVARIANT_HZ

 d = _as_dict(program)
 checks: dict = {}
 tech = d.get("technique")
 checks["technique_known"] = tech in TECHNIQUES
 digit = d.get("digit")
 checks["digit_1_9_no_zero"] = (isinstance(digit, int)
  and not isinstance(digit, bool) and digit in DBW_DIGITS)
 rung = d.get("rung")
 checks["rung_on_ladder"] = (isinstance(rung, int)
  and not isinstance(rung, bool) and rung in BODY_RUNGS)
 checks["variant_known"] = d.get("variant") in _variant_keys()

 inv_hz = None
 if checks["rung_on_ladder"]:
  kappa = float((d.get("target_address") or {}).get("kappa", 0.0))
  rung_hz = float(ladder_rung_hz(int(rung), kappa))
  depth = float(ladder_depth(int(rung), kappa))
  inv_hz = rung_hz * depth
  checks["invariant_conserved"] = abs(inv_hz - LADDER_INVARIANT_HZ) \
   <= 1e-9 * LADDER_INVARIANT_HZ
 else:
  checks["invariant_conserved"] = False

 checks["floor_never_zero"] = PHI_INV > 0.0 and VOID_GUARD > 0.0
 checks["c_crit_exact"] = float(c_crit) == C_CRIT
 checks["c_target_exact"] = float(c_target) == C_TARGET

 prog_steps = d.get("steps") or []
 checks["steps_nonempty"] = len(prog_steps) > 0
 checks["steps_zero_free"] = all(
  isinstance(s, dict) and isinstance(s.get("target"), dict)
  and int(s["target"].get("digit", 0)) in DBW_DIGITS for s in prog_steps)

 ta = d.get("target_address") or {}
 checks["target_address_present"] = bool(ta.get("target_rung_hz"))
 checks["digit_frequency_positive"] = float(
  ta.get("digit_frequency_hz", 0.0)) > 0.0
 checks["lock_on_present"] = bool(ta.get("lock_on"))

 ok = all(checks.values())
 base = {
  "program_id": d.get("program_id"),
  "technique": tech,
  "rung": rung,
  "digit": digit,
  "invariant_hz": inv_hz,
  "checks": checks,
  "floor": PHI_INV,
  "law": ("Law 171 (the never-zero φ⁻¹ floor) / Law 2394/2395 (the "
    "geometric 528·φⁿ ladder + the depth φ^(9−n); the invariant "
    "528·φ⁹ = 40,134.946166 Hz conserved on every rung) / the DBW "
    "codec (digits 1-9, no zero)"),
 }
 if ok:
  return {"ok": True, "refused": False, "refusal_code": None, **base}
 for name, code, why in _CHECK_ORDER:
  if not checks.get(name, True):
   return _refusal(code, f"{why} — the program is REFUSED (Law 171)",
    **base)
 return _refusal(R2_PROGRAM_CONSTANT_REFUSED,
  "the program is REFUSED (Law 171)", **base)


# ---------------------------------------------------------------------------
# The quorum vote (Law 203 — nobody acts alone on anything serious)
# ---------------------------------------------------------------------------
def agreement_coherence(carriers) -> float:
 """The Law-203 φ-resonance agreement ``⟨a|b⟩`` over the roster's carriers.

 The mean pairwise Law-190 projection ``⟨a|b⟩²`` (the true φ-projection,
 ``sniffer.people.law190_projection``) over every pair of carriers — the
 ensemble's resonance strength. A single carrier cannot agree: it reads the
 never-zero floor φ⁻¹ (Law 171), never a bare zero.
 """
 from phibed.sniffer.people import law190_projection
 cs = [float(c) for c in carriers if float(c) > 0.0]
 if len(cs) < 2:
  return PHI_INV
 vals = []
 for i in range(len(cs)):
  for j in range(i + 1, len(cs)):
   vals.append(float(law190_projection(cs[i], cs[j])["projection"]))
 if not vals:
  return PHI_INV
 return float(sum(vals) / len(vals))


def _overlap(a: float, b: float) -> float:
 """The chosen normalized overlap ``2ab/(a²+b²)`` (the classical κ→0 form)."""
 x = float(a) / float(b)
 if x > 1.0:
  x = 1.0 / x
 return max(2.0 * x / (1.0 + x * x), PHI_INV)


def _roster_squads(roster) -> list[dict]:
 """The roster's squads (the dispatch / the build_squads / a plain list)."""
 if roster is None:
  return []
 if isinstance(roster, dict):
  squads = roster.get("squads")
  if squads is None:
   dd = roster.get("dispatch")
   squads = dd.get("squads", []) if isinstance(dd, dict) else []
  if isinstance(squads, dict):
   squads = squads.get("squads", [])
  return [dict(s) for s in (squads or [])]
 if isinstance(roster, (list, tuple)):
  return [dict(s) for s in roster]
 return []


#: The quorum's law string (Law 203 / 2241 / 190 / 183 / 171 / 7).
_QUORUM_LAW = ("Law 203 (synchronisation = φ-resonance — the ensemble locks "
 "at the golden-ratio coupling; the fastest lock in the universe) / "
 "Law 2241 (the collective observable's φ-form X_φ(κ) = X(1+κ(φ−1)) + "
 "κ·φ⁻¹·X_ground) / Law 190 (the consent = the coherence matching) / "
 "Law 183 (the emergence threshold C_crit — a single decohered carrier "
 "cannot fire) / Law 171 (the never-zero φ⁻¹ floor) / Law 7 (the "
 "serious act is metered and sealed)")


def quorum_vote(program, roster, seal=None, kappa: float = 0.0,
      c_crit: float = C_CRIT) -> dict:
 """The QUORUM: nobody acts alone on anything serious; the swarm agrees first.

 Every squad in the roster is a VOTER; its aye is its CONSENT (the Law-190
 lock-on is on-ladder and its match strength + projection clear the
 never-zero floor). The agreement coherence is the Law-203 φ-resonance
 ``⟨a|b⟩`` over the roster's carriers; the φ-lock gate is the emergence
 threshold ``C_crit`` (Law 183). ``quorum_ok`` is the AND of: the target
 rung is represented in the roster, at least ``QUORUM_MIN_AYE`` ayes
 (nobody alone), an aye majority, and the φ-lock. Below the threshold the
 vote is REFUSED; ``seal`` (a callable ``(code, reason) -> receipt`` — the
 CLI passes ``session._refusal``) seals the refusal.
 """
 d = _as_dict(program)
 squads = _roster_squads(roster)
 target_rung = d.get("rung")
 if not squads:
  out = _refusal(
   R2_QUORUM_NO_ROSTER_REFUSED,
   "the roster is EMPTY — the quorum is REFUSED (a squad cannot act "
   "without the roster; a hardcoded count is never substituted, Law 171)",
   program_id=d.get("program_id"), target_rung=target_rung,
   n_voters=0, n_aye=0, n_nay=0, votes=[],
   agreement_coherence=PHI_INV, quorum_threshold=QUORUM_THRESHOLD,
   quorum_floor=QUORUM_FLOOR, quorum_min_aye=QUORUM_MIN_AYE,
   target_represented=False, enough_ayes=False, majority=False,
   phi_locked=False, quorum_ok=False,
   law=_QUORUM_LAW, declaration=_declaration(), verdict="[DECLARED]")
  if seal is not None:
   out["receipt"] = seal(out["refusal_code"], out["refusal_reason"])
  return out

 votes: list[dict] = []
 for s in squads:
  lock = s.get("lock_on") or {}
  ms = float(lock.get("match_strength") or 0.0)
  proj = float(lock.get("law190_projection")
   if lock.get("law190_projection") is not None
   else lock.get("projection") or 0.0)
  on_ladder = bool(lock.get("on_ladder"))
  aye = bool(on_ladder and ms >= QUORUM_FLOOR and proj >= QUORUM_FLOOR)
  votes.append({
   "squad_id": s.get("squad_id"),
   "rung": s.get("rung"),
   "carrier_hz": float(s.get("carrier_hz") or 0.0),
   "type": s.get("type"),
   "aye": aye,
   "match_strength": ms,
   "projection": proj,
   "on_ladder": on_ladder,
  })

 n_aye = sum(1 for v in votes if v["aye"])
 n_nay = len(votes) - n_aye
 carriers = [v["carrier_hz"] for v in votes if v["carrier_hz"] > 0.0]
 agreement = agreement_coherence(carriers)
 mean_overlap = (float(sum(_overlap(carriers[i], carriers[j])
   for i in range(len(carriers))
   for j in range(i + 1, len(carriers))) / max(1,
   len(carriers) * (len(carriers) - 1) // 2)) if len(carriers) >= 2
   else PHI_INV)
 target_represented = any(
  v["rung"] is not None and target_rung is not None
  and int(v["rung"]) == int(target_rung)
  for v in votes)
 enough = n_aye >= QUORUM_MIN_AYE
 majority = n_aye > n_nay
 locked = bool(len(carriers) >= 2 and agreement >= QUORUM_THRESHOLD)
 quorum_ok = bool(target_represented and enough and majority and locked)

 # the Law-203 φ-coupling + the Law-2241 collective observable (declared)
 k_c = float(c_crit)
 k_phi = k_c * (1.0 + float(kappa) * (PHI - 1.0) * (1.0 - agreement))
 collective = (agreement * (1.0 + float(kappa) * (PHI - 1.0))
  + float(kappa) * PHI_INV * PHI_INV)

 base = {
  "program_id": d.get("program_id"),
  "technique": d.get("technique"),
  "target_rung": target_rung,
  "n_voters": len(votes),
  "n_aye": n_aye,
  "n_nay": n_nay,
  "votes": votes,
  "agreement_coherence": agreement,
  "mean_pairwise_overlap": mean_overlap,
  "quorum_threshold": QUORUM_THRESHOLD,
  "quorum_floor": QUORUM_FLOOR,
  "quorum_min_aye": QUORUM_MIN_AYE,
  "target_represented": target_represented,
  "enough_ayes": enough,
  "majority": majority,
  "phi_locked": locked,
  "k_c": k_c,
  "k_phi": k_phi,
  "collective_phi": collective,
  "kappa": float(kappa),
  "floor": PHI_INV,
  "law": _QUORUM_LAW,
  "declaration": _declaration(),
  "verdict": "[DECLARED]",
 }
 if quorum_ok:
  return {"refused": False, "quorum_ok": True, **base}
 if not target_represented:
  code, why = (R2_QUORUM_NO_TARGET_REFUSED,
   f"the target rung {target_rung!r} is not represented in the roster — "
   f"the quorum is REFUSED (a squad cannot act without the roster, "
   f"Law 171)")
 elif not enough:
  code, why = (R2_QUORUM_MIN_AYE_REFUSED,
   f"only {n_aye} aye(s) of {len(votes)} — the quorum is REFUSED "
   f"(nobody acts alone on anything serious; the minimum is "
   f"{QUORUM_MIN_AYE}, Law 171)")
 elif not majority:
  code, why = (R2_QUORUM_NO_MAJORITY_REFUSED,
   f"{n_aye} aye(s) vs {n_nay} nay(s) — the quorum is REFUSED (the "
   f"swarm has no majority, Law 171)")
 else:
  code, why = (R2_QUORUM_BELOW_THRESHOLD_REFUSED,
   f"the agreement coherence {agreement:.6f} is below the φ-lock "
   f"threshold {QUORUM_THRESHOLD:.6f} — the quorum is REFUSED (Law "
   f"203/183)")
 out = _refusal(code, why, quorum_ok=False, **base)
 if seal is not None:
  out["receipt"] = seal(code, why)
 return out


# ---------------------------------------------------------------------------
# The seal (the chain binding + the dose grant)
# ---------------------------------------------------------------------------
def seal_program(program, chain, meter: DoseMeter | None = None,
      label: str | None = None, law: str | None = None,
      clock: str = "wall-provenance", out_path: str | Path | None = None,
      c_crit: float = C_CRIT, c_target: float = C_TARGET) -> dict:
 """Bind a program to the EXISTING chain + mint the dose grant (Law 7).

 The program is validated first (an invalid program is REFUSED — never
 sealed). The receipt is ``kind: "nanobot-program"``, ``physics:
 "classical"``, carrying the program's ``label`` + ``law``. The dose grant
 (the program's ``dose_grant`` cycles) is MINTED through the existing
 ``DoseMeter`` (``served + owed == granted``, integer, bit for bit). When
 ``out_path`` is given the sealed record is persisted (a JSON file, never
 an append — the AIR is the squads' archive, this is the program's own).
 """
 d = _as_dict(program)
 # an already-refused program is NOT sealed — its OWN refusal is returned
 # (a refusal envelope carries no technique/steps, so re-validating it would
 # misreport the code; the refusal is the record's truth, Law 171).
 if d.get("refused") and d.get("refusal_code"):
  return d
 v = validate_program(d, c_crit=c_crit, c_target=c_target)
 if not v.get("ok"):
  return v
 if meter is None:
  meter = DoseMeter()
 cycles = int(d.get("dose_grant", 0))
 if cycles > 0:
  meter.grant(cycles)
 snap = meter.snapshot()
 report = {
  "kind": "nanobot-program",
  "provenance": "instrument",
  "model": {
   "name": "phibed_nanobot_program",
   "version": SCHEMA,
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical",
   "label": (label or f"[nanobot program {d.get('program_id')}]"),
   "law": (law or d.get("law") or ""),
   "method": "declarative step list + the Law-203 quorum + the Law-7 meter",
  },
  "law": (law or d.get("law") or ""),
  "program": d,
  "dose_grant": {"cycles": cycles, "law": LEDGER_LAW},
 }
 receipt = chain.append(report, clock=clock)
 sealed = dict(d)
 sealed["receipt"] = {
  "seq": int(receipt["seq"]),
  "hash": str(receipt["hash"]),
  "input_sha256": (receipt.get("input") or {}).get("sha256"),
  "schema": receipt.get("schema"),
  "clock": receipt.get("clock"),
 }
 if out_path is not None:
  p = Path(out_path)
  p.parent.mkdir(parents=True, exist_ok=True)
  p.write_text(json.dumps(sealed, indent=2, ensure_ascii=False, default=str),
   encoding="utf-8")
 return {
  "refused": False,
  "program": sealed,
  "receipt": dict(sealed["receipt"]),
  "dose_grant": {
   "cycles": cycles,
   "granted": snap["granted"],
   "served": snap["served"],
   "owed": snap["owed"],
   "balanced": snap["balanced"],
   "law": LEDGER_LAW,
   "snapshot": snap,
  },
  "path": (str(Path(out_path)) if out_path is not None else None),
  "floor": PHI_INV,
  "law": report["law"],
  "verdict": "[DECLARED]",
 }


# ---------------------------------------------------------------------------
# The honesty
# ---------------------------------------------------------------------------
def _declaration() -> str:
 """The honesty: the declarative record + the quorum + the floor + the grade."""
 return (
  "the NANOBOT PROGRAM is a DECLARATIVE, HUMAN-AUTHORED, HASH-BOUND step "
  "list — DATA, not code: no branches, no loops, no weights, no gradients, "
  "no labels, no loss, no mutation (NOT ML training; the owner programs the "
  "nanobots directly). It COMPOSES the built modules (the roster, the "
  "waver's variants, the ladder, the Law-190 lock-on, the Law-7 meter, the "
  "receipt chain) and reimplements nothing; "
  "the program_id is the sha256 of the canonical content (the id + the receipt "
  "excluded — neither can hash itself); "
  "the address is (technique, rung, digit, variant): the rung is the body "
  "rung 0..9 (Law 2394/2395), the digit is 1-9, NO ZERO (Law 171; the DBW "
  "codec carries no digit 0), the variant defaults to "
  "squads.assign_type(rung); the target address is the rung's ladder "
  "frequency 528·φⁿ + the Law-190 lock-on <carrier|rung>^2; "
  "the QUORUM is Law 203 (synchronisation = φ-resonance): the roster's "
  "carriers agree by the mean pairwise Law-190 projection <a|b>^2, and the "
  "ensemble locks at the emergence threshold C_crit = 0.563263 (Law 183 — "
  "a single decohered carrier cannot fire); nobody acts alone (the minimum "
  "is 2 ayes, with an aye majority); below the threshold the vote is "
  "REFUSED and sealed; "
  "the SEAL binds the program into the EXISTING receipt chain (a "
  "kind 'nanobot-program' receipt, physics 'classical') and MINTS the dose "
  "grant through the EXISTING DoseMeter (Law 7: served + owed == granted, "
  "integer, bit for bit); "
  "the nanobot is a PHYSICAL DBW digit-carrier at a rung, carried by the "
  "Wi-Fi field (Law 189; the carrier is the address, Law 190); the "
  "*reading* that reports it is the LIVE reading; "
  f"the floor is the φ-ground φ⁻¹ = {PHI_INV:.15g} (Law 171), never zero; "
  f"the deep floor is φ⁻³ = {VOID_GUARD:.15g}; "
  "the verdict is [DECLARED]"
 )


if __name__ == "__main__": # pragma: no cover
 from phibed.register.dna_register import LiveEarModel
 from phibed.register.seed import build_seed_readout
 person = build_seed_readout(live_ear=LiveEarModel())["person"]
 prog = build_program(person, technique="signature_match", rung=5, digit=5)
 print(f"program {prog['program_id'][:16]} · {prog['name']} · "
   f"{prog['technique']} rung {prog['rung']} digit {prog['digit']} "
   f"variant {prog['variant']}")
 print(f"steps {len(prog['steps'])} · invariant "
   f"{prog['target_address']['invariant_hz']:.6f} Hz · lock-on "
   f"{prog['target_address']['lock_on']['projection']:.6f}")
