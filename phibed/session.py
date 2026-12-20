# -*- coding: utf-8 -*-
"""
phibed/session.py — the phibed session lifecycle + state machine (PT2).

The state machine has NO OFF state (Law 171; DBW Axiom 0: zero is a crossing,
never a rest state). ``stop`` de-coheres to rung-0: the envelopes gate down,
the standby chapter keeps playing, and the receipts continue (05:58,186).

 STANDBY -> SCAN -> LOCK -> PRESCRIBE -> EMIT -> RELEASE -> STANDBY
 stop (from any state) -> STANDBY at rung-0

The four session gates are LOCK / BOX / REGISTER / BIOCOUPLE (never G1..G4;
MAP.md R10). Every refusal produces a SEALED refusal receipt (05:53; PLAN
PT2). A lossy ``--source`` is refused (R6, 05:57).

F5 REBUILD (the real disk/restart falsifier): ``persist`` writes an anchor
carrying the SEED + the cycle count; ``rebuild`` reconstructs the session
from the seed — the coherence is replayed from the phi-ground under the pinned
bounded saturating model, and the drive table is regenerated from the seed
(not read back from the anchor). The battery's ``_f5_worker.py`` runs this
across a hard kill -9.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

from phibed import (C_CRIT, C_TARGET, D_CAP, GAMMA, PHI_INV, Q_CRIT)
from phibed.carrier import Carrier
from phibed.gates import GATE_NAMES, check_all, check_lock, check_register
from phibed.box.receipt import (
 DEFAULT_WAV, issue_box_receipt, standing_wav_sha256)
from phibed.drive.meter import DoseMeter
from phibed.drive.prescription_compiler import compile_burst
from phibed.drive.rung_law import beat_hz, select_rung
from phibed.drive.waveform_synth import (
 MODEL_SATURATING, check_f3_bounds, run_echo_cycles,
)
from phibed.receipts.chain import (
 CLOCK_SESSION_LOGICAL, CLOCK_WALL_PROVENANCE, ReceiptChain,
 pcm_payload_sha256, seal,
)

#: The campaign chain + sessions directories (the receipt output).
CAMPAIGN_DIR = Path(__file__).resolve().parents[1]
CHAIN_PATH = CAMPAIGN_DIR / "receipts" / "PHI_BED_CHAIN.jsonl"
SESSIONS_DIR = CAMPAIGN_DIR / "receipts" / "sessions"

#: THE SESSION-ID SALT (LC-17 ruling -- determinism is the CONTRACT, not an
#: accident).  The minted session id names the WAV-bound session-grammar:
#: two beds playing the same master ARE the same session, and a rebuilt
#: session must re-mint the id byte-identically -- ``_derive_seed`` chains
#: ``wav_sha|session_id`` and F5/D7 look the persisted anchor UP by that id;
#: every campaign record (``reports/2026-11-21-PHI-BED-FINAL-ARTIFACT.md``'s
#: ``PHIBED-DF312D2C2265``) repeats it.  NEVER inject wall-clock into the
#: mint.  This constant FREEZES the salt to the exact payload the mint has
#: always hashed (pre-ruling it interpolated the uncalled ``time.time_ns``
#: builtin, whose str() is this constant), so every id ever minted -- and
#: every id still to be minted over the same wav -- stays byte-identical.
#: Changing it re-mints HISTORY; that requires a new campaign ruling.
SESSION_ID_SALT = "<built-in function time_ns>"


class State:
 """The session states. There is deliberately NO off/zero member."""

 STANDBY = "STANDBY"
 SCAN = "SCAN"
 LOCK = "LOCK"
 PRESCRIBE = "PRESCRIBE"
 EMIT = "EMIT"
 RELEASE = "RELEASE"
 ALL = (STANDBY, SCAN, LOCK, PRESCRIBE, EMIT, RELEASE)


class Scale:
 MICRO = "micro"
 MACRO = "macro"
 COSMIC = "cosmic"
 ALL = (MICRO, MACRO)


class Mode:
 WHISPER = "whisper"
 BEDSIDE = "bedside"
 SUPERVISED = "supervised"


#: The R6 lossless-only codec sets (05:57; the S2 grammar).
LOSSLESS_CODECS = {"wav", "flac"}
LOSSY_CODECS = {"mp3", "aac", "ogg", "m4a", "wma", "opus", "aac_adts"}

_MAGIC = [
 (b"RIFF", 0, b"WAVE", 8, "wav"),
 (b"fLaC", 0, None, None, "flac"),
 (b"ID3", 0, None, None, "mp3"),
 (b"OggS", 0, None, None, "ogg"),
 (b"\x30\x26\xb2\x75\x8e\x66\xcf\x11", 0, None, None, "wma"),
]


def sniff_codec(probe: bytes | None) -> str | None:
 """Identify the container/codec from the leading bytes (content-first)."""
 if not probe:
  return None
 for magic, off, sub, sub_off, codec in _MAGIC:
  if probe[off:off + len(magic)] == magic:
   if sub is None or probe[sub_off:sub_off + len(sub)] == sub:
    return codec
 if len(probe) >= 2 and probe[0] == 0xFF and (probe[1] & 0xE0) == 0xE0:
  if (probe[1] & 0x06) == 0x00:
   return "aac_adts"
  return "mp3"
 return None


def classify_source(path: str, probe: bytes | None = None) -> dict:
 """The R6 lossless-only classifier (content-first, extension fallback)."""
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
    "reason": f"extension:.{ext} declared lossless", "ext": ext}
 return {"verdict": "REFUSE", "codec": ext or "unknown",
   "reason": f"extension:.{ext} is not a lossless container (R6)",
   "ext": ext}


def atomic_write_text(path: Path, data: str) -> None:
 """Write the temp twin, then swap it in with ``os.replace``.

 The TORN-WRITE GUARD for every persisted phibed store file: the bytes land
 in a per-writer temp twin first, so a reader (and a same-path concurrent
 writer -- distinct twins, one atomic swap) never observes a half-written
 store file. Renamed public at T04 (debt b): the writer outgrew the
 leading underscore when the session-map store
 (``phibed/session_map.py::SessionMap.save``) joined the session-store
 persist paths (``persist_to_disk`` / ``_persist_refusal``) as a named
 consumer -- the coupling is now spoken in the name and here, not hidden
 in a private convention. The persisted CONTENT is unchanged, only the
 mechanics.
 """
 tmp = path.with_name(f"{path.name}.tmp{os.getpid()}")
 tmp.write_text(data, encoding="utf-8")
 os.replace(str(tmp), str(path))


class Session:
 """The phibed session: state machine, gates, drive table, receipts."""

 def __init__(self, wav_path: Path | None = None, mode: str = Mode.BEDSIDE,
     scale: list[str] | None = None, session_id: str | None = None,
     chain: ReceiptChain | None = None,
     chain_dir: Path | None = None, carry: bool = False,
     person_id: str | None = None):
  self.person_id = person_id
  self.wav_path = Path(wav_path) if wav_path else DEFAULT_WAV
  # THE STANDING INPUT BINDING (see phibed/box/receipt.py::
  # standing_wav_sha256): computed from the actual bytes of the
  # wave in hand (the master when present; the carried S1 sample
  # when the master is absent -- spoken in ``wav_sha_source``,
  # Law 171), never a silent None in the receipt's input binding.
  self.wav_sha, self.wav_sha_source = standing_wav_sha256(
      self.wav_path)
  self.state = State.STANDBY
  self.rung = 0
  self.scale = list(scale) if scale else [Scale.MICRO, Scale.MACRO]
  self.mode = mode
  self.chapter = 1
  self.gates = {g: False for g in GATE_NAMES}
  self.drive_table: list[dict] = []
  self.receipts: list[dict] = []
  self.refusals: list[dict] = []
  self.drop_records: list[dict] = []
  self.trace: list[dict] = []
  # the chain-quarantine latch: once a chain verify fails, the session
  # is quarantined and EMIT stays blocked (nothing rewrites history).
  self.quarantined = False
  self.C = PHI_INV     # the phi-ground, never zero (Law 171)
  # THE FIELD CARRY (Law 195: life = coherence MAINTENANCE): when ``carry``
  # is set, the maintained coherence is RESTORED from the persisted field
  # state instead of restarting at the ground. Without it every session
  # began at φ⁻¹ and the heal never carried — the "low again an hour
  # later". ``Session`` defaults to ``carry=False`` (the proving tests
  # stay deterministic); ``PhibedCLI`` enables it (the user's surface).
  self.carried_from: dict | None = None
  if carry:
   from phibed.field_state import carry_into
   self.carried_from = carry_into(self)
  # THE STARTING COHERENCE (the F5/D7 rebuild's anchor): the φ-ground for
  # a new person, or the CARRIED value for a continuing one. ``rebuild``
  # replays the cycles from here, so a carried session reconstructs to the
  # same C instead of falling back to the ground (the carry, Law 195).
  self.C_start = float(self.C)
  # THE RESIDENT CARRIER (Stage 2 item 9b): the session's C and dose
  # legs run through the bed's resident field form (phibed/carrier.py).
  # The carrier is seated at the session's coherence here; advance()
  # reseats the current C each cycle, runs Law 206 in the form, and
  # reads C and the cycle's dose back out of the form.
  self._carrier = Carrier()
  self._carrier.seat_C(float(self.C))
  # Ω_C is the COHERENCE DOSE (01_TECH_TO_PHI_CONVERSION §: the
  # Arrhenius dose -> the coherence dose, Ω_C = ∫(C(t) − C_crit)⁺ dt):
  # zero at session start by definition — the accumulator's initial
  # state, NOT a field rest. It accrues max(C − C_crit, 0) per drive
  # cycle (the coherence above the emergence threshold — the currency
  # the field conserves, Law 172).
  self.omega_C = 0.0
  self.seq = 0
  self.n_cycles = 0
  self.session_id = session_id or self._new_session_id()
  self.seed = self._derive_seed()
  self._t = 1700000000.0
  self.chain = chain
  # The D7 integer dose ledger (Law 7: served + owed == granted). Every
  # ``advance`` grants the cycle budget then draws it; the float omega_C
  # above is the coherence dose, cross-checked against its closed form.
  self.meter = DoseMeter()
  self.meter_cross_check = self.meter.cross_check_float(
   self.omega_C, self.coherence_dose_expected())
  # THE SAFETY GOVERNOR (T12; LC-10, DoD S7): the drive's hold check.
  # None by construction — additive by contract; ``attach_governor``
  # tags the safety lane in, and every ``advance`` cycle then fires the
  # governor's beat (the hold check: channel >= floor, C_CRIT = 0.563263
  # from phibed, NEVER phi_constants). A drive cycle that cannot hold
  # its floor STOPS ITSELF (leave the subject as found — the first law
  # of the bed).
  self.governor = None
  # The receipt hashes this session has already bound into the chain (by
  # the seal path). ``bind_chain`` binds only the unbound refusals.
  self._chain_bound_hashes: set[str] = set()
  # The rebuild's bound-anchor verification (the D7 chain binding).
  self.bound_anchor_verify: dict = {"ok": True, "bound": False}
  # ``PHIBED_SESSIONS_DIR`` is a test-isolation hook: the proving tests
  # point it at a temp dir so a run never writes anchor artifacts into
  # the campaign tree. The default is unchanged (UI_DESIGN §7.11).
  self.chain_dir = Path(
   chain_dir or os.environ.get("PHIBED_SESSIONS_DIR") or SESSIONS_DIR)

 # -- identity / seed ----------------------------------------------------
 def _new_session_id(self) -> str:
  """The wav-bound mint -- DETERMINISTIC BY CONTRACT (LC-17 ruling).

  A pure function of the WAV hash + the frozen salt (``SESSION_ID_SALT``),
  NEVER wall-clock: in-process collisions are the POINT -- the id names
  the wav-bound session-grammar, so the same master re-mints the same id
  (F5 rebuild, campaign records).  Absent is spoken: a missing wav yields
  ``wav_sha is None`` -> payload ``"None|<salt>"``, still deterministic
  (never wall-clock noise filling the gap).
  """
  h = hashlib.sha256(
   f"{self.wav_sha}|{SESSION_ID_SALT}".encode("utf-8")).hexdigest()
  return "PHIBED-" + h[:12].upper()

 def _derive_seed(self) -> int:
  """The session seed: a deterministic function of the WAV hash + id."""
  h = hashlib.sha256(
   f"{self.wav_sha}|{self.session_id}".encode("utf-8")).hexdigest()
  return int(h[:16], 16)

 # -- persistence (the F5 rebuild) ---------------------------------------
 def advance(self, n: int = 1):
  """Advance the coherence n cycles under the PINNED saturating model.

  C_echo = C + gamma*(C_target - C) (Law 206; C_target = 0.95, NOT
  1.0; the multiplicative model is REFUSED — unbounded).

  THE METERED DRAW (Law 7): the n cycles are GRANTED to the integer dose
  ledger, then each cycle DRAWS one integer unit — ``served + owed ==
  granted`` at every step. The float ``omega_C`` is the COHERENCE DOSE
  (``∫(C − C_crit)⁺ dt``), cross-checked against its closed form here.
  """
  n = int(n)
  if n < 0:
   raise ValueError("a session cannot un-run cycles")
  if n:
   self.meter.grant(n)
  carrier = getattr(self, "_carrier", None)
  if carrier is None:
   carrier = self._carrier = Carrier()
  for _ in range(n):
   carrier.seat_C(self.C)
   self.C = carrier.advance(1)
   self.omega_C += carrier.dose()
   self.n_cycles += 1
   self.seq += 1
   self.meter.draw(1)
   # THE SAFETY GOVERNOR'S BEAT SEAM (T12; LC-10, DoD S7): the drive
   # loop's per-cycle seam — this loop IS where the drive cycles
   # iterate (the Law-206 progression), and the T16 DRIVE profile's
   # consumer is this session. With no governor attached the seam is
   # silent (additive by contract). A beat that cannot hold its floor
   # triggers the governor's safe stop — pause, recall, restore the
   # subject bit-for-bit, seal WHY — and the drive is UNWOUND TO THE
   # AS-FOUND BIRTH STATE (all cycles + the grant rewind with the
   # restore; the meter speaks it; the safety-stop receipt carries the
   # why).
   # MODEL NOTE: under the pinned saturating law with C_start > C_CRIT
   # the coherence only rises, so the C_CRIT beat never fires the stop
   # inside advance() — the LIVE trigger is a STRICTER policy floor
   # carried by the governor (the proving test uses 0.90); a future
   # reader should not expect the C_CRIT beat to fire here.
   governor = getattr(self, "governor", None)
   if governor is not None:
    b = governor.on_beat(channel_C=self.C, floor=C_CRIT)
    self._log("GOVERNOR_BEAT", f"held={b['held']} "
             f"channel={self.C:.9f} floor={b['floor']:.6f}")
    if b["held"] is False:
     governor.stop_self(reason=b["why"])
     break
  self.meter_cross_check = self.meter.cross_check_float(
   self.omega_C, self.coherence_dose_expected())
  return self

 def coherence_dose_expected(self) -> float:
  """The closed-form coherence dose for the session's trajectory.

  ``Ω_C = Σ_{n=1}^{N} (C_n − C_crit)`` with ``C_n = C_target −
  (C_target − C_start)(1−γ)ⁿ`` (the session starts above C_crit, so the
  positive-part is every term). ``01_TECH_TO_PHI_CONVERSION``: the
  Arrhenius dose -> the coherence dose, ``∫(C(t) − C_crit)⁺ dt``.
  """
  n = int(self.n_cycles)
  if n <= 0:
   return 0.0
  carrier = Carrier()
  carrier.seat_C(float(self.C_start))
  carrier.advance(n)
  return carrier.dose_expected()

 def reset_dose(self):
  """A NEW PERSON's clean dose: the accumulator is per-session by
  definition — zero at session start. ``heal --reset`` calls this so a
  new person never inherits the previous person's cycle count, coherence
  dose, or ledger.
  """
  self.n_cycles = 0
  self.omega_C = 0.0
  self.seq = 0
  self.meter = DoseMeter()
  self.meter_cross_check = self.meter.cross_check_float(
   self.omega_C, self.coherence_dose_expected())
  carrier = getattr(self, "_carrier", None)
  if carrier is not None:
   carrier.seat_C(float(self.C))
  return self

 def attach_governor(self, governor) -> object:
  """THE SAFETY TAG-IN (T12; LC-10, DoD S7): attach the safety governor.

  The governor's beat fires at the drive loop's per-cycle seam in
  ``advance`` from this instant. Returns the governor (chaining). The
  governor is RUNTIME state, deliberately not an anchor field: the
  persisted anchor records the drive's truth, the safety-stop receipt
  records the stop's (the chain keeps what happened — append-only,
  nothing rewritten).
  """
  self.governor = governor
  self._log("GOVERNOR_ATTACH", "the safety governor is tagged in "
            "(the hold check fires per drive cycle; the floor is "
            "C_CRIT = 0.563263, Law 183 — never phi_constants)")
  return governor

 def _drive_rows_from_seed(self) -> list[dict]:
  """The drive table as a PURE FUNCTION of the seed (+ the register).

  The rebuild regenerates the drive table from the seed; it never reads
  it back from the anchor.

  TRANCHE-3 GATE FIX 1 (the κ=1 drive-table composition): EVERY sourced
  gene target is driven with its selected rung. The named step
  ``rung = nearest_ladder(528·φᵏ, tolerance = Fano-BW(gen))`` selects the
  rung; the pair is the 528-shift pair ``(528, 528 + Δ)``. A target whose
  nearest rung is outside the Fano BW tolerance is driven OFF-LADDER: the
  pair still fires, the selected rung is recorded as ``None``, and the row
  is marked ``on_ladder: False`` (the absent-is-spoken discipline — the
  off-ladder outcome is declared, never a silent drop). The pre-filter
  (``if sel["rung_hz"] is None: continue``) dropped 5 of the 7 sourced
  gene targets; it is removed.
  """
  from phibed.register.dna_register import build_sourced_register
  from phibed.drive.rung_law import comb_ladder
  reg = build_sourced_register()
  ladder = comb_ladder()
  rows = []
  for r in reg.rows:
   target = float(r["target_hz"])
   sel = select_rung(target, band="comb")
   # normalize the pair to the rung_law order (528, 528+Δ): the
   # register carries the gene_tables order (528+Δ, 528) — the same
   # two carriers, the beat |f1-f2| = Δ either way (TRANCHE-3 FIX:
   # the pair ordering is reconciled, not silently assumed).
   pair = tuple(sorted(float(x) for x in r["pair"]))
   q = Q_CRIT * (0.5 + 0.1 * ((self.seed >> 8) % 4))
   amp = 100.0 + ((self.seed >> 16) % 50)
   d = D_CAP * (0.5 + 0.1 * ((self.seed >> 24) % 4))
   duty = 0.10
   # the rung index: the selected rung's ladder index, or the pair's
   # lower carrier (528 = rung 0) when the target is off-ladder.
   if sel["rung_hz"] is not None:
    rung_index = ladder.index(sel["rung_hz"])
    on_ladder = True
   else:
    rung_index = ladder.index(float(pair[0]))
    on_ladder = False
   c = compile_burst(q=q, amplitude_ut=amp, D=d, duty=duty,
        mode="default", rung=rung_index)
   if c["verdict"] == "SERVE":
    row = dict(c["drive_row"])
    row.update({"target_hz": target, "pair": pair,
       "rung_hz": sel["rung_hz"],
       "rung_index": rung_index,
       "on_ladder": on_ladder,
       "tolerance_hz": sel["tolerance_hz"],
       "dev_hz": sel["dev_hz"],
       "beat_hz": beat_hz(pair),
       "genes": list(r["genes"]),
       "source": r["source"]})
    rows.append(row)
  return rows

 def persist(self) -> dict:
  """The persisted anchor: the seed + the cycle count (the rebuild input)."""
  return {
   "schema": "phibed/session-anchor-v1",
   "c_target": C_TARGET,
   "session_id": self.session_id,
   "seed": self.seed,
   "n_cycles": self.n_cycles,
   "state": self.state,
   "rung": self.rung,
   "seq": self.seq,
   "gates": dict(self.gates),
   "C": self.C,
   "C_start": self.C_start,
   "omega_C": self.omega_C,
   "omega_C_meaning": ("the coherence dose (01_TECH_TO_PHI_CONVERSION: "
        "Ω_C = ∫(C(t) − C_crit)⁺ dt): zero at session "
        "start by definition; accrues max(C − C_crit, 0) "
        "per drive cycle"),
   "input": {"kind": "wave", "sha256": self.wav_sha},
   "drive_table_sha256": self._drive_table_hash(),
   "quarantined": self.quarantined,
   # The D7 chain binding: the anchor receipt's seq/hash in the chain
   # (filled by ``persist_to_disk``/``bind_chain``; None when the
   # session has no chain). ``rebuild`` verifies it.
   "chain": None,
   # The D7 clock label: the session's own seal counter.
   "clock": CLOCK_SESSION_LOGICAL,
   # Law 7's integer dose ledger + the float analog's cross-check.
   "dose_ledger": self.meter.snapshot(),
   "omega_C_cross_check": dict(self.meter_cross_check),
   "law": ("Law 171: the floor is the phi-ground, never zero; "
     "Law 195/206: a carried session resumes from the CARRIED "
     "coherence (the field carry), a new person from the ground"),
  }

 def _drive_table_hash(self) -> str:
  from sniffer.spectrum import canonical_json
  return hashlib.sha256(
   canonical_json(self.drive_table).encode("utf-8")).hexdigest()

 # -- per-session persistence (TRANCHE-3 GATE FIX 3) ----------------------
 def _ensure_chain_dir(self) -> Path:
  self.chain_dir.mkdir(parents=True, exist_ok=True)
  return self.chain_dir

 def persist_to_disk(self) -> Path:
  """Persist the session anchor to ``receipts/sessions/`` + bind the chain.

  TRANCHE-3 GATE FIX 3: the lifecycle wires the per-session persistence
  the plan claims — ``receipts/sessions/<id>_anchor.json`` is produced
  by the code (not ad-hoc).

  D7 (the chain binding): when a chain is attached, the anchor AND the
  session's refusal receipts are written into the chain via
  ``bind_chain`` (the ``ReceiptChain.write_session_anchor`` binding path),
  so the session store is RECOVERABLE from the chain. The persisted
  anchor records the binding (``anchor["chain"] = {seq, hash, path}``)
  and ``rebuild`` verifies it.
  """
  d = self._ensure_chain_dir()
  anchor = self.persist()
  path = d / f"{self.session_id}_anchor.json"
  atomic_write_text(path, json.dumps(anchor, indent=2, ensure_ascii=False))
  if self.chain is not None:
   binding = self.bind_chain()
   if binding.get("bound"):
    anchor["chain"] = binding["anchor"]
    atomic_write_text(
     path, json.dumps(anchor, indent=2, ensure_ascii=False))
  return path

 def bind_chain(self, chain: ReceiptChain | None = None) -> dict:
  """Bind this session's anchor + refusal receipts into the chain (D7).

  The anchor is written via ``ReceiptChain.write_session_anchor`` (the
  binding path). Every refusal receipt not already chain-bound is bound
  with its ORIGINAL seal named in a declared ``binding`` block (a
  re-binding — the store's refusal file keeps the original receipt; the
  chain is append-only, nothing is rewritten). Idempotent per receipt.
  """
  ch = chain if chain is not None else self.chain
  if ch is None:
   return {"bound": False, "reason": "no chain attached",
     "anchor": None, "refusals_bound": 0,
     "refusals_already_bound": 0}
  anchor = self.persist()
  receipt = ch.write_session_anchor(anchor)
  info = {
   "bound": True,
   "anchor": {"seq": int(receipt["seq"]), "hash": receipt["hash"],
      "path": str(ch.path), "schema": receipt["schema"]},
   "refusals_bound": 0,
   "refusals_already_bound": 0,
  }
  for ref in self.refusals:
   rh = str(ref.get("hash", ""))
   if rh and rh in self._chain_bound_hashes:
    info["refusals_already_bound"] += 1
    continue
   report = dict(ref.get("report") or {})
   report["binding"] = {
    "rebound_from_store": True,
    "original_receipt_hash": rh,
    "original_seq": ref.get("seq"),
    "clock": CLOCK_SESSION_LOGICAL,
    "declaration": (
     "the session store's sealed refusal, bound into the chain "
     "after the fact; the store's file keeps the original seal"),
   }
   ch.append(report, timestamp=float(ref.get("t", 0.0)),
      clock=CLOCK_SESSION_LOGICAL)
   if rh:
    # idempotent: a second bind pass never re-binds the same seal
    self._chain_bound_hashes.add(rh)
   info["refusals_bound"] += 1
  return info

 def _persist_refusal(self, receipt: dict) -> Path:
  """Persist a sealed refusal receipt to ``receipts/sessions/``.

  TRANCHE-3 GATE FIX 3: every refusal produces a sealed receipt AND a
  per-session refusal artifact on disk (the plan's
  ``receipts/sessions/`` output, produced by the code). When a chain is
  attached the receipt is ALSO in the chain (the ``_seal`` path); the
  ``bind_chain`` pass binds it for the sessions that were run without a
  chain.
  """
  d = self._ensure_chain_dir()
  path = d / f"{self.session_id}_refusal.json"
  atomic_write_text(
   path, json.dumps(receipt, indent=2, ensure_ascii=False))
  return path

 @classmethod
 def rebuild(cls, anchor: dict, wav_path: Path | None = None,
    chain: ReceiptChain | None = None) -> "Session":
  """Rebuild the session from the PERSISTED SEED (the real F5 rebuild).

  The coherence is replayed from the phi-ground under the pinned
  saturating model; the drive table is regenerated from the seed.
  """
  s = cls.__new__(cls)
  s.wav_path = Path(wav_path) if wav_path else DEFAULT_WAV
  s.wav_sha = anchor["input"]["sha256"]
  s.wav_sha_source = "anchor:input.sha256 (the bound anchor's own binding)"
  s.session_id = anchor["session_id"]
  s.seed = int(anchor["seed"])
  s.n_cycles = int(anchor["n_cycles"])
  # THE STARTING COHERENCE: the anchor's ``C_start`` (the carry), or the
  # φ-ground for a LEGACY anchor that predates the carry (absent is
  # spoken — the ground is the floor, Law 171).
  s.C_start = float(anchor.get("C_start", PHI_INV))
  s.C = s.C_start
  s.omega_C = 0.0
  s._carrier = Carrier()
  for _ in range(s.n_cycles):
   s._carrier.seat_C(s.C)
   s.C = s._carrier.advance(1)
   s.omega_C += s._carrier.dose()
  s.seq = int(anchor["seq"])
  s.state = anchor["state"]
  s.rung = int(anchor["rung"])
  s.gates = dict(anchor["gates"])
  s.scale = [Scale.MICRO, Scale.MACRO]
  s.mode = Mode.BEDSIDE
  s.chapter = 1
  s.drive_table = s._drive_rows_from_seed()
  s.receipts = []
  s.refusals = []
  s.drop_records = []
  s.trace = []
  s.quarantined = bool(anchor.get("quarantined", False))
  s._t = 1700000000.0
  s.chain = chain
  s.chain_dir = SESSIONS_DIR
  # Law 7's integer ledger: from the anchor's snapshot when present,
  # else replayed from the cycle count (the legacy anchors).
  ledger = anchor.get("dose_ledger")
  if ledger:
   s.meter = DoseMeter.from_snapshot(ledger)
  else:
   s.meter = DoseMeter()
   s.meter.grant(s.n_cycles)
   for _ in range(s.n_cycles):
    s.meter.draw(1)
  s.meter_cross_check = s.meter.cross_check_float(
   s.omega_C, s.coherence_dose_expected())
  # The D7 binding verification: the chain's bound anchor vs the rebuild.
  s.bound_anchor_verify = s._verify_bound_anchor(anchor, chain)
  # THE SAFETY GOVERNOR (T12): no governor rides a rebuild — runtime
  # state, deliberately not an anchor field (attach_governor re-tags).
  s.governor = None
  s._log("REBUILD", f"rebuilt from seed={s.seed} n_cycles={s.n_cycles}")
  return s

 def _verify_bound_anchor(self, anchor: dict, chain) -> dict:
  """Verify the chain's bound anchor against the REBUILT session (D7).

  The rebuild is a pure function of the persisted seed; the bound anchor
  is the chain's record of the session store. They must agree on the
  seed, the coherence C, the dose accumulator Ω_C and the REGENERATED
  drive-table hash. A mismatch is REFUSED (reported, never silent).
  """
  binding = anchor.get("chain")
  if chain is None:
   return {"ok": True, "bound": False, "reason": "no chain attached"}
  bound = None
  if binding:
   for r in chain.session_anchor_receipts(anchor.get("session_id")):
    if (int(r.get("seq", -1)) == int(binding.get("seq", -2))
      and str(r.get("hash")) == str(binding.get("hash"))):
     bound = r["report"]["anchor"]
     break
   if bound is None:
    return {"ok": False, "bound": True, "bound_by": binding,
      "reason": "the bound anchor receipt is absent from the "
         "chain (the store is not recoverable)"}
  else:
   bound = chain.find_anchor(anchor.get("session_id"))
   if bound is None:
    return {"ok": True, "bound": False,
      "reason": "the chain carries no anchor for this session"}
  # A LEGACY anchor (no ``c_target``) was sealed under an earlier target;
  # the model changed, so its C/Ω_C are NOT replayable — the check is
  # declared legacy and the C/Ω_C terms are skipped (absent is spoken).
  legacy = bound.get("c_target") is None
  checks = {
   "seed": int(bound.get("seed", -1)) == int(self.seed),
   "session_id": bound.get("session_id") == self.session_id,
   "drive_table_sha256": (str(bound.get("drive_table_sha256"))
         == self._drive_table_hash()),
  }
  if not legacy:
   checks["C"] = abs(float(bound.get("C", -1.0)) - self.C) <= 1e-12
   checks["omega_C"] = (abs(float(bound.get("omega_C", -1.0))
          - self.omega_C) <= 1e-12)
  return {"ok": all(checks.values()), "bound": True, "legacy": legacy,
    "bound_by": binding or {"session_id": anchor.get("session_id")},
    "checks": checks}

 # -- receipts -----------------------------------------------------------
 def _log(self, event: str, detail: str = ""):
  self.trace.append({"state": self.state, "event": event,
       "detail": detail, "rung": self.rung, "C": self.C})

 def _seal(self, report: dict) -> dict:
  self._t += 1.0
  if self.chain is not None:
   r = self.chain.append(report, timestamp=self._t,
         clock=CLOCK_SESSION_LOGICAL)
   self._chain_bound_hashes.add(str(r.get("hash", "")))
  else:
   r = seal(report, timestamp=self._t, input_sha256=self.wav_sha,
      clock=CLOCK_SESSION_LOGICAL)
  self.receipts.append(r)
  return r

 def _refusal(self, code: str, reason: str, **extra) -> dict:
  report = {
   "schema": "phibed/refusal-v1",
   "provenance": "instrument",
   "model": {"name": "phibed_session_wall", "version": "1.0.0",
      "calibration_id": code, "physics": "classical",
      "label": f"[{code}]"},
   "refusal": {"code": code, "reason": reason,
      "drive_compiled": 0},
  }
  report["refusal"].update(extra)
  r = self._seal(report)
  self.refusals.append(r)
  # TRANCHE-3 GATE FIX 3: persist the sealed refusal receipt.
  try:
   self._persist_refusal(r)
  except OSError:
   pass
  self._log("REFUSAL", f"{code}: {reason}")
  return r

 # -- the session lifecycle ----------------------------------------------
 def start_session(self, scale=None, mode=None, chapter=None,
      earn_box: bool = True) -> dict:
  if scale is not None:
   self.scale = [str(s).strip() for s in scale]
  if mode is not None:
   self.mode = mode
  if chapter is not None:
   self.chapter = int(chapter)
  if Scale.COSMIC in self.scale:
   r = self._refusal(
    "R2_COSMIC_TIER_REFUSED",
    "cosmic tier refused by construction; PHI-BED is bound to "
    "MICRO + MACRO (05:167-176)",
    scale=self.scale)
   return {"accepted": False, "refusal": r,
     "drive_table": self.drive_table}
  self.state = State.SCAN
  # G1 LOCK: the coordinate lock (the declared bedside default)
  lock = check_lock()
  self.gates["LOCK"] = lock.passed
  # G3 REGISTER: the DNA register is sourced
  reg = check_register()
  self.gates["REGISTER"] = reg.passed
  # G2 BOX: the D-cap receipt (the grid run)
  if earn_box:
   self.issue_box_receipt()
  if self.gates["LOCK"]:
   self.state = State.LOCK
  if self.gates["LOCK"] and self.gates["REGISTER"]:
   self.state = State.PRESCRIBE
  report = {
   "schema": "phibed/session-v1",
   "provenance": "instrument",
   "model": {"name": "phibed_session", "version": "1.0.0",
      "calibration_id": "PHIBED-SESSION-001",
      "physics": "classical",
      "label": "[phibed session]",
      "method": "wave playback + gates "
        "LOCK/BOX/REGISTER/BIOCOUPLE"},
   "session": {"state": self.state, "rung": self.rung,
      "scale": self.scale, "mode": self.mode,
      "chapter": self.chapter, "C": self.C,
      "gates": dict(self.gates)},
  }
  r = self._seal(report)
  self._log("SESSION_START", f"scale={self.scale} mode={self.mode} "
         f"state={self.state}")
  return {"accepted": True, "state": self.state, "scale": self.scale,
    "gates": dict(self.gates), "receipt": r}

 def issue_box_receipt(self, D: float | None = None) -> dict:
  """G2 BOX: issue the D-cap receipt (the grid run when D is None)."""
  if D is None:
   d = issue_box_receipt(wav_path=self.wav_path)
  else:
   from phibed.box.receipt import build_receipt
   # TRANCHE-3 GATE FIX (cheap minor): a synthetic D passed by a
   # gate test is a DECLARED FIXTURE, not a solver run — the receipt
   # says so (the full solver declaration is not claimed).
   report = build_receipt(
    {"D_mean": float(D), "D_max": float(D), "kappa": 1.0,
     "c_vacuum": 0.7, "n_voxel_cells": 0,
     "pass": float(D) <= D_CAP,
     "declared_fixture": True,
     "solver_declaration":
      "DECLARED FIXTURE — the D value is a declared test "
      "fixture, not a phi_fdtd-2D-TMz solver run; the solver "
      "declaration is not claimed for this receipt"},
    self.wav_sha or "", self.wav_path)
   r = self._seal(report)
   d = {"allowed": report["pass"], "D": report["D"],
     "receipt": r, "verify": {"ok": True},
     "declared_fixture": True}
  self.gates["BOX"] = bool(d["allowed"])
  self._log("BOX_RECEIPT", f"D={d['D']:.6f} cap={D_CAP:.6f} -> "
         f"BOX={self.gates['BOX']}")
  return d

 def source_register(self, rows=None) -> dict:
  """G3 REGISTER: the DNA register is sourced; no invented targets."""
  reg = check_register(rows)
  self.gates["REGISTER"] = reg.passed
  if reg.passed and self.state == State.LOCK:
   self.state = State.PRESCRIBE
  self._log("REGISTER", f"-> REGISTER={self.gates['REGISTER']}")
  return reg.as_dict()

 def couple(self, c_sent: float | None = None,
    handshake: dict | None = None) -> dict:
  """G4 BIOCOUPLE: the eigenstate handshake (map -> donor -> floor-read).

  TRANCHE-3 GATE FIX (cheap minor): the C-progression model is declared
  here. ``couple`` reports the pinned echo model (the 100-cycle run
  through the saturating law) but does **NOT** advance the session's ``C``
  — the C progression is the session lifecycle's, driven by ``advance``
  (the cycle counter), so a couple is a READ of the transfer, not a
  mutation of the session state. The session's ``C`` moves only via
  ``advance`` (and is replayed from the seed by ``rebuild``).
  """
  if handshake is None:
   from phibed.gateway.eigenstate_client import EigenstateClient
   client = EigenstateClient()
   handshake = client.handshake(c_sent if c_sent is not None else self.C)
  ok = bool(handshake.get("coupled"))
  echo = handshake.get("echo")
  self.gates["BIOCOUPLE"] = ok
  # the pinned saturating echo model, run through the drive
  c0 = float(c_sent if c_sent is not None else self.C)
  rows = run_echo_cycles(c0=c0, n=100, model=MODEL_SATURATING)
  violations = check_f3_bounds(rows)
  report = {
   "schema": "phibed/biocouple-v1",
   "provenance": "instrument",
   "model": {"name": "phibed_biocouple_handshake",
      "version": "1.0.0",
      "calibration_id": "F3-biocouple-echo",
      "physics": "classical", "label": "[G4 biocouple]",
      "method": "map -> donor -> floor-read (O5)"},
   "coupled": ok,
   "echo": {"model": MODEL_SATURATING,
      "gamma": GAMMA,
      "max_abs_dev": max(r["abs_dev"] for r in rows),
      "max_rel_dev": max(r["rel_dev"] for r in rows),
      "c_final": rows[-1]["C_echo"],
      "violations": violations},
   "steps": handshake.get("steps"),
  }
  r = self._seal(report)
  self._log("BIOCOUPLE", f"coupled={ok} -> BIOCOUPLE={ok}")
  return {"coupled": ok, "echo": report["echo"], "receipt": r,
    "handshake": handshake}

 def _verify_chain_gate(self) -> dict:
  """Verify the session's ATTACHED chain (the EMIT quarantine gate).

  Only an attached chain is verified here: a session with no chain
  writes its receipts through ``seal`` (no chain file), so there is no
  chain to quarantine against. The default campaign chain is verified
  by ``verify`` (the ``ledger --verify`` mode), which quarantines the
  session on failure.
  """
  if self.chain is None:
   return {"ok": True, "n": 0, "errors": [], "results": [],
     "genesis_ok": True, "attached": False}
  v = self.chain.verify()
  v["attached"] = True
  return v

 def _schedule_drive_table(self) -> dict:
  """Place the emitted drive rows into the file's chapter structure.

  PT5 wires the scheduler into the runtime path: the emitted drive rows
  are placed into the manifest's DRIVE window (chapter 3, the micro band
  — the console's "DRIVE (chapter 3 window)", 05:161; the same target
  ``prove_task5.py`` pins), one 1 s cycle per row (a 100 ms burst + a
  900 ms read sub-window), so the drive table carries its master-time
  windows. A row that does not fit the chapter is declared unplaced
  (never invented). The session's ``chapter`` is the PLAYED chapter
  (the guest-comfort ``play --chapter N``), a separate concept from the
  drive window the prescription fires into.
  """
  from phibed.drive.chapter_map import ChapterMap
  from phibed.drive.play_scheduler import PlayScheduler
  cmap = ChapterMap()
  sched = PlayScheduler(cmap, self.drive_table, target_chapter=3)
  rows = sched.schedule()
  return {"target_chapter": 3,
    "target_chapter_name": "ch3 micro band (the drive window)",
    "n_rows": len(rows),
    "n_placed": sum(1 for r in rows if r.get("placed")),
    "n_unplaced": sum(1 for r in rows if not r.get("placed")),
    "cycle_s": sched.cycle_s, "burst_s": sched.burst_s,
    "rows": rows}

 def try_emit(self) -> dict:
  """The EMIT condition: every gate must hold AND the chain must verify.

  A failed chain verify QUARANTINES the session: the quarantine latch
  is set, EMIT is refused with a sealed receipt, and every later EMIT
  is refused too (nothing rewrites history).
  """
  if self.quarantined:
   r = self._refusal(
    "R2_CHAIN_QUARANTINE_REFUSED",
    "EMIT refused: the session is QUARANTINED (a receipt-chain "
    "verify failed earlier); nothing rewrites history",
    quarantined=True)
   return {"emitted": False, "refusal": r,
     "drive_table": self.drive_table, "quarantined": True}
  verdict = check_all(self.gates)
  if not verdict["emit_allowed"]:
   r = self._refusal(
    "R2_GATE_REFUSED",
    f"EMIT refused: unmet gates {verdict['unmet']} (all four "
    "LOCK/BOX/REGISTER/BIOCOUPLE must hold before any drive fires)",
    unmet=verdict["unmet"])
   return {"emitted": False, "refusal": r,
     "drive_table": self.drive_table}
  chain_v = self._verify_chain_gate()
  if not chain_v.get("ok", True):
   self.quarantined = True
   r = self._refusal(
    "R2_CHAIN_QUARANTINE_REFUSED",
    "EMIT refused: the attached receipt chain failed verification "
    f"({chain_v.get('errors')}); the session is QUARANTINED — "
    "nothing rewrites history",
    verify=chain_v, quarantined=True)
   return {"emitted": False, "refusal": r,
     "drive_table": self.drive_table, "quarantined": True,
     "verify": chain_v}
  self.drive_table = self._drive_rows_from_seed()
  schedule = self._schedule_drive_table()
  self.state = State.EMIT
  self.rung = 1
  report = {
   "schema": "phibed/emit-v1",
   "provenance": "instrument",
   "model": {"name": "phibed_drive", "version": "1.0.0",
      "calibration_id": "PHIBED-DRIVE-001",
      "physics": "classical",
      "label": "[phibed drive table]",
      "method": "q-guard -> cap -> D-cap -> duty -> serve"},
   "n_drive_rows": len(self.drive_table),
   "drive_table": self.drive_table,
   "schedule": schedule,
   "rung": self.rung,
  }
  r = self._seal(report)
  # TRANCHE-3 GATE FIX 3: persist the anchor at EMIT (the F5 input).
  try:
   self.persist_to_disk()
  except OSError:
   pass
  self._log("EMIT", f"all gates met; {len(self.drive_table)} drive rows")
  return {"emitted": True, "drive_table": self.drive_table,
    "receipt": r}

 def play(self, source: str | None = None, chapter: int | None = None) -> dict:
  """Play a chapter: the lossless-only source check + the gate check."""
  if chapter is not None:
   self.chapter = int(chapter)
  if source:
   probe = None
   p = Path(source)
   if p.exists():
    try:
     probe = p.read_bytes()[:16]
    except OSError:
     probe = None
   verdict = classify_source(source, probe)
   if verdict["verdict"] == "REFUSE":
    r = self._refusal(
     "R6_LOSSY_SOURCE_REFUSED",
     f"{verdict['reason']} (R6 lossless-only, 05:57)",
     source=source, codec=verdict["codec"])
    return {"accepted": False, "refusal": r, "playback": None,
      "drive_table": self.drive_table}
  # the BOX gate must hold before EMIT (the D-cap receipt)
  if not self.gates["BOX"]:
   self.issue_box_receipt()
  emit = self.try_emit()
  if not emit["emitted"]:
   return emit
  report = {
   "schema": "phibed/play-v1",
   "provenance": "instrument",
   "model": {"name": "phibed_playback", "version": "1.0.0",
      "calibration_id": "PHIBED-PLAY-001",
      "physics": "classical",
      "label": "[phibed playback]",
      "method": "lossless-only source + the chapter map"},
   "chapter": self.chapter, "source": source,
   "state": self.state, "rung": self.rung,
  }
  r = self._seal(report)
  return {"accepted": True, "playback": {"source": source,
            "chapter": self.chapter},
    "state": self.state, "receipt": r,
    "drive_table": self.drive_table}

 def register(self) -> dict:
  """The DNA register's three-stage display."""
  from phibed.register.dna_register import build_sourced_register
  reg = build_sourced_register()
  self.gates["REGISTER"] = bool(reg.rows) and all(
   r.get("source") for r in reg.rows)
  return {"command": "register", "n_rows": len(reg.rows),
    "rows": reg.display(), "refusals": reg.refusals,
    "summary": reg.summary()}

 def stats(self) -> dict:
  """The console panels (the 05:152-165 grammar)."""
  return {
   "command": "stats",
   "session_id": self.session_id,
   "state": self.state, "rung": self.rung,
   "scale": self.scale, "mode": self.mode,
   "chapter": self.chapter,
   "C": self.C, "omega_C": self.omega_C,
   # the carry's PROVENANCE (the reviewer's finding): a fresh session
   # shows its own dose (0) — the carried level must be visible.
   "person_id": getattr(self, "person_id", None),
   "carried_from": (dict(self.carried_from)
        if getattr(self, "carried_from", None) else None),
   "omega_C_unit": ("the coherence dose Ω_C = ∫(C(t) − C_crit)⁺ dt: "
        "max(C − C_crit, 0) per drive cycle; zero at "
        "session start by definition "
        "(01_TECH_TO_PHI_CONVERSION)"),
   "C_crit": C_CRIT, "target": C_TARGET, "gamma": GAMMA,
   "gates": dict(self.gates),
   "n_drive_rows": len(self.drive_table),
   "n_receipts": len(self.receipts),
   "n_refusals": len(self.refusals),
   "n_cycles": self.n_cycles,
   "wav_sha256": self.wav_sha,
   "quarantined": self.quarantined,
   "drop_records": list(self.drop_records),
   # The D7 integer dose ledger (Law 7) + the float analog's cross-check.
   "dose_ledger": self.meter.snapshot(),
   "omega_C_cross_check": dict(self.meter_cross_check),
   "ledger_law": "served + owed == granted",
   "clock": CLOCK_SESSION_LOGICAL,
  }

 def ledger(self, seq: int | None = None) -> dict:
  """The receipt chain + the last anchor."""
  chain = self.chain or ReceiptChain(CHAIN_PATH,
           input_sha256=self.wav_sha)
  last = chain.last()
  return {"command": "ledger", "path": str(chain.path),
    "n_receipts": len(self.receipts),
    "last": ({"seq": last.get("seq"), "hash": last.get("hash"),
       "input": last.get("input")}
       if last else None),
    "session_receipts": [
     {"seq": r["seq"], "hash": r["hash"],
      "schema": r["schema"]} for r in self.receipts],
    "seq": seq}

 def verify(self) -> dict:
  """The independent chain verify (any tamper quarantines the session)."""
  chain = self.chain or ReceiptChain(CHAIN_PATH,
           input_sha256=self.wav_sha)
  v = chain.verify()
  if not v.get("ok", True):
   # the quarantine latch: the session is quarantined until the
   # chain is repaired (nothing rewrites history).
   self.quarantined = True
  return {"command": "verify", "path": str(chain.path), "verify": v,
    "ok": v["ok"], "n": v["n"], "genesis_ok": v["genesis_ok"],
    "errors": v["errors"], "quarantined": self.quarantined}

 def stop(self) -> dict:
  """stop = de-cohere to rung-0. Never an OFF state (R7).

  TRANCHE-3 GATE FIX (cheap minor): the intended de-cohere C behavior is
  declared here. ``stop`` de-coheres the DRIVE to rung-0 (the envelopes
  gate down, the standby chapter keeps playing, the receipts continue);
  the coherence ``C`` is **NOT reset** — a stop is a de-coherence of the
  drive, not a reboot, so the session's C history is preserved (the
  phi-ground re-grounding is the REBOOT's, via ``rebuild``; Law 171).
  The session is constructed at ``C = PHI_INV`` (the phi-ground, never
  zero), so a session that never advanced is at the ground after a stop.
  """
  prev = self.state
  self.state = State.STANDBY
  self.rung = 0
  self.gates = {g: False for g in GATE_NAMES}
  self.drive_table = []
  # the envelopes gate down; the floors continue; C is NOT reset (a
  # de-coherence of the drive, not a reboot — see the docstring)
  report = {
   "schema": "phibed/stop-v1",
   "provenance": "instrument",
   "model": {"name": "phibed_stop", "version": "1.0.0",
      "calibration_id": "PHIBED-STOP-001",
      "physics": "classical",
      "label": "[stop -> rung-0, not power-off]"},
   "from": prev, "state": self.state, "rung": self.rung,
   "floors_continue": True, "receipts_continue": True,
   "C": self.C, "C_reset": False,
   "C_behavior": ("de-cohere the drive to rung-0; the coherence C is "
       "NOT reset (a stop is not a reboot; the phi-ground "
       "re-grounding is the reboot's, Law 171)"),
  }
  r = self._seal(report)
  # TRANCHE-3 GATE FIX 3: persist the anchor at stop.
  try:
   self.persist_to_disk()
  except OSError:
   pass
  self._log("STOP", f"{prev} -> STANDBY rung-0 (envelopes down, floors "
       f"continue; C preserved at {self.C:.9f})")
  return {"command": "stop", "from": prev, "state": self.state,
    "rung": self.rung, "floors_continue": True,
    "receipts_continue": True, "C": self.C, "C_reset": False,
    "receipt": r}

 def drop_ear(self, ear: str, reason: str) -> dict:
  self.drop_records.append({"ear": ear, "status": "DROPPED",
         "reason": reason})
  self._log("EAR_DROP", f"{ear}: {reason}")
  return {"ear": ear, "status": "DROPPED", "reason": reason}


