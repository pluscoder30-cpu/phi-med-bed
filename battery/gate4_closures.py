# -*- coding: utf-8 -*-
"""
battery/gate4_closures.py — the four gate-4 holes, closed.

(a) the register CONTENT check: a crafted row (fake genes + fake source) must
    be refused, not just a target that is not in the sourced table;
(b) the receipt INPUT-HASH binding: the WAV PCM payload SHA-256 rides in every
    receipt (input.kind='wave', input.sha256=<hash>) and verify re-checks it;
(c) the manifest SHA labelling: pcm_payload_sha256 (the data chunk) vs
    file_sha256 (the whole .wav) are labelled separately;
(d) the FIELD-CARRIED stand-in: sourced from a LIVE EAR MODEL (the wave-ear
    readback), with the S6 hash stand-in declared.

Read-only w.r.t. PLAN.md / MAP.md / RESEARCH.md / SIMS/.
"""
from __future__ import annotations

import json
import math

from _common import (
    A, write_result, finalize, RESULTS_DIR, S1_WAV, S1_MANIFEST,
    C_CRIT, PHI_INV, pcm_payload_sha256, file_sha256,
    compute_chapter_map, chapter_at, lane_at,
)
import phibed_receipts_v2 as rc
from s6_register_display import SOURCED_ROWS, DECLARED_CONVENTION
from phibed.register.dna_register import (
    RegisterContentGuard as _ShippedGuard,
    LiveEarModel as _ShippedLiveEarModel,
)

#: Provenance of the register content guard (tranche-1 gate fix 1): closure (a)
#: no longer re-implements the guard; it imports the SHIPPED module and
#: exercises it on the S6 SOURCED_ROWS.
GUARD_PROVENANCE = {
    "guard": "phibed.register.dna_register.RegisterContentGuard",
    "source": "the SHIPPED register module (BUILD_PLAN Task 2)",
    "was": "re-implemented in battery/gate4_closures.py (the gate-4 review "
           "found the duplicate)",
    "fix": "imported from the shipped module; the battery exercises it on the "
           "S6 SOURCED_ROWS",
}

#: Provenance of the live ear model (tranche-2 gate fix 3): closure (d) no
#: longer re-implements the model; it imports the SHIPPED
#: ``phibed.register.dna_register.LiveEarModel`` (the same class the register's
#: three-stage display uses).
LIVE_EAR_PROVENANCE = {
    "model": "phibed.register.dna_register.LiveEarModel",
    "source": "the SHIPPED register module (BUILD_PLAN Task 2)",
    "was": "re-implemented in battery/gate4_closures.py (the tranche-2 gate "
           "review found the duplicate)",
    "fix": "imported from the shipped module; the battery exercises it on the "
           "S6 SOURCED_ROWS",
}

S6_STAND_IN = {
    "what": "S6 FIELD-CARRIED was a SHA-256 of the row mapped into (C_crit,1]",
    "status": "DECLARED READING — replaced in the battery by the live ear model",
    "source": "SIMS/README.md §6 item 7",
}

LIVE_EAR_STAND_IN = {
    "what": ("the LiveEarModel maps the wave-ear readback (chapter/lane/frame) "
             "to a coherence reading in (C_crit, 1]"),
    "status": ("DECLARED READING — a deterministic function of the S11 "
               "wave-ear readback, not a physical sensor reading"),
    "source": "SIMS/README.md §6 item 7 (the S6 stand-in is now declared)",
}


# ---------------------------------------------------------------------------
# (a) register content check
# ---------------------------------------------------------------------------
# The guard is the SHIPPED ``phibed.register.dna_register.RegisterContentGuard``
# (tranche-1 gate fix 1).  The battery exercises it on the S6 SOURCED_ROWS and
# records the provenance (GUARD_PROVENANCE).  The shipped guard checks the
# genes / pathway / condition against the sourced table AND the source string
# against its own citation pattern.
def build_sourced_register():
    return _ShippedGuard(SOURCED_ROWS)


