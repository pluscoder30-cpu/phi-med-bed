# -*- coding: utf-8 -*-
"""
phibed/campaign.py — the MANIFEST-DERIVED campaign surfaces (the P0 fix).

The senior audit (A/B/C) found that the CLI's command surface had drifted from
``gen/PHI_ONE_MANIFEST.md`` / ``.json``: the campaign's declared structure (the
chapter map, the L/R lane split, the comb + its invariant, the 528-shift gene
pairs, the Fano BW tolerance, the duty gate + the read-window floor drone, the
two-layer codec architecture, the declared derivations, the anchors) was
reachable only by reading the manifest by hand. This module is the single
adapter that turns those declared blocks into the command surfaces the CLI
dispatches; it never re-declares a number.

 chapters the 5 chapters + the weights + the golden point + the climax
 lanes  the L/R lane split VERBATIM (never the flattened carrier set)
 comb  the 528·φᵏ ladder + the invariant (readouts._comb_ladder)
 pairs  the 528-shift gene pairs
 fano  the Fano BW (5 %) + the per-target tolerance_hz (the drive table)
 duty  the duty gate + the read-window floor drone
 codec  the two-layer codec architecture (the classical carrier + DBW)
 derive the declared derivations (+ ``--verify``: the manifest's hashes)
 anchors the manifest's anchors + the phibed bindings (C_CRIT/D_CAP/...)

Every function returns a dict carrying its ``source`` (the manifest block it
reads) and its ``law``/``doctrine`` — the honesty discipline: a number is never
printed without the block that declares it. The constants are the build's
corrected anchors (``phibed.PHI`` / ``C_CRIT`` / ``D_CAP`` / ``Q_CRIT`` /
``C_TARGET`` / ``GAMMA`` / ``F_BASE``); the floor is φ⁻¹, never zero (Law 171).
"""
from __future__ import annotations

import tempfile
from pathlib import Path

from phibed import (
 C_CRIT, C_TARGET, D_CAP, F_BASE, GAMMA, PHI, PHI_INV, Q_CRIT,
)
from phibed.readouts import _comb_ladder, _floor_drone, _manifest

#: The campaign root + the wave directory (the manifest's declared files).
_CAMPAIGN = Path(__file__).resolve().parents[1]
WAVE_DIR = _CAMPAIGN / "wave"

#: The declared derivation alias -> (the manifest's key, the generator function).
_DERIVATIONS = {
 "48k": ("48k_roomlane", "derive_48k_roomlane"),
 "30min": ("30min_sleep", "derive_30min_sleep"),
}

#: The verdict palette (the honesty invariant) — every code defined in
#: hardware terms: the bed is the instrument, the model calibrates the field,
#: it never simulates the device.
#:  [VERIFIED]   the loader / the proving test read the file this session.
#:  [REAL]       a real sensor or dataset feature read this session.
#:  [PREDICTED]  a falsifiable claim, not yet run.
#:  [DECLARED]   the declared law, map, or constant (the work's standing).
#:  [MEASURED]   the instrument's readback of the field: measured, and sealed
#:                in the receipt chain — the model calibrates the field, never
#:                the device. The verdict on a run.
#:  [RECORDED]   the run / result is recorded (the declared synthetic
#:                recorder, the rehearsal loopback row).
#:  [SEALED]     the receipt-chain seal on the artifact.
#:  [READBACK]   the instrument readback surface (the display's paint).
#:  [CALIBRATED] the calibration proper, never the device.
#:  [ABSENT]     the channel is absent, spoken, never invented.
#:
#: The four house codes a declaration carries are the tuple below; the bare
#: lane siblings ([REAL]/[ABSENT]) and the prose marks ([RECORDED]/[SEALED]/
#: [READBACK]/[CALIBRATED]) ride where their sentence calls for them.
VERDICT_CODES = ("[VERIFIED]", "[PREDICTED]", "[DECLARED]", "[MEASURED]")


