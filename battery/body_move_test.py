# -*- coding: utf-8 -*-
"""battery/body_move_test.py — THE BODY-MOVE TEST KIT (the five pairs).

The owner's brief (verbatim): *"The before and after will do five of them.
So you have five different before and afters to measure from. One where the
room's silent, one where I'm moving. And we'll have such ten total."*  Five
pairs = TEN captures through the estate's REAL capture lane
(``phibed/sniffer/live_capture.py::LiveWifiCapture`` — the exact lane that
made ``datasets/live/heal_before.json`` + ``heal_after.json`` (via
``squad_heal_full.py``), ``cont_before`` + ``cont_after`` (via
``continuous_heal.py``) and ``hold_0`` + ``hold_120`` (via the CLI's
``hold --live``)), each pair bracketing ONE stated condition, each scored by
the estate's own ``phibed/verify_delta`` — the five-lamp direction-of-change
comparator (γ = 0.0118 imported from ``phibed.GAMMA``, never re-spelled).

THE FIELD DOCTOR IDENTITY: the device is HARDWARE; the verdict is
``[MEASURED]``.  The kit MEASURES, never asserts: every number it scores is
read from the estate's own lanes, every grade it prints is the producing
lane's OWN verdict code carried VERBATIM (the radio's physical lane speaks
``[MEASURED]``; the read lane grades its per-rung projection ``[DECLARED]``
— a deterministic function of the capture bytes; the treatment lane grades
its readings ``[DECLARED]``).  Verdict codes only — the kit never invents a
grade, never upgrades one, and a REFUSAL IS SEALED DATA (the R2 grammar:
code + spoken reason, verdict ``UNMEASURED``, zero moved — never a
fabricated reading).  THE PYTHON KILL LAW binds: this kit never kills python
(it manages no processes at all; the estate's services are never touched).

THE FIVE NAMED PAIRS (the registry below — the owner can rename them; the
registry is data, not code):

  silent         the room silent, nothing between the captures — THE
                 CONTROL: zero motion is the honest expectation.
  moving         the owner moving between the captures.
  treat_repair   ``decoherence_repair`` applied between the captures.
  treat_splice   ``digit_splice`` applied between the captures.
  treat_scale    ``scale_cascade`` applied between the captures.

EACH PAIR: the ``before`` capture -> the condition (the work / the motion) ->
the ``after`` capture -> the measurement.  The registry declares each pair's
READING LANE — where that condition's per-structure readings live in the
estate (spoken in every output, never silent):

  * ``capture``  — the room conditions (silent, moving): the body readings
    are the READ LANE's per-rung field-carried coherences over the pair's
    two captures (``phibed.internal.read_lane.bind_capture`` — "a
    deterministic function of the capture"), addressed per structure through
    the atlas book's declared ``primary_rung``; the room's PHYSICAL lane
    (``phibed.nanobots.telemetry.wifi_physiology`` — the radio's own
    motion read) rides along as CONTEXT, never merged into the verdict
    (telemetry's law: each lane carries its OWN verdict code).
  * ``treatment`` — the treatment pairs: the body readings are the estate's
    OWN treatment mission rows (``battery.treatment_harness``'s step +
    reading lift over ``phibed.nanobots.treatments`` — the same before/after
    ``treatment_harness`` and ``phibed/recall.py`` score), re-derived
    deterministically at measure time; the ten captures bracket the run.

THE BAR (the ≥1-structure-moving-≥γ criterion): a structure counts as MOVED
only when ``|delta| >= γ = 0.0118`` WITH the sign TOWARD the plan's target
— the exact semantics ``battery/live_harness.py`` pins (reimplemented here
with the imported γ; this kit never imports or touches that file).  Sub-γ
"motion" is COASTED and NOT counted, motion AWAY is REGRESSED and NOT
counted, an at-target static reading (delta 0) is NOT motion, an absent
marker is UNMEASURED and never meets a ghost.  The zero-motion ``silent``
control must score honest UNVERIFIED / zero; the ``moving`` and treatment
pairs show real motion IF IT EXISTS — the kit reports what the lanes
measured, whatever that is.

THE COMMANDS (the owner's run-sheet is ``protocol()``; also printed by
``python -m battery.body_move_test protocol``)::

    python -m battery.body_move_test capture --pair silent --side before
    (nothing between — the room stays silent)
    python -m battery.body_move_test capture --pair silent --side after
    ... five pairs, ten captures ...
    python -m battery.body_move_test measure     # the table over all five

The ONE-COMMAND face — the runner runs every beat, the owner just MOVES
(the brief: *"you're going to run it all in one thing ... 30 second
weights in between ... five each but ten total"*)::

    python -m battery.body_move_test run [--duration N] [--wait N] [--dry]

THE OWNER'S OWN RUN — score the ten captures they already took (their zip
``assembler/CALIBRATION_RUN_2026-12-09.zip``, extracted at
``calibration_runs/2026-12-09/``): five pairs, ``calib_empty_N.json`` ->
BEFORE (the owner out of the middle) and ``calib_dance_N.json`` -> AFTER
(the owner moving at the middle), labelled ``owner_pair_1..5`` under the
registry's OWN ``moving`` condition.  This face READS ONLY: no capture
path is ever invoked (the radio lane is never touched — proven by a test
whose capture seam raises if touched)::

    python -m battery.body_move_test score-owner [--owner-dir DIR] [--work-dir DIR]

``run`` walks the five pairs in order speaking each beat (the estate's
law-baked voice when it works headless, the loud console line always),
waits ``--wait`` seconds (default 30) between the beats, captures through
this kit's own ``capture()`` (label + manifest), runs the treatment
between the treatment pairs' captures via ``battery.treatment_harness``,
then ``measure()`` and the table.  ``--dry`` rehearses the whole sequence
— every line prints, nothing waits/captures/runs/measures, exit 0.

The captures land in ``datasets/body_move/`` (a NEW folder — the estate's
``datasets/live/`` recordings are NEVER rewritten), each file labelled in
its own body (``body_move`` block: pair/side/condition/lane) + recorded in
the beside-manifest ``manifest.json``.  ``dry-run`` scores a SYNTHETIC pair
through the measurement and prints the table (the kit's own gate).
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

#: The campaign root (battery/ -> campaign); the bootstrap every battery
#: module carries so ``phibed`` resolves whichever way the module is run.
CAMPAIGN_DIR = Path(__file__).resolve().parents[1]
if str(CAMPAIGN_DIR) not in sys.path:
    sys.path.insert(0, str(CAMPAIGN_DIR))

from phibed import C_CRIT, C_TARGET, GAMMA, PHI_INV, VOID_GUARD  # noqa: E402
from phibed.campaign import VERDICT_CODES  # noqa: E402
from phibed.verify_delta import (  # noqa: E402
    V_UNMEASURED, verify)

#: The exact constants (asserted; the kit never binds a rounded copy — the
#: identity's rule: the floors never zero, C_crit is NEVER
#: ``phi_constants.C_CRIT``).
assert PHI_INV == 0.6180339887498949
assert VOID_GUARD == PHI_INV ** 3          # phi^-3 = 0.23606797749979
assert C_CRIT == 0.563263                  # engine.constants, never phi_constants
assert C_TARGET == 0.95
assert GAMMA == 0.0118

#: The estate's grade vocabulary, imported — the kit prints verdict codes
#: ONLY, and never invents one.
assert "[MEASURED]" in VERDICT_CODES and "[DECLARED]" in VERDICT_CODES
GRADE_MEASURED = "[MEASURED]"
GRADE_DECLARED = "[DECLARED]"

#: The refusal codes this kit owns (house grammar: code string, spoken
#: reason, refusal returned AS DATA — never raised at the owner).
R2_BODY_MOVE_CAPTURE_REFUSED = "R2_BODY_MOVE_CAPTURE_REFUSED"
R2_BODY_MOVE_TREATMENT_REFUSED = "R2_BODY_MOVE_TREATMENT_REFUSED"
R2_BODY_MOVE_ATLAS_REFUSED = "R2_BODY_MOVE_ATLAS_REFUSED"

#: The capture folder — a NEW folder; ``datasets/live/`` is never written.
BODY_MOVE_DIR = CAMPAIGN_DIR / "datasets" / "body_move"

#: The two sides of a pair.
SIDES = ("before", "after")

#: The capture default: 45 s, the ``heal_before``/``heal_after`` pair's
#: own duration (the pair precedent this kit clones).
DEFAULT_DURATION_S = 45.0

#: The run face's wait default: the owner's ~30 seconds between the beats
#: (the brief: "30 second weights in between").
DEFAULT_WAIT_S = 30.0

#: The label schema tag a kit capture carries in its own body.
LABEL_SCHEMA = "phibed/body-move-capture-v1"
#: The manifest schema tag (the beside-manifest record of the ten).
MANIFEST_SCHEMA = "phibed/body-move-manifest-v1"


# ---------------------------------------------------------------------------
# The registry (the five named pairs — data the owner can rename)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class PairSpec:
    """One named pair: its condition, its declared reading lane, and the
    line the owner runs BETWEEN the two captures (the protocol)."""

    key: str
    condition: str
    lane: str                 # "capture" | "treatment"
    treatment: str | None     # the treatment registry key (lane "treatment")
    between: str              # what happens between before and after


def _treatment_between(treatment: str) -> str:
    """The estate's own runner for ONE treatment — the apply lane between
    the captures (``battery/treatment_harness.py``'s declared runner)."""
    return f"python -m battery.treatment_harness --treatment {treatment}"


#: THE FIVE NAMED PAIRS, in the owner's declared order.
PAIRS: dict[str, PairSpec] = {
    "silent": PairSpec(
        key="silent",
        condition="the room silent, nothing between (the control)",
        lane="capture", treatment=None,
        between="nothing between - the room stays silent (the control)"),
    "moving": PairSpec(
        key="moving",
        condition="the owner moving between the captures",
        lane="capture", treatment=None,
        between="the owner moves around the room now"),
    "treat_repair": PairSpec(
        key="treat_repair",
        condition="decoherence_repair applied between",
        lane="treatment", treatment="decoherence_repair",
        between=_treatment_between("decoherence_repair")),
    "treat_splice": PairSpec(
        key="treat_splice",
        condition="digit_splice applied between",
        lane="treatment", treatment="digit_splice",
        between=_treatment_between("digit_splice")),
    "treat_scale": PairSpec(
        key="treat_scale",
        condition="scale_cascade applied between",
        lane="treatment", treatment="scale_cascade",
        between=_treatment_between("scale_cascade")),
}


def lane_desc(spec: PairSpec) -> str:
    """The pair's declared reading lane, spoken (never silent)."""
    if spec.lane == "capture":
        return ("capture - the read lane's per-rung field-carried "
                "coherences over this pair's two captures")
    return ("treatment - the estate's " + str(spec.treatment)
            + " mission rows (the treatment lane's own before/after)")


def _validate(pair: str, side: str) -> None:
    """Name the offender — the kit never guesses a pair or a side."""
    if pair not in PAIRS:
        raise ValueError(f"unknown body-move pair {pair!r} (known: "
                         f"{', '.join(PAIRS)})")
    if side not in SIDES:
        raise ValueError(f"unknown capture side {side!r} (known: "
                         f"{', '.join(SIDES)})")


def capture_path(pair: str, side: str, directory=None) -> Path:
    """The capture file for one side of one pair: ``<pair>_<side>.json`` —
    the label is IN THE NAME, and the folder defaults to
    ``datasets/body_move/`` (``datasets/live`` is never touched)."""
    _validate(pair, side)
    base = Path(directory) if directory is not None else BODY_MOVE_DIR
    return base / f"{pair}_{side}.json"


# ---------------------------------------------------------------------------
# The label + the manifest (the ten captures are labelled, spoken, recorded)
# ---------------------------------------------------------------------------
def _atomic_write_json(path: Path, doc: dict) -> None:
    """Write JSON through the temp-twin + replace guard (the estate's
    Windows transient-lock pattern: retry, never skip a write)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(doc, ensure_ascii=False),
                   encoding="utf-8")
    for attempt in range(4):
        try:
            tmp.replace(path)
            return
        except PermissionError:
            if attempt == 3:
                raise
            import time as _time
            _time.sleep(0.1)


def label_capture(path, pair: str, side: str, *, duration_s=None,
                  captured_utc=None) -> dict:
    """Stamp a kit capture with ITS LABEL, in its own body + the manifest.

    The label block (``body_move``) carries the pair, the side, the
    condition and the declared lane — the file is self-describing, so a
    capture that left the kit can still say whose it is (Law 171: the
    provenance rides the record).  The beside-manifest ``manifest.json``
    records the same fields keyed by filename (a re-capture of the same
    side UPDATES its entry — the newest capture is the record).  Returns
    the stamped block.
    """
    _validate(pair, side)
    spec = PAIRS[pair]
    p = Path(path)
    doc = json.loads(p.read_text(encoding="utf-8"))
    block = {
        "schema": LABEL_SCHEMA,
        "pair": pair,
        "side": side,
        "condition": spec.condition,
        "lane": lane_desc(spec),
        "treatment": spec.treatment,
        "duration_s": (None if duration_s is None else float(duration_s)),
        "captured_utc": (captured_utc
                         if captured_utc is not None
                         else datetime.now(timezone.utc).isoformat()),
    }
    doc["body_move"] = block
    _atomic_write_json(p, doc)
    _manifest_record(p, block, n_packets=len(doc.get("packets") or []))
    return block


def read_label(path) -> dict | None:
    """The capture's own ``body_move`` label block, or None (absent is
    spoken by the CALLER — this face only reads).  An unreadable or
    malformed file raises the OSError/ValueError it earned (the callers in
    ``measure`` turn it into a spoken refusal)."""
    p = Path(path)
    doc = json.loads(p.read_text(encoding="utf-8"))
    block = doc.get("body_move")
    if not isinstance(block, dict) or block.get("schema") != LABEL_SCHEMA:
        return None
    return block


def _manifest_path(directory) -> Path:
    return Path(directory) / "manifest.json"


def _manifest_record(path: Path, block: dict, n_packets: int) -> None:
    """Upsert the capture's entry in the beside-manifest record.  A
    manifest that exists but is malformed REFUSES the label loudly — the
    record is never silently discarded (Law 171)."""
    mpath = _manifest_path(path.parent)
    if mpath.exists():
        try:
            manifest = json.loads(mpath.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise ValueError(
                f"the body-move manifest {mpath} is unreadable or "
                f"malformed ({exc}) — the label REFUSES rather than "
                f"silently discarding the record (Law 171)") from exc
        if not isinstance(manifest, dict) or \
                manifest.get("schema") != MANIFEST_SCHEMA or \
                not isinstance(manifest.get("captures"), list):
            raise ValueError(
                f"the body-move manifest {mpath} is not a body-move "
                f"manifest (expected schema {MANIFEST_SCHEMA!r} with a "
                f"captures list) — the label REFUSES rather than "
                f"overwriting the record (Law 171)")
    else:
        manifest = {"schema": MANIFEST_SCHEMA, "captures": []}
    entry = {
        "file": path.name,
        "pair": block.get("pair"),
        "side": block.get("side"),
        "condition": block.get("condition"),
        "lane": block.get("lane"),
        "treatment": block.get("treatment"),
        "duration_s": block.get("duration_s"),
        "captured_utc": block.get("captured_utc"),
        "n_packets": int(n_packets),
    }
    captures = [e for e in manifest["captures"]
                if not (isinstance(e, dict) and e.get("file") == path.name)]
    captures.append(entry)
    manifest["captures"] = captures
    _atomic_write_json(mpath, manifest)


# ---------------------------------------------------------------------------
# The capture (the estate's OWN lane — heal_before/heal_after's lane)
# ---------------------------------------------------------------------------
def capture(pair: str, side: str, *, duration: float = DEFAULT_DURATION_S,
            directory=None) -> dict:
    """Take ONE named capture through the estate's real capture lane.

    ``LiveWifiCapture`` (the Intel AX210's own per-poll reads, the lane
    that made ``heal_before``/``heal_after``) records the room for
    ``duration`` seconds into ``<pair>_<side>.json``, then the label is
    stamped (the file + the manifest).  A non-positive duration, a capture
    that read NO packets (the adapter absent), or an unlabelable file is a
    REFUSAL AS DATA (``R2_BODY_MOVE_CAPTURE_REFUSED``) — absent is spoken,
    never invented (Law 171).
    """
    _validate(pair, side)
    spec = PAIRS[pair]
    try:
        dur = float(duration)
    except (TypeError, ValueError):
        return _refusal(R2_BODY_MOVE_CAPTURE_REFUSED,
                        f"the capture duration {duration!r} is not a "
                        f"number of seconds — the capture is REFUSED")
    if not dur > 0.0:
        return _refusal(R2_BODY_MOVE_CAPTURE_REFUSED,
                        f"the capture duration {dur!r} is not positive — "
                        f"a zero-second capture is REFUSED (never an "
                        f"empty record, Law 171)")
    from phibed.sniffer.live_capture import LiveWifiCapture  # noqa: PLC0415

    path = capture_path(pair, side, directory)
    cap = LiveWifiCapture(path)
    summary = cap.run(duration_s=dur, status_every=1000)
    n_packets = int(summary.get("n_packets", 0))
    if n_packets == 0:
        return _refusal(
            R2_BODY_MOVE_CAPTURE_REFUSED,
            f"the {side} capture for pair {pair!r} read NO packets (the "
            f"adapter is absent or not connected) — the capture is "
            f"DROPPED, never an invented record (Law 171)")
    try:
        label = label_capture(path, pair, side, duration_s=dur)
    except (OSError, ValueError) as exc:
        return _refusal(R2_BODY_MOVE_CAPTURE_REFUSED,
                        f"the {side} capture {path} could not be labelled "
                        f"({exc}) — the capture is REFUSED (an unlabelled "
                        f"capture is not one of the kit's ten, Law 171)")
    rssis = [p["rssi_dbm"] for p in cap.packets]
    return {"ok": True, "refused": False, "pair": pair, "side": side,
            "path": str(path), "condition": spec.condition,
            "lane": lane_desc(spec), "n_packets": n_packets,
            "duration_s": dur,
            "rssi_min_dbm": min(rssis), "rssi_max_dbm": max(rssis),
            "label": label,
            "spoken": [f"captured {pair}/{side} -> {path} ({n_packets} "
                       f"packets, {dur:g} s, RSSI {min(rssis)}.."
                       f"{max(rssis)} dBm) — the label is stamped in the "
                       f"file and the manifest"]}


def _refusal(code: str, reason: str) -> dict:
    """The sealed-refusal envelope (the R2 grammar, returned AS DATA)."""
    return {"refused": True, "code": code, "reason": reason}


# ---------------------------------------------------------------------------
# The measurement (the estate's own verify_delta + the ≥γ motion bar)
# ---------------------------------------------------------------------------
def _is_number(value) -> bool:
    """True for a real numeric reading (``bool`` is an ``int`` — excluded)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _sign(x: float) -> int:
    return (x > 0.0) - (x < 0.0)


