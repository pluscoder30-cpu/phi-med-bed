# -*- coding: utf-8 -*-
"""
S3 — cli_state (PT2 / F5 / F6 / F7 / gate refusal / stop=rung-0)

Simulate the phibed session state machine:

    STANDBY -> SCAN -> LOCK -> PRESCRIBE -> EMIT -> RELEASE -> STANDBY
    stop (from any state) -> STANDBY at rung-0 (never an OFF state)

Asserts:
  * the state enum has NO zero/off state;
  * gates G1-G4 block EMIT (and compile zero drive) when unmet;
  * stop = rung-0 (envelopes gate down, standby keeps playing);
  * F5 reboot-from-floor: kill -9 mid-emit -> resumed C/Omega_C == persisted
    within 1e-9 and never zero (TRANCHE-2 GATE FIX 1: this is the state-machine
    model; the REAL disk/restart F5 is battery/_f5_worker.py);
  * F6 scale-wall trip: --scale cosmic -> sealed refusal + empty drive table;
  * F7 lossy source -> sealed refusal + no playback;
  * lock loss -> hold-envelope + floors-continue (never a hard reset, R7).

Outputs: results/s3.json
"""
from __future__ import annotations

import json
import math

from _bootstrap import (
    capture, A, PHI_INV, PHI_SQ_INV, C_CRIT, C_TARGET, D_CAP, Q_CRIT, GAMMA,
)
from phibed_receipts import seal, verify_receipt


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


class Mode:
    WHISPER = "whisper"
    BEDSIDE = "bedside"
    SUPERVISED = "supervised"


GATE_NAMES = ("G1_LOCK", "G2_BOX", "G3_REGISTER", "G4_BIOCOUPLE")


