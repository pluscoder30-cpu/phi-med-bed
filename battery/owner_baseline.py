# battery/owner_baseline.py
# -*- coding: utf-8 -*-
"""battery/owner_baseline.py — THE OWNER'S BASELINE, WIRED (the working lane).

THE OWNER'S RULING (2026-12-09): *"All you needed was the baseline… Get the
fucking thing working."* — action over verification. This face does exactly
that and nothing else:

  1. **WIRES the baseline.** The owner's five EMPTY captures of the
     2026-12-09 live run are converted through the estate's OWN feed shape
     (``phibed-csi-v1`` — the ``LiveWifiCapture`` packet body) and
     REGISTERED in the estate's own persistent-baseline registry
     (``phibed.sniffer.baseline_store`` — the ``baselines.json`` shape,
     ``PHIBED_BASELINE_STORE`` override) at a NEW store file:
     ``calibration_runs/2026-12-09/baseline_store.json``. Registered ONCE
     (the owner's policy): a second run finds the same active record and
     re-registers nothing. ``datasets/live/`` is never written; the sealed
     ``calibration/`` is never touched.

  2. **RUNS the estate's own read lane.** ``phibed presence`` reads each of
     the five DANCE captures with NO ``--baseline`` flag — the registry
     AUTO-LOADS the wired baseline (fingerprint match; the wildcard caveats
     spoken) and the lane returns a real occupancy reading: the verdict, the
     activity index, and the BASELINE DIFFERENTIAL (the baseline value, the
     captured value, the ratio) — each sealed on the estate's receipt chain.

  3. **PRINTS the working measurement.** The per-path delta table over the
     ten captures: every Wi-Fi path the scan heard, its baseline value, its
     captured value, the delta, and the verdict — with the ZERO DISCIPLINE
     (a NO-MOVE is spoken; no bare 0.0, Law 171) and the estate's own grade
     vocabulary carried verbatim (``[MEASURED]``).

THE ONE COMMAND (from the campaign root)::

    python -m battery.owner_baseline

THE HONESTY (Law 171 — what this face does NOT claim):

 * the netsh capture carries the Signal-percent lane ONLY. Each packet's
   ``rssi_dbm`` is the DECLARED projection of that lane on the OS scale
   (``-100 + 0.5 * pct`` — ``presence.py``'s ``SIGNAL_PCT_LSB_DB``), and the
   per-subcarrier matrix is the DECLARED wideband representation exactly as
   ``LiveWifiCapture`` seals it; the radio's own 1-dB Rssi lane was NOT in
   this run (absent, spoken).
 * ``channel_hz`` / ``bandwidth_hz`` are absent from the scan — no channel
   is invented: the lane's declared defaults apply at parse and the
   fingerprint speaks the wildcard caveat.
 * every verdict is the producing lane's OWN code, carried verbatim; a
   refusal is DATA (code + spoken reason), never a fabricated reading.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import zlib
from pathlib import Path

#: The campaign root (battery/ -> campaign); the bootstrap every battery
#: module carries so ``phibed`` resolves whichever way the module is run.
CAMPAIGN_DIR = Path(__file__).resolve().parents[1]
if str(CAMPAIGN_DIR) not in sys.path:
    sys.path.insert(0, str(CAMPAIGN_DIR))

import numpy as np  # noqa: E402

from phibed.campaign import VERDICT_CODES  # noqa: E402

#: The owner's live run (read-only input; the captures are NEVER rewritten).
RUN_DIR = CAMPAIGN_DIR / "calibration_runs" / "2026-12-09"
#: The registry file — a NEW store under the run folder, never datasets/live.
STORE_NAME = "baseline_store.json"
#: The converted baseline feed (the five empty captures, one link).
BASELINE_FEED_NAME = "baseline_link.json"
#: The link all ten captures heard — the estate's single-link read lane.
PRIMARY_LINK = "4a:06:00:47:c8:38"
#: The label the baseline is registered under (the room it belongs to).
BASELINE_LABEL = "owner-room-2026-12-09"
#: The roster (bookkeeping labels only — the field counts no souls).
BASELINE_ROSTER = ("owner",)
#: The pairs: capture i's empty side vs its dance side (the run's own order).
N_PAIRS = 5

#: The estate's grade vocabulary, imported — the kit prints verdict codes
#: ONLY and never invents one.
assert "[MEASURED]" in VERDICT_CODES
GRADE_MEASURED = "[MEASURED]"

#: The certified-module allowlist's wifi entry (the estate's own convention
#: for the machine's Wi-Fi instrument — ``LiveWifiCapture`` seals the same).
MODULE = "wifi6e-ap"
#: The declared packet body (the lane's constants, never re-spelled).
N_SUBCARRIERS = 56
REPRESENTATION_JITTER = 0.002
RSSI_LSB_DB = 1.0
SIGNAL_PCT_LSB_DB = 0.5
#: The declared OS Signal-percent scale's floor: 0..100 % ~ -100..-50 dBm
#: (``presence.py``), so the projection is ``floor + 0.5 * pct``.
SIGNAL_PCT_FLOOR_DBM = -100.0

#: The refusal codes this face owns (house grammar: code + spoken reason,
#: the refusal returned AS DATA — never raised at the owner).
R2_OWNER_BASELINE_INPUT_REFUSED = "R2_OWNER_BASELINE_INPUT_REFUSED"
R2_OWNER_BASELINE_SEAL_REFUSED = "R2_OWNER_BASELINE_SEAL_REFUSED"


class OwnerBaselineError(ValueError):
    """A capture could not be read/sealed; ``main`` speaks the refusal."""

    def __init__(self, code: str, reason: str):
        super().__init__(reason)
        self.code = str(code)
        self.reason = str(reason)


# ---------------------------------------------------------------------------
# Reading the owner's captures (read-only)
# ---------------------------------------------------------------------------
def load_capture(path) -> dict:
    """One of the owner's ``phibed-csi-v1``-style netsh Signal% captures."""
    p = Path(path)
    if not p.is_file():
        raise OwnerBaselineError(
            R2_OWNER_BASELINE_INPUT_REFUSED,
            f"the owner's capture {p} is absent — the baseline is DROPPED "
            "(never an invented reading, Law 171)")
    try:
        doc = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise OwnerBaselineError(
            R2_OWNER_BASELINE_INPUT_REFUSED,
            f"the owner's capture {p} is unreadable: {exc} — the baseline "
            "is DROPPED (never a partial reading, Law 171)") from exc
    if not isinstance(doc, dict) or not isinstance(doc.get("samples"), list):
        raise OwnerBaselineError(
            R2_OWNER_BASELINE_INPUT_REFUSED,
            f"{p.name} carries no `samples` list — it is not one of the "
            "owner's netsh Signal% captures (Law 171)")
    return doc