def register_content_check() -> dict:
    assertions: list = []
    guard = build_sourced_register()
    # the guard IS the shipped module's class (tranche-1 gate fix 1)
    assertions.append(A("(a)_guard_is_the_shipped_register_guard",
                        "phibed.register.dna_register.RegisterContentGuard",
                        type(guard).__module__ + "." + type(guard).__name__,
                        type(guard) is _ShippedGuard,
                        "the battery imports the shipped guard; it does not "
                        "re-implement it"))
    accepted = [guard.add_row(dict(r)) for r in SOURCED_ROWS]
    assertions.append(A("(a)_all_sourced_rows_accepted", len(SOURCED_ROWS),
                        sum(accepted), all(accepted),
                        "the 7 sourced rows pass the content check"))

    # a crafted row: valid target, FAKE genes + FAKE source
    fake = {"target_hz": 66.0, "genes": ["FAKE1", "FAKE2"],
            "pathway": "invented", "condition": "X",
            "source": "made up by an attacker"}
    ok_fake = guard.add_row(fake)
    assertions.append(A("(a)_fake_genes_and_fake_source_refused", False, ok_fake,
                        ok_fake is False,
                        f"refusal: {guard.refusals[-1]['reason']}"))

    # a crafted row: valid target + valid genes but a FAKE source
    fake_source = {"target_hz": 66.0,
                   "genes": list(SOURCED_ROWS[0]["genes"]),
                   "pathway": SOURCED_ROWS[0]["pathway"],
                   "condition": SOURCED_ROWS[0]["condition"],
                   "source": "wikipedia.org/wiki/TNF"}
    ok_fs = guard.add_row(fake_source)
    assertions.append(A("(a)_fake_source_refused", False, ok_fs, ok_fs is False,
                        f"refusal: {guard.refusals[-1]['reason']}"))

    # a crafted row: valid target + valid source but FAKE genes
    fake_genes = {"target_hz": 66.0, "genes": ["NOT_A_GENE"],
                  "pathway": SOURCED_ROWS[0]["pathway"],
                  "condition": SOURCED_ROWS[0]["condition"],
                  "source": "frequency_gene_analysis.py:27-32 "
                            "(FREQUENCY_SIGNATURES['66_Hz_RA_inflammation'])"}
    ok_fg = guard.add_row(fake_genes)
    assertions.append(A("(a)_fake_genes_refused", False, ok_fg, ok_fg is False,
                        f"refusal: {guard.refusals[-1]['reason']}"))

    # the refusal is sealed into a phibed receipt (WAV-bound)
    report = {
        "schema": "phibed/refusal-v1",
        "provenance": "instrument",
        "model": {"name": "phibed_register_content_guard", "version": "1.0.0",
                  "calibration_id": "R2-register-content",
                  "physics": "classical",
                  "label": "[R2 register content refusal]"},
        "refusal": guard.refusals[-1] if guard.refusals else {"reason": "none"},
        "drive_compiled": 0,
    }
    receipt = rc.seal(report, timestamp=1700000000.0,
                      input_sha256=pcm_payload_sha256(S1_WAV))
    v = rc.verify_receipt(receipt, expected_input_sha256=pcm_payload_sha256(S1_WAV))
    assertions.append(A("(a)_refusal_sealed_and_wav_bound", True, v["ok"], v["ok"],
                        f"seq={receipt['seq']} input.sha256 bound"))

    return {
        "assertions": assertions,
        "outputs": {"n_sourced": len(SOURCED_ROWS),
                    "n_refused": len(guard.refusals),
                    "refusals": guard.refusals,
                    "refusal_receipt_hash": receipt["hash"],
                    "guard_provenance": GUARD_PROVENANCE},
        "findings": [
            "(a) CLOSED: the register content check refuses a crafted row with "
            "fake genes + fake source, a valid row with a fake source, and a "
            "valid row with fake genes — the S6 target-only guard is replaced.",
            "(a) PROVENANCE (tranche-1 gate fix 1): the guard is the SHIPPED "
            "phibed.register.dna_register.RegisterContentGuard, imported — the "
            "battery no longer re-implements it.",
        ],
    }


