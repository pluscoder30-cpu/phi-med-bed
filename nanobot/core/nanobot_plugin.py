#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE NANOBOT PLUGIN - attaches to the XRF instrument (imported READ-ONLY).

The plugin lives in the PHI-BED campaign
(med-bed/17_PHI_BED_CAMPAIGN/nanobot/) and imports the instrument READ-ONLY from
the estate's XRF folder (32_PHI_PHYSICS/XRF, resolved by core/nanobot_paths.py:
the walk-up + the XRF_DIR env override). The instrument's engine/ and sniffer/
are frozen to the release zip (currently 6/7 byte-identical: engine/inversion.py
differs - disk 26542 B vs zip 26536 B, a 6-byte comment edit; re-freeze the XRF
zip to restore 7/7) - nothing here edits them.

The nanobot mechanics live HERE, inside the plugin:

  * the NANOBOT ENDEMMEMBERS — the candidates from the air/field searches:
    the engineered-element nanomaterials (the SP-ICP-MS set: TiO2, ZnO, Ag,
    CeO2, Au), the magnetic (Fe3O4), the smart-dust substrate (Si), and the
    multi-element particle (TiAgAu — the ME-SP-ICP-MS target).

  * the FORWARD SIGNATURE — the endmember -> the XRF's forward operator
    (engine.forward) -> the spectrum the instrument would see.

  * the POPULATION — the air's element areal density -> the nanobot count
    (the single-particle logic: the metal mass / the per-particle mass).

  * the COIL CLASS — Law 2397's channels (the in-phase magnetization vs the
    quadrature eddy; the material's field-responsiveness).

  * the TRAINABLE (the kappa-coupling; the reading moves with the field) and
    the PROGRAMMABLE (the 816D carrier; the eigenstate command channel).

USAGE:
  python core/nanobot_plugin.py search <read.json | session.json>   # the real air
  python core/nanobot_plugin.py excite <endmember> [--mass-ug N]    # the spiked proof
  python core/nanobot_plugin.py field                              # the field carriers
  python core/nanobot_plugin.py log                                 # the endmember library

Every search/excite seals its report through the XRF's OWN receipt hasher
(sniffer.receipt: the canonical-JSON SHA-256 body + the prev_hash chain +
the ES256/SHA-256 attestation) and appends it to the chain -- the detection
enters the same honest record as the spectroscopy. Verify:
  python -c "import sys; sys.path.insert(0,'core'); from nanobot_paths import register_paths; register_paths(); import sniffer.receipt as r; v=r.verify_chain('data/NANOBOT_CHAIN.jsonl'); print('receipts', v['n'], 'ok', v['ok'], 'genesis_ok', v['genesis_ok'])"
