# -*- coding: utf-8 -*-
"""Generate the demo CSI fixtures for the Wi-Fi sniffer lane.

Writes:
  * ``empty_room.json``   — the empty-room baseline (a recorded t/y series);
  * ``occupied_3p.json``  — 3 people, a known AoA (30 deg) + range (2.0 m);
  * ``occupied_1p.json``  — 1 person.

Every fixture is ``[RECORDED]`` (``phibed.sniffer.record``), labelled in its
metadata — NOT a hardware capture.  Run from the campaign root:

    python 17_PHI_BED_CAMPAIGN/ui/examples/make_fixtures.py
"""
from __future__ import annotations

import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_CAMPAIGN = _HERE.parents[2] / "17_PHI_BED_CAMPAIGN"
if str(_CAMPAIGN) not in sys.path:
    sys.path.insert(0, str(_CAMPAIGN))

from phibed.sniffer import simulate_document, simulate_series, series_document
from phibed.sniffer.record import write_json_fixture
import json


def main() -> int:
    out = _HERE
    out.mkdir(parents=True, exist_ok=True)

    empty = simulate_series(n_people=0, seed=101)
    write_json_fixture(series_document(empty), out / "empty_room.json")

    one = simulate_series(n_people=1, seed=102)
    write_json_fixture(series_document(one), out / "occupied_1p.json")

    three = simulate_document(n_people=3, aoa_deg=30.0, range_m=2.0, seed=103)
    write_json_fixture(three, out / "occupied_3p.json")

    for name in ("empty_room.json", "occupied_1p.json", "occupied_3p.json"):
        p = out / name
        doc = json.loads(p.read_text(encoding="utf-8"))
        gt = (doc.get("metadata") or {}).get("ground_truth")
        print(f"  {name}: {p.stat().st_size} bytes  ground_truth={gt}")
    print(f"the fixtures are in {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