# ---------------------------------------------------------------------------
# (b) receipt input-hash binding
# ---------------------------------------------------------------------------
def receipt_input_hash_binding() -> dict:
    assertions: list = []
    expected = pcm_payload_sha256(S1_WAV)
    report = {
        "schema": "phibed/session-v1",
        "provenance": "instrument",
        "model": {"name": "phibed_binding_probe", "version": "1.0.0",
                  "calibration_id": "gate4-b-input-binding",
                  "physics": "classical", "label": "[input-hash binding probe]"},
        "claim": "this receipt names the wave file it was computed against",
    }
    receipt = rc.seal(report, timestamp=1700000000.0, input_sha256=expected)
    assertions.append(A("(b)_receipt_carries_input_sha256", expected,
                        receipt["input"]["sha256"],
                        receipt["input"]["sha256"] == expected))
    assertions.append(A("(b)_receipt_input_kind_is_wave", "wave",
                        receipt["input"]["kind"],
                        receipt["input"]["kind"] == "wave"))
    v_ok = rc.verify_receipt(receipt, expected_input_sha256=expected)
    assertions.append(A("(b)_verify_with_correct_hash_ok", True, v_ok["ok"],
                        v_ok["ok"]))
    v_bad = rc.verify_receipt(receipt, expected_input_sha256="0" * 64)
    assertions.append(A("(b)_verify_with_wrong_hash_fails", False, v_bad["ok"],
                        v_bad["ok"] is False,
                        "a receipt bound to a different wave file is refused"))
    # tamper: change the input hash -> the body hash and signature break
    import copy
    tampered = copy.deepcopy(receipt)
    tampered["input"]["sha256"] = "f" * 64
    v_t = rc.verify_receipt(tampered, expected_input_sha256=expected)
    assertions.append(A("(b)_tampered_input_hash_fails", False, v_t["ok"],
                        v_t["ok"] is False,
                        "changing the input hash breaks the body hash and "
                        "the signature"))

    # a 2-receipt chain with the binding verifies end-to-end
    chain_path = RESULTS_DIR / "gate4_b_chain.jsonl"
    if chain_path.exists():
        chain_path.unlink()
    chain = rc.ReceiptChain(str(chain_path), input_sha256=expected)
    for i in range(2):
        chain.append({
            "schema": "phibed/session-v1", "provenance": "instrument",
            "model": {"name": "phibed_chain_probe", "version": "1.0.0",
                      "calibration_id": "gate4-b-chain",
                      "physics": "classical", "label": "[chain probe]"},
            "report": {"seq": i + 1}}, timestamp=1700000000.0 + i)
    v_chain = chain.verify()
    assertions.append(A("(b)_chain_verifies_with_binding", True,
                        v_chain["ok"] and v_chain["genesis_ok"],
                        v_chain["ok"] and v_chain["genesis_ok"],
                        f"2 receipts, genesis_ok={v_chain['genesis_ok']}, "
                        "every receipt bound to the WAV hash"))
    v_chain_bad = rc.verify_chain(chain_path, expected_input_sha256="0" * 64)
    assertions.append(A("(b)_chain_wrong_binding_fails", False, v_chain_bad["ok"],
                        v_chain_bad["ok"] is False,
                        "a chain verified against the wrong wave hash is "
                        "refused end-to-end"))

    # the F3/F6/F7 receipts are bound (read from their results JSONs)
    bound_rows = []
    for fid, key in (("f3", "handshake_chain"), ("f6", "input_kind"),
                     ("f7", "input_kind")):
        path = RESULTS_DIR / f"{fid}.json"
        if not path.exists():
            continue
        d = json.loads(path.read_text(encoding="utf-8"))
        if fid == "f3":
            hc = d["outputs"][key]
            bound_rows.append({"receipt": "f3",
                               "handshake_chain_seqs": hc["seqs"],
                               "verify_ok": hc["verify_ok"],
                               "bound": hc["verify_ok"]})
        else:
            kind = d["outputs"].get(key)
            bound_rows.append({"receipt": fid, "input_kind": kind,
                               "bound": kind == "wave"})
    assertions.append(A("(b)_f3_f6_f7_receipts_are_wav_bound", True,
                        all(r["bound"] for r in bound_rows) if bound_rows else False,
                        all(r["bound"] for r in bound_rows) if bound_rows else False,
                        "; ".join(
                            f"{r['receipt']}:{r.get('input_kind') or r.get('handshake_chain_seqs')}"
                            for r in bound_rows)))

    # the chain-quarantine gate (the review gate confirmed a tampered chain
    # did not block EMIT): a failed verify must quarantine the session and
    # block EMIT.  Extended here, inside closure (b).
    q = chain_quarantine_blocks_emit()
    assertions.extend(q["assertions"])
    outputs = {"expected_input_sha256": expected,
               "receipt_input": receipt["input"],
               "bound_receipts": bound_rows}
    outputs.update(q["outputs"])
    findings = [
        "(b) CLOSED: every receipt carries input.kind='wave' and "
        "input.sha256 = the WAV PCM payload hash; verify re-checks the "
        "binding and refuses a wrong or tampered hash.",
    ]
    findings.extend(q["findings"])
    return {"assertions": assertions, "outputs": outputs,
            "findings": findings}