"""

from __future__ import annotations

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
from nanobot_paths import NB_ROOT, PHYLLO_DIR, XRF_DIR, register_paths  # noqa: E402

register_paths()

#: XRF_DIR (the FROZEN engine/ + sniffer/) and PHYLLO_DIR (the assembler's
#: recipe_book / corpus_transport / grow sim) are resolved by core/nanobot_paths.py
#: (the walk-up + the XRF_DIR / PHYLLO_DIR env overrides). The instrument is
#: never edited; it is imported read-only.

# HOOKUP (Hookup Piece 13, sub-piece A, map row H23 — CAN HOOK, IN PART,
# the part named here): this plugin's fusion counts are the finished
# created NanoSensorFusion (manifest campaign Board P-028 — CREATED-RUN
# at its label, Board P-028 CLOSED), bound by the PYTHONPATH road in the
# piece record: the created tree's parent first on PYTHONPATH, so the
# import below binds the created tree. The detection report's three
# counts — the fused air search's found / flagged / usable counts — run
# through it (provenance_count, a ResidentArray read-back) and are read
# back at their sites in detect_air. The plugin's coupling/calibration
# quantities proper (the sigma/mu_r coupling model, the channel reading,
# the emergence cycles) are float law-forms: neither created surface
# carries a float quantity, so they stand in this file's own forms at
# their labels, named in the piece record — not carried as hooked. The
# read-back leg and the XRF receipt seal leg stand at their own
# standings (item 6; map §4 C4), untouched.
import nanosensorfusion  # noqa: E402

from engine import constants as C          # noqa: E402
from engine import detector as DET          # noqa: E402
from engine import elements as EL          # noqa: E402
from engine import forward as FWD          # noqa: E402
from engine import inversion as INV        # noqa: E402
from engine import metals as MT            # noqa: E402
from engine import phi_laws as PHI         # noqa: E402

# ---------------------------------------------------------------------------
# THE CANDIDATES (the searches' findings, the provenance labelled)
# ---------------------------------------------------------------------------
#: The engineered-element nanomaterial (EENM) endmembers [REFERENCE: the
#: SP-ICP-MS literature — TiO2 / ZnO / Ag / CeO2 / Au; the smart-dust reviews
#: (Si); the multi-element ME-SP-ICP-MS targets].
NANOBOT_ENDEMMEMBERS = {
    "TiO2":   {"counts": {"Ti": 1, "O": 2}, "density": 4.23, "marker": "Ti",
               "kind": "EENM oxide (SP-ICP-MS)"},
    "ZnO":    {"counts": {"Zn": 1, "O": 1}, "density": 5.61, "marker": "Zn",
               "kind": "EENM oxide (SP-ICP-MS)"},
    "Ag":     {"counts": {"Ag": 1}, "density": 10.49, "marker": "Ag",
               "kind": "EENM metal (SP-ICP-MS)"},
    "CeO2":   {"counts": {"Ce": 1, "O": 2}, "density": 7.22, "marker": "Ce",
               "kind": "EENM oxide (the catalyst)"},
    "Au":     {"counts": {"Au": 1}, "density": 19.30, "marker": "Au",
               "kind": "EENM metal (SP-ICP-MS)"},
    "Fe3O4":  {"counts": {"Fe": 3, "O": 4}, "density": 5.17, "marker": "Fe",
               "kind": "the magnetic (the coil in-phase)"},
    "Si":     {"counts": {"Si": 1}, "density": 2.33, "marker": "Si",
               "kind": "the smart-dust substrate"},
    "TiAgAu": {"counts": {"Ti": 1, "Ag": 1, "Au": 1}, "density": 11.6,
               "marker": ("Ti", "Ag", "Au"), "kind": "the multi-element (ME-SP-ICP-MS)"},
}

#: The crustal baseline (ppm by mass) [REFERENCE: Taylor & McLennan 1985 / CRC].
CRUSTAL_PPM = {
    "Al": 8.13e4, "Si": 2.77e5, "Fe": 3.50e4, "Ca": 2.53e4, "Na": 2.03e4,
    "Mg": 1.78e4, "K": 1.66e4, "Ti": 4.19e3, "Mn": 605.0, "Cu": 25.0,
    "Zn": 70.0, "Ni": 20.0, "Co": 12.0, "Pb": 15.0, "Ag": 0.05, "Au": 0.002,
    "Ce": 60.0, "La": 30.0, "Nd": 26.0,
}

PARTICLE_RADIUS_NM = 10.0
EF_THRESHOLD = 5.0
GAMMA_TRAIN = 0.0118
TRAIN_HORIZON = 9029


# ---------------------------------------------------------------------------
# THE FORWARD SIGNATURE (the XRF's operator, driven from here)
# ---------------------------------------------------------------------------
def _bench_excitation():
    e = FWD.np.arange(500.0, 25000.0, 100.0)
    return FWD.Excitation(e, FWD.np.full(e.shape, 1.0e6), "declared bench flux")


def endmember_fractions(name: str) -> dict:
    """The endmember's element mass fractions (exact from its formula)."""
    e = NANOBOT_ENDEMMEMBERS[name]
    masses = {s: n * EL.element(s).mass for s, n in e["counts"].items()}
    tot = sum(masses.values())
    return {EL.element(s).z: m / tot for s, m in masses.items()}


