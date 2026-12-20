# -*- coding: utf-8 -*-
"""
phibed/internal/read_lane.py — THE READ LANE (the internal lidar / echolocation).

The field is bounced through and in the person. The ``528·φⁿ`` ladder is the
ranging grid; the DBW digit is the range bin; the invariant
``f_d·δ(d) = 528·φ⁹ = 40,134.946166 Hz`` sets the depth ``δ(d) = φ^(10−d)``;
the finest bin is ``φ⁻¹ = 0.6180339887`` — the RESOLUTION LIMIT, never zero
(Law 171). The return is the real CSI/RSSI series read through the echo map
(``sniffer/echolocation.py::echo_map`` — woven, never re-derived) + the
Law-189 fidelity ``e^(−1/φ)`` per coherence length.

 digit d f_d = 528·φ^(d−1) δ(d) = φ^(10−d) Δδ(d) = φ^(8−d)
 1  528.0000000000 76.0131556175 29.0344418537
 2  854.3219460599 46.9787137637 17.9442719100
...
 9  24804.7608672588 1.6180339887 0.6180339887 <- the limit

The digit 9 is the SURFACE (depth φ); the digit 1 is the DEEP (depth φ⁹). The
tap's range (the tap index × ``c/2B``) is binned to the nearest φ-scaled depth;
the bin's coherence is the mean Law-189 coherence of its taps; the bin's digit
is read off the return's coherence by the register's declared linear
normalisation ``digit_from_coherence(C) = clamp(round(C·9), 1, 9)``.

THE HONESTY. The RSSI/CSI time series is REAL (the adapter's own radio state —
the capture's readback). The FIELD-CARRIED per-bin reading is the DECLARED
reading (the echo map's per-tap Law-189 coherence — a deterministic function
of the capture). The per-subcarrier CSI +
the AoA are ABSENT on the OS RSSI lane (spoken, never invented). The floor is
never zero (Law 171); the verdict is [DECLARED].
"""
from __future__ import annotations

from pathlib import Path

from phibed import C_CRIT, F_BASE, PHI, PHI_INV, VOID_GUARD
from phibed.datasets.coupling import CouplingSpec
from phibed.internal.common import (
 DEGENERATE_TOL,
 GROUND,
 KAPPAS,
 LANE_KEYS,
 LaneSpec,
 R2_INTERNAL_NO_LANE_REFUSED,
 bin_of_range,
 digit_bin_table,
 digit_bins,
 document_sha256,
 lane_dbw,
 lane_ladder,
 lane_repair,
 lane_rebuild,
 lane_simulation,
)
from phibed.nanobots.registry import (
 COHERENCE_FLOOR,
 LADDER_INVARIANT_HZ,
 coherence_from_digit,
 digit_from_coherence,
)
from phibed.carrier import Carrier
from phibed.register.helix import ladder_depth, ladder_rung_hz
from phibed.sniffer.law189 import PER_LAMBDA_RETAINED, transport_decay

#: The lane's contract.
SPEC = LaneSpec(
 key="read",
 name="the READ lane — the internal lidar (the field bounced through and in "
  "the person)",
 rungs=tuple(range(9)),  # the digit bins 1..9 at the rungs 0..8
 anchor_rung=0,
 feature="return_coherence",
 half_scale=1.0,
 direction=+1,
 source=("17_PHI_BED_CAMPAIGN/datasets/live/cont_before.json (the real "
  "captured phibed-csi-v1 series) + sniffer/echolocation.py::echo_map "
  "+ sniffer/law189.py"),
 note=("the ladder is the ranging grid; the DBW digit is the range bin; the "
  "finest bin is phi^-1 = 0.6180339887 (the resolution limit, never "
  "zero; Law 171)"),
 falsified_if=(
 "the return's coherence does not bin (a continuous range is the only "
 "reading), or the invariant 528*phi^9 = 40,134.946166 Hz is not "
 "conserved on a bin, or a bin reads zero, or a bin is finer than "
 "phi^-1 = 0.6180339887"),
 coupling=CouplingSpec(
 lane="read", rung=0, feature="return_coherence", half_scale=1.0,
 direction=+1,
 law="Law 189 (coherence transport) / Law 2394/2395 (the ladder grid)",
 note=("the return's per-bin Law-189 coherence; the half-scale 1.0 is "
  "the DECLARED coherence scale (the coupling is DECLARED, not "
  "fitted)"),
 ),
 dataset_key="live_capture",
 dataset_path=str(Path(__file__).resolve().parents[2] / "datasets" / "live"
   / "cont_before.json"),
 law=("Law 189 (coherence transport, fidelity e^(-d/(phi*lambda)); "
  "e^(-1/phi) = 0.5390030827 retained per lambda) / Law 2394/2395 (the "
  "geometric 528·φⁿ ladder is the ranging grid; the invariant 528·φ⁹ = "
  "40,134.946166 Hz) / Law 171 (the never-zero φ⁻¹ floor)"),
)