def moved_toward_target(row) -> bool:
    """The ≥1-structure-moving-≥γ BAR: does this row carry REAL measured
    motion toward the target?

    ``|delta| >= γ = 0.0118`` (Law 206 — motion-on-paper below γ is noise)
    WITH ``sign(delta) == sign(target − before)``.  An at-target static
    reading (delta 0) is NOT motion: the bed must MEASURE the body move,
    never merely hold it (Law 171).  This is the exact bar
    ``battery/live_harness.py`` pins — reimplemented here with the imported
    γ so this kit never imports or touches that file.
    """
    if not isinstance(row, dict):
        return False
    delta, before, target = (row.get("delta"), row.get("before"),
                             row.get("target"))
    if not all(_is_number(v) for v in (delta, before, target)):
        return False
    if abs(delta) < GAMMA:
        return False
    return _sign(delta) == _sign(target - before)


def score_pair(before: dict, after: dict, plan: dict) -> dict:
    """Score ONE pair: the estate's verify_delta over the pair's
    per-structure before/after, PLUS the motion bar.

    Returns verify's own verdict table (``structures`` with per-structure
    before/after/delta/lamp/spoken, the aggregate ``verdict``, the imported
    ``C_TARGET``/``gamma``) extended with:

        ``n_moved``  how many structures carried real measured motion
                     ``|delta| >= γ`` TOWARD the target;
        ``moved``    those structure names;
        ``bar_met``  ``n_moved >= 1`` — the kit's motion bar.

    Pure: no IO, no clock — the comparator's own purity kept.
    """
    result = verify(before, after, plan)
    moved = [name for name, row in result["structures"].items()
             if moved_toward_target(row)]
    return {**result, "n_moved": len(moved), "moved": moved,
            "bar_met": len(moved) >= 1}


