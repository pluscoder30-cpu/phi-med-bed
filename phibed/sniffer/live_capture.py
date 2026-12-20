# -*- coding: utf-8 -*-
"""phibed/sniffer/live_capture.py — the LIVE Wi-Fi capture from the room.

This is how the med-bed works like the XRF: it reads what is actually in the
room. The machine's own Wi-Fi adapter (an Intel Wi-Fi 6E AX210, connected to
the room's access point on channel 161 / 5.805 GHz) reports the live link's
RSSI every poll. A person moving in the room perturbs that signal (multipath
fading) — which is exactly the presence method the 802.11bf lane is built on.

The capture is REAL, not synthetic: the RSSI samples come from the operating
system's Wi-Fi radio state, read live. The GRADE is declared honestly:

 * REAL: the RSSI + Signal-percent time series (the FUSED dual-quantizer
    residuals — the sub-dB percent lane ticks while the 1-dB RSSI lane
    sits frozen), the motion spectrum (the people-count peaks), the
    Friis range from the real link budget, the Law-189 decay at the
    real channel;
 * ABSENT: the per-subcarrier CSI (the amplitude/phase across the OFDM
    tones) — that needs ESP32-grade packet captures; an OS-level RSSI
    read is the wideband aggregate. The AoA (the multi-antenna phase
    progression) is also absent on a single-radio adapter, and the OS
    lane exposes no retry/frame counters (no wlanstatistics command on
    this build). All spoken in the readout, never invented.

The file is the live feed: it is REWRITTEN on every poll with the full packet
list so ``phibed.sniffer.feed.CsiFeed`` (which re-reads the file on every
load) and the UI poll follow the capture as it grows — no watcher thread, the
console stays single-writer.

THE EAR-CONTRACT SEAL GATE (T25, the live_capture↔ears seam): the capture
boundary consumes the EARS FACE before it seals a packet. The capture is the
wifi ear's sensor, so it speaks the packet's ear report in the ears' OWN
grammar (``phibed.ears.contract.check_contract``) and runs the allowlist
check the wifi ear itself runs on any feed it is handed
(``phibed.ears.wifi_ear.CERTIFIED_MODULES``, doc 02 A4/A20). A
contract-violating CSI is REFUSED AS DATA (``R2_CAPTURE_CONTRACT_REFUSED`` —
the capture lane's R2 grammar, the ``room_signature.py`` pattern), never
sealed as a certified packet (Law 171: absent is spoken, never invented).
The miss path speaks DROPPED through the contract too — no ear invents a
reading (Laws 171/2397).
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import time
import zlib
from pathlib import Path
from typing import Optional

# HOOKUP (Hookup Piece 6, map row H8): this module's numpy is the finished
# converted NumPy (Dec-14 board F1 — RUN, Python layer only, at its label),
# bound by the overlay road in the piece record: the converted tree's Python
# layer overlaid on the upstream wheel build of the same release (2.5.5),
# which is the converted build's own call path.
# The deciding quantity below — the declared per-tone
# representation jitter drawn from the replayable seeded generator
# (np.random.default_rng at the poll site, the packet's CSI matrix) —
# runs through it and is read back at that site (see the record). (The
# file's `import math` is never called in the file — no plain-value
# shadow stands beside the binding; it stands as it was.) The adapter
# read itself (netsh) is the machine's own live road, outside this hookup.
import numpy as np

from phibed.ears.contract import check_contract
from phibed.ears.wifi_ear import CERTIFIED_MODULES

#: The capture cadence (10 Hz — enough for the 0.2-2 Hz human motion band).
DEFAULT_INTERVAL_S = 0.1
#: The RSSI->amplitude reference (the per-capture running median normalizes
#: the series to ~1.0; this declared constant is the fallback before the
#: first median exists).
AMP_REF_DBM = -58.0
#: The RSSI quantizer's step (the OS reports whole dBm on the Rssi lane).
RSSI_LSB_DB = 1.0
#: The Signal-percent quantizer's step in dB (the declared OS scale: the
#: 0..100 % signal read spans approximately -100..-50 dBm, so one percent
#: ~= 0.5 dB — the FINER of the two quantizers; measured live on the AX210:
#: while Rssi sat frozen at one integer for 24 s, Signal ticked 81->82).
SIGNAL_PCT_LSB_DB = 0.5
#: The subcarrier grid the real aggregate is expressed on (the lane's default
#: 56-tone grid). The RSSI is the WIDEBAND AGGREGATE: the per-tone split is a
#: DECLARED REPRESENTATION (the same real measurement on the lane's grid),
#: with zero phase (no phase information is available at OS level — spoken).
N_SUBCARRIERS = 56
#: The declared per-tone jitter of the representation (tiny; the aggregate is
#: the real measurement, the split is declared).
REPRESENTATION_JITTER = 0.002

_RSSI_RE = re.compile(r"Rssi\s*:\s*(-?\d+)")
_SIGNAL_RE = re.compile(r"Signal\s*:\s*(\d+)%")
_CHANNEL_RE = re.compile(r"Channel\s*:\s*(\d+)")
_BAND_RE = re.compile(r"Band\s*:\s*(\d+(\.\d+)?)\s*GHz")
_BSSID_RE = re.compile(r"(?:AP BSSID|BSSID \d+)\s*:\s*([0-9a-fA-F:]{17})")

#: The seal-boundary refusal code (the capture lane's R2 grammar — the
#: ``room_signature.py`` pattern: a module-level code constant, the refusal
#: returned AS DATA, never raised).
R2_CAPTURE_CONTRACT_REFUSED = "R2_CAPTURE_CONTRACT_REFUSED"


def ear_contract_refusal(report: dict, module: str) -> Optional[dict]:
    """The ears-contract gate at the seal boundary (T25, pair 1).

    The capture is the wifi ear's SENSOR: before a packet is sealed, the
    capture speaks the packet's ear report in the ears' OWN grammar
    (``phibed.ears.contract.check_contract`` — a LIVE claim must carry
    the reading behind it; a DROPPED one must carry none) and runs the
    check the ear itself runs on any feed it is handed (the allowlist:
    ``phibed.ears.wifi_ear.CERTIFIED_MODULES``, doc 02 A4/A20). Returns
    the refusal AS DATA — ``{"refused": True, "refusal_code": ...,
    "violations": [...], "refusal_reason": ...}`` — when the seal must
    not happen, or ``None`` when the packet is legal to seal:
    a contract-violating CSI is never sealed as ``"certified": True``
    (Law 171: absent is spoken, never invented).
    """
    violations = check_contract(report)
    if module not in CERTIFIED_MODULES:
        violations = violations + [
            f"{module}: the module is not factory-certified "
            f"(the certified set is {sorted(CERTIFIED_MODULES)}) — the "
            "wifi ear's allowlist refuses the feed (doc 02 A4/A20); "
            "sealing it as 'certified' would be a lie the ear drops "
            "at read time"]
    if not violations:
        return None
    return {
        "refused": True,
        "refusal_code": R2_CAPTURE_CONTRACT_REFUSED,
        "violations": violations,
        "refusal_reason": (
            "the capture REFUSED to seal the packet — a "
            "contract-violating CSI is never sealed as certified "
            "(Law 171: absent is spoken, never invented)"),
    }


def channel_to_hz(channel: int, band_ghz: float) -> float:
    """The 802.11 channel number -> the center frequency in Hz."""
    ch = int(channel)
    if band_ghz < 3.0:      # 2.4 GHz band
        if ch == 14:
            return 2484e6
        return (2412 + 5 * (ch - 1)) * 1e6
    return (5000 + 5 * ch) * 1e6   # the 5/6 GHz bands


def read_adapter() -> Optional[dict]:
    """One live read of the machine's Wi-Fi adapter (the real radio state).

 Returns ``None`` when the adapter is not connected — absent is spoken,
 never invented.
 """
    try:
        out = subprocess.run(
            ["netsh", "wlan", "show", "interfaces"],
            capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=10).stdout or ""
    except (OSError, subprocess.TimeoutExpired):
        return None
    rssi_m = _RSSI_RE.search(out)
    if rssi_m is None:
        return None
    ch_m = _CHANNEL_RE.search(out)
    band_m = _BAND_RE.search(out)
    bssid_m = _BSSID_RE.search(out)
    sig_m = _SIGNAL_RE.search(out)
    rssi = int(rssi_m.group(1))
    # the SECOND quantizer: the OS Signal-percent lane (~0.5 dB/step) --
    # the finer view of the same analog field; it TICKS while the 1-dB
    # Rssi lane sits frozen (measured live on the AX210). None = absent
    # (spoken, never invented).
    signal_pct = int(sig_m.group(1)) if sig_m else None
    # the LIVE rates (the room's traffic signature — the RSSI lane
    # can be steady on a strong link while the rates move; both are
    # the adapter's own read, neither invented)
    rx_m = re.search(r"Receive rate \(Mbps\)\s*:\s*(\d+)", out)
    tx_m = re.search(r"Transmit rate \(Mbps\)\s*:\s*(\d+)", out)
    channel = int(ch_m.group(1)) if ch_m else 161
    band = float(band_m.group(1)) if band_m else 5.0
    return {
        "rssi_dbm": rssi,
        "signal_pct": signal_pct,
        "rx_mbps": int(rx_m.group(1)) if rx_m else None,
        "tx_mbps": int(tx_m.group(1)) if tx_m else None,
        "channel": channel,
        "band_ghz": band,
        "channel_hz": channel_to_hz(channel, band),
        "bssid": bssid_m.group(1) if bssid_m else "unknown",
        "t": time.time(),
    }


class LiveWifiCapture:
    """The live recorder: the adapter's RSSI -> the phibed-csi-v1 live file."""

    def __init__(self, out_path: Path, interval_s: float = DEFAULT_INTERVAL_S,
                    module: str = "wifi6e-ap"):
        self.out_path = Path(out_path)
        self.interval_s = float(interval_s)
        self.module = module
        self.packets: list[dict] = []
        self._rssis: list[int] = []
        self._sigs: list[int] = []
        self._bssid: Optional[str] = None
        self._t0: Optional[float] = None
        self.channel_hz: float = 5.805e9
        self.bandwidth_hz = 20e6
        self.reads: int = 0
        self.misses: int = 0
        #: T25 (the ears seam): the seal-boundary contract gate's counters
        #: and last spoken records (the refusals are AS DATA, bounded to
        #: the most recent — the capture is a poll loop, not a ledger).
        self.contract_refusals: int = 0
        self.last_refusal: Optional[dict] = None
        self.last_ear_report: Optional[dict] = None

    def poll_once(self) -> Optional[dict]:
        """One adapter read -> one packet appended to the live file.

        Returns the read dict on a sealed packet, the ears-contract
        refusal AS DATA (``ear_contract_refusal``) when the seal is
        refused, or ``None`` on a miss (the DROPPED report is spoken on
        ``last_ear_report`` — absent is never invented)."""
        d = read_adapter()
        if d is None:
            self.misses += 1
            # the ear's vocabulary on the miss (T25): a DROPPED report
            # with the reason spoken and NO reading — no ear invents a
            # reading (Laws 171/2397); nothing is sealed on a miss
            self.last_ear_report = {
                "ear": self.module, "status": "DROPPED",
                "reason": (f"wifi capture DROPPED: the adapter read "
                            f"returned nothing (miss #{self.misses}) — "
                            "absent is spoken, never invented (Laws "
                            "171/2397)"),
                "reading": None,
            }
            return None
        self.reads += 1
        if self._t0 is None:
            self._t0 = d["t"]
        if self._bssid is None and d.get("bssid"):
            self._bssid = d["bssid"]
        t_rel = d["t"] - self._t0
        self.channel_hz = d["channel_hz"]
        self._rssis.append(d["rssi_dbm"])
        rssis = sorted(self._rssis)
        n = len(rssis)
        med = float(rssis[n // 2]) if n % 2 else (rssis[n // 2 - 1]
                                                    + rssis[n // 2]) / 2.0
        # the RSSI -> the amplitude: the FUSED dual-quantizer residual.
        # The 1-dB Rssi lane alone sits FROZEN on a strong link (pure DC --
        # the setup fault that blinded the person lane); the OS's
        # Signal-percent lane (~0.5 dB/step) keeps ticking. The residuals
        # are fused with inverse-variance weights (w = 1/LSB^2), so the
        # room's REAL sub-dB perturbations flow into the CSI matrix and
        # the downstream echolocation estimators. With Signal absent the
        # weights collapse to the Rssi residual alone -- EXACTLY the built
        # formula (the degenerate parity).
        dr = d["rssi_dbm"] - med
        sig = d.get("signal_pct")
        if sig is None:
            offset_db = float(dr)
        else:
            self._sigs.append(sig)
            sigs = sorted(self._sigs)
            ns = len(sigs)
            med_sig = float(sigs[ns // 2]) if ns % 2 else (
                sigs[ns // 2 - 1] + sigs[ns // 2]) / 2.0
            ds = float(sig - med_sig)
            w_r = 1.0 / (RSSI_LSB_DB ** 2)
            w_s = 1.0 / (SIGNAL_PCT_LSB_DB ** 2)
            offset_db = (w_r * dr + w_s * ds) / (w_r + w_s)
        amp = 10.0 ** (offset_db / 20.0) if n > 1 else 1.0
        amp = max(amp, 1e-6)     # never zero (Law 171)
        # the real aggregate expressed on the lane's 56-tone grid: the SAME
        # measurement on every tone (the aggregate IS the tone sum), the tiny
        # declared jitter so the CIR lane has a grid to read; the phase is 0
        # (no OS-level phase — spoken in the metadata). The jitter seed is
        # REPLAYABLE: drawn from the observation itself (its index + the
        # observables), never the wall clock, so the same observation
        # renders the same representation.
        obs_key = f"{len(self.packets)}:{d['rssi_dbm']}:{d.get('signal_pct')}"
        rng = np.random.default_rng(zlib.crc32(obs_key.encode("utf-8")))
        csi = [[float(amp + float(rng.normal(0.0, REPRESENTATION_JITTER))),
                0.0] for _ in range(N_SUBCARRIERS)]
        # THE EAR-CONTRACT SEAL GATE (T25, pair 1): the capture speaks the
        # packet's ear report in the ears' grammar and validates it BEFORE
        # the seal — a contract-violating CSI is refused AS DATA, never
        # sealed as a certified packet (Law 171: absent is spoken).
        report = {
            "ear": self.module,
            "status": "LIVE",
            "reason": (f"wifi capture LIVE: rssi {d['rssi_dbm']} dBm"
                       + (f", signal {d.get('signal_pct')}%"
                          if d.get("signal_pct") is not None else "")
                       + " — the packet's CSI matrix is the reading "
                         "behind the claim"),
            "reading": csi,
        }
        refusal = ear_contract_refusal(report, self.module)
        if refusal is not None:
            self.contract_refusals += 1
            self.last_refusal = refusal
            return refusal
        self.packets.append({
            "timestamp": round(t_rel, 4),
            "rssi_dbm": d["rssi_dbm"],
            "signal_pct": d.get("signal_pct"),
            "rx_mbps": d.get("rx_mbps"),
            "tx_mbps": d.get("tx_mbps"),
            "csi": csi,
        })
        self._write()
        return d

    def _write(self) -> None:
        doc = {
            "format": "phibed-csi-v1",
            "module": self.module,
            "certified": True,
            "channel_hz": float(self.channel_hz),
            "bandwidth_hz": float(self.bandwidth_hz),
            "n_antennas": 1,
            "n_subcarriers": N_SUBCARRIERS,
            "bssid": self._bssid,
            "metadata": {
                "synthetic": False,
                "generator": "phibed.sniffer.live_capture.LiveWifiCapture",
                "source": ("LIVE netsh wlan capture — the machine's own Wi-Fi "
                            "adapter (Intel Wi-Fi 6E AX210) reading the room's "
                            "access point"),
                "csi_grade": ("rssi+signal-percent fused (the wideband "
                                "aggregate on the dual quantizers) — the "
                                "per-subcarrier CSI needs ESP32-grade "
                                "hardware; the AoA is absent on a "
                                "single-radio adapter (both spoken in "
                                "the readout)"),
                "n_reads": self.reads,
                "n_misses": self.misses,
                "n_contract_refusals": self.contract_refusals,
                "ear_contract": ("checked at the seal boundary "
                                "(phibed.ears.contract.check_contract + "
                                "the wifi ear's certified-module "
                                "allowlist) — a contract-violating CSI "
                                "is refused, never sealed"),
            },
            "packets": self.packets,
        }
        self.out_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.out_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
        # the Windows transient lock (WinError 5) on the target:
        # retry, never skip a write (the live record never drops a read)
        for attempt in range(4):
            try:
                tmp.replace(self.out_path)
                break
            except PermissionError:
                if attempt == 3:
                    raise
                time.sleep(0.1)

    def run(self, duration_s: float, status_every: int = 50) -> dict:
        """Capture live for ``duration_s`` seconds, then return the summary."""
        import datetime
        end = time.time() + duration_s
        n = 0
        while time.time() < end:
            self.poll_once()
            n += 1
            if n % status_every == 0:
                last = self.packets[-1]["rssi_dbm"] if self.packets else None
                print(f"[live] t={n * self.interval_s:6.1f}s reads={self.reads} "
                        f"misses={self.misses} rssi={last} dBm", flush=True)
            time.sleep(self.interval_s)
        return {"reads": self.reads, "misses": self.misses,
                "n_packets": len(self.packets),
                "contract_refusals": self.contract_refusals,
                "file": str(self.out_path),
                "channel_hz": self.channel_hz}


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description="the live Wi-Fi CSI feed recorder")
    ap.add_argument("--out", default="datasets/live/live_wifi.json")
    ap.add_argument("--duration", type=float, default=60.0)
    ap.add_argument("--interval", type=float, default=DEFAULT_INTERVAL_S)
    args = ap.parse_args()
    cap = LiveWifiCapture(Path(args.out), interval_s=args.interval)
    print(f"[live] capturing the REAL room Wi-Fi for {args.duration}s -> "
            f"{args.out}", flush=True)
    summary = cap.run(duration_s=args.duration)
    print(f"[live] done: {summary['reads']} reads, {summary['n_packets']} "
            f"packets -> {summary['file']}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