# ---------------------------------------------------------------------------
# The chapter map
# ---------------------------------------------------------------------------
def chapters() -> dict:
 """The manifest's chapter map: the 5 chapters + the weights + the golden
 point + the climax event (05 §3: normalized φ⁻ᵏ, ch1 = k4 … ch5 = k0).

 The boundaries are read from the manifest (the generator's declared map);
 ``ChapterMap.validate`` re-checks them against the exact φ⁻ᵏ weights and
 the 6.1/9.9/16.0/25.9/42.0 % table.
 """
 from phibed.drive.chapter_map import ChapterMap

 man = _manifest()
 cmap = man.get("chapter_map", {}) or {}
 cm = ChapterMap()
 return {
  "command": "chapters",
  "source": "gen/PHI_ONE_MANIFEST.json :: chapter_map",
  "duration_min": cmap.get("duration_min"),
  "weights_exact": cmap.get("weights_exact"),
  "weights_percent_1dp": cmap.get("weights_percent_1dp"),
  "weights_rounded_sum_pct": cmap.get("weights_rounded_sum_pct"),
  "chapters": cmap.get("chapters") or cm.chapters,
  "golden_point_min": cmap.get("golden_point_min"),
  "golden_point_chapter": cmap.get("golden_point_chapter"),
  "climax_event": cmap.get("climax_event"),
  "law": "05 §3 (normalized phi^-k, ch1 = k4... ch5 = k0)",
  "validation": cm.validate(),
 }


# ---------------------------------------------------------------------------
# The lanes (VERBATIM — never the flattened carrier set)
# ---------------------------------------------------------------------------
def lanes() -> dict:
 """The L/R lane split VERBATIM from the manifest.

 L (room-field): the 6 gene-pair carriers + the 11 Schumann macro loops
 (7.83·φⁿ) + the AM staircase. R (contact/bone): the 10 528·φᵏ carriers +
 the ladder invariant 40,134.946166 Hz + the static AM ladder. The block is
 returned as the manifest declares it — the two lanes are never flattened
 into one carrier set.
 """
 man = _manifest()
 return {
  "command": "lanes",
  "source": "gen/PHI_ONE_MANIFEST.json :: lanes",
  "lanes": man.get("lanes", {}),
  "lane_keys": list((man.get("lanes") or {}).keys()),
  "verbatim": True,
  "law": "Law 2394/2395 (the geometric 528·phi^k ladder)",
  "note": ("the L/R lane split VERBATIM from the manifest (the room-field "
     "gene pairs + the Schumann loops | the contact/bone ladder + "
     "the invariant) — NOT the flattened carrier set"),
 }


# ---------------------------------------------------------------------------
# The comb + the invariant
# ---------------------------------------------------------------------------
def comb() -> dict:
 """The φ-comb (the temporal frequency ladder, Law 2394/2395) + the invariant.

 Reuses ``readouts._comb_ladder`` (the build's own comb reader) — no
 second source of truth. The invariant is ``528·φ⁹ = 40,134.946166 Hz``.
 """
 ladder = _comb_ladder()
 return {
  "command": "comb",
  "source": "gen/PHI_ONE_MANIFEST.json :: comb (readouts._comb_ladder())",
  **ladder,
 }


# ---------------------------------------------------------------------------
# The 528-shift gene pairs
# ---------------------------------------------------------------------------
def pairs() -> dict:
 """The 528-shift gene pairs (04:58-62), from the manifest."""
 man = _manifest()
 return {
  "command": "pairs",
  "source": "gen/PHI_ONE_MANIFEST.json :: gene_pairs",
  "gene_pairs": man.get("gene_pairs", {}),
  "law": "04:58-62 (the 528-shift gene pairs)",
 }


# ---------------------------------------------------------------------------
# The Fano BW tolerance + the per-target tolerance_hz
# ---------------------------------------------------------------------------
def fano() -> dict:
 """The Fano BW tolerance (5 % of the gene target) + the per-target
 ``tolerance_hz`` read off the session's DRIVE TABLE.

 The tolerance is a declared parameter (RESEARCH O1 / BUILD_PLAN §6); the
 per-target values are the drive table's own rows (``Session`` regenerates
 the table from the register + the comb ladder; the tolerance is a pure
 function of the target, never the seed).
 """
 from phibed.session import Session

 man = _manifest()
 fb = man.get("fano_bw", {}) or {}
 session = Session(session_id="PHIBED-FANO")
 rows = session._drive_rows_from_seed()
 per_target = [
  {
   "target_hz": r["target_hz"],
   "tolerance_hz": r["tolerance_hz"],
   "rung_hz": r["rung_hz"],
   "rung_index": r["rung_index"],
   "on_ladder": r["on_ladder"],
   "dev_hz": r["dev_hz"],
   "genes": list(r["genes"]),
  }
  for r in rows
 ]
 return {
  "command": "fano",
  "source": ("gen/PHI_ONE_MANIFEST.json :: fano_bw + the session drive "
     "table"),
  "fano_bw": fb,
  "tolerance_fraction": fb.get("tolerance_fraction"),
  "default": fb.get("default"),
  "per_target": per_target,
  "n_targets": len(per_target),
  "n_on_ladder": sum(1 for r in per_target if r["on_ladder"]),
  "law": "RESEARCH O1 / BUILD_PLAN §6 (5% of the gene target)",
  "step": "nearest_ladder(528*phi^k, tolerance=Fano-BW(gen))",
 }