def forward_signature(name: str, areal_g_cm2: float = 1e-8) -> dict:
    """The endmember's XRF signature: the forward operator's spectrum peaks."""
    comp = endmember_fractions(name)
    areal = {z: f * areal_g_cm2 for z, f in comp.items()}
    sample = FWD.Sample(areal, label=f"nanobot:{name}")
    spec = FWD.forward_spectrum(sample, _bench_excitation(), live_time_s=100.0)
    energy = FWD.np.asarray(spec.energy_ev)
    counts = FWD.np.asarray(spec.counts)
    # the peaks: the local maxima above the background
    peaks = []
    for i in range(1, len(counts) - 1):
        if counts[i] > counts[i - 1] and counts[i] >= counts[i + 1] and counts[i] > 1.0:
            peaks.append({"energy_ev": float(energy[i]), "counts": float(counts[i])})
    peaks.sort(key=lambda p: -p["counts"])
    return {"endmember": name, "areal_g_cm2": areal_g_cm2,
            "peaks": peaks[:6], "total_counts": float(counts.sum())}


# ---------------------------------------------------------------------------
# THE POPULATION (the single-particle logic)
# ---------------------------------------------------------------------------
def particle_count(marker_areal_ug_cm2: float, name: str,
                   radius_nm: float = PARTICLE_RADIUS_NM) -> dict:
    """The marker's areal mass -> the endmember's particle count (per cm^2)."""
    e = NANOBOT_ENDEMMEMBERS[name]
    frac = endmember_fractions(name)
    z = EL.element(e["marker"]).z if isinstance(e["marker"], str) else None
    marker_fraction = frac.get(z, 0.0)
    if marker_fraction <= 0.0:
        return {"count_per_cm2": 0.0, "endmember_areal_g_cm2": 0.0}
    endmember_areal_g = marker_areal_ug_cm2 * 1e-6 / marker_fraction
    r_cm = radius_nm * 1e-7
    v_cm3 = (4.0 / 3.0) * math.pi * r_cm ** 3
    per_particle_g = v_cm3 * e["density"]
    n = endmember_areal_g / per_particle_g if per_particle_g > 0 else 0.0
    return {"count_per_cm2": n, "endmember_areal_g_cm2": endmember_areal_g,
            "per_particle_g": per_particle_g}


# ---------------------------------------------------------------------------
# THE FIELD CRITERIA (the corpus's physics)
# ---------------------------------------------------------------------------
def coil_class(symbol: str) -> str:
    m = MT.metal(symbol)
    if symbol in ("Fe", "Co", "Ni"):
        return "ferrous_in_phase"
    if (m.conductivity_s_m or 0.0) > 1e5:
        return "conductive_quadrature"
    return "weak"


def coupling_model(symbol: str) -> float:
    """The raw sigma/mu_r kappa MODEL [MODELLED — the coil measures it].

    A model output may read 0.0: that is a declared MODEL statement ("this
    material shows no trainable coupling in the model"), not a field reading.
    """
    m = MT.metal(symbol)
    sigma = m.conductivity_s_m or 0.0
    mu = m.rel_permeability or 1.0
    c = max(0.0, min(1.0, (math.log10(sigma) - 4.0) / 3.0)) if sigma > 0 else 0.0
    if mu > 1.5:
        c = max(c, min(1.0, (mu - 1.0) / 100.0))
    return c


def coupling(symbol: str) -> float:
    """The channel READING (Law 171 / 2397): a still channel reads the
    phi-ground phi^-1 = 0.6180339887, never zero — the dead channel does not
    exist. The drive/trainability use `coupling_model`; the reports read this."""
    return max(coupling_model(symbol), PHI.PHI_INV)


def trainable(symbol: str) -> dict:
    """The kappa-channel: the structure's field-coupling (the teachability).
    The verdict is the MODEL's (a grounded reading is not trainability)."""
    km = coupling_model(symbol)
    return {"coupling": coupling(symbol), "kappa_model": km,
            "trainable": km > 0.05}


def programmable(symbol: str) -> dict:
    """The carrier: the 816D eigenstate holds when the trained coherence
    reaches the emergence (C_crit) under the constructive transport.
    The trainability is the kappa MODEL's (a grounded reading is not it)."""
    coh = C.PHI_INV * C.PHI_INV * coupling_model(symbol)
    if coh <= 0.0:
        return {"carrier_dim": C.CARRIER_DIM, "programmable": False,
                "cycles_to_emergence": None}
    n = (math.log(C.C_CRIT / coh) / math.log(1.0 + GAMMA_TRAIN)
         if coh < C.C_CRIT else 0.0)
    return {"carrier_dim": C.CARRIER_DIM, "programmable": n <= TRAIN_HORIZON,
            "cycles_to_emergence": float(n)}


