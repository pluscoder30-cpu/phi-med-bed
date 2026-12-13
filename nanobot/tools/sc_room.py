#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SC_ROOM — the room-model integrity check (the system-checks receipt's command).

Recomputes the sensor run (nanobot_sensors, seed 1900) INDEPENDENTLY (the model
cache is bypassed) and compares the values embedded in ROOM_MODEL.html against
it: the digest, the map accuracy, the beams, the build origin, the clearance,
the formation slots (with the per-slot coupling + kappa), the node field (the
digest, the golden coverage, the ladder invariant, the features), the mode
spectrum (the fundamentals + the dimensional readout), the geometry (the medial
disc, the obstacles, the slots, the lattice), the quasi-neuron location, and
the sensor overlays (the beam rungs, the anchors, the drive paths, the
multi-path).

THE CHECKS ARE NON-VACUOUS: ``python tools/sc_room.py --selftest`` tampers a deep
copy of the parsed data (one field at a time) and asserts that the matching
check FAILS — a check that cannot fail is not a check.

Run from anywhere (file-relative):  python tools/sc_room.py
Exit 0 = the HTML carries the sensor run's numbers; 1 = a mismatch.
"""
from __future__ import annotations

import copy
import json
import os
import re
import sys
from typing import Any

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
from nanobot_paths import NB_ROOT, PHYLLO_DIR, XRF_DIR, register_paths  # noqa: E402

register_paths()

import nanobot_sensors as S  # noqa: E402

SOUL_SEED = 1900
HTML_PATH = os.path.join(NB_ROOT, "data", "ROOM_MODEL.html")


def extract(html: str) -> dict:
    """The embedded DATA block (the JSON the generator wrote)."""
    m = re.search(r"const DATA = (\{.*?\});\r?\n", html, re.S)
    if not m:
        raise ValueError("the DATA block is absent from ROOM_MODEL.html")
    return json.loads(m.group(1))


def _close(a: Any, b: Any, tol: float = 1e-6) -> bool:
    return abs(float(a) - float(b)) <= tol


def checks(data: dict, rec: dict) -> list:
    """The layer-by-layer comparison (the HTML's data vs the recompute)."""
    out = []
    def add(name: str, ok: bool, detail: str = "") -> None:
        out.append((name, bool(ok), detail))

    c, r = data.get("core", {}), rec.get("core", {})
    if not c:
        return [("data.core_present", False, "the core is absent from the HTML")]

    # --- the digest + the layers -------------------------------------------
    add("digest", data.get("digest") == rec.get("digest"),
        f"html {str(data.get('digest'))[:16]}... vs recompute "
        f"{str(rec.get('digest'))[:16]}...")
    add("layers", list(data.get("meta", {}).get("layers", [])) == list(S.MODEL_LAYERS),
        f"the layers {data.get('meta', {}).get('layers')}")

    # --- the map + the build origin ----------------------------------------
    add("map_accuracy_pct", _close(c["accuracy_pct"], r["accuracy_pct"], 0.06),
        f"html {c['accuracy_pct']} vs recompute {r['accuracy_pct']}")
    add("beams", int(c["beams"]) == int(r["beams"]),
        f"html {c['beams']} vs recompute {r['beams']}")
    add("origin_x", _close(c["origin"]["x"], r["origin"]["x"], 0.06),
        f"html {c['origin']['x']} vs recompute {r['origin']['x']}")
    add("origin_y", _close(c["origin"]["y"], r["origin"]["y"], 0.06),
        f"html {c['origin']['y']} vs recompute {r['origin']['y']}")
    add("free_cells", int(c["origin"]["free_cells"]) == int(r["origin"]["free_cells"]),
        f"html {c['origin']['free_cells']} vs recompute {r['origin']['free_cells']}")
    add("clearance_pct", _close(c["origin"]["clearance_pct"],
                                r["origin"]["clearance_pct"], 0.06),
        f"html {c['origin']['clearance_pct']} vs recompute "
        f"{r['origin']['clearance_pct']}")

    # --- the node field -----------------------------------------------------
    nf, nr = c["node_field"], r["node_field"]
    add("node_field.digest", nf["digest"] == nr["digest"],
        f"html {nf['digest'][:16]}... vs recompute {nr['digest'][:16]}...")
    add("node_field.cardinality",
        int(nf["n_nodes"]) == S.NX * S.NY == int(nr["n_nodes"])
        and int(nf["n_free"]) + int(nf["n_occupied"]) == S.NX * S.NY,
        f"{int(nf['n_nodes'])} nodes ({int(nf['n_free'])} free + "
        f"{int(nf['n_occupied'])} occupied)")
    add("node_field.addresses",
        _close(nf["addresses"]["golden_coverage"],
               nr["addresses"]["golden_coverage"], 1e-9)
        and nf["addresses"]["ladder_invariant_rel_err"] < 1e-12,
        f"the golden coverage {nf['addresses']['golden_coverage']*100:.1f}% of "
        f"{S.BEAMS_PER_ANCHOR} rungs; the ladder invariant rel err "
        f"{nf['addresses']['ladder_invariant_rel_err']:.2e}")
    add("node_field.features",
        set(nf["features"]) == set(nr["features"]) == {"wall", "desk", "bench", "free"},
        f"the features { {k: int(v) for k, v in nf['features'].items()} }")

    # --- the mode spectrum + the dimensional readout -----------------------
    ms, mr = c["mode_spectrum"], r["mode_spectrum"]
    add("modes.count", int(ms["n_modes"]) == int(mr["n_modes"]) == 63,
        f"{int(ms['n_modes'])} modes")
    add("modes.fundamentals",
        all(_close(ms["fundamentals"][k], mr["fundamentals"][k], 1e-3)
            for k in ("f100_hz", "f010_hz", "f001_hz")),
        f"f100/f010/f001 = {ms['fundamentals']['f100_hz']/1e6:.6f} / "
        f"{ms['fundamentals']['f010_hz']/1e6:.6f} / "
        f"{ms['fundamentals']['f001_hz']/1e6:.6f} MHz")
    ro = ms["dimensional_readout"]
    add("modes.dimensional_readout",
        _close(ro["Lx_ratio"], 1.0, 1e-9) and _close(ro["Ly_ratio"], 1.0, 1e-9)
        and _close(ro["Lz_ratio"], 1.0, 1e-9)
        and _close(ro["Lx_m"], r["mode_spectrum"]["dimensional_readout"]["Lx_m"], 1e-6),
        f"Lx/Ly/Lz = {ro['Lx_m']:.4f} / {ro['Ly_m']:.4f} / {ro['Lz_m']:.4f} m "
        f"(the ratios {ro['Lx_ratio']:.6f} / {ro['Ly_ratio']:.6f} / "
        f"{ro['Lz_ratio']:.6f})")

    # --- the geometry -------------------------------------------------------
    g, gr = c["geometry"], r["geometry"]
    add("geometry.medial_disc",
        _close(g["clearance"]["disc_radius_m"],
               gr["clearance"]["disc_radius_m"], 1e-6)
        and _close(g["clearance"]["disc_radius_m"], 0.9698, 1e-3),
        f"the largest free disc r {g['clearance']['disc_radius_m']:.4f} m "
        f"(the declared 0.9698 m)")
    oh = {o["label"]: o for o in g["obstacles"]}
    rh = {o["label"]: o for o in gr["obstacles"]}
    add("geometry.obstacles",
        set(oh) == set(rh) == {"wall", "desk", "bench"}
        and oh["desk"]["span_cells"] == rh["desk"]["span_cells"] == [6, 3]
        and oh["bench"]["span_cells"] == rh["bench"]["span_cells"] == [3, 6],
        f"the wall {int(oh['wall']['cells'])} cells; the desk "
        f"{oh['desk']['span_cells']} / the bench {oh['bench']['span_cells']}")
    add("geometry.slots",
        len(g["slots"]) == len(gr["slots"]) == 8
        and all(s["free"] for s in g["slots"])
        and all(_close(a["node_coherence"], b["node_coherence"], 1e-6)
                for a, b in zip(g["slots"], gr["slots"])),
        f"the 8 slots free; the node coherences "
        f"{[round(s['node_coherence'], 5) for s in g['slots']]}")
    add("geometry.slot_lattice",
        int(g["slot_lattice"]["overlap_count"])
        == int(gr["slot_lattice"]["overlap_count"]) == 0
        and g["slot_lattice"]["nn_cv"] < 0.5,
        f"the NN CV {g['slot_lattice']['nn_cv']:.4f}, the direction entropy "
        f"{g['slot_lattice']['direction_entropy']:.4f}, the overlaps "
        f"{int(g['slot_lattice']['overlap_count'])}")

    # --- the quasi-neuron location -----------------------------------------
    lc, lr = c["location"], r["location"]
    add("location.fix",
        _close(lc["fix_xy_m"][0], lr["fix_xy_m"][0], 1e-6)
        and _close(lc["fix_xy_m"][1], lr["fix_xy_m"][1], 1e-6)
        and lc["fix_err_m"] < 0.005,
        f"the fix ({lc['fix_xy_m'][0]:.4f}, {lc['fix_xy_m'][1]:.4f}) m, the err "
        f"{lc['fix_err_m']*1000:.3f} mm")
    add("location.quasi_neuron",
        0.5 <= lc["quasi_neuron"]["coherence"] <= S.C_CRIT
        and _close(lc["quasi_neuron"]["coherence"],
                   lr["quasi_neuron"]["coherence"], 1e-6)
        and int(lc["quasi_neuron"]["golden_index"])
        == int(lr["quasi_neuron"]["golden_index"]),
        f"the golden index {int(lc['quasi_neuron']['golden_index'])}, the ladder "
        f"rung {lc['quasi_neuron']['ladder_rung']:.3f}, the coherence "
        f"{lc['quasi_neuron']['coherence']:.6f}")
    add("location.feature",
        lc["layout_meaning"]["feature"] in ("wall", "desk", "bench", "free")
        and lc["layout_meaning"]["feature"] == lr["layout_meaning"]["feature"],
        f"the node's feature {lc['layout_meaning']['feature']} (the nearest "
        f"{lc['layout_meaning']['nearest_feature']})")

    # --- the formation (the coupling reading + the kappa model) -------------
    f, fr = c["formation"], r["formation"]
    add("formation.n", len(f) == len(fr) == 8, f"{len(f)} slots")
    add("formation.free",
        all(bool(s["free"]) for s in f)
        and all(_close(a["x"], b["xy_m"][0], 1e-6)
                and _close(a["y"], b["xy_m"][1], 1e-6)
                for a, b in zip(f, gr["slots"])),
        "the 8 formation slots are FREE in the recompute")
    add("formation.coupling",
        all(x["coupling"] >= S.PHI_INV - 1e-12 for x in f)
        and all(_close(a["coupling"], b["coupling"], 1e-9)
                for a, b in zip(f, fr)),
        f"the per-slot coupling reading >= phi^-1 (the min "
        f"{min(x['coupling'] for x in f):.4f}); the kappa MODEL "
        f"[{min(x['kappa'] for x in f):.4f}, {max(x['kappa'] for x in f):.4f}]")

    # --- the sensor overlays ------------------------------------------------
    sn, snr = c["sensors"], r["sensors"]
    add("sensors.beam_rungs",
        len(sn["beam_rungs"]) == len(snr["beam_rungs"]) == 4 * S.BEAMS_PER_ANCHOR
        and all(_close(x["theta_rad"],
                       (int(x["k"]) * S.GOLDEN_ANGLE_RAD) % (2.0 * np.pi), 1e-6)
                for x in sn["beam_rungs"]),
        f"the {len(sn['beam_rungs'])} golden-angle rungs (theta_k = k*GA mod 2pi)")
    add("sensors.anchors",
        len(c["anchors"]) == len(r["anchors"]) == 4
        and all(_close(a["x"], b["x"], 1e-9) and _close(a["y"], b["y"], 1e-9)
                for a, b in zip(c["anchors"], r["anchors"])),
        "the 4 CSI anchors")
    add("sensors.drive_paths",
        len(sn["drive_paths"]) == len(snr["drive_paths"]) == 8
        and all(len(p) >= 2 for p in sn["drive_paths"]),
        f"the 8 drive paths (the lengths "
        f"{[len(p) for p in sn['drive_paths']]})")
    add("sensors.multipath",
        len(sn["multipath"]) == len(snr["multipath"]) == 4
        and all(0.0 <= mp["coherence"] <= 2.0 for mp in sn["multipath"])
        and all(_close(a["coherence"], b["coherence"], 1e-6)
                for a, b in zip(sn["multipath"], snr["multipath"])),
        f"the 4 multi-path terms (the coherence "
        f"{[round(mp['coherence'], 4) for mp in sn['multipath']]})")

    # --- the zero-discipline (the model's FIELD readings) -------------------
    def _zeros(core: dict) -> int:
        readings = {
            "node_addresses": core["node_field"]["addresses"],
            "modes": [{"f_hz": m["f_hz"], "ladder_rung": m["ladder_rung"],
                       "f_phi_k0_hz": m["f_phi_k0_hz"],
                       "f_phi_k1_hz": m["f_phi_k1_hz"]}
                      for m in core["mode_spectrum"]["modes"]],
            "readout": core["mode_spectrum"]["dimensional_readout"],
            "clearance": core["geometry"]["clearance"],
            "quasi_neuron": {k: core["location"]["quasi_neuron"][k] for k in
                             ("node_coordinate", "t_coordinate", "kappa",
                              "coherence", "ladder_rung", "freq_hz")},
            "formation": [{"coupling": x["coupling"]} for x in core["formation"]],
            "multipath": [{"coherence": mp["coherence"], "visibility": mp["visibility"]}
                          for mp in core["sensors"]["multipath"]],
        }
        return S._bare_zero_count(readings)
    add("zero_discipline", _zeros(c) == 0,
        f"{_zeros(c)} bare zeros in the model's FIELD readings")
    return out


def _verdict(rows: list) -> tuple:
    ok = all(r[1] for r in rows)
    for name, good, detail in rows:
        print(f"{'PASS' if good else 'FAIL'} {name:32s} {detail}")
    return ok, rows


def main() -> int:
    argv = list(sys.argv[1:])
    if "--selftest" in argv:
        return _selftest()

    try:
        html = open(HTML_PATH, encoding="utf-8").read()
        data = extract(html)
    except (OSError, ValueError) as exc:
        print(f"FAIL: {exc}")
        return 1

    # the INDEPENDENT recompute (the model cache is bypassed)
    rec = S.model_data(seed=SOUL_SEED, use_cache=False)
    rows = checks(data, rec)
    ok, _ = _verdict(rows)
    print(f"ROOM_MODEL_MATCH {ok}")
    return 0 if ok else 1


def _selftest() -> int:
    """The non-vacuity proof: tamper one field at a time; the check must FAIL."""
    html = open(HTML_PATH, encoding="utf-8").read()
    data = extract(html)
    rec = S.model_data(seed=SOUL_SEED, use_cache=False)
    base = checks(data, rec)
    ok0, _ = _verdict(base)
    print(f"\nthe untampered model: {'PASS' if ok0 else 'FAIL'} "
          f"({sum(1 for r in base if r[1])}/{len(base)})")
    if not ok0:
        print("the untampered model must pass before the tamper test means anything")
        return 1

    # (path, the expected check name)
    TAMPERS = [
        (("digest",), "digest"),
        (("core", "accuracy_pct"), "map_accuracy_pct"),
        (("core", "beams"), "beams"),
        (("core", "node_field", "n_nodes"), "node_field.cardinality"),
        (("core", "node_field", "digest"), "node_field.digest"),
        (("core", "mode_spectrum", "n_modes"), "modes.count"),
        (("core", "mode_spectrum", "fundamentals", "f100_hz"), "modes.fundamentals"),
        (("core", "geometry", "clearance", "disc_radius_m"), "geometry.medial_disc"),
        (("core", "geometry", "slot_lattice", "overlap_count"), "geometry.slot_lattice"),
        (("core", "location", "quasi_neuron", "coherence"), "location.quasi_neuron"),
        (("core", "formation", 0, "coupling"), "formation.coupling"),
        (("core", "sensors", "beam_rungs", 0, "theta_rad"), "sensors.beam_rungs"),
        (("core", "sensors", "multipath", 0, "coherence"), "sensors.multipath"),
        (("core", "origin", "x"), "origin_x"),
    ]

    def _get(d: dict, path: tuple) -> Any:
        for k in path:
            d = d[k]
        return d

    def _set(d: dict, path: tuple, v: Any) -> None:
        for k in path[:-1]:
            d = d[k]
        d[path[-1]] = v

    failed = []
    for path, name in TAMPERS:
        tampered = copy.deepcopy(data)
        try:
            cur = _get(tampered, path)
            if isinstance(cur, str):
                _set(tampered, path, cur + "x")
            elif isinstance(cur, (int, float)):
                _set(tampered, path, cur + 1.0)
            else:
                _set(tampered, path, cur)
        except (KeyError, IndexError, TypeError):
            failed.append((name, "the tamper path is absent"))
            continue
        rows = dict((n, g) for n, g, _ in checks(tampered, rec))
        if rows.get(name, True):
            failed.append((name, "the tampered field did NOT fail its check"))
    if failed:
        print("\nTHE TAMPER TEST FAILED (a check is vacuous):")
        for name, why in failed:
            print(f"  {name}: {why}")
        return 1
    print(f"\nTHE TAMPER TEST: {len(TAMPERS)}/{len(TAMPERS)} tampers each failed "
          f"their check - the checks are non-vacuous")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