# -- the two reading lanes -----------------------------------------------------
def _load_labelled_capture(pair: str, side: str, path: Path):
    """Gate ONE capture: present -> labelled for THIS pair/side -> parses
    through the estate's own loader.  Returns ``(loaded, None)`` or
    ``(None, refusal)`` — every miss a spoken R2 refusal, never a guess.
    """
    if not path.is_file():
        return None, _refusal(
            R2_BODY_MOVE_CAPTURE_REFUSED,
            f"the {side} capture {path} is ABSENT — the pair's bracket is "
            f"incomplete; the measurement is DROPPED, never invented "
            f"(Law 171)")
    try:
        label = read_label(path)
    except (OSError, ValueError) as exc:
        return None, _refusal(
            R2_BODY_MOVE_CAPTURE_REFUSED,
            f"the {side} capture {path} is unreadable or malformed "
            f"({exc}) — the measurement is DROPPED (never a partial "
            f"reading, Law 171)")
    if label is None:
        return None, _refusal(
            R2_BODY_MOVE_CAPTURE_REFUSED,
            f"the {side} capture {path} carries no body_move label — it "
            f"is not one of the kit's ten; the measurement is REFUSED "
            f"(Law 171: an unlabelled capture speaks its absence)")
    if label.get("pair") != pair or label.get("side") != side:
        return None, _refusal(
            R2_BODY_MOVE_CAPTURE_REFUSED,
            f"the {side} capture {path} is labelled "
            f"pair={label.get('pair')!r} side={label.get('side')!r} — not "
            f"this pair's {pair}/{side} capture; REFUSED (never measure "
            f"the wrong bracket, Law 171)")
    from phibed.sniffer.csi_io import CsiFormatError, load_csi  # noqa: PLC0415
    try:
        series = load_csi(str(path))
    except CsiFormatError as exc:
        return None, _refusal(
            R2_BODY_MOVE_CAPTURE_REFUSED,
            f"the {side} capture {path} is malformed: {exc} — the "
            f"measurement is DROPPED (never a partial reading, "
            f"Laws 171/2397)")
    return {"label": label, "series": series, "path": path}, None


def _physical_summary(series) -> dict:
    """The room's PHYSICAL lane over one capture (the radio's own motion
    read) — CONTEXT, never merged into the structure verdict (telemetry's
    law: each lane carries its OWN verdict code).  A lane that fails is
    DROPPED with the cause named — the context is never invented."""
    try:
        from phibed.nanobots.telemetry import wifi_physiology  # noqa: PLC0415
        phys = wifi_physiology(series)
    except Exception as exc:  # noqa: BLE001 — context is additive, spoken
        return {"verdict": "[DROPPED]", "refused": True,
                "reason": f"{type(exc).__name__}: {exc}"}
    if phys.get("refused"):
        return {"verdict": phys.get("verdict", "[DROPPED]"),
                "refused": True, "reason": phys.get("refusal_reason")}
    motion = phys.get("motion") or {}
    return {"verdict": phys.get("verdict"), "refused": False,
            "motion_detected": bool(motion.get("detected")),
            "n_motion": motion.get("n_motion"),
            "peak_deviation": motion.get("peak_deviation"),
            "n_packets": phys.get("n_packets")}


def _atlas_book():
    """The atlas address book, or the spoken refusal — never an invented
    address (Law 171)."""
    from phibed.atlas.address_book import load_address_book  # noqa: PLC0415
    book = load_address_book()
    if not book.ok:
        return None, _refusal(
            R2_BODY_MOVE_ATLAS_REFUSED,
            "the atlas address book is NOT ok (" +
            "; ".join(book.problems[:3]) + ") — the body-move measurement "
            "is REFUSED (never an invented structure address, Law 171)")
    return book, None


def _atlas_addresses() -> tuple[list | None, dict | None]:
    """The atlas book's declared addresses (name + primary_rung), or the
    spoken refusal — never an invented address (Law 171)."""
    book, refusal = _atlas_book()
    if refusal is not None:
        return None, refusal
    return book.list_addresses()["addresses"], None


def readings_capture(spec: PairSpec, directory=None) -> dict:
    """The CAPTURE lane's per-structure before/after for one pair.

    Both captures are gated (present -> labelled -> parses), then read
    through the estate's read lane (``bind_capture``: the echo map + the
    Law-189 coherence binned at the φ-scaled depths — a deterministic
    function of the capture BYTES), addressed per structure at its declared
    ``primary_rung`` through the atlas book.  The room's physical lane
    rides along as context.  A refusal on EITHER side drops the whole
    measurement, spoken.
    """
    out = {"refused": False, "code": None, "reason": None,
           "before": None, "after": None, "plan": None,
           "grade": None, "physical": None, "spoken": []}
    loaded: dict = {}
    for side in SIDES:
        path = capture_path(spec.key, side, directory)
        got, refusal = _load_labelled_capture(spec.key, side, path)
        if refusal is not None:
            return {**out, **refusal}
        loaded[side] = got
    addresses, refusal = _atlas_addresses()
    if refusal is not None:
        return {**out, **refusal}
    from phibed.internal.read_lane import bind_capture  # noqa: PLC0415
    bindings: dict = {}
    for side in SIDES:
        binding = bind_capture(str(loaded[side]["path"]))
        if binding.get("refused"):
            return {**out, **_refusal(
                R2_BODY_MOVE_CAPTURE_REFUSED,
                f"the {side} capture could not be read through the read "
                f"lane: {binding.get('refusal_reason')} — the "
                f"measurement is DROPPED (never an invented return, "
                f"Law 171)")}
        bindings[side] = binding
    plan: dict = {}
    before: dict = {}
    after: dict = {}
    for a in addresses:
        name = str(a.get("name"))
        rung = a.get("primary_rung")
        plan[name] = {"target_state": f"heal_to_{C_TARGET}", "rung": rung}
        # the read lane's field-carried coherence at the structure's
        # declared primary rung — a missing rung stays None (the
        # comparator speaks UNMEASURED; a ghost is never invented)
        before[name] = bindings["before"]["field_carried"].get(rung)
        after[name] = bindings["after"]["field_carried"].get(rung)
    grade = bindings["after"].get("verdict", GRADE_DECLARED)
    out.update({
        "before": before, "after": after, "plan": plan, "grade": grade,
        "physical": {"before": _physical_summary(loaded["before"]["series"]),
                     "after": _physical_summary(loaded["after"]["series"])},
        "spoken": [
            f"the pair's body readings are the read lane's per-rung "
            f"field-carried coherences over its two captures "
            f"(phibed.internal.read_lane.bind_capture — a deterministic "
            f"function of the capture bytes; the lane's own grade "
            f"{grade} carried verbatim), addressed per structure at the "
            f"atlas book's declared primary_rung",
            f"the room's physical lane rides as CONTEXT only (its own "
            f"[MEASURED]/[DROPPED] verdict, never merged into the "
            f"structure verdict — telemetry's law)"],
    })
    return out


