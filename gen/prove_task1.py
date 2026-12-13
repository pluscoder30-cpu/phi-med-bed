# -*- coding: utf-8 -*-
"""
gen/prove_task1.py — the Task 1 proving test (BUILD_PLAN Task 1).

Runs, against the BUILT master (wave/PHI_ONE_MASTER.wav):
  * F1 comb invariant + amplitude ladder (11/11)  — battery/f_tests.py, windowed
  * F2 floor tolerance (6/6)
  * F4 duty purity (4/4)
  * SHA-256 determinism (the master re-renders bit-identically)
  * the hash labelling (pcm_payload_sha256 + file_sha256)
  * S1 wave synth (10/10) and S9 chapter map (12/12) — the SIMS falsifiers,
    run in a sandbox so the SIMS/ provenance results are untouched

Writes gen/prove_task1_results.json.  A FAIL is a result, reported honestly.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
CAMPAIGN = _HERE.parent
sys.path.insert(0, str(CAMPAIGN / "battery"))
sys.path.insert(0, str(_HERE))

from _common import finalize, Chapter3WindowReader  # noqa: E402
from f_tests import f1_comb_invariant, f2_floor_tolerance, f4_duty_purity  # noqa: E402
import gen_phi_one as g  # noqa: E402

MASTER = CAMPAIGN / "wave" / "PHI_ONE_MASTER.wav"
MANIFEST = _HERE / "PHI_ONE_MANIFEST.json"
RESULTS = _HERE / "prove_task1_results.json"


def A(name, expected, actual, ok, detail=""):
    return {"name": name, "expected": expected, "actual": actual,
            "pass": bool(ok), "detail": detail}


def run_sims_in_sandbox():
    """Run S1 + S9 in a temp copy of SIMS/ (the provenance results stay put)."""
    sims = CAMPAIGN / "SIMS"
    tmp = Path(tempfile.mkdtemp(prefix="phibed_sims_"))
    sandbox = tmp / "SIMS"
    shutil.copytree(sims, sandbox)
    out = {}
    for sid, script in (("s1", "s1_wave_synth.py"),
                        ("s9", "s9_chapter_map.py")):
        p = subprocess.run([sys.executable, str(sandbox / script)],
                           capture_output=True, text=True, cwd=str(sandbox))
        line = [ln for ln in p.stdout.splitlines() if ln.startswith(f"[{sid}]")]
        out[sid] = {"stdout": p.stdout.strip(), "stderr": p.stderr.strip(),
                    "line": line[0] if line else "",
                    "returncode": p.returncode}
    shutil.rmtree(tmp, ignore_errors=True)
    return out


def main() -> dict:
    assertions = []
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))

    # ---- 1. the hashes -----------------------------------------------------
    pcm = g.pcm_payload_sha256(MASTER)
    file_sha = g._file_sha256(MASTER)
    assertions.append(A("master_pcm_payload_sha256_matches_manifest",
                        manifest["pcm_payload_sha256"], pcm,
                        manifest["pcm_payload_sha256"] == pcm))
    assertions.append(A("master_file_sha256_matches_manifest",
                        manifest["file_sha256"], file_sha,
                        manifest["file_sha256"] == file_sha))
    assertions.append(A("pcm_and_file_hashes_are_labelled_separately",
                        "two distinct labels",
                        {"pcm_payload_sha256": pcm, "file_sha256": file_sha},
                        pcm != file_sha and "pcm_payload_sha256" in manifest
                        and "file_sha256" in manifest))

    # ---- 2. F1 / F2 / F4 on the built master ------------------------------
    t0 = time.time()
    d1 = finalize(f1_comb_invariant(MASTER, MANIFEST))
    t1 = time.time() - t0
    assertions.append(A("F1_comb_invariant_amplitude_ladder_11/11",
                        "11/11", f"{d1['n_pass']}/{d1['n_assertions']}",
                        d1["pass"], f"{t1:.1f}s (windowed, "
                        f"{d1['outputs']['windowing']['n_cycles']} cycles)"))
    d2 = finalize(f2_floor_tolerance())
    assertions.append(A("F2_floor_tolerance_6/6", "6/6",
                        f"{d2['n_pass']}/{d2['n_assertions']}", d2["pass"]))
    d4 = finalize(f4_duty_purity(MASTER, MANIFEST))
    assertions.append(A("F4_duty_purity_4/4", "4/4",
                        f"{d4['n_pass']}/{d4['n_assertions']}", d4["pass"]))

    # ---- 3. SHA-256 determinism (re-render the first 60 s) ----------------
    n = int(60 * g.SR)
    t = np.arange(n) / g.SR
    L, R = g.render(t)
    Li = np.clip(np.round(L * g.FS), -32768, 32767).astype(np.int16)
    Ri = np.clip(np.round(R * g.FS), -32768, 32767).astype(np.int16)
    with wave.open(str(MASTER), "rb") as w:
        raw = w.readframes(n)
    d = np.frombuffer(raw, dtype=np.int16).reshape(-1, 2)
    det_ok = bool(np.array_equal(Li, d[:, 0]) and np.array_equal(Ri, d[:, 1]))
    assertions.append(A("sha256_determinism_re_render_bit_identical", True,
                        det_ok, det_ok,
                        "the first 60 s re-render bit-identically to the "
                        "master (the same generator, no RNG/clock)"))

    # ---- 4. S1 + S9 (the SIMS falsifiers, in a sandbox) -------------------
    sims = run_sims_in_sandbox()
    s1_ok = sims["s1"]["returncode"] == 0 and "PASS" in sims["s1"]["line"]
    s9_ok = sims["s9"]["returncode"] == 0 and "PASS" in sims["s9"]["line"]
    assertions.append(A("S1_wave_synth_10/10", "10/10 PASS",
                        sims["s1"]["line"], s1_ok, sims["s1"]["stdout"]))
    assertions.append(A("S9_chapter_map_12/12", "12/12 PASS",
                        sims["s9"]["line"], s9_ok, sims["s9"]["stdout"]))

    # ---- 5. the format -----------------------------------------------------
    with wave.open(str(MASTER), "rb") as w:
        fmt = {"channels": w.getnchannels(), "sampwidth": w.getsampwidth(),
               "framerate": w.getframerate(), "frames": w.getnframes()}
    assertions.append(A("format_96k_16bit_2ch_60min",
                        {"channels": 2, "sampwidth": 2, "framerate": 96000,
                         "frames": 345600000},
                        fmt,
                        fmt["channels"] == 2 and fmt["sampwidth"] == 2
                        and fmt["framerate"] == 96000
                        and abs(fmt["frames"] - 345600000) <= 1))

    n_pass = sum(1 for a in assertions if a["pass"])
    data = {
        "id": "prove_task1",
        "title": "Task 1 (PT1) proving test — the built master",
        "master": {
            "file": str(MASTER),
            "bytes": MASTER.stat().st_size,
            "pcm_payload_sha256": pcm,
            "file_sha256": file_sha,
            "generation_elapsed_s": manifest["generation"]["elapsed_s"],
        },
        "f1_headline": {
            "comb_max_dev_hilbert": d1["outputs"]["comb_max_dev_hilbert"],
            "comb_max_dev_centroid": d1["outputs"]["comb_max_dev_centroid"],
            "comb_max_dev_hann": d1["outputs"]["comb_max_dev_hann"],
            "comb_max_dev_argmax_diagnostic":
                d1["outputs"]["comb_max_dev_argmax_diagnostic"],
            "static_am_max_dev_fs": d1["outputs"]["static_am_max_dev_fs"],
            "temporal_am_max_dev_fs": d1["outputs"]["temporal_am_max_dev_fs"],
            "n_cycles_streamed": d1["outputs"]["windowing"]["n_cycles"],
        },
        "f2_headline": d2["outputs"],
        "f4_headline": {"max_silence_db": d4["outputs"]["max_silence_db"],
                        "active_fraction": d4["outputs"]["active_fraction"]},
        "derivations": manifest["derivations"],
        "sims": sims,
        "assertions": assertions,
        "n_assertions": len(assertions),
        "n_pass": n_pass,
        "pass": n_pass == len(assertions),
    }
    RESULTS.write_text(json.dumps(data, indent=2, ensure_ascii=False),
                       encoding="utf-8")
    print(f"[prove_task1] {'PASS' if data['pass'] else 'FAIL'}  "
          f"({n_pass}/{len(assertions)} assertions)")
    for a in assertions:
        print(f"  {'OK ' if a['pass'] else 'FAIL'} {a['name']}: {a['actual']}")
    print(f"  master: {data['master']['bytes']:,} bytes, "
          f"pcm={pcm[:16]}..., gen {data['master']['generation_elapsed_s']:.1f}s")
    return data


if __name__ == "__main__":
    main()
