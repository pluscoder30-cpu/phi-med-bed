# -*- coding: utf-8 -*-
"""battery/ui_harness.py — THE UI MODELING HARNESS (the plan's P4b, §4.2).

THE SEAM (probed 2026-12-07).  A battery today computes its verdict by
re-deriving from the build's own parts (the grid, the wave, the register, the
roster, the plugins).  The UI today reads its state through the report
functions in ``ui/server.py`` — ``battery_report`` (the last ``battery``
command's OWN result, stored on the console by the bridge),
``battery_result_report`` (the battery's WRITTEN result JSON under
``battery/results/``, its receipt), ``calibration_report_route`` (the rendered
calibration report), ``map_report`` / ``census_report`` / ``delta_report`` (the
receipt chain's freshest receipts) and the anatomy faces.  The UI INVENTS
NOTHING: it reads the receipts/readouts (the T13 rule).  The harness makes
that seam explicit: it runs a battery and derives the battery's verdict from
the UI's read face — never by re-running the battery's computation.

THE GUARD.  ``ReadPathGuard`` records every UI read.  A read that raises or
returns a non-dict is BROKEN; a broken read FAILS the battery (the harness
never re-derives a verdict to recover a pass).  The verdict function
(``derive_verdict``) receives ONLY the read faces — it cannot re-derive.

THE VERDICT.  ``PASS`` iff the UI's battery readback face is ``ready`` and
PASS, the UI's calibration face is ``[CALIBRATED]``, and no receipt face is
ERROR.  A drifted calibration (``[ABSENT]``) FAILS the battery through the
UI; a broken read path FAILS it; an absent receipt is SPOKEN (Law 171), never
a fabricated pass.  The floor is the φ-ground φ⁻¹ = 0.6180339887498949
(``PHI_INV``), never zero; C_crit 0.563263 / C_TARGET 0.95 / γ 0.0118 are
imported, never re-spelled.

THE ESTATE'S BATTERIES (the scaling registry).  ``BATTERIES`` maps the plan's
§4.2 estate — F1-F8 · corporate · gate-4 · SW-replaces-HW · DoD · families
A-J · quotas Q1-Q4 · the device batteries — to their direct runner, their CLI
argv (when the ``battery`` command reaches them) and their written-result
receipt id.  ``run_through_ui`` runs any of them; ``python -m
battery.ui_harness --battery <id>`` is the runner; ``/api/ui-battery`` is the
read face (the T13 rule: the route READS, it never runs the battery).
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

#: The campaign + UI trees (the battery package's own bootstrap adds the
#: battery directory; the harness adds the campaign + UI roots so the UI's
#: ``server`` module and the ``battery`` package both resolve).
CAMPAIGN_DIR = Path(__file__).resolve().parents[1]
UI_DIR = CAMPAIGN_DIR / "ui"
for _p in (str(CAMPAIGN_DIR), str(UI_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from phibed.atlas.calibration import ABSENT, CALIBRATED   # noqa: E402
from phibed import C_CRIT, C_TARGET, GAMMA, PHI_INV       # noqa: E402

#: The exact constants (asserted; the module never binds a rounded copy — the
#: identity's rule: the floors never zero, never ``phi_constants.C_CRIT``).
assert PHI_INV == 0.6180339887498949
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert GAMMA == 0.0118

#: The UI read faces the harness reads (the UI's OWN report functions).
CORE_FACES = ("battery", "result", "calibration", "map", "census", "delta")
RENDER_FACES = ("anatomy", "anatomy_overlay", "anatomy_regrowth")
ALL_FACES = CORE_FACES + RENDER_FACES

#: The receipt faces (the chain views): an ERROR face is a REAL read failure
#: (a corrupt receipt); an ABSENT face is a SPOKEN absence (Law 171), never a
#: fabricated pass.
RECEIPT_FACES = ("map", "census", "delta")

#: The verdict codes (the harness's own; the battery's PASS/FAIL is its own).
PASS = "PASS"
FAIL = "FAIL"


# ---------------------------------------------------------------------------
# The read-path guard (the T13 rule)
# ---------------------------------------------------------------------------
@dataclass
class ReadPathGuard:
    """Every UI read is recorded; a read that raises or returns a non-dict is
    BROKEN, and a broken read FAILS the battery.

    The guard is the harness's ``the UI reads, never re-derives`` wall: the
    verdict is derived from the recorded faces ALONE, so a broken read path
    can only produce a spoken FAIL — never a silently re-derived pass.
    """

    calls: list = field(default_factory=list)
    broken: list = field(default_factory=list)

    def read(self, face: str, fn) -> dict | None:
        """Read one UI face, recording the call; a failure is DATA (broken)."""
        try:
            payload = fn()
        except Exception as exc:            # noqa: BLE001 - failure is data
            self.broken.append({"face": face,
                                "error": f"{type(exc).__name__}: {exc}"})
            return None
        if not isinstance(payload, dict):
            self.broken.append({"face": face,
                                "error": (f"the read returned "
                                          f"{type(payload).__name__}, not a "
                                          f"face dict")})
            return None
        self.calls.append({"face": face, "status": payload.get("status")})
        return payload

    @property
    def ok(self) -> bool:
        return not self.broken

    def broken_reason(self) -> str:
        return "; ".join(f"{b['face']}: {b['error']}" for b in self.broken)


# ---------------------------------------------------------------------------
# The UI read face
# ---------------------------------------------------------------------------
class UIReadFace:
    """The UI's read face: the harness reads the UI's rendered/readback state
    through the UI's OWN report functions (``ui/server.py``).

    It never re-derives: every face is a call into the UI's read-only report
    surface, and the guard records each call.
    """

    def __init__(self, console=None, routes: dict | None = None,
                 faces: tuple = CORE_FACES):
        self.console = console
        self.faces = tuple(faces)
        self.guard = ReadPathGuard()
        self._routes = routes if routes is not None else default_routes(console)

    def read(self) -> dict:
        out: dict = {}
        for name in self.faces:
            fn = self._routes.get(name)
            if fn is None:
                continue
            out[name] = self.guard.read(name, fn)
        return out


def default_routes(console) -> dict:
    """The UI's OWN report functions, bound to a console (the read face)."""
    import server as srv                            # noqa: PLC0415 - lazy lane

    routes = {
        "battery": lambda: srv.battery_report(console),
        "calibration": srv.calibration_report_route,
        "map": lambda: srv.map_report(console),
        "census": lambda: srv.census_report(console),
        "delta": lambda: srv.delta_report(console),
        "anatomy": srv.anatomy_report,
        "anatomy_overlay": srv.anatomy_overlay_report,
        "anatomy_regrowth": srv.anatomy_regrowth_report,
    }
    return routes