def readings_treatment(spec: PairSpec) -> dict:
    """The TREATMENT lane's per-structure before/after for one pair.

    The estate's OWN treatment measurement, woven (never reimplemented):
    ``battery.treatment_harness``'s step lift (``build_treatment_steps``:
    the rung -> the atlas book's declared primary structure, the unlawful
    rows skipped and spoken) + its reading lift (``_step_readings``: the
    treatment rows' before/after) over ``phibed.nanobots.treatments``'
    mission for the pair's named treatment — the same correspondence
    ``treatment_harness`` scores through verify_delta and ``recall``
    hands over as its ``measurement``.  The mission is re-derived
    deterministically at measure time (the same seed person + diagnosis
    the apply lane ran between the captures); a refused mission or a
    treatment with no lawful step is a REFUSAL AS DATA.
    """
    out = {"refused": False, "code": None, "reason": None,
           "before": None, "after": None, "plan": None,
           "grade": None, "physical": None, "spoken": []}
    # the harness's own lifts, imported (the estate imports seam names
    # across modules — phibed.readouts._rung_lane is the precedent)
    from battery.treatment_harness import (  # noqa: PLC0415
        STRUCTURE_NAMING, TREATMENTS, _step_readings,
        build_treatment_steps, default_diagnosis, default_person)
    tx = TREATMENTS.get(spec.treatment)
    if tx is None:
        return {**out, **_refusal(
            R2_BODY_MOVE_TREATMENT_REFUSED,
            f"the treatment {spec.treatment!r} is not in the estate's "
            f"treatment registry ({', '.join(sorted(TREATMENTS))}) — the "
            f"pair's measurement is REFUSED (never an invented treatment, "
            f"Law 171)")}
    result = tx.direct(default_person(), default_diagnosis())
    if result.get("refused"):
        return {**out, **_refusal(
            R2_BODY_MOVE_TREATMENT_REFUSED,
            f"the {spec.treatment} treatment refused as data "
            f"({result.get('code')}: {result.get('reason')}) — the pair's "
            f"measurement is DROPPED, never dressed (Law 171)")}
    book, refusal = _atlas_book()
    if refusal is not None:
        return {**out, **refusal}
    steps, skipped = build_treatment_steps(tx, result, book)
    if not steps:
        return {**out, **_refusal(
            R2_BODY_MOVE_TREATMENT_REFUSED,
            "the treatment names no lawful step (every row was skipped "
            "and spoken by the treatment harness's own lift) — a pair "
            "with no step is no measurement (Law 171)")}
    readings = _step_readings(result, steps)
    before = {r["structure"]: r["before"] for r in readings.values()}
    after = {r["structure"]: r["after"] for r in readings.values()}
    plan = {s["structure"]: {"target_state": s["target_state"],
                             "rung": s["rung"]} for s in steps}
    return {**out,
            "before": before, "after": after, "plan": plan,
            "grade": GRADE_DECLARED,
            "spoken": [
                f"the pair's body readings are the estate's OWN "
                f"{spec.treatment} treatment mission rows (re-derived "
                f"deterministically at measure time — the treatment ran "
                f"between the captures; the reading lane's own grade "
                f"{GRADE_DECLARED} carried verbatim, treatments.py: the "
                f"reading is the declared LiveEarModel/coupling reading)",
                f"the structure granularity is DECLARED: "
                f"{STRUCTURE_NAMING}"
                + (f"; {len(skipped)} treatment row(s) were skipped and "
                   f"spoken by the harness's lift" if skipped else "")]}


# -- the pair gate (the bracket every pair must carry) --------------------------
def _require_bracket(spec: PairSpec, directory=None) -> dict | None:
    """The pair's FRAME: both captures present + labelled for this pair.
    Used before the treatment lane scores (the capture lane gates its own
    files as it loads them).  Returns a refusal or None."""
    for side in SIDES:
        path = capture_path(spec.key, side, directory)
        _, refusal = _load_labelled_capture(spec.key, side, path)
        if refusal is not None:
            return refusal
    return None


# -- the five-pair measurement --------------------------------------------------
def measure(pairs=None, *, directory=None) -> list[dict]:
    """Measure the named pairs (default: ALL FIVE), one row each.

    Each row: ``pair`` / ``condition`` / ``lane`` / ``grade`` /
    ``refused``(+``code``/``reason``) / ``score`` (verify's table + the
    bar) / ``verdict`` (the aggregate lamp, or ``UNMEASURED`` on a
    refusal) / ``n_moved`` / ``moved`` / ``physical`` (capture pairs) /
    ``spoken``.  A refusal is DATA: verdict ``UNMEASURED``, zero moved,
    never a fabricated reading (Law 171).
    """
    keys = list(PAIRS) if pairs is None else list(pairs)
    rows: list[dict] = []
    for key in keys:
        spec = PAIRS.get(key)
        if spec is None:
            raise ValueError(f"unknown body-move pair {key!r} (known: "
                             f"{', '.join(PAIRS)})")
        base = {"pair": key, "condition": spec.condition,
                "lane": lane_desc(spec), "physical": None}
        if spec.lane == "capture":
            readings = readings_capture(spec, directory)
        else:
            frame = _require_bracket(spec, directory)
            readings = frame if frame is not None \
                else readings_treatment(spec)
        if readings.get("refused"):
            rows.append({**base, "refused": True,
                         "code": readings.get("code"),
                         "reason": readings.get("reason"),
                         "grade": None, "score": None,
                         "verdict": V_UNMEASURED, "n_moved": 0,
                         "moved": [],
                         "spoken": list(readings.get("spoken") or [])
                         + [f"REFUSED ({readings.get('code')}): "
                            f"{readings.get('reason')}"]})
            continue
        score = score_pair(readings["before"], readings["after"],
                           readings["plan"])
        rows.append({**base, "refused": False, "code": None,
                     "reason": None, "grade": readings.get("grade"),
                     "score": score, "verdict": score["verdict"],
                     "n_moved": score["n_moved"],
                     "moved": list(score["moved"]),
                     "physical": readings.get("physical"),
                     "spoken": list(readings.get("spoken") or [])
                     + [score["spoken"]]})
    return rows


# -- the table ------------------------------------------------------------------
def _fmt(x) -> str:
    """Compact, stable number rendering (verify_delta's own grain)."""
    try:
        return f"{float(x):.6g}"
    except (TypeError, ValueError):
        return str(x)


def render_table(rows: list[dict]) -> str:
    """THE TABLE: the pair, the condition, the structures moved, the
    verdict — one line per pair, the four columns the owner asked for."""
    header = (f"{'pair':<14} {'condition':<46} {'structures moved':>16} "
              f"{'verdict':<16}")
    lines = [header, "-" * len(header)]
    for r in rows:
        cond = str(r.get("condition") or "")
        if len(cond) > 46:
            cond = cond[:44] + ".."
        lines.append(f"{r['pair']:<14} {cond:<46} "
                     f"{int(r.get('n_moved') or 0):>16} "
                     f"{str(r.get('verdict') or ''):<16}")
    return "\n".join(lines)


def render_details(rows: list[dict]) -> str:
    """The record under the table: the lane, the grade, the bar, the moved
    structures, the room's physical context (capture pairs), and verify's
    own spoken sentence — every absence and refusal spoken (Law 171)."""
    blocks: list[str] = []
    for r in rows:
        if r.get("refused"):
            bar = ("the bar: not measured (the pair REFUSED - a refusal "
                   "is sealed data, never a score)")
        else:
            met = bool(r.get("score") and r["score"].get("bar_met"))
            bar = (f"the bar (>= 1 structure moving >= γ = {GAMMA} toward "
                   f"target): {r.get('n_moved', 0)} moved - "
                   f"{'MET' if met else 'NOT MET'}")
        head = (f"[{r['pair']}] {r['condition']} | lane: "
                f"{r.get('lane')} | grade: "
                f"{r.get('grade') or 'n/a (refused)'}")
        lines = [f"  {head}", f"    {bar}"]
        if r.get("refused"):
            lines.append(f"    REFUSED ({r.get('code')}): "
                         f"{r.get('reason')}")
        else:
            score = r.get("score") or {}
            for name in r.get("moved") or []:
                s = (score.get("structures") or {}).get(name) or {}
                lines.append(f"    moved: {name} {_fmt(s.get('before'))} -> "
                             f"{_fmt(s.get('after'))} (delta "
                             f"{_fmt(s.get('delta'))}, target "
                             f"{_fmt(s.get('target'))})")
            phys = r.get("physical")
            if isinstance(phys, dict):
                b, a = phys.get("before") or {}, phys.get("after") or {}

                def _side(d: dict) -> str:
                    face = (f"{d.get('verdict')} motion="
                            f"{d.get('motion_detected')} peak="
                            f"{_fmt(d.get('peak_deviation'))}")
                    if d.get("refused"):
                        face += f" ({d.get('reason')})"   # the cause SPOKEN
                    return face

                lines.append(
                    f"    the room's physical lane (CONTEXT - never "
                    f"merged into the verdict): before {_side(b)} | "
                    f"after {_side(a)}")
        for line in r.get("spoken") or []:
            lines.append(f"    spoken: {line}")
        blocks.append("\n".join(lines))
    return "\n".join(blocks)