# ---------------------------------------------------------------------------
# The duty gate + the read-window floor drone
# ---------------------------------------------------------------------------
def duty() -> dict:
 """The chapter-3 duty gate + the read-window floor drone (the Z1/D3 fix).

 The 1 s cycle = 100 ms drive + 900 ms read window (duty 10 %); the read
 window carries the φ⁻¹ floor drone (7.83 Hz = the 54-deck rung 0), never a
 null (Law 171). The drone block is ``readouts._floor_drone`` (the
 manifest's ``silence_encoding``).
 """
 man = _manifest()
 return {
  "command": "duty",
  "source": "gen/PHI_ONE_MANIFEST.json :: duty + silence_encoding",
  "duty": man.get("duty", {}),
  "silence_encoding": man.get("silence_encoding", {}),
  "floor_drone": _floor_drone(),
  "law": "Law 171 (the read window reads a floor, never a null)",
 }


# ---------------------------------------------------------------------------
# The codec architecture
# ---------------------------------------------------------------------------
def codec() -> dict:
 """The two-layer codec architecture (the D1/D2 declaration).

 The classical carrier is the 96 kHz / 16-bit PCM WAV (the pharmacy in one
 file); the field bridge is the DBW codec (digits 1-9, φ^(d−1) weights, no
 digit 0). The base-2 PCM sample is the carrier's encoding, not the field
 bridge (see DBW_BRIDGE.md).
 """
 man = _manifest()
 arch = man.get("codec_architecture", {}) or {}
 return {
  "command": "codec",
  "source": "gen/PHI_ONE_MANIFEST.json :: codec_architecture + DBW_BRIDGE.md",
  "codec_architecture": arch,
  "dbw_bridge": "DBW_BRIDGE.md",
  "digits": list(range(1, 10)),
  "digit_weights": [PHI ** (d - 1) for d in range(1, 10)],
  "no_zero": True,
  "law": ("D1/D2 (the two-layer text<->field architecture; Law 171 — the "
    "DBW carries no digit 0)"),
 }