# ---------------------------------------------------------------------------
# The readbacks (the battery's OWN fields, read from the UI's faces)
# ---------------------------------------------------------------------------
def result_readback(face: dict | None) -> dict:
    """The battery's verdict record from its WRITTEN result JSON (the receipt).

    Every field is the receipt's OWN; the harness invents nothing.
    """
    result = (face or {}).get("result") or {}
    return {"pass": result.get("pass"), "id": result.get("id"),
            "title": result.get("title"),
            "n_pass": result.get("n_pass"),
            "n_total": result.get("n_assertions"),
            "source": (face or {}).get("source")}


def battery_readback(face: dict | None) -> dict:
    """The battery's verdict record from the UI's ``/api/battery`` readback
    (the last ``battery`` command's OWN result, stored on the console)."""
    result = (face or {}).get("result") or {}
    return {"pass": result.get("pass"), "id": result.get("command"),
            "n_pass": result.get("n_pass_rows", result.get("n_pass")),
            "n_total": result.get("n_rows", result.get("n_assertions")),
            "source": (face or {}).get("source")}


def _face_status(face) -> dict:
    """The face's OWN status fields (the harness's provenance record)."""
    if not isinstance(face, dict):
        return {"status": None}
    out = {"status": face.get("status")}
    for key in ("verdict", "pass", "source", "error", "spoken", "path"):
        if face.get(key) is not None:
            out[key] = face.get(key)
    return out


