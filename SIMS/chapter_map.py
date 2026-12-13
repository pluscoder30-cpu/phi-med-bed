# -*- coding: utf-8 -*-
"""
SIMS/chapter_map.py — the PHI-BED chapter map (05_WAVE_CLI_DEVICE.md:82-93).

The composition weights are normalized phi^-k, ch1 = k4 ... ch5 = k0, declared
to 1 dp (sum 99.9%).  The exact normalized weights are computed from phi so the
chapter boundaries carry full precision; the 1-dp rounded set is what the
manifest prints.

Shared by S9 (chapter-map audit) and S11 (wave-ear readback vs manifest).
Read-only w.r.t. the governing docs.
"""
from __future__ import annotations

from _bootstrap import (
    PHI_INV, PHI, GOLDEN_POINT_FRAC, MASTER_DURATION_MIN,
    CHAPTER_WEIGHTS_ROUNDED,
)

CHAPTER_NAMES = [
    "ch1 rung-0 / standby",
    "ch2 biocouple ceremony",
    "ch3 micro band",
    "ch4 macro band",
    "ch5 release / return",
]

# ch1 = k4 ... ch5 = k0  (05:85-91)
CHAPTER_K = [4, 3, 2, 1, 0]


def exact_weights() -> list[float]:
    """Normalized phi^-k weights, ch1 = k4 ... ch5 = k0."""
    raw = [PHI_INV ** k for k in CHAPTER_K]
    s = sum(raw)
    return [w / s for w in raw]


def compute_chapter_map(duration_min: float = MASTER_DURATION_MIN) -> dict:
    """Full-precision chapter boundaries + the golden point."""
    w = exact_weights()
    bounds = [0.0]
    for wi in w:
        bounds.append(bounds[-1] + wi * duration_min)
    bounds[-1] = duration_min  # the last boundary is the end of the hour
    chapters = []
    for i, name in enumerate(CHAPTER_NAMES):
        chapters.append({
            "index": i + 1,
            "name": name,
            "k": CHAPTER_K[i],
            "weight_exact": w[i],
            "weight_percent_1dp": round(w[i] * 100.0, 1),
            "start_min": bounds[i],
            "end_min": bounds[i + 1],
        })
    golden = GOLDEN_POINT_FRAC * duration_min
    return {
        "duration_min": duration_min,
        "weights_exact": w,
        "weights_percent_1dp": [round(wi * 100.0, 1) for wi in w],
        "weights_rounded_sum_pct": round(sum(CHAPTER_WEIGHTS_ROUNDED), 1),
        "chapters": chapters,
        "golden_point_min": golden,
        "golden_point_chapter": chapter_at(golden, chapters),
        "climax_event": {
            "name": "CLIMAX reprise (golden point)",
            "t_min": golden,
            "chapter": chapter_at(golden, chapters),
        },
        "ch3_silence_windows": {
            "start_min": chapters[2]["start_min"],
            "end_min": chapters[2]["end_min"],
            "duty": 0.10,
        },
    }


def chapter_at(t_min: float, chapters: list[dict]) -> int:
    """Chapter index (1-based) at a time in minutes."""
    for ch in chapters:
        if ch["start_min"] <= t_min < ch["end_min"]:
            return ch["index"]
    # the exact end of the hour belongs to the last chapter
    return chapters[-1]["index"]


def lane_at(t_min: float, chapters: list[dict] | None = None) -> str:
    """The declared lane for a chapter (05:87-91)."""
    if chapters is None:
        chapters = compute_chapter_map()["chapters"]
    idx = chapter_at(t_min, chapters)
    lanes = {
        1: "schumann_7.83Hz_standby_floor",
        2: "biocouple_handshake_carriers",
        3: "gene_pair_lanes + ladder_comb",
        4: "schumann_ladder_loops_12.67-963.07Hz",
        5: "composite_standdown_rung_descent",
    }
    return lanes[idx]


if __name__ == "__main__":
    m = compute_chapter_map()
    for ch in m["chapters"]:
        print(f"ch{ch['index']} k={ch['k']} {ch['weight_percent_1dp']:>5.1f}%  "
              f"{ch['start_min']:.4f} - {ch['end_min']:.4f} min  {ch['name']}")
    print("weights 1dp:", m["weights_percent_1dp"], "sum", m["weights_rounded_sum_pct"])
    print("golden point:", round(m["golden_point_min"], 6), "min -> ch", m["golden_point_chapter"])
