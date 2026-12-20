# -*- coding: utf-8 -*-
"""
phibed/register/seed.py — PT6 / Phase 4: the seed generation.

The scan's coherence signature -> the seed (the DBW's initial state) -> the
generated person (the carrier recursion read off the ladder's rungs, P9) ->
the fragment retrieval (the φ-weighted interference approximation; the P11
prototype's lossless projection/deconvolution is [PREDICTED] work).

The seed
--------
The seed is the ``SOUL_SEED`` (1900) + the scan's coherence signature: the
``chapter`` / ``lane`` / ``frame`` from the wave-ear readback + the register's
coherence (the genome map's mean FIELD-CARRIED coherence). The seed's digits
are the DBW's initial state — one digit per rung of the atomic octave
(1-9, no zero; the DBW codec carries no digit 0).

LIVE READING (SIMS §6 item 7 / B4): the signature is the wave-ear
readback's own coherence + the register's genome map sensor reading. The
readback is the ``LiveEarModel`` / ``WaveEar`` reading the register already
declares.

The generation
--------------
The carrier recursion read off the ladder's rungs (P9 — the ladder IS the
computer; the generation is a register reading). The build carries TWO
models, selected by ``generate(model=...)``:

* ``"saturating"`` (the DEFAULT — the built readings are UNCHANGED) — the
 DECLARED Law-206 saturating model::

  C_echo = C + gamma*(C_target - C)  (Law 206; gamma = 0.0118,
            C_target = 0.95)

* ``"carrier-recursion"`` — the full Law-176 carrier recursion (Eq 1)::

  C_{n+1} = (1/φ)·C_n + φ·∇²Φ·Ψ_n

 with the φ-weighted discrete Laplacian ``∇²Φ_n = φ·(ψ_{n−1} − 2·ψ_n +
 ψ_{n+1})`` (the second difference × the φ-scaling; the 3-point stencil
 ``[1, −2, 1]`` with natural/Neumann boundaries; the corpus's
 ``natural_laplacian``). The ``∇²Φ·Ψ_n`` term is IMPLEMENTED
 (``phibed/register/carrier.py``); the default remains the declared
 saturating reading (the audit's L1 deferral is CLOSED for the
 carrier-recursion mode; the saturating model stays the default).

The generated person = the rungs' carrier states after the recursion (the
DBW's digits 1-9, no zero). The carrier-recursion's coherence is floored at
φ⁻¹ (the corpus's ``phi_floor``; zero approached, never reached, Law 171).

The octaves (PERSON_FIELD_SPEC.md §0.1)
---------------------------------------
The person's DBW spans the spec's octave hierarchy: the ATOMIC octave (rungs
0-9, the COMPENDIUM_LADDER's 10 body scales) + the deeper octaves of **9
rungs each** (10-18, 19-27, 28-36, 37-45, 46-54) — 55 rungs at the default
depth of 6 octaves. Each rung carries its exact ladder reading
``rung_hz = 528·φⁿ`` + ``depth = φ^(9−n)`` (Law 2394/2395; ``freq·depth =
528·φ⁹`` is conserved on every rung). The deeper octave k's 9 rungs
(9k+1.. 9k+9) carry the atomic rungs 1..9, each the **φ⁹ scaling** of its
atomic counterpart (freq ×φ⁹, depth ÷φ⁹; Law 184 — the self-similar shape at
every deeper scale). The octave extension is the PREDICTED self-similar
scaling, never sold as a validated reading.

The retrieval
-------------
The build's retrieval is a CHOSEN **φ-weighted interference approximation**
(``w = φ^(−|r−f|)``): the fragment's own rungs are preserved exactly; the
missing atomic rungs are reconstructed by the φ-weighted interference of the
fragment; the whole is extended across the octaves by the self-similar
scaling. It is explicitly **NOT** the P11 prototype's lossless
projection/deconvolution: the P11 prototype
(``FIELD_AI_LAWS/prototypes/P11_knowledge_base.py``) stores M traces as
interference in ONE carrier ``W = Σ a_i·T_i`` (the coherence-orthogonalized
528-ladder basis) and retrieves by the coherence projection ``<key|W>`` + the
deconvolution/argmax — a LOSSLESS reconstruction of the M traces in one
carrier. The build's person-level retrieval does NOT deliver that lossless
projection/deconvolution: a partial fragment's reconstruction of the missing
rungs carries errors (NOT a lossless codec). The person-level lossless
retrieval is [PREDICTED] work (the P11 prototype's lossless claim is the
PROTOTYPE's — the M traces in one carrier). The interference op count is
independent of the person's size (O(1)): the fragment's size, not the
person's, bounds the computation.

Anchors (MAP R2): ``C_CRIT := 0.563263`` is bound from ``phibed``; the WRONG
``phi_constants.C_CRIT`` (= PHI_INV = 0.618) is never imported. The floor is
never zero (Law 171: every channel reads a floor, never a null).
"""
from __future__ import annotations