# ---------------------------------------------------------------------------
# The verdict (derived from the read faces ALONE — the T13 rule)
# ---------------------------------------------------------------------------
def derive_verdict(faces: dict, guard: ReadPathGuard,
                   readback=None) -> tuple[str, list, str]:
    """Derive a battery's verdict from the UI's read faces ALONE.

    The function receives the faces and the guard — NEVER the battery's direct
    result — so it cannot re-derive.  The verdict:

      * a BROKEN read path (a raised/non-dict read) -> FAIL (spoken);
      * the battery readback face not ``ready`` -> FAIL (spoken, never a
        fabricated pass);
      * the battery readback not PASS -> FAIL (the UI's OWN readback);
      * the calibration face not ``[CALIBRATED]`` -> FAIL (a drifted
        calibration FAILS the battery through the UI, never a silent clamp);
      * a receipt face ERROR -> FAIL (a corrupt receipt is a real read fault);
      * an ABSENT receipt face is SPOKEN and does not fail (Law 171);
      * otherwise -> PASS.
    """
    readback = readback or battery_readback
    provenance = [c["face"] for c in guard.calls]
    if not guard.ok:
        return (FAIL, provenance,
                "the UI read path is BROKEN "
                f"({guard.broken_reason()}) — the battery FAILS through the "
                "UI; a broken read path is never re-derived (Law 171)")

    # the battery's readback: the WRITTEN receipt when the spec names one,
    # else the UI's /api/battery face (the last run's OWN result).
    battery_face = faces.get("result")
    if not isinstance(battery_face, dict):
        battery_face = faces.get("battery")
    if not isinstance(battery_face, dict) or battery_face.get("status") != "ready":
        status = (battery_face or {}).get("status") if isinstance(
            battery_face, dict) else None
        return (FAIL, provenance,
                f"the UI's battery readback face is {status!r} (not ready) — "
                "the battery's verdict is ABSENT-spoken, never re-derived "
                "(Law 171)")

    rec = readback(battery_face)
    if rec.get("pass") is None:
        return (FAIL, provenance,
                "the UI's battery readback carries no verdict — the battery's "
                "verdict is ABSENT-spoken, never invented (Law 171)")
    if not rec["pass"]:
        return (FAIL, provenance,
                f"the UI's battery readback is FAIL ({rec.get('n_pass')}/"
                f"{rec.get('n_total')}) — the verdict is the UI's OWN read")

    cal = faces.get("calibration")
    if not isinstance(cal, dict) or cal.get("refused") or cal.get("verdict") != CALIBRATED:
        verdict = (cal or {}).get("verdict") if isinstance(cal, dict) else None
        return (FAIL, provenance,
                f"the UI's calibration face is {verdict!r} (not "
                f"{CALIBRATED!r}) — a drifted calibration FAILS the battery "
                "through the UI, never a silent clamp (Law 171)")

    for name in RECEIPT_FACES:
        face = faces.get(name)
        if isinstance(face, dict) and face.get("status") == "error":
            return (FAIL, provenance,
                    f"the UI's {name} face is ERROR ({face.get('error')}) — a "
                    "corrupt receipt is a real read fault, spoken (Law 171)")

    return (PASS, provenance,
            f"the UI readback is PASS ({rec.get('n_pass')}/{rec.get('n_total')}"
            f"; the receipt {rec.get('id')!r}); the calibration is "
            f"{CALIBRATED}; the verdict is computed from the UI's read face")


# ---------------------------------------------------------------------------
# The battery specs (the estate's batteries; the scaling registry)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class BatterySpec:
    """One estate battery: its direct runner, its CLI argv (when the
    ``battery`` command reaches it) and its written-result receipt id."""

    id: str
    title: str
    direct: object                          # callable -> the result dict
    argv: tuple = ()                        # the CLI argv (the bridge path)
    result_id: str | None = None            # the written-result receipt id
    readback: object = None                 # (face) -> the verdict record
    faces: tuple = CORE_FACES


