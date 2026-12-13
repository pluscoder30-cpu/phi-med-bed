# phibed/sniffer/baseline_store.py
# -*- coding: utf-8 -*-
"""phibed/sniffer/baseline_store.py — the PERSISTENT BASELINE registry.

THE POLICY (2026-11-22, the owner's ruling): the empty-room baseline is
registered ONCE per (room, person-roster) and stays active across sessions.
It is NOT re-captured per test. The registered baseline is AUTO-LOADED by
the ``room`` / ``people`` / ``presence`` lanes whenever ``--baseline`` is
absent — so a session never re-runs the empty-room ritual unless the room
actually changed.

THE RE-REGISTRATION TRIGGERS (spoken, never guessed):

 * the rig MOVES to a new room (the multipath geometry changes completely);
 * the AP or the CHANNEL changes (a different BSSID / channel_hz — a
   different field);
 * the PERSON ROSTER changes permanently (a second habitual occupant —
   the "empty room" state itself changes);
 * the furniture arrangement changes materially.

THE FINGERPRINT: the match is on the feed HEADER — module, channel_hz,
bandwidth_hz, and bssid when BOTH sides carry it (the BSSID pins the AP;
captures before 2026-11-22 omit it and match as a declared wildcard, the
caveat spoken). A mismatched active baseline is NOT silently consumed: the
lane proceeds WITHOUT a baseline (the motion-only reading) and SAYS SO.

THE HONESTY (Law 171): the registry never invents a baseline; a missing or
mismatched store degrades to the built behaviour with the reason spoken.
The roster is BOOKKEEPING (labels), not detection: the field does not
pretend to count souls it has not been introduced to.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Optional

STORE_VERSION = "phibed-baselines-v1"

#: The default registry path (campaign-root relative, like the live feeds).
DEFAULT_STORE_PATH = Path("datasets/live/baselines.json")

#: The capture header fields the fingerprint matches on.
FINGERPRINT_FIELDS = ("module", "channel_hz", "bandwidth_hz")


class BaselineRegistryError(ValueError):
    """A baseline registration is malformed; the caller speaks the refusal."""


def _campaign_root() -> Path:
    """The campaign root (this module -> ``sniffer`` -> ``phibed`` -> root)."""
    return Path(__file__).resolve().parents[2]


def carried_store_path() -> Path:
    """The registry the package CARRIES: the owner's registered baseline
    store from the 2026-12-09 calibration run
    (``calibration_runs/2026-12-09/baseline_store.json``, wired by
    ``battery/owner_baseline.py``). It stands in the tree as delivered —
    a read-only registered record, never a runtime write target chosen
    over a live store that stands."""
    return _campaign_root() / "calibration_runs" / "2026-12-09" / STORE_NAME


#: The carried store's file name (the same shape as the live registry).
STORE_NAME = "baseline_store.json"


def store_path() -> Path:
    """The registry path (``PHIBED_BASELINE_STORE`` overrides the default).

    Resolution, in order: the ``PHIBED_BASELINE_STORE`` override, exactly
    as given; the live registry (``datasets/live/baselines.json``) when
    it stands; the CARRIED registered store
    (:func:`carried_store_path`) when no live registry stands — the
    delivered package's active registered baseline is the calibration
    run's, and a desk with no live registry yet reads THAT record rather
    than none (its feed is resolved by :func:`resolve_record_path` and
    verified against the record's own sha256 there). When neither
    stands, the default live path is returned (an empty registry)."""
    import os
    override = os.environ.get("PHIBED_BASELINE_STORE")
    if override:
        return Path(override)
    if DEFAULT_STORE_PATH.is_file():
        return DEFAULT_STORE_PATH
    carried = carried_store_path()
    if carried.is_file():
        return carried
    return DEFAULT_STORE_PATH


def resolve_record_path(rec: dict) -> str:
    """The feed path a registered record names, resolved on THIS desk.

    A record registered on another desk carries that desk's absolute
    path (the 2026-12-09 record's is a Windows path). When the recorded
    path does not stand here, the campaign-relative tail of the recorded
    path (everything after the ``17_PHI_BED_CAMPAIGN`` segment) is
    resolved against this package's campaign root, and the resolved
    file is used ONLY when its sha256 equals the record's own
    ``sha256`` — the record's identity is its hash, never its spelling
    (Law 171). When no resolution verifies, the recorded path is
    returned unchanged and the caller's refusal grammar speaks it."""
    recorded = str((rec or {}).get("path") or "")
    if not recorded:
        return recorded
    p = Path(recorded)
    if p.is_file():
        return recorded
    parts = [seg for seg in recorded.replace("\\", "/").split("/")
             if seg not in ("", ".")]
    rel: list = []
    if "17_PHI_BED_CAMPAIGN" in parts:
        rel = parts[parts.index("17_PHI_BED_CAMPAIGN") + 1:]
    elif not p.is_absolute():
        rel = parts
    if rel:
        candidate = _campaign_root().joinpath(*rel)
        if candidate.is_file():
            want = str((rec or {}).get("sha256") or "")
            if not want or hashlib.sha256(
                    candidate.read_bytes()).hexdigest() == want:
                return str(candidate)
    return recorded


def _load_store() -> dict:
    p = store_path()
    if not p.is_file():
        return {"version": STORE_VERSION, "active": None,
                "baselines": []}
    try:
        doc = json.loads(p.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        raise BaselineRegistryError(
            f"the baseline registry is unreadable: {exc}") from exc
    if not isinstance(doc, dict) or not isinstance(
            doc.get("baselines"), list):
        raise BaselineRegistryError(
            "the baseline registry is malformed (no baselines list)")
    return doc


def _save_store(doc: dict) -> None:
    p = store_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")


def header_fingerprint(doc: dict) -> dict:
    """The feed header's fingerprint fields (the + bssid when present)."""
    if not isinstance(doc, dict):
        raise BaselineRegistryError("a feed document must be a JSON object")
    fp = {k: doc.get(k) for k in FINGERPRINT_FIELDS}
    bssid = doc.get("bssid")
    if isinstance(bssid, str) and bssid and bssid != "unknown":
        fp["bssid"] = bssid
    return fp


def fingerprint_match(rec_fp: dict, live_fp: dict) -> tuple[bool, list]:
    """The fingerprint verdict: matched? + the spoken reasons.

    Every present field must agree; a field absent on EITHER side is a
    wildcard (matched, with the caveat counted). The bssid agrees only
    when both carry it (the pre-2026-11-22 captures omit it).
    """
    reasons = []
    for k in FINGERPRINT_FIELDS:
        a, b = rec_fp.get(k), live_fp.get(k)
        if a is None or b is None:
            reasons.append(f"{k}: wildcard (absent on one side)")
        elif a != b:
            return False, [f"{k}: {a!r} != {b!r} (the room/link changed)"]
    ra, la = rec_fp.get("bssid"), live_fp.get("bssid")
    if ra is not None and la is not None and ra != la:
        return False, [f"bssid: {ra!r} != {la!r} (a different access point)"]
    if ra is None or la is None:
        reasons.append("bssid: wildcard (absent on one side)")
    return True, reasons


def register_baseline(path, label: str,
                      roster: Optional[list] = None) -> dict:
    """Validate + register + activate a baseline feed. Returns the record.

    Raises ``BaselineRegistryError`` on a missing/malformed/uncertified
    feed — the caller speaks the refusal (never a partial registration).
    """
    from phibed.ears.wifi_ear import CERTIFIED_MODULES
    p = Path(str(path))
    if not p.is_file():
        raise BaselineRegistryError(f"baseline feed not found: {p}")
    try:
        doc = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise BaselineRegistryError(
            f"baseline feed is not valid JSON: {exc}") from exc
    pk = doc.get("packets") if isinstance(doc, dict) else None
    if not isinstance(pk, list) or not pk:
        raise BaselineRegistryError("the baseline feed carries no packets")
    module = str(doc.get("module", ""))
    if doc.get("certified") is not True or module not in CERTIFIED_MODULES:
        raise BaselineRegistryError(
            f"the baseline feed's module {module!r} is not "
            "factory-certified; foreign feeds are refused by the "
            "allowlist (doc 02 A4/A20)")
    if not label or not str(label).strip():
        raise BaselineRegistryError(
            "a baseline needs a --label (the room it belongs to)")
    import datetime
    rec = {
        "label": str(label).strip(),
        "roster": [str(r).strip() for r in (roster or [])
                   if str(r).strip()],
        "path": str(p),
        "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
        "n_packets": len(pk),
        "fingerprint": header_fingerprint(doc),
        "registered_t_iso": datetime.datetime.now(
            datetime.timezone.utc).isoformat(timespec="seconds"),
        "active": True,
    }
    store = _load_store()
    for old in store["baselines"]:
        old["active"] = False
    store["baselines"].append(rec)
    store["active"] = rec["sha256"]
    _save_store(store)
    return rec


def active_record() -> Optional[dict]:
    """The active registered baseline (None when retired/unregistered)."""
    store = _load_store()
    want = store.get("active")
    for rec in store["baselines"]:
        if rec.get("sha256") == want and rec.get("active"):
            return rec
    return None


def retire_active(reason: str = "") -> Optional[dict]:
    """Retire the active baseline (the store remembers it, inactive)."""
    store = _load_store()
    want = store.get("active")
    out = None
    for rec in store["baselines"]:
        if rec.get("sha256") == want and rec.get("active"):
            rec["active"] = False
            rec["retired_reason"] = str(reason or "unspecified")
            out = rec
    if out is not None:
        store["active"] = None
        _save_store(store)
    return out


def resolve_for_document(doc: dict) -> tuple[Optional[dict], Optional[str]]:
    """The AUTO-LOADER: the active baseline for this live feed, or None.

    Returns ``(record, note)``. ``(None, None)`` = no baseline registered
    (the built behaviour, spoken by the caller). ``(None, note)`` = an
    active baseline exists but does NOT match this feed's fingerprint —
    the caller proceeds WITHOUT it and speaks the note (Law 171).
    ``(rec, note)`` = matched; the note carries the wildcard caveats.
    """
    rec = active_record()
    if rec is None:
        return None, None
    ok, reasons = fingerprint_match(rec.get("fingerprint") or {},
                                    header_fingerprint(doc))
    if not ok:
        return None, (
            "the registered baseline does NOT match this feed ("
            + "; ".join(reasons)
            + ") — the lane runs WITHOUT a baseline (the motion-only "
              "reading); re-register the baseline for the new room/link "
              "(``baseline --register ...``)")
    wild = [r for r in reasons if "wildcard" in r]
    note = ("the active registered baseline AUTO-LOADED: "
            f"label {rec['label']!r} (registered "
            f"{rec['registered_t_iso']}; roster "
            f"{rec.get('roster') or ['unlisted']})"
            + ("; " + "; ".join(wild) if wild else ""))
    return rec, note