# ---------------------------------------------------------------------------
# THE READBACK (the arrangement-not-creation gate) — the BENCH head
# ---------------------------------------------------------------------------
def readback(mass_by_z_g: dict, label: str, spot_cm2: float = 1.0,
             head: str = "CODE_WINDOWLESS", air_path_cm: float = 0.0,
             live_time_s: float = 100.0) -> list:
    """Forward the sample on the BENCH head (CODE_WINDOWLESS, 0 cm air).

    `mass_by_z_g` is the collected mass per element (g); the areal density is
    the mass over the collected spot (spot_cm2, declared). Returns the
    detected element symbols, sorted.
    """
    areal = {int(z): float(m) / float(spot_cm2) for z, m in mass_by_z_g.items()
             if float(m) > 0.0}
    sample = FWD.Sample(areal, label=label)
    det = DET.PRESETS[head]
    e_grid = FWD.np.arange(500.0, 25000.0, 100.0)
    exc = FWD.Excitation.code(40.0, "Rh", total_flux=1e10)
    spec = FWD.forward_spectrum(sample, exc, det, air_path_cm=air_path_cm,
                                live_time_s=live_time_s, energy_grid=e_grid)
    analysis = INV.analyze(spec)
    return sorted(v["element"] for v in analysis.get("elements", {}).values())


def readback_gate(arranged, detected, blank_detected) -> dict:
    """The TWO-SIDED arrangement-not-creation gate.

    Every arranged element must read, AND no un-arranged element may read
    above the measured blank. A one-way subset test passes ambient background
    as if it were the built form; the blank is the negative control.
    """
    missing = sorted(set(arranged) - set(detected))
    spurious = sorted(set(detected) - set(arranged) - set(blank_detected))
    return {"balanced": not missing and not spurious,
            "missing": missing, "spurious": spurious,
            "blank": sorted(blank_detected)}


def readback_quantity(mass_by_z_g: dict, label: str,
                      spot_cm2: float = 1.0) -> dict:
    """The read-back leg as a quantity carrier (Stage 2, item 6).

    A caller's decided quantity is carried as the collected mass register
    (grams per element, keyed by Z) over the declared spot; the register
    passes through this module's standing read-back leg — `readback()`
    (the forward spectrum + the inversion) read against the blank through
    the two-sided `readback_gate()` — and the gate's return is what the
    caller reads back at its deciding site. Returns the arranged symbols
    (the register's elements), the detected symbols, the blank, and the
    gate dict itself. The gate's two sides stand as they stand: on
    multi-element registers the inversion also reports trace elements
    beyond the register (the spurious side — the same superset the EM-ear
    battery records while its own gate reads the arranged subset), so a
    caller deciding a carried quantity reads the gate's missing side
    (every arranged element detected) and names the spurious side in its
    own record; nothing here masks either side.
    """
    arranged = sorted({EL.element(int(z)).symbol for z, m in mass_by_z_g.items()
                       if float(m) > 0.0})
    detected = readback(mass_by_z_g, label, spot_cm2=spot_cm2)
    blank = readback({}, f"{label} (the blank)")
    gate = readback_gate(arranged, detected, blank)
    return {"arranged": arranged, "detected": detected, "blank": blank,
            "gate": gate, "balanced": gate["balanced"]}