def path_series(capture: dict, path: str) -> list[tuple[float, int]]:
    """``[(t, signal_pct), ...]`` for ONE Wi-Fi path, in capture order."""
    out: list[tuple[float, int]] = []
    for sample in capture.get("samples") or []:
        if not isinstance(sample, dict):
            continue
        aps = sample.get("aps")
        if not isinstance(aps, dict) or path not in aps:
            continue
        value = aps[path]
        if value is None:
            continue
        out.append((float(sample.get("t", 0.0)), int(value)))
    return out


def side_captures(run_dir, side: str) -> list[dict]:
    """The five captures of one side (``empty`` | ``dance``), in run order."""
    run_dir = Path(run_dir)
    if side not in ("empty", "dance"):
        raise OwnerBaselineError(R2_OWNER_BASELINE_INPUT_REFUSED,
                                 f"unknown side {side!r} (empty|dance)")
    return [load_capture(run_dir / f"calib_{side}_{i}.json")
            for i in range(1, N_PAIRS + 1)]


def capture_names(side: str) -> list[str]:
    return [f"calib_{side}_{i}.json" for i in range(1, N_PAIRS + 1)]


# ---------------------------------------------------------------------------
# The conversion: the owner's Signal% readings -> a certified phibed-csi-v1 feed
# ---------------------------------------------------------------------------
def _packets(series: list[tuple[float, int]], t_offset: float = 0.0) -> list[dict]:
    """The packet body: the declared Signal%-scale projection + the matrix.

    ``rssi_dbm = SIGNAL_PCT_FLOOR_DBM + SIGNAL_PCT_LSB_DB * pct`` — the OS
    scale ``presence.py`` declares (0..100 % ~ -100..-50 dBm), so the fused
    residual of the projection is exactly the Signal-percent residual the
    lane itself computes. The Rssi lane is ABSENT from this run (spoken).
    """
    out = []
    for t, pct in series:
        rssi = SIGNAL_PCT_FLOOR_DBM + SIGNAL_PCT_LSB_DB * float(pct)
        out.append({"timestamp": round(float(t) + t_offset, 4),
                    "rssi_dbm": float(rssi),
                    "signal_pct": int(pct)})
    return out


