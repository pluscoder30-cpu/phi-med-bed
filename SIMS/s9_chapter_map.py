# -*- coding: utf-8 -*-
"""
S9 — chapter_map (PT1 / F4; 05:82-93; RESEARCH O3)

Compute the chapter boundaries from the weights (6.1/9.9/16.0/25.9/42.0 %,
normalized phi^-k, ch1 = k4 ... ch5 = k0) and assert:

  * ch3 = 9.62 - 19.24 min
  * the golden point 37.082 min falls in ch5
  * the weights sum to 99.9 % (1 dp) / 100 % (exact)
  * the climax event (golden point) is DISTINCT from ch3

Outputs: results/s9.json
"""
from __future__ import annotations

from _bootstrap import (
    capture, A, PHI, PHI_INV, GOLDEN_POINT_FRAC, MASTER_DURATION_MIN,
    CHAPTER_WEIGHTS_ROUNDED,
)
from chapter_map import compute_chapter_map, chapter_at, exact_weights

# RESEARCH.md §2 exact normalized weights (full precision)
RESEARCH_EXACT_WEIGHTS = [0.0612511, 0.0991064, 0.1603575, 0.2594638, 0.4198213]
RESEARCH_BOUNDARIES = [(0.0, 3.675), (3.675, 9.621), (9.621, 19.243),
                       (19.243, 34.811), (34.811, 60.0)]