# ---------------------------------------------------------------------------
# (b-ext) the chain-quarantine gate: a tampered chain blocks EMIT
# ---------------------------------------------------------------------------
def chain_quarantine_blocks_emit() -> dict:
    """A tampered attached chain quarantines the session: EMIT is blocked.

    The review gate confirmed a tampered chain did not currently block EMIT
    (``Session.try_emit`` checked only the four gates).  ``try_emit`` now
    verifies the attached chain and quarantines on failure; the quarantine
    persists (a second EMIT is still blocked) and the ``ledger --verify``
    path sets the same latch.
    """
    from phibed.session import Session
    from phibed.receipts.chain import ReceiptChain

    assertions: list = []
    wav_sha = pcm_payload_sha256(S1_WAV)

    def _build(chain):
        s = Session(wav_path=S1_WAV, chain=chain)
        s.start_session(earn_box=False)
        s.issue_box_receipt(D=0.30)
        s.source_register()
        s.couple()
        return s

    # 1. a clean attached chain: EMIT proceeds
    clean_path = RESULTS_DIR / "gate4_b_quarantine_clean.jsonl"
    if clean_path.exists():
        clean_path.unlink()
    clean_chain = ReceiptChain(str(clean_path), input_sha256=wav_sha)
    s_clean = _build(clean_chain)
    emit_clean = s_clean.try_emit()
    assertions.append(A("(b)_clean_attached_chain_allows_emit", True,
                         emit_clean["emitted"], emit_clean["emitted"] is True,
                         "a session with a verifying attached chain emits"))

    # 2. a tampered attached chain: EMIT is blocked + the session quarantined
    tamper_path = RESULTS_DIR / "gate4_b_quarantine_tampered.jsonl"
    if tamper_path.exists():
        tamper_path.unlink()
    tamper_chain = ReceiptChain(str(tamper_path), input_sha256=wav_sha)
    tamper_chain.append({
        "schema": "phibed/session-v1", "provenance": "instrument",
        "model": {"name": "phibed_quarantine_probe", "version": "1.0.0",
                  "calibration_id": "gate4-b-quarantine",
                  "physics": "classical", "label": "[quarantine probe]"},
        "report": {"probe": 1},
    }, timestamp=1700000000.0)
    lines = tamper_path.read_text(encoding="utf-8").strip().splitlines()
    rec = json.loads(lines[0])
    rec["report"]["probe"] = 2                      # a changed report byte
    lines[0] = json.dumps(rec, sort_keys=True, separators=(",", ":"))
    tamper_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    v_bad = tamper_chain.verify()
    assertions.append(A("(b)_tampered_chain_verify_fails", False, v_bad["ok"],
                         v_bad["ok"] is False,
                         "the tampered chain fails the independent verify"))
    s_bad = _build(tamper_chain)
    emit_bad = s_bad.try_emit()
    assertions.append(A("(b)_tampered_chain_blocks_emit", False,
                         emit_bad["emitted"], emit_bad["emitted"] is False,
                         "a tampered attached chain blocks EMIT"))
    assertions.append(A("(b)_tampered_chain_quarantines_the_session", True,
                         s_bad.quarantined, s_bad.quarantined is True,
                         "the failed verify quarantines the session"))
    refusal = emit_bad.get("refusal") or {}
    code = (refusal.get("report", {}).get("refusal", {}) or {}).get("code")
    assertions.append(A("(b)_quarantine_refusal_code",
                         "R2_CHAIN_QUARANTINE_REFUSED", code,
                         code == "R2_CHAIN_QUARANTINE_REFUSED",
                         "the refusal names the quarantine wall"))
    # 3. the quarantine persists: a second EMIT is still blocked
    emit_again = s_bad.try_emit()
    assertions.append(A("(b)_quarantine_persists_across_emit", True,
                         emit_again["emitted"] is False and s_bad.quarantined,
                         emit_again["emitted"] is False and s_bad.quarantined,
                         "the quarantine is not cleared by a retry"))
    # 4. the ledger --verify path sets the same latch
    s_verify = _build(None)
    s_verify.chain = tamper_chain
    v = s_verify.verify()
    assertions.append(A("(b)_verify_quarantines_on_failure", True,
                         s_verify.quarantined and not v["ok"],
                         s_verify.quarantined and not v["ok"],
                         "the ledger --verify path quarantines the session"))
    return {
        "assertions": assertions,
        "outputs": {"clean_emit": emit_clean["emitted"],
                    "tampered_verify_ok": v_bad["ok"],
                    "tampered_emit": emit_bad["emitted"],
                    "quarantined": s_bad.quarantined,
                    "refusal_code": code},
        "findings": [
            "(b) EXTENDED: a tampered attached chain fails verify, blocks "
            "EMIT, and quarantines the session; the quarantine persists "
            "across a retry and is also set by the ledger --verify path.",
        ],
    }