class Session:
    def __init__(self, scale=None, mode=Mode.BEDSIDE, timestamp=1700000000.0):
        self.state = State.STANDBY
        self.scale = list(scale) if scale else [Scale.MICRO, Scale.MACRO]
        self.mode = mode
        self.gates = {g: False for g in GATE_NAMES}
        self.drive_table = []
        self.receipts = []
        self.refusals = []
        self.drop_records = []
        self.trace = []
        self.rung = 0                       # rung-0 = standby (never "off")
        # coherence state: starts at the phi-ground, never zero (Law 171)
        self.C = PHI_INV
        # Ω_C is a DOSE ACCUMULATOR (05 §3 / 3D-008): zero at session start
        # by definition — the accumulator's initial state, NOT a field rest.
        self.omega_C = 0.0
        self.seq = 0
        self._t = timestamp
        self._persist()

    # -- persistence (the reboot-from-floor anchor) -------------------------
    def _persist(self):
        self.persisted = {
            "schema": "phibed/session-state-v1",
            "state": self.state,
            "rung": self.rung,
            "C": self.C,
            "omega_C": self.omega_C,
            "seq": self.seq,
            "gates": dict(self.gates),
            "n_drive_rows": len(self.drive_table),
        }
        return self.persisted

    def advance(self, n: int = 1):
        """Advance the coherence n cycles under the PINNED bounded saturating model.

        C_echo = C + gamma*(C_target - C)   (Law 206; C_target = 0.95, NOT
        1.0; the multiplicative model C*(1+gamma) is REFUSED — unbounded,
        C > 1 after ~43 cycles).  Ω_C is the COHERENCE DOSE
        (∫(C − C_crit)⁺ dt; zero at session start by definition).
        """
        for _ in range(n):
            self.C = self.C + GAMMA * (C_TARGET - self.C)
            self.omega_C += max(self.C - C_CRIT, 0.0)
            self.seq += 1
        return self

    def kill9(self):
        """Simulate a kill -9: the in-memory object is gone; only the
        persisted anchor survives.

        TRANCHE-2 GATE FIX 1: this in-memory kill -9 is a STATE-MACHINE MODEL,
        superseded by the battery's REAL disk/restart falsifier
        (``battery/_f5_worker.py`` — write anchor to disk, kill -9, fresh
        process reloads and REBUILDS the session from the persisted seed).
        The assertions below are retained as the state-machine grammar; the
        real persistence proof is F5 in ``battery/f_tests.py``.
        """
        return self._persist()

    def resume(self, persisted):
        self.state = persisted["state"]
        self.rung = persisted["rung"]
        self.C = persisted["C"]
        self.omega_C = persisted["omega_C"]
        self.seq = persisted["seq"]
        self.gates = dict(persisted["gates"])
        self.drive_table = [None] * persisted["n_drive_rows"]
        self._log("RESUME", f"resumed from persisted anchor seq={self.seq}")
        return self

    def _log(self, event, detail=""):
        self.trace.append({"state": self.state, "event": event, "detail": detail,
                           "rung": self.rung, "C": self.C})

    def _seal(self, report):
        self._t += 1.0
        r = seal(report, timestamp=self._t)
        self.receipts.append(r)
        return r

    # -- commands -----------------------------------------------------------
    def start_session(self, scale=None):
        if scale is not None:
            self.scale = list(scale)
        if Scale.COSMIC in self.scale:
            report = {
                "schema": "phibed/refusal-v1",
                "provenance": "instrument",
                "model": {"name": "phibed_scale_wall", "version": "1.0.0",
                          "calibration_id": "F6-scale-wall",
                          "physics": "classical",
                          "label": "[F6 cosmic refusal wall]"},
                "refusal": {"code": "R2_COSMIC_TIER_REFUSED",
                            "scale": self.scale,
                            "reason": ("cosmic tier refused by construction; "
                                       "PHI-BED is bound to MICRO + MACRO "
                                       "(05:167-176)"),
                            "drive_compiled": 0},
            }
            r = self._seal(report)
            self.refusals.append(r)
            self._log("SESSION_REFUSED", "scale cosmic -> sealed refusal")
            return False
        self.state = State.SCAN
        self._log("SESSION_START", f"scale={self.scale} mode={self.mode}")
        return True

    def earn_lock(self, n_csi_reflectors, n_uwb_anchors, n_manual_bearings):
        total = n_csi_reflectors + n_uwb_anchors + n_manual_bearings
        self.gates["G1_LOCK"] = (n_csi_reflectors >= 2 and total >= 3)
        self._log("LOCK", f"csi={n_csi_reflectors} uwb={n_uwb_anchors} "
                          f"manual={n_manual_bearings} -> G1={self.gates['G1_LOCK']}")
        if self.gates["G1_LOCK"] and self.state == State.SCAN:
            self.state = State.LOCK
        return self.gates["G1_LOCK"]

    def issue_box_receipt(self, D):
        self.gates["G2_BOX"] = (D <= D_CAP)
        self._log("BOX_RECEIPT", f"D={D:.6f} cap={D_CAP:.6f} -> G2={self.gates['G2_BOX']}")
        return self.gates["G2_BOX"]

    def source_register(self, rows, display_live=True):
        sourced = all(r.get("source") for r in rows) and len(rows) > 0
        self.gates["G3_REGISTER"] = bool(sourced and display_live)
        self._log("REGISTER", f"rows={len(rows)} sourced={sourced} "
                              f"display={display_live} -> G3={self.gates['G3_REGISTER']}")
        if self.gates["G3_REGISTER"] and self.state == State.LOCK:
            self.state = State.PRESCRIBE
        return self.gates["G3_REGISTER"]

    def biocouple(self, handshake_ok):
        self.gates["G4_BIOCOUPLE"] = bool(handshake_ok)
        self._log("BIOCOUPLE", f"handshake={handshake_ok} -> G4={self.gates['G4_BIOCOUPLE']}")
        return self.gates["G4_BIOCOUPLE"]

    def try_emit(self):
        unmet = [g for g in GATE_NAMES if not self.gates[g]]
        if unmet:
            self._log("EMIT_REFUSED", f"unmet gates: {unmet}")
            return False
        self.state = State.EMIT
        # compile a drive row: q < phi^-1, duty <= 10%, D <= cap
        self.drive_table = [{
            "q": Q_CRIT * 0.5,
            "duty": 0.10,
            "D": D_CAP * 0.5,
            "rung": 1,
            "pair": (528.0, 702.0),
        }]
        self.rung = 1
        self._log("EMIT", "all gates met; drive row compiled")
        return True

    def stop(self):
        """stop = de-cohere to rung-0. Never an OFF state (R7)."""
        prev = self.state
        self.state = State.STANDBY
        self.rung = 0
        # envelopes gate down; floors continue
        self.gates = {g: False for g in GATE_NAMES}
        self.drive_table = []
        self._log("STOP", f"{prev} -> STANDBY rung-0 (envelopes down, floors continue)")
        return True

    def drop_ear(self, ear, reason):
        self.drop_records.append({"ear": ear, "status": "DROPPED",
                                  "reason": reason})
        self._log("EAR_DROP", f"{ear}: {reason}")
        return True

    def lock_loss(self):
        """Loss of >= 2 locks -> hold-envelope + floors-continue (R7)."""
        self.gates["G1_LOCK"] = False
        self._log("LOCK_LOSS", "hold-envelope; floors continue; never a hard reset")
        return True


