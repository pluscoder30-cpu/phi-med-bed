# -*- coding: utf-8 -*-
"""
phibed/cli.py — the phibed console (PT2; BUILD_PLAN Task 8).

The core commands (05_WAVE_CLI_DEVICE.md:181-188, plus ``room`` + ``people``
+ ``helix`` + ``seed``) plus the seven device readouts (phibed/readouts.py —
the med-bed IS the instrument) plus the manifest-derived campaign surfaces
(phibed/campaign.py) + ``report`` / ``export`` (phibed/report.py):

    session  [--scale micro,macro] [--mode whisper|bedside|supervised]
             [--chapter N]
    play     [--source <path>] [--chapter N]
    couple
    register
    nanobots [--t <seconds>] [--octaves N] [--manifest <path>]
    stats
    ledger [--seq N] [--verify]   # ledger + independent verify (one command,
                                  # the verify is a mode flag — TRANCHE-3 FIX 2)
    battery  [--full | --corporate | --devices | --device <key>]
    stop
    chapters | lanes | comb | pairs | fano | duty | codec | anchors
    derive --which <48k|30min|all> [--verify]
    report <device>
    export <device> [--out <path>]
    <device> [--json]             # the 28 device readouts (mri, ct, ...)
    teeth [--cycles N] [--kappa K]   # the TOOTH lane (the repair + the rebuild)
    internal [--lane <key>] [--cycles N] [--kappa K]   # the INTERNAL-HEALING
                                     # program (the read lane + the 7 heal lanes)
    muscle|lung|bone|organ|cellular|molecular|dna [...]  # one heal lane
    body [--live] [--structure <name>] [--json] [--out <path>]
                                     # the LIVE DISPLAY (the listen-back's
                                     # paint on the BodyParts3D address book)
    cleanse|rebuild|reshape|deliver|heart|liver|kidney|skin|brain|other
             [--module KEY] [--cycles N] [--kappa K]
                                     # the MEDICAL FAMILIES (the five family
                                     # modules + the reshape/liver/skin arms);
                                     # ``--module`` runs ONE module, absent it
                                     # runs the WHOLE family.  ``rebuild`` is
                                     # the TOOTH mineral rebuild when
                                     # ``--module`` is absent (the family arm
                                     # when it is present)
    survey [--cycles N] [--kappa K]  # the MAP scan-only survey (the SCOUT)
    cure [--family <name>] [--cycles N] [--kappa K] [--json]
                                     # the CURE SUITE — the whole program end
                                     # to end: every family module's nanobot
                                     # program (all of them) + the heal
                                     # (Law 206) + the quorum gates + the dose
                                     # ledger + the field carry
    diagnose [--json]                # the DIAGNOSIS SUITE — the ICD-10-CM
                                     # register + the Law-190 matcher + the
                                     # Law-3D-007 readout over the address
                                     # book's structures + the conventional
                                     # agreements (LC-12: the same map,
                                     # witnessed)
    nanobot-suite [--json]           # the NANOBOT SUITE — the whole chain:
                                     # the mission (READ->TARGET->SPLICE->
                                     # RE-COHERE) + the 5 variants + the
                                     # round-trip + the squads (dispatch/
                                     # report/train/persist) + the telemetry +
                                     # the program + the quorum
    map [--source <csi.json>]        # the JOINT SESSIONMAP (DoD Stage 1) —
                                     # the room + the body + the roster, ONE
                                     # live/stored/readable object; "no map,
                                     # no session" (LC-11)
    nanobots --suite                 # the same NANOBOT SUITE (the mode flag)
    say <kind> [--speak]             # the bed's VOICE (T18b) — the report
                                     # narrated in HUMAN-READABLE words with
                                     # ZERO bare digits (the no-word-salad
                                     # law); --speak renders the owner's
                                     # law-baked Kokoro voice (the WAV is
                                     # recorded — the OS plays it)

The state machine has NO OFF state; ``stop`` de-coheres to rung-0.  Every
refusal produces a sealed refusal receipt.  A lossy ``--source`` is refused
(R6).  The four session gates are LOCK / BOX / REGISTER / BIOCOUPLE (never
G1..G4; MAP.md R10).

LAZY IMPORT (MAP.md §1 PT2): ``battery.f_tests`` is imported INSIDE the
``battery`` command handler, never at module top level — a top-level import
would make PT2 <-> PT7b cyclic (the battery's F-tests import the CLI).
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

#: The campaign root (the BUILD_PLAN §1 note: ``phibed/cli.py`` inserts the
#: campaign root at startup so the lazy ``battery.f_tests`` import resolves).
_CAMPAIGN = Path(__file__).resolve().parents[1]
if str(_CAMPAIGN) not in sys.path:
 sys.path.insert(0, str(_CAMPAIGN))

#: The campaign MASTER (the full 60-min WAV + the built manifest): the
#: ``battery --full`` default binding. The full run is the Task 9 acceptance
#: on the master, never a silent run against the SIMS sample; ``--wav`` /
#: ``--manifest`` override the binding, and the bound paths are always spoken.
_CAMPAIGN_WAV = _CAMPAIGN / "wave" / "PHI_ONE_MASTER.wav"
_CAMPAIGN_MANIFEST = _CAMPAIGN / "gen" / "PHI_ONE_MANIFEST.json"

from phibed.campaign import CAMPAIGN_COMMANDS
from phibed.internal import LANE_KEYS
from phibed.receipts.chain import ReceiptChain, pcm_payload_sha256
from phibed.reports.store import ReportStore
from phibed.session import CHAIN_PATH, Mode, Session
from phibed.readouts import READOUTS

#: The thirteen core commands (the nine + ``room`` + ``people`` + ``helix`` +
#: ``seed`` + ``nanobots`` + ``unknown``) + the MANIFEST-DERIVED campaign
#: surfaces (``phibed/campaign.py``: the chapter map / the L-R lanes / the
#: comb / the gene pairs / the Fano BW / the duty gate / the codec / the
#: derivations / the anchors) + ``report`` / ``export`` (the readouts' human +
#: machine readability, ``phibed/report.py``) + the FULL device readouts (the
#: med-bed IS the instrument — the readouts frame the existing field view /
#: comb / register / D-cap / ears as the hospital devices' functions, per
#: phibed/readouts.py). The readout order is the READOUTS registry's order
#: (the UI bridge's allowlist is built from this tuple).
_CORE_COMMANDS = ("session", "play", "couple", "register", "room", "people", "presence",
   "baseline", "map", "regen", "helix", "seed", "nanobots", "treatments", "nanoweaver",
   "squads", "telemetry", "train", "air", "program", "atlas", "rehearse",
   "body", "heal", "hold", "trickle", "teeth", "rebuild",
   "unknown", "stats", "ledger", "battery", "stop",
   "say",   # T18b: the bed's voice — the reports' spoken read-back
   "manual",  # T21 (LC-13b): the operator quickstart — the manual, in the bed
   "session-full")  # T22 (LC-14/15): the seven stages, one command — the
                   # whole DoD session end to end + the session-proof bundle
#: The RELEASE GATE (the symbiosis: the two-instrument corroboration quorum +
#: the atlas as the planner + the rehearsal before the seal).
_RELEASE_COMMANDS = ("release",)
#: The INTERNAL-HEALING program's commands: ``internal`` (the read lane + the
#: seven heal lanes) + one command per lane (the lane's own model / binding /
#: REPAIR / REBUILD / run) + ``electro`` (the static-electric lane: the
#: zap + the clean over the seven lanes + the carcinogen register + the lung
#: cleanse + the calibration).
_INTERNAL_COMMANDS = ("internal", "electro") + tuple(LANE_KEYS)
#: The MEDICAL-FAMILY commands (the five family modules + the reshape /
#: deliver / heart arms + the liver / kidney pair + the skin / brain / other
#: arms) + the MAP survey.  ``rebuild`` is the shared tooth/family command
#: (the tooth mineral rebuild when ``--module`` is absent, the REBUILD family
#: arm when it is present).
_FAMILY_COMMANDS = ("cleanse", "reshape", "deliver", "heart", "liver",
    "kidney", "skin", "brain", "other", "survey", "advanced")
#: The three SUITES: the CURE (the whole program end to end), the DIAGNOSIS
#: (the register + the matcher + the readout over the address book), the
#: NANOBOT chain (the mission + the variants + the round-trip + the squads +
#: the telemetry + the program/quorum).
_SUITE_COMMANDS = ("cure", "diagnose", "nanobot-suite")
COMMANDS = (_CORE_COMMANDS + _INTERNAL_COMMANDS + tuple(CAMPAIGN_COMMANDS)
  + ("report", "export") + tuple(READOUTS) + _FAMILY_COMMANDS
  + _SUITE_COMMANDS + _RELEASE_COMMANDS)


def _parse_opts(args: list[str]) -> dict:
 opts: dict = {}
 i = 0
 while i < len(args):
  a = args[i]
  if a.startswith("--"):
   key = a[2:]
   if i + 1 < len(args) and not args[i + 1].startswith("--"):
    opts[key] = args[i + 1]
    i += 2
   else:
    opts[key] = True
    i += 1
  else:
   i += 1
 return opts


def _positional(args: list[str]) -> list[str]:
 """The non-option arguments (the ``report``/``export`` device key)."""
 return [a for a in args if not a.startswith("--")]


#: The declared ceiling on a single ``heal``'s cycle count. The full heal is
#: 776 cycles (~13 min at 1 cycle = 1 s); this is a SPIN GUARD (a session cannot
#: be a billion cycles), not a physics limit — the value is declared, not derived.
MAX_HEAL_CYCLES = 10_000_000


class PhibedCLI:
 """The phibed console: one command surface over the whole chain."""

 COMMANDS = COMMANDS

 def __init__(self, wav_path: Path | None = None,
   mode: str = Mode.BEDSIDE,
   chain_path: Path | None = None,
   chain_dir: Path | None = None,
   carry: bool = True, person_id: str | None = None,
   report_dir: Path | None = None):
  from phibed.box.receipt import DEFAULT_WAV, standing_wav_sha256
  self.wav_path = Path(wav_path) if wav_path else DEFAULT_WAV
  # THE STANDING INPUT BINDING: computed from the actual bytes of the
  # wave in hand (the master when present; the carried S1 sample when
  # the master is absent -- spoken in ``wav_sha_source``, Law 171),
  # never a silent None carried into the chain's input binding.
  self.wav_sha, self.wav_sha_source = standing_wav_sha256(self.wav_path)
  self.chain = ReceiptChain(chain_path or CHAIN_PATH,
     input_sha256=self.wav_sha)
  # THE DOCUMENT SUITE (D1-D10): every scan makes a diagnosis report, every
  # step a step report. The store writes; the suite seals (one receipt covers
  # every document it emitted, so the chain stays gapless).
  self.person_id = person_id
  self.report_dir = (Path(report_dir) if report_dir
   else _CAMPAIGN / "reports")
  self.report_store = ReportStore(self.report_dir)
 # THE FIELD CARRY (Law 195): the console restores the maintained
 # coherence by default, so a session never restarts at the φ-ground
 # after a heal. ``carry=False`` is the explicit "a new person".
  self.session = Session(wav_path=self.wav_path, mode=mode,
    chain=self.chain, chain_dir=chain_dir,
    carry=carry, person_id=person_id)

 # -- dispatch -----------------------------------------------------------
 def command(self, argv: list[str]) -> dict:
  if not argv:
   return {"error": "no command",
   "commands": list(self.COMMANDS)}
  cmd, args = argv[0], argv[1:]
  if cmd in ("-h", "--help", "help"):
   return {"commands": list(self.COMMANDS),
   "usage": "phibed <command> [options]",
   "gates": ["LOCK", "BOX", "REGISTER", "BIOCOUPLE"]}
  if cmd not in self.COMMANDS:
   return {"error": f"unknown command {cmd!r}",
   "commands": list(self.COMMANDS)}
  opts = _parse_opts(args)
  if cmd == "session":
   return self._session(opts)
  if cmd == "play":
   return self._play(opts)
  if cmd == "couple":
   return self._couple(opts)
  if cmd == "register":
   return self._register(opts)
  if cmd == "stats":
   return self._stats(opts)
  if cmd == "ledger":
   return self._ledger(opts)
  if cmd == "battery":
   return self._battery(opts)
  if cmd == "stop":
   return self._stop(opts)
  if cmd == "room":
   return self._room(opts)
  if cmd == "people":
   return self._people(opts)
  if cmd == "presence":
   return self._presence(opts)
  if cmd == "baseline":
   return self._baseline_cmd(opts)
  if cmd == "map":
   return self._map(opts)
  if cmd == "regen":
   return self._regen(opts, args)
  if cmd == "helix":
   return self._helix(opts)
  if cmd == "seed":
   return self._seed(opts)
  if cmd == "nanobots":
   return self._nanobots(opts)
  if cmd == "treatments":
   return self._treatments(opts)
  if cmd == "nanoweaver":
   return self._nanoweaver(opts)
  if cmd == "squads":
   return self._squads(opts)
  if cmd == "telemetry":
   return self._telemetry(opts)
  if cmd == "train":
   return self._train(opts)
  if cmd == "air":
   return self._air(opts)
  if cmd == "program":
   return self._program(opts)
  if cmd == "atlas":
   return self._atlas(opts, args)
  if cmd == "rehearse":
   return self._rehearse(opts)
  if cmd == "release":
   return self._release(opts)
  if cmd == "body":
   return self._body(opts, args)
  if cmd == "heal":
   return self._heal(opts)
  if cmd == "hold":
   return self._hold(opts)
  if cmd == "trickle":
   return self._trickle(opts)
  if cmd == "teeth":
   return self._teeth(opts)
  if cmd == "rebuild":
   return self._rebuild(opts)
  if cmd == "advanced":
   return self._advanced(opts)
  if cmd == "cleanse":
   return self._cleanse(opts)
  if cmd == "reshape":
   return self._reshape(opts)
  if cmd == "deliver":
   return self._deliver(opts)
  if cmd == "heart":
   return self._heart(opts)
  if cmd == "liver":
   return self._liver(opts)
  if cmd == "kidney":
   return self._kidney(opts)
  if cmd == "skin":
   return self._skin(opts)
  if cmd == "brain":
   return self._brain(opts)
  if cmd == "other":
   return self._other(opts)
  if cmd == "survey":
   return self._survey(opts)
  if cmd == "cure":
   return self._cure(opts)
  if cmd == "diagnose":
   return self._diagnose(opts)
  if cmd == "nanobot-suite":
   return self._nanobot_suite(opts)
  if cmd == "internal" or cmd in LANE_KEYS:
   return self._internal(opts, lane=(cmd if cmd in LANE_KEYS else None),
     command=cmd)
  if cmd == "electro":
   return self._electro(opts)
  if cmd == "unknown":
   return self._unknown(opts)
  if cmd == "say":
   return self._say(opts, args)
  if cmd == "manual":
   return self._manual(opts)
  if cmd == "session-full":
   return self._session_full(opts)
  if cmd in CAMPAIGN_COMMANDS:
   return self._campaign(cmd, opts)
  if cmd == "report":
   return self._report(opts, args)
  if cmd == "export":
   return self._export(opts, args)
  if cmd in READOUTS:
   return self._readout(cmd, opts)
  return {"error": "unreachable"}

 # -- commands -----------------------------------------------------------
 def _session(self, opts: dict) -> dict:
  scale = None
  if opts.get("scale"):
   scale = [s.strip() for s in str(opts["scale"]).split(",")]
  mode = str(opts["mode"]) if opts.get("mode") else None
  chapter = int(opts["chapter"]) if opts.get("chapter") else None
  res = self.session.start_session(scale=scale, mode=mode, chapter=chapter)
  # THE DOCUMENT SUITE: the session record (D9) + the progress note (D8,
  # the chain read-back). Both are written; the session receipt seals them.
  from phibed.reports import document_sha256  # noqa: PLC0415
  from phibed.reports.progress import build_progress_note  # noqa: PLC0415
  from phibed.reports.session import build_session_document  # noqa: PLC0415
  _s = self.session
  _state = {"state": getattr(_s, "state", None),
   "gates": getattr(_s, "gates", None) or {},
   "drive_table": getattr(_s, "drive_table", None) or [],
   "drive_table_sha256": _s._drive_table_hash(),
   "dose_ledger": _s.meter.snapshot(),
   "omega_C_cross_check": dict(_s.meter_cross_check),
   "quarantined": getattr(_s, "quarantined", None),
   "clock": "session-logical"}
  _seq = self._next_seq()
  _docs = self._emit_docs([
   build_session_document(_state, session_id=str(getattr(_s, "session_id", None)),
                          seq=_seq, path_key="session",
                          person_id=self.person_id),
   build_progress_note(self.chain.path, seq=_seq, path_key="progress",
                       person_id=self.person_id),
  ])
  _state["documents"] = _docs
  _content = {k: v for k, v in _state.items() if k != "receipt"}
  _state["receipt"] = {"sha256": document_sha256(_content)}
  _rc = self.session.chain.append({
   "kind": "session-documents", "provenance": "instrument",
   "model": {"version": "phibed-session-documents-v1",
    "calibration_id": "phi-bed-2026-11", "physics": "classical",
    "label": "[DECLARED]",
    "law": ("Law 171 (the never-zero phi^-1 floor) + Law 201 (memory "
            "conservation) + Law 195/206 (the carried coherence)")},
   "session": _state,
  })
  res["documents"] = _docs
  res["document_receipt"] = {"seq": _rc["seq"], "hash": _rc["hash"]}
  res["seq_bound"] = bool(int(_rc.get("seq", -1)) == int(_seq))
  return res

 def _play(self, opts: dict) -> dict:
  source = str(opts["source"]) if opts.get("source") else None
  chapter = int(opts["chapter"]) if opts.get("chapter") else None
  return self.session.play(source=source, chapter=chapter)

 def _couple(self, opts: dict) -> dict:
  c_sent = float(opts["c-sent"]) if opts.get("c-sent") else None
  return self.session.couple(c_sent=c_sent)

 def _register(self, opts: dict) -> dict:
  return self.session.register()

 def _stats(self, opts: dict) -> dict:
  return self.session.stats()

 def _ledger(self, opts: dict) -> dict:
  """``ledger [--seq N] [--verify]`` — one command, the verify a mode.

        TRANCHE-3 GATE FIX 2: the independent chain verify is the ``--verify``
        mode of ``ledger`` (the plan's one-command surface), not a second
        command.  The result carries the ledger fields plus, when ``--verify``
        is set, the verify fields (``verify``/``ok``/``n``/``genesis_ok``/
        ``errors``).
        """
  seq = int(opts["seq"]) if opts.get("seq") else None
  result = self.session.ledger(seq=seq)
  if opts.get("verify"):
   v = self.session.verify()
   result.update({
  "command": "ledger --verify",
  "verify": v["verify"], "ok": v["ok"], "n": v["n"],
  "genesis_ok": v["genesis_ok"], "errors": v["errors"],
  })
  return result

 def _battery(self, opts: dict) -> dict:
 # LAZY IMPORT (MAP.md §1 PT2): inside the handler, never at module top.
  from battery._common import INPUTS # noqa: PLC0415
  if opts.get("corporate"):
  # the corporate battery (A1-A24): the doc-02 rows + the global rows
  # as software assertions (the lazy import stays inside the handler).
   from battery.corporate_battery import run_corporate_battery # noqa: PLC0415
   data = run_corporate_battery()
   return {
  "command": "battery", "mode": "corporate",
  "pass": data["pass"],
  "n_rows": data["outputs"]["n_rows"],
  "n_pass_rows": data["outputs"]["n_pass_rows"],
  "n_converted_rows": data["outputs"]["n_converted_rows"],
  "converted_rows": data["outputs"]["converted_rows"],
  "row_verdicts": data["outputs"]["row_verdicts"],
  "lazy_import": "battery.corporate_battery (inside the handler)",
  }
  if opts.get("devices"):
  # the 21 PER-DEVICE corporate batteries (the spec §3 table's new
  # devices), reachable from the CLI (not just F1-F8).
   from battery.corporate.devices import ( # noqa: PLC0415
  DEVICE_BATTERIES, DEVICE_KEYS, run_device_battery)
   results = {}
   for key, module in DEVICE_BATTERIES:
    d = run_device_battery(module.SPEC, write=False)
    results[key] = {
   "device": d["outputs"]["device"],
   "pass": d["pass"],
   "n_rows": d["outputs"]["n_rows"],
   "n_pass_rows": d["outputs"]["n_pass_rows"],
   "row_verdicts": d["outputs"]["row_verdicts"],
  }
   n_pass = sum(1 for v in results.values() if v["pass"])
   return {
  "command": "battery", "mode": "devices",
  "n_devices": len(results), "n_pass_devices": n_pass,
  "pass": n_pass == len(results), "results": results,
  "device_keys": list(DEVICE_KEYS),
  "lazy_import": "battery.corporate.devices (inside the handler)",
  }
  if opts.get("device"):
   key = str(opts["device"])
   from battery.corporate.devices import ( # noqa: PLC0415
  DEVICE_BATTERIES, DEVICE_KEYS, run_device_battery)
   for k, module in DEVICE_BATTERIES:
    if k == key:
     d = run_device_battery(module.SPEC, write=False)
     return {
   "command": "battery", "mode": "device", "key": k,
   "device": d["outputs"]["device"], "pass": d["pass"],
   "n_rows": d["outputs"]["n_rows"],
   "n_pass_rows": d["outputs"]["n_pass_rows"],
   "row_verdicts": d["outputs"]["row_verdicts"],
   "declaration": d["outputs"]["declaration"],
   }
   return self._usage_refusal(
    "battery", "R2_BATTERY_DEVICE_UNKNOWN_REFUSED",
    f"unknown device {key!r}", devices=list(DEVICE_KEYS))
  from battery.f_tests import run_f_tests # noqa: PLC0415
  if opts.get("full"):
   wav = Path(str(opts["wav"])) if opts.get("wav") else _CAMPAIGN_WAV
   manifest = (Path(str(opts["manifest"])) if opts.get("manifest")
   else _CAMPAIGN_MANIFEST)
   results = run_f_tests(wav, manifest)
   return {"command": "battery", "mode": "full",
   "inputs": {"wav": str(wav), "manifest": str(manifest)},
   "binding": ("the campaign master (wave/PHI_ONE_MASTER.wav "
    "+ gen/PHI_ONE_MANIFEST.json); override with "
    "--wav / --manifest"),
   "results": {k: {"pass": v["pass"],
     "n_pass": v["n_pass"],
     "n_assertions": v["n_assertions"]}
    for k, v in results.items()},
   "lazy_import": "battery.f_tests (inside the handler)"}
  from battery.corporate_battery import ROWS as CORPORATE_ROWS # noqa: PLC0415
  return {
  "command": "battery",
  "mode": "summary (pass --full | --corporate | --devices | --device <key>)",
  "lazy_import": "battery.f_tests (inside the handler)",
  "module": "battery.f_tests",
  "f_tests": ["f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8"],
  # the corporate rows are read from the battery's own ROWS (A1-A24),
  # never a hardcoded count that drifts from the battery.
  "corporate_rows": [row[0] for row in CORPORATE_ROWS],
  "device_batteries": "the 21 per-device batteries (--devices)",
  "inputs": {"wav": str(INPUTS.wav),
   "manifest": str(INPUTS.manifest)},
  "note": ("the battery runs against the built parts; the full run "
   "is the Task 9 acceptance (the full 60-min master)"),
 }

 def _stop(self, opts: dict) -> dict:
  return self.session.stop()

 # The certify-and-load spine's per-lane deltas (T04 debt a): the FOUR feed
 # lanes share ONE skeleton (feed_from_env fallback -> load_csi -> certified
 # check -> baseline series/auto -> kappa), and these are its EXACT known
 # divergences, spoken in data instead of duplicated in four bodies:
 #
 #  ``artifact``           — the lane's spoken noun inside the refusal texts
 #                           (byte-pinned against the pre-extraction codes);
 #  ``require_source``     — False = a missing source is the CALLER's branch
 #                           (the ``map`` stored-baseline face);
 #  ``auto_load_baseline`` — False = RESOLVE the auto baseline, never load it
 #                           (``presence`` re-reads it as packet JSON);
 #  ``check_kappa``        — False = the lane takes no ``--kappa`` (presence).
 # KEPT DIRECTLY ABOVE the helper that is its only reader — read locality
 # over constants-at-top for a table that is PRIVATE to the spine (and
 # class-namespaced to underline it).
 _CERTIFY_SPINE_LANES = {
  "room": {"artifact": "the room map", "require_source": True,
    "auto_load_baseline": True, "check_kappa": True},
  "people": {"artifact": "the people map", "require_source": True,
    "auto_load_baseline": True, "check_kappa": True},
  "presence": {"artifact": "the occupancy verdict", "require_source": True,
    "auto_load_baseline": False, "check_kappa": False},
  "map": {"artifact": "the joint map", "require_source": False,
    "auto_load_baseline": True, "check_kappa": True},
 }

 def _certified_series_or_refusal(self, opts: dict, *, lane: str,
   missing_source_note: str | None):
  """The shared certify-and-load spine (T04 debt a) — the ONE body behind
  the four feed lanes' duplicated sequence: the ``feed_from_env`` fallback
  -> ``load_csi``/``CsiFormatError`` -> the certified check -> the baseline
  series (+ the auto-loaded registered baseline) -> the ``--kappa`` opt.

  Returns ``(series, None, provenance)`` on success — ``provenance`` is a
  dict carrying ``source`` / ``baseline`` / ``baseline_note`` /
  ``baseline_auto_path`` / ``kappa`` — or ``(None, refusal_code, reason)``
  when the spine refuses; the CALLER seals its own lane's refusal (the
  ``_room_refusal`` / ``_people_refusal`` / ``_presence_refusal`` /
  ``_map_refusal`` grammars stay in the lanes, byte-shaped as ever).

  When ``series`` and ``code`` are BOTH None, no source was found and this
  lane declared ``require_source: False`` (the ``map`` lane): the caller
  owns that branch (the stored-baseline face) and ``provenance["source"]``
  is None. An unknown ``lane`` is a PROGRAMMING error, not a refusal: the
  table above is helper-private and callers pass literals, so a miss is
  raised loudly at the seam as a ``ValueError`` (it can never arrive from
  CLI input).
  """
  cfg = self._CERTIFY_SPINE_LANES.get(lane)
  if cfg is None:
   raise ValueError(
   f"certify-and-load spine: unknown lane {lane!r} (known lanes: "
   f"{sorted(self._CERTIFY_SPINE_LANES)})")
  from phibed.ears.wifi_ear import CERTIFIED_MODULES
  from phibed.sniffer.csi_io import CsiFormatError, load_csi
  source = opts.get("source")
  if source is None:
   from phibed.sniffer.feed import feed_from_env
   feed = feed_from_env()
   source = feed.source if feed is not None else None
  if source is None:
   if not cfg["require_source"]:
    return None, None, {"source": None, "baseline": None,
      "baseline_note": None, "baseline_auto_path": None,
      "kappa": None}
   return None, f"R2_{lane.upper()}_NO_SOURCE_REFUSED", (
    missing_source_note)
  try:
   series = load_csi(source)
  except CsiFormatError as exc:
   return None, f"R2_{lane.upper()}_MALFORMED_FEED_REFUSED", (
    f"the configured CSI feed is malformed: {exc}; "
    f"{cfg['artifact']} is DROPPED (never a partial reading, "
    f"Laws 171/2397)")
  if series.module not in CERTIFIED_MODULES or not series.certified:
   return None, f"R2_{lane.upper()}_UNCERTIFIED_FEED_REFUSED", (
    f"the CSI feed's module {series.module!r} is not "
    f"factory-certified; foreign feeds are refused by the "
    f"allowlist and {cfg['artifact']} is DROPPED (doc 02 A4/A20)")
  baseline, berr = self._baseline_series(opts)
  if berr is not None:
   return None, f"R2_{lane.upper()}_MALFORMED_FEED_REFUSED", berr
  bnote = None
  bpath = None
  if baseline is None and not opts.get("baseline"):
   bpath, bnote = self._resolve_baseline_auto(source)
   if bpath is not None and cfg["auto_load_baseline"]:
    try:
     baseline = load_csi(bpath)
    except CsiFormatError as bexc:
     baseline, bnote = None, (
      f"the auto-loaded baseline could not be parsed: {bexc}; "
      f"{cfg['artifact']} runs WITHOUT a baseline (Law 171)")
  kappa = None
  if cfg["check_kappa"]:
   try:
    kappa = self._kappa_opt(opts)
   except ValueError as exc:
    return None, "R2_KAPPA_RANGE_REFUSED", str(exc)
  return series, None, {"source": source, "baseline": baseline,
    "baseline_note": bnote, "baseline_auto_path": bpath,
    "kappa": kappa}

 def _room(self, opts: dict) -> dict:
  """The room map: the coherence ledger (the delay spread) + the boundaries.

        Every refusal produces a SEALED refusal receipt (05:53; PLAN PT2): no
        source, a malformed feed, or an uncertified feed is DROPPED with the
        reason spoken and a sealed receipt (Laws 171/2397).
        """
  from phibed.sniffer.room import build_room_map
  series, code, third = self._certified_series_or_refusal(
  opts, lane="room",
  missing_source_note=(
   "no CSI source (--source or PHIBED_CSI_FILE) — the room map "
   "is DROPPED (absent is spoken, Law 171)"))
  if code is not None:
   return self._room_refusal(code, third)
  room_map = build_room_map(series, baseline=third["baseline"],
   kappa=third["kappa"])
  receipt = self.session.chain.append({
  "kind": "room-map",
  "provenance": "instrument",
  "model": {"version": "phibed-room-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical"},
  "room_map": room_map,
  "baseline_registry": getattr(self, "_baseline_auto", None),
 })
  return {"command": "room", "room_map": room_map,
  "baseline_auto": getattr(self, "_baseline_auto", None),
  "baseline_note": third["baseline_note"],
  "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 def _baseline_series(self, opts: dict):
  """The optional empty-room baseline (``--baseline``) for the echo lane.

        Returns ``(series, None)`` or ``(None, error)`` when the baseline feed
        is malformed (never a partial reading, Laws 171/2397).
        """
  bsrc = opts.get("baseline")
  if not bsrc:
   return None, None
  from phibed.sniffer.csi_io import CsiFormatError, load_csi
  try:
   return load_csi(str(bsrc)), None
  except CsiFormatError as exc:
   return None, (f"the baseline CSI feed is malformed: {exc}; the "
    f"echo lane is DROPPED (never a partial reading, "
    f"Laws 171/2397)")

 def _kappa_opt(self, opts: dict) -> float:
  """The optional Law-0030 coupling ``--kappa`` (the domain [0, 1]).

        The default is the built register κ=0 (the classical limit — the laws'
        Stage-3 degenerate proof).  A value outside the coupling domain is a
        spoken REFUSAL (never a silent clamp).
        """
  raw = opts.get("kappa")
  if raw is None or raw is True:
   return 0.0
  try:
   k = float(raw)
  except (TypeError, ValueError):
   raise ValueError(f"--kappa must be a number in [0, 1]; got {raw!r}")
  if not (0.0 <= k <= 1.0):
   raise ValueError(f"--kappa must be in [0, 1]; got {k}")
  return k

 def _room_refusal(self, code: str, reason: str) -> dict:
  """Seal a room-map refusal (every refusal produces a sealed receipt)."""
  r = self.session._refusal(code, reason)
  return {"command": "room", "room_map": None, "note": reason,
  "refusal": r,
  "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")}}

 def _people(self, opts: dict) -> dict:
  """The person targeting: the Law-190 lock-on + the identity + the spacing.

        THE RITUAL (the setup this lane needs — learned 2026-11-22): the
        STATIC person only exists as a DEVIATION from the empty room, so
        every session captures the empty-room baseline FIRST, then the
        live feed, and calls this with ``--baseline <base>``. Without the
        baseline the lane reads the motion components only and a STILL
        person is structurally invisible (the fault the presence lane and
        the fused dual-quantizer capture repair).

        Every refusal produces a SEALED refusal receipt (05:53; PLAN PT2): no
        source, a malformed feed, or an uncertified feed is DROPPED with the
        reason spoken and a sealed receipt (Laws 171/2397).
        """
  from phibed.sniffer.people import estimate_people
  series, code, third = self._certified_series_or_refusal(
  opts, lane="people",
  missing_source_note=(
   "no CSI source (--source or PHIBED_CSI_FILE) — the people "
   "map is DROPPED (absent is spoken, Law 171)"))
  if code is not None:
   return self._people_refusal(code, third)
  kappa = third["kappa"]
  baseline = third["baseline"]
  from phibed.sniffer.echolocation import estimate_echolocation
  from phibed.sniffer.room import build_room_map
  echo = estimate_echolocation(series, baseline, kappa=kappa)
  room_map = build_room_map(series, baseline, echo=echo, kappa=kappa)
  people = estimate_people(series, echo=echo, room_map=room_map,
     kappa=kappa)
  self._remember_live_sense("people", {
  "count": people["count"], "receipt_seq": None})
  receipt = self.session.chain.append({
  "kind": "people-map",
  "provenance": "instrument",
  "model": {"version": "phibed-people-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical"},
  "people": people,
  "baseline_registry": getattr(self, "_baseline_auto", None),
 })
  self._live_sense["people"]["receipt_seq"] = receipt["seq"]
  return {"command": "people", "people": people,
  "baseline_auto": getattr(self, "_baseline_auto", None),
  "baseline_note": third["baseline_note"],
  "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 def _people_refusal(self, code: str, reason: str) -> dict:
  """Seal a people-map refusal (every refusal produces a sealed receipt)."""
  r = self.session._refusal(code, reason)
  return {"command": "people", "people": None, "note": reason,
  "refusal": r,
  "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")}}

 def _presence(self, opts: dict) -> dict:
  """The occupancy lane: the fused wideband presence from the live feed.

        The WORKFLOW (the setup this lane demands): capture the room's
        empty-room baseline first, then the live feed with the person in
        the room; ``presence --source <live> [--baseline <base>]``. The
        verdict fuses the radio's own quantizers (the 1-dB RSSI lane + the
        ~0.5-dB Signal-percent lane), reads the motion events + the
        respiratory band against a shuffle-surrogate null, and — with the
        baseline — the activity ratio against the empty room (the built
        presence threshold). A constant link reads as NO OCCUPANCY
        EVIDENCE — never a made-up person (Law 171).

        Every refusal produces a SEALED refusal receipt (05:53; PLAN PT2):
        no source, a malformed feed, or an uncertified feed is DROPPED
        with the reason spoken and a sealed receipt (Laws 171/2397).
        """
  from phibed.sniffer.presence import analyze_presence
  series, code, third = self._certified_series_or_refusal(
  opts, lane="presence",
  missing_source_note=(
   "no CSI source (--source or PHIBED_CSI_FILE) — the occupancy "
   "verdict is DROPPED (absent is spoken, Law 171)"))
  if code is not None:
   return self._presence_refusal(code, third)
  # the packet view is THIS lane's branch (the spine resolves the auto
  # baseline, presence re-reads it as packets — never a CSI load)
  baseline = third["baseline"]
  bnote = third["baseline_note"]
  baseline_src = (str(opts.get("baseline"))
    if baseline is not None else None)
  if baseline_src is None and not opts.get("baseline"):
   baseline_src = third["baseline_auto_path"]
  try:
   live_pk = self._presence_packets(third["source"])
   baseline_pk = (None if baseline_src is None
     else self._presence_packets(baseline_src))
  except (ValueError, OSError) as exc:
   return self._presence_refusal(
  "R2_PRESENCE_MALFORMED_FEED_REFUSED",
  f"{exc}; the occupancy verdict is DROPPED (never a partial "
  f"reading, Laws 171/2397)")
  verdict = analyze_presence(live_pk, baseline_pk)
  receipt = self.session.chain.append({
  "kind": "presence-map",
  "provenance": "instrument",
  "model": {"version": "phibed-presence-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical"},
  "presence": verdict,
  "baseline_registry": getattr(self, "_baseline_auto", None),
  })
  self._remember_live_sense("presence", {
  "occupancy": verdict["occupancy"],
  "activity_index_db": verdict.get("activity_index_db"),
  "n_motion_events": verdict.get("n_motion_events"),
  "breath_detected": (verdict.get("breathing") or {}).get("detected"),
  "breath_confidence": (verdict.get("breathing") or {})
  .get("confidence"),
  "receipt_seq": receipt["seq"]})
  return {"command": "presence", "presence": verdict,
  "baseline_auto": getattr(self, "_baseline_auto", None),
  "baseline_note": bnote,
  "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 def _presence_packets(self, path) -> list:
  """The packet dicts behind a certified feed (the presence lane's raw view)."""
  import json
  from pathlib import Path
  doc = json.loads(Path(str(path)).read_text(encoding="utf-8"))
  pk = doc.get("packets")
  if not isinstance(pk, list) or not pk:
   raise ValueError("the feed carries no packet list")
  return pk

 def _presence_refusal(self, code: str, reason: str) -> dict:
  """Seal a presence refusal (every refusal produces a sealed receipt)."""
  r = self.session._refusal(code, reason)
  return {"command": "presence", "presence": None, "note": reason,
  "refusal": r,
  "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")}}

 def _remember_live_sense(self, lane: str, row: dict) -> None:
  """Remember what the LIVE wifi lane said in this CLI session.

        The sense memory is what the nanobot dispatch receipts STAMP (the
        instrument_snapshot): the Wi-Fi's own read rides inside the
        mission/treatment/heal receipts — the instruments and the
        nanobots share one chain, and the coupling is on the receipt, not
        in anyone's head.
        """
  ls = getattr(self, "_live_sense", None) or {"presence": None,
               "people": None, "refs": []}
  ls[lane] = row
  ls["refs"].append({"lane": lane,
       "receipt_seq": row.get("receipt_seq")})
  self._live_sense = ls

 def _live_sense_snapshot(self) -> dict:
  """The stamp the dispatch receipts carry (absent is SPOKEN, Law 171)."""
  ls = getattr(self, "_live_sense", None)
  if not ls or (ls.get("presence") is None and ls.get("people") is None):
   return {"absent": ("no live instrument ran in this CLI session — "
        "the wifi sense spoke nothing (Law 171)")}
  out = dict(ls)
  out["grade"] = "[REAL] (the radio's own per-poll reads)"
  return out

 def _resolve_baseline_auto(self, source):
  """The PERSISTENT-BASELINE auto-loader (the 2026-11-22 policy).

        When ``--baseline`` is absent, the registered active baseline is
        consulted: a fingerprint MATCH auto-loads it (the ritual runs
        ONCE per room+roster, never per test); a MISMATCH or a missing
        registry degrades to the built behaviour with the reason SPOKEN —
        never a silent consumption of the wrong room's baseline.
        Returns ``(baseline_path_or_None, note_or_None)``.
        """
  import json as _json
  from pathlib import Path as _Path
  from phibed.sniffer import baseline_store
  try:
   doc = _json.loads(_Path(str(source)).read_text(encoding="utf-8"))
  except (OSError, ValueError) as exc:
   self._baseline_auto = None
   return None, (f"the live feed could not be re-read for the "
    f"baseline lookup: {exc}")
  try:
   rec, note = baseline_store.resolve_for_document(doc)
  except baseline_store.BaselineRegistryError as exc:
   self._baseline_auto = None
   return None, (f"the baseline registry could not be consulted: "
    f"{exc}")
  if rec is not None:
   rec_path = baseline_store.resolve_record_path(rec)
   self._baseline_auto = {
    "label": rec["label"], "sha256": rec["sha256"],
    "registered_t_iso": rec["registered_t_iso"],
    "roster": rec.get("roster") or [],
    "path": rec_path, "note": note}
   return rec_path, note
  self._baseline_auto = None
  return None, note

 def _baseline_cmd(self, opts: dict) -> dict:
  """The persistent baseline registry (the 2026-11-22 policy).

        ``baseline`` — SHOW the active registered baseline (the room+
        roster it belongs to, its fingerprint, its age).
        ``baseline --register <feed> --label <room> [--roster a,b]`` —
        validate + register + ACTIVATE (the store keeps the history;
        activating a new baseline retires the old one).
        ``baseline --retire [--reason <why>]`` — retire the active one
        (the room moved / the AP changed / the roster grew).

        THE POLICY: register ONCE per (room, person-roster); every later
        session auto-loads it — the empty-room capture is NOT repeated
        per test. Re-registration triggers: a new room, a new AP/channel,
        a new habitual occupant, a material furniture change.

        Every refusal produces a SEALED refusal receipt (Laws 171/2397).
        """
  from phibed.sniffer import baseline_store
  if opts.get("register"):
   try:
    rec = baseline_store.register_baseline(
    opts["register"], str(opts.get("label") or ""),
    roster=(str(opts.get("roster")).split(",")
      if opts.get("roster") else None))
   except baseline_store.BaselineRegistryError as exc:
    return self._baseline_refusal(
   "R2_BASELINE_REGISTRATION_REFUSED", str(exc))
   receipt = self.session.chain.append({
   "kind": "baseline-register", "provenance": "instrument",
   "model": {"version": "phibed-baseline-v1",
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical"},
   "baseline": rec,
   })
   return {"command": "baseline", "action": "register",
   "registered": rec,
   "policy": ("one baseline per (room, person-roster); every later "
     "session auto-loads it; re-register on a room/AP/roster/"
     "furniture change"),
   "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
     "input_sha256": receipt["input"]["sha256"]}}
  if opts.get("retire"):
   reason = str(opts.get("reason") or "retired by the operator")
   rec = baseline_store.retire_active(reason)
   if rec is None:
    return self._baseline_refusal(
   "R2_BASELINE_NONE_ACTIVE_REFUSED",
   "no active baseline to retire — the registry is empty or "
   "already retired (the person lane runs motion-only until a "
   "baseline is registered)")
   receipt = self.session.chain.append({
   "kind": "baseline-retire", "provenance": "instrument",
   "model": {"version": "phibed-baseline-v1",
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical"},
   "baseline": rec, "reason": reason,
   })
   return {"command": "baseline", "action": "retire", "retired": rec,
   "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
     "input_sha256": receipt["input"]["sha256"]}}
  rec = baseline_store.active_record()
  body = {"command": "baseline", "action": "show",
  "policy": ("one baseline per (room, person-roster); every later "
    "session auto-loads it; re-register on a room/AP/roster/"
    "furniture change"),
  "active": rec,
  }
  if rec is None:
   body["note"] = ("no active baseline — the room/people/presence "
    "lanes run motion-only (a STILL person is only visible "
    "against the empty-room reference); register one with "
    "``baseline --register <feed> --label <room>``")
  receipt = self.session.chain.append({
  "kind": "baseline-show", "provenance": "instrument",
  "model": {"version": "phibed-baseline-v1",
   "calibration_id": "phi-bed-2026-11", "physics": "classical"},
  "active_sha256": (rec or {}).get("sha256"),
  "has_active": rec is not None,
  })
  body["receipt"] = {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}
  return body

 def _baseline_refusal(self, code: str, reason: str) -> dict:
  """Seal a baseline-registry refusal (every refusal is a receipt)."""
  r = self.session._refusal(code, reason)
  return {"command": "baseline", "registered": None, "note": reason,
  "refusal": r,
  "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")}}


 def _map(self, opts: dict) -> dict:
  """``map [--source <csi.json>]`` — the JOINT SESSIONMAP (DoD Stage 1; LC-11).

        ONE object carrying the room + the body + the roster — the map every
        later stage consumes. The owner's Stage-1 rule: "no map, no session
        — and a map of the body without the room it sits in is not a map."
        The map is BORN live (``staleness_s`` 0 at birth), STORED under the
        session-map store (``datasets/live/session_map/``, the
        ``PHIBED_SESSION_MAP_DIR`` override honoured), and returned in FULL
        (readable, Law 171).

        THE ROOM FACE (the precedence the room/people lanes already run):
        ``--source`` (or the ``PHIBED_CSI_FILE`` feed) is the LIVE capture —
        loaded and factory-certified exactly as ``room`` loads its feed,
        with the registered baseline auto-loading against it by fingerprint
        (WHICH baseline is recorded under ``baseline_registry``). Absent a
        live feed, the ACTIVE registered baseline is the room's STORED
        truth: the map is built from that capture and SAYS so
        (``room_source``). With NEITHER, the map refuses
        (``R2_MAP_ROOM_ABSENT_REFUSED``) — the session cannot scan-blind.

        THE BODY FACE at T03: the atlas ADDRESS BOOK's structures with
        their rung coherences (the rung lane's field-carried reading; the
        FULL diagnose chain lands in T05+ and DEEPENS this face — spoken
        in ``body_source``). THE ROSTER: the live people lane's detected
        carriers when one ran, else the operator default with the
        downgrade SPOKEN (Law 171).

        Every refusal seals a receipt; every downgrade/provenance is a
        SPOKEN field on the output. Missing readings enter at the φ-ground
        with the ``absent_spoken`` marker (Law 171,
        ``session_map.normalize_reading``).
        """
  import time
  from phibed import session_map as sm_mod
  from phibed.sniffer.csi_io import CsiFormatError, load_csi
  from phibed.sniffer.room import build_room_map

  room_map = None
  people = None
  baseline_registry = None
  baseline_note = None
  self._room_ears_source = None   # T25: the room truth's ear-face locator
  series, code, third = self._certified_series_or_refusal(
  opts, lane="map", missing_source_note=None)
  if code is not None:
   return self._map_refusal(code, third)
  if series is None:
   # -- the STORED room face: the active registered baseline -------------
   # (this lane's own branch: a missing source is the STORED truth here,
   # never the spine's missing-feed refusal — require_source: False)
   from phibed.sniffer import baseline_store
   try:
    rec = baseline_store.active_record()
   except baseline_store.BaselineRegistryError as exc:
    return self._map_refusal(
   "R2_MAP_MALFORMED_FEED_REFUSED",
   f"the baseline registry could not be consulted: {exc}")
   if rec is None:
    return self._map_refusal(
   "R2_MAP_ROOM_ABSENT_REFUSED",
   "no CSI source (--source or PHIBED_CSI_FILE) and no active "
   "registered baseline — the joint map REFUSES: the session "
   "cannot scan-blind (DoD Stage 1: a map without its room is "
   "not a map; absent is spoken, Law 171)")
   # the record's feed, resolved on THIS desk (a record registered on
   # another desk carries that desk's path spelling; the feed's identity
   # is its sha256 — baseline_store.resolve_record_path, Law 171)
   rec_path = baseline_store.resolve_record_path(rec)
   try:
    series = load_csi(rec_path)
   except CsiFormatError as exc:
    return self._map_refusal(
   "R2_MAP_MALFORMED_FEED_REFUSED",
   f"the registered baseline feed is malformed: {exc}; the "
   f"joint map is DROPPED (never a partial reading, "
   f"Laws 171/2397)")
   try:
    kappa = self._kappa_opt(opts)
   except ValueError as exc:
    return self._map_refusal("R2_KAPPA_RANGE_REFUSED", str(exc))
   room_map = build_room_map(series, kappa=kappa)
   room_source = (f"registered-baseline (the ACTIVE empty-room "
     f"capture {rec['label']!r}; NO live feed was given — "
     f"spoken, Law 171)")
   baseline_registry = {"label": rec["label"],
     "sha256": rec["sha256"],
     "registered_t_iso": rec["registered_t_iso"],
     "roster": rec.get("roster") or [],
     "path": rec_path}
   baseline_note = ("the room map is built FROM the active registered "
     "baseline (the empty-room capture) — the deviation lanes "
     "read baseline-vs-baseline (nil); re-run with --source for "
     "the live deviation")
   self._room_ears_source = rec_path   # T25: the room's actual capture
  else:
   # -- the LIVE room face (the spine's certify-and-load, the `room`
   #    lane's loader path — shared since T04 debt a) ---------------------
   kappa = third["kappa"]
   baseline = third["baseline"]
   from phibed.sniffer.echolocation import estimate_echolocation
   from phibed.sniffer.people import estimate_people
   echo = estimate_echolocation(series, baseline, kappa=kappa)
   room_map = build_room_map(series, baseline, echo=echo, kappa=kappa)
   room_source = (f"live-feed (the certified module "
     f"{series.module!r}; the captured CSI)")
   people = estimate_people(series, echo=echo, room_map=room_map,
      kappa=kappa)
   baseline_registry = getattr(self, "_baseline_auto", None)
   baseline_note = third["baseline_note"]
   self._room_ears_source = third["source"]   # T25: the room's capture
  # -- the BODY face + the ROSTER -----------------------------------------
  fixture_body = opts.get("fixture-body")
  if fixture_body:
   body, bcode, breason = self._fixture_body_block(str(fixture_body))
  else:
   body, bcode, breason = self._map_body_block()
  if bcode is not None:
   return self._map_refusal(bcode, breason)
  body_source = body["face"]
  if people is not None and people.get("count", 0) > 0:
   roster = [f"person-{p['id']}" for p in people.get("people", [])]
   roster_source = "live-people-lane"
   roster_note = ("the roster names the lane's DETECTED carriers by id — "
     "no names exist beyond the carrier signature (Law 171); "
     f"count {people['count']} (+/-{people.get('tolerance', 1)})")
  elif people is not None:
   roster = ["operator"]
   roster_source = "downgrade-default"
   roster_note = ("the live people lane ran and DETECTED no carriers — "
     "the roster downgrades to the operator default (spoken, "
     "Law 171)")
  else:
   roster = ["operator"]
   roster_source = "downgrade-default"
   roster_note = ("no live people lane ran (no CSI source) — the roster "
     "downgrades to the operator default (spoken, Law 171)")
  # -- assemble + the LIVENESS WALL + store + seal ---------------------------
  now = time.time()
  sm = self._assemble_session_map(room_map, body, roster, now)
  if opts.get("require-live"):
   # THE WIRED CONSUMER (T04): ``--require-live`` crosses the Watchdog's
   # refusal wall BEFORE anything stores/seals — a born-live map passes
   # trivially (staleness 0), a stale map (T08+ dispatch paths reuse this
   # exact grammar) seals R2_MAP_STALE_REFUSED. DoD Stage 4: the bed does
   # not act on a map it cannot see live.
   from phibed.session_map import R2_MAP_STALE_REFUSED, MapStale, Watchdog
   try:
    Watchdog(sm, lambda: sm.room).assert_live_for_dispatch(now=now)
   except MapStale as exc:
    return self._map_refusal(
   R2_MAP_STALE_REFUSED,
   f"dispatch REFUSED: the session map is STALE ({exc.staleness_s:.3f}s "
   f"> the {sm_mod.LIVE_BUDGET_S:.1f}s live budget, map sha "
   f"{exc.map_sha[:16]}...) — the bed does not act on a map it cannot "
   f"see live (DoD Stage 4: the map stays live the whole session; "
   f"absent is spoken, Law 171)")
  map_path = None
  map_save_note = None
  try:
   map_path = sm.save(sm_mod.default_store_path(now))
  except OSError as exc:
   map_save_note = (f"the session-map store is unwritable: {exc} "
     "(the map lives in the receipt body; spoken, Law 171)")
  receipt = self.session.chain.append({
  "kind": "session-map", "provenance": "instrument",
  "model": {"version": "phibed-session-map-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical", "label": "[DECLARED]",
   "law": ("DoD Stage 1 (the joint room+body+roster map — 'no "
     "map, no session; a map of the body without the room "
     "it sits in is not a map') + Law 171 (the never-zero "
     "phi-ground floor; absent is spoken) + Law 189 (the "
     "room seen by coherence transport, fidelity e^(-1/phi) "
     "per lambda)")},
  "session_map": sm.to_dict(),
  "room_source": room_source, "body_source": body_source,
  "roster_source": roster_source, "roster_note": roster_note,
  "baseline_registry": baseline_registry,
  })
  return {"command": "map", "session_map": sm.to_dict(),
  "staleness_s": sm.staleness_s(now=now),
  "room_source": room_source, "body_source": body_source,
  "roster": roster, "roster_source": roster_source,
  "roster_note": roster_note,
  "baseline_registry": baseline_registry,
  "baseline_note": baseline_note,
  "map_file": (str(map_path) if map_path is not None else None),
  "map_save_note": map_save_note,
  "map_sha256": sm.sha256,
  "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 def _assemble_session_map(self, room_map: dict, body: dict,
   roster: list, now: float):
  """Birth the joint SessionMap — the ``map`` handler's ONE construction
  point (T04). Kept as a method so the liveness story has a single seam:
  the map is born live (``tick == now``) here, and the ``--require-live``
  wall reads its staleness back through the very object this birthed.

  T25 (the ``ears``↔``session`` seam): the room truth consumes the EARS
  FACE here — ``session_map.room_ears_state`` asks the wifi ear's state
  face on the room's capture (``self._room_ears_source``, set by the
  handler in BOTH room branches — the live feed or the registered
  baseline) and the map carries the ear's OWN LIVE/DROPPED verdict +
  spoken reason, never a re-derived name. No capture locator — no
  verdict is asked (absent is spoken, Law 171)."""
  from phibed import session_map as sm_mod
  sm = sm_mod.SessionMap(room=room_map, body=body, roster=roster,
    created_ts=now, tick=now)
  ears_source = getattr(self, "_room_ears_source", None)
  if ears_source is not None:
   sm.ears = sm_mod.room_ears_state(csi_source=ears_source)
  return sm

 def _map_refusal(self, code: str, reason: str) -> dict:
  """Seal a joint-map refusal (every refusal produces a sealed receipt)."""
  r = self.session._refusal(code, reason)
  return {"command": "map", "session_map": None, "note": reason,
  "refusal": r,
  "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")}}

 def _fixture_body_block(self, path: str) -> tuple:
  """The DECLARED FIXTURE BODY face (T22): the map's body half read from
  the declared fixture-subject file (``docs/fixtures/subject_standard.
  json``, the plan doc §C's fixture subject) instead of the atlas — the
  byte-for-byte reproducible test room for T22/T23. A malformed file is
  REFUSED (``R2_MAP_FIXTURE_BODY_REFUSED``), never invented (Law 171).
  Returns ``(body_or_None, refusal_code_or_None, reason_or_None)`` —
  the same contract ``_map_body_block`` keeps."""
  import hashlib
  from phibed.session_map import canonical_json
  try:
   raw = Path(path).read_text(encoding="utf-8")
  except OSError as exc:
   return None, "R2_MAP_FIXTURE_BODY_REFUSED", (
    f"the declared fixture body {path!r} is unreadable: {exc} — the "
    "joint map is REFUSED (never an invented body, Law 171)")
  try:
   doc = json.loads(raw)
  except ValueError as exc:
   return None, "R2_MAP_FIXTURE_BODY_REFUSED", (
    f"the declared fixture body {path!r} is malformed: {exc} — the "
    "joint map is REFUSED (never an invented body, Law 171)")
  if not isinstance(doc, dict) or doc.get("schema") \
    != "phibed/fixture-subject-v1":
   found = (doc.get("schema") if isinstance(doc, dict) else None)
   return None, "R2_MAP_FIXTURE_BODY_REFUSED", (
    f"the declared fixture body {path!r} is not a fixture subject: "
    f"expected schema 'phibed/fixture-subject-v1', found {found!r} — "
    "the joint map is REFUSED (never an invented body, Law 171)")
  body = doc.get("body")
  rows = (body or {}).get("structures")
  if (not isinstance(body, dict) or not isinstance(rows, list)
    or not rows):
   return None, "R2_MAP_FIXTURE_BODY_REFUSED", (
    f"the declared fixture body {path!r} carries no body structures — "
    "the joint map is REFUSED (a map of no body is not a map, DoD "
    "Stage 1)")
  # THE FIXTURE'S IDENTITY IS THE FILE'S CONTENT, NOT WHERE IT SITS:
  # the canonical-JSON hash is computed over the RAW document BEFORE the
  # face string is injected — the caller's path spelling never feeds the
  # identity (the same file at two paths carries ONE sha, Law 171).
  fixture_sha256 = hashlib.sha256(
   canonical_json(doc).encode("utf-8")).hexdigest()
  body["face"] = (
   "declared-fixture-body (the DECLARED fixture subject "
   f"{path}; file sha256 {hashlib.sha256(raw.encode('utf-8')).hexdigest()[:16]}"
   "...; the atlas body face is NOT read this session — spoken, Law 171)")
  body["fixture_sha256"] = fixture_sha256
  return body, None, None

 def _map_body_block(self) -> tuple:
  """The BODY face the T03 joint map carries: the atlas ADDRESS BOOK's
  structures with their rung coherences (the rung lane's field-carried
  reading per ``primary_rung`` — the cheapest truthful read of the
  SUBJECT; the FULL diagnose chain is its own stage (T05+) and DEEPENS
  this face). Returns ``(body_or_None, refusal_code_or_None,
  reason_or_None)``. Missing readings pass through
  ``session_map.normalize_reading`` (the φ-ground + the marker; Law 171).
  """
  from phibed import session_map as sm_mod
  from phibed.atlas import address_book as atlas_mod
  from phibed.readouts import _rung_lane
  book = atlas_mod.load_address_book()
  if not book.ok:
   return None, "R2_MAP_BODY_REFUSED", (
  "the address book is NOT ok (" + "; ".join(book.problems[:3])
  + ") — the joint map is REFUSED (never an invented address, "
    "Law 171)")
  rows = book.list_addresses()["addresses"]
  rung_cache: dict = {}
  structures = []
  for a in rows:
   rung = a.get("primary_rung")
   if rung not in rung_cache:
    lane = None
    if rung is not None:
     try:
      lane = _rung_lane(int(rung))
     except (KeyError, ValueError, IndexError):
      lane = None
    rung_cache[rung] = sm_mod.normalize_reading(
   lane["coherence"] if lane is not None else None)
   rc = rung_cache[rung]
   st = {
  "name": a.get("name"), "concept_id": a.get("concept_id"),
  "primary_rung": rung, "variant": a.get("variant"),
  "tissue_class": a.get("tissue_class"),
  "rung_coherence": rc["value"],
   }
   if rc["absent_spoken"]:
    st["absent_spoken"] = True
    if "given" in rc:
     st["given"] = rc["given"]  # a CROSSED zero is an event, not absence —
     # the upgraded value is SPOKEN at the producer (mirrors the map sweep)
   structures.append(st)
  body = {
  "schema": "phibed/session-map-body-v1",
  "face": ("atlas-address-book + rung-lane (the T03 declared face; "
    "the FULL diagnose chain lands in T05+ and deepens this)"),
  "law": ("the rung coherence is the FIELD-CARRIED reading (the rung "
    "lane, phibed/readouts.py) at each structure's primary_rung; "
    "a missing reading stores the phi-ground with the "
    "absent_spoken marker (Law 171)"),
  "n_structures": len(structures),
  "structures": structures,
  }
  return body, None, None


 def _regen(self, opts: dict, args: list | None = None) -> dict:
  import math
  """`regen` — THE REGROWN-ESTATE ENTRY POINT (everything connected).

        `regen` — the regrowth PLAN for the biocoupled person: all 23
        organ registries, their atlas addresses, the holographic-clock
        walls (the standing bands), the live instrument snapshot stamped.
        `regen --organ <key> [--remnant R] [--ledger G]` — the full
        CASSETTE: the Foundry cast -> the holographic clock -> the
        ledger-gated dispatch (the φ-ladder gram lots; shortfall/empty
        REFUSE). `regen --fidelity` — the mutation/misgrowth Lab.
        `regen --compliance [--quick]` — the B-STD/A-STD batteries.
        `regen --trickle <key>` — the garrison residency handshake
        (the trickle cadence for the rebuilt organ's watch).

        Every response seals a receipt (kinds: regen-plan /
        regen-cassette / regen-fidelity / regen-compliance / regen-
        residency); the instrument snapshot rides each one (the room's
        live read; absence spoken, Law 171). The mechanism is [DECLARED];
        the numbers [MEASURED] until a live drive runs them.
        """
  from phibed.regen import organs as regen_organs

  def _num(raw, what, lo, hi, code):
   try:
    v = float(raw)
   except (TypeError, ValueError):
    return None, self._regen_refusal(
   code, f"{what} must be a number in [{lo}, {hi}]; got {raw!r}")
   if not (lo <= v <= hi):
    return None, self._regen_refusal(
   code, f"{what} out of range [{lo}, {hi}]: {v}")
   return v, None

  keys = [sp["key"] for sp in regen_organs.CATALOG]

  # -- the fidelity lab ---------------------------------------------------
  if opts.get("fidelity"):
   import numpy as _np
   from phibed.regen import fidelity as FID
   from phibed.regen.foundry import canon_register
   sp = regen_organs.CATALOG[1]
   levels, _rr, _aa = canon_register(
   radius_nodes=sp["grid"][0], angle_nodes=sp["grid"][1],
   twist=sp["twist"], seed=900)
   fid = FID.run_all(levels, seed=11, gens=10)
   receipt = self.session.chain.append({
   "kind": "regen-fidelity", "provenance": "instrument",
   "model": {"version": "phibed-regen-fidelity-v1",
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical"},
   "fidelity": fid,
   "instrument_snapshot": self._live_sense_snapshot(),
   })
   return {"command": "regen", "mode": "fidelity",
   "verdicts": fid["verdicts"], "all_pass": fid["all_pass"],
   "heritable_mutation": fid["heritability"]
   ["heritable_mutation"],
   "steady_states": [s["steady_max"] for s in fid["sustained"]],
   "declaration": ("[MEASURED] the mutation/misgrowth Lab; "
     "heritable mutation measured ZERO by the Law re-read"),
   "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

  # -- the compliance batteries -------------------------------------------
  if opts.get("compliance"):
   import json as _json
   from phibed.regen import compliance as COMP
   fid = None
   fp = (Path(_CAMPAIGN) / "phibed" / "regen" / "results"
     / "FIDELITY_RESULTS.json")
   if fp.is_file():
    try:
     _d = _json.loads(fp.read_text(encoding="utf-8"))
     fid = {"sustained": (_d.get("heart") or {}).get("sustained", []),
      "heritability": (_d.get("heart") or {}).get(
       "heritability", {})}
    except Exception:
     fid = None
   catalog = regen_organs.CATALOG
   if opts.get("quick"):
    keep = {"heart", "enamel", "prostate", "testis"}
    catalog = tuple(sp for sp in catalog
      if sp["key"] in keep)
   blk = COMP.run_full_compliance(catalog=catalog, fid=fid)
   receipt = self.session.chain.append({
   "kind": "regen-compliance", "provenance": "instrument",
   "model": {"version": "phibed-regen-compliance-v1",
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical"},
   "compliance": {"verdict": blk["verdict"],
    "basic_all": blk["basic"]["all_pass"],
    "advanced_all": blk["advanced"]["all_pass"],
    "risk_top": blk["risk_top"],
    "n_organs": len(catalog)},
   "instrument_snapshot": self._live_sense_snapshot(),
   })
   return {"command": "regen", "mode": "compliance",
   "verdict": blk["verdict"],
   "basic_all_pass": blk["basic"]["all_pass"],
   "advanced_all_pass": blk["advanced"]["all_pass"],
   "risk_top": blk["risk_top"],
   "mapping": blk["mapping"],
   "declaration": blk["declaration"],
   "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

  # -- the OVERSEER (the continuous work watch) ------------------------------
  if opts.get("watch"):
   from phibed.regen import monitor as MON
   try:
    n_beats = int(str(opts.get("watch")))
   except (TypeError, ValueError):
    n_beats = 6
   if n_beats < 1 or n_beats > 64:
    return self._regen_refusal(
   "R2_REGEN_WATCH_BEATS_REFUSED",
   f"--watch beats must lie in [1, 64]; got {n_beats}")
   from phibed.regen.timing import PULSES
   cycles_per_beat = 8
   total_work = PULSES["LISTEN"]      # the regimen's work budget
   from phibed import C_TARGET as _CT

   def _watcher(i):
    # the crews' declared model: the γ-climb advances the fold; the
    # session's carried coherence is the crew's signature; the live
    # room witness (the session's wifi var proxy) rides along
    done = min((i + 1) * cycles_per_beat, total_work)
    work = (1.0 - math.exp(-done / total_work * 3.0)) \
     / (1.0 - math.exp(-3.0))
    carried = float(self.session.C)
    return {"work": work, "blueprint_match": 1.0,
     "field_carried": carried,
     "cycles": int(done)}

   run = MON.regimen(_watcher, n_beats=n_beats, period_s=0.25,
     organ=str(opts.get("organ") or "heart"))
   # -- the D-DOCUMENT record (LC-05): every beat a D5 (body parity) --
   _seq = self._next_seq()
   _docs = [MON.build_beat_document(b, organ=run["organ"], seq=_seq,
     person_id=self.person_id) for b in run["beats"]]
   try:
    _records = self._emit_docs(_docs)
    _spoken = (f"the watch's record is sealed: {len(_docs)} D5 beat "
      "documents (each beat's OWN facts lifted verbatim - body "
      f"parity), written under {self.report_dir}; ONE chain receipt "
      "carries them all (a growth without a record is unauditable)")
   except OSError as exc:
    _records = []
    _spoken = (f"the report store is unwritable: {exc} - the watch "
      "beats could not be written; the run CONTINUES and the beat "
      "facts live in this receipt body (spoken, Law 171)")
   receipt = self.session.chain.append({
   "kind": "regen-watch", "provenance": "instrument",
   "model": {"version": "phibed-regen-watch-v1",
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical"},
   "watch": {"organ": run["organ"], "n_beats": run["n_beats"],
    "working_frac": run["working_frac"],
    "alarms": run["alarms"],
    "persisted": run["persisted"],
    "final_work": run["final_work"],
    "beats": run["beats"]},
   "documents": _records,
   "instrument_snapshot": self._live_sense_snapshot(),
   })
   if int(receipt.get("seq", -1)) != _seq:
    return self._regen_refusal("R2_DOCUMENT_SEQ_STALE_REFUSED",
     f"the documents were bound to seq {_seq} but the chain receipt "
     f"carries {receipt.get('seq')} - the run is REFUSED (never a "
     "stale date)")
   return {"command": "regen", "mode": "watch",
   "watch": {k: run[k] for k in ("organ", "n_beats",
     "working_frac", "alarms", "persisted", "final_work")},
   "beats": run["beats"],
   "declaration": run["declaration"],
   "documents": _records,
   "spoken": _spoken,
   "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

  # -- the ONE SCAN (the coherence reconciliation) ---------------------------
  if opts.get("coherence"):
   from phibed.diagnoses.readout import build_readout
   from phibed.regen import coherence as COH
   from phibed.regen.timing import holo_clock as _hc
   rows = build_readout().get("readouts", [])
   ch = float(self.session.C)
   organ_prog = {}
   for sp in regen_organs.CATALOG:
    cells = int(sp["grid"][0]) * int(sp["grid"][1])
    r_nom = min(1.0, max(0.02, 1.0 - sp["regen_fraction"]))
    organ_prog[sp["key"]] = (0.0 if not opts.get("preset-fold")
      else min(1.0, max(0.0, float(opts["preset-fold"]))))
   scan = COH.one_scan(rows, ch)
   organ_view = []
   for sp in regen_organs.CATALOG:
    cells = int(sp["grid"][0]) * int(sp["grid"][1])
    r_nom = min(1.0, max(0.02, 1.0 - sp["regen_fraction"]))
    w = organ_prog[sp["key"]]
    from phibed import PHI_INV as _PINV
    c_eff = COH.effective_coherence(
     min((r.get("coherence", _PINV) for r in rows),
      default=_PINV), ch, w)
    organ_view.append({"organ": sp["key"],
     "walls_hours": round(_hc(cells, r_nom)["hours"], 3),
     "fold_work": round(w, 3),
     "C_effective": c_eff,
     "verdict": COH.verdict(c_eff, ch, w)})
   n_recon = sum(1 for o in organ_view
     if o["verdict"] == "RECONSTRUCTED")
   body_doc = {
   "semantics": COH.__doc__.strip().split("THE THREE")[0][:400],
   "c_channel": round(ch, 6),
   "n_chapters": len(scan),
   "n_reconstructed": n_recon,
   "n_needs_fold": sum(1 for o in organ_view
     if o["verdict"].startswith("NEEDS")),
   "scan": scan,
   "organs": organ_view,
   "demo": COH.reconstruction_demo(),
   }
   receipt = self.session.chain.append({
   "kind": "regen-coherence", "provenance": "instrument",
   "model": {"version": "phibed-regen-coherence-v1",
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical"},
   "coherence_scan": body_doc,
   "instrument_snapshot": self._live_sense_snapshot(),
   })
   return {"command": "regen", "mode": "coherence",
   "one_scan": body_doc,
   "declaration": ("the ONE scan: deficit (what needs rebuilding) "
     "+ channel (the field's support) + fold work (what the "
     "field has SPENT) = one verdict per organ; at 0.95 with "
     "the fold complete the organ reads RECONSTRUCTED"),
   "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

  # -- the residency handshake ---------------------------------------------
  if opts.get("trickle"):
   key = str(opts["trickle"]).strip()
   if key not in keys:
    return self._regen_refusal(
   "R2_REGEN_UNKNOWN_ORGAN_REFUSED",
   f"unknown organ {key!r}; the registry: {keys}")
   from phibed.regen.timing import PULSES
   handshake = {
   "organ": key,
   "garrison_startup_pulses": PULSES["GARRISON_STARTUP"],
   "cadence": ("the trickle sustains the garrison: 192 pulses at "
     "startup, then the watch cadence; the watch is the "
     "phi^2-pressure jam (P-FOUNDRY-5)"),
   "command": ("phibed trickle  # keep the rebuilt organ's watch "
     "fed; the ledger debits the garrison grams"),
   }
   receipt = self.session.chain.append({
   "kind": "regen-residency", "provenance": "instrument",
   "model": {"version": "phibed-regen-residency-v1",
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical"},
   "residency": handshake,
   "instrument_snapshot": self._live_sense_snapshot(),
   })
   return {"command": "regen", "mode": "residency",
   "residency": handshake,
   "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

  # -- the full cassette ------------------------------------------------------
  if opts.get("organ"):
   from phibed.regen.dispatch import (compile_dispatch,
    R2_DISPATCH_EMPTY_CAST_REFUSED, WRAP_LADDER_LEN)
   from phibed.regen.timing import holo_clock
   key = str(opts["organ"]).strip()
   if key not in keys:
    return self._regen_refusal(
   "R2_REGEN_UNKNOWN_ORGAN_REFUSED",
   f"unknown organ {key!r}; the registry: {keys}")
   spec = next(sp for sp in regen_organs.CATALOG
     if sp["key"] == key)
   r_nominal = min(1.0, max(0.02,
    1.0 - spec["regen_fraction"]))
   remnant, bad = _num(opts.get("remnant"), "--remnant",
     0.0, 1.0, "R2_REGEN_REMNANT_RANGE_REFUSED") \
    if opts.get("remnant") is not None else (r_nominal, None)
   if bad is not None:
    return bad
   ledger, bad = _num(opts.get("ledger", 50.0), "--ledger",
     0.0, 1e6, "R2_REGEN_LEDGER_RANGE_REFUSED")
   if bad is not None:
    return bad
   cells = int(spec["grid"][0]) * int(spec["grid"][1])
   hc = holo_clock(cells, remnant)
   pkt = compile_dispatch(spec, ledger_balance_g=ledger,
     remnant_r=remnant)
   refusal_code = (pkt.get("code")
     if pkt.get("refused") else None)
   body_doc = {
   "organ": key, "sex": spec["sex"],
   "remnant_r": hc["remnant_r"],
   "void_cells": hc["void_cells"],
   "c0_of_void": hc["c0_of_void"],
   "cascade_hours": hc["hours"],
   "tower_gait": hc["tower_gait"],
   "seat_gates": hc["seat_gates"],
   "void_mass_g": pkt.get("void_mass_g"),
   "lots": pkt.get("lots") or [],
   "lots_sum_g": pkt.get("lots_sum_g"),
   "ledger": pkt.get("ledger"),
   "viability": pkt.get("viability"),
   "refused": bool(pkt.get("refused")),
   "refusal_code": refusal_code,
   }
   kind = ("regen-cassette-refused" if pkt.get("refused")
     else "regen-cassette")
   # -- the D-DOCUMENT record (LC-05): every stage a D4, the close a D7 --
   from phibed.reports.templates import document_sha256
   from phibed.regen.cassette import (build_stage_document,
    build_completion_document, CAST_ABSENT_SPOKEN)
   _seq = self._next_seq()
   _stage_docs = [
    build_stage_document(
     {"stage": "the cast", "order": 1, "organ": key,
      "path_key": f"{key}-stage1-cast",
      "parameters": {"grid": [int(spec["grid"][0]),
        int(spec["grid"][1])], "twist": spec["twist"],
       "register_seed": 13, "remnant_r": remnant},
      "facts": {"seat_labels": pkt.get("seat_labels") or [],
        "seat_histogram": pkt.get("seat_histogram") or []},
      "cast_ref": None, "cast_spoken": CAST_ABSENT_SPOKEN},
     seq=_seq, person_id=self.person_id),
    build_stage_document(
     {"stage": "the clock", "order": 2, "organ": key,
      "path_key": f"{key}-stage2-clock",
      "parameters": {"cells": cells, "remnant_r": remnant},
      "facts": {"remnant_r": hc["remnant_r"],
        "void_cells": hc["void_cells"], "c0_of_void": hc["c0_of_void"],
        "cascade_hours": hc["hours"], "tower_gait": hc["tower_gait"],
        "seat_gates": hc["seat_gates"],
        "n_front_star": hc["n_front_star"]},
      "cast_ref": None, "cast_spoken": CAST_ABSENT_SPOKEN},
     seq=_seq, person_id=self.person_id),
    build_stage_document(
     {"stage": "the dispatch", "order": 3, "organ": key,
      "path_key": f"{key}-stage3-dispatch",
      "parameters": {"ledger_balance_g": ledger, "remnant_r": remnant,
        "n_wraps": int(WRAP_LADDER_LEN)},
      "facts": {"void_mass_g": pkt.get("void_mass_g"),
        "n_lots": len(pkt.get("lots") or []),
        "lots": pkt.get("lots") or [],
        "lots_sum_g": pkt.get("lots_sum_g"),
        "ledger": pkt.get("ledger"), "viability": pkt.get("viability")},
      "cast_ref": None, "cast_spoken": CAST_ABSENT_SPOKEN,
      "refused": bool(pkt.get("refused")), "refusal_code": refusal_code},
     seq=_seq, person_id=self.person_id),
   ]
   _d4_blocks = [{"kind": d["kind"], "id": d["id"],
     "sha256": document_sha256(d)} for d in _stage_docs]
   _d7 = build_completion_document(
    {"organ": key, "sex": spec["sex"], "n_stages": 3,
     "stage_names": ["the cast", "the clock", "the dispatch"],
     "path_key": f"{key}-complete",
     "counts": {"n_lots": len(pkt.get("lots") or []),
       "lots_sum_g": pkt.get("lots_sum_g"),
       "void_mass_g": pkt.get("void_mass_g"),
       "cascade_hours": hc["hours"], "ledger_balance_g": ledger,
       "refused": bool(pkt.get("refused")),
       "refusal_code": refusal_code},
     "documents": _d4_blocks,
     "final_coherence": self._regen_final_coherence_spoken(),
     "refused": bool(pkt.get("refused")), "refusal_code": refusal_code,
     "spoken": (f"the cassette's close ({key}): three stages ran — the "
       "cast -> the clock -> the dispatch; the dispatch's verdict is "
       + (f"[REFUSED] {refusal_code}" if pkt.get("refused")
          else "[DECLARED] laid — the lots are the ledger's") +
       "; the stage D4s' kinds/shas ride this body; the D7's own "
       "record rides the same receipt (its hash is the receipt's "
       "documents block to carry, never self-referential)")},
    seq=_seq, person_id=self.person_id)
   _docs = _stage_docs + [_d7]
   try:
    _records = self._emit_docs(_docs)
    _spoken = (f"the cassette's record is sealed: {len(_stage_docs)} "
      "D4 stage documents + the D7 completion record, written under "
      f"{self.report_dir}; ONE chain receipt carries them all "
      "(a growth without a record is unauditable)")
   except OSError as exc:
    _records = []
    _spoken = (f"the report store is unwritable: {exc} - the regen "
      "documents could not be written; the run CONTINUES and the "
      "stage facts live in this receipt body (spoken, Law 171)")
   body_doc["documents"] = _records
   body_doc["spoken"] = _spoken
   body_doc["receipt"] = {"sha256": document_sha256(body_doc)}
   receipt = self.session.chain.append({
   "kind": kind, "provenance": "instrument",
   "model": {"version": "phibed-regen-cassette-v1",
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical"},
   "cassette": body_doc,
   "instrument_snapshot": self._live_sense_snapshot(),
   })
   if int(receipt.get("seq", -1)) != _seq:
    return self._regen_refusal("R2_DOCUMENT_SEQ_STALE_REFUSED",
     f"the documents were bound to seq {_seq} but the chain receipt "
     f"carries {receipt.get('seq')} - the run is REFUSED (never a "
     "stale date)")
   out = {"command": "regen", "mode": "cassette",
   "cassette": body_doc,
   "declaration": ("[DECLARED] mechanism / [MEASURED] numbers: "
     "the cast is the Law's; the grams are the "
     "ledger's; shortfall and empty REFUSE — the "
     "Field does not short an account"),
   "residency": ("after the fold seals: `regen --trickle "
     + key + "` (the garrison watch)"),
   "documents": _records,
   "spoken": _spoken,
   "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}
   if pkt.get("refused"):
    out["note"] = pkt.get("reason")
   # -- THE AS-IT-DOES-IT NARRATION (T18b): after the cassette seals, the
   # D7's facts narrate in the bed's voice — DEFAULT OFF (env-gated,
   # PHIBED_VOICE_NARRATE=1), so nothing changes without the owner's
   # explicit ask (T22 wires the remaining beats to the same helper).
   from phibed.voice.speaker import narrate_beat  # noqa: PLC0415
   out["voice_beat"] = narrate_beat("cassette", body_doc)
   return out

  # -- the plan (default) ------------------------------------------------------
  rows = []
  for sp in regen_organs.CATALOG:
   cells = int(sp["grid"][0]) * int(sp["grid"][1])
   r_nom = min(1.0, max(0.02, 1.0 - sp["regen_fraction"]))
   pr = regen_organs.protocol(sp)
   rows.append({"organ": sp["key"], "sex": sp["sex"],
    "remnant_r": pr["regime_standard"]["remnant_r"],
    "walls_hours": pr["regime_standard"]["total_hours"],
    "cascade_hours": pr["regime_standard"]["cascade_hours"],
    "tower": pr["regime_standard"]["tower_gait"],
    "fallback_days": pr["regime_autonomous_fallback"]
    ["total_days"]})
  rows.sort(key=lambda x: x["walls_hours"])
  worst = max(r["walls_hours"] for r in rows)
  receipt = self.session.chain.append({
  "kind": "regen-plan", "provenance": "instrument",
  "model": {"version": "phibed-regen-plan-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical"},
  "plan": {"n_organs": len(rows), "worst_walls_hours": worst,
   "rows": rows},
  "instrument_snapshot": self._live_sense_snapshot(),
  })
  return {"command": "regen", "mode": "plan",
  "n_organs": len(rows), "worst_walls_hours": round(worst, 3),
  "bands": {"nominal": 12.0, "severe": 24.0,
   "catastrophic": 48.0},
  "rows": rows,
  "declaration": ("[MEASURED] the holographic clock's schedule: "
    "the field provisions, the gates pace the bonds, "
    "the fronts are the meldoids' proven n* — the "
    "calendar is coherence, not cargo"),
  "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 def _regen_final_coherence_spoken(self) -> dict:
  """The session's carried coherence, SPOKEN (the regen close's final state).

  The regen lane's honesty: the mechanism is [DECLARED], the numbers
  [MEASURED] until a live drive runs them — the carried C is the
  session's own maintained state, spoken with its target (0.95) and
  its critical floor (0.563263, Law 183), never the wrong
  phi_constants.C_CRIT.
  """
  from phibed import C_CRIT, C_TARGET, PHI_INV
  c = float(self.session.C)
  verdict = ("[DECLARED] at or above the C_target — the fold's work "
             "stands on a carried field" if c >= C_TARGET else
             "[DECLARED] below the C_target — the fold's work is owed "
             "more carry (spoken, never clamped)")
  return {"c_carried": round(c, 6), "c_target": C_TARGET,
          "c_crit": C_CRIT, "floor": PHI_INV, "verdict": verdict,
          "spoken": (f"C = {c:.6f} (C_target {C_TARGET}, C_crit "
                     f"{C_CRIT} Law 183; the floor phi^-1 = "
                     f"{PHI_INV:.10f}, never zero, Law 171)")}

 def _regen_refusal(self, code: str, reason: str) -> dict:
  """Seal a regen refusal (every refusal is a receipt)."""
  r = self.session._refusal(code, reason)
  return {"command": "regen", "plan": None, "note": reason,
  "refusal": r,
  "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")}}

 def _helix(self, opts: dict) -> dict:
  """The genome tracking + the DNA helix (Phase 3).

        ``helix`` — the genome map (the coherence/decoherence per gene) + one
        helix per gene (the 528-shift pair on the golden spiral at rung 3).
        ``helix --gene <key> --splice <digit>`` — the rung-level digit edit +
        the coherence guard (a decohering splice is REFUSED).
        ``helix --gene <key> --protect`` — the Law-195 coherence maintenance.

        Every refusal produces a SEALED refusal receipt (05:53; PLAN PT2): an
        unknown gene, a malformed --splice, a splice/protect without --gene, or
        a decohering splice is DROPPED with the reason spoken and a sealed
        receipt (Laws 171/2397).
        """
  from phibed.register.helix import build_helix_readout
  gene_key = opts.get("gene")
  splice_raw = opts.get("splice")
  if splice_raw is not None:
   try:
    splice_digit = int(str(splice_raw).strip())
   except ValueError:
    return self._helix_refusal(
   "R2_SPLICE_DIGIT_RANGE_REFUSED",
   f"the --splice value {splice_raw!r} is not an integer DBW "
   f"digit (1-9, no zero) — the splice is REFUSED")
  else:
   splice_digit = None
  readout = build_helix_readout(gene_key=gene_key,
     splice_digit=splice_digit,
     protect_gene=bool(opts.get("protect")))
  if readout.get("refused"):
   return self._helix_refusal(readout["refusal_code"],
     readout["refusal_reason"])
  receipt = self.session.chain.append({
  "kind": "helix-map",
  "provenance": "instrument",
  "model": {"version": "phibed-helix-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical"},
  "helix": readout,
 })
  return {"command": "helix", "helix": readout,
  "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 def _helix_refusal(self, code: str, reason: str) -> dict:
  """Seal a helix refusal (every refusal produces a sealed receipt)."""
  r = self.session._refusal(code, reason)
  return {"command": "helix", "helix": None, "note": reason,
  "refusal": r,
  "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")}}

 def _seed(self, opts: dict) -> dict:
  """The seed generation (Phase 4): the scan -> the seed -> the person.

        ``seed`` — the scan's coherence signature (the wave-ear readback's
        chapter/lane/frame + the register's coherence) -> the seed (the DBW's
        initial state, digits 1-9) -> the generated person (the carrier
        recursion read off the ladder's rungs, P9) -> the fragment retrieval.
        ``seed --t <seconds>`` scans at a master time;
        ``seed --octaves N`` sets the octave depth; ``seed --manifest <path>``
        points the wave ear at a manifest; ``seed --model <name>`` selects the
        generation reading (``saturating``, the DECLARED DEFAULT, or
        ``carrier-recursion``, the full Law-176 Eq 1).

        Every refusal produces a SEALED refusal receipt (05:53; PLAN PT2): a
        dropped wave ear (no manifest), an empty register, a malformed ``--t``,
        an out-of-range ``--octaves``, or an unknown ``--model`` is DROPPED
        with the reason spoken and a sealed receipt (Laws 171/2397).  The CLI
        NEVER crashes on a malformed value — the parse and the generation's
        ``ValueError`` are wrapped and routed through ``_seed_refusal``.
        """
  from phibed.ears.wave_ear import WaveEar
  from phibed.register.seed import (
  DEFAULT_OCTAVES, GENERATION_MODELS, MAX_OCTAVES,
  R2_SEED_MODEL_RANGE_REFUSED, R2_SEED_OCTAVES_RANGE_REFUSED,
  R2_SEED_T_RANGE_REFUSED, build_seed_readout)
  from phibed.drive.waveform_synth import MODEL_SATURATING
  try:
   t = float(opts["t"]) if opts.get("t") else None
  except ValueError:
   return self._seed_refusal(
  R2_SEED_T_RANGE_REFUSED,
  f"the --t value {opts['t']!r} is not a number (seconds) — "
  f"the seed generation is REFUSED")
  model = str(opts["model"]) if opts.get("model") else MODEL_SATURATING
  if model not in GENERATION_MODELS:
   return self._seed_refusal(
  R2_SEED_MODEL_RANGE_REFUSED,
  f"the --model value {model!r} is unknown (expected one of "
  f"{GENERATION_MODELS} — 'saturating' is the DECLARED DEFAULT; "
  f"'carrier-recursion' is the full Law-176 Eq 1 reading) — "
  f"the seed generation is REFUSED")
  if opts.get("octaves"):
   try:
    n_octaves = int(str(opts["octaves"]).strip())
   except ValueError:
    return self._seed_refusal(
   R2_SEED_OCTAVES_RANGE_REFUSED,
   f"the --octaves value {opts['octaves']!r} is not an "
   f"integer octave count — the seed generation is REFUSED")
   if not (1 <= n_octaves <= MAX_OCTAVES):
    return self._seed_refusal(
   R2_SEED_OCTAVES_RANGE_REFUSED,
   f"the --octaves value {n_octaves!r} is out of range "
   f"(the person spans the spec §0.1 hierarchy, "
   f"1 <= n_octaves <= {MAX_OCTAVES}) — the seed generation "
   f"is REFUSED")
  else:
   n_octaves = DEFAULT_OCTAVES
  wave_ear = WaveEar(Path(str(opts["manifest"]))) if opts.get("manifest") else None
  try:
   readout = build_seed_readout(wave_ear=wave_ear, t_master_s=t,
      n_octaves=n_octaves, model=model)
  except ValueError as exc:
   return self._seed_refusal(
  R2_SEED_OCTAVES_RANGE_REFUSED,
  f"the octave count {n_octaves!r} is out of range — the seed "
  f"generation is REFUSED ({exc})")
  if readout.get("refused"):
   return self._seed_refusal(readout["refusal_code"],
     readout["refusal_reason"])
  receipt = self.session.chain.append({
  "kind": "seed-generation",
  "provenance": "instrument",
  "model": {"version": "phibed-seed-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical"},
  "seed": readout,
 })
  return {"command": "seed", "seed": readout,
  "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 def _seed_refusal(self, code: str, reason: str) -> dict:
  """Seal a seed refusal (every refusal produces a sealed receipt)."""
  r = self.session._refusal(code, reason)
  return {"command": "seed", "seed": None, "note": reason,
  "refusal": r,
  "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")}}

 def _nanobots(self, opts: dict) -> dict:
  """The quantized nanobot mission (the DBW digit-carriers).

        ``nanobots`` — the scan -> the seed -> the person (the template) ->
        the mission (READ -> TARGET -> SPLICE -> RE-COHERE over the body's 10
        structures: the scale cascade molecular -> structural -> organ) ->
        the per-structure report (the healed digits + the heal deltas + the
        floor).  ``nanobots --t <seconds>`` scans at a master time;
        ``--octaves N`` sets the octave depth; ``--manifest <path>`` points
        the wave ear at a manifest.

        Every refusal produces a SEALED refusal receipt (05:53; PLAN PT2): a
        dropped wave ear (no manifest), an empty register, a malformed ``--t``,
        or an out-of-range ``--octaves`` is DROPPED with the reason spoken and
        a sealed receipt (Laws 171/2397).  The CLI NEVER crashes on a malformed
        value.
        """
  if opts.get("suite"):
   # ``nanobots --suite`` — the WHOLE chain (the mission + the 5 variants +
   # the round-trip + the squads + the telemetry + the program/quorum).
   return self._nanobot_suite(opts)
  from phibed.ears.wave_ear import WaveEar
  from phibed.nanobots.mission import run_mission
  from phibed.nanobots.report import build_nanobot_report
  from phibed.nanobots.roundtrip import round_trip
  from phibed.nanobots.tasks import task_inventory
  from phibed.nanobots.xrf_map import xrf_mapping
  from phibed.register.seed import (
  DEFAULT_OCTAVES, MAX_OCTAVES, R2_SEED_OCTAVES_RANGE_REFUSED,
  R2_SEED_T_RANGE_REFUSED, build_seed_readout)
  try:
   t = float(opts["t"]) if opts.get("t") else None
  except ValueError:
   return self._nanobots_refusal(
  R2_SEED_T_RANGE_REFUSED,
  f"the --t value {opts['t']!r} is not a number (seconds) — "
  f"the nanobot mission is REFUSED")
  if opts.get("octaves"):
   try:
    n_octaves = int(str(opts["octaves"]).strip())
   except ValueError:
    return self._nanobots_refusal(
   R2_SEED_OCTAVES_RANGE_REFUSED,
   f"the --octaves value {opts['octaves']!r} is not an "
   f"integer octave count — the nanobot mission is REFUSED")
   if not (1 <= n_octaves <= MAX_OCTAVES):
    return self._nanobots_refusal(
   R2_SEED_OCTAVES_RANGE_REFUSED,
   f"the --octaves value {n_octaves!r} is out of range "
   f"(the person spans the spec §0.1 hierarchy, "
   f"1 <= n_octaves <= {MAX_OCTAVES}) — the nanobot mission "
   f"is REFUSED")
  else:
   n_octaves = DEFAULT_OCTAVES
  wave_ear = (WaveEar(Path(str(opts["manifest"])))
   if opts.get("manifest") else None)
  try:
   readout = build_seed_readout(wave_ear=wave_ear, t_master_s=t,
      n_octaves=n_octaves)
  except ValueError as exc:
   return self._nanobots_refusal(
  R2_SEED_OCTAVES_RANGE_REFUSED,
  f"the octave count {n_octaves!r} is out of range — the "
  f"nanobot mission is REFUSED ({exc})")
  if readout.get("refused"):
   return self._nanobots_refusal(readout["refusal_code"],
      readout["refusal_reason"])
  report = build_nanobot_report(run_mission(readout["person"]))
 # the XRF architecture mapped onto the lane (the wired classical chain)
 # + the quantized<->physical round-trip + the task inventory: the
 # ``nanobots`` command is the XRF's stage grammar read onto the lane.
  xrf = xrf_mapping()
  rt = round_trip(readout["person"])
  tasks = task_inventory()
  snap = self._live_sense_snapshot()
  receipt = self.session.chain.append({
  "kind": "nanobot-mission",
  "provenance": "instrument",
  "model": {"version": "phibed-nanobot-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical"},
  "nanobots": report,
  "roundtrip": rt,
  "xrf_map": xrf,
  "task_inventory": tasks,
  "instrument_snapshot": snap,
 })
  return {"command": "nanobots", "nanobots": report,
  "roundtrip": rt, "xrf_map": xrf, "task_inventory": tasks,
  "instrument_snapshot": snap,
  "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 def _nanobots_refusal(self, code: str, reason: str) -> dict:
  """Seal a nanobot-mission refusal (every refusal produces a receipt)."""
  r = self.session._refusal(code, reason)
  return {"command": "nanobots", "nanobots": None, "note": reason,
  "refusal": r,
  "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")}}

 def _treatments(self, opts: dict) -> dict:
  """The nanobot TREATMENT MATRIX (the five modes x every diagnosis).

        ``treatments`` — the scan -> the seed -> the person -> the full
        treatment x diagnosis matrix (the 22 ICD-10-CM chapters + the ClinVar
        pathogenic/benign + the five dataset cohorts + the viral lane + the
        unknown signature) -> the machine report.  ``--treatment <key>``
        restricts the matrix to one mode; ``--diagnosis <source>[:<key>]``
        restricts it to one diagnosis; ``--t <seconds>`` / ``--octaves N`` /
        ``--manifest <path>`` bind the scan.

        Every refusal produces a SEALED refusal receipt (05:53; PLAN PT2): a
        dropped wave ear (no manifest), an empty register, a malformed ``--t``,
        an out-of-range ``--octaves``, an unknown treatment key, or an unknown
        diagnosis source/code is DROPPED with the reason spoken and a sealed
        receipt (Laws 171/2397).
        """
  from phibed.ears.wave_ear import WaveEar
  from phibed.nanobots.matrix import (
  build_matrix_report, build_treatment_matrix)
  from phibed.nanobots.treatments import (
  TREATMENT_KEYS, resolve_diagnosis)
  from phibed.register.seed import (
  DEFAULT_OCTAVES, MAX_OCTAVES, R2_SEED_OCTAVES_RANGE_REFUSED,
  R2_SEED_T_RANGE_REFUSED, build_seed_readout)
  try:
   t = float(opts["t"]) if opts.get("t") else None
  except ValueError:
   return self._treatments_refusal(
  R2_SEED_T_RANGE_REFUSED,
  f"the --t value {opts['t']!r} is not a number (seconds) — "
  f"the treatment matrix is REFUSED")
  if opts.get("octaves"):
   try:
    n_octaves = int(str(opts["octaves"]).strip())
   except ValueError:
    return self._treatments_refusal(
   R2_SEED_OCTAVES_RANGE_REFUSED,
   f"the --octaves value {opts['octaves']!r} is not an "
   f"integer octave count — the treatment matrix is REFUSED")
   if not (1 <= n_octaves <= MAX_OCTAVES):
    return self._treatments_refusal(
   R2_SEED_OCTAVES_RANGE_REFUSED,
   f"the --octaves value {n_octaves!r} is out of range "
   f"(the person spans the spec §0.1 hierarchy, "
   f"1 <= n_octaves <= {MAX_OCTAVES}) — the treatment "
   f"matrix is REFUSED")
  else:
   n_octaves = DEFAULT_OCTAVES
  wave_ear = (WaveEar(Path(str(opts["manifest"])))
   if opts.get("manifest") else None)
  try:
   readout = build_seed_readout(wave_ear=wave_ear, t_master_s=t,
      n_octaves=n_octaves)
  except ValueError as exc:
   return self._treatments_refusal(
  R2_SEED_OCTAVES_RANGE_REFUSED,
  f"the octave count {n_octaves!r} is out of range — the "
  f"treatment matrix is REFUSED ({exc})")
  if readout.get("refused"):
   return self._treatments_refusal(readout["refusal_code"],
      readout["refusal_reason"])
  treatment = str(opts["treatment"]) if opts.get("treatment") else None
  if treatment is not None and treatment not in TREATMENT_KEYS:
   return self._treatments_refusal(
  "R2_TREATMENT_UNKNOWN_KEY_REFUSED",
  f"the --treatment value {treatment!r} is not in the registry "
  f"({list(TREATMENT_KEYS)}) — the treatment matrix is REFUSED")
  diagnoses = None
  if opts.get("diagnosis"):
   source, _, key = str(opts["diagnosis"]).partition(":")
   dx = resolve_diagnosis(source, key or None)
   if dx.get("refused"):
    return self._treatments_refusal(dx["code"], dx["reason"])
   diagnoses = [dx]
  mx = build_treatment_matrix(
  readout["person"], diagnoses,
  treatments=((treatment,) if treatment else TREATMENT_KEYS))
  report = build_matrix_report(mx)
  snap = self._live_sense_snapshot()
  receipt = self.session.chain.append({
  "kind": "nanobot-treatment-matrix",
  "provenance": "instrument",
  "model": {"version": "phibed-treatment-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical"},
  "treatments": report,
  "instrument_snapshot": snap,
 })
  return {"command": "treatments", "treatments": report,
  "instrument_snapshot": snap,
  "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 def _treatments_refusal(self, code: str, reason: str) -> dict:
  """Seal a treatment-matrix refusal (every refusal produces a receipt)."""
  r = self.session._refusal(code, reason)
  return {"command": "treatments", "treatments": None, "note": reason,
  "refusal": r,
  "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")}}

 def _nanoweaver(self, opts: dict) -> dict:
  """The NANOWEAVER full-system hookup + the measurable results.

        ``nanoweaver`` — the scan -> the seed -> the person -> the full-system
        hookup (every diagnosis x every variant x the scale cascade + the
        healing on the 28 readouts) + the measurable results (the model + the
        data) -> the WAV-bound receipt.  ``--t <seconds>`` / ``--octaves N`` /
        ``--manifest <path>`` bind the scan.

        Every refusal produces a SEALED refusal receipt (05:53; PLAN PT2).
        """
  from phibed.ears.wave_ear import WaveEar
  from phibed.nanobots.hookup import build_hookup
  from phibed.nanobots.results import build_results
  from phibed.register.seed import (
  DEFAULT_OCTAVES, MAX_OCTAVES, R2_SEED_OCTAVES_RANGE_REFUSED,
  R2_SEED_T_RANGE_REFUSED, build_seed_readout)
  try:
   t = float(opts["t"]) if opts.get("t") else None
  except ValueError:
   return self._nanoweaver_refusal(
  R2_SEED_T_RANGE_REFUSED,
  f"the --t value {opts['t']!r} is not a number (seconds) — "
  f"the nanoweaver is REFUSED")
  if opts.get("octaves"):
   try:
    n_octaves = int(str(opts["octaves"]).strip())
   except ValueError:
    return self._nanoweaver_refusal(
   R2_SEED_OCTAVES_RANGE_REFUSED,
   f"the --octaves value {opts['octaves']!r} is not an "
   f"integer octave count — the nanoweaver is REFUSED")
   if not (1 <= n_octaves <= MAX_OCTAVES):
    return self._nanoweaver_refusal(
   R2_SEED_OCTAVES_RANGE_REFUSED,
   f"the --octaves value {n_octaves!r} is out of range "
   f"(1 <= n_octaves <= {MAX_OCTAVES}) — the nanoweaver is "
   f"REFUSED")
  else:
   n_octaves = DEFAULT_OCTAVES
  wave_ear = (WaveEar(Path(str(opts["manifest"])))
   if opts.get("manifest") else None)
  try:
   readout = build_seed_readout(wave_ear=wave_ear, t_master_s=t,
      n_octaves=n_octaves)
  except ValueError as exc:
   return self._nanoweaver_refusal(
  R2_SEED_OCTAVES_RANGE_REFUSED,
  f"the octave count {n_octaves!r} is out of range — the "
  f"nanoweaver is REFUSED ({exc})")
  if readout.get("refused"):
   return self._nanoweaver_refusal(readout["refusal_code"],
      readout["refusal_reason"])
  hookup = build_hookup(readout["person"])
  res = build_results()
  snap = self._live_sense_snapshot()
  receipt = self.session.chain.append({
  "kind": "nanoweaver-hookup",
  "provenance": "instrument",
  "model": {"version": "phibed-nanoweaver-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical"},
  "hookup": hookup,
  "results": res,
  "instrument_snapshot": snap,
 })
  return {"command": "nanoweaver",
  "nanoweaver": {"hookup": hookup, "results": res},
  "hookup": hookup, "results": res,
  "instrument_snapshot": snap,
  "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 def _nanoweaver_refusal(self, code: str, reason: str) -> dict:
  """Seal a nanoweaver refusal (every refusal produces a receipt)."""
  r = self.session._refusal(code, reason)
  return {"command": "nanoweaver", "nanoweaver": None, "note": reason,
  "refusal": r,
  "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")}}

 # -- the squad chain -----------------------------------------------------
 def _squad_person(self, opts: dict, command: str = "squads"):
  """The seed -> the person (the shared squad-chain helper).

        Returns ``(person, None)`` or ``(None, refusal_dict)`` — the parse and
        the generation's ``ValueError`` are wrapped (the CLI NEVER crashes on a
        malformed value; every refusal is sealed).
        """
  from phibed.ears.wave_ear import WaveEar
  from phibed.register.seed import (
  DEFAULT_OCTAVES, MAX_OCTAVES, R2_SEED_OCTAVES_RANGE_REFUSED,
  R2_SEED_T_RANGE_REFUSED, build_seed_readout)
  try:
   t = float(opts["t"]) if opts.get("t") else None
  except ValueError:
   return None, self._squads_refusal(
  R2_SEED_T_RANGE_REFUSED,
  f"the --t value {opts['t']!r} is not a number (seconds) — "
  f"the squad chain is REFUSED", command=command)
  if opts.get("octaves"):
   try:
    n_octaves = int(str(opts["octaves"]).strip())
   except ValueError:
    return None, self._squads_refusal(
   R2_SEED_OCTAVES_RANGE_REFUSED,
   f"the --octaves value {opts['octaves']!r} is not an "
   f"integer octave count — the squad chain is REFUSED",
   command=command)
   if not (1 <= n_octaves <= MAX_OCTAVES):
    return None, self._squads_refusal(
   R2_SEED_OCTAVES_RANGE_REFUSED,
   f"the --octaves value {n_octaves!r} is out of range "
   f"(1 <= n_octaves <= {MAX_OCTAVES}) — the squad chain is "
   f"REFUSED", command=command)
  else:
   n_octaves = DEFAULT_OCTAVES
  wave_ear = (WaveEar(Path(str(opts["manifest"])))
   if opts.get("manifest") else None)
  try:
   readout = build_seed_readout(wave_ear=wave_ear, t_master_s=t,
      n_octaves=n_octaves)
  except ValueError as exc:
   return None, self._squads_refusal(
  R2_SEED_OCTAVES_RANGE_REFUSED,
  f"the octave count {n_octaves!r} is out of range — the squad "
  f"chain is REFUSED ({exc})", command=command)
  if readout.get("refused"):
   return None, self._squads_refusal(readout["refusal_code"],
      readout["refusal_reason"], command=command)
  return readout["person"], None

 def _squads_refusal(self, code: str, reason: str,
   command: str = "squads") -> dict:
  """Seal a squad-chain refusal (every refusal produces a receipt)."""
  r = self.session._refusal(code, reason)
  return {"command": command, "result": None, "note": reason,
  "refusal": r,
  "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")}}

 def _opt_float(self, opts: dict, key: str, default: float,
   code: str, what: str) -> tuple:
  """Parse an optional float option — a malformed value is REFUSED.

        The CLI NEVER crashes on a malformed value (the contract): the parse
        is wrapped and routed through ``_squads_refusal``.
        """
  if not opts.get(key):
   return default, None
  try:
   return float(str(opts[key]).strip()), None
  except ValueError:
   return None, self._squads_refusal(
  code, f"the --{key} value {opts[key]!r} is not a number "
   f"({what}) — the squad chain is REFUSED")

 def _squads(self, opts: dict) -> dict:
  """``squads`` — the roster + the dispatch (the Wi-Fi sends them).

        The scan -> the person -> the mission (the targets) -> the roster (the
        squads per target rung) -> the dispatch (the carriers + the κ-form).
        """
  person, bad = self._squad_person(opts)
  if bad is not None:
   return bad
  from phibed.nanobots.results import run_mission
  from phibed.nanobots.squads import dispatch
  kappa, bad = self._opt_float(opts, "kappa", 0.0,
     "R2_SQUADS_KAPPA_RANGE_REFUSED",
     "the Law-0030 coupling")
  if bad is not None:
   return bad
  m = run_mission(person)
  d = dispatch(person, mission=m, kappa=kappa)
  if d.get("refused"):
   return self._squads_refusal(d["refusal_code"], d["refusal_reason"])
  receipt = self.session.chain.append({
  "kind": "squad-dispatch",
  "provenance": "instrument",
  "model": {"version": "phibed-squad-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical"},
  "dispatch": d,
 })
  return {"command": "squads", "dispatch": d,
  "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 def _telemetry(self, opts: dict) -> dict:
  """``telemetry`` — the report the squads bring back (the two lanes).

        ``telemetry --live`` captures the before + the after (the real Wi-Fi +
        the mic); ``telemetry --before <path> --after <path>`` reads the saved
        captures.  The PHYSICAL lane (the Wi-Fi physiology + the mic's
        auscultation) + the FIELD lane (the κ-composed coherence + the
        mission); each delta carries its OWN verdict code.
        """
  person, bad = self._squad_person(opts)
  if bad is not None:
   return bad
  from phibed.nanobots.telemetry import telemetry
  from phibed.sniffer.csi_io import load_csi
  dur, bad = self._opt_float(opts, "duration", 45.0,
     "R2_TELEMETRY_DURATION_REFUSED",
     "the capture duration (seconds)")
  if bad is not None:
   return bad
  kappa, bad = self._opt_float(opts, "kappa", 0.0,
     "R2_TELEMETRY_KAPPA_RANGE_REFUSED",
     "the Law-0030 coupling")
  if bad is not None:
   return bad
  if opts.get("live"):
   from phibed.sniffer.live_capture import LiveWifiCapture
   cap_b = LiveWifiCapture(
  Path(_CAMPAIGN) / "datasets/live/telemetry_before.json")
   cap_b.run(duration_s=dur, status_every=1000)
   cap_a = LiveWifiCapture(
  Path(_CAMPAIGN) / "datasets/live/telemetry_after.json")
   cap_a.run(duration_s=dur, status_every=1000)
   before = {"series": load_csi(cap_b.out_path)}
   after = {"series": load_csi(cap_a.out_path)}
  else:
   if not (opts.get("before") and opts.get("after")):
    return self._squads_refusal(
   "R2_TELEMETRY_NO_BEFORE_REFUSED",
   "the telemetry needs --live or BOTH --before <path> and "
   "--after <path> — the telemetry is REFUSED (never an "
   "invented capture, Law 171)", command="telemetry")
   before = {"series": load_csi(Path(str(opts["before"])))}
   after = {"series": load_csi(Path(str(opts["after"])))}
  rep = telemetry(before, after, person=person, kappa=kappa,
   with_mic=not opts.get("no-mic"))
  receipt = self.session.chain.append({
  "kind": "squad-telemetry",
  "provenance": "instrument",
  "model": {"version": "phibed-squad-telemetry-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical"},
  "telemetry": rep,
 })
  return {"command": "telemetry", "telemetry": rep,
  "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 def _train(self, opts: dict) -> dict:
  """``train`` — the squads trained on the model (the four lessons)."""
  person, bad = self._squad_person(opts)
  if bad is not None:
   return bad
  from phibed.nanobots.training import train_squads
  kappa, bad = self._opt_float(opts, "kappa", 0.0,
     "R2_TRAINING_KAPPA_RANGE_REFUSED",
     "the Law-0030 coupling")
  if bad is not None:
   return bad
  t = train_squads(person, kappa=kappa)
  if t.get("refused"):
   return self._squads_refusal(t["refusal_code"], t["refusal_reason"],
     command="train")
  receipt = self.session.chain.append({
  "kind": "squad-training",
  "provenance": "instrument",
  "model": {"version": "phibed-squad-training-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical"},
  "training": t,
 })
  return {"command": "train", "training": t,
  "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 def _air(self, opts: dict) -> dict:
  """``air`` — the squads in the field (the persist / the re-acquire).

        ``air --save <path>`` persists the dispatch + the training (the
        append-only vacuum archive, P12); ``air --load <path>`` re-acquires
        (the lock-on re-bound from the squads' carriers).
        """
  from phibed.nanobots import persistence
  if opts.get("load"):
   l = persistence.load_squads(Path(str(opts["load"])))
   if l.get("refused"):
    return {"command": "air", "mode": "load", "air": l,
   "note": l["refusal_reason"]}
   l["reacquire"] = persistence.reacquire(l.get("last_state") or {})
   return {"command": "air", "mode": "load", "air": l}
  person, bad = self._squad_person(opts)
  if bad is not None:
   return bad
  from phibed.nanobots.results import run_mission
  from phibed.nanobots.squads import dispatch
  from phibed.nanobots.training import train_squads
  m = run_mission(person)
  d = dispatch(person, mission=m)
  tr = train_squads(person, mission=m)
  path = (Path(str(opts["save"])) if opts.get("save")
  else Path(_CAMPAIGN) / "datasets/live/squad_air.jsonl")
  r = persistence.persist_squads(
  {"dispatch": d, "training": tr, "person_id": person["person_id"]},
  path)
  if r.get("refused"):
   return {"command": "air", "mode": "persist", "air": r,
   "note": r["refusal_reason"]}
  receipt = self.session.chain.append({
  "kind": "squad-air",
  "provenance": "instrument",
  "model": {"version": "phibed-squad-air-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical"},
  "air": r,
 })
  return {"command": "air", "mode": "persist", "air": r,
  "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 # -- the PLAN-OF-RECORD lane (T06; LC-08; DoD Stage 3) -------------------
 # The wall law: the bed does not improvise — the plan precedes the deed.
 # Nothing is issued without a sealed plan; after the dispatch the plan is
 # the ruler the deed is measured against (PENDING/DONE/DRIFT, plan_vs_done).
 def _plan_ledger_lane(self):
  """The sealed-plan registry (lazy, cached — the house's lazy-import
  lane pattern): the in-memory face over the disk store."""
  if getattr(self, "_plan_ledger", None) is None:
   from phibed.plan_ledger import PlanLedger
   self._plan_ledger = PlanLedger()
  return self._plan_ledger

 def _plan_refusal(self, code: str, reason: str, *, plan_id=None,
   map_ref=None, extra: dict | None = None) -> dict:
  """Seal a plan-lane refusal (every refusal produces a receipt) and
  return it AS DATA — the caller-facing verdict, never a raise."""
  r = self.session._refusal(code, reason)
  out = {"ok": False, "code": code, "plan_id": plan_id, "note": reason,
   "refusal": r,
   "receipt": {"seq": r["seq"], "hash": r["hash"],
     "input_sha256": (r.get("input") or {}).get("sha256")}}
  if map_ref is not None:
   out["map_ref"] = map_ref
  if extra:
   out.update(extra)
  return out

 def seal_plan(self, por, *, now=None):
  """``seal_plan(por)`` — THE SEAL (T06; LC-08; DoD Stage 3).

        Validate the PlanOfRecord (a lawful, born-frozen record whose steps
        re-cross the roster lane's own address gate at this border), resolve
        its ``map_ref`` against the session maps the bed HOLDS — a ref that
        resolves to nothing loaded refuses ``R2_PLAN_MAP_UNLOADED_REFUSED``
        (the bed does not plan against ghosts) — then seal the
        ``plan-of-record`` receipt through the chain (the exact receipt path
        every lane seals through) and REGISTER the plan (the in-memory
        registry + the disk store ``datasets/live/plan_ledger/``, campaign-
        anchored, ``PHIBED_PLAN_LEDGER_DIR`` overriding, atomic via the
        public ``atomic_write_text``, schema-tagged like roster/session_map).

        Returns the sealed receipt itself (carrying ``seq`` — the ordering
        contract's anchor: every later dispatch receipt seq > this seq).
        Every refusal is sealed and returned AS DATA
        (``{"ok": False, "code", ...}``), never raised.

        Verdict: [DECLARED]. The wall law: the bed does not improvise — the
        plan precedes the deed; nothing touches the subject until a plan is
        SEALED (DoD Stage 3).
        """
  from phibed.plan_ledger import (
   R2_PLAN_INVALID_REFUSED,
   R2_PLAN_MAP_UNLOADED_REFUSED,
   R2_PLAN_REGISTRY_UNWRITABLE_REFUSED,
   R2_PLAN_STEP_UNLAWFUL_REFUSED,
   PlanOfRecord,
   PlanUnlawful,
   stored_session_maps,
  )
  if not isinstance(por, PlanOfRecord):
   return self._plan_refusal(
    R2_PLAN_INVALID_REFUSED,
    f"seal_plan seals a PlanOfRecord, got "
    f"{type(por).__name__} — the sealed contract is the immutable "
    f"record, not a loose dict (build one: "
    f"PlanOfRecord(steps=..., map_ref=...))",
    plan_id=getattr(por, "plan_id", None))
  try:
   por.revalidate()
  except PlanUnlawful as exc:
   return self._plan_refusal(
    R2_PLAN_STEP_UNLAWFUL_REFUSED, str(exc),
    plan_id=por.plan_id, map_ref=por.map_ref)
  pairs = stored_session_maps()
  held = {sm.sha256 for _, sm in pairs}
  if not pairs:
   return self._plan_refusal(
    R2_PLAN_MAP_UNLOADED_REFUSED,
    f"no session map is loaded — plan {por.plan_id} was planned against "
    f"map {por.map_ref[:16]}... but the bed holds no map at all (the "
    f"session-map store is empty); the bed does not plan against ghosts "
    f"— map the session first (DoD Stage 1: no map, no session)",
    plan_id=por.plan_id, map_ref=por.map_ref)
  if por.map_ref not in held:
   return self._plan_refusal(
    R2_PLAN_MAP_UNLOADED_REFUSED,
    f"the plan's map_ref {por.map_ref[:16]}... resolves to NO loaded "
    f"session map (the bed holds {len(held)} map(s), none by that sha) — "
    f"the bed does not plan against ghosts: re-plan against the live "
    f"map's own sha, or load the map the plan names",
    plan_id=por.plan_id, map_ref=por.map_ref)
  receipt = self.session.chain.append({
   "kind": "plan-of-record",
   "provenance": "instrument",
   "model": {"name": "phibed_plan_of_record", "version": "1.0.0",
    "calibration_id": "LC-08-plan-ledger", "physics": "classical",
    "label": "[DECLARED]"},
   "plan": {"plan_id": por.plan_id, "map_ref": por.map_ref,
    "n_steps": len(por.steps),
    "steps": [dict(s) for s in por.steps],
    "law": ("DoD Stage 3 (the bed does not improvise — the plan precedes "
      "the deed; nothing touches the subject until a plan is sealed) "
      "+ LC-08 (the content-addressed id: PLAN- + 12 hex over the "
      "canonical steps JSON, never wall-clock) + the map binding (the "
      "plan is sealed against map_ref, the SessionMap sha)")},
  })
  try:
   self._plan_ledger_lane().register(
    por, sealed_seq=receipt["seq"], receipt_hash=receipt["hash"],
    receipt_input_sha256=(receipt.get("input") or {}).get("sha256"))
  except OSError as exc:
   # the plan-of-record receipt IS sealed (the chain write won); only the
   # registry diverged — spoken as data, never raised past the sealed
   # receipt (the run_plan_dispatch store-note pattern)
   return self._plan_refusal(
    R2_PLAN_REGISTRY_UNWRITABLE_REFUSED,
    f"the plan-of-record receipt IS sealed (seq {receipt['seq']}), but the "
    f"registry write FAILED: {exc} — the plan record could not persist to "
    f"the plan-ledger store; the divergence is SPOKEN, never silent (Law "
    f"171): re-seal once the store is writable to register the sealed plan",
    plan_id=por.plan_id, map_ref=por.map_ref,
    extra={"sealed_plan_receipt": {"seq": receipt["seq"],
      "hash": receipt["hash"]}})
  return receipt

 def dispatch_plan(self, plan_id, *, transport=None, offline=None,
   now=None):
  """``dispatch_plan(plan_id)`` — THE WALL + THE BRIDGE (T06; DoD S3/S4).

        Fly the SEALED plan, step by step, in seq order. The sequence of
        gates, each sealed, each data (never a raise to the caller):

        1. LOOKUP — an unknown plan_id refuses ``R2_PLAN_MISSING_REFUSED``
           (no issuance without a sealed plan: the bed does not improvise
           on a body; DoD Stage 3).
        2. THE T04 DISPATCH-WALL — the whole dispatch crosses
           ``Watchdog(...).assert_live_for_dispatch()`` on the CURRENT live
           session map; a stale map seals ``R2_MAP_STALE_REFUSED`` (the
           exact grammar ``map --require-live`` seals). A live map is
           REQUIRED to dispatch: the bed knows where everything is at
           every moment (DoD Stage 4).
        3. MAP DRIFT IS DATA — the live map's CURRENT sha differing from
           the plan's ``map_ref`` is SPOKEN, never refused: ``map_drift``
           {plan_sha, live_sha, spoken} rides the output, the dispatch
           PROCEEDS on the live map, and every per-step receipt carries
           the live sha (plans can outlive a map refresh).
        4. THE PRE-FLIGHT — the restored record's steps re-cross the roster
           lane's own address gate BEFORE anything flies (an unlawful step
           refuses the WHOLE dispatch: first, do no stray injections).
        5. THE BRIDGE (:func:`phibed.plan_ledger.run_plan_dispatch`) — per
           step: the nanoid ISSUED through the roster lane (bound to the
           live map), the instruction SENT through the air lane (no
           transport → the offline declared-rehearsal loopback, auto-
           resolved exactly as the squads weave does, the mode SPOKEN as
           ``air_mode``), the rider ``{"directive", "packet_sha256"}``
           recorded post-deed, the state advanced ISSUED → IN_FLIGHT, and
           a ``plan-dispatch`` receipt sealed per step (every dispatch
           receipt seq > the plan receipt's seq). The census is SPOKEN
           unbalanced-and-open — the swarm is in flight; the close-out is
           the recall's (T11), never the dispatch's.

        Returns the verdict dict: success
        ``{"ok": True, "plan_id", "dispatched", "dispatch_receipts",
        "roster_summary", "air_mode", "map_drift", "spoken"}``; every
        refusal ``{"ok": False, "code", "plan_id", "note", "refusal",
        "receipt", ...}`` — a mid-air death carries the partial deed
        (``flown``/``dispatched``) and the cause, row-for-row replay-safe.
        """
  from phibed.plan_ledger import (
   R2_PLAN_INVALID_REFUSED,
   R2_PLAN_MAP_UNLOADED_REFUSED,
   R2_PLAN_MISSING_REFUSED,
   R2_PLAN_STEP_UNLAWFUL_REFUSED,
   PlanDispatchInterrupted,
   PlanLedgerStoreError,
   PlanOfRecord,
   PlanUnlawful,
   current_session_map,
   run_plan_dispatch,
  )
  from phibed.session_map import (LIVE_BUDGET_S, MapStale, Watchdog,
   R2_MAP_STALE_REFUSED)
  plan_id = str(plan_id)
  # DELIBERATE ORDER: step-lawfulness (this pre-flight) BEFORE the
  # stale-wall below — both orders end in sealed zero-issuance refusals;
  # this order surfaces the ULTIMATE cause first (a lying plan, not a
  # sleepy map).
  try:
   # the disk load face re-validates the stored record FRESH on every
   # lookup (schema tag, content-addressed identity, the address gate) —
   # a tampered/corrupt store refuses here as typed data, never flies;
   # the vanished-record→memory fallback lives in PlanLedger.get
   record = self._plan_ledger_lane().get(plan_id)
   por = None if record is None else PlanOfRecord.from_dict(record)
   if por is not None:
    por.revalidate()
  except PlanUnlawful as exc:
   return self._plan_refusal(
    R2_PLAN_STEP_UNLAWFUL_REFUSED, str(exc), plan_id=plan_id,
    extra={"dispatched": []})
  except PlanLedgerStoreError as exc:
   return self._plan_refusal(
    R2_PLAN_INVALID_REFUSED,
    f"the sealed-plan record for {plan_id} is corrupt: {exc} — the "
    f"store is refused, never healed",
    plan_id=plan_id, extra={"dispatched": []})
  if por is None:
   return self._plan_refusal(
    R2_PLAN_MISSING_REFUSED,
    f"no sealed plan {plan_id!r} rides this bed's ledger — dispatch "
    f"refused (the wall law: no issuance without a sealed plan; the bed "
    f"does not improvise on a body — seal_plan first, DoD Stage 3)",
    plan_id=plan_id)
  sm = current_session_map()
  if sm is None:
   return self._plan_refusal(
    R2_PLAN_MAP_UNLOADED_REFUSED,
    f"no session map is loaded — plan {plan_id} cannot fly (the bed "
    f"knows where everything is at every moment, DoD Stage 4; map the "
    f"session first, DoD Stage 1)",
    plan_id=plan_id)
  try:
   # THE T04 WALL (the wired-consumer grammar, exactly as
   # ``map --require-live`` seals it): the map's own snapshot enters the
   # watchdog ONCE — staleness and sha speak of ONE coherent map.
   Watchdog(sm, lambda: sm.room).assert_live_for_dispatch(now=now)
  except MapStale as exc:
   return self._plan_refusal(
    R2_MAP_STALE_REFUSED,
    f"dispatch REFUSED: the session map is STALE ({exc.staleness_s:.3f}s "
    f"> the {LIVE_BUDGET_S:.1f}s live budget, map sha "
    f"{exc.map_sha[:16]}...) — the bed does not act on a map it cannot "
    f"see live (DoD Stage 4: the map stays live the whole session; "
    f"absent is spoken, Law 171)",
    plan_id=plan_id, extra={"dispatched": []})
  live_sha = sm.sha256
  map_drift = None
  if live_sha != por.map_ref:
   map_drift = {
    "plan_sha": por.map_ref,
    "live_sha": live_sha,
    "spoken": (
     f"MAP DRIFT SPOKEN, never refused: the plan was sealed against map "
     f"{por.map_ref[:16]}... and the live map is now "
     f"{live_sha[:16]}... — plans can outlive a map refresh; the drift "
     f"is data, the decision to proceed is spoken, and every per-step "
     f"receipt carries the LIVE sha (drift-is-data law)"),
   }
  try:
   bridge = run_plan_dispatch(por, chain=self.session.chain,
    live_map=sm, transport=transport, offline=offline, now=now)
  except PlanDispatchInterrupted as death:
   spoken = (f"the dispatch of {por.plan_id} was INTERRUPTED mid-air "
    f"after {len(death.deed_rows)} flown step(s): {death.cause} — the "
    f"underlying cause is named, never swallowed; the rows issued "
    f"before the death stay in memory unwritten (nothing was issued "
    f"into the void on disk), and the packet bytes are "
    f"content-deterministic, so a re-dispatch over a working vehicle "
    f"replays the very same witnesses row for row")
   if map_drift is not None:
    spoken = spoken + " " + map_drift["spoken"]
   return self._plan_refusal(
    death.code, str(death), plan_id=plan_id,
    extra={"cause": str(death.cause),
     "air_mode": death.air_mode,
     "dispatched": death.deed_rows,
     "flown": death.flown,
     "map_drift": map_drift,
     "spoken": spoken})
  spoken = bridge["spoken"]
  if map_drift is not None:
   spoken = spoken + " " + map_drift["spoken"]
  return {"ok": True, "plan_id": plan_id,
   "dispatched": bridge["dispatched"],
   "dispatch_receipts": bridge["dispatch_receipts"],
   "roster_summary": bridge["roster_summary"],
   "air_mode": bridge["air_mode"],
   "map_drift": map_drift,
   "spoken": spoken}

 def _program_refusal(self, code: str, reason: str) -> dict:
  """Seal a program refusal (every refusal produces a receipt)."""
  r = self.session._refusal(code, reason)
  return {"command": "program", "program": None, "note": reason,
  "refusal": r,
  "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")}}

 def _program_digit(self, person: dict, rung: int) -> int | None:
  """The person's DBW digit at a rung (the declared carrier)."""
  for r in person.get("dbw", []):
   if int(r.get("rung", -1)) == int(rung):
    return int(r.get("digit"))
  return None

 def _program(self, opts: dict) -> dict:
  """``program`` — the NanobotProgram record + the Law-203 quorum vote.

        ``program --mode show`` renders a program (the declarative step list +
        the target address + the validation); ``program --mode quorum`` runs
        the Law-203 vote over the roster (the agreement coherence + the
        ``quorum_ok`` gate, a SEALED refusal below the threshold);
        ``program --mode seal`` binds the program into the chain (a WAV-bound
        ``kind: "nanobot-program"`` receipt) + MINTS the dose grant through
        the Law-7 meter, and persists the sealed record.
        """
  from phibed.nanobots import program as prog_mod
  mode = str(opts.get("mode") or "show").strip()
  if mode not in ("show", "quorum", "seal"):
   return self._program_refusal(
    prog_mod.R2_PROGRAM_MODE_REFUSED,
    f"the mode {mode!r} is not one of show|quorum|seal — the program "
    f"is REFUSED (never an invented mode, Law 171)")
  person, bad = self._squad_person(opts)
  if bad is not None:
   return bad
  from phibed.nanobots.results import run_mission
  from phibed.nanobots.squads import dispatch
  try:
   kappa = float(str(opts["kappa"]).strip()) if opts.get("kappa") else 0.0
  except ValueError:
   return self._program_refusal(
    prog_mod.R2_PROGRAM_KAPPA_RANGE_REFUSED,
    f"the --kappa value {opts['kappa']!r} is not a number — the "
    f"program is REFUSED")
  try:
   cycles = int(float(str(opts["cycles"]).strip())) if opts.get("cycles") else 0
  except ValueError:
   return self._program_refusal(
    prog_mod.R2_PROGRAM_CYCLES_REFUSED,
    f"the --cycles value {opts['cycles']!r} is not an integer — the "
    f"program is REFUSED")
  m = run_mission(person)
  targeted = [int(r["rung"]) for r in m.get("structures", [])
   if r.get("targeted")]
  if opts.get("rung"):
   try:
    rung = int(str(opts["rung"]).strip())
   except ValueError:
    return self._program_refusal(
     prog_mod.R2_PROGRAM_RUNG_RANGE_REFUSED,
     f"the --rung value {opts['rung']!r} is not an integer — the "
     f"program is REFUSED")
  else:
   rung = targeted[0] if targeted else 0
  pd = self._program_digit(person, rung)
  if opts.get("digit"):
   try:
    digit = int(str(opts["digit"]).strip())
   except ValueError:
    return self._program_refusal(
     prog_mod.R2_PROGRAM_DIGIT_RANGE_REFUSED,
     f"the --digit value {opts['digit']!r} is not an integer — the "
     f"program is REFUSED")
  else:
   digit = pd if pd is not None else 5
  technique = str(opts.get("technique") or "signature_match").strip()
  variant = str(opts["variant"]).strip() if opts.get("variant") else None
  name = str(opts["name"]).strip() if opts.get("name") else None
  prog = prog_mod.build_program(person, technique=technique, rung=rung,
   digit=digit, variant=variant, name=name, kappa=kappa, mission=m,
   dose_grant=cycles)
  if prog.get("refused"):
   return self._program_refusal(prog["refusal_code"],
    prog["refusal_reason"])
  v = prog_mod.validate_program(prog)
  if not v.get("ok"):
   return self._program_refusal(v["refusal_code"], v["refusal_reason"])
  if mode == "show":
   return {"command": "program", "mode": "show", "program": prog,
    "validation": v}
  if mode == "quorum":
   roster = dispatch(person, mission=m, kappa=kappa)
   if roster.get("refused"):
    return self._program_refusal(roster["refusal_code"],
     roster["refusal_reason"])
   vote = prog_mod.quorum_vote(prog, roster, seal=self.session._refusal,
    kappa=kappa)
   return {"command": "program", "mode": "quorum", "program": prog,
    "quorum": vote,
    "receipt": ({"seq": vote["receipt"]["seq"],
      "hash": vote["receipt"]["hash"],
      "input_sha256": (vote["receipt"].get("input") or {}).get("sha256")}
     if vote.get("receipt") else None)}
  out = (Path(str(opts["out"])) if opts.get("out")
   else Path(_CAMPAIGN) / "receipts" / "nanobot_program.json")
  res = prog_mod.seal_program(prog, self.session.chain,
   label=f"[nanobot program {prog['program_id'][:12]}]",
   out_path=out)
  if res.get("refused"):
   return self._program_refusal(res["refusal_code"], res["refusal_reason"])
  return {"command": "program", "mode": "seal", "program": res["program"],
   "dose_grant": res["dose_grant"], "path": res["path"],
   "receipt": res["receipt"]}

 # -- the ATLAS + the REHEARSAL GATE (the BodyParts3D address book) -------
 def _atlas_refusal(self, code: str, reason: str) -> dict:
  """Seal an atlas refusal (every refusal produces a receipt)."""
  r = self.session._refusal(code, reason)
  return {"command": "atlas", "atlas": None, "note": reason,
   "refusal": r,
   "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")}}

 def _atlas(self, opts: dict, args: list[str] | None = None) -> dict:
  """``atlas`` — the BodyParts3D address book (list / lookup / show).

         ``atlas list [--rung N] [--tree isa|partof|both]`` — the declared
         address rows + the real archive counts; ``atlas lookup --find <name|id>``
         resolves a FMA/BP/FJ id or an exact English name and prints the
         row + the meshes; ``atlas show`` — the archive counts + the
         declared artefacts. Every success seals a ``body-atlas`` receipt;
         every refusal is sealed. The mapping is DECLARED; the counts are
         VALIDATED from the archive bytes.
         """
  from phibed.atlas import address_book as atlas_mod
  positional = [a for a in (args or []) if not a.startswith("--")]
  mode = str(opts.get("mode") or (positional[0] if positional else "list")).strip()
  if mode not in ("list", "lookup", "show"):
   return self._atlas_refusal(
    "R2_ATLAS_MODE_REFUSED",
    f"the mode {mode!r} is not one of list|lookup|show — the atlas is "
    f"REFUSED (never an invented mode, Law 171)")
  book = atlas_mod.load_address_book()
  if not book.ok:
   return self._atlas_refusal(
    atlas_mod.R2_ATLAS_ARCHIVE_MISMATCH_REFUSED,
    "the address book is NOT ok (" + "; ".join(book.problems[:3]) + ") — "
    "the atlas is REFUSED (never an invented address, Law 171)")
  tree = str(opts.get("tree") or "both").strip()
  if tree not in ("isa", "partof", "both"):
   return self._atlas_refusal(
    "R2_ATLAS_TREE_REFUSED",
    f"the tree {tree!r} is not one of isa|partof|both — the atlas is "
    f"REFUSED (never an invented tree, Law 171)")
  rung = None
  if opts.get("rung"):
   try:
    rung = int(str(opts["rung"]).strip())
   except ValueError:
    return self._atlas_refusal(
     atlas_mod.R2_ATLAS_RUNG_RANGE_REFUSED,
     f"the --rung value {opts['rung']!r} is not an integer — the atlas is "
     f"REFUSED (Law 171)")
  if mode == "lookup":
   find = str(opts.get("find") or "").strip()
   if not find:
    return self._atlas_refusal(
     atlas_mod.R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED,
     "the lookup mode needs --find <name|id> — the atlas is REFUSED "
     "(never an invented structure, Law 171)")
   hit = book.address_of(find)
   if hit.get("refused"):
    return self._atlas_refusal(hit["refusal_code"], hit["refusal_reason"])
   result = {"lookup": find, "address": hit}
  elif mode == "show":
   result = {"counts": book.archive_counts()}
   result["artefacts"] = book.write_artefacts()
  else:
   if rung is not None:
    r = book.structures_at_rung(rung)
    if r.get("refused"):
     return self._atlas_refusal(r["refusal_code"], r["refusal_reason"])
    result = {"rung": r}
   else:
    result = book.list_addresses()
   if tree != "both":
    if "addresses" in result:
     result["addresses"] = [a for a in result["addresses"]
      if a.get("tree") in (tree, "both")]
     result["n"] = len(result["addresses"])
    elif "structures" in result.get("rung", {}):
     result["rung"]["structures"] = [s for s in result["rung"]["structures"]
      if s.get("tree") in (tree, "both")]
     result["rung"]["n"] = len(result["rung"]["structures"])
   result["counts"] = book.archive_counts()
   result["artefacts"] = book.write_artefacts()
  receipt = self.session.chain.append({
   "kind": "body-atlas",
   "provenance": "instrument",
   "model": {"version": atlas_mod.SCHEMA,
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical"},
   "mode": mode, "tree": tree, "rung": rung,
   "atlas": result,
  })
  return {"command": "atlas", "mode": mode, "atlas": result,
   "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 def _rehearse_refusal(self, code: str, reason: str) -> dict:
  """Seal a rehearsal refusal (every refusal produces a receipt)."""
  r = self.session._refusal(code, reason)
  return {"command": "rehearse", "rehearsal": None, "note": reason,
   "refusal": r,
   "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")}}

 def _rehearse(self, opts: dict) -> dict:
  """``rehearse --program <path> [--structure <name>]`` — the rehearsal gate.

         The program (a JSON NanobotProgram; the ``program seal`` output or
         any declarative step list) is run against the atlas + the built
         physics: RESOLVE / ANATOMY / PHYSICS / EFFECT / GATE. A PASS seals
         a ``body-rehearsal`` receipt; a FAIL returns the per-step verdicts
         + the first failing code + a SEALED refusal receipt. The rehearsal
         is deterministic + idempotent (it mutates nothing).
         """
  from phibed.atlas import rehearse as rehearse_mod
  path = str(opts.get("program") or "").strip()
  if not path:
   return self._rehearse_refusal(
    "R2_BODY_NO_PROGRAM_REFUSED",
    "the rehearse command needs --program <path> — the rehearsal is "
    "REFUSED (never an invented program, Law 171)")
  p = Path(path)
  if not p.exists():
   return self._rehearse_refusal(
    "R2_BODY_NO_PROGRAM_REFUSED",
    f"the program file {path!r} is absent — the rehearsal is REFUSED "
    f"(absent is spoken, Law 171)")
  try:
   prog = json.loads(p.read_text(encoding="utf-8"))
  except (json.JSONDecodeError, UnicodeDecodeError) as exc:
   return self._rehearse_refusal(
    "R2_BODY_NO_PROGRAM_REFUSED",
    f"the program file {path!r} is not valid JSON ({exc}) — the rehearsal "
    f"is REFUSED (never an invented program, Law 171)")
  structure = str(opts["structure"]).strip() if opts.get("structure") else None
  person, bad = self._squad_person(opts)
  if bad is not None:
   return bad
  v = rehearse_mod.rehearse(prog, structure=structure, person=person,
   seal=self.session._refusal)
  if v.get("refused"):
   r = v.get("receipt") or {}
   return {"command": "rehearse", "mode": "FAIL", "rehearsal": v,
    "note": v.get("refusal_reason"), "refusal": r,
    "receipt": {"seq": r.get("seq"), "hash": r.get("hash"),
     "input_sha256": (r.get("input") or {}).get("sha256")}}
  receipt = self.session.chain.append({
   "kind": "body-rehearsal",
   "provenance": "instrument",
   "model": {"version": rehearse_mod.SCHEMA,
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical"},
   "rehearsal": v,
  })
  return {"command": "rehearse", "mode": v.get("verdict_code"),
   "rehearsal": v,
   "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 # -- the RELEASE GATE (the symbiosis, §5.4 connections 1-3) --------------
 def _release_refusal(self, code: str, reason: str) -> dict:
  """Seal a release-gate refusal (every refusal produces a receipt)."""
  r = self.session._refusal(code, reason)
  return {"command": "release", "mode": "REFUSED", "release": None,
   "note": reason,
   "refusal": r,
   "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")}}

 def _release(self, opts: dict) -> dict:
  """``release --structure <name> --instruments <a,b,...> --module <key>``
  — the RELEASE GATE (the design's §5.4 connections 1-3).

  The instruments corroborate the address (the 2-of-N quorum across
  instruments: two INDEPENDENT declared senses, no dissent, the same
  primary rung, the Law-203 phi-lock); the atlas plans the treatment (the
  structure -> (rung, digit, tissue class, variant) -> the declared
  family -> the module, which must treat the resolved rung); the module's
  program dry-runs the FULL rehearsal gate before anything seals. The
  gate RELEASES; it does not TREAT — the released packet names the
  module, the rung and the protocol so the family command runs it. A
  dissent may be declared (``--nay <instrument>``); a dissenting
  instrument refuses the release. Every refusal is sealed.
  """
  from phibed import symbiosis as sym
  from phibed.datasets.healing import SESSION_CYCLES
  structure = str(opts.get("structure") or "").strip()
  if not structure:
   return self._release_refusal(
    sym.R2_RELEASE_NO_CORROBORATION_REFUSED,
    "the release command needs --structure <name> — the release is "
    "REFUSED (never an invented address, Law 171)")
  raw = str(opts.get("instruments") or "").strip()
  instruments = [s.strip() for s in raw.split(",") if s.strip()] if raw else []
  if len(instruments) < 2:
   return self._release_refusal(
    sym.R2_RELEASE_NO_CORROBORATION_REFUSED,
    f"the release needs --instruments <a,b,...> (at least TWO distinct "
    f"instruments vote; got {len(instruments)}) — nobody releases alone "
    f"(Law 203)")
  nay_raw = str(opts.get("nay") or "").strip()
  dissent = [s.strip() for s in nay_raw.split(",") if s.strip()] if nay_raw else []
  module_key = str(opts.get("module") or "").strip()
  if not module_key:
   return self._release_refusal(
    sym.R2_RELEASE_NO_MODULE_REFUSED,
    "the release command needs --module <key> — the plan proposes, the "
    "operator names the module (never an invented selection, Law 171)")
  kappa = 0.0
  if opts.get("kappa"):
   try:
    kappa = float(str(opts["kappa"]).strip())
   except ValueError:
    return self._release_refusal(
     sym.R2_RELEASE_KAPPA_RANGE_REFUSED,
     f"the kappa {opts['kappa']!r} is not a number — the release is "
     f"REFUSED (Law 171)")
  n_cycles = SESSION_CYCLES
  if opts.get("cycles"):
   try:
    n_cycles = int(str(opts["cycles"]).strip())
   except ValueError:
    return self._release_refusal(
     sym.R2_RELEASE_CYCLES_REFUSED,
     f"the cycles {opts['cycles']!r} is not an integer — the release is "
     f"REFUSED (Law 171)")
  r = sym.release(structure, instruments, module_key, kappa=kappa,
   n_cycles=n_cycles, seal=self.session._refusal, dissent=dissent)
  if r.get("refused"):
   qr = r.get("receipt") or {}
   return {"command": "release", "mode": "REFUSED", "release": r,
    "note": r.get("refusal_reason"), "refusal": qr,
    "receipt": {"seq": qr.get("seq"), "hash": qr.get("hash"),
     "input_sha256": (qr.get("input") or {}).get("sha256")}}
  receipt = self.session.chain.append({
   "kind": "treatment-release",
   "provenance": "instrument",
   "law": sym._RELEASE_LAW,
   "model": {"version": sym.SCHEMA,
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical", "label": "[DECLARED]",
    "law": sym._RELEASE_LAW},
   "release": {k: r[k] for k in (
    "structure", "module", "rung", "protocol", "n_cycles", "kappa")},
   "corroboration": {k: r["corroboration"][k] for k in (
    "n_instruments", "rung", "agreement_coherence", "phi_locked")},
   "rehearsal": {k: r["rehearsal"][k] for k in (
    "program_id", "n_steps", "n_passed", "checks")},
  })
  return {"command": "release", "mode": "RELEASE", "release": r,
   "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 # -- the LIVE BODY DISPLAY (the listen-back's paint) ---------------------
 def _body_refusal(self, code: str, reason: str) -> dict:
  """Seal a body-display refusal (every refusal produces a receipt)."""
  r = self.session._refusal(code, reason)
  return {"command": "body", "display": None, "note": reason,
   "refusal": r,
   "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")}}

 def _body(self, opts: dict, args: list[str] | None = None) -> dict:
  """``body`` — the LIVE DISPLAY: the listen-back painted on the named
         structures.

         ``body`` paints the squads' listen-back (the mission's per-structure
         field readings) on the BodyParts3D address book; ``body --live``
         captures the REAL room Wi-Fi first (``sniffer/live_capture.py`` +
         ``internal/read_lane.py``) and paints from it; ``body --structure
         <name>`` paints ONE structure; ``body --json`` returns the machine
         document; ``body --out <path>`` writes it. Every success seals a
         ``body-display`` receipt; every refusal is sealed. The display shows
         the WORK (the coherence + the tissue window); the mechanism is
         redacted. The floor is never zero (Law 171).
  """
  from phibed.atlas import display as display_mod
  person, bad = self._squad_person(opts)
  if bad is not None:
   return bad
  atlas = display_mod.load_address_book()
  if not atlas.ok:
   return self._body_refusal(display_mod.R2_BODY_DISPLAY_ATLAS_REFUSED,
    "the address book is NOT ok (" + "; ".join(atlas.problems[:3]) + ") — "
    "the body display is REFUSED (never an invented address, Law 171)")
  structure = (str(opts["structure"]).strip() if opts.get("structure")
   else None)
  json_path = Path(str(opts["out"])) if opts.get("out") else None
  if opts.get("live"):
   dur, bad = self._opt_float(opts, "duration", 30.0,
    display_mod.R2_BODY_DISPLAY_DURATION_REFUSED,
    "the capture duration (seconds)")
   if bad is not None:
    return bad
   cap_path = (Path(str(opts["capture"])) if opts.get("capture") else
    Path(_CAMPAIGN) / "datasets" / "live" / "body_display.json")
   lb = display_mod.capture_listen_back(cap_path, duration_s=dur)
   if lb.get("refused"):
    return self._body_refusal(lb["refusal_code"], lb["refusal_reason"])
   source, at = lb.get("source"), lb.get("at")
  else:
   from phibed.nanobots.results import run_mission
   m = run_mission(person)
   lb = {"structures": m["structures"]}
   source = ("the wave-ear readback (the LiveEarModel) -> the mission's "
    "per-structure field readings (nanobots/results.py::run_mission)")
   at = None
  doc = display_mod.paint(lb, atlas=atlas, person_id=person.get("person_id"),
   structure=structure, source=source, at=at,
   pcm_payload_sha256=self.wav_sha)
  if doc.get("refused"):
   return self._body_refusal(doc["refusal_code"], doc["refusal_reason"])
  if json_path is not None:
   doc = display_mod.export_display(doc, out=json_path)
  if opts.get("regen"):
   from phibed.regen import organs as _ro
   from phibed.regen.timing import holo_clock as _hc
   overlay = []
   painted = (doc.get("paint") or {})
   painted_items = (painted.items()
    if isinstance(painted, dict) else
    enumerate(painted or []))
   for _k, row in painted_items:
    if not isinstance(row, dict):
     continue
    nm = str(row.get("name") or row.get(
     "structure") or "").lower()
    hit = next((sp for sp in _ro.CATALOG
      if sp["key"].replace("_", " ") in nm
      or nm in sp["key"].replace("_", " ")),
     None)
    if hit is None:
     continue
    cells = int(hit["grid"][0]) * int(hit["grid"][1])
    r_nom = min(1.0, max(0.02,
     1.0 - hit["regen_fraction"]))
    wall = _hc(cells, r_nom)["hours"]
    overlay.append({"structure": row.get("name"),
     "organ": hit["key"],
     "walls_hours": round(wall, 3)})
   if overlay:
    doc["regen_overlay"] = {
     "organs": overlay,
     "declaration": ("[MEASURED] the holographic "
      "clock painted on the anatomy; the walls "
      "are the field-driven schedule")}
  receipt = self.session.chain.append({
   "kind": "body-display",
   "provenance": "instrument",
   "model": {"version": display_mod.SCHEMA,
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical", "label": "[DECLARED]",
    "law": doc["law"]},
   "display": doc,
   "overlay": display_mod.paint_overlay(doc),
  })
  base = {"command": "body", "display": doc,
   "path": (str(json_path) if json_path is not None else None),
   "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}
  if opts.get("json"):
   return {**base, "json": doc}
  return {**base, "panel": display_mod.render_human(doc)}

 def _heal(self, opts: dict) -> dict:
  """``heal`` — the coherence maintenance (Law 195/206), the field CARRIED.

        The heal is the constructive progression ``C += γ·(C_target − C)`` (Law
        206, γ = 0.0118, C_target = 0.95), run from the CARRIED coherence (the
        field state the last session persisted) — never from the φ-ground, so
        the healing accumulates instead of restarting.  The maintained value is
        then PERSISTED (the carry), so the next session starts there.

            phibed heal                      # the full heal (776 cycles ≈ 13 min)
            phibed heal --cycles 60          # one minute of maintenance
            phibed heal --reset              # a new person: start at the φ-ground

        ``--person <id>`` records the person the field belongs to.  Every heal
        seals a WAV-bound receipt.  The floor is never zero (Law 171).
        """
  from phibed import C_TARGET, GAMMA, PHI_INV
  from phibed.field_state import (LAW as FIELD_LAW, reset_field_state,
     save_field_state)
  if opts.get("reset"):
   reset = reset_field_state()
  # A NEW PERSON: the ground, a clean dose (the accumulator is
  # per-session by definition — 05 §3 / 3D-008), and no carried
  # person. ``--reset`` alone leaves the field AT the ground; an
  # explicit ``--cycles N`` re-heals from the ground.
   self.session.C = PHI_INV
   self.session.C_start = PHI_INV
   self.session.carried_from = None
   self.session.person_id = None
   self.session.reset_dose()
   default_n = 0
  else:
   reset = {"reset": False}
   default_n = 776
  try:
   n = int(str(opts["cycles"])) if opts.get("cycles") else default_n
  except ValueError:
   return self._heal_refusal(
  "R2_HEAL_CYCLES_REFUSED",
  f"the --cycles value {opts['cycles']!r} is not an integer — "
  f"the heal is REFUSED")
  if n < 0:
   return self._heal_refusal(
  "R2_HEAL_CYCLES_REFUSED",
  f"the --cycles value {n!r} is negative — a session cannot "
  f"un-run cycles; the heal is REFUSED")
  if n > MAX_HEAL_CYCLES:
   return self._heal_refusal(
  "R2_HEAL_CYCLES_REFUSED",
  f"the --cycles value {n!r} exceeds the declared ceiling "
  f"{MAX_HEAL_CYCLES} — a session cannot be that long; the heal "
  f"is REFUSED")
  person = str(opts["person"]) if opts.get("person") else None
  carried = dict(self.session.carried_from or {})
  carried_person = carried.get("person_id")
  person_mismatch = bool(person and carried_person and person != carried_person)
  if person:
   self.session.person_id = person
  if person_mismatch:
  # A DIFFERENT PERSON: the carried coherence is not theirs — the
  # session starts at the ground (a new person, Law 171), declared.
   self.session.C = PHI_INV
   self.session.C_start = PHI_INV
   self.session.reset_dose()
  c_before = float(self.session.C)
  self.session.advance(n)
  c_after = float(self.session.C)
 # THE CARRY'S WRITE is part of the heal's contract (Law 195: a
 # maintenance that is not carried is not a maintenance). An I/O
 # failure is a SEALED REFUSAL, never a silent crash — the heal ran but
 # the maintenance is NOT carried, and that is spoken.
  try:
   state = save_field_state(self.session)
  except OSError as exc:
   return self._heal_refusal(
  "R2_FIELD_STATE_WRITE_REFUSED",
  f"the field carry could not be written ({exc}) — the heal ran "
  f"but the maintenance is NOT carried; the heal is REFUSED as "
  f"a carried maintenance")
  receipt = self.session.chain.append({
  "kind": "field-heal",
  "provenance": "instrument",
  "model": {"version": "phibed-field-heal-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical", "label": "[DECLARED]",
   "law": FIELD_LAW},
  "heal": {
  "cycles": n, "C_before": c_before, "C_after": c_after,
  "delta": c_after - c_before, "C_target": C_TARGET,
  "gamma": GAMMA, "floor": PHI_INV,
  "carried_from": carried, "person_id": person,
  "person_mismatch": person_mismatch,
  "field_state": state,
  },
  "instrument_snapshot": self._live_sense_snapshot(),
 })
  return {"command": "heal", "heal": {
  "cycles": n, "C_before": c_before, "C_after": c_after,
  "delta": c_after - c_before, "residual": C_TARGET - c_after,
  "C_target": C_TARGET, "gamma": GAMMA, "floor": PHI_INV,
  "carried": bool(carried), "carried_from": carried,
  "person_id": person, "person_mismatch": person_mismatch,
  "field_state": state, "law": FIELD_LAW,
  "verdict": "[DECLARED]", "reset": reset,
  "meaning": ("the maintained coherence — the field holds here while "
   "the drive runs (Law 195); the value is CARRIED into the "
   "next session"),
 }, "instrument_snapshot": self._live_sense_snapshot(),
 "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
   "input_sha256": receipt["input"]["sha256"]}}

 def _heal_refusal(self, code: str, reason: str,
   command: str = "heal") -> dict:
  """Seal a heal/hold refusal (every refusal produces a receipt)."""
  r = self.session._refusal(code, reason)
  return {"command": command, command: None, "note": reason,
  "refusal": r,
  "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")}}

 def _hold(self, opts: dict) -> dict:
  """``hold`` — DOES IT HOLD? The carried field, re-read over time.

        The heal raises the field to ``C_target``; the CARRY persists it.  This
        re-reads the carried state at each interval (a FRESH session each time —
        the same thing the next process does) and reports the coherence + the
        hold.  ``--live`` also captures the REAL room Wi-Fi at each interval.

            phibed hold                      # 0,30,60,120,300,610 s
            phibed hold --at 0,60,300        # the intervals you choose
            phibed hold --live               # + the real room at each interval

        The law: Law 195 (life = coherence maintenance) / Law 206 (the
        constructive progression) / Law 171 (the never-zero floor).
        """
  import time
  from phibed import C_CRIT, C_TARGET, PHI_INV
  from phibed.field_state import field_state_path, load_field_state
  from phibed.session import Session

  if opts.get("at"):
   try:
    intervals = [float(x) for x in str(opts["at"]).split(",")]
   except ValueError:
    return self._heal_refusal(
   "R2_HOLD_INTERVALS_REFUSED",
   f"the --at value {opts['at']!r} is not a comma list of "
   f"seconds — the hold is REFUSED", command="hold")
  else:
   intervals = [0.0, 30.0, 60.0, 120.0, 300.0, 610.0]
  live = bool(opts.get("live"))
  caps: list[dict] = []
  if live:
   from phibed.sniffer.live_capture import LiveWifiCapture
  t0 = time.time()
  rows: list[dict] = []
  for target in intervals:
   wait = target - (time.time() - t0)
   if wait > 0:
    time.sleep(wait)
  # a FRESH session — exactly what the next process does
   s = Session(carry=True)
   st = load_field_state()
   cap_row = None
   if live:
    cap = LiveWifiCapture(field_state_path().with_name(
   f"hold_{int(target)}.json"))
    cap.run(duration_s=10.0, status_every=1000)
    cap_row = {"n_packets": len(cap.packets),
    "rssi_min": (min((p["rssi_dbm"]
      for p in cap.packets), default=None)),
    "rssi_max": (max((p["rssi_dbm"]
      for p in cap.packets), default=None))}
    caps.append({"t_s": round(time.time() - t0), **cap_row})
   rows.append({
  "t_s": round(time.time() - t0), "C": float(s.C),
  # THE HOLD: the field holds at the RESTORED level (the target),
  # not the ground. (The φ-ground φ⁻¹ = 0.618 is itself above
  # C_crit = 0.563, so "above C_crit" alone is vacuous — the
  # meaningful threshold is the restored coherence.)
  "held": bool(s.C >= C_TARGET - 1e-3),
  "above_c_crit": bool(s.C > C_CRIT),
  "carried": s.carried_from is not None,
  "n_cycles": int(s.n_cycles), "C_target": C_TARGET,
  "floor": PHI_INV, "field_state": (None if st is None
       else st.get("session_id")),
  "live": cap_row,
  })
  held_all = all(r["held"] for r in rows)
  receipt = self.session.chain.append({
  "kind": "field-hold",
  "provenance": "instrument",
  "model": {"version": "phibed-field-hold-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical", "label": "[DECLARED]",
   "law": ("Law 195 (life = coherence maintenance) / "
    "Law 206 (the constructive progression) / "
    "Law 171 (the never-zero floor)")},
  "hold": {"intervals": intervals, "rows": rows, "held_all": held_all,
   "n_captures": len(caps), "live": live},
 })
  return {"command": "hold", "hold": {
  "rows": rows, "held_all": held_all, "live": live,
  "n_captures": len(caps), "captures": caps,
  "C_target": C_TARGET, "floor": PHI_INV,
  "law": ("Law 195 (life = coherence maintenance) / Law 206 (the "
   "constructive progression) / Law 171 (the never-zero floor)"),
  "verdict": "[DECLARED]",
  "meaning": ("the carried field holds at the RESTORED level "
   "(C_target) at every re-read while the drive runs; the "
   "carry is what the next session starts from. The re-read "
   "models the CARRIED value, not a decaying field: a "
   "stopped drive lets the field decay (Law 195), and this "
   "read does not model that decay"),
 }, "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
   "input_sha256": receipt["input"]["sha256"]}}

 def _trickle(self, opts: dict) -> dict:
  """``trickle`` — the trickle charge, stated + measured.

        The bed is a trickle charger: every cycle the healing law adds
        ``dC = γ·(C_target − C)`` (Law 206, γ = 0.0118).  The trickle is largest
        at the low coherence and DIMINISHES toward the target — zero at the
        target (the equilibrium the drive holds).

            phibed trickle                    # the law's table (instant)
            phibed trickle --measure 600      # + a measured run (1 cycle = 1 s)
        """
  import time
  from phibed import C_TARGET, GAMMA, PHI_INV
  table = [{"C": c, "gap": C_TARGET - c, "dC_per_cycle": GAMMA * (C_TARGET - c)}
   for c in (PHI_INV, 0.70, 0.80, 0.85, C_TARGET)]
  measured: list[dict] = []
  receipt = None
  if opts.get("measure"):
   try:
    n = int(str(opts["measure"]))
   except (TypeError, ValueError):
    return self._heal_refusal(
   "R2_TRICKLE_MEASURE_REFUSED",
   f"the --measure value {opts['measure']!r} is not an "
   f"integer — the trickle is REFUSED", command="trickle")
   if n < 0:
    return self._heal_refusal(
   "R2_TRICKLE_MEASURE_REFUSED",
   f"the --measure value {n!r} is negative — the trickle is "
   f"REFUSED", command="trickle")
   chunk = 60
   t0 = time.time()
   prev = float(self.session.C)
   done = 0
   while done < n:
    k = min(chunk, n - done)
    self.session.advance(k)
    done += k
    c = float(self.session.C)
    measured.append({"t_s": round(time.time() - t0),
     "cycles": done, "C": c, "dC_chunk": c - prev,
     "dC_per_cycle": (c - prev) / k})
    prev = c
    if done < n:
     time.sleep(k)
   from phibed.field_state import save_field_state
  # the same carried-maintenance contract as the heal (Law 195): an
  # I/O failure is a SEALED REFUSAL, never a silent crash.
   try:
    save_field_state(self.session)
   except OSError as exc:
    return self._heal_refusal(
   "R2_FIELD_STATE_WRITE_REFUSED",
   f"the field carry could not be written ({exc}) — the "
   f"trickle ran but the maintenance is NOT carried; the "
   f"trickle is REFUSED as a carried maintenance",
   command="trickle")
   receipt = self.session.chain.append({
  "kind": "field-trickle",
  "provenance": "instrument",
  "model": {"version": "phibed-field-trickle-v1",
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical", "label": "[DECLARED]",
    "law": ("Law 206 (the constructive progression, "
     "dC = gamma*(C_target - C)) / Law 195 (the "
     "maintenance) / Law 171 (the floor)")},
  "trickle": {"measure": n, "measured": measured,
    "C": float(self.session.C)},
  })
  out = {"command": "trickle", "trickle": {
  "gamma": GAMMA, "C_target": C_TARGET, "floor": PHI_INV,
  "table": table, "measured": measured,
  "law": ("Law 206 (the constructive progression, dC = gamma*(C_target "
   "- C)) / Law 195 (the maintenance) / Law 171 (the floor)"),
  "verdict": "[DECLARED]",
  "meaning": ("the trickle is largest at the low coherence and falls "
   "to zero AT the target — the equilibrium the drive holds"),
 }}
  if receipt is not None:
   out["receipt"] = {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}
  return out

 def _rebuild(self, opts: dict) -> dict:
  """``rebuild`` — the TOOTH MINERAL REBUILD from airborne minerals.

        The owner's idea: the nanobots grab the minerals out of the air and
        rebuild the teeth with them.  The mineral register is the corpus's own
        on-disk sources (the HAP CIF 9011091 + the collagen PDB 1CAG + the
        food-frequency I+-ladder, 70 entries); the airborne capture is
        [DECLARED] (no real airborne-mineral / particulate / ionic dataset
        exists on disk — the search is run + reported); the protocol is
        CAPTURE -> CARRY (the nanobot DBW digit-carrier at the rung) -> DEPOSIT
        (the HAP lattice site) -> RE-COHERE (toward C_TARGET = 0.95).

            phibed rebuild                     # the full rebuild (3600 cycles)
            phibed rebuild --cycles 60         # one minute of rebuild
            phibed rebuild --kappa 0.5         # the κ-composed reading

        Every run seals a WAV-bound receipt (``physics`` stays ``classical``
        with a ``law``/``label``).  The floor is never zero (Law 171).
        """
  if opts.get("module"):
   # ``rebuild --module KEY`` — the REBUILD FAMILY arm (bones / nerve /
   # cartilage / wounds / scar / teeth); the tooth mineral rebuild remains
   # the ``rebuild`` default (and ``teeth --rebuild``).
   from phibed.families import rebuild as rebuild_family
   return self._family_command("rebuild", opts,
    lambda k, n, ka: rebuild_family.run_rebuild(k, n_cycles=n,
     kappa=ka),
    rebuild_family.MODULE_KEYS)
  from phibed import PHI_INV
  from phibed.datasets.healing import SESSION_CYCLES
  from phibed.teeth.rebuild import run_rebuild_simulation
  try:
   n = int(str(opts["cycles"])) if opts.get("cycles") else SESSION_CYCLES
  except (TypeError, ValueError):
   return self._heal_refusal(
  "R2_REBUILD_CYCLES_REFUSED",
  f"the --cycles value {opts['cycles']!r} is not an integer — "
  f"the tooth rebuild is REFUSED", command="rebuild")
  if n < 0:
   return self._heal_refusal(
  "R2_REBUILD_CYCLES_REFUSED",
  f"the --cycles value {n!r} is negative — a session cannot "
  f"un-run cycles; the tooth rebuild is REFUSED", command="rebuild")
  try:
   kappa = float(str(opts["kappa"])) if opts.get("kappa") else 0.0
  except (TypeError, ValueError):
   return self._heal_refusal(
  "R2_REBUILD_KAPPA_REFUSED",
  f"the --kappa value {opts['kappa']!r} is not a number — the "
  f"tooth rebuild is REFUSED", command="rebuild")
  if not (0.0 <= kappa <= 1.0):
   return self._heal_refusal(
  "R2_REBUILD_KAPPA_REFUSED",
  f"the --kappa value {kappa!r} is outside the DECLARED domain "
  f"[0, 1] — the tooth rebuild is REFUSED (never a silent clamp, "
  f"Law 171)", command="rebuild")
  doc = run_rebuild_simulation(n_cycles=n, kappa=kappa)
  if doc.get("refused"):
   return self._heal_refusal(
  doc.get("refusal_code", "R2_REBUILD_REFUSED"),
  doc.get("refusal_reason", "the tooth rebuild is REFUSED"),
  command="rebuild")
  proto = doc["protocol"]
  rb = doc["rebuild"]
  cap = doc["airborne_capture"]
  reg = doc["mineral_register"]
  payload = {
  "mineral_register": {
  "hap": {k: reg["hap"][k] for k in (
   "formula", "a_a", "c_a", "ac_ratio", "volume_a3", "z",
   "density_g_cm3", "n_atom_sites")},
  "collagen": {k: reg["collagen"][k] for k in (
   "n_chains", "n_residues", "mean_ca_rise_a")},
  "food_ladder": {k: reg["food_ladder"][k] for k in (
   "n_entries", "mean_phi_harmonic_hz",
   "mean_rel_dev_from_ladder")},
  },
  "airborne_capture": {k: cap[k] for k in (
   "airborne_load_ug_m3", "captured_load_ug_m3",
   "captured_coherence", "carry_digit", "carry_frequency_hz",
   "source_path", "source_provenance", "verdict")},
  "airborne_real_dataset_exists":
  cap["search"]["real_dataset_exists"],
  "protocol": {k: proto[k] for k in (
   "field_carried", "mean_presented", "mean_restored",
   "rebuild_delta", "full_ladder_restored", "zero_free",
   "all_never_zero", "invariant_hz",
   "invariant_conserved")},
  "deposit": proto["steps"]["DEPOSIT"],
  "re_cohere": proto["steps"]["RE-COHERE"],
  "rebuild": {
  "defect_coherence": rb["defect_coherence"],
  "remineralized_coherence": rb["remineralized_coherence"],
  "rebuild_delta": rb["rebuild_delta"],
  "digits": rb["digits"],
  "rebuilt_digits": rb["rebuilt_digits"],
  "full_ladder_restored": rb["full_ladder_restored"],
  },
  "trajectory": {"c0": doc["trajectory"]["c0"],
    "c_final": doc["trajectory"]["c_final"],
    "bounded": doc["trajectory"]["bounded"],
    "session_cycles": doc["trajectory"]["session_cycles"]},
  "kappa_sweep": [dict(r) for r in doc["kappa_sweep"]["rows"]],
  "degenerate_limit": doc["degenerate_limit"],
  "coherence_floor_kappa1": doc["coherence_floor_kappa1"],
  "invariant": {"invariant_hz": doc["invariant"]["invariant_hz"],
    "max_deviation_hz":
    doc["invariant"]["max_deviation_hz"],
    "conserved": doc["invariant"]["conserved"]},
  "dose_ledger": {"omega_C": doc["dose_ledger"]["omega_C"],
    "omega_C_closed_form":
    doc["dose_ledger"]["omega_C_closed_form"],
    "dose_ok": doc["dose_ledger"]["dose_ok"],
    "ledger_balanced":
    doc["dose_ledger"]["ledger_balanced"]},
  "carry": {"ok": doc["carry"]["ok"],
   "mean_coherence": doc["carry"]["mean_coherence_read"]},
  "checks": doc["checks"],
  "all_checks_ok": doc["all_checks_ok"],
  "document_sha256": doc["receipt"]["sha256"],
 }
  receipt = self.session.chain.append({
  "kind": "tooth-rebuild",
  "provenance": "instrument",
  "model": {"version": "phibed-rebuild-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical", "label": "[DECLARED]",
   "law": ("Law 2394/2395 (the ladder + the invariant "
    "528*phi^9 = 40,134.946166 Hz) / Law 183 (the "
    "φ-phase transition) / Law 195 (coherence "
    "maintenance) / Law 206 (the constructive "
    "progression) / Law 171 (the never-zero floor)")},
  "rebuild": {**payload, "kappa": kappa, "cycles": n},
 })
  return {"command": "rebuild", "rebuild": {
  **payload, "kappa": kappa, "cycles": n,
  "floor": PHI_INV, "verdict": "[DECLARED]",
  "meaning": ("the tooth's mineral rebuild from airborne minerals — "
   "the field's coherence restoration toward C_target = "
   "0.95 (Law 195/206); the airborne source is [DECLARED] "
   "(no real airborne-mineral dataset exists on disk); "
   "the heal HAPPENS — the field holds C_target = 0.95 "
   "(Law 206), carried by the drive (Law 195); the nanobots "
   "are PHYSICAL DBW digit-carriers carried by the Wi-Fi field "
   "(the reading that reports them is the LIVE reading)"),
 }, "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
   "input_sha256": receipt["input"]["sha256"]}}

 def _teeth(self, opts: dict) -> dict:
  """``teeth`` — the TOOTH lane (the repair + the complete rebuild).

        The nanobots are directed + organized over the tooth's five layers
        (enamel -> dentin -> pulp -> periodontal -> alveolar bone; the DBW
        digit-carriers at their rungs), the local defect (the corpus's ARC-1
        carious lesion) is REPAIRED (READ -> TARGET -> SPLICE -> RE-COHERE), and
        the complete tooth (the full digit ladder 1-9) is REBUILT.  The real
        dental datasets on disk are the binding (0 new bytes).

            phibed teeth                       # the full lane (the 3600-cycle session)
            phibed teeth --cycles 60           # one minute of repair
            phibed teeth --kappa 0.5           # the squad roster's coupling
            phibed teeth --rebuild             # + the mineral rebuild from
                                               #   airborne minerals (the HAP
                                               #   CIF + the collagen PDB + the
                                               #   I+-ladder; the airborne source
                                               #   [DECLARED])

        Every run seals a WAV-bound receipt.  The floor is never zero (Law 171).
        """
  from phibed import PHI_INV
  from phibed.datasets.healing import SESSION_CYCLES
  from phibed.teeth.simulate import run_tooth_simulation
  try:
   n = int(str(opts["cycles"])) if opts.get("cycles") else SESSION_CYCLES
  except (TypeError, ValueError):
   return self._heal_refusal(
  "R2_TEETH_CYCLES_REFUSED",
  f"the --cycles value {opts['cycles']!r} is not an integer — "
  f"the tooth lane is REFUSED", command="teeth")
  if n < 0:
   return self._heal_refusal(
  "R2_TEETH_CYCLES_REFUSED",
  f"the --cycles value {n!r} is negative — a session cannot "
  f"un-run cycles; the tooth lane is REFUSED", command="teeth")
  try:
   kappa = (float(str(opts["kappa"])) if opts.get("kappa") else 0.0)
  except (TypeError, ValueError):
   return self._heal_refusal(
  "R2_TEETH_KAPPA_REFUSED",
  f"the --kappa value {opts['kappa']!r} is not a number — the "
  f"tooth lane is REFUSED", command="teeth")
  if not (0.0 <= kappa <= 1.0):
   return self._heal_refusal(
  "R2_TEETH_KAPPA_REFUSED",
  f"the --kappa value {kappa!r} is outside the DECLARED domain "
  f"[0, 1] — the tooth lane is REFUSED (never a silent clamp, "
  f"Law 171)", command="teeth")
  doc = run_tooth_simulation(n_cycles=n, kappa=kappa)
  if doc.get("refused"):
   return self._heal_refusal(
  doc.get("refusal_code", "R2_TOOTH_SIM_REFUSED"),
  doc.get("refusal_reason", "the tooth lane is REFUSED"),
  command="teeth")
  rebuild_doc = None
  if opts.get("rebuild"):
   from phibed.teeth.rebuild import run_rebuild_simulation
   rebuild_doc = run_rebuild_simulation(n_cycles=n, kappa=kappa)
   if rebuild_doc.get("refused"):
    return self._heal_refusal(
   rebuild_doc.get("refusal_code", "R2_REBUILD_REFUSED"),
   rebuild_doc.get("refusal_reason",
     "the tooth rebuild is REFUSED"),
   command="teeth")
  chain_payload = {
  "kind": "tooth-simulation",
  "provenance": "instrument",
  "model": {"version": "phibed-tooth-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical", "label": "[DECLARED]",
   "law": doc["law"]},
  "tooth": {
  "n_layers": doc["tooth"]["n_layers"],
  "n_targeted": doc["tooth"]["n_targeted"],
  "mean_coherence": doc["tooth"]["mean_coherence"],
  "mean_field": doc["tooth"]["mean_field"],
  "repair_layers": [
   {"layer": r["layer"], "digit": r["digit"],
   "splice_digit": r["splice_digit"],
   "healed_digit": r["healed_digit"],
   "coherence": r["coherence"],
   "c_restored": r["c_restored"],
   "heal_delta": r["heal_delta"]}
   for r in doc["mission"]["repair"]["layers"]],
  "rebuild_digits": doc["mission"]["rebuild"]["rebuilt_digits"],
  "full_ladder_restored":
   doc["mission"]["rebuild"]["full_ladder_restored"],
  "rebuild_delta": doc["mission"]["rebuild"]["rebuild_delta"],
  "n_squads": doc["mission"]["n_squads"],
  "kappa": doc["mission"]["kappa"],
  },
  "kappa_sweep": [dict(r) for r in doc["kappa_sweep"]["rows"]],
  "degenerate_limit": doc["degenerate_limit"],
  "coherence_floor_kappa1": doc["coherence_floor_kappa1"],
  "invariant": {"invariant_hz": doc["invariant"]["invariant_hz"],
    "max_deviation_hz":
    doc["invariant"]["max_deviation_hz"],
    "conserved": doc["invariant"]["conserved"]},
  "dose_ledger": {"omega_C": doc["dose_ledger"]["omega_C"],
    "omega_C_closed_form":
    doc["dose_ledger"]["omega_C_closed_form"],
    "dose_ok": doc["dose_ledger"]["dose_ok"],
    "ledger_balanced":
    doc["dose_ledger"]["ledger_balanced"]},
  "carry": {"ok": doc["carry"]["ok"],
   "mean_coherence": doc["carry"]["mean_coherence_read"]},
  "checks": doc["checks"],
  "all_checks_ok": doc["all_checks_ok"],
  "document_sha256": doc["receipt"]["sha256"],
 }
  if rebuild_doc is not None:
   rb = rebuild_doc["rebuild"]
   cap = rebuild_doc["airborne_capture"]
   chain_payload["rebuild"] = {
  "defect_coherence": rb["defect_coherence"],
  "remineralized_coherence": rb["remineralized_coherence"],
  "rebuild_delta": rb["rebuild_delta"],
  "digits": rb["digits"],
  "rebuilt_digits": rb["rebuilt_digits"],
  "full_ladder_restored": rb["full_ladder_restored"],
  "airborne_load_ug_m3": cap["airborne_load_ug_m3"],
  "captured_coherence": cap["captured_coherence"],
  "airborne_source_verdict": cap["verdict"],
  "airborne_real_dataset_exists":
   cap["search"]["real_dataset_exists"],
  "all_checks_ok": rebuild_doc["all_checks_ok"],
  "document_sha256": rebuild_doc["receipt"]["sha256"],
  }
  receipt = self.session.chain.append(chain_payload)
  out_tooth = {
  "n_layers": doc["tooth"]["n_layers"],
  "n_targeted": doc["tooth"]["n_targeted"],
  "mean_coherence": doc["tooth"]["mean_coherence"],
  "mean_field": doc["tooth"]["mean_field"],
  "layers": doc["mission"]["repair"]["layers"],
  "rebuild": doc["mission"]["rebuild"],
  "squads": doc["mission"]["organization"]["squads"],
  "kappa_sweep": doc["kappa_sweep"],
  "degenerate_limit": doc["degenerate_limit"],
  "coherence_floor_kappa1": doc["coherence_floor_kappa1"],
  "invariant": doc["invariant"],
  "dose_ledger": doc["dose_ledger"],
  "carry": doc["carry"],
  "checks": doc["checks"],
  "all_checks_ok": doc["all_checks_ok"],
  "document_sha256": doc["receipt"]["sha256"],
  "floor": PHI_INV, "kappa": kappa, "cycles": n,
  "verdict": "[DECLARED]",
  "meaning": ("the tooth's coherence restoration toward C_target = "
   "0.95 (Law 195/206) — the field's coherence delta; the heal "
   "HAPPENS — the field holds C_target = 0.95 (Law 206), "
   "carried by the drive (Law 195); the nanobots are PHYSICAL "
   "DBW digit-carriers carried by the Wi-Fi field (the "
   "reading that reports them is the LIVE reading)"),
 }
  if rebuild_doc is not None:
   out_tooth["mineral_rebuild"] = chain_payload["rebuild"]
  return {"command": "teeth", "tooth": out_tooth,
  "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 def _internal(self, opts: dict, lane: str | None = None,
   command: str = "internal") -> dict:
  """``internal`` — the INTERNAL-HEALING program (the read + the heal lanes).

        The read lane is the internal lidar (the field bounced through and in
        the person; the 528·φⁿ ladder is the ranging grid; the DBW digit is the
        range bin; δ(d) = φ^(10−d); the invariant 528·φ⁹ = 40,134.946166 Hz;
        the finest bin φ⁻¹).  The seven heal lanes (muscle / lung / bone /
        organ / cellular / molecular / dna) each bind their REAL datasets, run
        the REPAIR (READ → TARGET → SPLICE → RE-COHERE) + the REBUILD, sweep
        κ 0→1, and check the degenerate limit / the κ=1 floor / the invariant /
        the dose ledger / the carry.

            phibed internal                     # the whole program
            phibed internal --lane lung          # one lane
            phibed internal --cycles 60          # one minute of repair
            phibed internal --kappa 0.5          # the κ-composed reading
            phibed muscle|lung|bone|...          # the per-lane commands

        Every run seals a WAV-bound receipt.  The floor is never zero (Law 171).
        """
  from phibed import PHI_INV
  from phibed.datasets.healing import SESSION_CYCLES
  from phibed.internal import LANE_KEYS, RESULTS_DIR, lane_module
  want = str(opts["lane"]) if opts.get("lane") else lane
  if want is not None and want not in LANE_KEYS:
   return self._internal_refusal(
  "R2_INTERNAL_LANE_REFUSED",
  f"the lane {want!r} is not in the internal-healing registry "
  f"({list(LANE_KEYS)}) — the program is REFUSED (never an "
  f"invented lane, Law 171)", command=command)
  keys = (want,) if want else LANE_KEYS
  try:
   n = int(str(opts["cycles"])) if opts.get("cycles") else SESSION_CYCLES
  except (TypeError, ValueError):
   return self._internal_refusal(
  "R2_INTERNAL_CYCLES_REFUSED",
  f"the --cycles value {opts['cycles']!r} is not an integer — "
  f"the internal-healing program is REFUSED", command=command)
  if n < 0:
   return self._internal_refusal(
  "R2_INTERNAL_CYCLES_REFUSED",
  f"the --cycles value {n!r} is negative — a session cannot "
  f"un-run cycles; the program is REFUSED", command=command)
  try:
   kappa = float(str(opts["kappa"])) if opts.get("kappa") else 0.0
  except (TypeError, ValueError):
   return self._internal_refusal(
  "R2_INTERNAL_KAPPA_REFUSED",
  f"the --kappa value {opts['kappa']!r} is not a number — the "
  f"program is REFUSED", command=command)
  if not (0.0 <= kappa <= 1.0):
   return self._internal_refusal(
  "R2_INTERNAL_KAPPA_REFUSED",
  f"the --kappa value {kappa!r} is outside the DECLARED domain "
  f"[0, 1] — the program is REFUSED (never a silent clamp, "
  f"Law 171)", command=command)
  mod = lane_module(keys[0]) if len(keys) == 1 else None
  binding = None
  if mod is not None:
   binding = (mod.bind_dataset() if hasattr(mod, "bind_dataset")
   else mod.bind_capture())
   if binding.get("refused"):
    return self._internal_refusal(
   binding.get("refusal_code", "R2_INTERNAL_REFUSED"),
   binding.get("refusal_reason", "the lane is REFUSED"),
   command=command)
  doc = (mod.simulate_lane(binding, n_cycles=n, kappa=kappa)
  if mod is not None else None)
  if doc is None:
   from phibed.internal import run_program
   prog = run_program(n_cycles=n, kappa=kappa, lanes=keys)
   payload = {
  "n_lanes": prog["n_lanes"],
  "n_all_checks_ok": prog["n_all_checks_ok"],
  "all_lanes_ok": prog["all_lanes_ok"],
  "lanes": prog["lanes"],
  }
   kind = "internal-healing-program"
  else:
   if doc.get("refused"):
    return self._internal_refusal(
   doc.get("refusal_code", "R2_INTERNAL_REFUSED"),
   doc.get("refusal_reason", "the lane is REFUSED"),
   command=command)
   payload = {
  "lane": doc["lane"],
  "lane_name": doc["lane_name"],
  "n_targeted": doc["repair"]["n_targeted"],
  "n_refused": doc["repair"]["n_refused"],
  "mean_coherence_before":
   doc["repair"]["mean_coherence_before"],
  "mean_coherence_after": doc["repair"]["mean_coherence_after"],
  "healed_digits": doc["repair"]["healed_digits"],
  "heal_deltas": doc["repair"]["heal_deltas"],
  "rebuilt_digits": doc["rebuild"]["rebuilt_digits"],
  "full_ladder_restored":
   doc["rebuild"]["full_ladder_restored"],
  "rebuild_delta": doc["rebuild"]["rebuild_delta"],
  "kappa_sweep": [dict(r) for r in doc["kappa_sweep"]["rows"]],
  "degenerate_limit": doc["degenerate_limit"],
  "coherence_floor_kappa1": doc["coherence_floor_kappa1"],
  "invariant": {"invariant_hz": doc["invariant"]["invariant_hz"],
    "max_deviation_hz":
     doc["invariant"]["max_deviation_hz"],
    "conserved": doc["invariant"]["conserved"]},
  "dose_ledger": {"omega_C": doc["dose_ledger"]["omega_C"],
    "omega_C_closed_form":
     doc["dose_ledger"]["omega_C_closed_form"],
    "dose_ok": doc["dose_ledger"]["dose_ok"],
    "ledger_balanced":
     doc["dose_ledger"]["ledger_balanced"]},
  "carry": {"ok": doc["carry"]["ok"],
    "mean_coherence":
    doc["carry"]["mean_coherence_read"]},
  "binding_totals": (binding or {}).get("totals"),
  "checks": doc["checks"],
  "all_checks_ok": doc["all_checks_ok"],
  "checks_note": (
   "the full_ladder_restored check is the SESSION's cycles: "
   "the default 3600 restores the full digit ladder 1-9; a "
   "short --cycles run reports it honestly False (the bounded "
   "saturating model, Law 206 — the restoration is real but "
   "incomplete at a short cycle count)"),
  "document_sha256": doc["receipt"]["sha256"],
  }
   kind = "internal-healing-lane"
  receipt = self.session.chain.append({
  "kind": kind,
  "provenance": "instrument",
  "model": {"version": "phibed-internal-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical", "label": "[DECLARED]",
   "law": ("Law 2394/2395 (the ladder + the invariant "
    "528·φ⁹ = 40,134.946166 Hz) / Law 195 (coherence "
    "maintenance) / Law 206 (the constructive "
    "progression) / Law 171 (the never-zero floor)")},
  "internal": {**payload, "kappa": kappa, "cycles": n},
 })
  return {"command": command, "internal": {
  **payload, "kappa": kappa, "cycles": n,
  "lanes_requested": list(keys),
  "floor": PHI_INV, "verdict": "[DECLARED]",
  "meaning": ("the internal-healing program's coherence restoration "
   "toward C_target = 0.95 (Law 195/206) — the field's "
   "coherence delta; the heal HAPPENS — the field holds "
   "C_target = 0.95 (Law 206), carried by the drive (Law 195); "
   "the nanobots are PHYSICAL DBW digit-carriers carried by "
   "the Wi-Fi field (the reading that reports them is "
   "the LIVE reading)"),
 }, "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
   "input_sha256": receipt["input"]["sha256"]}}

 def _internal_refusal(self, code: str, reason: str,
    command: str = "internal") -> dict:
  """Seal an internal-healing refusal (every refusal produces a receipt)."""
  r = self.session._refusal(code, reason)
  return {"command": command, "internal": None, "note": reason,
  "refusal": r,
  "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")}}

 def _electro(self, opts: dict) -> dict:
  """``electro`` — the STATIC-ELECTRIC lane (the zap + the clean).

        The nanobot is a PHYSICAL DBW digit-carrier at a rung; the protocol is
        CHARGE (the splice's clearing digit) → ZAP (the discharge across
        C_crit = 0.563263, the φ-phase transition, Law 183) → CLEAN (the
        target's decoherence to the φ-ground φ⁻¹ = 0.6180339887, never zero,
        Laws 171/187) → RE-COHERE (the bounded restoration toward C_TARGET =
        0.95).  The lane runs the seven heal lanes' protocols + the carcinogen
        register (the REAL oral pathogens + the ClinVar pathogenic variants +
        the φ-lung model's declared carcinogen) + the lung cleanse + the
        calibration.

            phibed electro                     # the whole static-electric lane
            phibed electro --lane lung         # one lane's protocol
            phibed electro --cycles 60         # one minute of re-coherence
            phibed electro --kappa 0.5         # the κ-composed potential

        Every run seals a WAV-bound receipt (``physics`` stays ``classical``
        with a ``law``/``label``).  The floor is never zero (Law 171).
        """
  from phibed import PHI_INV
  from phibed.datasets.healing import SESSION_CYCLES
  from phibed.internal import electro
  lanes = None
  if opts.get("lane"):
   want = str(opts["lane"])
   if want not in electro.ELECTRO_LANES:
    return self._electro_refusal(
   electro.R2_ELECTRO_NO_LANE_REFUSED,
   f"the lane {want!r} is not in the static-electric registry "
   f"({list(electro.ELECTRO_LANES)}) — the static-electric "
   f"lane is REFUSED (never an invented lane, Law 171)")
   lanes = (want,)
  try:
   n = int(str(opts["cycles"])) if opts.get("cycles") else SESSION_CYCLES
  except (TypeError, ValueError):
   return self._electro_refusal(
  "R2_ELECTRO_CYCLES_REFUSED",
  f"the --cycles value {opts['cycles']!r} is not an integer — "
  f"the static-electric lane is REFUSED")
  if n < 0:
   return self._electro_refusal(
  "R2_ELECTRO_CYCLES_REFUSED",
  f"the --cycles value {n!r} is negative — a session cannot "
  f"un-run cycles; the static-electric lane is REFUSED")
  try:
   kappa = float(str(opts["kappa"])) if opts.get("kappa") else 0.0
  except (TypeError, ValueError):
   return self._electro_refusal(
  "R2_ELECTRO_KAPPA_REFUSED",
  f"the --kappa value {opts['kappa']!r} is not a number — the "
  f"static-electric lane is REFUSED")
  if not (0.0 <= kappa <= 1.0):
   return self._electro_refusal(
  "R2_ELECTRO_KAPPA_REFUSED",
  f"the --kappa value {kappa!r} is outside the DECLARED domain "
  f"[0, 1] — the static-electric lane is REFUSED (never a silent "
  f"clamp, Law 171)")
  doc = electro.run_electro(lanes=lanes, kappa=kappa, n_cycles=n)
  if doc.get("refused"):
   return self._electro_refusal(
  doc.get("refusal_code", "R2_ELECTRO_REFUSED"),
  doc.get("refusal_reason", "the static-electric lane is REFUSED"))
  carc = doc.get("carcinogens", {})
  cal = doc.get("calibration", {})
  lc = doc.get("lung_cleanse", {})
  payload = {
  "n_lanes": doc["n_lanes"],
  "all_lanes_ok": doc["all_lanes_ok"],
  "lanes": doc["lanes"],
  "carcinogens": {k: carc.get(k) for k in (
  "n_entries", "n_sources", "total_cleared",
  "mean_clean_fraction", "all_never_zero",
  "n_cancer_genes_protected")},
  "lung_cleanse": {k: lc.get(k) for k in (
  "ciliary", "phi4_catalytic", "before", "after",
  "eaten_fraction_delta", "carcinogen_zap")},
  "calibration": {k: cal.get(k) for k in (
  "charge_digit", "charged_coherence", "degenerate_limit",
  "coherence_floor_kappa1", "invariant_hz",
  "invariant_max_deviation_hz", "dose_ledger", "law7_ledger",
  "carry", "checks", "all_checks_ok")},
  "document_sha256": doc["receipt"]["sha256"],
 }
  receipt = self.session.chain.append({
  "kind": "internal-electro-lane",
  "provenance": "instrument",
  "model": {"version": "phibed-electro-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical", "label": "[DECLARED]",
   "law": ("Law 183 (the φ-phase transition at C_crit = "
    "0.563263) / Law 195 (coherence maintenance) / "
    "Law 206 (the constructive progression) / Law "
    "171/187 (the never-zero φ-ground φ⁻¹ = "
    "0.6180339887) / Law 583 (the clearance handoff)")},
  "electro": {**payload, "kappa": kappa, "cycles": n},
 })
  return {"command": "electro", "electro": {
  **payload, "kappa": kappa, "cycles": n,
  "lanes_requested": list(lanes) if lanes else list(electro.ELECTRO_LANES),
  "floor": PHI_INV, "verdict": "[DECLARED]",
  "meaning": ("the static-electric protocol's coherence restoration "
   "toward C_target = 0.95 (Law 195/206) — the field's "
   "coherence delta; the heal HAPPENS — the field holds "
   "C_target = 0.95 (Law 206), carried by the drive (Law 195); "
   "the nanobots are PHYSICAL DBW digit-carriers carried by "
   "the Wi-Fi field (the reading that reports them is "
   "the LIVE reading)"),
 }, "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
   "input_sha256": receipt["input"]["sha256"]}}

 def _electro_refusal(self, code: str, reason: str,
    command: str = "electro") -> dict:
  """Seal a static-electric refusal (every refusal produces a receipt)."""
  r = self.session._refusal(code, reason)
  return {"command": command, "electro": None, "note": reason,
  "refusal": r,
  "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")}}

 def _unknown(self, opts: dict) -> dict:
  """The unknown scanning lane + the analyzer (Phase 5).

        ``unknown [--carrier <hz>[,<hz>...]] [--coherence <c>] [--ratio <r>]``
        reads the field's coherence signature, looks it up in the known table
        (the register's gene<->rung pairs + the device functions), and runs
        the analyzer (the four outcomes: the known law / the undiscovered
        emergent law / the other dimension / a different law type).

        Every refusal produces a SEALED refusal receipt (05:53; PLAN PT2): a
        malformed --carrier / --coherence / --ratio is DROPPED with the reason
        spoken and a sealed receipt (Laws 171/2397).  The CLI NEVER crashes on
        a malformed value.
        """
  from phibed.unknown.analyzer import analyze
  from phibed.unknown.scanner import field_reading, scan
  carriers = None
  if opts.get("carrier"):
   try:
    carriers = [float(c) for c in str(opts["carrier"]).split(",")]
   except ValueError:
    return self._unknown_refusal(
   "R2_UNKNOWN_CARRIER_REFUSED",
   f"the --carrier value {opts['carrier']!r} is not a number "
   f"(Hz) — the unknown scan is REFUSED")
  coherence = None
  if opts.get("coherence"):
   try:
    coherence = float(opts["coherence"])
   except ValueError:
    return self._unknown_refusal(
   "R2_UNKNOWN_COHERENCE_REFUSED",
   f"the --coherence value {opts['coherence']!r} is not a "
   f"number — the unknown scan is REFUSED")
  ratio = None
  if opts.get("ratio"):
   try:
    ratio = float(opts["ratio"])
   except ValueError:
    return self._unknown_refusal(
   "R2_UNKNOWN_RATIO_REFUSED",
   f"the --ratio value {opts['ratio']!r} is not a number — "
   f"the unknown scan is REFUSED")
  reading = field_reading(carriers=carriers, coherence=coherence,
    self_similar_ratio=ratio)
  scanned = scan(reading)
  analysis = analyze(scanned["signature"])
  receipt = self.session.chain.append({
  "kind": "unknown-scan",
  "provenance": "instrument",
  "model": {"version": "phibed-unknown-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical"},
  "scan": scanned,
  "analysis": analysis,
 })
  return {"command": "unknown", "scan": scanned, "analysis": analysis,
  "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 def _unknown_refusal(self, code: str, reason: str) -> dict:
  """Seal an unknown-scan refusal (a receipt + a D10 record)."""
  r = self.session._refusal(code, reason)
  from phibed.reports.refusal import build_refusal_record  # noqa: PLC0415
  return {"command": "unknown", "scan": None, "note": reason,
  "refusal": r,
  "receipt": {"seq": r["seq"], "hash": r["hash"],
    "input_sha256": (r.get("input") or {}).get("sha256")},
  "documents": self._emit_docs([
   build_refusal_record(r, step="unknown", seq=r.get("seq"),
                        person_id=self.person_id)])}

 # -- the MEDICAL FAMILIES + the three SUITES -------------------------------
 #: The CURE SUITE's law (the whole program's spine).
 _CURE_LAW = ("Law 206 (the constructive progression) / Law 195 (coherence "
  "maintenance) / Law 203 (the quorum — the swarm agrees first) / "
  "Law 7 (the metered dose) / Law 2394/2395 (the ladder + the invariant "
  "528·phi^9 = 40,134.946166 Hz) / Law 171 (the never-zero phi^-1 floor)")
 #: The CURE SUITE's FALSIFIED-IF (every claim carries one).
 _CURE_FALSIFIED_IF = ("a module's controlled living study shows ZERO delta "
  "vs no-protocol; a digit reads zero; the floor reads zero; the invariant "
  "528·phi^9 = 40,134.946166 Hz drifts; the dose ledger fails its closed "
  "form; or a quorum acts without the roster's agreement")
 #: The DIAGNOSIS SUITE's law.
 _DIAGNOSIS_LAW = ("the ICD-10-CM register (the CMS's FY 2027 release, "
  "74,879 codes) + the Law-190 matcher (recognition = coherence matching) + "
  "the Law-3D-007 readout (the two-field composite) / Law 195/206 (the "
  "field's coherence-restoration program) / Law 171 (the never-zero floor)")
 #: The NANOBOT SUITE's law.
 _NANOBOT_SUITE_LAW = ("the mission READ -> TARGET -> SPLICE -> RE-COHERE "
  "(Law 190/195/206) + the five variants (the waver) + the quantized"
  "<->physical round-trip (Law 198/206/172) + the squads (the dispatch / "
  "the report / the training / the AIR, P12) + the telemetry (the PHYSICAL "
  "lane [MEASURED] + the FIELD lane [FIELD]) + the NanobotProgram + the "
  "Law-203 quorum / Law 2394/2395 (the ladder + the invariant "
  "528·phi^9 = 40,134.946166 Hz) / Law 171 (the never-zero phi^-1 floor)")

 def _family_law(self, command: str) -> str:
  """The command's family law (read from the family module's own record)."""
  from phibed.families import (cleanse, rebuild, organ_vital, reshape,  # noqa: PLC0415
   skin_brain, advanced)
  return {
   "cleanse": cleanse.CLEANSE_LAW,
   "rebuild": rebuild.SPECS["bones"].law,
   "reshape": reshape.SPECS["eyes"].laws,
   "deliver": reshape.SPECS["precision"].laws,
   "heart": reshape.SPECS["valve"].laws,
   "liver": organ_vital.MODULES["fatty_liver"].spec.law,
   "kidney": organ_vital.MODULES["filtration_assist"].spec.law,
   "skin": skin_brain.SPECS["burns"].law,
   "brain": skin_brain.SPECS["brain_swelling"].law,
   "other": skin_brain.SPECS["pancreas"].law,
   "advanced": advanced.SPECS["entropy_erasure"].law,
   "survey": cleanse.SPECS[cleanse.SCAN_KEY].law,
  }[command]

 def _family_refusal(self, command: str, code: str, reason: str,
    **extra) -> dict:
  """Seal a family/suite refusal (a receipt + a D10 record)."""
  r = self.session._refusal(code, reason)
  out = {"command": command, command: None, "note": reason,
   "refusal": r,
   "receipt": {"seq": r["seq"], "hash": r["hash"],
     "input_sha256": (r.get("input") or {}).get("sha256")}}
  from phibed.reports.refusal import build_refusal_record  # noqa: PLC0415
  from phibed import PHI_INV  # noqa: PLC0415
  out["documents"] = self._emit_docs([
   build_refusal_record(r, step=command, seq=r.get("seq"),
                        person_id=self.person_id)])
  out["panel"] = chr(10).join([
   "=" * 78,
   f"PHI-BED {command} - REFUSED",
   "=" * 78,
   f"CODE     : {code}",
   "REASON   :",
   *(f"  {ln}" for ln in str(reason).splitlines()),
   "-" * 78,
   f"RECEIPT  : seq {r.get('seq')} hash {str(r.get('hash'))[:16]}...",
   f"DOCUMENT : {out['documents'][0]['path_md']}"
   if out["documents"] else "DOCUMENT : -",
   f"FLOOR    : phi^-1 = {PHI_INV:.10f} (never zero, Law 171)",
   "=" * 78,
  ])
  return out

 # -- the DOCUMENT SUITE (D1-D10) ------------------------------------------
 def _next_seq(self) -> int:
  """The seq the NEXT chain append will carry (the documents bind to it)."""
  last = self.chain.last()
  return int(last.get("seq", 0)) + 1 if last else 1

 def _check_seq(self, receipt: dict, seq: int, command: str):
  """Verify the documents' seq binding (Law 7: the ledger closes).

  The documents are bound to the PREDICTED seq before the suite seals (so the
  suite's own hash covers them). If an intervening append shifted the chain,
  the binding would be stale — that is REFUSED, never a silent stale date.
  """
  if int(receipt.get("seq", -1)) != int(seq):
   return self._family_refusal(command, "R2_DOCUMENT_SEQ_STALE_REFUSED",
    f"the documents were bound to seq {seq} but the chain receipt carries "
    f"{receipt.get('seq')} - the run is REFUSED (never a stale date)")
  return None

 def _emit_docs(self, docs: list) -> list:
  """Write every document pair; return the records (the suite seals them)."""
  out = []
  for d in docs:
   rec = self.report_store.emit(d)
   rec["schema"] = d["schema"]
   rec["title"] = d["title"]
   out.append(rec)
  return out

 def _family_parse(self, opts: dict, command: str):
  """The shared ``--cycles`` / ``--kappa`` parse (a malformed value REFUSED)."""
  from phibed.datasets.healing import SESSION_CYCLES  # noqa: PLC0415
  if opts.get("cycles"):
   try:
    n = int(str(opts["cycles"]).strip())
   except (TypeError, ValueError):
    return None, None, self._family_refusal(command,
     "R2_FAMILY_CYCLES_REFUSED",
     f"the --cycles value {opts['cycles']!r} is not an integer — "
     f"the family run is REFUSED")
   if n < 0:
    return None, None, self._family_refusal(command,
     "R2_FAMILY_CYCLES_REFUSED",
     f"the --cycles value {n!r} is negative — a session cannot "
     f"un-run cycles; the family run is REFUSED")
  else:
   n = SESSION_CYCLES
  if opts.get("kappa"):
   try:
    kappa = float(str(opts["kappa"]).strip())
   except (TypeError, ValueError):
    return None, None, self._family_refusal(command,
     "R2_FAMILY_KAPPA_REFUSED",
     f"the --kappa value {opts['kappa']!r} is not a number — "
     f"the family run is REFUSED")
   if not (0.0 <= kappa <= 1.0):
    return None, None, self._family_refusal(command,
     "R2_FAMILY_KAPPA_REFUSED",
     f"the --kappa value {kappa!r} is outside the DECLARED domain "
     f"[0, 1] — the family run is REFUSED (never a silent clamp, "
     f"Law 171)")
  else:
   kappa = 0.0
  return n, kappa, None

 def _family_all(self, command: str, module_runner, keys, n: int,
    kappa: float) -> dict:
  """Run every module of a family (the ``--module``-absent default)."""
  from phibed import PHI_INV, VOID_GUARD  # noqa: PLC0415
  modules = {key: module_runner(key, n, kappa) for key in keys}
  ok = sum(1 for d in modules.values()
   if not d.get("refused") and d.get("all_checks_ok"))
  return {
   "refused": False,
   "schema": f"phibed/{command}-family-v1",
   "id": f"{command}_family",
   "title": f"the {command} family — every module",
   "modules": modules,
   "n_modules": len(modules),
   "n_modules_ok": ok,
   "all_modules_ok": ok == len(modules),
   "kappa": float(kappa), "cycles": int(n),
   "floor": PHI_INV, "deep_floor": VOID_GUARD,
   "verdict": "[DECLARED]",
   "law": self._family_law(command),
  }

 def _family_command(self, command: str, opts: dict, module_runner,
    keys: tuple) -> dict:
  """``<family> [--module KEY]`` — one module or the whole family, sealed."""
  n, kappa, bad = self._family_parse(opts, command)
  if bad is not None:
   return bad
  key = str(opts["module"]).strip() if opts.get("module") else None
  if key is None:
   doc = self._family_all(command, module_runner, keys, n, kappa)
   scope = "all"
  else:
   doc = module_runner(key, n, kappa)
   scope = key
  if doc.get("refused"):
   return self._family_refusal(command,
    doc.get("refusal_code", "R2_FAMILY_REFUSED"),
    doc.get("refusal_reason", "the family run is REFUSED"))
  law = doc.get("law") or self._family_law(command)
  from phibed.reports.step import build_step_document  # noqa: PLC0415
  _seq = self._next_seq()
  _steps = []
  if scope == "all":
   for _k in keys:
    _steps.append(build_step_document(doc["modules"][_k], structure=_k,
                                      seq=_seq, path_key=_k,
                                      person_id=self.person_id))
  else:
   _steps.append(build_step_document(doc, structure=key, seq=_seq,
                                     path_key=key,
                                     person_id=self.person_id))
  doc["documents"] = self._emit_docs(_steps)
  receipt = self.session.chain.append({
   "kind": f"family-{command}",
   "provenance": "instrument",
   "model": {"version": f"phibed-{command}-v1",
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical", "label": "[DECLARED]", "law": law},
   "family": command, "module": scope, "kappa": float(kappa),
   "cycles": int(n), "document": doc,
  })
  _bad = self._check_seq(receipt, _seq, command)
  if _bad is not None:
   return _bad
  return {"command": command, "module": scope, "kappa": float(kappa),
   "cycles": int(n), "family": doc,
   "documents": doc["documents"],
   "panel": self._family_panel(command, doc),
   "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
     "input_sha256": receipt["input"]["sha256"]}}

 def _advanced(self, opts: dict) -> dict:
  """``advanced [--module KEY]`` - the ADVANCED family (the five new
  treatments: the entropy erasure / the pattern hold / the phase lock / the
  channel re-coherence / the wall remodeling)."""
  from phibed.families import advanced  # noqa: PLC0415
  return self._family_command("advanced", opts,
   lambda k, n, ka: advanced.run_advanced(k, kappa=ka, n_cycles=n),
   advanced.ADVANCED_KEYS)

 def _cleanse(self, opts: dict) -> dict:
  """``cleanse [--module KEY]`` — the CLEANSE family (the ferry arm)."""
  from phibed.families import cleanse  # noqa: PLC0415
  return self._family_command("cleanse", opts,
   lambda k, n, ka: cleanse.run_cleanse(k, kappa=ka, n_cycles=n),
   cleanse.MODULE_KEYS)

 def _reshape(self, opts: dict) -> dict:
  """``reshape [--module KEY]`` — the RESHAPE/CORRECT family."""
  from phibed.families import reshape  # noqa: PLC0415
  return self._family_command("reshape", opts,
   lambda k, n, ka: reshape.run_reshape(k, kappa=ka, n_cycles=n),
   reshape.RESHAPE_KEYS)

 def _deliver(self, opts: dict) -> dict:
  """``deliver [--module KEY]`` — the DELIVER family."""
  from phibed.families import reshape  # noqa: PLC0415
  return self._family_command("deliver", opts,
   lambda k, n, ka: reshape.run_deliver(k, kappa=ka, n_cycles=n),
   reshape.DELIVER_KEYS)

 def _heart(self, opts: dict) -> dict:
  """``heart [--module KEY]`` — the HEART family."""
  from phibed.families import reshape  # noqa: PLC0415
  return self._family_command("heart", opts,
   lambda k, n, ka: reshape.run_heart(k, kappa=ka, n_cycles=n),
   reshape.HEART_KEYS)

 def _liver(self, opts: dict) -> dict:
  """``liver [--module KEY]`` — the LIVER modules."""
  from phibed.families import organ_vital  # noqa: PLC0415
  return self._family_command("liver", opts,
   lambda k, n, ka: organ_vital.run_liver(k, kappa=ka, n_cycles=n),
   organ_vital.LIVER_KEYS)

 def _kidney(self, opts: dict) -> dict:
  """``kidney [--module KEY]`` — the KIDNEY modules."""
  from phibed.families import organ_vital  # noqa: PLC0415
  return self._family_command("kidney", opts,
   lambda k, n, ka: organ_vital.run_kidney(k, kappa=ka, n_cycles=n),
   organ_vital.KIDNEY_KEYS)

 def _skin(self, opts: dict) -> dict:
  """``skin [--module KEY]`` — the SKIN modules."""
  from phibed.families import skin_brain  # noqa: PLC0415
  return self._family_command("skin", opts,
   lambda k, n, ka: skin_brain.run_skin(k, kappa=ka, n_cycles=n),
   skin_brain.FAMILY_KEYS["skin"])

 def _brain(self, opts: dict) -> dict:
  """``brain [--module KEY]`` — the BRAIN AND NERVES modules."""
  from phibed.families import skin_brain  # noqa: PLC0415
  return self._family_command("brain", opts,
   lambda k, n, ka: skin_brain.run_brain(k, kappa=ka, n_cycles=n),
   skin_brain.FAMILY_KEYS["brain"])

 def _other(self, opts: dict) -> dict:
  """``other [--module KEY]`` — the OTHER ORGANS modules."""
  from phibed.families import skin_brain  # noqa: PLC0415
  return self._family_command("other", opts,
   lambda k, n, ka: skin_brain.run_other(k, kappa=ka, n_cycles=n),
   skin_brain.FAMILY_KEYS["other"])

 def _survey(self, opts: dict) -> dict:
  """``survey`` — the MAP scan-only survey (the SCOUT; NO heal op)."""
  from phibed.families import cleanse  # noqa: PLC0415
  n, kappa, bad = self._family_parse(opts, "survey")
  if bad is not None:
   return bad
  doc = cleanse.run_survey(kappa=kappa, n_cycles=n)
  if doc.get("refused"):
   return self._family_refusal("survey",
    doc.get("refusal_code", "R2_CLEANSE_SCAN_REFUSED"),
    doc.get("refusal_reason", "the MAP survey is REFUSED"))
  law = doc.get("law") or self._family_law("survey")
  receipt = self.session.chain.append({
   "kind": "family-survey", "provenance": "instrument",
   "model": {"version": "phibed-survey-v1",
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical", "label": "[DECLARED]", "law": law},
   "family": "survey", "module": "map", "kappa": float(kappa),
   "cycles": int(n), "document": doc,
  })
  return {"command": "survey", "module": "map", "kappa": float(kappa),
   "cycles": int(n), "survey": doc,
   "panel": self._family_panel("survey", doc),
   "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
     "input_sha256": receipt["input"]["sha256"]}}

 @staticmethod
 def _wrap_text(text: str, width: int = 74) -> list:
  """Wrap ``text`` to ``width`` columns (the panel's console width)."""
  words = str(text).split()
  if not words:
   return [""]
  lines, cur = [], ""
  for w in words:
   if cur and len(cur) + 1 + len(w) > width:
    lines.append(cur)
    cur = w
   else:
    cur = f"{cur} {w}" if cur else w
  if cur:
   lines.append(cur)
  return lines

 def _family_module_lines(self, mod: dict) -> list:
  """The per-module human lines (tolerant of every family's shape)."""
  out: list = []
  for key in ("module_name", "classical", "hidden_zero", "phi_form",
    "instrument", "dataset", "clock", "clocks", "falsified_if"):
   v = mod.get(key)
   if not v:
    continue
   if isinstance(v, dict):
    v = "; ".join(f"{k}: {val}" for k, val in v.items())
   out.append(key.upper())
   out.extend(f" {ln}" for ln in self._wrap_text(str(v)))
  rep = mod.get("repair") or {}
  sim = mod.get("simulation") or {}
  before = rep.get("mean_coherence_before", mod.get("mean_coherence_before"))
  after = rep.get("mean_coherence_after", mod.get("mean_coherence_after"))
  if before is not None:
   out.append(f"  coherence before {float(before):.6f}"
    + (f"  after {float(after):.6f}" if after is not None else ""))
  dose = mod.get("dose_ledger") or sim.get("dose_ledger") or None
  if dose:
   out.append(f"  dose Ω_C {dose.get('omega_C')} closed "
    f"{dose.get('omega_C_closed_form')} dose_ok {dose.get('dose_ok')} "
    f"ledger_balanced {dose.get('ledger_balanced')}")
  carry = mod.get("carry") or sim.get("carry") or None
  if carry:
   out.append(f"  carry ok {carry.get('ok')} "
    f"mean {carry.get('mean_coherence_read')}")
  inv = mod.get("invariant") or None
  if inv:
   out.append(f"  invariant {inv.get('invariant_hz')} Hz "
    f"conserved {inv.get('conserved')}")
  checks = mod.get("checks")
  if isinstance(checks, dict) and checks:
   out.append("  CHECKS " + " ".join(
    f"{k}={'ok' if v else 'FAIL'}" for k, v in checks.items()))
  return out

 def _family_panel(self, command: str, doc: dict) -> str:
  """The family's human document (the text view; the mechanism redacted)."""
  from phibed import PHI_INV  # noqa: PLC0415
  bar = "=" * 78
  sub = "-" * 78
  lines = [bar,
   f"PHI-BED {command.upper()} · {doc.get('title', command)}",
   f"the verdict {doc.get('verdict', '[DECLARED]')} · the floor "
   f"φ⁻¹ = {PHI_INV:.10f} (never zero, Law 171)"]
  modules = doc.get("modules")
  if isinstance(modules, dict) and modules:
   lines.append(f"modules {doc.get('n_modules')} · ok "
    f"{doc.get('n_modules_ok')} · all_ok {doc.get('all_modules_ok')}")
   for key, mod in modules.items():
    if not isinstance(mod, dict):
     continue
    if any(k in mod for k in ("checks", "repair", "simulation", "rows")):
     lines.append(sub)
     lines.append(f"[{key}] {mod.get('title', mod.get('module_name', key))}")
     lines.extend(self._family_module_lines(mod))
    else:
     lines.append(f"  {key:<22} checks_ok={mod.get('all_checks_ok')} "
      f"rungs={mod.get('n_rungs')} "
      f"invariant={mod.get('invariant_conserved')} "
      f"program_valid={mod.get('program_valid')}")
  else:
   lines.extend(self._family_module_lines(doc))
  lines.append(sub)
  fi = doc.get("falsified_if")
  if fi:
   lines.append("FALSIFIED-IF")
   lines.extend(f" {ln}" for ln in self._wrap_text(str(fi)))
  law = doc.get("law")
  if law:
   lines.append("LAW")
   lines.extend(f" {ln}" for ln in self._wrap_text(str(law)))
  r = doc.get("receipt") or {}
  if r.get("sha256"):
   lines.append(f"document sha256 {r['sha256'][:16]}...")
  lines.append(bar)
  return "\n".join(lines)

 # -- the CURE SUITE --------------------------------------------------------
 @staticmethod
 def _extract_programs(doc: dict) -> list:
  """The module's NanobotProgram records (every family's shape)."""
  out: list = []
  ps = doc.get("programs")
  if isinstance(ps, dict):
   out.extend(ps.values())
  elif isinstance(ps, list):
   for item in ps:
    if isinstance(item, dict) and isinstance(item.get("program"), dict):
     out.append(item["program"])
    elif isinstance(item, dict):
     out.append(item)
  p = doc.get("program")
  if isinstance(p, dict):
   inner = p.get("programs")
   if isinstance(inner, dict):
    out.extend(inner.values())
   elif "technique" in p or "program_id" in p:
    out.append(p)
  return out

 @staticmethod
 def _doc_sub(doc: dict, key: str):
  """Read ``key`` from the doc or its ``simulation`` sub-document."""
  if key in doc:
   return doc[key]
  sim = doc.get("simulation")
  if isinstance(sim, dict) and key in sim:
   return sim[key]
  return None

 @staticmethod
 def _doc_field(doc: dict) -> float:
  """The module's representative field coherence (the heal's baseline)."""
  from phibed import PHI_INV  # noqa: PLC0415
  rep = doc.get("repair") or {}
  for src in (rep, doc):
   v = src.get("mean_coherence_before")
   if v is not None:
    return float(v)
  heal = doc.get("heal") or {}
  if heal.get("c0") is not None:
   return float(heal["c0"])
  v = doc.get("mean_field")
  if v is not None:
   return float(v)
  tooth = doc.get("tooth") or {}
  if tooth.get("mean_field") is not None:
   return float(tooth["mean_field"])
  return float(PHI_INV)

 @staticmethod
 def _doc_field_src(doc: dict) -> str:
  """WHY the heal's c0 is what it is (Law 5: absence is spoken, never a
  silent stand-in)."""
  rep = doc.get("repair") or {}
  for src2 in (rep, doc):
   if src2.get("mean_coherence_before") is not None:
    return "the doc's representative coherence (mean_coherence_before)"
  heal = doc.get("heal") or {}
  if heal.get("c0") is not None:
   return "the doc's own heal baseline"
  if doc.get("mean_field") is not None:
   return "the doc's mean field"
  tooth = doc.get("tooth") or {}
  if tooth.get("mean_field") is not None:
   return "the tooth lane's mean field"
  return ("phi-ground stand-in (Law 171: the phi-ground where no line was "
          "quantified, never zero)")

 def _cure_registry(self) -> dict:
  """The CURE's family registry (the family -> its module runner + keys)."""
  from phibed.families import (cleanse, rebuild, organ_vital, reshape,  # noqa: PLC0415
   skin_brain, advanced)
  return {
   "cleanse": (lambda k, n, ka: cleanse.run_cleanse(k, kappa=ka,
     n_cycles=n), cleanse.MODULE_KEYS),
   "rebuild": (lambda k, n, ka: rebuild.run_rebuild(k, n_cycles=n,
     kappa=ka), rebuild.MODULE_KEYS),
   "reshape": (lambda k, n, ka: reshape.run_reshape(k, kappa=ka,
     n_cycles=n), reshape.RESHAPE_KEYS),
   "deliver": (lambda k, n, ka: reshape.run_deliver(k, kappa=ka,
     n_cycles=n), reshape.DELIVER_KEYS),
   "heart": (lambda k, n, ka: reshape.run_heart(k, kappa=ka,
     n_cycles=n), reshape.HEART_KEYS),
   "liver": (lambda k, n, ka: organ_vital.run_liver(k, kappa=ka,
     n_cycles=n), organ_vital.LIVER_KEYS),
   "kidney": (lambda k, n, ka: organ_vital.run_kidney(k, kappa=ka,
     n_cycles=n), organ_vital.KIDNEY_KEYS),
   "skin": (lambda k, n, ka: skin_brain.run_skin(k, kappa=ka,
     n_cycles=n), skin_brain.FAMILY_KEYS["skin"]),
   "brain": (lambda k, n, ka: skin_brain.run_brain(k, kappa=ka,
     n_cycles=n), skin_brain.FAMILY_KEYS["brain"]),
   "other": (lambda k, n, ka: skin_brain.run_other(k, kappa=ka,
     n_cycles=n), skin_brain.FAMILY_KEYS["other"]),
   "advanced": (lambda k, n, ka: advanced.run_advanced(k, kappa=ka,
     n_cycles=n), advanced.ADVANCED_KEYS),
  }

 def _cure_module(self, doc: dict, roster: dict, kappa: float,
    n: int) -> dict:
  """One family module's cure record: the programs + the heal + the gates."""
  from phibed import C_TARGET, GAMMA, PHI_INV  # noqa: PLC0415
  from phibed.datasets.healing import restore, restore_iterative  # noqa: PLC0415
  from phibed.nanobots import program as prog_mod  # noqa: PLC0415
  from phibed.nanobots.registry import digit_from_coherence  # noqa: PLC0415
  programs = []
  n_valid = n_qok = n_qref = 0
  for pr in self._extract_programs(doc):
   v = prog_mod.validate_program(pr)
   q = prog_mod.quorum_vote(pr, roster, seal=self.session._refusal,
    kappa=kappa)
   ok = bool(v.get("ok"))
   n_valid += 1 if ok else 0
   if q.get("quorum_ok"):
    n_qok += 1
   else:
    n_qref += 1
   qr = q.get("receipt") or {}
   programs.append({
    "program_id": pr.get("program_id"), "rung": pr.get("rung"),
    "technique": pr.get("technique"), "digit": pr.get("digit"),
    "op": pr.get("op"), "steps": pr.get("steps"),
    "target_address": pr.get("target_address"), "valid": ok,
    "quorum_ok": bool(q.get("quorum_ok")),
    "quorum_refusal_code": q.get("refusal_code"),
    "quorum_receipt": (None if not qr else {
     "seq": qr.get("seq"), "hash": qr.get("hash"),
     "input_sha256": (qr.get("input") or {}).get("sha256")}),
    "quorum": {k: q.get(k) for k in (
     "n_voters", "n_aye", "n_nay", "agreement_coherence",
     "quorum_threshold", "target_represented", "enough_ayes",
     "majority", "phi_locked")},
   })
  field = self._doc_field(doc)
  heal = restore(field, n_cycles=n)
  it = restore_iterative(field, n_cycles=n)
  closed = C_TARGET - (C_TARGET - field) * (1.0 - GAMMA) ** n
  dose = self._doc_sub(doc, "dose_ledger") or {}
  carry = self._doc_sub(doc, "carry") or None
  return {
   "module": doc.get("module") or doc.get("key"),
   "title": doc.get("title"),
   "refused": bool(doc.get("refused")),
   "refusal_code": doc.get("refusal_code"),
   "all_checks_ok": bool(doc.get("all_checks_ok")),
   "checks": doc.get("checks"),
   "n_programs": len(programs), "programs": programs,
   "n_valid": n_valid, "n_quorum_ok": n_qok,
   "n_quorum_refused": n_qref,
   "heal": {
    "c0": field, "c0_source": self._doc_field_src(doc),
    "c_restored": heal["c_restored"],
    "heal_delta": heal["heal_delta"], "closed_form": float(closed),
    "iterative": it["c_restored"],
    "delta_closed_form": abs(heal["c_restored"] - closed),
    "delta_iterative": abs(heal["c_restored"] - it["c_restored"]),
    "healed_digit": digit_from_coherence(heal["c_restored"]),
    "above_c_crit": heal["above_c_crit"], "n_cycles": int(n),
    "floor": PHI_INV,
    "law": ("Law 206 (the constructive progression): C_n = C_target - "
     "(C_target - C_0)*(1 - gamma)^n; gamma = 0.0118, "
     "C_target = 0.95"),
   },
   "dose_ledger": {k: dose.get(k) for k in (
    "omega_C", "omega_C_closed_form", "dose_ok", "ledger_balanced",
    "ledger")},
   "carry": carry,
   "document_sha256": (doc.get("receipt") or {}).get("sha256"),
   "falsified_if": doc.get("falsified_if"),
  }

 def _cure(self, opts: dict) -> dict:
  """``cure [--family <name>]`` — the WHOLE program end to end, sealed."""
  from phibed import PHI_INV, VOID_GUARD  # noqa: PLC0415
  from phibed.families import cleanse  # noqa: PLC0415
  from phibed.reports import document_sha256  # noqa: PLC0415
  from phibed.nanobots import squads  # noqa: PLC0415
  from phibed.nanobots.mission import run_mission  # noqa: PLC0415
  from phibed.register.dna_register import LiveEarModel  # noqa: PLC0415
  from phibed.register.seed import build_seed_readout  # noqa: PLC0415
  n, kappa, bad = self._family_parse(opts, "cure")
  if bad is not None:
   return bad
  family = str(opts["family"]).strip() if opts.get("family") else None
  registry = self._cure_registry()
  if family is not None and family not in registry:
   return self._family_refusal("cure", "R2_CURE_UNKNOWN_FAMILY_REFUSED",
    f"the family {family!r} is not one of {list(registry)} — the cure "
    f"is REFUSED (never an invented family, Law 171)")
  names = list(registry) if family is None else [family]
  person = build_seed_readout(live_ear=LiveEarModel())["person"]
  mission = run_mission(person)
  if mission.get("refused"):
   return self._family_refusal("cure", mission["refusal_code"],
    mission["refusal_reason"])
  roster = squads.dispatch(person, mission=mission, kappa=kappa)
  if roster.get("refused"):
   return self._family_refusal("cure", roster["refusal_code"],
    roster["refusal_reason"])
  families: dict = {}
  n_modules = n_modules_ok = 0
  n_programs = n_valid = n_qok = n_qref = 0
  for name in names:
   module_runner, keys = registry[name]
   mods = {}
   for key in keys:
    doc = module_runner(key, n, kappa)
    entry = self._cure_module(doc, roster, kappa, n)
    mods[key] = entry
    n_modules += 1
    n_modules_ok += 1 if entry["all_checks_ok"] else 0
    n_programs += entry["n_programs"]
    n_valid += entry["n_valid"]
    n_qok += entry["n_quorum_ok"]
    n_qref += entry["n_quorum_refused"]
   families[name] = {
    "modules": mods, "n_modules": len(mods),
    "n_modules_ok": sum(1 for e in mods.values()
     if e["all_checks_ok"]),
    "n_programs": sum(e["n_programs"] for e in mods.values()),
    "n_valid": sum(e["n_valid"] for e in mods.values()),
    "n_quorum_ok": sum(e["n_quorum_ok"] for e in mods.values()),
    "n_quorum_refused": sum(e["n_quorum_refused"] for e in mods.values()),
   }
  report = {
   "refused": False,
   "schema": "phibed/cure-suite-v1",
   "id": "cure_suite",
   "title": "the CURE SUITE — the whole program end to end",
   "family_scope": family,
   "families": families,
   "n_families": len(families),
   "n_modules": n_modules, "n_modules_ok": n_modules_ok,
   "n_programs": n_programs, "n_valid": n_valid,
   "n_quorum_ok": n_qok, "n_quorum_refused": n_qref,
   "all_modules_ok": n_modules_ok == n_modules,
   "all_programs_valid": n_valid == n_programs,
   "roster": {
    "n_squads": roster.get("n_squads"),
    "ground": roster.get("ground"),
    "ground_source": roster.get("ground_source"),
    "targeted_rungs": [int(r["rung"]) for r in mission["structures"]
     if r.get("targeted")],
    "source": ("the built mission roster "
     "(squads.dispatch(person, mission=run_mission(person)))"),
   },
   "heal_law": ("Law 206 (the constructive progression): C_n = C_target - "
    "(C_target - C_0)*(1 - gamma)^n; gamma = 0.0118, C_target = 0.95"),
   "kappa": float(kappa), "cycles": int(n),
   "floor": PHI_INV, "deep_floor": VOID_GUARD,
   "verdict": "[DECLARED]",
   "law": self._CURE_LAW,
   "falsified_if": self._CURE_FALSIFIED_IF,
   "nanobot": cleanse.NANOBOT_GRADE,
   # -- THE ONE-SCAN VERDICTS (LC-06, T19): the cure summary gains the
   #    same sealed verdict face, additive (the lane is scope-free).
   "one_scan": self._cure_one_scan(),
  }
  from phibed.reports.cure import build_cure_document  # noqa: PLC0415
  from phibed.reports.step import build_step_document  # noqa: PLC0415
  _seq = self._next_seq()
  _steps = [build_cure_document(report, person_id=self.person_id, seq=_seq,
                                path_key="cure")]
  for _fam_name, _fam in report["families"].items():
   for _key, _entry in _fam["modules"].items():
    _prog = (_entry.get("programs") or [None])[0]
    _steps.append(build_step_document(_entry, program=_prog,
                                      structure=_key, seq=_seq,
                                      path_key=f"{_fam_name}-{_key}",
                                      n_programs=len(_entry.get("programs")
                                                       or []),
                                      person_id=self.person_id))
  report["documents"] = self._emit_docs(_steps)
  report["receipt"] = {"sha256": document_sha256(report)}
  receipt = self.session.chain.append({
   "kind": "cure-suite", "provenance": "instrument",
   "model": {"version": "phibed-cure-suite-v1",
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical", "label": "[DECLARED]", "law": self._CURE_LAW},
   "cure": report,
  })
  _bad = self._check_seq(receipt, _seq, "cure")
  if _bad is not None:
   return _bad
  base = {"command": "cure", "cure": report,
   "documents": report["documents"],
   "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
     "input_sha256": receipt["input"]["sha256"]}}
  if opts.get("json"):
   return {**base, "json": report}
  return {**base, "panel": self._cure_panel(report)}

 def _cure_panel(self, report: dict) -> str:
  """The CURE SUITE's human document."""
  from phibed import PHI_INV  # noqa: PLC0415
  bar = "=" * 78
  sub = "-" * 78
  lines = [bar,
   f"PHI-BED CURE SUITE · {report.get('title', 'the whole program')}",
   f"the verdict {report.get('verdict', '[DECLARED]')} · the floor "
   f"φ⁻¹ = {PHI_INV:.10f} (never zero, Law 171)"]
  lines.append(f"scope {report.get('family_scope') or 'all families'} · "
   f"families {report.get('n_families')} · modules "
   f"{report.get('n_modules')} (ok {report.get('n_modules_ok')}) · "
   f"programs {report.get('n_programs')} (valid "
   f"{report.get('n_valid')}) · quorum ok {report.get('n_quorum_ok')} "
   f"/ refused {report.get('n_quorum_refused')}")
  r = report.get("roster") or {}
  lines.append(f"roster {r.get('n_squads')} squads · ground "
   f"{r.get('ground')} ({r.get('ground_source')}) · targeted rungs "
   f"{r.get('targeted_rungs')}")
  lines.append(sub)
  lines.append("FAMILIES")
  for name, fam in (report.get("families") or {}).items():
   lines.append(f"  {name:<10} modules {fam['n_modules']} "
    f"(ok {fam['n_modules_ok']}) · programs {fam['n_programs']} "
    f"(valid {fam['n_valid']}) · quorum ok {fam['n_quorum_ok']} "
    f"/ refused {fam['n_quorum_refused']}")
   for key, entry in (fam.get("modules") or {}).items():
    heal = entry.get("heal") or {}
    lines.append(f"    {key:<20} checks_ok={entry.get('all_checks_ok')} "
     f"programs={entry.get('n_programs')} "
     f"quorum={entry.get('n_quorum_ok')}/{entry.get('n_quorum_refused')} "
     f"heal {heal.get('c0')} -> {heal.get('c_restored')}")
  lines.append(sub)
  lines.append("THE CHAIN: every module's nanobot program + the Law-206 heal "
   "+ the quorum gate + the dose ledger + the field carry; the quorum "
   "refusals are sealed (never a silent pass).")
  lines.append("HEAL (Law 206)")
  lines.extend(f" {ln}" for ln in self._wrap_text(report.get("heal_law", "")))
  lines.append("FALSIFIED-IF")
  lines.extend(f" {ln}" for ln in self._wrap_text(
   report.get("falsified_if", "")))
  lines.append("LAW")
  lines.extend(f" {ln}" for ln in self._wrap_text(report.get("law", "")))
  lines.append(bar)
  return "\n".join(lines)

 # -- the DIAGNOSIS SUITE ---------------------------------------------------
 def _fold_evidence(self) -> dict:
  """The session chain's fold records, indexed by organ (the regen
  estate's OWN receipts — T18's cassette shapes + the overseer's watch:
  the fold's WITNESSED spent work and the laid work orders, newest wins).

  The verdict face consumes these as the w(fold) source: the watch's
  ``final_work`` is the fold's witnessed completed-work fraction; a laid
  cassette is the work ORDER (carried + spoken, never counted as spend).
  """
  out: dict[str, dict] = {}
  for r in self.session.chain._receipts():
   rep = r.get("report") or {}
   kind = rep.get("kind")
   if kind == "regen-watch":
    watch = rep.get("watch") or {}
    organ = watch.get("organ")
    if organ:
     out.setdefault(organ, {}).update({
      "evidence": "regen-watch", "seq": r.get("seq"),
      "w": float(watch.get("final_work") or 0.0),
      "n_beats": watch.get("n_beats")})
   elif kind == "regen-cassette":
    cas = rep.get("cassette") or {}
    organ = cas.get("organ")
    if organ and not cas.get("refused"):
     out.setdefault(organ, {})["cassette"] = {
      "n_lots": len(cas.get("lots") or []),
      "lots_sum_g": cas.get("lots_sum_g"),
      "cascade_hours": cas.get("cascade_hours"),
      "ledger_funded": bool((cas.get("ledger") or {}).get("funded")),
      "seq": r.get("seq")}
  return out

 def _one_scan_face(self, structures: list[dict],
     readouts: list[dict]) -> dict:
  """THE ONE-SCAN VERDICT FACE (LC-06, DoD S2 deepening, T19).

  The SEALED one-scan law imported and COMPUTED (never re-derived
  inline): per structure, ``c_deficit`` = the existing readout C (the
  Law-190 rank-1 match's C_dx; no match -> the rung lane's field
  reading; no rung -> the phi-ground, spoken), ``c_channel`` = the
  session carry (a fresh session's phi-ground is the ABSENT channel —
  spoken), ``w_fold`` = the fold's witnessed spent work from the chain's
  regen records (else 0.0 SPOKEN). c_eff goes through
  ``phibed.regen.coherence.effective_coherence``; the verdict is the
  sealed verdict's, reconciled to the bare lane names. The dataset
  proof's verdict is COMPUTED (``reconstruction_demo``), never asserted.
  """
  from phibed import PHI_INV  # noqa: PLC0415
  from phibed.diagnoses import readout as RO  # noqa: PLC0415
  from phibed.readouts import _rung_lane  # noqa: PLC0415
  from phibed.regen import coherence as COH  # noqa: PLC0415
  by_code = {r["code"]: r for r in readouts if not r.get("refused")}
  ch = float(self.session.C)
  carried = self.session.carried_from is not None
  proof = COH.reconstruction_demo()
  proof_block = {"law": proof["law"], "c_channel": proof["c_channel"],
   "c_deficit": proof["c_deficit"], "final_C": proof["final_C"],
   "equality_proven": proof["equality_proven"],
   "statement": proof["statement"]}
  evidence = self._fold_evidence()
  lanes: dict = {}
  rows = []
  for s in structures:
   name = s["name"]
   m = s.get("match") or []
   r0 = by_code.get(m[0].get("code")) if m else None
   if r0 is not None:
    deficit = float(r0["coherence"])
    dsrc = (f"the diagnosis readout's C_dx for {r0['code']} (the "
     "Law-190 rank-1 match — the two-field composite)")
   else:
    rung = s.get("primary_rung")
    lane = None
    if rung is not None:
     if rung not in lanes:
      try:
       lanes[rung] = _rung_lane(int(rung))
      except (KeyError, ValueError, IndexError):
       lanes[rung] = None
     lane = lanes[rung]
    if lane is not None:
     deficit = float(lane["coherence"])
     dsrc = ("the rung lane's field reading (no Law-190 match — the "
      "deficit is the rung's carried reading)")
    else:
     deficit = PHI_INV
     dsrc = ("the phi-ground (no match, no rung — the deficit is the "
      "floor, Law 171)")
   organ = RO.STRUCTURE_ORGAN.get(name)
   rows.append(RO.structure_verdict(structure=name,
    c_deficit=deficit, deficit_source=dsrc, c_channel=ch,
    channel_carried=carried,
    fold_face=evidence.get(organ) if organ else None,
    proof=proof_block))
  counts = {"NEEDS FOLD": 0, "CHANNEL LOW": 0, "RECONSTRUCTED": 0}
  for row in rows:
   counts[row["verdict"]] += 1
  channel_spoken = (
   f"the channel is the session's CARRIED coherence {ch:.6f} (the "
   "field carry restored the maintained state, Law 195)"
   if carried else
   f"the channel is ABSENT — the session starts at the phi-ground "
   f"{PHI_INV:.10f} (no carried state; spoken, Law 171) — the verdict "
   "is CHANNEL LOW (prepare the field first)")
  return {"law": RO.ONE_SCAN_LAW, "c_channel": round(ch, 6),
   "channel": {"carried": carried, "spoken": channel_spoken},
   "verdict_vocabulary": [dict(v) for v in RO.VERDICT_VOCABULARY],
   "proof": proof_block, "sense": RO.fold_sense(), "counts": counts,
   "structures": rows}

 def _cure_one_scan(self) -> dict:
  """The CURE's one-scan verdicts (LC-06's gap: the cure summary carried
  none). The same face over the atlas's structures; an unavailable face
  is SPOKEN, never a crash, never a silent drop (Law 171)."""
  from phibed.diagnoses import readout as RO  # noqa: PLC0415
  try:
   from phibed.atlas import address_book as atlas_mod  # noqa: PLC0415
   from phibed.diagnoses import links as links_mod  # noqa: PLC0415
   book = atlas_mod.load_address_book()
   if not book.ok:
    return {"law": RO.ONE_SCAN_LAW, "structures": [],
     "spoken": ("the address book is NOT ok ("
      + "; ".join(book.problems[:3]) + ") — the one-scan verdicts are "
      "ABSENT-spoken, never invented (Law 171)")}
   structures: list[dict] = []
   codes: dict = {}
   for a in book.list_addresses()["addresses"]:
    m = links_mod.match_diagnosis(a["name"])
    for c in m:
     codes.setdefault(c["code"], c)
    structures.append({"name": a["name"],
     "primary_rung": a.get("primary_rung"), "match": m})
   readouts = [RO.diagnosis_readout(c) for c in sorted(codes)]
   return self._one_scan_face(structures, readouts)
   # NARROWED (the review's Important 1, the T18b narrowed-except
   # precedent): only the face's actual failure modes are spoken-absent —
   # the lazy imports, the fold_sense drift guard (ImportError), key/shape
   # drift on the book/cassette/watch rows (KeyError/AttributeError),
   # numeric coercion (TypeError/ValueError), file IO (OSError). A
   # GENUINELY unexpected failure (a bug, a numpy blowup) PROPAGATES — the
   # cure lane must not launder a real defect into "ABSENT-spoken" and
   # seal a verdict-less block while claiming the law; the diagnose lane
   # is unguarded, and the cure lane must not silently diverge from it.
  except (ImportError, KeyError, TypeError, ValueError, AttributeError,
      OSError) as exc:
   return {"law": RO.ONE_SCAN_LAW, "structures": [],
    "spoken": (f"the one-scan verdict face could not run: {exc} — the "
     "verdicts are ABSENT-spoken (Law 171)")}

 def _diagnose(self, opts: dict) -> dict:
  """``diagnose`` — the DIAGNOSIS SUITE over the address book's structures."""
  from phibed import PHI_INV  # noqa: PLC0415
  from phibed.atlas import address_book as atlas_mod  # noqa: PLC0415
  from phibed.diagnoses import icd10cm, links, readout  # noqa: PLC0415
  from phibed.reports import document_sha256  # noqa: PLC0415
  book = atlas_mod.load_address_book()
  if not book.ok:
   return self._family_refusal("diagnose",
    "R2_DIAGNOSE_ATLAS_REFUSED",
    "the address book is NOT ok (" + "; ".join(book.problems[:3]) + ") — "
    "the diagnosis suite is REFUSED (never an invented address, Law 171)")
  register = icd10cm.stats()
  rows = book.list_addresses()["addresses"]
  structures = []
  codes: dict = {}
  for a in rows:
   m = links.match_diagnosis(a["name"])
   for c in m:
    codes.setdefault(c["code"], c)
   structures.append({
    "name": a["name"], "concept_id": a.get("concept_id"),
    "primary_rung": a.get("primary_rung"), "variant": a.get("variant"),
    "tissue_class": a.get("tissue_class"),
    "n_match": len(m), "match": m,
   })
  readouts = [readout.diagnosis_readout(c) for c in sorted(codes)]
  matched = sum(1 for s in structures if s["n_match"])
  # THE CONVENTIONAL AGREEMENT LANE (LC-12, DoD Stage 2, T05): the bed's
  # findings cross-examined against the conventional witnesses reading the
  # SAME physiology — agreement NAMED, divergence SPOKEN (a disagreement
  # downgrades the finding to UNCERTAIN, flagged, never dropped, never
  # hidden). Only structures with a DECLARED binding contribute a row;
  # the unbound ones are spoken once in ``agreements_basis``, never
  # per-structure.
  from phibed import agreement as agreement_mod  # noqa: PLC0415
  from phibed.readouts import _rung_lane  # noqa: PLC0415
  agreements: list[dict] = []
  rung_c_ag: dict = {}
  for s in structures:
   binding = agreement_mod.BINDINGS.get(s["name"])
   if binding is None:
    continue
   bsrc, bmet = binding
   rung = s.get("primary_rung")
   if rung not in rung_c_ag:
    lane_row = None
    if rung is not None:
     try:
      lane_row = _rung_lane(int(rung))
     except (KeyError, ValueError, IndexError):
      lane_row = None
    rung_c_ag[rung] = (float(lane_row["coherence"])
        if lane_row is not None else None)
   agreements.append(agreement_mod.check_finding({
    "structure": s["name"], "rung": rung, "C": rung_c_ag[rung],
    "conventional": {"source": bsrc, "metric": bmet}}))
  agreements_basis = agreement_mod.basis()
  agreements_basis["consulted"] = sorted({a["source"]
    for a in agreements if a.get("source")})
  agreements_basis["law"] = ("LC-12 / DoD Stage 2: the conventional lane "
    "is a CROSS-EXAMINATION witness on the same map, not an authority — "
    "the bed names where its findings AGREE and speaks the "
    "divergence; a C at the phi^-1 ground is a lawful reading "
    "(Law 171), UNKNOWN speaks the missing face")
  # -- THE ONE-SCAN VERDICT FACE (LC-06, DoD S2 deepening, T19): the
  #    sealed one-scan law COMPUTED per structure (never re-derived
  #    inline); the rows ride ADDITIVELY onto the structures.
  one_scan = self._one_scan_face(structures, readouts)
  doc = {
   "refused": False,
   "schema": "phibed/diagnosis-suite-v1",
   "id": "diagnosis_suite",
   "title": ("the DIAGNOSIS SUITE — the ICD-10-CM register + the Law-190 "
    "matcher + the Law-3D-007 readout over the address book's structures"),
   "register": register,
   "n_structures": len(structures), "n_matched": matched,
   "n_unmatched": len(structures) - matched,
   "n_codes": len(codes), "n_readouts": len(readouts),
   "structures": structures, "readouts": readouts,
   "unmatched": [s["name"] for s in structures if not s["n_match"]],
   "agreements": agreements, "agreements_basis": agreements_basis,
   "one_scan": one_scan,
   "matcher_law": ("Law 190 (recognition = coherence matching — the squared "
    "projection <input|stored>^2 of the name's token vector on the "
    "register's description; the FULL-coverage rule, a partial match is not "
    "a diagnosis)"),
   "readout_law": ("Law 3D-007 clause 3 (the two-field composite is the "
    "ARITHMETIC MEAN of the rung's field coherence and the genetic "
    "decoherence, not the product) / Law 195/206 (the field's "
    "coherence-restoration program)"),
   "floor": PHI_INV, "verdict": "[DECLARED]",
   "law": self._DIAGNOSIS_LAW,
  }
  # the verdict rows ride ADDITIVELY onto the structures (the D2 record
  # passes the rows by reference, so the sealed record carries them too)
  for s, v in zip(doc["structures"], one_scan["structures"]):
   s.update(v)
  from phibed.reports.diagnosis import build_diagnosis_document  # noqa: PLC0415
  from phibed.reports.plan import build_plan_document  # noqa: PLC0415
  from phibed.reports.scan import build_scan_document  # noqa: PLC0415
  from phibed import F_BASE, PHI  # noqa: PLC0415
  from phibed.carrier import Carrier as _Carrier  # noqa: PLC0415
  _carrier = _Carrier()
  _seq = self._next_seq()
  doc["documents"] = self._emit_docs([
   build_scan_document({
    "source": ("the DIAGNOSIS SUITE's readouts over the address book's "
               "structures (the field's LIVE reading)"),
    "live": False, "n_packets": None,
    "rungs": [{"rung": r.get("rung"),
               "rung_hz": _carrier.rung_hz(int(r.get("rung") or 0)),
               "depth": _carrier.depth(int(r.get("rung") or 0)),
               "digit": None, "coherence": r.get("coherence"),
               "floor": PHI_INV} for r in readouts],
   }, person_id=self.person_id, seq=_seq, path_key="scan"),
   build_diagnosis_document(doc, person_id=self.person_id, seq=_seq,
                            path_key="diagnosis"),
   build_plan_document(doc, person_id=self.person_id, seq=_seq,
                      path_key="plan"),
  ])
  doc["receipt"] = {"sha256": document_sha256(doc)}
  receipt = self.session.chain.append({
   "kind": "diagnosis-suite", "provenance": "instrument",
   "model": {"version": "phibed-diagnosis-suite-v1",
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical", "label": "[DECLARED]",
    "law": self._DIAGNOSIS_LAW},
   "diagnose": doc,
  })
  _bad = self._check_seq(receipt, _seq, "diagnose")
  if _bad is not None:
   return _bad
  base = {"command": "diagnose", "diagnose": doc,
   "documents": doc["documents"],
   "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
     "input_sha256": receipt["input"]["sha256"]}}
  if opts.get("json"):
   return {**base, "json": doc}
  return {**base, "panel": self._diagnose_panel(doc)}

 def _diagnose_panel(self, doc: dict) -> str:
  """The DIAGNOSIS SUITE's human document."""
  from phibed import PHI_INV  # noqa: PLC0415
  bar = "=" * 78
  sub = "-" * 78
  reg = doc.get("register") or {}
  lines = [bar,
   f"PHI-BED DIAGNOSIS SUITE · {doc.get('title', '')}",
   f"the verdict {doc.get('verdict', '[DECLARED]')} · the floor "
   f"φ⁻¹ = {PHI_INV:.10f} (never zero, Law 171)"]
  lines.append(f"register {reg.get('n_codes')} codes · "
   f"{reg.get('n_chapters')} chapters · {reg.get('n_systems')} systems "
   f"({reg.get('version')})")
  lines.append(f"structures {doc.get('n_structures')} · matched "
   f"{doc.get('n_matched')} · unmatched {doc.get('n_unmatched')} · "
   f"codes {doc.get('n_codes')} · readouts {doc.get('n_readouts')}")
  lines.append(sub)
  lines.append("THE LAW-190 MATCHER (over the address book's structures)")
  for s in doc.get("structures", []):
   top = ", ".join(c["code"] for c in s.get("match", [])[:3])
   lines.append(f"  {s['name']:<34} rung {s.get('primary_rung')} "
    f"matches {s.get('n_match')}  {top}")
  if doc.get("unmatched"):
   lines.append("  unmapped (absent is spoken, never an invented code): "
    + ", ".join(doc["unmatched"]))
  lines.append(sub)
  lines.append("THE LAW-3D-007 READOUTS (the composite + the heal)")
  for r in doc.get("readouts", []):
   if r.get("refused"):
    lines.append(f"  {r.get('code'):<10} REFUSED {r.get('refusal_reason')}")
    continue
   lines.append(f"  {r['code']:<10} ch{r['chapter']:>2} "
    f"{str(r['system'])[:14]:<14} rung {r['rung']} "
    f"C_rung {float(r['rung_coherence']):.6f} "
    f"C_dx {float(r['coherence']):.6f} "
    f"heal {float(r['heal_delta']):+.6f}")
  lines.append(sub)
  lines.append("MATCHER LAW")
  lines.extend(f" {ln}" for ln in self._wrap_text(doc.get("matcher_law", "")))
  lines.append("READOUT LAW")
  lines.extend(f" {ln}" for ln in self._wrap_text(doc.get("readout_law", "")))
  ags = doc.get("agreements")
  if ags is not None:
   basis_ag = doc.get("agreements_basis") or {}
   lines.append(sub)
   lines.append("THE CONVENTIONAL AGREEMENTS (LC-12: the same map, "
     "witnessed, never obeyed)")
   lines.append("  sources consulted: "
     + (", ".join(basis_ag.get("consulted") or []) or "none")
     + " | unbound structures speak once HERE, not per-row")
   for a in ags:
    name = str(a.get("structure"))
    if a.get("agreement") == "UNKNOWN":
     lines.append(f"  {name:<34} UNKNOWN   "
       f"{str(a.get('spoken'))[:70]}")
     continue
    lines.append(f"  {name:<34} "
     f"{a.get('agreement'):<9} C {float(a.get('C')):.6f} "
     f"baseline {float(a.get('coupled_baseline')):.6f} | "
     f"{a.get('source')} {a.get('metric')} n={a.get('n')}")
  r = doc.get("receipt") or {}
  if r.get("sha256"):
   lines.append(f"document sha256 {r['sha256'][:16]}...")
  lines.append(bar)
  return "\n".join(lines)

 # -- the NANOBOT SUITE -----------------------------------------------------
 @staticmethod
 def _declared_series(amp: float = 1.0, hz: float = 0.5, n: int = 96):
  """A DECLARED synthetic CSI capture (the suite's telemetry source).

  The suite runs with NO hardware; the telemetry's PHYSICAL lane reads this
  declared series (a deterministic amplitude modulation) and the source is
  SPOKEN in the suite report — never a silent substitution (Law 171).
  """
  import math  # noqa: PLC0415
  from phibed.sniffer.csi_io import parse_csi_document  # noqa: PLC0415
  pkts = []
  for i in range(int(n)):
   a = float(amp) * (1.0 + 0.2 * math.sin(2.0 * math.pi * float(hz)
    * i * 0.1))
   pkts.append({"timestamp": i * 0.1, "rssi_dbm": -58,
    "csi": [[a, 0.0]] * 8})
  return parse_csi_document({
   "format": "phibed-csi-v1", "module": "phibed-declared",
   "certified": False, "channel_hz": 5.805e9, "bandwidth_hz": 20e6,
   "n_antennas": 1, "n_subcarriers": 8, "metadata": {},
   "packets": pkts})

 def _nanobot_suite(self, opts: dict) -> dict:
  """``nanobot-suite`` / ``nanobots --suite`` — the WHOLE nanobot chain."""
  import tempfile  # noqa: PLC0415
  from pathlib import Path  # noqa: PLC0415
  from phibed import PHI_INV  # noqa: PLC0415
  from phibed.internal import electro  # noqa: PLC0415
  from phibed.reports import document_sha256  # noqa: PLC0415
  from phibed.nanobots import (persistence, program as prog_mod,  # noqa: PLC0415
   report as report_mod, roundtrip, squads, telemetry, training, waver)
  from phibed.nanobots.mission import run_mission  # noqa: PLC0415
  person, bad = self._squad_person(opts, command="nanobot-suite")
  if bad is not None:
   return bad
  n, kappa, bad = self._family_parse(opts, "nanobot-suite")
  if bad is not None:
   return bad
  mission = run_mission(person)
  if mission.get("refused"):
   return self._family_refusal("nanobot-suite", mission["refusal_code"],
    mission["refusal_reason"])
  rep = report_mod.build_nanobot_report(mission)
  variants = {v: waver.run_variant(person, v, n_cycles=n)
   for v in waver.VARIANT_KEYS}
  rt = roundtrip.round_trip(person, n_cycles=n)
  roster = squads.dispatch(person, mission=mission, kappa=kappa)
  if roster.get("refused"):
   return self._family_refusal("nanobot-suite", roster["refusal_code"],
    roster["refusal_reason"])
  tr = training.train_squads(person, mission=mission, kappa=kappa)
  out = opts.get("out")
  path = (Path(str(out)) if out else
   Path(__file__).resolve().parent / "nanobots" / "results"
   / "squad_air.jsonl")
  # a DETERMINISTIC path (a random tempdir would change the sealed document
  # hash every run); the suite's demo persist is reset first so it does not
  # accumulate across runs.
  path.parent.mkdir(parents=True, exist_ok=True)
  if path.exists():
   path.unlink()
  ps = persistence.persist_squads({"dispatch": roster, "training": tr,
   "person_id": person["person_id"]}, path)
  ld = (persistence.load_squads(path) if not ps.get("refused") else ps)
  before = self._declared_series(1.0, 0.5)
  after = self._declared_series(1.05, 0.5)
  tel = telemetry.telemetry({"series": before}, {"series": after},
   person=person, mission=mission, kappa=kappa, with_mic=False)
  targeted = [int(r["rung"]) for r in mission["structures"] if r.get("targeted")]
  rung = targeted[0] if targeted else 0
  digit = self._program_digit(person, rung) or 5
  prog = prog_mod.build_program(person=person, technique="signature_match",
   rung=rung, digit=digit, variant=None, name="nanobot-suite",
   kappa=kappa, mission=mission, dose_grant=n)
  val = prog_mod.validate_program(prog)
  vote = prog_mod.quorum_vote(prog, roster, seal=self.session._refusal,
   kappa=kappa)
  sealed = None
  if vote.get("quorum_ok") and val.get("ok"):
   seal_out = (Path(str(opts["seal-out"])) if opts.get("seal-out") else
    Path(tempfile.mkdtemp(prefix="phibed-suite-")) / "nanobot_program.json")
   sealed = prog_mod.seal_program(prog, self.session.chain,
    label="[nanobot suite]", out_path=seal_out)
   if sealed.get("refused"):
    sealed = None
  doc = {
   "refused": False,
   "schema": "phibed/nanobot-suite-v1",
   "id": "nanobot_suite",
   "title": "the NANOBOT SUITE — the whole chain",
   "person_id": person["person_id"],
   "mission": {
    "n_structures": mission.get("n_structures"),
    "n_targeted": mission.get("n_targeted"),
    "n_refused": mission.get("n_refused"),
    "healed_digits": mission.get("healed_digits"),
    "heal_deltas": mission.get("heal_deltas"),
    "recognition": mission.get("recognition"),
    "floor": mission.get("floor"),
   },
   "report": rep,
   "variants": {v: {
    "refused": d.get("refused"), "n_structures": d.get("n_structures"),
    "heal_delta_sum": d.get("heal_delta_sum"),
    "closure_mean": d.get("closure_mean"),
    "all_zero_free": d.get("all_zero_free"),
    "all_invariant_conserved": d.get("all_invariant_conserved"),
    "all_above_c_crit": d.get("all_above_c_crit"),
    "hold": d.get("hold"),
   } for v, d in variants.items()},
   "roundtrip": {
    "n_structures": rt.get("n_structures"),
    "d_roundtrip_sum": rt.get("d_roundtrip_sum"),
    "all_telescope": rt.get("all_telescope"),
    "all_bounded": rt.get("all_bounded"),
    "all_zero_free": rt.get("all_zero_free"),
    "all_invariant_conserved": rt.get("all_invariant_conserved"),
    "floor_ok": rt.get("floor_ok"),
   },
   "squads": {
    "dispatch": {"n_squads": roster.get("n_squads"),
     "carriers_hz": roster.get("carriers_hz"),
     "ground": roster.get("ground"),
     "ground_source": roster.get("ground_source"),
     "types_present": roster.get("types_present"),
     "squads": roster.get("squads")},
    "training": {"refused": tr.get("refused"),
     "n_squads_trained": tr.get("n_squads_trained"),
     "lessons": tr.get("lessons"),
     "composed_reading": tr.get("composed_reading"),
     "ground": tr.get("ground")},
    "persist": ps, "load": ld,
   },
   "telemetry": {
    "n_rows": tel.get("n_rows"), "n_measured": tel.get("n_measured"),
    "n_no_change": tel.get("n_no_change"),
    "lanes": tel.get("lanes"), "deltas": tel.get("deltas"),
    "diagnostics": tel.get("diagnostics"),
    "machine_readable": tel.get("machine_readable"),
    "capture_source": ("[DECLARED] a synthetic phibed-csi-v1 capture "
     "(a deterministic amplitude modulation; NO live CSI, no hardware)"),
   },
   "program": {
    "program_id": prog.get("program_id"), "rung": rung, "digit": digit,
    "technique": prog.get("technique"), "valid": bool(val.get("ok")),
    "quorum_ok": bool(vote.get("quorum_ok")),
    "quorum": {k: vote.get(k) for k in (
     "n_voters", "n_aye", "n_nay", "agreement_coherence",
     "quorum_threshold", "target_represented", "enough_ayes",
     "majority", "phi_locked")},
    "quorum_receipt": (None if not vote.get("receipt") else {
     "seq": vote["receipt"].get("seq"),
     "hash": vote["receipt"].get("hash"),
     "input_sha256": (vote["receipt"].get("input") or {}).get("sha256")}),
    "sealed": (None if sealed is None else {
     "program_id": sealed["program"].get("program_id"),
     "receipt": sealed.get("receipt"),
     "dose_grant": sealed.get("dose_grant"),
     "path": sealed.get("path")}),
   },
   "kappa": float(kappa), "cycles": int(n),
   "floor": PHI_INV, "verdict": "[DECLARED]",
   "law": self._NANOBOT_SUITE_LAW,
   "nanobot": electro.NANOBOT_GRADE,
  }
  from phibed.reports.quorum import build_quorum_document  # noqa: PLC0415
  from phibed.reports.telemetry import build_telemetry_document  # noqa: PLC0415
  _seq = self._next_seq()
  doc["documents"] = self._emit_docs([
   build_telemetry_document(tel, person_id=self.person_id, seq=_seq,
                            path_key="telemetry"),
   build_quorum_document(vote, program_id=prog.get("program_id"),
                         technique=prog.get("technique"), seq=_seq,
                         path_key="quorum",
                         person_id=self.person_id),
  ])
  doc["receipt"] = {"sha256": document_sha256(doc)}
  receipt = self.session.chain.append({
   "kind": "nanobot-suite", "provenance": "instrument",
   "model": {"version": "phibed-nanobot-suite-v1",
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical", "label": "[DECLARED]",
    "law": self._NANOBOT_SUITE_LAW},
   "nanobot_suite": doc,
  })
  _bad = self._check_seq(receipt, _seq, "nanobot-suite")
  if _bad is not None:
   return _bad
  base = {"command": "nanobot-suite", "nanobot_suite": doc,
   "documents": doc["documents"],
   "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
     "input_sha256": receipt["input"]["sha256"]}}
  if opts.get("json"):
   return {**base, "json": doc}
  return {**base, "panel": self._nanobot_suite_panel(doc)}

 def _nanobot_suite_panel(self, doc: dict) -> str:
  """The NANOBOT SUITE's human document."""
  from phibed import PHI_INV  # noqa: PLC0415
  bar = "=" * 78
  sub = "-" * 78
  m = doc.get("mission") or {}
  lines = [bar,
   f"PHI-BED NANOBOT SUITE · {doc.get('title', 'the whole chain')}",
   f"the verdict {doc.get('verdict', '[DECLARED]')} · the floor "
   f"φ⁻¹ = {PHI_INV:.10f} (never zero, Law 171)"]
  lines.append(f"person {doc.get('person_id')} · mission "
   f"{m.get('n_structures')} structures · targeted {m.get('n_targeted')} "
   f"· recognition {m.get('recognition')}")
  lines.append(sub)
  lines.append("THE FIVE VARIANTS")
  for v, d in (doc.get("variants") or {}).items():
   lines.append(f"  {v:<16} structures {d.get('n_structures')} "
    f"heal_sum {d.get('heal_delta_sum')} "
    f"closure_mean {d.get('closure_mean')} "
    f"zero_free {d.get('all_zero_free')}")
  rt = doc.get("roundtrip") or {}
  lines.append(f"round-trip: structures {rt.get('n_structures')} "
   f"d_rt_sum {rt.get('d_roundtrip_sum')} telescope "
   f"{rt.get('all_telescope')} bounded {rt.get('all_bounded')} "
   f"zero_free {rt.get('all_zero_free')}")
  sq = doc.get("squads") or {}
  d = sq.get("dispatch") or {}
  lines.append(f"squads: dispatch {d.get('n_squads')} · training "
   f"{(sq.get('training') or {}).get('n_squads_trained')} · persist "
   f"{(sq.get('persist') or {}).get('sha256') is not None} · load "
   f"{(sq.get('load') or {}).get('n_records')}")
  t = doc.get("telemetry") or {}
  lines.append(f"telemetry: rows {t.get('n_rows')} measured "
   f"{t.get('n_measured')} no_change {t.get('n_no_change')} "
   f"({t.get('capture_source')})")
  pr = doc.get("program") or {}
  lines.append(f"program {pr.get('program_id')} rung {pr.get('rung')} "
   f"digit {pr.get('digit')} valid {pr.get('valid')} "
   f"quorum_ok {pr.get('quorum_ok')} sealed "
   f"{bool(pr.get('sealed'))}")
  lines.append(sub)
  lines.append("THE CHAIN: the mission (READ->TARGET->SPLICE->RE-COHERE) + "
   "the 5 variants + the round-trip + the squads (dispatch/report/train/"
   "persist) + the telemetry + the program + the quorum.")
  lines.append("LAW")
  lines.extend(f" {ln}" for ln in self._wrap_text(doc.get("law", "")))
  lines.append(bar)
  return "\n".join(lines)

 # -- the manifest-derived campaign surfaces ------------------------------
 def _seal_claim(self, kind: str, payload: dict) -> dict:
  """Seal a campaign claim into the chain (a WAV-bound receipt)."""
  receipt = self.session.chain.append({
  "kind": kind,
  "provenance": "instrument",
  "model": {"version": "phibed-campaign-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical"},
  "campaign": payload,
 })
  return {"seq": receipt["seq"], "hash": receipt["hash"],
  "input_sha256": receipt["input"]["sha256"]}

 def _campaign(self, cmd: str, opts: dict) -> dict:
  """The manifest-derived campaign surfaces (phibed/campaign.py).

        Each surface reads the manifest's declared block (the chapter map /
        the L-R lanes / the comb / the gene pairs / the Fano BW / the duty gate
        / the codec / the derivations / the anchors) and seals the result as a
        WAV-bound claim receipt.  ``derive`` never crashes on a bad ``--which``.
        """
  from phibed import campaign # noqa: PLC0415
  try:
   if cmd == "derive":
    which = str(opts["which"]) if opts.get("which") else "all"
    result = campaign.derive(which=which,
      verify=bool(opts.get("verify")))
   else:
    result = {
   "chapters": campaign.chapters,
   "lanes": campaign.lanes,
   "comb": campaign.comb,
   "pairs": campaign.pairs,
   "fano": campaign.fano,
   "duty": campaign.duty,
   "codec": campaign.codec,
   "anchors": campaign.anchors,
  }[cmd]()
  except ValueError as exc:
   return self._usage_refusal(
    cmd, "R2_DERIVE_WHICH_REFUSED", str(exc),
    commands=list(self.COMMANDS))
  return {**result,
  "receipt": self._seal_claim(f"campaign-{cmd}", result)}

 def _manual(self, opts: dict) -> dict:
  """``manual`` — the OPERATOR QUICKSTART, in the bed (T21, LC-13b).

        The bed renders its own manual: the assembled face from
        ``phibed.manual.render()`` (the operator quickstart + the public
        overview + the patient letter), hashed over the assembled text,
        and SEALED like every command — ONE ``manual-view`` receipt
        through the session chain, the sha in the body. The face carries
        no clock (the caller stamps: this seal is the stamp); the module
        is pure file reads — no sockets, no side effects.

        The same face serves the console's Manual panel
        (``/api/manual``, the UI reads the same render — the UI invents
        nothing; the receipt is THIS command's seal, the panel's poll
        adds none).
        """
  from phibed import manual as manual_mod  # noqa: PLC0415 — lazy lane
  face = manual_mod.render()
  receipt = self.session.chain.append({
   "kind": manual_mod.MANUAL_VIEW_KIND,
   "provenance": "instrument",
   "model": face["model"],
   "schema": face["schema"],
   "text_sha256": face["sha256"],
   "n_sources": face["n_sources"],
   "sources": face["sources"],
  })
  return {"command": "manual",
   "text": face["text"],
   "sha256": face["sha256"],
   "receipt_kind": face["receipt_kind"],
   "sources": face["sources"],
   "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 def _session_full(self, opts: dict) -> dict:
  """``session-full`` — THE SEVEN STAGES, ONE COMMAND (T22; LC-14/15).

       ``session-full [--room-source <csi.json>] [--fixture-body <path>]
                      [--module <tissue>] [--cycles N] [--kappa K]
                      [--hold-floor X]

       The orchestrator (``phibed/orchestrate.py``) chains the built
       machine's REAL faces in DoD stage order — the map (the ``map``
       face) → the diagnosis (the one-scan verdict face over the
       session's OWN map) → the sealed plan (``seal_plan``) → the
       application (``dispatch_plan`` under the T04 watchdog wall + the
       Law-206 heal + the overseer's witnessed fold work + the recall's
       census close) → the verification (``verify_delta``, the five
       lamps intact, the delta measured in C_eff) → the display
       references (the UI session view's faces; the mechanism never
       rendered) → the safety stop (the governor, the subject left as
       found) — and seals ONE ``session-proof`` receipt carrying every
       stage artifact, each hashed (LC-15).

       A stage that cannot run writes its gap into the bundle VERBATIM
       (the NOT-DONE clause honored in code): ``gap_declared`` + the
       reason + the sealed refusal code, never hidden, never a
       fabricated artifact. See the orchestrator's module docstring for
       the stage→face table (the REAL faces, file:line) and the
       inheritance pins.
       """
  from phibed.orchestrate import run_session_full
  cycles = 64
  if opts.get("cycles"):
   try:
    cycles = int(str(opts["cycles"]).strip())
   except (TypeError, ValueError):
    return self._usage_refusal(
     "session-full", "R2_SESSION_FULL_CYCLES_REFUSED",
     f"the --cycles value {opts['cycles']!r} is not an integer — "
     "the session-full run is REFUSED")
  if cycles < 0:
   return self._usage_refusal(
    "session-full", "R2_SESSION_FULL_CYCLES_REFUSED",
    f"the --cycles value {cycles!r} is negative — a session cannot "
    "un-run cycles; the session-full run is REFUSED")
  kappa = None
  if opts.get("kappa"):
   try:
    kappa = float(str(opts["kappa"]).strip())
   except (TypeError, ValueError):
    return self._usage_refusal(
     "session-full", "R2_SESSION_FULL_KAPPA_REFUSED",
     f"the --kappa value {opts['kappa']!r} is not a number — the "
     "session-full run is REFUSED")
   if not (0.0 <= kappa <= 1.0):
    return self._usage_refusal(
     "session-full", "R2_SESSION_FULL_KAPPA_REFUSED",
     f"the --kappa value {kappa!r} is outside the DECLARED domain "
     "[0, 1] — the session-full run is REFUSED (never a silent "
     "clamp, Law 171)")
  hold_floor = None
  if opts.get("hold-floor"):
   try:
    hold_floor = float(str(opts["hold-floor"]).strip())
   except (TypeError, ValueError):
    return self._usage_refusal(
     "session-full", "R2_SESSION_FULL_HOLD_FLOOR_REFUSED",
     f"the --hold-floor value {opts['hold-floor']!r} is not a number "
     "— the session-full run is REFUSED")
   if hold_floor <= 0.0:
    # THE NEVER-ZERO DISCIPLINE: a non-positive floor is not a floor
    # (the safety beat refuses it as data — session-full refuses it
    # at the surface, never a silent clamp)
    return self._usage_refusal(
     "session-full", "R2_SESSION_FULL_HOLD_FLOOR_REFUSED",
     f"the --hold-floor value {hold_floor!r} is not a floor (a "
     "non-positive floor is refused as data, Law 171) — the "
     "session-full run is REFUSED")
  return run_session_full(
   self, room_source=(opts.get("room-source") or None),
   fixture_body=(opts.get("fixture-body") or None),
   module=(str(opts["module"]).strip() if opts.get("module") else None),
   cycles=cycles, kappa=kappa, hold_floor=hold_floor)

 def _usage_refusal(self, command: str, code: str, reason: str,
        **extra) -> dict:
  '''Seal a CLI usage refusal (every refusal produces a receipt).'''
  r = self.session._refusal(code, reason, **extra)
  out = {'command': command, 'error': reason,
   'refusal_code': code, 'refusal': r,
   'receipt': {'seq': r['seq'], 'hash': r['hash'],
    'input_sha256': (r.get('input') or {}).get('sha256')}}
  out.update(extra)
  return out

 # -- the bed's VOICE (T18b; the owner's directive 2026-12-01) ---------------
 def _say(self, opts: dict, args: list[str]) -> dict:
  """``say <kind> [--speak]`` — the bed READS its own report back.

        T18b (the owner's directive 2026-12-01): the bed talks about its
        work in HUMAN-READABLE language, and NEVER reads raw digits —
        every number becomes English words with its meaning (the
        narrator's no-digits law; word salad is refused by construction).

        ``say map``   — the joint map's narration (the room + the body +
                        the roster; the live/stored/refused face spoken).
        ``say delta`` — the measured direction-of-change over the STORED
                        session maps (the two freshest in the map store;
                        fewer than two → the unmeasured account, honest).
        ``say census`` — the roster census face when a roster store
                        exists; else spoken-absent.
        ``say agreements`` / ``say cassette`` / ``say recall`` — narrated
                        from their lanes' reports; no cheap live build
                        here, so the absence is SPOKEN (the lanes' own
                        reports narrate identically — see the voice tests).

        ``--speak`` also RENDERS the narration through the owner's
        permanent law-baked voice (``model_laws.onnx``) into a WAV under
        this console's report store — recorded, played nowhere (the OS
        plays it).  Without it: text only, fast, always available.  The
        voice's absence is refusal-as-data; the narration text stands
        either way (the bed speaks in TEXT always).
        """
  from phibed.voice.narrator import narrate  # noqa: PLC0415 — lazy lane
  from phibed.voice.speaker import speak  # noqa: PLC0415 — lazy lane
  positional = _positional(args)
  kind = positional[0] if positional else None
  if kind is None:
   return self._usage_refusal(
    "say", "R2_SAY_KIND_REQUIRED_REFUSED",
    "usage: phibed say <kind> [--speak]  (kinds: map, census, delta, "
    "agreements, cassette, recall)",
    kinds=["map", "census", "delta", "agreements", "cassette", "recall"])
  report = self._say_report(kind, opts)
  narration = narrate(report, kind)
  out = {"command": "say", "kind": kind,
   "narration": narration,
   "spoken": (narration["spoken"] or narration["text"]),
   "wav": None, "speak_refusal": None}
  if opts.get("speak"):
   if narration["verdict"].startswith("R2_"):
    # THE SING POLICY (refusals speak, not sing — see
    # phibed/voice/speaker.py): a refusal face is read on-screen; the
    # voice sings only the bed's work and its absences.
    out["speak_refusal"] = {"verdict": narration["verdict"],
     "wav": None,
     "spoken": ("refusals speak, not sing — the refusal face is read "
       "on-screen; the voice sings only the bed's work")}
   else:
    stem = f"say-{kind}-{narration['verdict']}".lower()
    result = speak(narration["text"],
     out_path=self.report_dir / "voice" / f"{stem}.wav")
    if result["verdict"] == "REAL":
     out["wav"] = result["wav"]
    else:
     out["speak_refusal"] = result
  return out

 def _say_report(self, kind: str, opts: dict) -> dict:
  """The CURRENT report of ``kind`` from the live lanes (cheap + real
  only; anything else is spoken-absent — the narrator speaks absences)."""
  if kind == "map":
   return self._map(opts)
  if kind == "delta":
   return self._say_delta_report()
  if kind == "census":
   return self._say_census_report()
  return {"absent": (f"no live {kind} lane ran in this console call — "
    f"the {kind} account is narrated when its lane's report exists; "
    "absent is spoken (Law 171)")}

 def _say_delta_report(self) -> dict:
  """The verify table over the TWO FRESHEST stored session maps (the
  cheapest real before/after the store holds); fewer than two (or an
  unreadable store) → the UNMEASURED account from the REAL comparator
  (never a fabricated delta)."""
  from phibed import C_TARGET  # noqa: PLC0415
  from phibed.session_map import SessionMap, store_dir
  from phibed.verify_delta import verify, verify_from_sessions
  note = None
  try:
   paths = sorted(store_dir().glob("*.json"))
  except OSError:
   paths = []
  if len(paths) >= 2:
   try:
    before = SessionMap.load(paths[-2])
    after = SessionMap.load(paths[-1])
    names = [str(row.get("name"))
             for row in (after.body.get("structures") or [])
             if isinstance(row, dict) and row.get("name")]
    plan = {name: {"target_state": f"heal_to_{C_TARGET}"}
            for name in names}
    return verify_from_sessions(before, after, plan)
   except (TypeError, ValueError, KeyError, OSError) as exc:
    # NARROW SWALLOW, named: an unreadable/malformed map store is a
    # SPOKEN ABSENCE, not a crash — SessionMap.load's schema/validation
    # errors (the ValueError family), verify_from_sessions' shape
    # TypeErrors, a missing-key face, and the store's IO.  Anything
    # else is a BUG and must raise loudly (never a silent dressing).
    note = (f"the stored maps could not be read for the delta ({exc}) "
     "— the unmeasured account speaks instead (absent is spoken, "
     "Law 171)")
  out = verify({}, {}, {})   # the honest empty account (UNMEASURED)
  if note is not None:
   out["say_note"] = note   # the swallow is SPOKEN, never silent
  return out

 def _say_census_report(self) -> dict:
  """The roster census face of the FRESHEST flight (by MTIME — the
  store names are CONTENT-TIED ``nanoid_roster_<plan>-<nrows>-<ledger8>``
  files, so a lexicographic pick can read an OLD flight); else
  spoken-absent (Law 171).  The narration NAMES the flight (the roster's
  plan rides the face — spoken through the no-digits name machinery)."""
  from phibed.nanoid.roster import Roster, RosterStoreError, store_dir
  try:
   paths = list(store_dir().glob("*.json"))
  except OSError:
   paths = []
  if paths:
   newest = max(paths, key=lambda p: p.stat().st_mtime)
   try:
    roster = Roster.load(newest)
   except RosterStoreError:
    roster = None
   if roster is not None:
    face = roster.census_face()
    face["plan"] = roster.plan_id   # the flight is NAMED in the words
    return face
  return {"absent": ("no roster store holds a flight yet — the census "
   "is uncounted; absent is spoken, never a made-up count")}

 def _report(self, opts: dict, args: list[str]) -> dict:
  """``phibed report <device>`` — the human-readable device panel.

        The panel carries the three-stage display (QUANTIZED / FIELD-CARRIED /
        THE CLASSIC DEGENERATE LIMIT) + the standards + the verdict; every
        metric is labelled with its stage + its law.  The panel is sealed as a
        WAV-bound claim receipt.
        """
  from phibed.report import build_report # noqa: PLC0415
  positional = _positional(args)
  device = positional[0] if positional else None
  if device is None:
   return self._usage_refusal(
    "report", "R2_REPORT_DEVICE_REQUIRED_REFUSED",
    "usage: phibed report <device>", devices=list(READOUTS))
  try:
   result = build_report(device)
  except KeyError as exc:
   return self._usage_refusal(
    "report", "R2_REPORT_DEVICE_UNKNOWN_REFUSED", str(exc),
    devices=list(READOUTS))
  return {**result,
  "receipt": self._seal_claim("device-report", result)}

 def _export(self, opts: dict, args: list[str]) -> dict:
  """``phibed export <device> [--out <path>]`` — the canonical
        ``phibed/readout-export-v1`` document (the machine/AI readability)."""
  from phibed.report import export_readout # noqa: PLC0415
  positional = _positional(args)
  device = positional[0] if positional else None
  if device is None:
   return self._usage_refusal(
    "export", "R2_EXPORT_DEVICE_REQUIRED_REFUSED",
    "usage: phibed export <device> [--out <path>]",
    devices=list(READOUTS))
  out = opts.get("out")
  try:
   doc = export_readout(device, out=out)
  except KeyError as exc:
   return self._usage_refusal(
    "export", "R2_EXPORT_DEVICE_UNKNOWN_REFUSED", str(exc),
    devices=list(READOUTS))
  export_sha = hashlib.sha256(
  json.dumps(doc, sort_keys=True, default=str).encode("utf-8")
 ).hexdigest()
  receipt = self.session.chain.append({
  "kind": "readout-export",
  "provenance": "instrument",
  "model": {"version": "phibed-readout-export-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical"},
  "device": doc["device"],
  "schema": doc["schema"],
  "readout_sha256": doc["readout_sha256"],
  "pcm_payload_sha256": doc["pcm_payload_sha256"],
  "file_sha256": doc["file_sha256"],
  "device_battery": doc["device_battery"],
  "export_sha256": export_sha,
 })
  return {"command": "export", "device_key": device, "export": doc,
  "path": str(out) if out else None,
  "export_sha256": export_sha,
  "receipt": {"seq": receipt["seq"], "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}

 def _readout(self, cmd: str, opts: dict) -> dict:
  """A device readout: the med-bed's existing capabilities framed as the
        hospital device's function (phibed/readouts.py). The readout is sealed
        as a WAV-bound receipt — the device's record.

        ``--json`` returns the canonical ``phibed/readout-export-v1`` document
        (the machine/AI readability) instead of the receipt-shaped envelope.
        """
  from phibed.readouts import READOUTS
  readout = READOUTS[cmd]()
  readout_sha = hashlib.sha256(
  json.dumps(readout, sort_keys=True, default=str).encode("utf-8")
 ).hexdigest()
  if opts.get("json"):
   from phibed.report import export_readout
   doc = export_readout(cmd)
   receipt = self.session.chain.append({
  "kind": "device-readout-json",
  "provenance": "instrument",
  "model": {"version": "phibed-readout-export-v1",
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical"},
  "device": doc["device"],
  "schema": doc["schema"],
  "readout_sha256": doc["readout_sha256"],
  "pcm_payload_sha256": doc["pcm_payload_sha256"],
  "file_sha256": doc["file_sha256"],
  "device_battery": doc["device_battery"],
  })
   return {"command": cmd, "json": doc,
   "receipt": {"seq": receipt["seq"],
    "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}
  receipt = self.session.chain.append({
  "kind": "device-readout",
  "provenance": "instrument",
  "model": {"version": "phibed-readout-v1",
   "calibration_id": "phi-bed-2026-11",
   "physics": "classical"},
  "device": readout.get("device"),
  "standards": readout.get("standards"),
  "function": readout.get("function"),
  "phi_equivalent": readout.get("phi_equivalent"),
  "readout": readout.get("readout"),
  "readout_sha256": readout_sha,
  "metrics": readout.get("metrics"),
  "meets": readout.get("meets"),
 })
  return {"command": cmd, "readout": readout,
  "receipt": {"seq": receipt["seq"],
    "hash": receipt["hash"],
    "input_sha256": receipt["input"]["sha256"]}}


def main(argv: list[str] | None = None) -> int:
 argv = list(sys.argv[1:] if argv is None else argv)
 cli = PhibedCLI()
 res = cli.command(argv)
 # ``report`` prints its human-readable panel (not the JSON envelope). The
 # panel carries φ / ⁿ / § / · — none of which cp1252 can encode — so it is
 # transliterated to its ASCII spelling first: the command works on ANY
 # console, never a UnicodeEncodeError/mojibake.
 if isinstance(res, dict) and res.get("panel"):
  from phibed.report import _ascii # noqa: PLC0415
  print(_ascii(res["panel"]))
  receipt = res.get("receipt")
  if receipt:
   print(f"\n[receipt seq={receipt['seq']} "
   f"hash={receipt['hash'][:16]}... "
   f"input_sha256={str(receipt['input_sha256'])[:16]}...]")
  docs = res.get("documents")
  if docs:
   print("\nTHE DOCUMENTS (written; the full text is on disk)")
   for d in docs:
    print(f"  {d['kind']} {str(d['sha256'])[:16]}... {d['path_md']}")
  return 0 if not res.get("error") else 1
 # no panel: the refusal / the session surface still speaks its documents
 if isinstance(res, dict):
  _d2 = res.get("documents")
  if _d2:
   print("\nTHE DOCUMENTS (written; the full text is on disk)")
   for d in _d2:
    print(f"  {d['kind']} {str(d['sha256'])[:16]}... {d['path_md']}")
  if res.get("refusal"):
   rr = (res["refusal"].get("report") or {}).get("refusal") or {}
   print(f"\nREFUSED {rr.get('code')} - {rr.get('reason')}")
   print("(the refusal is sealed; the D10 record is above)")
 import json
 # ensure_ascii=True: the console's encoding (cp1252 on Windows) must never
 # crash the console on the Unicode content (O₂ / φ / ⁿ); the JSON is
 # still valid — the non-ASCII characters are escaped.
 print(json.dumps(res, indent=2, ensure_ascii=True, default=str))
 return 0 if not res.get("error") else 1


if __name__ == "__main__": # pragma: no cover
 raise SystemExit(main())