# ---------------------------------------------------------------------------
# THE OWNER'S RUN FACE — their ten captures, scored READ-ONLY (no capture)
# ---------------------------------------------------------------------------
#: The owner's body-move run (their zip extracted — READ-ONLY input; this
#: face never writes into it, never captures, never touches the radio).
OWNER_RUN_DIR = CAMPAIGN_DIR / "calibration_runs" / "2026-12-09"
#: Their file names: pair N's BEFORE is the empty capture, its AFTER the
#: dance capture — the run's own naming, mapped verbatim (never renamed).
OWNER_BEFORE_NAME = "calib_empty_{i}.json"
OWNER_AFTER_NAME = "calib_dance_{i}.json"
#: Their pairs bracket ONE condition — the registry's OWN ``moving`` pair
#: (the owner moving between the two captures): one source, no drift.
OWNER_CONDITION_PAIR = "moving"
#: The label prefix for their five pairs (the brief: label them accordingly).
OWNER_PAIR_PREFIX = "owner_pair_"
#: The refusal code this face owns (house grammar: code + spoken reason,
#: the refusal returned AS DATA — never raised at the owner).
R2_OWNER_SCORE_REFUSED = "R2_OWNER_SCORE_REFUSED"


def owner_pairs(owner_dir=None) -> list[tuple[str, Path, Path]]:
    """Their five pairs mapped into the kit's five: ``(label, before, after)``
    with ``before = calib_empty_N.json`` (the owner out of the middle) and
    ``after = calib_dance_N.json`` (the owner moving at the middle).

    The count comes from the run's OWN declared ``N_PAIRS`` (one source —
    this face never re-spells five); the paths are the run folder's files.
    """
    from battery import owner_baseline as ob  # noqa: PLC0415
    base = Path(owner_dir) if owner_dir is not None else OWNER_RUN_DIR
    return [(f"{OWNER_PAIR_PREFIX}{i}",
             base / OWNER_BEFORE_NAME.format(i=i),
             base / OWNER_AFTER_NAME.format(i=i))
            for i in range(1, ob.N_PAIRS + 1)]


def convert_owner_capture(src, dst) -> Path | dict:
    """Convert ONE of the owner's netsh Signal% captures into the estate's
    own ``phibed-csi-v1`` feed — the conversion ``battery/owner_baseline.py``
    already seals (the same link, the same declared projection), WOVEN, never
    reimplemented.  Returns the feed path, or a refusal AS DATA."""
    from battery import owner_baseline as ob  # noqa: PLC0415
    src, dst = Path(src), Path(dst)
    if not src.is_file():
        return _refusal(
            R2_OWNER_SCORE_REFUSED,
            f"the owner's capture {src} is ABSENT — the pair's bracket is "
            f"incomplete; the measurement is DROPPED, never invented "
            f"(Law 171)")
    try:
        capture = ob.load_capture(src)
        series = ob.path_series(capture, ob.PRIMARY_LINK)
        if not series:
            raise ob.OwnerBaselineError(
                R2_OWNER_SCORE_REFUSED,
                f"{src.name} never heard {ob.PRIMARY_LINK} — the read lane "
                f"has no link to read (Law 171: absent is spoken, never "
                f"invented)")
        doc = ob.build_feed(ob._packets(series), ob.PRIMARY_LINK,
                            sources=[src.name],
                            generator="battery.body_move_test.score_owner")
        ob.write_feed(doc, dst)
    except (OSError, ValueError) as exc:
        return _refusal(
            R2_OWNER_SCORE_REFUSED,
            f"the owner's capture {src} could not be converted to a "
            f"phibed-csi-v1 feed ({type(exc).__name__}: {exc}) — the "
            f"measurement is DROPPED, never a partial reading (Law 171)")
    return dst


def owner_readings(before_feed, after_feed) -> dict:
    """The read lane over ONE owner pair's two converted feeds.

    The kit's capture-lane reading, over their feeds: the read lane's
    per-rung field-carried coherences (``bind_capture`` — a deterministic
    function of the feed bytes), addressed per structure at the atlas
    book's declared ``primary_rung``; the room's physical lane rides as
    CONTEXT only.  A refusal on either side drops the whole measurement,
    spoken — never a partial reading.
    """
    out = {"refused": False, "code": None, "reason": None,
           "before": None, "after": None, "plan": None,
           "grade": None, "physical": None, "floored": [], "spoken": []}
    addresses, refusal = _atlas_addresses()
    if refusal is not None:
        return {**out, **refusal}
    from phibed.internal.read_lane import bind_capture  # noqa: PLC0415
    bindings: dict = {}
    for side, path in (("before", before_feed), ("after", after_feed)):
        binding = bind_capture(str(path))
        if binding.get("refused"):
            return {**out, **_refusal(
                R2_OWNER_SCORE_REFUSED,
                f"the {side} feed could not be read through the read lane: "
                f"{binding.get('refusal_reason')} — the measurement is "
                f"DROPPED (never an invented return, Law 171)")}
        bindings[side] = binding
    plan: dict = {}
    before: dict = {}
    after: dict = {}
    floored: list = []
    for a in addresses:
        name = str(a.get("name"))
        rung = a.get("primary_rung")
        plan[name] = {"target_state": f"heal_to_{C_TARGET}", "rung": rung}
        b = bindings["before"]["field_carried"].get(rung)
        af = bindings["after"]["field_carried"].get(rung)
        before[name] = b
        after[name] = af
        if rung not in floored and _is_number(b) and _is_number(af) \
                and b == af == PHI_INV:
            floored.append(rung)      # the commodity ear's resolution floor
    grade = bindings["after"].get("verdict", GRADE_DECLARED)
    try:
        from phibed.sniffer.csi_io import load_csi  # noqa: PLC0415
        physical = {"before": _physical_summary(load_csi(str(before_feed))),
                    "after": _physical_summary(load_csi(str(after_feed)))}
    except Exception as exc:  # noqa: BLE001 — context is additive, spoken
        physical = {"verdict": "[DROPPED]", "refused": True,
                    "reason": f"{type(exc).__name__}: {exc}"}
    spoken = [
        f"the pair's body readings are the read lane's per-rung "
        f"field-carried coherences over its two converted feeds "
        f"(phibed.internal.read_lane.bind_capture — a deterministic "
        f"function of the feed bytes; the lane's own grade {grade} "
        f"carried verbatim), addressed per structure at the atlas book's "
        f"declared primary_rung",
        f"the room's physical lane rides as CONTEXT only (its own "
        f"[MEASURED]/[DROPPED] verdict, never merged into the structure "
        f"verdict — telemetry's law)",
    ]
    if floored:
        spoken.append(
            f"the commodity ear's resolution floor, spoken: rungs "
            f"{', '.join(str(r) for r in sorted(floored))} read EXACTLY "
            f"the φ⁻¹ = {PHI_INV} floor on BOTH sides (the owner's own "
            f"finding — the body's multipath sits below netsh's integer "
            f"Signal% floor); a floored rung measures delta 0, which the "
            f"comparator names UNVERIFIED, never dressed as motion")
    return {**out, "before": before, "after": after, "plan": plan,
            "grade": grade, "physical": physical, "floored": sorted(floored),
            "spoken": spoken}


def _owner_row(base: dict, readings: dict) -> dict:
    """One owner-pair row in ``measure()``'s exact row shape (so the kit's
    own ``render_table``/``render_details`` carry it unchanged)."""
    if readings.get("refused"):
        return {**base, "refused": True, "code": readings.get("code"),
                "reason": readings.get("reason"), "grade": None,
                "score": None, "verdict": V_UNMEASURED, "n_moved": 0,
                "moved": [], "physical": readings.get("physical"),
                "spoken": list(readings.get("spoken") or [])
                + [f"REFUSED ({readings.get('code')}): "
                   f"{readings.get('reason')}"]}
    score = score_pair(readings["before"], readings["after"],
                       readings["plan"])
    return {**base, "refused": False, "code": None, "reason": None,
            "grade": readings.get("grade"), "score": score,
            "verdict": score["verdict"], "n_moved": score["n_moved"],
            "moved": list(score["moved"]),
            "physical": readings.get("physical"),
            "spoken": list(readings.get("spoken") or []) + [score["spoken"]]}


