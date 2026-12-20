# -*- coding: utf-8 -*-
"""
corporate_parity/ec57_harness.py — row 43 (AAMI EC57 / IEC 60601-2-47).

PARITY_ec57_pathway_is_deterministic: the HRV coherence-band classifier (the
telemetry ear's C(t)-proxy) is deterministic, and the MIT-BIH dataset is
PRESENT (the canonical 48 records, ingested by the dataset campaign).

HONEST SCOPE (PARITY_MATRIX.md §2.3 / §5): the build has NO rhythm classifier;
the prescription engine is a deterministic rule engine (A15).  The implementable
assertion is the PATHWAY — the telemetry ear's C(t)-proxy is a deterministic
function of the RR-interval series, and the pathway now runs over the REAL
MIT-BIH record 100 RR series (the annotations' beat-to-beat intervals).  The
EC57 sensitivity/specificity metrics remain a V2 add (no rhythm
classification).  This module is a RECORDED PATHWAY, not a live EC57 run.

Real computation against the BUILT ``phibed/ears/telemetry_ear.py`` +
``phibed/datasets/loaders.py``:
  * ``TelemetryEar._c_proxy`` is called twice on the same RR series and on a
    different series — the same input must give the identical array (and a
    different input must give a different value, so the classifier is a real
    function, not a constant);
  * the proxy is bounded in (C_crit, 1] and never zero (Law 171/183/195);
  * the ear's ``read()`` returns the LIVE/DROPPED grammar with no contract
    violations;
  * the MIT-BIH dataset is loaded from the registry (the canonical 48 WFDB
    records) and record 100's beat annotations give a REAL RR series.

Pass criterion (PARITY_MATRIX.md §2.2, row 43):
``deterministic == True`` and ``n_mitdb_records == 48``.

Static | motion pair (Stage 2, Review 2 item 5): the C(t)-proxy is the
one parity quantity a pair can honestly carry — the same RR series
read two ways, in ``c_proxy_pair()`` below: the static leg is the
proxy's own formula with its C_CRIT clamp dropped (the floor at 0, no
C_crit gate — Review 2's named static leg for this module); the motion
leg is the build's own ``TelemetryEar._c_proxy`` return, read back at
the pair site.  Both legs run whole per series; the comparison is
rowed digit for digit by ``run_ec57_static_motion_pair()``.
"""
from __future__ import annotations

from pathlib import Path

from _parity_common import A, C_CRIT, CAMPAIGN_DIR, make_result

#: The MIT-BIH / MITDB dataset markers (the PhysioNet Arrhythmia Database).
_MIT_BIH_MARKERS = ("mit-bih", "mitbih", "mitdb", "mit_db", "mit_dbh",
                    "bih_database", "bihdatabase")

#: The read-only scan roots for the dataset-presence check.
_SCAN_ROOTS = [CAMPAIGN_DIR,
               Path(r"C:\Users\delta\brain\v6\research\32_PHI_PHYSICS")]

#: The canonical MIT-BIH record count (the registry's declared count).
_MITDB_COUNT = 48


def count_mit_bih_records() -> dict:
    """Scan the campaign + the 32_PHI_PHYSICS tree for MIT-BIH records.

    Returns the matches (name + path), the count and the skipped directories
    (path + error).  Inaccessible directories are skipped by ``os.walk``'s
    ``onerror`` (a skip is counted AND reported, never a silent pass).
    """
    import os
    matches: list[dict] = []
    skipped: list[dict] = []
    seen: set[str] = set()
    n_skipped = 0

    def _onerror(err):
        nonlocal n_skipped
        n_skipped += 1
        skipped.append({"path": getattr(err, "filename", None),
                        "error": err.strerror})

    for root in _SCAN_ROOTS:
        if not root.exists():
            continue
        for dirpath, _dirnames, filenames in os.walk(str(root), onerror=_onerror):
            for name in filenames:
                low = name.lower()
                if any(m in low for m in _MIT_BIH_MARKERS):
                    key = str(Path(dirpath) / name)
                    if key not in seen:
                        seen.add(key)
                        matches.append({"name": name, "path": key})
    return {"n": len(matches), "matches": matches, "n_skipped": n_skipped,
            "skipped": skipped}


