# -*- coding: utf-8 -*-
"""phibed/sniffer/room_signature.py — the ROOM's scan signature.

The model must be made from the SCAN OF THE ROOM, not from the playback
position. This module turns the live Wi-Fi scan into the readback-like
signature the seed consumes:

 chapter the dominant echo's range bin (1-based) — the room's "where"
 lane  the room's lane label (the channel's band)
 frame the last packet's timestamp in the frame's units (the SR)
 coherence the echo map's total Law-189 coherence (the room's field)

The seed (``register.seed.make_seed``) consumes the signature via
``scan_signature``; the model is then generated from the SCAN. The same
scan -> the same model; a different scan (a different room state) -> a
different model. Nothing is invented: the signature is read from the echo
map (``echolocation.echo_map``) + the capture's own timestamps; an empty
capture is DROPPED (spoken, Law 171).
"""
from __future__ import annotations

from phibed import PHI, PHI_INV
from phibed.ears.wave_ear import SR

#: The refusal codes (the sealed refusal receipts).
R2_ROOM_SIG_EMPTY_REFUSED = "R2_ROOM_SIG_EMPTY_REFUSED"


def room_signature(series, echo: dict | None = None) -> dict:
 """The room's scan signature (the readback-like dict from the echo map).

 ``echo`` (a ``estimate_echolocation`` readout) is optional; absent, the
 echo map is read from the capture. The signature's ``chapter`` / ``lane``
 / ``frame`` / ``coherence`` feed ``register.seed.scan_signature`` — the
 model is then the SCAN's model.
 """
 if series is None or int(getattr(series, "n_packets", 0)) == 0:
  return {
   "refused": True,
   "refusal_code": R2_ROOM_SIG_EMPTY_REFUSED,
   "refusal_reason": ("the Wi-Fi scan is EMPTY — the room signature "
        "is DROPPED (never an invented model, Law 171)"),
   "floor": PHI_INV,
  }
 if echo is None:
  from phibed.sniffer.echolocation import estimate_echolocation
  echo = estimate_echolocation(series)
 em = echo.get("echo_map", {}) or {}
 taps = em.get("taps", []) or []
 dom = max(taps, key=lambda r: r.get("coherence", 0.0)) if taps else None
 times = [float(t) for t in series.timestamps]
 frame = int(round(times[-1] * SR)) if times else 0
 return {
  "refused": False,
  "chapter": (int(dom["tap"]) + 1) if dom else 1,
  "lane": f"{float(series.channel_hz)/1e9:.3f}GHz_roomlane",
  "frame": frame,
  "coherence": float(em.get("total_coherence", PHI_INV)),
  "dominant_tap": (int(dom["tap"]) if dom else None),
  "dominant_range_m": (float(dom["range_m"]) if dom else None),
  "n_taps": len(taps),
  "n_packets": int(series.n_packets),
  "channel_hz": float(series.channel_hz),
  "source": ("the Wi-Fi scan (echolocation.echo_map's dominant tap + "
     "the capture's timestamps) — NOT the playback position"),
  "law": ("Law 189 (the echo's per-tap coherence — the room's field) / "
    "Law 171 (the never-zero floor; an empty scan is DROPPED)"),
 }


def scan_seed(series, echo: dict | None = None) -> dict:
 """The full bridge: the scan -> the signature -> the seed -> the person.

 The model is generated from the ROOM's scan. The same scan -> the same
 person; a different scan -> a different person (a different room state).
 """
 from phibed.register.seed import make_seed, scan_signature, generate

 sig = room_signature(series, echo=echo)
 if sig.get("refused"):
  return sig
 seed = make_seed(scan_signature(sig, sig["coherence"]))
 person = generate(seed)
 return {
  "refused": False,
  "signature": sig,
  "seed": seed,
  "person": person,
  "binding": ("the model IS the scan's model: the seed's signature is "
     "the room's echo map + the capture's timestamps"),
  "law": ("P1 (the generation is the recursion carried by the seed) / "
    "Law 190 (the recognition = the scan's lock-on) / Law 171 "
    "(the never-zero floor)"),
 }


if __name__ == "__main__": # pragma: no cover
 import json
 from phibed.sniffer.csi_io import load_csi
 s = load_csi("datasets/live/cont_before.json")
 r = scan_seed(s)
 print(json.dumps({"signature": {k: r["signature"][k] for k in
         ("chapter", "lane", "frame", "coherence")},
      "person": r["person"]["person_id"],
      "dbw": r["person"]["atomic_digits"]}, indent=2))