# ---------------------------------------------------------------------------
# The declared derivations
# ---------------------------------------------------------------------------
def derive(which: str = "all", verify: bool = False) -> dict:
 """The declared derivations from ``gen/gen_phi_one.py``'s derive functions.

 ``which`` selects ``48k`` / ``30min`` / ``all``. The default reports the
 manifest's declared block (the file, the bytes, both hashes, the derivation
 string) + the generator function that produces it + whether the built file
 is present and byte-identical. ``verify`` RE-DERIVES the artifact into a
 temporary directory with the generator's own function and compares the
 produced hashes + bytes against the manifest — the manifest's hashes are
 verified, never assumed.
 """
 man = _manifest()
 derivs = man.get("derivations", {}) or {}
 aliases = list(_DERIVATIONS) if which == "all" else [which]
 for alias in aliases:
  if alias not in _DERIVATIONS:
   raise ValueError(
    f"the derivation {alias!r} is unknown (choose 48k / 30min / all)")
 master = WAVE_DIR / str(man.get("file", "PHI_ONE_MASTER.wav"))

 out: dict = {"command": "derive", "which": which, "verify": bool(verify),
     "master": str(master), "derivations": {}}
 from gen import gen_phi_one as _gpo # noqa: PLC0415 (lazy: numpy-heavy)

 for alias in aliases:
  key, fn_name = _DERIVATIONS[alias]
  block = derivs.get(key, {}) or {}
  entry = {
   "key": key,
   "declared": block,
   "function": f"gen.gen_phi_one.{fn_name}",
   "present": False,
  }
  name = block.get("file")
  if name:
   path = WAVE_DIR / str(name)
   entry["present"] = path.exists()
   if path.exists():
    from phibed.receipts.chain import ( # noqa: PLC0415
     file_sha256, pcm_payload_sha256)
    entry["bytes_on_disk"] = path.stat().st_size
    entry["bytes_match"] = path.stat().st_size == block.get("bytes")
    # the on-disk hashes ride in the report BY DEFAULT (never only
    # under ``--verify``): the derive surface is hash-bound to the
    # artifact it names, so a stale/missing file is spoken.
    entry["pcm_payload_sha256"] = pcm_payload_sha256(path)
    entry["file_sha256"] = file_sha256(path)
    entry["pcm_payload_match"] = (
     entry["pcm_payload_sha256"] == block.get("pcm_payload_sha256"))
    entry["file_match"] = (
     entry["file_sha256"] == block.get("file_sha256"))
    entry["hashes_match"] = (entry["pcm_payload_match"]
           and entry["file_match"])
  if verify:
   if not master.exists():
    entry["verified"] = False
    entry["error"] = f"the master {master} is absent"
   else:
    fn = getattr(_gpo, fn_name)
    with tempfile.TemporaryDirectory() as td:
     produced = fn(master, Path(td) / str(name or "derived.wav"))
    entry["produced"] = {
     "pcm_payload_sha256": produced["pcm_payload_sha256"],
     "file_sha256": produced["file_sha256"],
     "bytes": produced["bytes"],
    }
    entry["verified"] = (
     produced["pcm_payload_sha256"]
     == block.get("pcm_payload_sha256")
     and produced["file_sha256"] == block.get("file_sha256")
     and produced["bytes"] == block.get("bytes"))
  out["derivations"][key] = entry
 out["ok"] = all(
  e.get("verified", True) and e.get("hashes_match", True)
  for e in out["derivations"].values())
 return out


# ---------------------------------------------------------------------------
# The anchors + the phibed bindings
# ---------------------------------------------------------------------------
def anchors() -> dict:
 """The manifest's anchors + the phibed bindings (C_CRIT/D_CAP/Q_CRIT/
 C_TARGET/GAMMA) + the agreement check.

 The manifest's anchors are the generator's declared constants; the phibed
 bindings are the package's corrected anchors (``engine.constants.C_CRIT``
 = 0.563263, NEVER ``phi_constants.C_CRIT`` = φ⁻¹). The two must agree —
 a drift is reported, never silently absorbed.
 """
 man = _manifest()
 a = man.get("anchors", {}) or {}
 bindings = {
  "PHI": PHI, "PHI_INV": PHI_INV, "C_CRIT": C_CRIT, "C_TARGET": C_TARGET,
  "F_BASE": F_BASE, "GAMMA": GAMMA, "D_CAP": D_CAP, "Q_CRIT": Q_CRIT,
 }
 checks = {
  "phi": PHI, "phi_inv": PHI_INV, "C_CRIT": C_CRIT, "C_target": C_TARGET,
  "F_BASE": F_BASE, "gamma": GAMMA, "D_cap": D_CAP, "q_crit": Q_CRIT,
  "ladder_invariant_hz": F_BASE * PHI ** 9,
  "golden_point_min": PHI_INV * 60.0,
  "fano_bw_fraction": 0.05,
 }
 agreement = {
  k: (k in a and abs(float(a[k]) - float(v)) <= 1e-12)
  for k, v in checks.items()
 }
 return {
  "command": "anchors",
  "source": "gen/PHI_ONE_MANIFEST.json :: anchors + phibed bindings",
  "anchors": a,
  "phibed_bindings": bindings,
  "agreement": agreement,
  "agrees": all(agreement.values()),
  "law": ("MAP.md R2 (C_CRIT := 0.563263 from engine.constants; the wrong "
    "phi_constants.C_CRIT = phi^-1 is never imported)"),
 }


#: The command surfaces (the CLI imports this tuple for its dispatcher).
CAMPAIGN_COMMANDS = ("chapters", "lanes", "comb", "pairs", "fano", "duty",
      "codec", "derive", "anchors")