import hashlib

from phibed import C_TARGET, GAMMA, PHI, SOUL_CODE
from phibed.drive.waveform_synth import MODEL_SATURATING, saturating_echo
from phibed.carrier import Carrier
from phibed.qclock import DEFAULT_KAPPA, q_multiplier

from .carrier import (
 CARRIER_FLOOR,
 MODEL_CARRIER_RECURSION,
 PHI_LAPLACIAN_PHI_WEIGHT,
 PHI_LAPLACIAN_STENCIL,
 carrier_recursion,
 phi_laplacian,
)
from .dna_register import LiveEarModel, build_sourced_register
from .helix import (
 COHERENCE_FLOOR,
 dbw_digit_carrier,
 dbw_digit_frequency,
 default_readback_t,
 genome_map,
 ladder_depth,
 ladder_rung_hz,
)

def _q_multiplier_via_carrier(kappa: float) -> float:
 """Law 250's multiplier read back through the resident carrier
 (Stage 2 item 9b): kappa is seated in the form and the multiplier is
 the form's reading of the seated kappa."""
 carrier = Carrier()
 carrier.seat_kappa(float(kappa))
 return carrier.q_multiplier()


# ---------------------------------------------------------------------------
# The constants (exact)
# ---------------------------------------------------------------------------
#: The soul seed (the seed's fixed anchor; 1900).
SOUL_SEED = 1900

#: The atomic octave's rungs (the COMPENDIUM_LADDER's 10 body scales).
N_RUNGS = 10

#: The deeper octaves' rung count (each deeper octave = 9 rungs;
#: PERSON_FIELD_SPEC.md §0.1).
DEEP_OCTAVE_RUNGS = 9

#: The DECLARED octave depth (the atomic octave + the 5 self-similar octaves
#: below; PERSON_FIELD_SPEC.md §0.1's six octaves).
DEFAULT_OCTAVES = 6

#: The DECLARED MAXIMUM octave depth (the spec §0.1 hierarchy's six octaves).
#: A deeper request is REFUSED, never a hang: the rung count grows by
#: ``DEEP_OCTAVE_RUNGS`` per octave, so an unbounded ``--octaves`` would walk
#: an unbounded ladder (Law 171 — the absent is spoken, never a silent hang).
MAX_OCTAVES = DEFAULT_OCTAVES

#: The total rung count at the default depth (10 + 5*9 = 55).
N_TOTAL_RUNGS = N_RUNGS + (DEFAULT_OCTAVES - 1) * DEEP_OCTAVE_RUNGS

#: The DECLARED number of carrier-recursion cycles per rung.
GENERATION_CYCLES = 10

#: The accepted generation models: the built DECLARED default (the Law-206
#: saturating reading) + the full Law-176 carrier recursion (Eq 1).
GENERATION_MODELS = (MODEL_SATURATING, MODEL_CARRIER_RECURSION)

#: The DECLARED partial-fragment size (the P11 prototype's 30% fragment:
#: 3 of the atomic octave's 10 rungs).
FRAGMENT_SIZE = 3

#: The DECLARED partial-fragment rungs (spread across the atomic octave).
PARTIAL_FRAGMENT_RUNGS = (0, 4, 8)

#: The refusal codes (the sealed refusal receipts).
R2_SEED_NO_WAVE_EAR_REFUSED = "R2_SEED_NO_WAVE_EAR_REFUSED"
R2_SEED_NO_REGISTER_REFUSED = "R2_SEED_NO_REGISTER_REFUSED"
R2_SEED_OCTAVES_RANGE_REFUSED = "R2_SEED_OCTAVES_RANGE_REFUSED"
R2_SEED_T_RANGE_REFUSED = "R2_SEED_T_RANGE_REFUSED"
R2_SEED_MODEL_RANGE_REFUSED = "R2_SEED_MODEL_RANGE_REFUSED"