def _f_spec(fid: str, title: str, fn) -> BatterySpec:
    """An F-test spec: the direct runner is the battery's OWN ``run_test``
    (it writes ``battery/results/<fid>.json``, the receipt the UI reads)."""
    from _common import run_test                       # noqa: PLC0415

    return BatterySpec(
        id=fid, title=title,
        direct=lambda fn=fn, fid=fid: run_test(fid, title, fn),
        result_id=fid, readback=result_readback)


def _corporate_spec() -> BatterySpec:
    from battery.corporate_battery import run_corporate_battery  # noqa: PLC0415

    return BatterySpec(
        id="corporate", title="the corporate battery (A1-A24)",
        direct=run_corporate_battery,
        argv=("battery", "--corporate"),
        result_id="corporate_battery", readback=result_readback)


def _full_spec() -> BatterySpec:
    """The F1-F8 battery through the UI's command surface (the bridge)."""
    from _common import INPUTS                           # noqa: PLC0415

    def _direct():
        from battery.f_tests import run_f_tests        # noqa: PLC0415
        results = run_f_tests(INPUTS.wav, INPUTS.manifest)
        return {"pass": all(r["pass"] for r in results.values()),
                "n_pass": sum(1 for r in results.values() if r["pass"]),
                "n_total": len(results)}

    return BatterySpec(
        id="full", title="F1-F8 (the full falsifier battery)",
        direct=_direct,
        argv=("battery", "--full",
              "--wav", str(INPUTS.wav),
              "--manifest", str(INPUTS.manifest)),
        readback=battery_readback)


def _family_spec(letter: str, module_name: str, title: str) -> BatterySpec:
    def _direct(module_name=module_name):
        import importlib
        mod = importlib.import_module(f"battery.corporate.families.{module_name}")
        return mod.run()

    fid = "_".join(module_name.split("_")[:2])         # "family_a"
    return BatterySpec(id=fid, title=title, direct=_direct,
                       result_id=fid, readback=result_readback)


def _quota_spec(qid: str, module_name: str, title: str) -> BatterySpec:
    def _direct(module_name=module_name):
        import importlib
        mod = importlib.import_module(f"battery.corporate.families.{module_name}")
        return mod.run()

    return BatterySpec(id=qid, title=title, direct=_direct,
                       result_id=module_name, readback=result_readback)


def _gate4_spec() -> BatterySpec:
    from battery.gate4_closures import run_gate4_closures  # noqa: PLC0415
    return BatterySpec(id="gate4", title="the four gate-4 closures",
                       direct=run_gate4_closures,
                       result_id="gate4_closures",
                       readback=result_readback)


def _dod_spec() -> BatterySpec:
    from battery.run_battery import run_dod_battery     # noqa: PLC0415
    return BatterySpec(id="dod", title="the DoD stage-gate battery",
                       direct=run_dod_battery, result_id="dod_stage_gate",
                       readback=result_readback)


def _sw_replaces_hw_spec() -> BatterySpec:
    def _direct():
        from battery.f_tests import run_f_tests          # noqa: PLC0415
        from battery.corporate_battery import run_corporate_battery  # noqa: PLC0415
        from battery.gate4_closures import run_gate4_closures  # noqa: PLC0415
        from battery.software_replaces_hardware import build_verdict_table  # noqa: PLC0415
        f = run_f_tests()
        c = run_corporate_battery()
        g = run_gate4_closures()
        return build_verdict_table(f, c, g)

    return BatterySpec(id="sw_replaces_hw",
                       title="the software-replaces-hardware verdict table",
                       direct=_direct, result_id="software_replaces_hardware",
                       readback=result_readback)


def _devices_spec() -> BatterySpec:
    from battery.corporate.devices import DEVICE_BATTERIES, run_device_battery  # noqa: PLC0415

    def _direct():
        results = {key: run_device_battery(module.SPEC, write=False)
                   for key, module in DEVICE_BATTERIES}
        n_pass = sum(1 for d in results.values() if d["pass"])
        return {"pass": n_pass == len(results), "n_pass": n_pass,
                "n_total": len(results)}

    return BatterySpec(id="devices", title="the 21 per-device batteries",
                       direct=_direct, argv=("battery", "--devices"),
                       readback=battery_readback)