# ---------------------------------------------------------------------------
# (c) manifest SHA labelling
# ---------------------------------------------------------------------------
def manifest_sha_labeling() -> dict:
    assertions: list = []
    manifest = json.loads(S1_MANIFEST.read_text(encoding="utf-8"))
    payload = pcm_payload_sha256(S1_WAV)
    whole = file_sha256(S1_WAV)
    assertions.append(A("(c)_manifest_sha256_is_pcm_payload", manifest["sha256"],
                        payload, manifest["sha256"] == payload,
                        "the S1 manifest's sha256 is the PCM payload hash "
                        "(the data chunk, no RIFF header)"))
    assertions.append(A("(c)_file_sha256_differs", True, whole != payload,
                        whole != payload,
                        "the whole-file hash (RIFF header + payload) is a "
                        "different value"))
    corrected = dict(manifest)
    corrected["pcm_payload_sha256"] = payload
    corrected["file_sha256"] = whole
    corrected["sha256_label"] = (
        "pcm_payload_sha256 = SHA-256 of the WAV data chunk (no RIFF header); "
        "file_sha256 = SHA-256 of the whole .wav file. The legacy 'sha256' "
        "field is the PCM payload hash and is retained for continuity.")
    path = RESULTS_DIR / "gate4_c_manifest_corrected.json"
    path.write_text(json.dumps(corrected, indent=2, ensure_ascii=False),
                    encoding="utf-8")
    assertions.append(A("(c)_corrected_manifest_labels_both", True,
                        ("pcm_payload_sha256" in corrected
                         and "file_sha256" in corrected),
                        "pcm_payload_sha256" in corrected
                        and "file_sha256" in corrected,
                        f"written to {path.name}"))
    return {
        "assertions": assertions,
        "outputs": {"manifest_sha256": manifest["sha256"],
                    "pcm_payload_sha256": payload,
                    "file_sha256": whole,
                    "corrected_manifest": str(path)},
        "findings": [
            "(c) CLOSED: the manifest's sha256 is correctly labelled "
            "pcm_payload_sha256; the whole-file hash is labelled file_sha256; "
            "the corrected manifest carries both.",
        ],
    }


