# phibed/tests/test_p0_cli_surface.py
# -*- coding: utf-8 -*-
"""The P0 audit fixes (A/B/C): the CLI's manifest-derived command surface +
the readouts' human (``report``) + machine (``--json`` / ``export``)
readability.

A. The ten manifest commands (``chapters`` / ``lanes`` / ``comb`` / ``pairs``
 / ``fano`` / ``duty`` / ``codec`` / ``derive`` / ``anchors``) + ``report`` /
 ``export`` are on the CLI surface; each manifest command seals a WAV-bound
 claim receipt; ``battery`` gains ``--corporate`` / ``--devices`` /
 ``--device <key>``.
B. ``report <device>`` renders the three-stage display (QUANTIZED /
 FIELD-CARRIED / THE CLASSIC DEGENERATE LIMIT) + the standards + the
 ``[PREDICTED]`` verdict.
C. ``--json`` + ``export <device>`` write the canonical
 ``phibed/readout-export-v1`` document: the schema, the device, the
 standards, the readout, the metrics, the declaration, the verdict, the
 ``readout_sha256`` (the SAME hash the CLI's device-readout receipt seals),
 the manifest's ``pcm_payload_sha256`` / ``file_sha256``, and the
 device-battery verdicts.

The constants are the build's corrected anchors (PHI / C_CRIT / C_TARGET /
GAMMA / D_CAP / Q_CRIT); the floor is phi^-1, never zero (Law 171).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, D_CAP, F_BASE, GAMMA, PHI, PHI_INV, Q_CRIT
from phibed.cli import CAMPAIGN_COMMANDS, COMMANDS, PhibedCLI
from phibed.campaign import (
 anchors, chapters, codec, comb, derive, duty, fano, lanes, pairs)
from phibed.readouts import READOUTS, _manifest
from phibed.report import EXPORT_SCHEMA, THREE_STAGE_COLUMNS

#: The nine non-derive manifest commands (the derive surface is separate).
MANIFEST_COMMANDS = ("chapters", "lanes", "comb", "pairs", "fano", "duty",
      "codec", "anchors")


@pytest.fixture()
def cli(tmp_path: Path) -> PhibedCLI:
 """A CLI over a throwaway chain (the receipts never touch the campaign)."""
 return PhibedCLI(chain_path=tmp_path / "chain.jsonl",
      chain_dir=tmp_path / "sessions")


# -- A: the CLI surface ------------------------------------------------------
def test_the_cli_surface_carries_the_manifest_commands():
 """The ten manifest commands + report/export are on the CLI surface, and
 every device readout is a command."""
 for cmd in MANIFEST_COMMANDS + ("derive", "report", "export"):
  assert cmd in COMMANDS, cmd
 assert set(CAMPAIGN_COMMANDS) == set(MANIFEST_COMMANDS + ("derive",))
 assert set(READOUTS) <= set(COMMANDS)


def test_chapters_is_the_manifest_chapter_map():
 """The 5 chapters() + the weights + the golden point + the climax event."""
 c = chapters()
 man = _manifest()["chapter_map"]
 assert c["weights_percent_1dp"] == [6.1, 9.9, 16.0, 25.9, 42.0]
 assert c["weights_rounded_sum_pct"] == 99.9
 assert c["golden_point_min"] == pytest.approx(man["golden_point_min"])
 assert c["golden_point_min"] == pytest.approx(PHI_INV * 60.0)
 assert c["climax_event"]["name"] == "CLIMAX reprise (golden point)"
 assert c["climax_event"]["chapter"] == 5
 assert len(c["chapters"]) == 5
 assert c["validation"] == []


def test_lanes_is_the_verbatim_l_r_split():
 """L (room-field): 6 gene carriers + 11 Schumann loops + the AM; R
 (contact/bone): 10x 528*phi^k + the invariant + the AM ladder."""
 block = lanes()
 assert block["verbatim"] is True
 l = block["lanes"]
 assert list(l) == ["L_room_field", "R_contact_bone"]
 L, R = l["L_room_field"], l["R_contact_bone"]
 assert len(L["carriers_hz"]) == 17   # 6 gene + 11 Schumann
 assert len(L["schumann_macro_loops_hz"]) == 11
 assert len(L["gene_pairs"]) == 5
 assert "phi^-k" in L["am"]
 assert len(R["carriers_hz"]) == 10
 assert R["ladder_invariant_hz"] == pytest.approx(528.0 * PHI ** 9)
 assert R["ladder_invariant_hz"] == pytest.approx(40134.946166, rel=1e-9)
 assert "phi^-k" in R["am"]


def test_comb_is_the_528_phi_ladder_plus_the_invariant():
 """The comb() reuses readouts._comb_ladder + carries the invariant."""
 c = comb()
 assert c["n_frequencies"] == 10
 assert c["comb_invariant_hz"] == pytest.approx(528.0 * PHI ** 9)
 assert c["temporal_frequencies_hz"][0] == pytest.approx(528.0)
 assert c["temporal_frequencies_hz"][-1] == pytest.approx(528.0 * PHI ** 9)
 assert c["max_frequency_hz"] == pytest.approx(528.0 * PHI ** 9)


def test_pairs_are_the_528_shift_gene_pairs():
 """The 5 gene pairs(), each a 528-shift (hi - lo = the target)."""
 p = pairs()["gene_pairs"]
 assert p == {"66": [594.0, 528.0], "174": [702.0, 528.0],
     "360": [888.0, 528.0], "415": [943.0, 528.0],
     "528": [1056.0, 528.0]}
 for target, (hi, lo) in p.items():
  assert hi - lo == float(target)


def test_fano_is_5_percent_plus_the_per_target_tolerance():
 """The Fano BW is 5 % of the gene target on every drive-table row."""
 f = fano()
 assert f["tolerance_fraction"] == 0.05
 assert f["per_target"]
 for row in f["per_target"]:
  assert row["tolerance_hz"] == pytest.approx(0.05 * row["target_hz"])


def test_duty_gate_plus_the_read_window_floor_drone():
 """The 10 % duty gate + the phi^-1 floor drone (never a null, Law 171)."""
 d = duty()
 assert d["duty"]["fraction"] == 0.1
 assert d["duty"]["burst_s"] == 0.1
 assert d["duty"]["cycle_s"] == 1.0
 drone = d["floor_drone"]
 assert drone["carrier_hz"] == 7.83
 assert drone["amplitude_relative_to_drive"] == pytest.approx(PHI_INV)
 assert drone["amplitude_L_fs"] > 0.0
 assert drone["amplitude_R_fs"] > 0.0
 assert "54-deck" in drone["deck"]


def test_codec_is_two_layer_with_dbw_digits_one_to_nine():
 """The classical carrier + the DBW bridge (digits 1-9, phi^(d-1), no 0)."""
 c = codec()
 assert [layer["layer"] for layer in c["codec_architecture"]["layers"]] == [
  "classical_carrier", "field_bridge"]
 assert c["digits"] == list(range(1, 10))
 assert c["digit_weights"] == [PHI ** (d - 1) for d in range(1, 10)]
 assert c["no_zero"] is True
 assert c["codec_architecture"]["declaration"].startswith(
  "the PCM WAV is the classical carrier layer")


def test_anchors_agree_with_the_phibed_bindings():
 """The manifest's anchors() + the phibed bindings agree; the constants are
 the corrected anchors (C_CRIT = 0.563263, never phi^-1)."""
 a = anchors()
 assert a["agrees"] is True, a["agreement"]
 b = a["phibed_bindings"]
 assert b["PHI"] == PHI
 assert b["PHI_INV"] == PHI_INV
 assert b["C_CRIT"] == C_CRIT == 0.563263
 assert b["C_TARGET"] == C_TARGET == 0.95
 assert b["GAMMA"] == GAMMA == 0.0118
 assert b["D_CAP"] == D_CAP == pytest.approx(1.0 - C_CRIT)
 assert b["Q_CRIT"] == Q_CRIT == PHI_INV
 assert b["F_BASE"] == F_BASE == 528.0
 assert a["anchors"]["ladder_invariant_hz"] == pytest.approx(
  528.0 * PHI ** 9)


def test_derive_reports_the_declared_derivations():
 """``derive --which all`` reports both declared derivations; a bad
 ``--which`` is REFUSED (ValueError)."""
 d = derive(which="all")
 assert set(d["derivations"]) == {"48k_roomlane", "30min_sleep"}
 man = _manifest()["derivations"]
 for key, entry in d["derivations"].items():
  assert entry["declared"]["pcm_payload_sha256"] == \
   man[key]["pcm_payload_sha256"]
  assert entry["declared"]["file_sha256"] == man[key]["file_sha256"]
  assert entry["function"].startswith("gen.gen_phi_one.")
 with pytest.raises(ValueError, match="unknown"):
  derive(which="bogus")


@pytest.mark.parametrize("cmd", MANIFEST_COMMANDS)
def test_each_manifest_command_dispatches_and_seals_a_claim(cmd, cli):
 """Each manifest command dispatches + seals a WAV-bound claim receipt."""
 r = cli.command([cmd])
 assert "error" not in r, r
 assert r["receipt"]["hash"]
 assert r["receipt"]["input_sha256"] == cli.wav_sha


def test_derive_dispatches_and_never_crashes_on_a_bad_which(cli):
 """``derive --which <48k|30min|all>`` dispatches; a bad value is an error,
 never a crash."""
 ok = cli.command(["derive", "--which", "48k"])
 assert "error" not in ok
 assert set(ok["derivations"]) == {"48k_roomlane"}
 bad = cli.command(["derive", "--which", "bogus"])
 assert "error" in bad


def test_battery_gains_corporate_devices_and_device(cli):
 """``battery --corporate`` (A1-A24) / ``--devices`` (21) / ``--device
 <key>`` dispatch + pass; an unknown device key is an error."""
 corp = cli.command(["battery", "--corporate"])
 assert corp["pass"] is True
 assert corp["n_pass_rows"] == corp["n_rows"] == 24
 devs = cli.command(["battery", "--devices"])
 assert devs["n_devices"] == devs["n_pass_devices"] == 21
 one = cli.command(["battery", "--device", "xray"])
 assert one["pass"] is True
 assert one["n_pass_rows"] == one["n_rows"]
 bad = cli.command(["battery", "--device", "not_a_device"])
 assert "error" in bad


def test_the_battery_summary_lists_the_corporate_rows_dynamically(cli):
 """The summary's ``corporate_rows`` track the battery's own rows (A1-A24),
 never a hardcoded count that drifts from the battery."""
 from battery.corporate_battery import ROWS # noqa: PLC0415
 s = cli.command(["battery"])
 assert s["corporate_rows"] == [row[0] for row in ROWS]
 assert s["corporate_rows"][0] == "A1"
 assert s["corporate_rows"][-1] == "A24"


# -- B: the human-readable report -------------------------------------------
def test_report_renders_the_three_stage_display_and_the_verdict(cli):
 """``report <device>`` carries the three-stage display + the standards +
 the ``[PREDICTED]`` verdict (every metric labelled with its stage/law)."""
 r = cli.command(["report", "mri"])
 assert "error" not in r, r
 panel = r["panel"]
 for col in THREE_STAGE_COLUMNS:
  assert col in panel, col
 assert "IEC 60601-2-33" in panel
 assert "METRICS (stage" in panel
 assert "DECLARATION" in panel
 assert r["verdict"] == "[PREDICTED]"
 assert "[PREDICTED]" in panel
 assert r["receipt"]["input_sha256"] == cli.wav_sha


def test_report_refuses_an_unknown_device(cli):
 """An unknown device is an error that names the device surface."""
 r = cli.command(["report", "not_a_device"])
 assert "error" in r
 assert set(r["devices"]) == set(READOUTS)


def test_every_report_panel_transliterates_to_pure_ascii(cli):
 """The console path is cp1252-safe: every device's panel transliterates to
 pure ASCII (the φ / ⁿ / § / · render as their ASCII spellings), so
 ``print(panel)`` never raises a UnicodeEncodeError on ANY console."""
 from phibed.report import _ascii # noqa: PLC0415
 for device in READOUTS:
  panel = cli.command(["report", device])["panel"]
  out = _ascii(panel)
  out.encode("ascii") # raises if any non-ASCII survives
  assert "PHI-BED DEVICE READOUT" in out


def test_the_report_floor_is_never_printed_as_zero(cli):
 """A sub-1e-6 magnitude (the lane's floor 1e-300) reads its true value,
 never the visually-zero ``0.000000`` (Law 171)."""
 from phibed.report import _fmt, _fmt_number # noqa: PLC0415
 assert _fmt(1e-300) == "1e-300"
 assert _fmt_number(1e-300) == "1e-300"
 assert _fmt(0.0) == "0.000000"   # a true zero reads zero
 assert _fmt(0.95) == "0.950000"
 panel = cli.command(["report", "ekg"])["panel"]
 assert "floor 1e-300 (never zero, Law 171)" in panel
 assert "floor 0.000000 (never zero, Law 171)" not in panel


# -- C: the machine/AI readability ------------------------------------------
def test_readout_json_is_the_export_document(cli):
 """``<device> --json`` returns the canonical readout-export-v1 document
 with every declared field + the manifest's hashes."""
 r = cli.command(["distillation", "--json"])
 assert "error" not in r, r
 doc = r["json"]
 assert doc["schema"] == EXPORT_SCHEMA
 for key in ("device", "standards", "readout", "metrics", "declaration",
    "verdict", "readout_sha256", "pcm_payload_sha256",
    "file_sha256", "device_battery"):
  assert key in doc, key
 assert doc["verdict"] == "[PREDICTED]"
 man = _manifest()
 assert doc["pcm_payload_sha256"] == man["pcm_payload_sha256"]
 assert doc["file_sha256"] == man["file_sha256"]
 assert doc["device_battery"]["row_verdicts"]


def test_export_writes_the_canonical_document(cli, tmp_path):
 """``export <device> --out`` writes the document; its readout_sha256 is
 the SAME hash the CLI's device-readout receipt seals (the full readout)."""
 out = tmp_path / "distillation_export.json"
 r = cli.command(["export", "distillation", "--out", str(out)])
 assert "error" not in r, r
 assert out.exists()
 doc = json.loads(out.read_text(encoding="utf-8"))
 assert doc["schema"] == EXPORT_SCHEMA
 assert doc["readout_sha256"] == r["export"]["readout_sha256"]
 full = hashlib.sha256(json.dumps(
  READOUTS["distillation"](), sort_keys=True,
  default=str).encode("utf-8")).hexdigest()
 nested = hashlib.sha256(json.dumps(
  READOUTS["distillation"]()["readout"], sort_keys=True,
  default=str).encode("utf-8")).hexdigest()
 assert doc["readout_sha256"] == full
 assert doc["readout_sha256"] != nested
 assert doc["device_battery"]["row_verdicts"]


def test_export_refuses_an_unknown_device(cli):
 """An unknown device is an error that names the device surface."""
 r = cli.command(["export", "not_a_device"])
 assert "error" in r
 assert set(r["devices"]) == set(READOUTS)


# -- D: the audit's classifier / floor / provenance / verdict fixes ----------
def test_the_floor_metric_reads_the_phi_ground_stage(cli):
 """The floor's metric line carries the φ-ground stage (Law 171, never zero)
 — the OPPOSITE of the classic degenerate limit (the zero is the misread)."""
 from phibed.report import PHI_GROUND_STAGE # noqa: PLC0415
 panel = cli.command(["report", "life_support"])["panel"]
 assert "THE φ-GROUND (NEVER ZERO)" in panel
 assert "[THE CLASSIC DEGENERATE LIMIT]" not in panel
 assert PHI_GROUND_STAGE in panel


def test_the_comb_carries_the_manifests_f_hz_verbatim():
 """The comb's temporal frequencies are the manifest's ``f_hz`` VERBATIM
 (the generator's declared double, never a 6-dp rounded copy)."""
 from phibed.readouts import _comb_ladder # noqa: PLC0415
 man = _manifest()
 ladder = _comb_ladder()
 assert ladder["temporal_frequencies_hz"] == [c["f_hz"] for c in man["comb"]]
 assert ladder["temporal_frequencies_hz"][1] == 854.3219460599445
 assert ladder["max_frequency_hz"] == man["comb"][-1]["f_hz"]


def test_the_cli_claim_receipts_carry_instrument_provenance(cli):
 """A fresh CLI session's claim receipts carry ``provenance='instrument'``
 (never the seal's ``unknown`` default)."""
 cmds = (["seed"], ["room"], ["people"], ["unknown"], ["helix"],
   ["report", "ekg"], ["export", "ekg"], ["nanobots"], ["ekg"])
 for argv in cmds:
  r = cli.command(argv)
  assert "error" not in r, (argv, r)
  assert r["receipt"]["hash"], argv
  receipt = cli.chain.last()
  assert receipt["provenance"] == "instrument", (
   argv, receipt["provenance"])


def test_simulated_is_a_verdict_code():
 """``[DECLARED]`` is a verdict code (the nanobot heal's honesty): a
 ``[DECLARED]`` declaration exports its verdict, never ``None``."""
 from phibed.nanobots.report import build_nanobot_report # noqa: PLC0415
 from phibed.report import VERDICT_CODES, _verdict # noqa: PLC0415
 assert "[DECLARED]" in VERDICT_CODES
 rep = build_nanobot_report({"refused": True})
 assert "[DECLARED]" in rep["declaration"]
 assert _verdict(rep["declaration"]) == "[DECLARED]"


def test_derive_hashes_the_on_disk_artifact_by_default():
 """``derive`` without ``--verify`` still carries the on-disk artifact's
 hashes + the match (the surface is hash-bound, never bytes-only)."""
 d = derive(which="all")
 assert d["ok"] is True, d
 man = _manifest()["derivations"]
 for key, entry in d["derivations"].items():
  if entry["present"]:
   assert entry["pcm_payload_sha256"] == man[key]["pcm_payload_sha256"]
   assert entry["file_sha256"] == man[key]["file_sha256"]
   assert entry["hashes_match"] is True


def test_battery_full_binds_the_campaign_master(cli, monkeypatch):
 """``battery --full`` binds the campaign master (or states the binding),
 never a silent run against the SIMS sample."""
 import battery.f_tests as f_tests # noqa: PLC0415
 seen: dict = {}

 def fake_run(wav, manifest):
  seen["wav"] = str(wav)
  seen["manifest"] = str(manifest)
  return {}

 monkeypatch.setattr(f_tests, "run_f_tests", fake_run)
 r = cli.command(["battery", "--full"])
 assert "error" not in r, r
 assert seen["wav"].endswith("PHI_ONE_MASTER.wav"), seen
 assert seen["manifest"].endswith("PHI_ONE_MANIFEST.json"), seen
 assert "campaign master" in r["binding"]


def test_usage_edges_seal_their_refusals(cli):
    """The CLI usage edges seal a refusal receipt (the contract: EVERY
    refusal produces a sealed, chain-bound receipt)."""
    for cmd_args, want_code in (
        (["battery", "--device", "not_a_device"],
         "R2_BATTERY_DEVICE_UNKNOWN_REFUSED"),
        (["report", "not_a_device"], "R2_REPORT_DEVICE_UNKNOWN_REFUSED"),
        (["report"], "R2_REPORT_DEVICE_REQUIRED_REFUSED"),
        (["export"], "R2_EXPORT_DEVICE_REQUIRED_REFUSED"),
        (["export", "not_a_device"], "R2_EXPORT_DEVICE_UNKNOWN_REFUSED"),
        (["derive", "--which", "bogus"], "R2_DERIVE_WHICH_REFUSED"),
    ):
        r = cli.command(cmd_args)
        assert "error" in r, (cmd_args, r)
        assert r["refusal_code"] == want_code, (cmd_args, r)
        assert r["refusal"]["schema"] == "phibed/receipt-v1", cmd_args
        assert (r["refusal"]["model"]["calibration_id"] == want_code), cmd_args
        assert r["receipt"]["hash"], cmd_args