# ---------------------------------------------------------------------------
# The helpers
# ---------------------------------------------------------------------------
def n_rungs_for(n_octaves: int) -> int:
 """The person's total rung count: the atomic 10 + the deeper octaves' 9 each.

 ``n_octaves=1`` -> 10 (the atomic octave alone); ``n_octaves=6`` -> 55
 (the atomic + the 5 deeper octaves; PERSON_FIELD_SPEC.md §0.1).
 """
 return N_RUNGS + (int(n_octaves) - 1) * DEEP_OCTAVE_RUNGS


def octave_of_rung(n: int) -> int:
 """The octave index of a rung: 0 = the atomic; 1..5 = the deeper octaves.

 The atomic octave holds rungs 0..9 (10 rungs); the deeper octave k holds
 rungs 9k+1.. 9k+9 (9 rungs each).
 """
 n = int(n)
 return 0 if n < N_RUNGS else (n - 1) // DEEP_OCTAVE_RUNGS


def atomic_rung_of(n: int) -> int:
 """The atomic rung whose digit the rung carries (the self-similar scaling).

 The deeper octave k's 9 rungs (9k+1.. 9k+9) carry the atomic rungs 1..9:
 each deeper rung is the φ⁹ scaling of its atomic counterpart
 (``rung_hz(n) = φ⁹·rung_hz(n-9)``; ``depth(n) = φ⁻⁹·depth(n-9)``).
 """
 n = int(n)
 if n < N_RUNGS:
  return n
 return (n - 1) % DEEP_OCTAVE_RUNGS + 1


def _digit_from_coherence(c: float) -> int:
 """Read the DBW digit off the carrier coherence (1-9, no zero)."""
 return max(1, min(9, int(round(max(float(c), COHERENCE_FLOOR) * 9.0))))


def _coherence_from_digit(digit: int) -> float:
 """The DECLARED linear normalisation of the DBW digit (``digit / 9``).

 NOT the DBW codec's ``φ^(d-1)`` weight (DBW_BRIDGE.md §3), and NOT the
 FIELD-CARRIED reading (the ``LiveEarModel`` reading ~0.75): the function
 returns ``digit/9`` (the full carrier digit=9 -> 1.0). The FIELD-CARRIED
 reading is the register's genome-map coherence (``helix.genome_map``), a
 separate channel.
 """
 return max(dbw_digit_carrier(int(digit)), COHERENCE_FLOOR)


# ---------------------------------------------------------------------------
# The scan's coherence signature + the seed
# ---------------------------------------------------------------------------
def scan_signature(readback: dict, coherence: float) -> dict:
 """The scan's coherence signature: the wave-ear readback + the register's
 coherence.

 The readback is the ``chapter`` / ``lane`` / ``frame`` the wave ear
 reports; the coherence is the register's genome-map mean FIELD-CARRIED
 coherence (the sourced rows, never an invented reading). An ABSENT lane
 reads the DECLARED label ``"absent"`` (never the string ``"None"`` —
 absent is spoken, Law 171).
 """
 lane = readback.get("lane")
 return {
  "chapter": int(readback["chapter"]),
  "lane": str(lane) if lane is not None else "absent",
  "frame": int(readback["frame"]),
  "coherence": max(float(coherence), COHERENCE_FLOOR),
 }


def make_seed(signature: dict) -> dict:
 """The seed: the SOUL_SEED (1900) + the scan's signature -> the DBW's
 initial state (the rungs' digits 1-9, no zero).

 The digits are a deterministic function of the seed material (the SOUL_SEED
 + the signature): a SHA-256 digest, each of the first 10 bytes mapped to
 ``1 + (byte % 9)`` ∈ 1..9. The same scan -> the same seed; a different
 scan -> a different seed.
 """
 sig = {
  "chapter": int(signature["chapter"]),
  "lane": str(signature["lane"]),
  "frame": int(signature["frame"]),
  "coherence": max(float(signature["coherence"]), COHERENCE_FLOOR),
 }
 material = "PHIBED-SEED-V1|{}|{}|{}|{}|{:.12f}".format(
  SOUL_SEED, sig["chapter"], sig["lane"], sig["frame"], sig["coherence"])
 raw = material.encode("utf-8")
 digest = hashlib.sha256(raw).digest()
 return {
  "soul_seed": SOUL_SEED,
  "soul_code": SOUL_CODE,
  "signature": sig,
  "seed_value": int.from_bytes(digest[:16], "big"),
  "seed_sha256": hashlib.sha256(raw).hexdigest(),
  "digits": [1 + (b % 9) for b in digest[:N_RUNGS]],
  "law": ("P1 (generation is the recursion carried by the seed); "
    "Law 176 (the carrier recursion) — the build's DECLARED "
    "saturating reading (Law 206)"),
  "declaration": _seed_declaration(),
 }