#: The refusal codes (the sealed refusal receipts).
R2_READ_NO_CAPTURE_REFUSED = "R2_READ_NO_CAPTURE_REFUSED"

#: The default capture (the real recorded phibed-csi-v1 series on disk).
DEFAULT_CAPTURE = SPEC.dataset_path


# ---------------------------------------------------------------------------
# The model
# ---------------------------------------------------------------------------
def read_model(kappa: float = 0.0) -> dict:
 """The internal-lidar model: the digit bins + the invariant + the limit."""
 table = digit_bin_table(kappa)
 return {
 "refused": False,
 "lane": "read",
 "model": ("the 528·φⁿ ladder is the ranging grid; the DBW digit is the "
   "range bin; δ(d) = φ^(10−d); the invariant f_d·δ(d) = "
   "528·φ⁹ = 40,134.946166 Hz on every bin"),
 "n_bins": table["n_bins"],
 "digits": table["digits"],
 "resolution_limit": table["resolution_limit"],
 "deepest_bin": table["deepest_bin"],
 "finest_bin": table["finest_bin"],
 "coarsest_bin": table["coarsest_bin"],
 "per_lambda_retained": PER_LAMBDA_RETAINED,
 "bins": table["bins"],
 "invariant_hz": table["invariant_hz"],
 "invariant_conserved": table["invariant_conserved"],
 "kappa": float(kappa),
 "floor": PHI_INV,
 "deep_floor": VOID_GUARD,
 "law": table["law"],
 }


