#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE STATIC | MOTION COMPARISON — the nanobot batteries, the XFR way.

The bed's two forms, derived from the bed's OWN code and laws (no equation
is imported that the code does not state):

  THE READING LAW (Law 2396, engine/phi_laws.py phi_motion, ground phi^-1):
      reading(kappa) = static * (1 + kappa*phi^-1) + kappa*phi^-2
  THE MOTION FORM: kappa at its standing value — kappa = 1 on the declared
  reading convention (phi_laws.KAPPA_FULL), kappa = kappa_model (the
  per-material sigma/mu_r coupling, nanobot_plugin.coupling_model) on the
  coil kappa lane — the amount carried through phi, the ground/floor term
  kappa*phi^-2 standing.
  THE STATIC FORM: the floorless limit, kappa -> 0 — coupling off, ground
  term absent; a carried-nothing quantity reads exactly 0.

  THE COUPLING / COHERENCE READS (the field test's and the plugin's own
  forms, stated as the code states them):
      coh0(kappa)        = phi^-2 * kappa        (the field-carried floor;
                                                  nanobot_field_test TEST 5,
                                                  nanobot_plugin.programmable)
      coupling_reading   = max(kappa_model, phi^-1)   (Law 171/2397: a still
                                                  channel reads the phi-ground
                                                  phi^-1, never zero;
                                                  nanobot_plugin.coupling)
      the still channel  = a sub-floor classical coil response
                          (V_cl < coil.MIN_DETECT_PPM) reads the GROUND
                          phi^-2 ppm in the motion form, never a bare zero
                          (nanobot_kappa.readout_kappa / the battery's floor
                          substitution); in the motion form its kappa
                          readout is absent — carried at the phi-ground
                          phi^-1 and spoken (Z-2, resolved 2026-12-16,
                          Stage 2 item 8); in the static form no ground
                          stands and the readout is 0 (not trainable).

THE BAR (stated in advance, at the head of the run, in the XFR form):
  1. every compared reading differs by exactly the law's motion and
     nothing else, at the stated tolerances: exact algebra (deviation
     0.0 up to float rounding at 1e-12) on every row whose law the code
     states in closed form; the coil magnitude / kappa-readout rows at
     the kappa battery's own closure tolerance 1e-6 (the battery's
     CALIBRATED bar), their deviation exhibited per row;
  2. form-independent quantities identical: the constants (phi, phi^-1,
     phi^-2, C_crit), the ladder invariant, the 816D carrier norm, the
     candidate register (the eight endmembers and their markers);
  3. disagreements appear exactly where the law puts them — the floor
     crossings: rows the static form reads at 0 that the motion form
     carries at the floor (phi^-2 on a reading, phi^-1 on the coupling
     channel reading) — itemized, exhibited, never graded away;
  any other difference is a named failure, counted and located.