def measure_owner(owner_dir=None, *, work_dir=None) -> list[dict]:
    """Score the owner's OWN five pairs — READ-ONLY, never a capture.

    Each pair N: ``calib_empty_N.json`` -> BEFORE, ``calib_dance_N.json``
    -> AFTER, labelled ``owner_pair_N`` under the registry's ``moving``
    condition (the owner moving between the two captures).  Their netsh
    captures are converted through the estate's own ``phibed-csi-v1``
    shape (``battery.owner_baseline``'s lane — woven, never re-derived)
    into ``work_dir`` (default: a TEMP folder — the campaign's stores are
    never written), then read through the read lane and scored with the
    kit's own ``score_pair``.  A missing/malformed capture is a REFUSAL AS
    DATA: verdict ``UNMEASURED``, zero moved — never an invented reading.
    """
    from battery import owner_baseline as ob  # noqa: PLC0415
    if work_dir is None:
        work = Path(tempfile.mkdtemp(prefix="body_move_owner_"))
    else:
        work = Path(work_dir)
        work.mkdir(parents=True, exist_ok=True)
    spec = PAIRS[OWNER_CONDITION_PAIR]
    lane = (lane_desc(spec) + " — over the owner's OWN captures converted "
            "to phibed-csi-v1 (read-only: this face never captures)")
    rows: list[dict] = []
    for key, before_src, after_src in owner_pairs(owner_dir):
        base = {"pair": key, "condition": spec.condition, "lane": lane,
                "physical": None, "source": {"before": str(before_src),
                                             "after": str(after_src),
                                             "feeds": str(work)}}
        feeds: dict = {}
        refusal = None
        for side, src in (("before", before_src), ("after", after_src)):
            converted = convert_owner_capture(
                src, work / f"{key}_{side}.json")
            if isinstance(converted, dict):     # a refusal, returned as data
                refusal = converted
                break
            feeds[side] = converted
        if refusal is not None:
            rows.append(_owner_row(base, refusal))
            continue
        readings = owner_readings(feeds["before"], feeds["after"])
        rows.append(_owner_row(base, readings))
    assert len(rows) == ob.N_PAIRS      # five pairs, ten captures — always
    return rows


def render_owner_paths(run_dir=None) -> str:
    """The per-path delta over THEIR ten captures — the kit's own
    ``owner_baseline.delta_rows`` (empty vs dance, paired), carried along
    under the table: every path, its baseline/captured means, its delta and
    the estate's verdict code, with the zero discipline (every NO-MOVE
    spoken, never a bare 0.0)."""
    from battery import owner_baseline as ob  # noqa: PLC0415
    base = run_dir if run_dir is not None else OWNER_RUN_DIR
    try:
        rows = ob.delta_rows(base)
    except (OSError, ValueError) as exc:
        # a refusal is DATA: the per-path section speaks its absence and
        # never invents a delta (Law 171) — the five-pair table above is
        # unaffected (each pair speaks its own refusal).
        return ("-- THE PER-PATH DELTA --\n"
                f"REFUSED ({R2_OWNER_SCORE_REFUSED}): the per-path delta "
                f"could not be read from {base} "
                f"({type(exc).__name__}: {exc}) — absent is spoken, never "
                f"invented (Law 171)")
    lines = [
        "-- THE PER-PATH DELTA (the kit's own owner_baseline over THEIR ten "
        "captures, empty vs dance) --",
        f"{'path':<21}{'pairs':>6}{'baseline%':>11}{'captured%':>11}"
        f"{'delta%':>11}  {'verdict':<12}{'grade':<11}"]
    for r in rows:
        delta = r["delta"]
        delta_s = "-" if delta is None else f"{delta:+.4f}"
        lines.append(f"{r['path']:<21}{r['pairs']:>6}"
                     f"{ob._fmt(r['baseline']):>11}"
                     f"{ob._fmt(r['captured']):>11}"
                     f"{delta_s:>11}  {r['verdict']:<12}{r['grade']:<11}")
    summary = {v: sum(1 for r in rows if r["verdict"] == v)
               for v in ("NO-MOVE", "MOVE", "UNDETERMINED")}
    moved = [r for r in rows if r["verdict"] == "MOVE"]
    top = max(moved, key=lambda r: abs(r["delta"])) if moved else None
    lines.append(
        f"  {summary['NO-MOVE']} of {len(rows)} paths NO-MOVE (each zero "
        f"spoken above, Law 171), {summary['MOVE']} MOVE, "
        f"{summary['UNDETERMINED']} UNDETERMINED"
        + (f"; the moved path {top['path']} nets {top['delta']:+.4f}% over "
           f"{top['pairs']} pair(s)" if top else "")
        + " — the owner's own CENTER_MARK finding, carried here through "
          "the kit's own lane")
    return "\n".join(lines)


def render_owner_score(rows: list[dict], run_dir=None) -> str:
    """The owner's scored rows as the printed face: the source header, the
    four-column table + the record, then the per-path delta that rides
    along."""
    run_dir = Path(run_dir) if run_dir is not None else OWNER_RUN_DIR
    head = (f"THE OWNER'S BODY-MOVE RUN — scored read-only (no capture was "
            f"taken)\nsource: {run_dir} (their ten captures: "
            f"{OWNER_BEFORE_NAME.format(i='1..5')} = before, "
            f"{OWNER_AFTER_NAME.format(i='1..5')} = after; five pairs, "
            f"condition '{PAIRS[OWNER_CONDITION_PAIR].key}' — the owner "
            f"moving between the captures)")
    return (head + "\n\n" + render_table(rows) + "\n\n"
            + render_details(rows) + "\n\n" + render_owner_paths(run_dir))


def score_owner(owner_dir=None, *, work_dir=None) -> str:
    """THE OWNER'S TABLE: their five pairs scored through the kit's own
    ``score_pair`` and rendered.  READ-ONLY: their ten captures are the
    only input; no capture is taken, nothing in the run folder is
    rewritten."""
    rows = measure_owner(owner_dir, work_dir=work_dir)
    return render_owner_score(rows, owner_dir)


# -- the dry-run (the kit's own gate: a synthetic pair through the measurement) --
def dry_run() -> str:
    """A SYNTHETIC known pair through the measurement, rendered as the
    table + the record (the kit's gate — no captures, no radio, no stores):
    one mover past γ, one held flat, one drifting against - the bar counts
    exactly the real move."""
    plan = {"heart": {"target_state": f"heal_to_{C_TARGET}", "rung": 5},
            "lung": {"target_state": f"heal_to_{C_TARGET}", "rung": 6},
            "bone": {"target_state": f"heal_to_{C_TARGET}", "rung": 3}}
    before = {"heart": 0.70, "lung": 0.80, "bone": 0.72}
    after = {"heart": 0.85, "lung": 0.80, "bone": 0.715}
    score = score_pair(before, after, plan)
    row = {"pair": "dry_run",
           "condition": "a synthetic known pair (the dry-run gate)",
           "lane": "synthetic - a known pair through score_pair",
           "refused": False, "code": None, "reason": None,
           "grade": GRADE_DECLARED, "score": score,
           "verdict": score["verdict"], "n_moved": score["n_moved"],
           "moved": list(score["moved"]), "physical": None,
           "spoken": [score["spoken"]]}
    return (render_table([row]) + "\n\n" + render_details([row]))


# -- the owner's run-sheet -------------------------------------------------------
def protocol() -> str:
    """The owner's run-sheet, generated FROM the registry (one source, no
    drift): five pairs, ten captures in order, the between-line between
    each bracket, and the measurement at the end."""
    cap = (f"python -m battery.body_move_test capture --pair "
           f"{{pair}} --side {{side}}")
    lines = ["THE BODY-MOVE RUN-SHEET - five pairs, ten captures (the "
             "estate's own capture lane):", ""]
    for spec in PAIRS.values():
        lines.append(f"# {spec.key} - {spec.condition}")
        lines.append(cap.format(pair=spec.key, side="before"))
        lines.append(f"   between: {spec.between}")
        lines.append(cap.format(pair=spec.key, side="after"))
        lines.append("")
    lines.append("python -m battery.body_move_test measure")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# THE RUN FACE — one command: the five pairs, the waits, the spoken beats
# ---------------------------------------------------------------------------
#: The between-instruction each CONTROL pair speaks (the owner's brief,
#: verbatim — keyed by the registry's pair identity; a renamed pair falls
#: back to the registry's own ``between`` line, never an invented one).
SPEECH_BETWEEN = {
    "silent": "Stay still, the room stays silent.",
    "moving": "Now walk around the room.",
}
#: The one line every treatment pair speaks before its treatment runs.
SPEECH_TREATMENT = "Applying the treatment now."
#: The stop line before every AFTER capture (the owner's brief, verbatim).
SPEECH_STOP = "Stop and stand still."
#: The closing line before the measurement.
SPEECH_CLOSING = "All five pairs captured — the measurement follows."


def speech_opening(i: int, spec: PairSpec) -> str:
    """A pair's OPENING instruction — the owner's brief, verbatim:
    ``PAIR n of 5 — {condition}. Stand still in the room.`` (the count is
    ``len(PAIRS)`` — one source, no drift)."""
    return (f"PAIR {i} of {len(PAIRS)} — {spec.condition}. "
            f"Stand still in the room.")