# ---------------------------------------------------------------------------
# THE DETECTION
# ---------------------------------------------------------------------------
def detect_air(element_areal_ug_cm2: dict, radius_nm: float = PARTICLE_RADIUS_NM,
               ef_threshold: float = EF_THRESHOLD) -> dict:
    """The air sample's element areal -> the nanobot population + the verdict."""
    al = float(element_areal_ug_cm2.get("Al", 0.0) or 0.0)
    found = []
    for name, e in NANOBOT_ENDEMMEMBERS.items():
        markers = e["marker"] if isinstance(e["marker"], tuple) else (e["marker"],)
        for sym in markers:
            areal = float(element_areal_ug_cm2.get(sym, 0.0) or 0.0)
            if areal <= 0.0:
                continue
            ef = None
            if al > 0.0 and sym in CRUSTAL_PPM:
                ef = (areal / al) / (CRUSTAL_PPM[sym] / CRUSTAL_PPM["Al"])
            pop = particle_count(areal, name, radius_nm)
            tr = trainable(sym)
            pr = programmable(sym)
            found.append({
                "endmember": name, "marker": sym, "areal_ug_cm2": areal,
                "EF": ef, "flagged": (ef is not None and ef >= ef_threshold),
                "particles_per_cm2": pop["count_per_cm2"],
                "coil_class": coil_class(sym),
                "trainable": tr["trainable"], "coupling": tr["coupling"],
                "programmable": pr["programmable"],
                "cycles_to_emergence": pr["cycles_to_emergence"],
                "usable": tr["trainable"] and pr["programmable"],
            })
    flagged = [f for f in found if f["flagged"]]
    usable = [f for f in found if f["usable"]]
    return {
        "criteria": "the candidates: the EENM endmembers (the SP-ICP-MS set) + "
                    "the smart dust + the multi-element; the usable: trainable "
                    "(the kappa-coupling) + programmable (the 816D carrier)",
        "sampling": {"radius_nm": radius_nm, "ef_threshold": ef_threshold,
                     "C_min": C.C_CRIT},
        "n_found": nanosensorfusion.provenance_count(found),
        "n_flagged": nanosensorfusion.provenance_count(flagged),
        "n_usable": nanosensorfusion.provenance_count(usable),
        "found": found, "flagged": flagged, "usable": usable,
        "falsifier": "a flagged candidate fails if a blank filter (no air draw) "
                     "reads the same signature; a usable candidate fails if the "
                     "coil's classical channel reads identically at a blank.",
    }


def _seal_report(res: dict, chain: str, out: str = None) -> dict:
    """Seal the detection through the XRF's own receipt hasher.

    The report carries the model block (the version / the calibration id /
    physics) INSIDE the signed body — the XRF's honesty rule: changing the
    model changes the signature. The phi-reading layer (Laws 2396/2397) is
    declared in the report; the spectroscopy is classical.
    """
    from sniffer import receipt as R
    # the chain's home is this project folder: a relative chain name resolves
    # HERE (never to whatever CWD the caller happened to be in)
    if chain and not os.path.isabs(chain):
        chain = os.path.join(NB_ROOT, "data", os.path.basename(chain))
    res = dict(res)
    res["model"] = {"version": "nanobot-plugin-1.0",
                    "calibration_id": "nanobot-detection-v1",
                    "physics": "classical"}
    res["provenance"] = "instrument"
    res["reading_layer"] = ("Laws 2396/2397 (the phi-ground floor); the "
                            "spectroscopy is classical (Law 1347)")
    receipt = R.seal(res, chain_file=chain)
    if out:
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(receipt, fh, indent=2)
    return receipt


def _areal_from_read(path: str) -> dict:
    d = json.load(open(path, encoding="utf-8"))
    els = (d.get("air") or {}).get("elements_ug_m3") or {}
    # the sampling: the session's defaults (the XRF's own constants)
    from sniffer import session as S
    vol = S.eng_air.sampled_volume_m3(S.DEFAULT_FLOW_LPM, S.DEFAULT_DURATION_MIN)
    area = S.DEFAULT_FILTER_AREA_CM2
    return {k: float(v) * vol / area for k, v in els.items() if v}