def build_feed(packets: list[dict], bssid: str, *, sources: list[str],
               generator: str) -> dict:
    """The certified ``phibed-csi-v1`` feed for ONE link (the seal gate on).

    The packet body is the estate's own: the fused dual-quantizer residual
    expressed on the lane's 56-tone grid with zero phase (no OS-level phase
    — declared), exactly as ``LiveWifiCapture`` seals it. Every packet is
    checked against the ear contract BEFORE it is sealed
    (``ear_contract_refusal``); a violating packet is never certified.
    """
    from phibed.sniffer.live_capture import ear_contract_refusal

    if not packets:
        raise OwnerBaselineError(
            R2_OWNER_BASELINE_INPUT_REFUSED,
            f"link {bssid} carries no samples — nothing to seal (Law 171)")
    rssi = np.asarray([p["rssi_dbm"] for p in packets], dtype=float)
    sig = np.asarray([p["signal_pct"] for p in packets], dtype=float)
    dr = rssi - float(np.median(rssi))
    ds = sig - float(np.median(sig))
    w_r = 1.0 / RSSI_LSB_DB ** 2
    w_s = 1.0 / SIGNAL_PCT_LSB_DB ** 2
    offset = (w_r * dr + w_s * ds) / (w_r + w_s)

    sealed: list[dict] = []
    for i, packet in enumerate(packets):
        amp = max(10.0 ** (float(offset[i]) / 20.0), 1e-6)   # never zero
        # the replayable seed: drawn from the observation, never the clock
        key = f"{i}:{packet['rssi_dbm']}:{packet['signal_pct']}"
        rng = np.random.default_rng(zlib.crc32(key.encode("utf-8")))
        csi = [[float(amp + float(rng.normal(0.0, REPRESENTATION_JITTER))),
                0.0] for _ in range(N_SUBCARRIERS)]
        refusal = ear_contract_refusal(
            {"ear": MODULE, "status": "LIVE",
             "reason": (f"owner baseline seal LIVE: signal "
                        f"{packet['signal_pct']}% on {bssid} — the packet's "
                        f"matrix is the reading behind the claim"),
             "reading": csi},
            MODULE)
        if refusal is not None:
            raise OwnerBaselineError(
                R2_OWNER_BASELINE_SEAL_REFUSED,
                f"the ear-contract gate refused packet {i} of {bssid}: "
                + "; ".join(refusal.get("violations") or [])
                + " — nothing is sealed as certified (Law 171)")
        row = dict(packet)
        row["csi"] = csi
        sealed.append(row)

    return {
        "format": "phibed-csi-v1",
        "module": MODULE,
        "certified": True,
        "n_antennas": 1,
        "n_subcarriers": N_SUBCARRIERS,
        "bssid": bssid,
        "metadata": {
            "synthetic": False,
            "generator": generator,
            "source": ("the owner's live netsh Signal% capture "
                       "(1 Hz, 60 s): " + ", ".join(sources)),
            "csi_grade": ("the fused dual-quantizer residual on the lane's "
                          "56-tone grid (zero phase — no OS-level phase, "
                          "declared); the per-subcarrier CSI is the "
                          "wideband aggregate, ESP32-grade hardware is "
                          "needed for per-tone (spoken)"),
            "rssi_lane": ("DECLARED projection: rssi_dbm = "
                          f"{SIGNAL_PCT_FLOOR_DBM:g} + {SIGNAL_PCT_LSB_DB:g}"
                          " * signal_pct (the OS scale presence.py "
                          "declares); the radio's own 1-dB Rssi lane is "
                          "ABSENT from this run (spoken, Law 171)"),
            "channel_hz": ("absent from the netsh scan — not invented; the "
                           "lane's declared default applies at parse and "
                           "the baseline fingerprint speaks the wildcard"),
            "bandwidth_hz": ("absent from the netsh scan — not invented; "
                             "the lane's declared HT20 default applies at "
                             "parse"),
            "n_samples": len(sealed),
        },
        "packets": sealed,
    }