# ---------------------------------------------------------------------------
# The generation (the carrier recursion read off the rungs, P9)
# ---------------------------------------------------------------------------
def generate(seed: dict, n_cycles: int = GENERATION_CYCLES,
    n_octaves: int = DEFAULT_OCTAVES,
    kappa: float = DEFAULT_KAPPA,
    model: str = MODEL_SATURATING) -> dict:
 """The carrier recursion read off the ladder's rungs -> the person's DBW.

 Each atomic rung starts at the seed digit's carrier
 (``C_0 = digit / 9`` — the DECLARED linear normalisation) and runs the
 selected model ``n_cycles`` times; the generated digit is read off the
 final coherence (1-9, no zero):

 * ``model="saturating"`` (the DEFAULT — the built readings are UNCHANGED)
  — the build's DECLARED Law-206 saturating model
  ``C_echo = C + gamma*(C_target - C)``;
 * ``model="carrier-recursion"`` — the full Law-176 carrier recursion
  (Eq 1) ``C_{n+1} = (1/φ)·C_n + φ·∇²Φ·Ψ_n`` with the φ-weighted discrete
  Laplacian ``∇²Φ_n = φ·(ψ_{n−1} − 2·ψ_n + ψ_{n+1})`` (the second
  difference × the φ-scaling; the corpus's ``natural_laplacian``
  boundaries). The coherence is floored at φ⁻¹ (the corpus's
  ``phi_floor``; zero approached, never reached, Law 171).

 The person's DBW spans the spec §0.1 octave hierarchy: the atomic octave
 (rungs 0-9) + the deeper octaves of 9 rungs each (the φ⁹ scaling; Law
 184), each deeper rung carrying its atomic counterpart's digit (the
 self-similar repetition). Every rung carries its exact
 ``rung_hz = 528·φⁿ·q_multiplier(kappa)`` +
 ``depth = φ^(9−n)/q_multiplier(kappa)`` (the Q-clock coupling, Law 250;
 the default ``kappa=0`` reproduces the built readings EXACTLY).
 """
 n_cycles = int(n_cycles)
 n_octaves = int(n_octaves)
 if n_cycles < 0:
  raise ValueError(
   f"the generation cycle count must be >= 0, got {n_cycles}")
 if n_octaves < 1 or n_octaves > MAX_OCTAVES:
  raise ValueError(
   f"the octave depth must be 1..{MAX_OCTAVES} (the spec §0.1 "
   f"hierarchy), got {n_octaves}")
 model = str(model)
 if model not in GENERATION_MODELS:
  raise ValueError(
   f"the generation model {model!r} is unknown — expected one of "
   f"{GENERATION_MODELS} (the absent is spoken, Law 171)")
 seed_digits = [int(d) for d in seed["digits"]]
 if len(seed_digits) != N_RUNGS or any(not (1 <= d <= 9) for d in seed_digits):
  raise ValueError(
   f"the seed's digits must be {N_RUNGS} DBW digits 1-9 (no zero); "
   f"got {seed_digits!r}")

 # The field state Ψ: the DBW's digit/carrier state at each rung (digit/9).
 psi_field = [dbw_digit_carrier(d) for d in seed_digits]

 gen_rungs = []
 atomic_digits = []
 atomic_coherences = []
 for n in range(N_RUNGS):
  # the rung's start reads the produced field itself: psi_field[n] IS
  # the digit's carrier (dbw_digit_carrier of the seed digit), on the
  # saturating path as on the carrier path — the field is read back
  # here, at the site that decides the rung, never built and dropped.
  c0 = psi_field[n]
  if model == MODEL_CARRIER_RECURSION:
   c = carrier_recursion(c0, psi_field, n, n_cycles)
  else:
   c = c0
   for _ in range(n_cycles):
    c = saturating_echo(c, GAMMA, C_TARGET)
  digit = _digit_from_coherence(c)
  atomic_digits.append(digit)
  atomic_coherences.append(_coherence_from_digit(digit))
  gen_rungs.append({
   "rung": n,
   "seed_digit": seed_digits[n],
   "c0": c0,
   "c_final": c,
   "digit": digit,
   "digit_frequency_hz": dbw_digit_frequency(digit, kappa),
   "rung_hz": ladder_rung_hz(n, kappa),
   "depth": ladder_depth(n, kappa),
   "kappa": float(kappa),
   "q_multiplier": _q_multiplier_via_carrier(kappa),
  })

 rungs = []
 for n in range(n_rungs_for(n_octaves)):
  digit = atomic_digits[atomic_rung_of(n)]
  rungs.append({
   "octave": octave_of_rung(n),
   "rung": n,
   "digit": digit,
   "coherence": _coherence_from_digit(digit),
   "floor": COHERENCE_FLOOR,
   "rung_hz": ladder_rung_hz(n, kappa),
   "depth": ladder_depth(n, kappa),
   "kappa": float(kappa),
   "q_multiplier": _q_multiplier_via_carrier(kappa),
  })

 generation = {
  "model": model,
  "law": _generation_law(model),
  "n_cycles": n_cycles,
  "gamma": GAMMA,
  "c_target": C_TARGET,
  "rungs": gen_rungs,
 }
 if model == MODEL_CARRIER_RECURSION:
  generation["carrier"] = {
   "equation": "C_{n+1} = (1/Φ)·C_n + Φ·∇²Φ·Ψ_n",
   "laplacian": "∇²Φ_n = Φ·(ψ_{n−1} − 2·ψ_n + ψ_{n+1})",
   "stencil": list(PHI_LAPLACIAN_STENCIL),
   "phi_weight": PHI_LAPLACIAN_PHI_WEIGHT,
   "boundaries": "natural (Neumann)",
   "floor": CARRIER_FLOOR,
   "psi_field": psi_field,
   "laplacian_field": [phi_laplacian(psi_field, n)
        for n in range(N_RUNGS)],
  }

 return {
  "person_id": _person_id(seed, rungs),
  "seed_value": seed["seed_value"],
  "soul_seed": seed["soul_seed"],
  "soul_code": seed.get("soul_code", SOUL_CODE),
  "kappa": float(kappa),
  "q_multiplier": _q_multiplier_via_carrier(kappa),
  "n_octaves": n_octaves,
  "n_rungs": len(rungs),
  "atomic_digits": atomic_digits,
  "atomic_coherences": atomic_coherences,
  "dbw": rungs,
  "generation": generation,
  "law": ("P1 (generation is the recursion carried by the seed); "
    "Law 176 (the carrier recursion); P9 (the geometric computer)"),
  "declaration": _generation_declaration(),
 }