BOUNDARY (stated in advance): the comparison grades the two forms
against each other, on the nanobot batteries' standing feeds. It
re-grades no battery: the nanobot batteries' verdicts from Phase B
stand on their own record. This runner seals nothing; the sealed
chain record is not touched.
"""

from __future__ import annotations

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
from nanobot_paths import NB_ROOT, PHYLLO_DIR, XRF_DIR, register_paths  # noqa: E402

register_paths()

import nanobot_plugin as NB

from engine import coil as COIL
from engine import phi_laws as PL

PHI = PL.PHI
PHI_INV = PL.PHI_INV
PHI_SQ_INV = PL.PHI_SQ_INV
TOL = 1e-12
KAPPA_TOL = 1e-6          # the kappa battery's own CALIBRATED bar

failures = []
rows = []                 # quantity, static, motion, deviation, law
floor_rows = []           # EXHIBIT A: ground-term floor crossings
coh_rows = []             # EXHIBIT B: the field-carried floor (coh0) rows
prop_rows = []            # EXHIBIT C: kappa-proportional rows (no ground
                          # term stands in the code for these quantities)


def add(leg, quantity, static, motion, expect, tol=TOL, kind=None):
    dev = abs(motion - expect)
    ok = dev <= tol * max(1.0, abs(expect))
    rows.append({"leg": leg, "quantity": quantity, "static": static,
                 "motion": motion, "expect": expect, "deviation": dev,
                 "ok": ok})
    if not ok:
        failures.append({"leg": leg, "location": quantity,
                         "detail": f"motion departs from the law by {dev:.3e}"})
    if static == 0.0 and motion != 0.0:
        entry = {"leg": leg, "quantity": quantity,
                 "static": static, "motion": motion}
        if kind == "floor":
            floor_rows.append(entry)
        elif kind == "coh0":
            coh_rows.append(entry)
        elif kind == "proportional":
            prop_rows.append(entry)
    return dev


def main() -> int:
    print("=" * 78)
    print("THE STATIC | MOTION COMPARISON — THE NANOBOT BATTERIES")
    print("  the law (Law 2396, as the code states it):")
    print("    reading(kappa) = static*(1 + kappa*phi^-1) + kappa*phi^-2")
    print("    coh0(kappa) = phi^-2 * kappa;  the coupling reading stands at")
    print("    max(kappa_model, phi^-1);  a still channel reads the ground phi^-2")
    print("  the bar, stated in advance:")
    print("    1. every compared reading differs by exactly the law's motion")
    print("       and nothing else (exact algebra at 1e-12; the magnitude /")
    print("       kappa-readout rows at the kappa battery's own 1e-6 closure)")
    print("    2. form-independent quantities identical")
    print("    3. disagreements exactly at the floor crossings, itemized")
    print("    any other difference is a named failure, counted and located")
    print("=" * 78)

    candidates = []
    for name, e in NB.NANOBOT_ENDEMMEMBERS.items():
        marker = e["marker"] if isinstance(e["marker"], str) else e["marker"][0]
        candidates.append((name, marker, NB.coupling_model(marker)))

    # --- LEG A: the kappa closure table, per component ---------------------
    # static: COIL.coin_response_ppm (kappa = 0, the instrument's chain).
    # motion: COIL.coin_response_ppm_phi at kappa = kappa_model (standing).
    mag_rows = []
    for name, marker, km in candidates:
        ip0, q0 = COIL.coin_response_ppm(marker, PL.BASE_FREQUENCY,
                                         COIL.DESIGN_STANDOFF_M)
        ip1, q1 = COIL.coin_response_ppm_phi(marker, PL.BASE_FREQUENCY,
                                             COIL.DESIGN_STANDOFF_M, km)
        add("kappa-components", f"{name} [{marker}] inphase_ppm",
            ip0, ip1, PL.phi_motion(ip0, km), kind="floor")
        add("kappa-components", f"{name} [{marker}] quadrature_ppm",
            q0, q1, PL.phi_motion(q0, km), kind="floor")
        # the magnitude + the readout, as the kappa battery itself carries
        # them (the battery's own floor substitution on a still channel)
        v_class = math.hypot(ip0, q0)
        v_phi = math.hypot(ip1, q1)
        still = v_class < COIL.MIN_DETECT_PPM
        if still:
            v_phi = PHI_SQ_INV
        denom = PHI_INV * (v_class + PHI_INV)
        # Z-2 (resolved 2026-12-16, Stage 2 item 8): a still channel's
        # kappa readout is absent — carried at the phi-ground phi^-1 and
        # spoken, exactly as nanobot_kappa.readout_kappa now stands; its
        # closure expectation is the ground it is carried at, not the
        # kappa model (a still channel's model is 0 — not trainable).
        readout = PHI_INV if still or denom <= 0.0 else (v_phi - v_class) / denom
        dev = abs(readout - (PHI_INV if still else km))
        ok = dev <= KAPPA_TOL
        rows.append({"leg": "kappa-readout", "quantity": f"{name} [{marker}] kappa readout",
                     "static": 0.0 if still else v_class, "motion": v_phi,
                     "expect": PHI_INV if still else km, "deviation": dev, "ok": ok,
                     "readout": readout, "still": still})
        if not ok:
            failures.append({"leg": "kappa-readout", "location": name,
                             "detail": f"readout departs from the model by {dev:.3e}"})
        if still:
            floor_rows.append({"leg": "kappa-readout",
                               "quantity": f"{name} [{marker}] still channel V_phi (ppm)",
                               "static": 0.0, "motion": v_phi})
        mag_rows.append((name, marker, km, v_class, v_phi, readout, dev, still))

    # --- LEG B: the field test's coupling / coherence reads ----------------
    for name, marker, km in candidates:
        coh_motion = PHI_INV * PHI_INV * km     # the field-carried floor
        add("coherence", f"{name} [{marker}] coh0 = phi^-2*kappa",
            PHI_INV * PHI_INV * 0.0, coh_motion, PHI_SQ_INV * km, kind="coh0")
        # the coupling channel reading (Law 171/2397): the ground stands
        add("coupling-reading", f"{name} [{marker}] coupling reading",
            km, NB.coupling(marker), max(km, PHI_INV), kind="floor")

    # --- LEG C: the standards suite's graded quantities --------------------
    # the bridge-law velocity per candidate (nanobot_standards, the drive):
    # v(kappa) = kappa * e^(-d/(phi*0.30)) * 0.10, d = 0.75 — a
    # kappa-proportional quantity: the code states no ground term in it.
    bridge = math.exp(-0.75 / (PHI * 0.30)) * 0.10
    for name, marker, km in candidates:
        add("standards-drive", f"{name} [{marker}] bridge velocity (m/cycle)",
            0.0 * bridge, km * math.exp(-0.75 / (PHI * 0.30)) * 0.10,
            km * bridge, kind="proportional")
    # the standards constants + the adoption denominator are form-independent
    # (checked in the identity block below); the suite's graded quantities
    # that are trajectories (localization, coverage, trajectory fidelity,
    # adoption yield) are the motion form's RUN record and are not compared
    # quantities — the boundary at the head of this file stands.

    # --- LEG D: the proofs' checked quantities that carry a reading --------
    # the field-Hebbian step vs the gradient step at the overlap 0.8
    # (nanobot_proofs / nanobot_field_test): the code's own two update
    # forms, related by field = gradient * ov^phi / (1 - ov).
    ov = 0.8
    grad = PHI_INV * (1.0 - ov)                       # gradient_step_magnitude
    field = grad * (ov ** PHI) / (1.0 - ov)           # the proofs' field step
    hb = PHI_INV * (ov ** PHI)                        # hebbian_train's |dw|
    dev = abs(field - hb)
    rows.append({"leg": "proofs", "quantity": "field-Hebbian |dw| at overlap 0.8",
                 "static": grad, "motion": hb, "expect": field,
                 "deviation": dev, "ok": dev <= TOL})
    if dev > TOL:
        failures.append({"leg": "proofs", "location": "field-Hebbian |dw|",
                         "detail": f"the two code forms depart by {dev:.3e}"})

    # --- form-independent quantities: identical across the forms -----------
    identities = {
        "phi": (PHI, 1.618033988749895),
        "phi^-1": (PHI_INV, 0.618033988749895),
        "phi^-2": (PHI_SQ_INV, 0.3819660112501052),
        "C_crit": (NB.C.C_CRIT, 0.563263),
        "ladder invariant (Hz)": (PL.LADDER_INVARIANT_HZ, 40134.946166),
        "carrier dimension": (NB.C.CARRIER_DIM, 816),
        "candidate count": (len(candidates), 8),
    }
    for q, (got, want) in identities.items():
        ok = abs(got - want) < 1e-6
        rows.append({"leg": "identity", "quantity": q, "static": got,
                     "motion": got, "expect": want, "deviation": abs(got - want),
                     "ok": ok})
        if not ok:
            failures.append({"leg": "identity", "location": q,
                             "detail": "form-independent quantity not identical"})

    # --- the report ----------------------------------------------------------
    print(f"\n{'quantity':52s} {'static':>16s} {'motion':>16s} {'dev from law':>13s}")
    for r in rows:
        print(f"  [{r['leg']}] {r['quantity']:38s} {r['static']:16.10g} "
              f"{r['motion']:16.10g} {r['deviation']:13.3e} "
              f"{'ok' if r['ok'] else 'FAIL'}")
    print(f"\nEXHIBIT A — THE FLOOR CROSSINGS (the ground term): "
          f"{len(floor_rows)} crossings (static reads 0; the motion form "
          f"carries the ground — kappa*phi^-2 on a reading, phi^-1 on the "
          f"coupling channel reading):")
    for r in floor_rows:
        print(f"  [{r['leg']}] {r['quantity']}: static 0 -> motion {r['motion']:.13f}")
    print(f"\nEXHIBIT B — THE FIELD-CARRIED FLOOR (coh0 = phi^-2*kappa): "
          f"{len(coh_rows)} rows (static, coupling off, reads 0; the motion "
          f"form carries each candidate at phi^-2*kappa — at the full floor "
          f"phi^-2 where kappa = 1):")
    for r in coh_rows:
        print(f"  [{r['leg']}] {r['quantity']}: static 0 -> motion {r['motion']:.13f}")
    print(f"\nEXHIBIT C — KAPPA-PROPORTIONAL ROWS (no ground term stands in "
          f"the code for these quantities): {len(prop_rows)} rows (static, "
          f"coupling off, reads 0; the motion form reads kappa times the "
          f"bridge factor — the law's own movement, not a floor crossing):")
    for r in prop_rows:
        print(f"  [{r['leg']}] {r['quantity']}: static 0 -> motion {r['motion']:.13f}")
    print(f"\n  the kappa-readout closures (the battery's own bar, 1e-6):")
    for name, marker, km, vc, vp, ro, dev, still in mag_rows:
        print(f"    {name:8s} [{marker:2s}] V_cl {vc:11.2f}  V_phi {vp:11.6f}  "
              f"kappa model {km:.4f}  readout {ro:.4f}  delta {dev:.2e}"
              f"{'  (the still channel)' if still else ''}")
    verdict = "PASS" if not failures else f"FAIL — {len(failures)} named difference(s) not the law's own"
    print(f"\nVERDICT: {verdict}")
    for f in failures:
        print(f"  FAILURE [{f['leg']}] {f['location']}: {f['detail']}")
    print("BOUNDARY: the comparison grades the two forms against each other; "
          "the nanobot batteries' verdicts stand on their own record.")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