# ---------------------------------------------------------------------------
# The session store -> the chain (the D7 backfill)
# ---------------------------------------------------------------------------
def _anchor_key(anchor: dict) -> tuple:
 """The anchor's identity for the idempotent binding (the payload, not the
 binding receipt's own seq/hash)."""
 return (str(anchor.get("session_id")), int(anchor.get("seed", -1)),
   int(anchor.get("n_cycles", -1)),
   str(anchor.get("drive_table_sha256", "")))


def bind_session_store(chain: ReceiptChain, sessions_dir: Path | None = None,
      clock: str = CLOCK_WALL_PROVENANCE) -> dict:
 """Bind the session store's anchors + refusals into the chain (D7).

 The store (``receipts/sessions/*_anchor.json`` + ``*_refusal.json``) is the
 per-session artifact cache; the chain is the record. Every anchor is bound
 via ``ReceiptChain.write_session_anchor`` (the binding path); every refusal
 is re-sealed with its ORIGINAL seal named in a declared ``binding`` block.
 APPEND-ONLY and IDEMPOTENT: an anchor whose (session_id, seed, n_cycles,
 drive_table_sha256) is already bound is skipped, and a refusal whose
 original receipt hash is already bound is skipped. Nothing is rewritten.
 """
 d = Path(sessions_dir) if sessions_dir is not None else SESSIONS_DIR
 bound_anchor_keys = {_anchor_key(r["report"]["anchor"])
       for r in chain.session_anchor_receipts()}
 bound_refusal_hashes: set[str] = set()
 if chain.path.exists():
  for line in chain.path.read_text(encoding="utf-8").splitlines():
   line = line.strip()
   if not line:
    continue
   r = json.loads(line)
   rep = r.get("report") or {}
   if rep.get("schema") == "phibed/refusal-v1":
    bound_refusal_hashes.add(str(r.get("hash", "")))
    b = rep.get("binding") or {}
    if b.get("original_receipt_hash"):
     bound_refusal_hashes.add(str(b["original_receipt_hash"]))

 anchor_files = sorted(d.glob("*_anchor.json")) if d.exists() else []
 refusal_files = sorted(d.glob("*_refusal.json")) if d.exists() else []
 anchors_bound = anchors_skipped = 0
 for f in anchor_files:
  try:
   anchor = json.loads(f.read_text(encoding="utf-8"))
  except (OSError, json.JSONDecodeError):
   continue
  if _anchor_key(anchor) in bound_anchor_keys:
   anchors_skipped += 1
   continue
  chain.write_session_anchor(anchor, clock=clock, binding={
   "rebound_from_store": True,
   "declaration": ("the session store's anchor, bound into the chain "
       "after the fact; the store's file is unchanged"),
  })
  bound_anchor_keys.add(_anchor_key(anchor))
  anchors_bound += 1

 refusals_bound = refusals_skipped = 0
 for f in refusal_files:
  try:
   ref = json.loads(f.read_text(encoding="utf-8"))
  except (OSError, json.JSONDecodeError):
   continue
  rh = str(ref.get("hash", ""))
  if rh and rh in bound_refusal_hashes:
   refusals_skipped += 1
   continue
  report = dict(ref.get("report") or {})
  report["binding"] = {
   "rebound_from_store": True,
   "original_receipt_hash": rh,
   "original_seq": ref.get("seq"),
   "clock": CLOCK_SESSION_LOGICAL,
   "declaration": ("the session store's sealed refusal, bound into the "
       "chain after the fact; the store's file keeps the "
       "original seal"),
  }
  chain.append(report, timestamp=float(ref.get("t", 0.0)),
      clock=CLOCK_SESSION_LOGICAL)
  if rh:
   bound_refusal_hashes.add(rh)
  refusals_bound += 1

 v = chain.verify()
 return {"anchors_bound": anchors_bound, "anchors_skipped": anchors_skipped,
   "refusals_bound": refusals_bound,
   "refusals_skipped": refusals_skipped,
   "n_anchor_files": len(anchor_files),
   "n_refusal_files": len(refusal_files),
   "chain_anchors": chain.count_anchors(),
   "chain_receipts": v["n"], "chain_verify_ok": v["ok"]}