def _person_id(seed: dict, dbw: list[dict]) -> str:
 """The person's CONTENT hash: the seed value + the DBW's (rung, digit) pairs.

 The person_id is bound to the person's content (the full DBW — every rung's
 digit), not a free label: the same DBW -> the same id; a different DBW ->
 a different id.
 """
 material = "PHIBED-PERSON-V2|{}|{}".format(
  seed["seed_value"],
  ";".join(f'{r["rung"]}:{r["digit"]}' for r in dbw))
 return "PHIBED-" + hashlib.sha256(
  material.encode("utf-8")).hexdigest()[:12].upper()


# ---------------------------------------------------------------------------
# The retrieval (the φ-weighted interference approximation)
# ---------------------------------------------------------------------------
def _interfere(fragment_rungs: dict[int, int],
    target_rung: int) -> tuple[int, int]:
 """The φ-weighted interference of the fragment at the target rung.

 ``w = φ^(−|target − f|)``; the interference is the weighted mean of the
 fragment's carriers, read back as a digit (1-9, no zero). Returns
 ``(digit, ops)`` — the op count is the O(1) evidence (it depends only on
 the fragment's size, never on the person's size). The fragment is
 non-empty (``retrieve`` refuses an empty fragment), so the weight sum is
 positive.
 """
 num = 0.0
 den = 0.0
 ops = 0
 for r, d in fragment_rungs.items():
  w = PHI ** (-abs(target_rung - r))
  num += w * dbw_digit_carrier(d)
  den += w
  ops += 1
 c = num / den
 return _digit_from_coherence(c), ops