# ---------------------------------------------------------------------------
# THE CLI
# ---------------------------------------------------------------------------
def _print_detection(res: dict) -> None:
    print("=" * 78)
    print("THE NANOBOT PLUGIN — the airborne search (the XRF's engine, this plugin's mechanics)")
    print(f"the candidates: {len(NANOBOT_ENDEMMEMBERS)} endmembers; "
          f"the flagged (EF >= {res['sampling']['ef_threshold']}): {res['n_flagged']}; "
          f"the usable (trainable + programmable): {res['n_usable']}")
    print("=" * 78)
    for f in res["found"]:
        ef = f"{f['EF']:.1f}" if f["EF"] is not None else "  -"
        print(f"  {'*' if f['flagged'] else ' '} {f['endmember']:8s} [{f['marker']:2s}] "
              f"areal {f['areal_ug_cm2']:.3e} ug/cm2  EF {ef:>10s}  "
              f"{f['particles_per_cm2']:.3g}/cm2  {f['coil_class']}")
        print(f"      trainable={f['trainable']} (coupling {f['coupling']:.2f})  "
              f"programmable={f['programmable']}"
              + (f" (n*={f['cycles_to_emergence']:.0f} cycles)"
                 if f["cycles_to_emergence"] is not None else ""))
    print("=" * 78)
    print("the falsifier:", res["falsifier"])


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] == "log":
        print("THE NANOBOT ENDEMMEMBERS (the candidates from the searches):")
        for name, e in NANOBOT_ENDEMMEMBERS.items():
            sig = forward_signature(name, areal_g_cm2=1e-5)
            top = sig["peaks"][0] if sig["peaks"] else None
            if top:
                print(f"  {name:8s} {e['kind']:32s} marker {e['marker']!s:8s} "
                      f"the strongest line {top['energy_ev']:.0f} eV "
                      f"({top['counts']:.3g} counts)")
            else:
                print(f"  {name:8s} {e['kind']:32s} marker {e['marker']!s:8s} "
                      f"(the line below the print threshold at 10 ng/cm2)")
        return 0
    cmd = argv[0]

    def _flag(name, default=None):
        return argv[argv.index(name) + 1] if name in argv else default

    chain = _flag("--chain", "NANOBOT_CHAIN.jsonl")
    rec_out = _flag("--receipt")

    if cmd == "search":
        areal = _areal_from_read(argv[1])
        res = detect_air(areal)
        _print_detection(res)
        receipt = _seal_report(res, chain, rec_out)
        print(f"sealed: seq {receipt['seq']}  hash {receipt['hash'][:16]}...  "
              f"-> {chain}")
        return 0
    if cmd == "excite":
        name = argv[1]
        mass = 1.0
        if "--mass-ug" in argv:
            mass = float(argv[argv.index("--mass-ug") + 1])
        sig = forward_signature(name, areal_g_cm2=mass * 1e-6)
        print(f"THE FORWARD SIGNATURE — {name} at {mass} ug/cm2:")
        for p in sig["peaks"]:
            print(f"  {p['energy_ev']:8.1f} eV   {p['counts']:.3g} counts")
        # the spiked air's detection
        e = NANOBOT_ENDEMMEMBERS[name]
        markers = e["marker"] if isinstance(e["marker"], tuple) else (e["marker"],)
        frac = endmember_fractions(name)
        areal = {"Al": 0.5}
        for sym in markers:
            z = EL.element(sym).z
            areal[sym] = mass * frac.get(z, 0.0)
        res = detect_air(areal)
        _print_detection(res)
        receipt = _seal_report(res, chain, rec_out)
        print(f"sealed: seq {receipt['seq']}  hash {receipt['hash'][:16]}...  "
              f"-> {chain}")
        return 0
    if cmd == "field":
        from engine import metals as _mt
        print("THE FIELD CARRIERS (the register's phi-ground rows; the corpus's physics):")
        print(f"  the carrier dimension: {C.CARRIER_DIM}D (4096/5); the ground phi^-2 = "
              f"{C.PHI_INV * C.PHI_INV:.10f} ppm")
        print(f"  {'sym':>3}  {'coupling':>8}  {'trainable':>9}  {'n*':>5}  {'programmable':>11}")
        n_use = 0
        for m in _mt.registry():
            tr = trainable(m.symbol)
            pr = programmable(m.symbol)
            n_star = pr["cycles_to_emergence"]
            n_s = f"{n_star:.0f}" if n_star is not None else "-"
            if tr["trainable"] and pr["programmable"]:
                n_use += 1
            print(f"  {m.symbol:>3}  {tr['coupling']:>8.2f}  {str(tr['trainable']):>9}  "
                  f"{n_s:>5}  {str(pr['programmable']):>11}")
        print(f"  the usable field carriers (trainable + programmable): {n_use} of "
              f"{len(_mt.registry())}")
        return 0
    print(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