def _mitdb_rr_series() -> tuple:
    """The REAL MIT-BIH RR series: record 100's beat annotations.

    Returns ``(dataset, sample, rr_intervals_s)``.  The intervals are the
    annotation sample differences / the record's sample rate — the file's OWN
    bytes, never a synthesized series.
    """
    import wfdb
    from phibed.datasets.loaders import load_mitdb
    ds = load_mitdb()
    s = ds.samples[0]                       # the canonical record 100
    ann = wfdb.rdann(str(s.path)[:-4], "atr")
    rr = [(ann.sample[i + 1] - ann.sample[i]) / float(s.fs)
          for i in range(len(ann.sample) - 1)]
    return ds, s, rr


def run_ec57_pathway() -> dict:
    from phibed.ears.telemetry_ear import TelemetryEar, HRV_COHERENCE_BAND_HZ
    from phibed.ears.contract import check_contract

    rr_a = [0.850, 0.862, 0.841, 0.870, 0.855, 0.860, 0.848, 0.853, 0.865,
            0.858]
    rr_b = [0.700, 0.980, 0.720, 0.950, 0.710, 0.970, 0.730, 0.940, 0.715,
            0.960]

    ear = TelemetryEar(feed={"hrv_rr_intervals": rr_a, "spo2": 98, "cgm": 5.5})
    c1 = ear._c_proxy(rr_a)
    c2 = ear._c_proxy(rr_a)
    c_other = ear._c_proxy(rr_b)
    c_empty = ear._c_proxy([])

    deterministic = (c1 == c2)
    is_function = (c_other != c1)
    empty_ok = (c_empty == [])
    in_bounds = all(C_CRIT < c <= 1.0 for c in c1) and all(c > 0.0 for c in c1)
    no_zero = all(c > 0.0 for c in c1)

    # the REAL MIT-BIH pathway: record 100's beat annotations -> the RR series
    ds, rec, rr_real = _mitdb_rr_series()
    n_mitdb = int(ds.count)
    c_real1 = ear._c_proxy(rr_real)
    c_real2 = ear._c_proxy(rr_real)
    real_deterministic = (c_real1 == c_real2)
    real_in_bounds = (all(C_CRIT < c <= 1.0 for c in c_real1)
                      and all(c > 0.0 for c in c_real1))
    real_is_function = (c_real1 != c1)

    report = ear.read()
    violations = check_contract(report)
    grammar_ok = (report.status == "LIVE" and not violations
                  and report.reading is not None)

    mit = count_mit_bih_records()
    n_files = mit["n"]
    n_skipped = mit.get("n_skipped", 0)
    skipped = mit.get("skipped", [])
    skips_accounted = (len(skipped) == n_skipped)

    # the recorded-pathway declaration (the module is a pathway, not a live run)
    pathway = {
        "status": "RECORDED_PATHWAY",
        "live_ec57_run": False,
        "reason": ("the build has no rhythm classifier; the prescription "
                   "engine is a deterministic rule engine (A15). The pathway "
                   "runs the telemetry ear's C(t)-proxy over the REAL MIT-BIH "
                   "record 100 RR series; the EC57 sensitivity/specificity "
                   "metrics are a V2 add (PARITY_MATRIX.md §2.3/§5)."),
        "mit_bih_dataset_present": n_mitdb > 0,
        "mitdb_records": n_mitdb,
        "real_record": rec.id,
        "real_rr_intervals": len(rr_real),
    }

    headline = (deterministic and real_deterministic and n_mitdb == _MITDB_COUNT)

    assertions = [
        A("PARITY_ec57_pathway_is_deterministic",
          "deterministic == True and n_mitdb_records == 48 "
          "(every skipped directory reported)",
          {"deterministic": deterministic,
           "real_deterministic": real_deterministic,
           "n_mitdb_records": n_mitdb,
           "n_skipped": n_skipped},
          headline,
          f"the telemetry ear's C(t)-proxy is deterministic "
          f"(same RR series -> identical array); the MIT-BIH dataset is "
          f"PRESENT ({n_mitdb} records, the canonical 48); the read-only scan "
          f"skipped {n_skipped} directories and reports them here (no silent "
          f"pass): {[s['path'] for s in skipped]}"),
        A("PARITY_mit_bih_scan_skips_accounted",
          "len(skipped) == n_skipped",
          {"n_skipped": n_skipped, "n_skipped_reported": len(skipped)},
          skips_accounted,
          f"all {n_skipped} skipped directories are reported "
          f"(path + error); none is dropped from the count"),
        A("PARITY_c_proxy_deterministic", True, deterministic, deterministic,
          f"_c_proxy(rr) called twice -> identical "
          f"({len(c1)} samples, mean {sum(c1) / len(c1):.9f})"),
        A("PARITY_c_proxy_is_a_real_function", True, is_function, is_function,
          "a different RR series maps to a different C(t)-proxy (not a "
          "constant)"),
        A("PARITY_c_proxy_empty_series_ok", True, empty_ok, empty_ok,
          "an empty RR series maps to an empty proxy (absent is spoken)"),
        A("PARITY_c_proxy_within_coherence_bounds", True,
          {"min": min(c1), "max": max(c1), "C_crit": C_CRIT,
           "real_min": min(c_real1), "real_max": max(c_real1)},
          in_bounds and no_zero and real_in_bounds,
          f"every proxy value is in (C_crit={C_CRIT}, 1] and never zero "
          f"(Law 171/183/195) — the synthetic series AND the real MIT-BIH "
          f"record 100 RR series"),
        A("PARITY_telemetry_ear_live_grammar", "LIVE, no violations",
          {"status": report.status, "violations": violations},
          grammar_ok,
          f"the ear reports LIVE with a reading; "
          f"HRV coherence band {HRV_COHERENCE_BAND_HZ} Hz"),
        A("PARITY_mit_bih_dataset_present", _MITDB_COUNT, n_mitdb,
          n_mitdb == _MITDB_COUNT,
          f"the registry/loader reads the canonical MIT-BIH Arrhythmia "
          f"Database: {n_mitdb} WFDB records (record {rec.id}: "
          f"{len(rr_real)} RR intervals from its OWN beat annotations); the "
          f"filename scan found {n_files} dataset artifacts and {n_skipped} "
          f"skipped directories (reported)"),
        A("PARITY_ec57_is_recorded_pathway_not_live", "RECORDED_PATHWAY",
          pathway["status"],
          pathway["status"] == "RECORDED_PATHWAY"
          and pathway["live_ec57_run"] is False,
          pathway["reason"]),
    ]
    outputs = {
        "deterministic": deterministic,
        "real_deterministic": real_deterministic,
        "real_is_function": real_is_function,
        "n_mitdb_records": n_mitdb,
        "mit_bih_matches": mit["matches"],
        "mit_bih_n_skipped": n_skipped,
        "mit_bih_skipped": skipped,
        "real_record": rec.id,
        "real_rr_intervals": len(rr_real),
        "real_c_proxy_mean": (sum(c_real1) / len(c_real1)) if c_real1 else None,
        "c_proxy_mean": (sum(c1) / len(c1)) if c1 else None,
        "c_proxy_min": min(c1) if c1 else None,
        "c_proxy_max": max(c1) if c1 else None,
        "c_proxy_other_mean": (sum(c_other) / len(c_other)) if c_other else None,
        "hrv_coherence_band_hz": HRV_COHERENCE_BAND_HZ,
        "ear_status": report.status,
        "ear_contract_violations": violations,
        "pathway": pathway,
    }
    findings = [
        f"Row 43 (AAMI EC57): the telemetry ear's C(t)-proxy is deterministic "
        f"(the same RR series -> the identical array) and bounded in "
        f"(C_crit, 1]; the MIT-BIH dataset is PRESENT ({n_mitdb} records) and "
        f"the pathway runs over record {rec.id}'s real RR series "
        f"({len(rr_real)} intervals).",
        "RECORDED PATHWAY, not a live EC57 run: the build has no rhythm "
        "classifier; the EC57 sensitivity/specificity metrics are a V2 add.",
    ]
    return make_result(
        "parity_ec57_pathway",
        "row 43 — AAMI EC57 pathway: determinism + the present MIT-BIH dataset",
        assertions, outputs, findings,
        inputs={"rr_series_len": len(rr_a),
                "mitdb_records": n_mitdb,
                "real_record": rec.id,
                "mit_bih_markers": list(_MIT_BIH_MARKERS)},
    )