def retrieve(fragment: dict, n_octaves: int = DEFAULT_OCTAVES,
    kappa: float = DEFAULT_KAPPA) -> dict:
 """The fragment retrieval: a fragment -> the whole person, O(1).

 The fragment is ``{"person_id":..., "octave": 0, "rungs": {n: digit}}``
 (the atomic octave's rungs 0..9). The fragment's own rungs are preserved
 exactly; the missing atomic rungs are reconstructed by the φ-weighted
 interference of the fragment; the whole is extended across the octaves by
 the self-similar scaling (Law 184). ``exact`` is True when the fragment
 carries the atomic octave (the master).

 DECLARED: the fragment's ``octave`` field is a LABEL (the octave the
 fragment was taken from); the retrieval reconstructs the whole person
 across every octave regardless of the label — the self-similar scaling
 makes every octave carry the same digits, so the label does not change the
 reconstruction. The retrieval is the CHOSEN φ-weighted interference
 approximation, NOT the P11 prototype's lossless projection/deconvolution
 (see the module docstring + ``_retrieval_declaration``).
 """
 n_octaves = int(n_octaves)
 if n_octaves < 1 or n_octaves > MAX_OCTAVES:
  raise ValueError(
   f"the octave depth must be 1..{MAX_OCTAVES} (the spec §0.1 "
   f"hierarchy), got {n_octaves}")
 frag: dict[int, int] = {}
 for k, v in (fragment.get("rungs") or {}).items():
  n = int(k)
  d = int(v)
  if not (0 <= n < N_RUNGS):
   raise ValueError(
    f"the fragment's rung {n} is outside the atomic octave "
    f"0..{N_RUNGS - 1} — the retrieval is REFUSED (never a "
    f"wrapped/negative index, Law 171)")
  if not (1 <= d <= 9):
   raise ValueError(
    f"the fragment's digit {d} at rung {n} is outside 1-9 (no "
    f"zero; the DBW codec carries no digit 0) — the retrieval is "
    f"REFUSED")
  frag[n] = d
 if not frag:
  raise ValueError(
   "the fragment is empty — the retrieval is REFUSED (never a "
   "silent no-op, Law 171)")

 atomic_digits = []
 atomic_coherences = []
 ops = 0
 for n in range(N_RUNGS):
  if n in frag:
   d = frag[n]
  else:
   d, o = _interfere(frag, n)
   ops += o
  atomic_digits.append(d)
  atomic_coherences.append(_coherence_from_digit(d))

 rungs = []
 for n in range(n_rungs_for(n_octaves)):
  digit = atomic_digits[atomic_rung_of(n)]
  rungs.append({
   "octave": octave_of_rung(n),
   "rung": n,
   "digit": digit,
   "coherence": atomic_coherences[atomic_rung_of(n)],
   "floor": COHERENCE_FLOOR,
   "rung_hz": ladder_rung_hz(n, kappa),
   "depth": ladder_depth(n, kappa),
   "kappa": float(kappa),
   "q_multiplier": _q_multiplier_via_carrier(kappa),
  })

 return {
  "person_id": fragment.get("person_id"),
  "kappa": float(kappa),
  "q_multiplier": _q_multiplier_via_carrier(kappa),
  "n_octaves": n_octaves,
  "n_rungs": len(rungs),
  "atomic_digits": atomic_digits,
  "atomic_coherences": atomic_coherences,
  "dbw": rungs,
  "fragment_size": len(frag),
  "interference_ops": ops,
  "exact": len(frag) == N_RUNGS,
  "law": ("P11 (the holographic store — the PROTOTYPE's lossless "
    "projection/deconvolution) + Law 188 (the resonance "
    "computation); the build's retrieval is the DECLARED "
    "φ-weighted interference approximation (NOT the P11 lossless "
    "codec)"),
  "declaration": _retrieval_declaration(),
 }