def between_speech(spec: PairSpec) -> str:
    """A pair's BETWEEN instruction — the brief's line for its condition
    (silent / moving / treatment); a capture-lane pair the brief does not
    name speaks the registry's own ``between`` line (the registry is data,
    never an invented line)."""
    if spec.lane == "treatment":
        return SPEECH_TREATMENT
    return SPEECH_BETWEEN.get(spec.key, spec.between)


def _play_wav(path) -> None:
    """Play ONE instruction WAV through the OS (the speaker records, the
    OS plays — its own declared split).  A playback failure is PRINTED,
    never raised: the console line already carries the instruction."""
    if sys.platform != "win32":
        return                      # no player here — the console stands
    try:
        import winsound             # noqa: PLC0415 — Windows-only face
        winsound.PlaySound(str(path),
                           winsound.SND_FILENAME | winsound.SND_ASYNC)
    except Exception as exc:        # noqa: BLE001 — spoken, never raised
        print(f"    (the instruction was recorded but could not play: "
              f"{type(exc).__name__}: {exc} — the console carries it)")


def _speak_line(text: str) -> None:
    """ONE beat: always the LOUD console line, then the estate's
    law-baked Kokoro voice if it works headless (the brief's fallback
    ladder).  A voice refusal is DATA printed beside the intact line —
    the instruction never depends on the voice (Law 171)."""
    print(f"\n>>> {text}", flush=True)
    try:
        from phibed.voice.speaker import speak  # noqa: PLC0415 — lazy voice
        result = speak(text)
    except Exception as exc:        # noqa: BLE001 — a voice failure never
        print(f"    (the voice is absent: {type(exc).__name__}: {exc} — "
              f"the console carries the instruction)")
        return
    if result.get("verdict") != "REAL" or not result.get("wav"):
        print(f"    (the voice refused as data: {result.get('verdict')} "
              f"— the console carries the instruction)")
        return
    _play_wav(result["wav"])


def _say_console(text: str) -> None:
    """The LOUD console instruction (the fallback that always stands —
    and the rehearsal's only voice: a dry run synthesizes nothing)."""
    print(f"\n>>> {text}", flush=True)


def _pause_real(seconds: float) -> None:
    """THE WAIT — the owner's ~30 seconds, printed so the console shows
    where the run stands."""
    print(f"[body-move] waiting {seconds:g} s ...", flush=True)
    if seconds > 0.0:
        import time                 # noqa: PLC0415 — the wait's own import
        time.sleep(seconds)


def _pause_dry(seconds: float) -> None:
    """The rehearsal's wait: a marker, never a sleep."""
    print(f"[dry] would wait {seconds:g} s")


def _make_take(duration: float, directory, dry: bool):
    """The capture seam: the kit's OWN ``capture()`` (the estate's real
    lane, label + manifest) — or, in a rehearsal, the marker."""
    if dry:
        def take_dry(pair: str, side: str) -> dict:
            path = capture_path(pair, side, directory)
            print(f"[dry] would capture {pair}/{side} ({duration:g} s) -> "
                  f"{path}")
            return {"refused": False, "dry": True, "pair": pair,
                    "side": side, "path": str(path)}
        return take_dry

    def take_real(pair: str, side: str) -> dict:
        return capture(pair, side, duration=duration, directory=directory)
    return take_real


def _make_measure(directory):
    """The measurement seam: the kit's OWN ``measure()`` over the run's
    capture folder."""
    def measure_rows() -> list:
        return measure(directory=directory)
    return measure_rows


def _treatment_dry(treatment: str) -> dict:
    """The rehearsal's between-step: the protocol's exact command as a
    marker, never launched."""
    print(f"[dry] would run python -m battery.treatment_harness "
          f"--treatment {treatment}")
    return {"refused": False, "dry": True, "treatment": treatment}


def _treatment_cli(treatment: str) -> dict:
    """The between-step for a treatment pair: the estate's OWN runner in
    its OWN process — the protocol run-sheet's exact command
    (``python -m battery.treatment_harness --treatment <key>``), awaited
    to completion, never terminated (THE PYTHON KILL LAW: this runner
    kills nothing; a spawn failure or a non-zero exit is SEALED DATA in
    the R2 grammar, never a crash at the owner)."""
    import subprocess               # noqa: PLC0415 — the child's own import
    try:
        proc = subprocess.run(
            [sys.executable, "-m", "battery.treatment_harness",
             "--treatment", treatment],
            cwd=str(CAMPAIGN_DIR), capture_output=True, text=True,
            encoding="utf-8", errors="replace")
    except OSError as exc:
        return _refusal(
            R2_BODY_MOVE_TREATMENT_REFUSED,
            f"the {treatment} treatment runner could not start "
            f"({type(exc).__name__}: {exc}) — the pair's between-step is "
            f"REFUSED as data (Law 171)")
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout or "").strip().splitlines()
        return _refusal(
            R2_BODY_MOVE_TREATMENT_REFUSED,
            f"the {treatment} treatment runner exited "
            f"{proc.returncode}"
            + (f" ({tail[-1]})" if tail else "")
            + " — the pair's between-step is REFUSED as data (Law 171)")
    # the harness prints its own [info] lines BEFORE its JSON receipt —
    # carry the receipt's verdict when it parses, None when it does not
    # (an unparsable face is applied-but-unverdicted, never guessed).
    verdict = None
    candidates = [proc.stdout]
    idx = proc.stdout.find("\n{\n")
    if idx >= 0:
        candidates.append(proc.stdout[idx + 1:])
    for payload in candidates:
        try:
            parsed = json.loads(payload)
        except ValueError:
            continue
        if isinstance(parsed, dict):
            verdict = parsed.get("verdict")
            break
    return {"refused": False, "treatment": treatment,
            "returncode": proc.returncode, "verdict": verdict}


def _take_side(spec: PairSpec, side: str, take, captures: list) -> int:
    """ONE capture through the seam, its outcome PRINTED — a refusal is
    LOUD with its code (a refusal is sealed data, never a silent drop,
    Law 171); returns 1 on a refusal, 0 on a capture.  A rehearsal's
    marker result prints nothing more — a dry run never CLAIMS a capture
    it did not take."""
    res = take(spec.key, side)
    captures.append(res)
    if res.get("refused"):
        print(f"[body-move] {spec.key}/{side} REFUSED "
              f"({res.get('code')}): {res.get('reason')}")
        return 1
    if res.get("dry"):
        return 0
    n_packets = res.get("n_packets")
    print(f"[body-move] {spec.key}/{side} captured"
          + (f" -> {res['path']}" if res.get("path") else "")
          + (f" ({n_packets} packets)" if n_packets else ""))
    return 0