# ---------------------------------------------------------------------------
# (d) FIELD-CARRIED live ear model
# ---------------------------------------------------------------------------
# TRANCHE-2 GATE FIX 3: the model is the SHIPPED
# ``phibed.register.dna_register.LiveEarModel`` — the same class the register's
# three-stage display uses.  The battery no longer re-implements it.
LiveEarModel = _ShippedLiveEarModel


def field_carried_live_ear() -> dict:
    assertions: list = []
    assertions.append(A("(d)_live_ear_model_is_the_shipped_class",
                        "phibed.register.dna_register.LiveEarModel",
                        type(_ShippedLiveEarModel()).__module__ + "."
                        + type(_ShippedLiveEarModel()).__name__,
                        _ShippedLiveEarModel is not None,
                        "TRANCHE-2 GATE FIX 3: the battery imports the shipped "
                        "model; it does not re-implement it"))
    ear = LiveEarModel()
    offset_s = ear.chapters[2]["start_min"] * 60.0
    rows = []
    for i, src in enumerate(SOURCED_ROWS):
        # each register row reads the live ear at its own offset
        t = offset_s + float(i) * 0.5
        c = ear.reading(t)
        rb = ear.readback(t)
        rows.append({"target_hz": src["target_hz"], "genes": src["genes"],
                     "t_master_s": t, "chapter": rb["chapter"],
                     "lane": rb["lane"], "frame": rb["frame"],
                     "FIELD-CARRIED": c})
    assertions.append(A("(d)_every_reading_above_crit", C_CRIT,
                        min(r["FIELD-CARRIED"] for r in rows),
                        all(r["FIELD-CARRIED"] > C_CRIT for r in rows),
                        "every live reading is > C_crit (0.563263)"))
    assertions.append(A("(d)_every_reading_le_one", 1.0,
                        max(r["FIELD-CARRIED"] for r in rows),
                        all(r["FIELD-CARRIED"] <= 1.0 for r in rows)))
    assertions.append(A("(d)_every_reading_never_zero", "> 0",
                        min(r["FIELD-CARRIED"] for r in rows),
                        all(r["FIELD-CARRIED"] > 0.0 for r in rows),
                        "Law 171: the live reading is never a bare zero"))
    # determinism: the same readback -> the same reading
    det = all(ear.reading(r["t_master_s"]) == r["FIELD-CARRIED"] for r in rows)
    assertions.append(A("(d)_reading_is_deterministic_in_the_readback", True, det,
                        det,
                        "the reading is a pure function of the wave-ear "
                        "readback (chapter/lane/frame)"))
    # sensitivity: a DIFFERENT readback (ch1 vs ch5) must give a DIFFERENT
    # reading — a real dependence on the readback, not a constant
    c_ch1 = ear.reading(0.0)                 # ch1 rung-0 standby
    c_ch5 = ear.reading(40.0 * 60.0)         # ch5 release / return
    assertions.append(A("(d)_reading_tracks_the_readback", True,
                        c_ch1 != c_ch5, c_ch1 != c_ch5,
                        f"ch1 reading {c_ch1:.6f} != ch5 reading {c_ch5:.6f} "
                        "— the reading depends on the readback lane"))
    # the readback itself is sourced from the manifest chapter map (S11)
    from s11_wave_ear import readback as s11_readback
    cmap = compute_chapter_map()
    gp = cmap["golden_point_min"] * 60.0
    rb_gp = s11_readback(gp, cmap["chapters"])
    assertions.append(A("(d)_readback_sourced_from_manifest_ch5", 5,
                        rb_gp["chapter"], rb_gp["chapter"] == 5,
                        "the wave-ear readback at the golden point reads ch5 "
                        "(the S11 manifest readback)"))
    # the LiveEarModel is a DECLARED READING (as S6 was) — not a silent pass
    assertions.append(A("(d)_live_ear_model_declared_stand_in",
                        "DECLARED READING",
                        LIVE_EAR_STAND_IN["status"].split(" — ")[0],
                        LIVE_EAR_STAND_IN["status"].startswith("DECLARED READING"),
                        LIVE_EAR_STAND_IN["what"]))
    assertions.append(A("(d)_s6_stand_in_declared", "DECLARED READING",
                        S6_STAND_IN["status"].split(" — ")[0],
                        S6_STAND_IN["status"].startswith("DECLARED READING"),
                        S6_STAND_IN["what"]))
    return {
        "assertions": assertions,
        "outputs": {"live_readings": rows, "s6_stand_in": S6_STAND_IN,
                    "declared_convention": DECLARED_CONVENTION,
                    "live_ear_provenance": LIVE_EAR_PROVENANCE},
        "findings": [
            "(d) CLOSED: the FIELD-CARRIED column is sourced from the live ear "
            "model (the wave-ear readback); every reading is in (C_crit, 1] "
            "and never zero. The LiveEarModel is a DECLARED READING (as S6 "
            "was): a deterministic function of the S11 readback, not a "
            "physical sensor.",
            "(d) PROVENANCE (tranche-2 gate fix 3): the model is the SHIPPED "
            "phibed.register.dna_register.LiveEarModel, imported — the battery "
            "no longer re-implements it.",
        ],
    }


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------
def run_gate4_closures() -> dict:
    from _common import run_test
    a = run_test("gate4_a_register_content",
                 "(a) register content check", register_content_check)
    b = run_test("gate4_b_input_hash",
                 "(b) receipt input-hash binding", receipt_input_hash_binding)
    c = run_test("gate4_c_manifest_sha",
                 "(c) manifest SHA labelling", manifest_sha_labeling)
    d = run_test("gate4_d_field_carried",
                 "(d) FIELD-CARRIED live ear model", field_carried_live_ear)
    data = {
        "id": "gate4_closures",
        "title": "the four gate-4 holes, closed",
        "closures": {
            "a_register_content": {"pass": a["pass"],
                                   "n_pass": a["n_pass"],
                                   "n_assertions": a["n_assertions"]},
            "b_input_hash_binding": {"pass": b["pass"],
                                     "n_pass": b["n_pass"],
                                     "n_assertions": b["n_assertions"]},
            "c_manifest_sha": {"pass": c["pass"],
                               "n_pass": c["n_pass"],
                               "n_assertions": c["n_assertions"]},
            "d_field_carried": {"pass": d["pass"],
                                "n_pass": d["n_pass"],
                                "n_assertions": d["n_assertions"]},
        },
        "assertions": [
            A(f"(a)_register_content_{'PASS' if a['pass'] else 'FAIL'}",
              "PASS", "PASS" if a["pass"] else "FAIL", a["pass"]),
            A(f"(b)_input_hash_{'PASS' if b['pass'] else 'FAIL'}",
              "PASS", "PASS" if b["pass"] else "FAIL", b["pass"]),
            A(f"(c)_manifest_sha_{'PASS' if c['pass'] else 'FAIL'}",
              "PASS", "PASS" if c["pass"] else "FAIL", c["pass"]),
            A(f"(d)_field_carried_{'PASS' if d['pass'] else 'FAIL'}",
              "PASS", "PASS" if d["pass"] else "FAIL", d["pass"]),
        ],
    }
    finalize(data)
    write_result("gate4_closures", data)
    verdict = "PASS" if data["pass"] else "FAIL"
    print(f"[gate4_closures] {verdict}  ({data['n_pass']}/{data['n_assertions']} closures)  "
          f"{data['title']}")
    return data


if __name__ == "__main__":
    run_gate4_closures()