#: The estate's batteries (the plan's §4.2).  ``direct`` is the battery's OWN
#: runner; ``argv`` is the CLI surface the UI's bridge runs; ``result_id`` is
#: the written-result receipt the UI reads.  A battery is reachable through
#: the harness when it carries a direct runner.
BATTERIES: dict[str, BatterySpec] = {}


def _register(spec: BatterySpec) -> None:
    BATTERIES[spec.id] = spec


def _build_registry() -> None:
    from battery import f_tests as ft               # noqa: PLC0415

    _register(_f_spec("f1", "F1 comb invariant + amplitude ladder",
                       ft.f1_comb_invariant))
    _register(_f_spec("f2", "F2 floor tolerance", ft.f2_floor_tolerance))
    _register(_f_spec("f3", "F3 transfer at the invariant",
                       ft.f3_biocouple_echo))
    _register(_f_spec("f4", "F4 duty purity + the read-window floor drone",
                       ft.f4_duty_purity))
    _register(_f_spec("f5", "F5 reboot-from-floor (real disk/restart)",
                       ft.f5_reboot_from_floor))
    _register(_f_spec("f6", "F6 scale-wall trip (cosmic refusal)",
                       ft.f6_scale_wall))
    _register(_f_spec("f7", "F7 lossless-only source", ft.f7_lossless_only))
    _register(_f_spec("f8", "F8 kappa=1 rung selection + the drive-table "
                       "composition", ft.f8_rung_selection))
    _register(_full_spec())
    _register(_corporate_spec())
    _register(_gate4_spec())
    _register(_sw_replaces_hw_spec())
    _register(_dod_spec())
    _register(_devices_spec())
    for letter, module, title in (
        ("a", "family_a_electrical", "family A electrical safety + EMC"),
        ("b", "family_b_alarms", "family B alarm systems"),
        ("c", "family_c_software", "family C software lifecycle + usability + "
                                   "cybersecurity"),
        ("d", "family_d_risk", "family D risk management + QMS"),
        ("e", "family_e_biocompatibility", "family E biocompatibility"),
        ("f", "family_f_particular", "family F particular standards"),
        ("g", "family_g_holography", "family G holography + medical display"),
        ("h", "family_h_regeneration", "family H regenerative / TEMP"),
        ("i", "family_i_nanobot", "family I nanobot + meldoid"),
        ("j", "family_j_calibration", "family J calibration-to-body + UI"),
    ):
        _register(_family_spec(letter, module, title))
    for qid, module, title in (
        ("q1", "q1_corporate", "quota Q1 corporate"),
        ("q2", "q2_medical_corporate", "quota Q2 medical corporate"),
        ("q3", "q3_medical_standards", "quota Q3 medical standards"),
        ("q4", "q4_fda", "quota Q4 FDA"),
    ):
        _register(_quota_spec(qid, module, title))


_build_registry()


# ---------------------------------------------------------------------------
# The harness
# ---------------------------------------------------------------------------
@dataclass
class UIVerdict:
    """The harness's verdict: the battery's verdict from the UI's read face."""

    battery: str
    verdict: str
    direct_pass: bool | None
    match: bool | None
    provenance: list
    guard_ok: bool
    spoken: str
    reads: dict

    def as_dict(self) -> dict:
        return {"battery": self.battery, "verdict": self.verdict,
                "direct_pass": self.direct_pass, "match": self.match,
                "provenance": self.provenance, "guard_ok": self.guard_ok,
                "spoken": self.spoken,
                "reads": {k: _face_status(v) for k, v in self.reads.items()}}