@capture("s9", "chapter_map: boundaries, golden point, weights, climax distinct")
def main() -> dict:
    assertions = []
    inputs = {
        "weights_1dp_percent": CHAPTER_WEIGHTS_ROUNDED,
        "weight_rule": "normalized phi^-k, ch1 = k4 ... ch5 = k0 (05:85-91)",
        "duration_min": MASTER_DURATION_MIN,
        "golden_point_frac": GOLDEN_POINT_FRAC,
    }

    cmap = compute_chapter_map()
    ch = cmap["chapters"]
    ch3 = ch[2]
    ch5 = ch[4]
    golden = cmap["golden_point_min"]

    # ---- ch3 = 9.62 - 19.24 min ------------------------------------------
    assertions.append(A("ch3_start_9.62_min", 9.62, round(ch3["start_min"], 2),
                        abs(ch3["start_min"] - 9.62) <= 0.01,
                        f"ch3 start = {ch3['start_min']:.6f} min"))
    assertions.append(A("ch3_end_19.24_min", 19.24, round(ch3["end_min"], 2),
                        abs(ch3["end_min"] - 19.24) <= 0.01,
                        f"ch3 end = {ch3['end_min']:.6f} min"))
    assertions.append(A("ch3_span_min", 9.62, round(ch3["end_min"] - ch3["start_min"], 2),
                        abs((ch3["end_min"] - ch3["start_min"]) - 9.62) <= 0.01,
                        "ch3 carries the micro-band drive bursts + silence windows"))

    # ---- the golden point is in ch5 ---------------------------------------
    assertions.append(A("golden_point_37.082_min_in_ch5", 5,
                        cmap["golden_point_chapter"],
                        cmap["golden_point_chapter"] == 5,
                        f"golden point {golden:.6f} min -> ch{cmap['golden_point_chapter']} "
                        f"[{ch5['start_min']:.4f}, {ch5['end_min']:.4f}]"))
    assertions.append(A("golden_point_value", 37.0820393249937, golden,
                        abs(golden - 37.0820393249937) <= 1e-9,
                        "61.8033988749895 % of 60 min"))

    # ---- the weights sum ---------------------------------------------------
    assertions.append(A("weights_1dp_sum_99.9_percent", 99.9,
                        cmap["weights_rounded_sum_pct"],
                        abs(cmap["weights_rounded_sum_pct"] - 99.9) <= 0.05,
                        "the manifest's 1-dp rounded weights sum to 99.9 %"))
    assertions.append(A("weights_exact_sum_100_percent", 100.0,
                        round(sum(cmap["weights_exact"]) * 100.0, 10),
                        abs(sum(cmap["weights_exact"]) - 1.0) <= 1e-12,
                        "the exact normalized weights sum to exactly 1"))

    # ---- the exact weights match RESEARCH.md §2 ---------------------------
    w_devs = [abs(a - b) for a, b in zip(cmap["weights_exact"], RESEARCH_EXACT_WEIGHTS)]
    assertions.append(A("exact_weights_match_research_table", 1e-6, max(w_devs),
                        max(w_devs) <= 1e-6,
                        "RESEARCH.md §2 exact normalized weights reproduced"))

    # ---- the boundaries match RESEARCH.md §2 ------------------------------
    b_devs = []
    for (rs, re), c in zip(RESEARCH_BOUNDARIES, ch):
        b_devs.append(abs(c["start_min"] - rs))
        b_devs.append(abs(c["end_min"] - re))
    assertions.append(A("chapter_boundaries_match_research_table", 0.01,
                        max(b_devs), max(b_devs) <= 0.01,
                        "RESEARCH.md §2 boundaries reproduced"))

    # ---- the climax is DISTINCT from ch3 ----------------------------------
    climax = cmap["climax_event"]
    in_ch3 = ch3["start_min"] <= climax["t_min"] < ch3["end_min"]
    assertions.append(A("climax_distinct_from_ch3", False, in_ch3,
                        in_ch3 is False,
                        f"climax at {climax['t_min']:.4f} min (ch{climax['chapter']}) "
                        f"vs ch3 [{ch3['start_min']:.4f}, {ch3['end_min']:.4f}]"))
    assertions.append(A("ch3_silence_windows_inside_ch3", True,
                        (cmap["ch3_silence_windows"]["start_min"] >= ch3["start_min"]
                         and cmap["ch3_silence_windows"]["end_min"] <= ch3["end_min"]),
                        (cmap["ch3_silence_windows"]["start_min"] >= ch3["start_min"]
                         and cmap["ch3_silence_windows"]["end_min"] <= ch3["end_min"])))

    # ---- chapter lookup sanity --------------------------------------------
    lookup = [(0.0, 1), (3.0, 1), (5.0, 2), (12.0, 3), (25.0, 4), (40.0, 5),
              (59.999, 5), (golden, 5)]
    lookup_ok = all(chapter_at(t, ch) == exp for t, exp in lookup)
    assertions.append(A("chapter_lookup_table", len(lookup),
                        sum(1 for t, exp in lookup if chapter_at(t, ch) == exp),
                        lookup_ok))

    outputs = {
        "chapter_map": cmap,
        "ch3": ch3,
        "ch5": ch5,
        "golden_point_min": golden,
        "climax_event": climax,
        "exact_weights": cmap["weights_exact"],
        "weights_1dp_percent": cmap["weights_percent_1dp"],
        "boundaries_min": [(c["start_min"], c["end_min"]) for c in ch],
        "lookup_table": [{"t_min": t, "expected": e, "actual": chapter_at(t, ch)}
                         for t, e in lookup],
    }
    physics_findings = [
        f"ch3 = {ch3['start_min']:.4f}-{ch3['end_min']:.4f} min "
        f"(weight {ch3['weight_percent_1dp']} %) carries the micro-band drive "
        "bursts and the encoded silence windows.",
        f"The golden point {golden:.6f} min (61.8034 %) falls in ch5 "
        f"[{ch5['start_min']:.4f}-{ch5['end_min']:.4f}] and is a DISTINCT "
        "event from ch3 — the climax reprise opens chapter 5.",
        f"The weights sum to {cmap['weights_rounded_sum_pct']} % at 1 dp and "
        "exactly 100 % at full precision (normalized phi^-k).",
    ]
    return {
        "id": "s9",
        "title": "chapter_map (PT1/F4)",
        "inputs": inputs,
        "outputs": outputs,
        "assertions": assertions,
        "physics_findings": physics_findings,
    }


if __name__ == "__main__":
    main()