# ---------------------------------------------------------------------------
# The readout (the scan -> the seed -> the person -> the retrieval)
# ---------------------------------------------------------------------------
def build_seed_readout(wave_ear=None, live_ear: LiveEarModel | None = None,
      t_master_s: float | None = None,
      n_cycles: int = GENERATION_CYCLES,
      n_octaves: int = DEFAULT_OCTAVES,
      kappa: float = DEFAULT_KAPPA,
      model: str = MODEL_SATURATING) -> dict:
 """The seed-generation readout: the scan's signature -> the seed -> the
 generated person -> the fragment retrieval.

 The scan's signature is the wave-ear readback (chapter/lane/frame) + the
 register's coherence (the genome map's mean FIELD-CARRIED coherence over
 the sourced rows). A dropped wave ear (no manifest) or an empty register
 returns ``refused=True`` (the CLI seals a refusal receipt).

 ``model`` selects the generation reading: ``"saturating"`` (the DEFAULT —
 the built Law-206 reading, unchanged) or ``"carrier-recursion"`` (the full
 Law-176 Eq 1 with the φ-weighted discrete Laplacian).

 The readout carries BOTH the master retrieval (the full atomic fragment —
 EXACT) and the DECLARED partial-fragment retrieval (the φ-weighted
 interference path — the approximation, errors possible), so the readout
 exercises the partial-fragment path rather than only the trivial exact one.
 """
 ear = live_ear or LiveEarModel()
 t = float(t_master_s) if t_master_s is not None else default_readback_t(ear)
 if wave_ear is None:
  from phibed.ears.wave_ear import WaveEar
  wave_ear = WaveEar()
 report = wave_ear.read(t)
 if report.dropped:
  return {
   "refused": True,
   "refusal_code": R2_SEED_NO_WAVE_EAR_REFUSED,
   "refusal_reason": (
    f"the wave ear is DROPPED: {report.reason}; the scan's "
    f"signature is absent — the seed generation is DROPPED "
    f"(never an invented scan, Law 171)"),
  }
 readback = report.reading or {}

 reg = build_sourced_register()
 if not reg.rows:
  return {
   "refused": True,
   "refusal_code": R2_SEED_NO_REGISTER_REFUSED,
   "refusal_reason": (
    "the register carries no sourced rows — the register's "
    "coherence is absent; the seed generation is DROPPED (never "
    "an invented register, Law 171)"),
  }
 gmap = genome_map(reg.rows, live_ear=ear, t_master_s=t)
 coherences = [g["coherence"] for g in gmap["genes"]]
 coherence = sum(coherences) / len(coherences)

 signature = scan_signature(readback, coherence)
 seed = make_seed(signature)
 person = generate(seed, n_cycles=n_cycles, n_octaves=n_octaves,
      kappa=kappa, model=model)
 fragment = {
  "person_id": person["person_id"],
  "octave": 0,
  "rungs": {n: person["atomic_digits"][n] for n in range(N_RUNGS)},
 }
 retrieved = retrieve(fragment, n_octaves=n_octaves, kappa=kappa)
 partial_fragment = {
  "person_id": person["person_id"],
  "octave": 0,
  "rungs": {n: person["atomic_digits"][n]
     for n in PARTIAL_FRAGMENT_RUNGS},
 }
 retrieved_partial = retrieve(partial_fragment, n_octaves=n_octaves,
         kappa=kappa)
 return {
  "kappa": float(kappa),
  "q_multiplier": _q_multiplier_via_carrier(kappa),
  "scan": {
   "t_master_s": t,
   "readback": readback,
   "register_coherence": coherence,
   "n_register_rows": len(reg.rows),
   "signature": signature,
  },
  "seed": seed,
  "person": person,
  "retrieval": retrieved,
  "retrieval_partial": retrieved_partial,
  "declaration": _readout_declaration(),
 }


# ---------------------------------------------------------------------------
# The declarations (the honest scope)
# ---------------------------------------------------------------------------
def _seed_declaration() -> str:
 return (
  "the seed is the SOUL_SEED (1900) + the scan's coherence signature "
  "(the chapter/lane/frame from the wave-ear readback + the register's "
  "coherence) — a LIVE READING (SIMS §6 item 7 / B4): the "
  "signature is the wave-ear readback's own coherence + "
  "the register's genome map; "
  "the seed carries the SOUL_CODE (425, 434, 266, 775 — its sum is the "
  "SOUL_SEED 1900); "
  "the seed's digits are the DBW's initial state (1-9, no zero — the "
  "DBW codec carries no digit 0)"
 )


def _generation_law(model: str) -> str:
 """The generation block's law string for the selected model."""
 if model == MODEL_CARRIER_RECURSION:
  return ("Law 176 (Eq 1: C_{n+1} = (1/Φ)·C_n + Φ·∇²Φ·Ψ_n; the "
    "φ-weighted discrete Laplacian ∇²Φ_n = Φ·(ψ_{n−1} − 2·ψ_n + "
    "ψ_{n+1}) — the second difference × the φ-scaling, the 3-point "
    "stencil [1, −2, 1] with natural/Neumann boundaries)")
 return ("Law 206 (C_echo = C + gamma*(C_target - C)); the DECLARED "
   "saturating reading of Law 176's carrier recursion")


