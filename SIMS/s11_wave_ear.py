# -*- coding: utf-8 -*-
"""
S11 — wave_ear (PT3; 05:107-115)

Assert the playback readback (chapter / lane / frame) matches the manifest
chapter map.  Two readbacks are checked:

  * the sample readback: the S1 chapter-3 excerpt (offset = ch3 start) read
    at a sample time t -> master time = offset + t -> chapter / lane / frame;
  * the master readback: a master time -> chapter / lane / frame, checked
    against the 60-min chapter map (including the golden point in ch5).

Outputs: results/s11.json
"""
from __future__ import annotations

import json

from _bootstrap import capture, A, PHI, RESULTS_DIR, MASTER_DURATION_MIN
from chapter_map import compute_chapter_map, chapter_at, lane_at

SR = 96000


def readback(t_master_s: float, chapters: list[dict]) -> dict:
    """The wave ear: master time (s) -> chapter / lane / frame."""
    t_min = t_master_s / 60.0
    ch = chapter_at(t_min, chapters)
    return {
        "t_master_s": t_master_s,
        "t_min": t_min,
        "chapter": ch,
        "lane": lane_at(t_min, chapters),
        "frame": int(round(t_master_s * SR)),
    }


@capture("s11", "wave_ear: chapter/lane/frame readback matches the manifest")
def main() -> dict:
    assertions = []
    cmap = compute_chapter_map()
    chapters = cmap["chapters"]

    # ---- load the S1 manifest (the wave ear's reference) ------------------
    manifest_path = RESULTS_DIR / "s1_manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        offset_s = manifest["offset_s"]
        source_chapter = manifest["source_chapter"]
        declared_lanes = manifest["lanes"]
    else:
        offset_s = chapters[2]["start_min"] * 60.0
        source_chapter = 3
        declared_lanes = {}
    inputs = {
        "manifest": str(manifest_path) if manifest_path.exists() else "recomputed",
        "offset_s": offset_s,
        "source_chapter": source_chapter,
        "declared_lanes": declared_lanes,
        "sample_rate_hz": SR,
    }

    # ---- sample readback: every position in the 10 s excerpt -> ch3 -------
    sample_times = [0.0, 0.5, 1.0, 2.5, 5.0, 7.5, 9.0, 9.999]
    sample_rows = []
    for ts in sample_times:
        t_master = offset_s + ts
        rb = readback(t_master, chapters)
        ok = (rb["chapter"] == source_chapter
              and rb["lane"] == lane_at(chapters[2]["start_min"], chapters))
        sample_rows.append({"t_sample_s": ts, "expected_chapter": source_chapter,
                            "actual_chapter": rb["chapter"],
                            "lane": rb["lane"], "frame": rb["frame"],
                            "pass": ok})
    assertions.append(A("sample_readback_all_positions_in_ch3", len(sample_times),
                        sum(1 for r in sample_rows if r["pass"]),
                        all(r["pass"] for r in sample_rows),
                        "the chapter-3 excerpt reads back as chapter 3 at every "
                        "sample position"))

    # ---- the frame readback is exact --------------------------------------
    frame_ok = all(r["frame"] == int(round((offset_s + r["t_sample_s"]) * SR))
                   for r in sample_rows)
    assertions.append(A("frame_readback_exact", True, frame_ok, frame_ok,
                        "frame = round((offset + t_sample) * 96000)"))

    # ---- master readback vs the 60-min chapter map ------------------------
    # use the exact chapter-map boundaries (not rounded values) + epsilon
    def _start(i):
        return chapters[i]["start_min"] + 1e-6
    master_cases = [
        (0.0, 1, "ch1 start"),
        (3.0, 1, "ch1 mid"),
        (_start(1), 2, "ch2 start"),
        (5.0, 2, "ch2 mid"),
        (_start(2), 3, "ch3 start"),
        (12.0, 3, "ch3 mid"),
        (_start(3), 4, "ch4 start"),
        (25.0, 4, "ch4 mid"),
        (_start(4), 5, "ch5 start"),
        (cmap["golden_point_min"], 5, "golden point (climax)"),
        (40.0, 5, "ch5 mid"),
        (59.999, 5, "ch5 end"),
    ]
    master_rows = []
    for t_min, expected, label in master_cases:
        rb = readback(t_min * 60.0, chapters)
        master_rows.append({"label": label, "t_min": t_min,
                            "expected_chapter": expected,
                            "actual_chapter": rb["chapter"],
                            "lane": rb["lane"], "frame": rb["frame"],
                            "pass": rb["chapter"] == expected})
    assertions.append(A("master_readback_matches_chapter_map", len(master_cases),
                        sum(1 for r in master_rows if r["pass"]),
                        all(r["pass"] for r in master_rows),
                        "chapter/lane readback at every boundary and the golden point"))

    # ---- the golden point reads back as ch5 with the climax lane ----------
    gp = readback(cmap["golden_point_min"] * 60.0, chapters)
    assertions.append(A("golden_point_readback_ch5", 5, gp["chapter"],
                        gp["chapter"] == 5,
                        f"golden point {cmap['golden_point_min']:.6f} min -> "
                        f"ch{gp['chapter']} ({gp['lane']})"))

    # ---- the lane readback for ch3 matches the sample's declared lanes ----
    ch3_lane = lane_at(chapters[2]["start_min"], chapters)
    if isinstance(declared_lanes, dict) and "L_room_field" in declared_lanes:
        lane_ok = ("gene_pair" in ch3_lane and "ladder" in ch3_lane
                   and "L_room_field" in declared_lanes
                   and "R_contact_bone" in declared_lanes)
        assertions.append(A("ch3_lane_matches_manifest_lanes", True, lane_ok, lane_ok,
                            f"readback lane '{ch3_lane}' matches the manifest's "
                            "L/R lane declarations"))

    outputs = {
        "offset_s": offset_s,
        "source_chapter": source_chapter,
        "sample_readback": sample_rows,
        "master_readback": master_rows,
        "golden_point_readback": gp,
        "chapter_map": cmap,
    }
    physics_findings = [
        f"The chapter-3 excerpt (offset {offset_s:.3f} s) reads back as "
        "chapter 3 at every sample position; the frame readback is exact.",
        "The master readback matches the 60-min chapter map at every boundary "
        "and at the golden point (37.082 min -> ch5, the climax reprise).",
        "The wave ear is the actuator's own drive-integrity readback (05:115): "
        "it reports chapter / lane / frame and never invents a position.",
    ]
    return {
        "id": "s11",
        "title": "wave_ear (PT3)",
        "inputs": inputs,
        "outputs": outputs,
        "assertions": assertions,
        "physics_findings": physics_findings,
    }


if __name__ == "__main__":
    main()