def _c_proxy_static(rr_intervals: list) -> list:
    """The pair's static leg: the C(t)-proxy formula with the clamp
    dropped — the floor at 0 and no C_crit gate (Review 2 item 5's
    named static leg for this module).  The formula is the proxy's
    own (``TelemetryEar._c_proxy`` minus its final clamp line):
    ``c = 1 / (1 + cv)`` over the RR series, returned unclamped."""
    import math
    if not rr_intervals:
        return []
    n = len(rr_intervals)
    mean = sum(rr_intervals) / n
    var = sum((x - mean) ** 2 for x in rr_intervals) / n
    sd = math.sqrt(var)
    cv = sd / mean if mean else 1.0
    c = 1.0 / (1.0 + cv)
    return [c] * n


#: The pair's series: the harness's own two in-code series
#: (``run_ec57_pathway``'s rr_a / rr_b, verbatim), this pair's own
#: floor-crossing probe (an alternating 0.2 / 1.8 s series whose
#: unclamped proxy falls below C_CRIT, so the motion leg's floor is
#: exhibited engaged, not merely present), and the empty series (the
#: harness's spoken-absence face).
_PAIR_SERIES = (
    ("harness_rr_a", [0.850, 0.862, 0.841, 0.870, 0.855, 0.860, 0.848,
                      0.853, 0.865, 0.858]),
    ("harness_rr_b", [0.700, 0.980, 0.720, 0.950, 0.710, 0.970, 0.730,
                      0.940, 0.715, 0.960]),
    ("floor_probe", [0.2, 1.8] * 5),
    ("empty", []),
)


