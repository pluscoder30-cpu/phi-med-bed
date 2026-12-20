# -*- coding: utf-8 -*-
"""Prove the device readouts: each device DOES its function + reads it back,
and the standards in its class are met by the build's existing assertions.

Phase 5 extends the prove to the FULL device list (the 7 existing + the 21
new = the spec §3 table's ~30): every readout carries the readouts.py pattern
+ the declaration (the rung's coherence + the standard + the verdict), the
rung lane is the exact 528·φⁿ ladder, and the CLI seals a WAV-bound receipt.
The prove also runs the unknown scanning lane + the analyzer (the four
outcomes).
"""
import json
import tempfile
from pathlib import Path

from phibed import C_CRIT, F_BASE, PHI
from phibed.carrier import Carrier
from phibed.readouts import READOUTS, _rung_lane
from phibed.cli import PhibedCLI, COMMANDS

#: The new device readouts (the spec §3 table's "new" rows).
NEW_DEVICES = (
    "xray", "ophthalmoscope", "otoscope",
    "ekg", "defibrillator", "heart_lung", "iabp",
    "anesthesia", "oxygen_concentrator", "nebulizer", "suction", "abg",
    "blood_glucose", "glucose_meter", "thermometer", "patient_warmer",
    "distillation", "infusion_pump", "electrosurgical", "stethoscope",
    "pulse_oximeter",
)


def main() -> int:
    assert set(READOUTS) <= set(COMMANDS), "every readout must be a CLI command"
    results = {}
    _carrier = Carrier()
    with tempfile.TemporaryDirectory() as td:
        cli = PhibedCLI(chain_path=Path(td) / "chain.jsonl",
                        chain_dir=Path(td) / "sessions")
        for cmd, fn in READOUTS.items():
            r = fn()
            # the readouts.py pattern
            for key in ("device", "standards", "function", "phi_equivalent",
                        "readout", "metrics", "meets"):
                assert key in r and r[key], (cmd, key)
            # EVERY readout carries the [PREDICTED] declaration (the device
            # conversion is the field's coherence, never a physical claim)
            assert "declaration" in r, cmd
            assert "[PREDICTED]" in r["declaration"], cmd
            # the new devices carry the rung lane
            if cmd in NEW_DEVICES:
                lanes = r["readout"]["rung_lane"]
                assert [lane["rung"] for lane in lanes] == list(r["rungs"]), cmd
                for lane in lanes:
                    assert lane["rung_hz"] == _carrier.rung_hz(lane["rung"]), cmd
                    assert lane["depth"] == _carrier.depth(lane["rung"]), cmd
                    assert lane["coherence"] > C_CRIT, cmd
                    assert lane["floor"] > 0.0, cmd
            dispatched = cli.command([cmd])
            assert "error" not in dispatched, (cmd, dispatched)
            assert dispatched["receipt"]["input_sha256"], cmd
            # CONTENT assertion: a readout must carry the real computed data,
            # not an empty register / a labeled-but-unread quantity.
            register = (r.get("readout", {}).get("tissue_contrast")
                        or r.get("readout", {}).get("metabolic")
                        or r.get("readout", {}).get("internal")
                        or r.get("readout", {}).get("register"))
            if register is not None:
                assert register.get("n_targets", 0) > 0, (
                    f"{cmd}: the register readout carries no targets")
            if cmd == "mri":
                ear = r["readout"]["wave_ear"]
                assert ear["status"] == "LIVE" and ear["chapter"] is not None, (
                    f"{cmd}: the wave-ear readback is not live")
                assert r["readout"]["spatial"]["voxel_size_m"] > 0, cmd
            if cmd == "life_support":
                assert r["readout"]["C_model"]["n_cycles"] == 100, cmd
                assert r["readout"]["C_model"]["f3_violations"] == [], cmd
                assert "OFF" not in r["readout"]["state_enum"], cmd
            results[cmd] = {
                "device": r["device"],
                "function": r["function"],
                "standards": r["standards"],
                "phi_equivalent": list(r["phi_equivalent"].keys()),
                "metrics": list(r["metrics"].keys()),
                "rungs": r.get("rungs"),
                "meets": r["meets"],
                "receipt_seq": dispatched["receipt"]["seq"],
                "receipt_input_sha256": dispatched["receipt"]["input_sha256"],
            }
        # the unknown scanning lane + the analyzer (the four outcomes)
        from phibed.unknown.analyzer import (
            OUTCOME_DIFFERENT_LAW_TYPE, OUTCOME_KNOWN_LAW,
            OUTCOME_OTHER_DIMENSION, OUTCOME_UNDISCOVERED_EMERGENT_LAW, analyze)
        from phibed.unknown.scanner import field_reading, scan
        known = analyze(scan(field_reading())["signature"])
        assert known["outcome"] == OUTCOME_KNOWN_LAW, known
        unknown = analyze(scan(field_reading(carriers=[1234.5]))["signature"])
        assert unknown["outcome"] == OUTCOME_UNDISCOVERED_EMERGENT_LAW, unknown
        other = analyze(scan(field_reading(carriers=[1234.5],
                                            self_similar_ratio=2.0))
                        ["signature"])
        assert other["outcome"] == OUTCOME_OTHER_DIMENSION, other
        diff = analyze(scan(field_reading(carriers=[]))["signature"])
        assert diff["outcome"] == OUTCOME_DIFFERENT_LAW_TYPE, diff
        # the review-gate holes: the PARTIAL match + the RATIO-FIRST check +
        # the empty signature's spoken absence
        partial = analyze(scan(field_reading(
            carriers=[528.0, 1234.5]))["signature"])
        assert partial["outcome"] != OUTCOME_KNOWN_LAW, partial
        ratio_first = analyze(scan(field_reading(
            carriers=[528.0], self_similar_ratio=2.0))["signature"])
        assert ratio_first["outcome"] == OUTCOME_OTHER_DIMENSION, ratio_first
        empty = scan(field_reading(carriers=[]))
        assert empty["verdict"] == "UNKNOWN" and empty["no_signature"] is True
        unknown_cmd = cli.command(["unknown"])
        assert "error" not in unknown_cmd, unknown_cmd
        assert unknown_cmd["receipt"]["input_sha256"]
        assert unknown_cmd["scan"]["verdict"] == "KNOWN"
        assert unknown_cmd["analysis"]["outcome"] == OUTCOME_KNOWN_LAW
        results["unknown"] = {
            "verdict": unknown_cmd["scan"]["verdict"],
            "outcome": unknown_cmd["analysis"]["outcome"],
            "receipt_seq": unknown_cmd["receipt"]["seq"],
        }
    # ensure_ascii=True: the console's encoding (cp1252 on Windows) must never
    # crash the prove on the Unicode content (O₂ / φ / ⁿ); the JSON is still
    # valid — the non-ASCII characters are escaped.
    print(json.dumps(results, indent=2, ensure_ascii=True, default=str))
    n_new = sum(1 for k in READOUTS if k in NEW_DEVICES)
    print(f"\n[readouts] {len(READOUTS)}/{len(READOUTS)} device readouts "
            f"({len(READOUTS) - n_new} existing + {n_new} new) DO their "
            f"function + read it back + seal a WAV-bound receipt; the unknown "
            f"lane reports the known signature + the analyzer's four outcomes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