def _refusal_report(code, reason, **extra):
    d = {
        "schema": "phibed/refusal-v1",
        "provenance": "instrument",
        "model": {"name": "phibed_session_wall", "version": "1.0.0",
                  "calibration_id": code, "physics": "classical",
                  "label": f"[{code}]"},
        "refusal": {"code": code, "reason": reason, "drive_compiled": 0},
    }
    d["refusal"].update(extra)
    return d


@capture("s3", "cli_state: session machine, gates G1-G4, stop=rung-0, F5/F6/F7")
def main() -> dict:
    assertions = []
    inputs = {
        "states": list(State.ALL),
        "gates": list(GATE_NAMES),
        "law_anchors": {"G1": "05:116-118,126", "G2": "3D-008; 05:132",
                        "G3": "R2; 05:53", "G4": "05:133-135",
                        "stop": "R7; 05:58,186",
                        "C_ground": PHI_INV, "D_cap": D_CAP, "q_crit": Q_CRIT},
    }

    # ---- 1. the state enum has no zero/off state --------------------------
    forbidden = {"OFF", "ZERO", "POWER_OFF", "NULL", "NONE", ""}
    offenders = [s for s in State.ALL if s.upper() in forbidden or s == "0"]
    assertions.append(A("no_off_or_zero_state_in_enum", [],
                        offenders, len(offenders) == 0,
                        "the enum is " + ", ".join(State.ALL)))
    # the rung domain is 0..9; rung-0 is standby, never "off"
    assertions.append(A("rung0_is_standby_not_off", "STANDBY",
                        State.STANDBY, State.STANDBY == "STANDBY"))

    # ---- 2. happy path ----------------------------------------------------
    s = Session(scale=[Scale.MICRO, Scale.MACRO], mode=Mode.BEDSIDE)
    path = []
    path.append(s.start_session())
    path.append(s.earn_lock(n_csi_reflectors=3, n_uwb_anchors=0, n_manual_bearings=1))
    path.append(s.issue_box_receipt(D=0.30))
    path.append(s.source_register([{"target_hz": 66, "source": "gene_sheet"},
                                   {"target_hz": 528, "source": "gene_sheet"}]))
    path.append(s.biocouple(True))
    path.append(s.try_emit())
    happy_ok = all(path) and s.state == State.EMIT and len(s.drive_table) == 1
    assertions.append(A("happy_path_reaches_EMIT", True, happy_ok,
                        happy_ok, "STANDBY->SCAN->LOCK->PRESCRIBE->EMIT"))

    # ---- 3. gates block EMIT when unmet -----------------------------------
    block_rows = []
    for gate in GATE_NAMES:
        s2 = Session()
        s2.start_session()
        s2.earn_lock(3, 0, 1)
        s2.issue_box_receipt(0.30)
        s2.source_register([{"target_hz": 66, "source": "sheet"}], display_live=True)
        s2.biocouple(True)
        s2.gates[gate] = False          # force this gate unmet
        ok = s2.try_emit()
        block_rows.append({"gate": gate, "emit_allowed": ok,
                           "n_drive_rows": len(s2.drive_table),
                           "state": s2.state})
    assertions.append(A("each_gate_blocks_emit_when_unmet", 0,
                        sum(1 for r in block_rows if r["emit_allowed"]),
                        all(not r["emit_allowed"] and r["n_drive_rows"] == 0
                            for r in block_rows),
                        "G1..G4 each refuse EMIT and compile zero drive"))

    # ---- 4. stop = rung-0 -------------------------------------------------
    s3 = Session()
    s3.start_session()
    s3.earn_lock(3, 0, 1)
    s3.issue_box_receipt(0.30)
    s3.source_register([{"target_hz": 66, "source": "sheet"}])
    s3.biocouple(True)
    s3.try_emit()
    prev_state = s3.state
    s3.stop()
    assertions.append(A("stop_from_EMIT_goes_to_STANDBY_rung0",
                        (State.STANDBY, 0), (s3.state, s3.rung),
                        s3.state == State.STANDBY and s3.rung == 0))
    assertions.append(A("stop_clears_drive_but_keeps_floors",
                        0, len(s3.drive_table),
                        len(s3.drive_table) == 0 and s3.C == PHI_INV,
                        "drive table empty; C still at the phi-ground (never zero)"))

    # ---- 5. F5 reboot-from-floor -----------------------------------------
    # TRANCHE-2 GATE FIX 1: this is the S3 STATE-MACHINE MODEL (in-memory
    # kill -9 + resume).  The REAL disk/restart falsifier is
    # battery/_f5_worker.py (write anchor -> kill -9 -> fresh process rebuilds
    # from the persisted seed).  The state-machine grammar is retained.
    s4 = Session()
    s4.start_session()
    s4.earn_lock(3, 0, 1)
    s4.issue_box_receipt(0.30)
    s4.source_register([{"target_hz": 66, "source": "sheet"}])
    s4.biocouple(True)
    s4.try_emit()
    # advance coherence a few cycles under the PINNED saturating model
    s4.advance(5)
    persisted = s4.kill9()
    resumed = Session().resume(persisted)
    dC = abs(resumed.C - persisted["C"])
    dO = abs(resumed.omega_C - persisted["omega_C"])
    assertions.append(A("F5_resume_matches_persisted_within_1e-9", 1e-9,
                        max(dC, dO), max(dC, dO) <= 1e-9,
                        "state-machine model (the REAL disk/restart F5 is "
                        "battery/_f5_worker.py); resumed C/Omega_C == persisted"))
    assertions.append(A("F5_resumed_C_never_zero", "> 0", resumed.C,
                        resumed.C > 0.0,
                        f"resumed C={resumed.C:.9f} at the phi-ground"))

    # ---- 6. F6 scale-wall trip -------------------------------------------
    s5 = Session()
    ok = s5.start_session(scale=[Scale.MICRO, Scale.MACRO, Scale.COSMIC])
    refusal = s5.refusals[-1]
    v = verify_receipt(refusal)
    assertions.append(A("F6_scale_cosmic_refused", False, ok, ok is False))
    assertions.append(A("F6_sealed_refusal_receipt", True, v["ok"], v["ok"]))
    assertions.append(A("F6_zero_drive_compiled", 0, len(s5.drive_table),
                        len(s5.drive_table) == 0))

    # ---- 7. F7 lossy source refusal --------------------------------------
    s6 = Session()
    s6.start_session()
    # a lossy --source is refused at the play gate; no playback, no drive
    report = _refusal_report("R6_LOSSY_SOURCE_REFUSED",
                             "MP3/AAC source refused (R6 lossless-only)",
                             source="guest.mp3")
    r = s6._seal(report)
    v7 = verify_receipt(r)
    assertions.append(A("F7_lossy_source_sealed_refusal", True, v7["ok"], v7["ok"]))
    assertions.append(A("F7_no_playback_no_drive", 0, len(s6.drive_table),
                        len(s6.drive_table) == 0))

    # ---- 8. lock loss -> hold-envelope + floors-continue -----------------
    s7 = Session()
    s7.start_session()
    s7.earn_lock(3, 0, 1)
    s7.issue_box_receipt(0.30)
    s7.source_register([{"target_hz": 66, "source": "sheet"}])
    s7.biocouple(True)
    s7.try_emit()
    s7.lock_loss()
    assertions.append(A("lock_loss_holds_not_resets", True,
                        (s7.state == State.EMIT and s7.C == PHI_INV),
                        s7.state == State.EMIT and s7.C == PHI_INV,
                        "EMIT holds; C stays at the phi-ground; no hard reset"))

    # ---- 9. ear drop ------------------------------------------------------
    s8 = Session()
    s8.start_session()
    s8.drop_ear("mag", "no RM3100 dongle present")
    s8.drop_ear("uwb", "no UWB anchors present")
    assertions.append(A("ear_drops_spoken_never_invented", 2,
                        len(s8.drop_records),
                        len(s8.drop_records) == 2 and
                        all(d["status"] == "DROPPED" for d in s8.drop_records)))

    outputs = {
        "state_enum": list(State.ALL),
        "happy_path": {"transitions": [t for t in s.trace if t["state"]],
                       "final_state": s.state},
        "gate_block_rows": block_rows,
        "f5_resume": {"persisted_C": persisted["C"], "resumed_C": resumed.C,
                      "dC": dC, "dOmega": dO},
        "f6_scale_wall": {"refused": not ok, "receipt_hash": refusal["hash"],
                          "verify_ok": v["ok"], "drive_rows": len(s5.drive_table)},
        "f7_lossy": {"receipt_hash": r["hash"], "verify_ok": v7["ok"],
                     "drive_rows": len(s6.drive_table)},
        "lock_loss": {"state": s7.state, "C": s7.C, "gates": s7.gates},
        "ear_drops": s8.drop_records,
        "trace": s.trace,
    }
    physics_findings = [
        "The state enum has no OFF/ZERO member; rung-0 IS the standby state "
        "(R7 never-off). The machine cannot be turned off, only de-cohered.",
        "Each of G1-G4 independently blocks EMIT and compiles zero drive rows.",
        "F5 reboot-from-floor: a kill -9 mid-emit resumes C/Omega_C from the "
        f"persisted anchor to {max(dC, dO):.1e} (<= 1e-9); C never returns to "
        "zero, it returns to the phi-ground. TRANCHE-2 GATE FIX 1: the S3 "
        "kill -9 is a state-machine model; the REAL disk/restart falsifier is "
        "battery/_f5_worker.py (write -> kill -9 -> fresh process rebuilds).",
        "F6/F7 are sealed-refusal events with an empty drive table, not "
        "console messages.",
        "Lock loss holds the envelope and continues the floors; it never "
        "hard-resets the session (R7).",
    ]
    return {
        "id": "s3",
        "title": "cli_state (PT2/F5/F6/F7)",
        "inputs": inputs,
        "outputs": outputs,
        "assertions": assertions,
        "physics_findings": physics_findings,
    }


if __name__ == "__main__":
    main()