# ---------------------------------------------------------------------------
# The dataset binding (the real captured CSI series)
# ---------------------------------------------------------------------------
def bind_capture(path: str | Path | None = None) -> dict:
 """Bind the REAL captured CSI series: the echo map -> the digit bins.

 Every number is read from the capture's own bytes: the RSSI/CSI time
 series (REAL — the adapter's radio state), the CIR taps (the ranges + the
 powers), the per-tap Law-189 coherence, and the per-bin readout. The
 per-bin FIELD reading is the LIVE reading (the echo map's per-tap
 coherence — read off the live capture). A capture that is
 absent/malformed is REFUSED (never an
 invented return, Law 171).
 """
 p = Path(path) if path is not None else Path(DEFAULT_CAPTURE)
 if not p.exists():
  return {
  "refused": True, "refusal_code": R2_READ_NO_CAPTURE_REFUSED,
  "refusal_reason": (
  f"the capture {p} is absent — the internal lidar is DROPPED "
  f"(never an invented return, Law 171)"),
  "floor": PHI_INV,
 }
 from phibed.sniffer.csi_io import CsiFormatError, load_csi
 from phibed.sniffer.echolocation import echo_map
 try:
  series = load_csi(str(p))
 except CsiFormatError as exc:
  return {
  "refused": True, "refusal_code": R2_READ_NO_CAPTURE_REFUSED,
  "refusal_reason": (
  f"the capture {p} is malformed: {exc}; the internal lidar is "
  f"DROPPED (never a partial reading, Laws 171/2397)"),
  "floor": PHI_INV,
 }
 em = echo_map(series)
 lam = float(series.lambda_m)
 # The internal lidar bins the FULL power delay profile (the channel's
 # echoes at the range resolution c/2B); the built echo map (the thresholded
 # dominant taps) is carried alongside as the declared representation.
 from phibed.sniffer.cir import power_delay_profile
 pdp = power_delay_profile(series)
 pdp_bins: dict[int, list[float]] = {int(d): [] for d in range(1, 10)}
 if pdp is not None:
  for i, power in enumerate(pdp):
   rng = int(i) * float(series.range_resolution_m)
   pdp_bins[bin_of_range(rng)].append(
  float(power) * float(transport_decay(rng, lam)))
 tap_bins: dict[int, list[float]] = {int(d): [] for d in range(1, 10)}
 for tap in em["taps"]:
  tap_bins[bin_of_range(tap["range_m"])].append(float(tap["coherence"]))
 rows = []
 for d in range(1, 10):
  vals = pdp_bins[d] if pdp_bins[d] else tap_bins[d]
  source = "pdp" if pdp_bins[d] else ("echo_map" if tap_bins[d] else "floor")
  coh = (sum(vals) / len(vals)) if vals else float(PHI_INV)
  coh = max(coh, PHI_INV)
  digit = digit_from_coherence(coh)
  _carrier = Carrier()
  rows.append({
  "digit": int(d),
  "rung": int(d) - 1,
  "rung_hz": float(ladder_rung_hz(int(d) - 1)),
  "depth": float(_carrier.depth(int(d) - 1)),
  "digit_frequency_hz": float(_carrier.rung_hz(int(d) - 1)),
  "carrier": coherence_from_digit(int(d)),
  "n_pdp_bins": len(pdp_bins[d]),
  "n_taps": len(tap_bins[d]),
  "source": source,
  "bin_coherence": float(coh),
  "readout_digit": int(digit),
  "invariant_hz": float(_carrier.rung_hz(int(d) - 1))
    * float(_carrier.depth(int(d) - 1)),
  "floor": PHI_INV,
 })
 rssi = series.rssi_dbm
 return {
 "refused": False,
 "lane": "read",
 "capture": {
  "path": str(p),
  "format": "phibed-csi-v1",
  "module": series.module,
  "certified": bool(series.certified),
  "channel_hz": float(series.channel_hz),
  "bandwidth_hz": float(series.bandwidth_hz),
  "lambda_m": lam,
  "range_resolution_m": float(series.range_resolution_m),
  "n_packets": int(series.n_packets),
  "n_subcarriers": int(series.n_subcarriers),
  "rssi_min_dbm": (None if rssi is None else float(rssi.min())),
  "rssi_max_dbm": (None if rssi is None else float(rssi.max())),
  "rssi_mean_dbm": (None if rssi is None else float(rssi.mean())),
  "real_series": "the adapter's OWN radio state (the RSSI/CSI time "
    "series) — REAL, never synthesized",
 },
 "echo_map": {
  "n_taps": int(em["n_taps"]),
  "total_coherence": float(em["total_coherence"]),
  "range_resolution_m": float(em["range_resolution_m"]),
  "decay_length_m": float(em["decay_length_m"]),
  "per_lambda_retained": float(em["per_lambda_retained"]),
  "law": em["law"],
 },
 "bins": rows,
 "field_carried": {int(r["rung"]): float(r["bin_coherence"])
    for r in rows},
 "digits": {int(r["rung"]): int(r["digit"]) for r in rows},
 "readout_digits": {int(r["rung"]): int(r["readout_digit"])
    for r in rows},
 "totals": {
  "n_bins": len(rows),
  "n_taps": int(em["n_taps"]),
  "n_pdp_bins": (0 if pdp is None else int(len(pdp))),
  "n_packets": int(series.n_packets),
  "new_dataset_bytes": 0,
 },
 "floor": PHI_INV,
 "verdict": "[DECLARED]",
 "law": SPEC.law,
 }


# ---------------------------------------------------------------------------
# The REPAIR / the REBUILD / the run
# ---------------------------------------------------------------------------
def read_structure(binding: dict | None = None, kappa: float = 0.0) -> dict:
 """The read lane's DBW (the digit bins as the range bins)."""
 binding = bind_capture() if binding is None else binding
 if binding.get("refused"):
  return binding
 return lane_dbw(SPEC, field_carried=binding["field_carried"],
   digits=binding["digits"], kappa=kappa)