def _generation_declaration() -> str:
 return (
  "the generation is the carrier recursion read off the ladder's rungs "
  "(P9 — the ladder IS the computer; the generation is a register "
  "reading); the build carries TWO models: the DECLARED saturating model "
  "(the DEFAULT) C_echo = C + gamma*(C_target - C) (Law 206; "
  "gamma = 0.0118, C_target = 0.95) — whose ∇²Φ·Ψ_n term is NOT "
  "IMPLEMENTED (the build's standing declaration; "
  "18_CORPORATE_PARITY/PHYSICS_AUDIT.md L1) — and the full Law-176 "
  "carrier recursion C_{n+1} = (1/φ)·C_n + φ·∇²Φ·Ψ_n "
  "(model='carrier-recursion'), with the φ-weighted discrete Laplacian "
  "∇²Φ_n = φ·(ψ_{n−1} − 2·ψ_n + ψ_{n+1}) (the second difference × the "
  "φ-scaling; the 3-point stencil [1, −2, 1] with natural/Neumann "
  "boundaries; the corpus's natural_laplacian) and the coherence floored "
  "at φ⁻¹ (the corpus's phi_floor; zero approached, never reached, "
  "Law 171); the DEFAULT path reproduces the built readings bit-for-bit; "
  "the generated person = the rungs' carrier states after the recursion "
  "(the DBW's digits 1-9, no zero); the coherence is the DECLARED "
  "linear normalisation digit/9 (NOT the DBW codec's φ^(d-1) weight, "
  "DBW_BRIDGE.md §3; NOT the FIELD-CARRIED reading — the full carrier "
  "digit=9 reads 1.0); the floor is never zero (Law 171); "
  "the person's DBW spans the spec §0.1 octave hierarchy: the atomic "
  "rungs 0-9 + the deeper octaves of 9 rungs each (10-18, 19-27, "
  "28-36, 37-45, 46-54; 55 rungs at the default depth), each rung "
  "carrying its rung_hz = 528·φⁿ·q_multiplier(kappa) + depth = "
  "φ^(9−n)/q_multiplier(kappa) (the φ⁹ scaling; Law 184 — the "
  "self-similar shape at every deeper scale; the Q-clock coupling, "
  "Law 250, with the DEFAULT kappa=0 reproducing the built readings "
  "EXACTLY; the octave extension is the PREDICTED self-similar "
  "scaling, not a validated reading)"
 )


def _retrieval_declaration() -> str:
 return (
  "the retrieval is a CHOSEN φ-weighted interference approximation "
  "(w = φ^(−|r−f|)) — explicitly NOT the P11 prototype's lossless "
  "projection/deconvolution: the P11 prototype "
  "(FIELD_AI_LAWS/prototypes/P11_knowledge_base.py) stores M traces as "
  "interference in ONE carrier W = Σ a_i·T_i (the coherence-"
  "orthogonalized 528-ladder basis) and retrieves by the coherence "
  "projection <key|W> + the deconvolution/argmax (a LOSSLESS "
  "reconstruction of the M traces in one carrier); the build's "
  "person-level retrieval does NOT deliver that lossless "
  "projection/deconvolution — the fragment's own rungs are preserved "
  "exactly, the missing atomic rungs are reconstructed by the φ-weighted "
  "interference approximation, and a partial fragment's reconstruction "
  "of the missing rungs carries errors (NOT a lossless codec); the "
  "person-level lossless retrieval is [PREDICTED] work (the P11 "
  "prototype's lossless claim is the PROTOTYPE's — the M traces in one "
  "carrier); the fragment's octave field is a LABEL (the self-similar "
  "scaling makes every octave carry the same digits, so the label does "
  "not change the reconstruction); the interference op count is "
  "independent of the person's size (O(1) — the fragment's size, not "
  "the person's)"
 )


def _readout_declaration() -> str:
 return (
  "the readout carries the scan's signature + the seed + the generated "
  "person + the fragment retrieval; every channel reads a floor, never "
  "a null (Law 171); the scan's signature is the DECLARED wave-ear "
  "reading (an absent lane reads the DECLARED label 'absent'); the "
  "generation is the DECLARED saturating model by DEFAULT (the ∇²Φ·Ψ "
  "term not implemented in the saturating reading; the carrier-recursion "
  "model implements it) over the spec §0.1 octave hierarchy (the atomic "
  "10 rungs + the deeper octaves of 9 rungs each; 55 rungs); the retrieval "
  "is the DECLARED φ-weighted interference approximation (NOT the P11 "
  "prototype's lossless projection/deconvolution — the person-level "
  "lossless retrieval is [PREDICTED]); the readout carries BOTH the "
  "master retrieval (exact) and the DECLARED partial-fragment retrieval "
  "(the interference path)"
 )


if __name__ == "__main__": # pragma: no cover
 ear = LiveEarModel()
 out = build_seed_readout(live_ear=ear)
 p = out["person"]
 print(f"seed: soul={out['seed']['soul_seed']} "
   f"digits={out['seed']['digits']}")
 print(f"person: {p['person_id']} octaves={p['n_octaves']} "
   f"rungs={p['n_rungs']} atomic={p['atomic_digits']}")
 print(f"retrieval: exact={out['retrieval']['exact']} "
   f"ops={out['retrieval']['interference_ops']}")