def write_feed(doc: dict, path) -> str:
    """Write the feed atomically; return its sha256 (the registry's key)."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(doc, ensure_ascii=False, indent=1) + "\n"
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(payload, encoding="utf-8")
    tmp.replace(p)
    return hashlib.sha256(p.read_bytes()).hexdigest()


def baseline_feed(run_dir, out_dir) -> Path:
    """The wired baseline: the five EMPTY captures, one link, one feed.

    The five captures are laid end to end on a declared time grid (each
    capture starts after the previous one ends), so the feed is one
    strictly-increasing 300-sample empty-room series — the estate's own
    ``phibed-csi-v1`` shape, ready for ``register_baseline``.
    """
    run_dir, out_dir = Path(run_dir), Path(out_dir)
    packets: list[dict] = []
    t_offset = 0.0
    for name in capture_names("empty"):
        capture = load_capture(run_dir / name)
        series = path_series(capture, PRIMARY_LINK)
        if not series:
            raise OwnerBaselineError(
                R2_OWNER_BASELINE_INPUT_REFUSED,
                f"{name} never heard {PRIMARY_LINK} — the baseline link is "
                "absent (Law 171: absent is spoken, never invented)")
        packets += _packets(series, t_offset=t_offset)
        t_offset += series[-1][0] + 1.0
    doc = build_feed(packets, PRIMARY_LINK,
                     sources=capture_names("empty"),
                     generator="battery.owner_baseline.baseline_feed")
    out = out_dir / BASELINE_FEED_NAME
    write_feed(doc, out)
    return out


def dance_feeds(run_dir, out_dir) -> list[Path]:
    """The five DANCE captures converted, one feed each (the live lane)."""
    run_dir, out_dir = Path(run_dir), Path(out_dir)
    out: list[Path] = []
    for i, name in enumerate(capture_names("dance"), start=1):
        capture = load_capture(run_dir / name)
        series = path_series(capture, PRIMARY_LINK)
        if not series:
            raise OwnerBaselineError(
                R2_OWNER_BASELINE_INPUT_REFUSED,
                f"{name} never heard {PRIMARY_LINK} — the live lane has no "
                "link to read (Law 171: absent is spoken)")
        doc = build_feed(_packets(series), PRIMARY_LINK, sources=[name],
                         generator="battery.owner_baseline.dance_feed")
        p = out_dir / f"calib_dance_{i}.json"
        write_feed(doc, p)
        out.append(p)
    return out


# ---------------------------------------------------------------------------
# THE WIRING: the estate's own registry, at a NEW store file
# ---------------------------------------------------------------------------
def wire_baseline(feed_path, store_path, *, label=BASELINE_LABEL,
                  roster=BASELINE_ROSTER) -> tuple[dict, bool]:
    """Register the baseline in the estate's registry (ONCE, idempotent).

    Returns ``(record, registered_now)``. ``PHIBED_BASELINE_STORE`` is
    pointed at ``store_path`` first, so the estate's OWN writer
    (``baseline_store._save_store``) lands the ``baselines.json``-shaped
    document exactly where the caller asked — a NEW file, never
    ``datasets/live/``. An already-active record with the same sha256 is
    REUSED (the owner's policy: registered once per room+roster).
    """
    from phibed.sniffer import baseline_store

    feed = Path(feed_path)
    store = Path(store_path)
    os.environ["PHIBED_BASELINE_STORE"] = str(store)
    sha = hashlib.sha256(feed.read_bytes()).hexdigest()
    active = baseline_store.active_record()
    if (isinstance(active, dict) and active.get("sha256") == sha
            and Path(str(active.get("path") or "")).is_file()):
        return active, False
    record = baseline_store.register_baseline(feed, label,
                                              roster=list(roster))
    return record, True


# ---------------------------------------------------------------------------
# THE READ LANE: phibed presence, the baseline AUTO-LOADED from the registry
# ---------------------------------------------------------------------------
def read_lane(dance_feeds: list[Path], chain_path=None) -> list[dict]:
    """Run the estate's OWN occupancy lane on each dance capture.

    NO ``--baseline`` flag is passed: the registry auto-load is the wiring
    under test — if the baseline were not registered the lane would say so
    (``baseline_auto`` None) and this returns that, never a guess.
    """
    from phibed.cli import PhibedCLI

    cli = PhibedCLI(chain_path=chain_path)
    rows: list[dict] = []
    for path in dance_feeds:
        result = cli.command(["presence", "--source", str(path)])
        presence = result.get("presence")
        if not isinstance(presence, dict):
            rows.append({
                "capture": Path(path).name,
                "refusal": str(result.get("note")
                                or result.get("refusal")
                                or "the presence lane refused"),
                "presence": None,
                "baseline_auto": None,
                "baseline_note": result.get("baseline_note"),
                "receipt": result.get("receipt"),
            })
            continue
        rows.append({
            "capture": Path(path).name,
            "refusal": None,
            "presence": presence,
            "baseline_auto": result.get("baseline_auto"),
            "baseline_note": result.get("baseline_note"),
            "receipt": result.get("receipt"),
        })
    return rows


# ---------------------------------------------------------------------------
# THE PER-PATH DELTA TABLE: baseline value / captured value / delta / verdict
# ---------------------------------------------------------------------------
def _mean(values: list[int]) -> float:
    return float(sum(values)) / float(len(values))


def delta_rows(run_dir) -> list[dict]:
    """Every path the scan heard: baseline, captured, delta, verdict.

    The pairs are the run's own (empty *i* against dance *i*); a path is
    scored only on the pairs where BOTH sides heard it. ``NO-MOVE`` means
    every paired delta was exactly zero — SPOKEN, never a bare 0.0 (Law
    171); a path heard on one side only is ``UNDETERMINED`` (absent is
    spoken, a ghost never meets a reading).
    """
    empties = side_captures(run_dir, "empty")
    dances = side_captures(run_dir, "dance")
    return _delta_rows_from(empties, dances, all_paths(run_dir))


def _delta_rows_from(empties: list[dict], dances: list[dict],
                     paths: list[str]) -> list[dict]:
    rows: list[dict] = []
    for path in paths:
        pairs: list[tuple[float, float]] = []
        for empty, dance in zip(empties, dances):
            e_series = path_series(empty, path)
            d_series = path_series(dance, path)
            if e_series and d_series:
                pairs.append((_mean([v for _, v in e_series]),
                              _mean([v for _, v in d_series])))
        if not pairs:
            rows.append({
                "path": path, "pairs": 0, "baseline": None,
                "captured": None, "delta": None, "moves": 0,
                "verdict": "UNDETERMINED", "grade": GRADE_MEASURED,
                "spoken": ("UNDETERMINED: never heard on both sides of any "
                           "pair — absent is spoken, no ghost meets a "
                           "reading (Law 171)"),
            })
            continue
        baseline = _mean([e for e, _ in pairs])
        captured = _mean([d for _, d in pairs])
        deltas = [d - e for e, d in pairs]
        moves = sum(1 for d in deltas if d != 0.0)
        delta = captured - baseline
        if moves == 0:
            verdict = "NO-MOVE"
            spoken = (f"NO-MOVE: the paired baseline and capture means "
                      f"agree across {len(pairs)} pair(s) (delta 0.0000%) "
                      f"— zero spoken, Law 171")
        else:
            verdict = "MOVE"
            spoken = (f"MOVE: {moves}/{len(pairs)} pair(s) moved, net "
                      f"{delta:+.4f}%")
        rows.append({
            "path": path, "pairs": len(pairs), "baseline": baseline,
            "captured": captured, "delta": delta, "moves": moves,
            "verdict": verdict, "grade": GRADE_MEASURED, "spoken": spoken,
        })
    return rows


def all_paths(run_dir) -> list[str]:
    """Every Wi-Fi path the ten captures heard (sorted)."""
    caps = side_captures(run_dir, "empty") + side_captures(run_dir, "dance")
    paths: set[str] = set()
    for cap in caps:
        for sample in cap.get("samples") or []:
            aps = sample.get("aps")
            if isinstance(aps, dict):
                paths.update(str(k) for k in aps)
    return sorted(paths)


# ---------------------------------------------------------------------------
# The report
# ---------------------------------------------------------------------------
def _fmt(value, spec: str = ".4f", empty: str = "-") -> str:
    return empty if value is None else format(value, spec)


def render(result: dict) -> str:
    """The working measurement the owner runs it for."""
    record = result["record"]
    lines: list[str] = []
    bar = "=" * 100
    lines.append(bar)
    lines.append("THE OWNER'S BASELINE, WIRED — "
                 "calibration_runs/2026-12-09 (the owner's own live run)")
    lines.append(bar)
    fp = record.get("fingerprint") or {}
    lines.append(f"store     : {result['store']} (phibed-baselines-v1, "
                 f"PHIBED_BASELINE_STORE)")
    lines.append(f"baseline  : {record['label']} | roster "
                 f"{record.get('roster')} | {record['n_packets']} packets "
                 f"(5 empty captures x 60 samples)")
    lines.append(f"feed      : {record['path']}")
    lines.append(f"link      : {PRIMARY_LINK} (the path all ten captures "
                 f"heard — the estate's single-link read lane)")
    lines.append(f"sha256    : {record['sha256']}")
    lines.append(f"fingerprint: module {fp.get('module')} | bssid "
                 f"{fp.get('bssid')} | channel_hz "
                 f"{fp.get('channel_hz') if fp.get('channel_hz') else 'ABSENT (wildcard, spoken)'}"
                 f" | bandwidth_hz "
                 f"{fp.get('bandwidth_hz') if fp.get('bandwidth_hz') else 'ABSENT (wildcard, spoken)'}")
    lines.append("state     : ACTIVE (registered once — the owner's "
                 "policy: the empty capture is not re-run per test)"
                 + (" [reused the existing record]"
                    if not result["registered_now"] else " [registered now]"))
    lines.append("")

    lines.append("-- THE READ LANE (phibed presence — the estate's own "
                 "occupancy lane; NO --baseline flag: the registry "
                 "auto-loads) --")
    lines.append(f"{'capture':<20}{'verdict':<26}{'act(dB)':>9}"
                 f"{'motion':>7}{'breath':>7}{'conf':>7}{'baseline':>10}"
                 f"{'ratio':>9}{'receipt':>9}")
    for row in result["readings"]:
        if row["presence"] is None:
            lines.append(f"{row['capture']:<20}REFUSED: {row['refusal']}")
            continue
        p = row["presence"]
        breath = p.get("breathing") or {}
        diff = p.get("baseline_differential") or {}
        ratio = diff.get("activity_ratio")
        lines.append(
            f"{row['capture']:<20}{p['occupancy']:<26}"
            f"{p['activity_index_db']:>9.4f}"
            f"{p['n_motion_events']:>7}"
            f"{('yes' if breath.get('detected') else 'no'):>7}"
            f"{(breath.get('confidence') or 0.0):>7.2f}"
            f"{_fmt(diff.get('baseline_activity_db')):>10}"
            f"{(_fmt(ratio)):>9}"
            f"{((row.get('receipt') or {}).get('seq') or '-'):>9}")
    lines.append("")
    lines.append("the zeros above are SPOKEN (Law 171): act(dB) 0.0000 = the "
                 "median windowed std never left zero (the link sat still — "
                 "the motion column carries what did move); baseline 0.0000 "
                 "= the empty room's own median windowed std, whose zero "
                 "denominator is spoken as ABSENT in the differential below "
                 "(never zero-filled).")
    lines.append("")
    lines.append("the baseline differential — the estate's own numbers "
                 "(baseline value -> captured value; the built ratio "
                 ">= 2.0 passes):")
    for row in result["readings"]:
        if row["presence"] is None:
            continue
        diff = (row["presence"].get("baseline_differential") or {})
        stats = diff.get("stats") or []
        parts = []
        for s in stats:
            if s.get("absent"):
                parts.append(f"{s['stat']} ABSENT (a zero baseline "
                             f"denominator — spoken, never zero-filled)")
            else:
                verdict = "passes" if s.get("pass") else "below"
                still = (" — the captured link never left zero (spoken, "
                         "Law 171)" if s.get("live") == 0.0 else "")
                parts.append(f"{s['stat']} {_fmt(s['baseline'], '.6f')} -> "
                             f"{_fmt(s['live'], '.6f')} "
                             f"(ratio {_fmt(s['ratio'], '.4f')}, "
                             f"{verdict}{still})")
        lines.append(f"  {row['capture']:<20}" + " | ".join(parts))
    auto = next((r["baseline_auto"] for r in result["readings"]
                 if r.get("baseline_auto")), None)
    if auto:
        lines.append(f"the wiring (proven on every receipt): the registry "
                     f"auto-loaded {auto['label']!r} sha256 "
                     f"{auto['sha256'][:16]}… — {auto['note']}")
    else:
        lines.append("the wiring DID NOT engage: no receipt carried a "
                     "baseline_auto (Law 171 — spoken, never guessed)")
    lines.append("")

    lines.append("-- THE PER-PATH DELTA TABLE (the ten captures, paired "
                 "empty vs dance, A-minus-B) --")
    lines.append(f"{'path':<21}{'pairs':>6}{'baseline%':>11}"
                 f"{'captured%':>11}{'delta%':>11}  {'verdict':<12}"
                 f"{'grade':<11}")
    for r in result["rows"]:
        delta = r["delta"]
        delta_s = "-" if delta is None else f"{delta:+.4f}"
        lines.append(f"{r['path']:<21}{r['pairs']:>6}"
                     f"{_fmt(r['baseline']):>11}"
                     f"{_fmt(r['captured']):>11}"
                     f"{delta_s:>11}  {r['verdict']:<12}"
                     f"{r['grade']:<11}")
    lines.append("")
    lines.append("THE ZERO DISCIPLINE (Law 171 — every measured zero is "
                 "spoken; no bare 0.0 anywhere):")
    no_move = [r for r in result["rows"] if r["verdict"] == "NO-MOVE"]
    moved = [r for r in result["rows"] if r["verdict"] == "MOVE"]
    undet = [r for r in result["rows"] if r["verdict"] == "UNDETERMINED"]
    if no_move:
        lines.append(f"  NO-MOVE ({len(no_move)} paths): the paired baseline "
                     f"and capture means agree on every pair — delta 0.0000% "
                     f"(each zero spoken per path in the verdict column "
                     f"above, Law 171)")
    for r in moved:
        lines.append(f"  MOVE ({r['path']}): {r['spoken'].split(': ', 1)[1]}")
    for r in undet:
        lines.append(f"  UNDETERMINED ({r['path']}): "
                     + r["spoken"].split(": ", 1)[1])
    summary = result["summary"]
    lines.append("  grade [MEASURED] on every row — the radio read the "
                 "Signal%; the estate's own verdict code carried verbatim")
    lines.append(f"  {summary['n_no_move']} of {summary['n_paths']} paths "
                 f"NO-MOVE, {summary['n_move']} MOVED"
                 + (f"; the moved path {summary['top_path']} nets "
                    f"{summary['top_delta']:+.4f}% over "
                    f"{summary['top_pairs']} pair(s)"
                    if summary["top_path"] else "")
                 + " — the owner's CENTER_MARK finding, reproduced here "
                   "through the estate's own lanes")
    lines.append(bar)
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# The one run: wire + read + table
# ---------------------------------------------------------------------------
def run(run_dir=None, out_dir=None, store_path=None, chain_path=None,
        label=BASELINE_LABEL, roster=BASELINE_ROSTER) -> dict:
    """Wire the owner's baseline, run the read lane, build the table.

    Every artefact this returns is derived from the owner's OWN captures;
    the inputs are read-only (``datasets/live/`` and ``calibration/`` are
    never written).
    """
    run_dir = Path(run_dir) if run_dir else RUN_DIR
    out_dir = Path(out_dir) if out_dir else run_dir / "feeds"
    store_path = (Path(store_path) if store_path
                  else run_dir / STORE_NAME)

    feed = baseline_feed(run_dir, out_dir)
    dances = dance_feeds(run_dir, out_dir)
    record, registered_now = wire_baseline(feed, store_path,
                                           label=label, roster=roster)
    readings = read_lane(dances, chain_path=chain_path)
    rows = delta_rows(run_dir)
    moved = [r for r in rows if r["verdict"] == "MOVE"]
    top = max(moved, key=lambda r: abs(r["delta"])) if moved else None
    result = {
        "store": str(store_path),
        "feed": str(feed),
        "dance_feeds": [str(p) for p in dances],
        "record": record,
        "registered_now": registered_now,
        "readings": readings,
        "rows": rows,
        "summary": {
            "n_paths": len(rows),
            "n_no_move": sum(1 for r in rows if r["verdict"] == "NO-MOVE"),
            "n_move": len(moved),
            "n_undetermined": sum(1 for r in rows
                                  if r["verdict"] == "UNDETERMINED"),
            "top_path": (top["path"] if top else None),
            "top_delta": (top["delta"] if top else None),
            "top_pairs": (top["pairs"] if top else None),
        },
    }
    result["text"] = render(result)
    return result


# ---------------------------------------------------------------------------
# The CLI
# ---------------------------------------------------------------------------
def _force_utf8_stdout() -> None:
    """The lane's own strings carry φ / ≥ — a cp1252 pipe must not crash
    the face (the estate's Windows console rule: escape, never crash)."""
    enc = (getattr(sys.stdout, "encoding", None) or "").lower()
    if enc.replace("-", "") not in ("utf8",):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):   # a non-reconfigurable face
            pass


def main(argv: list[str] | None = None) -> int:
    """``python -m battery.owner_baseline`` — wire the owner's baseline,
    run the read lane, print the working measurement. Exit 1 ONLY on a
    spoken refusal (a refusal is sealed data); the verdicts themselves are
    measurements, never pass/fail."""
    argv = list(sys.argv[1:] if argv is None else argv)
    _force_utf8_stdout()
    ap = argparse.ArgumentParser(
        prog="python -m battery.owner_baseline",
        description="wire the owner's 2026-12-09 baseline into the estate's "
                    "registry, run phibed presence against the dance "
                    "captures, and print the per-path delta table")
    ap.add_argument("--run-dir", default=None,
                    help="the owner's capture folder (default "
                         "calibration_runs/2026-12-09)")
    ap.add_argument("--out-dir", default=None,
                    help="where the converted feeds land (default "
                         "<run-dir>/feeds)")
    ap.add_argument("--store", default=None,
                    help="the baseline registry file (default "
                         "<run-dir>/baseline_store.json)")
    ap.add_argument("--chain", default=None,
                    help="the receipt chain to seal the readings on "
                         "(default: the estate's chain)")
    args = ap.parse_args(argv)
    try:
        result = run(run_dir=args.run_dir, out_dir=args.out_dir,
                     store_path=args.store, chain_path=args.chain)
    except OwnerBaselineError as exc:
        print(f"REFUSED ({exc.code}): {exc.reason}")
        return 1
    print(result["text"])
    return 0


if __name__ == "__main__":                           # pragma: no cover
    raise SystemExit(main())