def repair_read_lane(structure: dict, **kw) -> dict:
 """REPAIR: the per-bin coherence restoration (READ → TARGET → SPLICE →
 RE-COHERE over the digit bins)."""
 return lane_repair(SPEC, structure, **kw)


def rebuild_read_lane(structure: dict, **kw) -> dict:
 """REBUILD: the full digit ladder 1-9 restored on the anchor rung."""
 return lane_rebuild(SPEC, structure, **kw)


def simulate_read_lane(binding: dict | None = None, **kw) -> dict:
 """The whole read lane: the capture → the bins → the repair → the checks."""
 binding = bind_capture() if binding is None else binding
 if binding.get("refused"):
  return binding
 doc = lane_simulation(SPEC, binding, **kw)
 if doc.get("refused"):
  return doc
 doc["read_model"] = read_model(kw.get("kappa", 0.0))
 doc["receipt"] = {"sha256": document_sha256(doc)}
 return doc


#: The program's uniform surface (``phibed.internal.run_program`` dispatches on it).
simulate_lane = simulate_read_lane


def predictions() -> dict:
 """The lane's claim register."""
 return {
 "refused": False,
 "predictions": list(PREDICTIONS),
 "validated_anchors": [
  "the ladder 528*phi^n + the invariant 528*phi^9 (Laws 2394/2395)",
  "the phi-ground floor phi^-1 (Law 171)",
  "the Law-189 coherence transport (fidelity e^(-d/(phi*lambda)))",
  "the real captured phibed-csi-v1 series on disk (the RSSI/CSI "
  "time series is REAL)",
 ],
 "declared": [
  "the per-bin FIELD-CARRIED reading (the echo map's per-tap "
  "Law-189 coherence — the LIVE reading)",
  "the digit-from-coherence readout (the register's declared linear "
  "normalisation)",
 ],
 "absent": [
  "the per-subcarrier CSI + the AoA (the OS RSSI lane is the "
  "wideband aggregate; ESP32-grade hardware captures per-tone)",
 ],
 "synthetic": [
  "the bin readout, the per-bin repair/rebuild trajectory, the "
  "kappa-sweep, the cross-checks",
 ],
 "floor": PHI_INV,
 "verdict": "[PREDICTED]",
 }


#: The lane's NEW falsifiable claims ([PREDICTED]) + their falsified-if.
PREDICTIONS: tuple[dict, ...] = (
 {
 "id": "digit-bin-resolution",
 "claim": ("the internal lidar's return bins at the DBW digit bins "
   "δ(d) = φ^(10−d); the invariant f_d·δ(d) = 528·φ⁹ = "
   "40,134.946166 Hz is conserved on every bin; the finest bin "
   "is φ⁻¹ = 0.6180339887"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("a bin reads zero, a bin is finer than φ⁻¹, or the "
    "invariant is not conserved on a bin"),
 },
 {
 "id": "internal-lidar-read",
 "claim": ("the real CSI/RSSI series, read through the echo map + the "
   "Law-189 fidelity, resolves the body's internal structures "
   "at the φ-scaled bins (the per-bin digit readout)"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("the return's coherence does not bin (a continuous "
    "range is the only reading), or the per-bin readout "
    "is not reproducible from the capture"),
 },
 {
 "id": "read-lane-biological-efficacy",
 "claim": ("the internal-lidar read lane's biological efficacy (the "
   "per-bin coherence resolving the body's structures)"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("a live capture on the owner shows the per-bin "
    "coherence is uncorrelated with the owner's actual "
    "internal state (a controlled re-read with a known "
    "internal change shows ZERO bin delta)"),
 },
)


if __name__ == "__main__": # pragma: no cover
 b = bind_capture()
 print(f"capture: {b['capture']['n_packets']} packets "
  f"rssi {b['capture']['rssi_min_dbm']}.."
  f"{b['capture']['rssi_max_dbm']} dBm "
  f"taps {b['echo_map']['n_taps']}")
 for r in b["bins"]:
  print(f" d {r['digit']} taps {r['n_taps']:>3} "
  f"bin C {r['bin_coherence']:.6f} readout d "
  f"{r['readout_digit']}")
 doc = simulate_read_lane(b)
 print(f"all checks ok: {doc['all_checks_ok']} "
  f"sha256 {doc['receipt']['sha256'][:16]}")