def run_through_ui(spec: BatterySpec, *, console=None, bridge=None,
                   direct: dict | None = None, run_direct: bool = True,
                   faces: tuple | None = None,
                   results_dir: Path | None = None,
                   routes: dict | None = None) -> UIVerdict:
    """Run one estate battery and derive its verdict from the UI's read face.

    The battery runs ONCE (its own direct runner, which writes its result
    receipt; or the CLI argv through the UI's bridge).  The verdict is then
    derived from the UI's read faces ALONE (the written receipt / the last
    run + the calibration + the receipt views) — the T13 rule: the UI reads,
    never re-derives.  The guard fails the battery when a read is broken.
    """
    direct_pass: bool | None = None
    if direct is not None:
        direct_pass = bool((direct or {}).get("pass"))
    elif run_direct and spec.direct is not None:
        direct_pass = bool((spec.direct() or {}).get("pass"))

    if spec.argv:
        if bridge is None:
            raise ValueError(
                f"the battery {spec.id!r} runs through the UI command "
                "surface; pass its bridge")
        cli_result = bridge._run_command(console, list(spec.argv))
        if direct_pass is None and isinstance(cli_result, dict):
            direct_pass = bool(cli_result.get("pass"))

    base_routes = default_routes(console)
    if spec.result_id is not None:
        base_routes["result"] = (
            lambda: _read_result(spec.result_id, results_dir))
    if routes:
        base_routes.update(routes)
    face = UIReadFace(console, routes=base_routes,
                      faces=faces if faces is not None else spec.faces)
    reads = face.read()
    verdict, provenance, spoken = derive_verdict(
        reads, face.guard, spec.readback or battery_readback)
    ui_pass = verdict == PASS
    match = None if direct_pass is None else (ui_pass == direct_pass)
    return UIVerdict(battery=spec.id, verdict=verdict,
                     direct_pass=direct_pass, match=match,
                     provenance=provenance, guard_ok=face.guard.ok,
                     spoken=spoken, reads=reads)


def _read_result(result_id: str, results_dir: Path | None = None) -> dict:
    """The battery's WRITTEN result JSON, read through the UI's read face."""
    import server as srv                            # noqa: PLC0415
    return srv.battery_result_report(result_id, results_dir=results_dir)


def read_verdict(console, faces: tuple = CORE_FACES) -> dict:
    """The READ-ONLY harness face: read the UI's faces and derive the verdict.

    This is the ``/api/ui-battery`` route's body — it NEVER runs a battery
    (the T13 rule: the UI reads, never re-derives).  It reads the console's
    last battery run + the rendered calibration + the receipt views, and
    derives the verdict from them.
    """
    routes = default_routes(console)
    face = UIReadFace(console, routes=routes, faces=faces)
    reads = face.read()
    verdict, provenance, spoken = derive_verdict(
        reads, face.guard, battery_readback)
    return {"status": "ready", "verdict": verdict, "spoken": spoken,
            "provenance": provenance, "guard": {
                "ok": face.guard.ok, "broken": face.guard.broken,
                "calls": face.guard.calls},
            "reads": {k: _face_status(v) for k, v in reads.items()}}


# ---------------------------------------------------------------------------
# The runner
# ---------------------------------------------------------------------------
def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(
        description="run an estate battery through the UI modeling harness")
    parser.add_argument("--battery", required=True,
                        help=f"one of: {', '.join(sorted(BATTERIES))}")
    parser.add_argument("--all-faces", action="store_true",
                        help="read the anatomy render faces too (the full UI "
                             "modeling system)")
    parser.add_argument("--no-direct", action="store_true",
                        help="do not run the battery's direct runner (read the "
                             "UI's last run only)")
    args = parser.parse_args(argv)

    spec = BATTERIES.get(args.battery)
    if spec is None:
        parser.error(f"unknown battery {args.battery!r}; known: "
                     f"{', '.join(sorted(BATTERIES))}")

    from terminal_bridge import BridgeServer, ConsoleRegistry  # noqa: PLC0415
    import tempfile
    tmp = Path(tempfile.mkdtemp(prefix=f"ui-harness-{spec.id}-"))
    registry = ConsoleRegistry()
    console = registry.get(f"ui-harness-{spec.id}",
                           chain_path=tmp / "chain.jsonl",
                           chain_dir=tmp / "sessions")
    bridge = BridgeServer(registry, "ui-harness-token", port=0)

    out = run_through_ui(spec, console=console, bridge=bridge,
                         faces=ALL_FACES if args.all_faces else CORE_FACES,
                         run_direct=not args.no_direct)
    print(json.dumps(out.as_dict(), indent=2, ensure_ascii=False, default=str))
    return 0 if out.verdict == PASS else 1


if __name__ == "__main__":                           # pragma: no cover
    raise SystemExit(main())