def run_test(*, duration: float = DEFAULT_DURATION_S,
             wait: float = DEFAULT_WAIT_S, dry: bool = False,
             directory=None, say=None, pause=None, take=None,
             run_treatment=None, measure_rows=None) -> dict:
    """THE ONE COMMAND: five pairs, ten captures, the waits, the beats.

    The owner's brief (verbatim): *"you're going to run it all in one
    thing you can do like 30 second weights in between I'll go leave I'll
    come back in I'll leave I'll come back in we'll do it ten times well
    not ten technically only five each but ten total"* — the runner runs,
    the owner just MOVES; every beat reaches them by voice (the estate's
    law-baked Kokoro through ``phibed.voice.speaker`` — synthesis absent
    is refusal-as-data, the console line always stands) or by the loud
    console print.

    THE SEQUENCE, per pair, in registry order (``PAIRS`` — one source)::

        "PAIR n of 5 — {condition}. Stand still in the room."   say
        wait N                                                  pause
        capture BEFORE                the kit's own capture/label/manifest
        the between-line (silent / moving / treatment — the
        treatment runs through battery.treatment_harness)       say (+ run)
        wait N                                                  pause
        "Stop and stand still."                                  say
        capture AFTER                 the kit's own capture path

    then the closing line, ``measure()`` and the table (the pair, the
    condition, the structures moved, the verdict) + the record.

    HONESTY (inherited): a capture or treatment that REFUSES is sealed
    data — printed loud with its code, the run CONTINUES (the owner is
    away; the record keeps the absence) and the run reports itself
    incomplete — never a fake pass.  The ``silent`` control's zero is
    ``measure()``'s own honest score; the ``moving`` pair reports what
    the radio gives; the treatment pairs read the treatment lane's own
    rows — each lane's verdict carried verbatim by ``measure()``.  A
    non-positive duration is refused BEFORE the first beat (the capture
    lane's own R2 code) — never ten doomed waits.

    ``--dry`` rehearses the sequence: every line prints, nothing waits,
    captures, runs or measures (exit 0); ``datasets/`` are untouched.

    Seams (``say``/``pause``/``take``/``run_treatment``/``measure_rows``)
    are injectable for tests; the defaults are the estate's lanes.  THE
    PYTHON KILL LAW binds: this runner kills nothing (the treatment runs
    in its own child process, awaited, never terminated).
    """
    try:
        dur = float(duration)
    except (TypeError, ValueError):
        dur = 0.0                   # not a number — refused below as data
    if not dur > 0.0:
        reason = (f"the run duration {duration!r} is not a positive "
                  f"number of seconds — the run is REFUSED before the "
                  f"first beat (Law 171)")
        print(f"[body-move] REFUSED ({R2_BODY_MOVE_CAPTURE_REFUSED}): "
              f"{reason}")
        return {"dry": bool(dry), "duration_s": None, "wait_s": None,
                "captures": [], "treatments": [], "rows": None,
                "capture_refusals": 1, "treatment_refusals": 0,
                "measure_refusals": 0, "incomplete": True}
    wt = float(wait)
    if wt < 0.0:
        print("[body-move] the wait is negative — clamped to zero (a "
              "schedule never waits backwards)")
        wt = 0.0

    if say is None:
        say = _say_console if dry else _speak_line
    if pause is None:
        pause = _pause_dry if dry else _pause_real
    if take is None:
        take = _make_take(dur, directory, dry)
    if run_treatment is None:
        run_treatment = _treatment_dry if dry else _treatment_cli
    if measure_rows is None:
        measure_rows = None if dry else _make_measure(directory)

    print(f"[body-move] {'DRY REHEARSAL' if dry else 'RUN'}: "
          f"{len(PAIRS)} pairs, {2 * len(PAIRS)} captures, "
          f"duration {dur:g} s, wait {wt:g} s", flush=True)
    captures: list = []
    treatments: list = []
    n_cap = n_tx = n_meas = 0
    for i, spec in enumerate(PAIRS.values(), start=1):
        say(speech_opening(i, spec))
        pause(wt)
        n_cap += _take_side(spec, "before", take, captures)
        say(between_speech(spec))
        if spec.lane == "treatment":
            tx = run_treatment(spec.treatment)
            treatments.append(tx)
            if tx.get("refused"):
                n_tx += 1
                print(f"[body-move] the treatment {spec.treatment} "
                      f"REFUSED ({tx.get('code')}): {tx.get('reason')}")
            elif not tx.get("dry"):
                print(f"[body-move] applied {spec.treatment}"
                      + (f" -> {tx['verdict']}" if tx.get("verdict")
                         else ""))
        pause(wt)
        say(SPEECH_STOP)
        n_cap += _take_side(spec, "after", take, captures)
    say(SPEECH_CLOSING)
    rows = None
    if measure_rows is not None:
        rows = measure_rows()
        print(render_table(rows))
        print()
        print(render_details(rows))
        n_meas = sum(1 for r in rows if r.get("refused"))
    elif dry:
        print("[dry] the rehearsal stops here — no captures were taken "
              "and no table was measured; run without --dry for the real "
              "ten captures and the final table")
    incomplete = bool(n_cap or n_tx or n_meas)
    if incomplete:
        print(f"\nREFUSED on this run: {n_cap} capture step(s), {n_tx} "
              f"treatment step(s), {n_meas} measure row(s) — the run is "
              f"incomplete (a refusal is sealed data, Law 171)")
    return {"dry": bool(dry), "duration_s": dur, "wait_s": wt,
            "captures": captures, "treatments": treatments, "rows": rows,
            "capture_refusals": n_cap, "treatment_refusals": n_tx,
            "measure_refusals": n_meas, "incomplete": incomplete}


# -- the CLI ---------------------------------------------------------------------
def _force_utf8_stdout() -> None:
    """The spoken faces carry γ / φ / ≥ — a cp1252 pipe must not crash the
    kit (the estate's Windows console rule: escape, never crash)."""
    enc = (getattr(sys.stdout, "encoding", None) or "").lower()
    if enc.replace("-", "") not in ("utf8",):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):   # a non-reconfigurable face
            pass


def main(argv: list[str] | None = None) -> int:
    """``python -m battery.body_move_test {run|capture|protocol|measure|
    dry-run|score-owner}`` — the kit's faces.  Exit 1 ONLY on a REFUSED
    capture, an incomplete run (a refusal is sealed data), a REFUSED pair
    at ``measure``, or a REFUSED owner pair at ``score-owner``; the
    verdicts themselves are measurements, never pass/fail.  ``run --dry``
    (the rehearsal) exits 0 — it captures, waits and measures nothing.
    ``score-owner`` READS the owner's ten captures and never captures."""
    argv = list(sys.argv[1:] if argv is None else argv)
    _force_utf8_stdout()
    ap = argparse.ArgumentParser(
        prog="python -m battery.body_move_test",
        description="the body-move test kit: five named pairs, ten "
                    "captures, one measurement table")
    sub = ap.add_subparsers(dest="command", required=True)
    p_run = sub.add_parser(
        "run", help="ONE command: walk all five pairs speaking each beat "
                    "and waiting between them — the runner runs, the "
                    "owner just moves")
    p_run.add_argument("--duration", type=float,
                       default=DEFAULT_DURATION_S,
                       help=f"seconds per capture (default "
                            f"{DEFAULT_DURATION_S:g})")
    p_run.add_argument("--wait", type=float, default=DEFAULT_WAIT_S,
                       help=f"seconds to wait between the beats (default "
                            f"{DEFAULT_WAIT_S:g} — the brief's ~30 "
                            f"seconds)")
    p_run.add_argument("--dir", default=None,
                       help="the capture folder (default "
                            "datasets/body_move/)")
    p_run.add_argument("--dry", action="store_true",
                       help="rehearse the sequence: print every line, "
                            "wait/capture/run/measure nothing, exit 0")
    p_cap = sub.add_parser(
        "capture", help="take ONE named capture through the estate's "
                        "real capture lane (LiveWifiCapture)")
    p_cap.add_argument("--pair", required=True, choices=list(PAIRS))
    p_cap.add_argument("--side", required=True, choices=list(SIDES))
    p_cap.add_argument("--duration", type=float,
                       default=DEFAULT_DURATION_S,
                       help=f"seconds to record (default "
                            f"{DEFAULT_DURATION_S:g}; the heal_before/"
                            f"heal_after pair's own duration)")
    p_cap.add_argument("--dir", default=None,
                       help="the capture folder (default "
                            "datasets/body_move/)")
    sub.add_parser("protocol",
                   help="print the owner's run-sheet (ten captures, in "
                        "order, from the registry)")
    p_meas = sub.add_parser("measure",
                            help="score the pairs and print the table")
    p_meas.add_argument("--pair", action="append", default=None,
                        choices=list(PAIRS),
                        help="a pair to measure (repeatable; default all "
                             "five)")
    p_meas.add_argument("--dir", default=None,
                        help="the capture folder (default "
                             "datasets/body_move/)")
    sub.add_parser("dry-run",
                   help="score a SYNTHETIC pair through the measurement "
                        "and print the table (the kit's gate)")
    p_own = sub.add_parser(
        "score-owner", help="score the owner's OWN ten captures "
                            "(calibration_runs/2026-12-09) — READ-ONLY: "
                            "this face never captures")
    p_own.add_argument("--owner-dir", default=None,
                       help="the owner's capture folder (default "
                            "calibration_runs/2026-12-09)")
    p_own.add_argument("--work-dir", default=None,
                       help="where the converted phibed-csi-v1 feeds land "
                            "(default a TEMP folder — the campaign's "
                            "stores are never written)")
    args = ap.parse_args(argv)

    if args.command == "protocol":
        print(protocol())
        return 0
    if args.command == "run":
        result = run_test(duration=args.duration, wait=args.wait,
                          dry=args.dry, directory=args.dir)
        if result["incomplete"]:
            return 1
        return 0
    if args.command == "dry-run":
        print(dry_run())
        return 0
    if args.command == "score-owner":
        rows = measure_owner(owner_dir=args.owner_dir,
                             work_dir=args.work_dir)
        print(render_owner_score(rows, args.owner_dir))
        n_refused = sum(1 for r in rows if r.get("refused"))
        if n_refused:
            print(f"\n{n_refused} pair(s) REFUSED — their run is "
                  f"incomplete (a refusal is sealed data, Law 171)")
            return 1
        return 0
    if args.command == "capture":
        res = capture(args.pair, args.side, duration=args.duration,
                      directory=args.dir)
        if res.get("refused"):
            print(f"REFUSED ({res.get('code')}): {res.get('reason')}")
            return 1
        print(f"[body-move] {res['pair']}/{res['side']} -> {res['path']} "
              f"({res['n_packets']} packets, {res['duration_s']:g} s, "
              f"RSSI {res['rssi_min_dbm']}..{res['rssi_max_dbm']} dBm) - "
              f"label stamped")
        for line in res.get("spoken") or []:
            print(f"  {line}")
        return 0
    # measure
    rows = measure(args.pair, directory=args.dir)
    print(render_table(rows))
    print()
    print(render_details(rows))
    n_refused = sum(1 for r in rows if r.get("refused"))
    if n_refused:
        print(f"\n{n_refused} pair(s) REFUSED — the run-sheet is "
              f"incomplete (a refusal is sealed data, Law 171)")
        return 1
    return 0


if __name__ == "__main__":                           # pragma: no cover
    raise SystemExit(main())