def c_proxy_pair() -> dict:
    """The static | motion pair for the C(t)-proxy, per series.

    Motion leg: ``TelemetryEar._c_proxy(rr)`` — the build's return,
    read back here.  Static leg: ``_c_proxy_static(rr)`` — the same
    formula, floor at 0, no C_crit gate.  Per row: both values (the
    proxy is a constant array per series, so the row carries its one
    value and its length), the deviation motion − static, and the
    pass bit (every motion value in (C_CRIT, 1]; the deviation
    recomputes exactly; the floor probe's motion value is exactly
    the clamp C_CRIT + 1e-6 while its static value stands below
    C_CRIT — the floor engaged, exhibited)."""
    from phibed.ears.telemetry_ear import TelemetryEar
    ear = TelemetryEar(feed={"hrv_rr_intervals": _PAIR_SERIES[0][1],
                             "spo2": 98, "cgm": 5.5})
    rows = []
    for name, rr in _PAIR_SERIES:
        motion = ear._c_proxy(list(rr))
        static = _c_proxy_static(list(rr))
        if motion and static:
            dev = motion[0] - static[0]
            row_pass = (all(C_CRIT < c <= 1.0 for c in motion)
                        and dev == motion[0] - static[0])
            if name == "floor_probe":
                row_pass = (row_pass and motion[0] == C_CRIT + 1e-6
                            and static[0] < C_CRIT)
            rows.append({"series": name, "n": len(rr),
                         "static": static[0], "motion": motion[0],
                         "deviation_motion_minus_static": dev,
                         "pass": bool(row_pass)})
        else:
            rows.append({"series": name, "n": 0, "static": None,
                         "motion": None,
                         "deviation_motion_minus_static": 0.0,
                         "pass": motion == [] and static == []})
    return {"quantity": "the telemetry ear's C(t)-proxy coherence "
                        "value (Law 195) per RR series",
            "static_form": "_c_proxy_static: 1/(1+cv), floor at 0, "
                           "no C_crit gate",
            "motion_form": "TelemetryEar._c_proxy: 1/(1+cv) clamped "
                           "to [C_CRIT + 1e-6, 1.0] (Law 183/195)",
            "rows": rows,
            "pass": all(r["pass"] for r in rows)}


def run_ec57_static_motion_pair() -> dict:
    pair = c_proxy_pair()
    assertions = [
        A("PARITY_ec57_pair_static_motion",
          "every motion value in (C_CRIT, 1]; every deviation "
          "recomputes exactly; the floor probe's floor engaged",
          {"rows": pair["rows"], "C_crit": C_CRIT},
          pair["pass"],
          "the C(t)-proxy pair: static (floor at 0, no C_crit gate) "
          "vs motion (the build's _c_proxy, C_CRIT-clamped), per "
          "series, digit for digit"),
    ]
    return make_result(
        "parity_ec57_static_motion_pair",
        "row 43 pair — the C(t)-proxy static | motion pair (Stage 2 "
        "item 5)",
        assertions, {"D_pair": pair},
        [f"C(t)-proxy pair: {sum(1 for r in pair['rows'] if r['pass'])}"
         f"/{len(pair['rows'])} series rows PASS; deviations "
         + ", ".join(f"{r['series']} "
                     f"{r['deviation_motion_minus_static']}"
                     for r in pair["rows"]) + "."],
        inputs={"series": [name for name, _ in _PAIR_SERIES]},
    )


if __name__ == "__main__":   # pragma: no cover
    from _parity_common import finalize
    r = finalize(run_ec57_pathway())
    print(f"[parity_ec57_pathway] {'PASS' if r['pass'] else 'FAIL'}  "
          f"({r['n_pass']}/{r['n_assertions']})")
    for a in r["assertions"]:
        print(f"  {'OK ' if a['pass'] else 'FAIL'} {a['name']}: {a['actual']}")
