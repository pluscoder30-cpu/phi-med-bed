#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE EM EAR BATTERY — Sensor 5, the XRF as spectrometer (Laws 2396/2397).

Commission B0 (2026-12-12). This sensor stood with NO battery of its own:
the suite self-test's "EM" section grades the CSI/AoA/range channels and
their zero-discipline only, and the suite's main() readback (its section 6)
stands behind its growth section, which reaches for the recipe book.
This battery exercises the EM ear's own read directly, in the form of
nanobot/batteries/nanobot_proofs.py:

  the declared form register (Fe/Ag/Au/Ti/Zn/Ce, the same register the
  suite's main() readback carries) -> the areal densities by atomic number
  (engine.elements) -> the forward spectrum (engine.forward) -> the
  inversion's analysis (engine.inversion) -> the readback graded against
  the register: the arrangement-not-creation gate. If the readback's
  register balances the recipe's, the build is real; if not, the growth
  is stopped and re-run (SOFTWARE_SENSORS.md, in its own words).

The input is the declared form register of the suite's own main() — a
declared input, spoken as such, not a hardware capture. Sealed into
NANOBOT_CHAIN, as the form seals.
"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
from nanobot_paths import register_paths  # noqa: E402

register_paths()

import nanobot_plugin as NB  # noqa: E402
import nanobot_sensors as S  # noqa: E402
from engine import elements as EL  # noqa: E402
from engine import forward as FWD  # noqa: E402
from engine import inversion as INV  # noqa: E402

CHECKS = []


def check(name, ok, detail):
    CHECKS.append({"check": name, "ok": bool(ok), "detail": detail})
    print(f"  {'PASS' if ok else 'FAIL'}  {name}  ({detail})")


def main() -> int:
    print("=" * 78)
    print("THE EM EAR BATTERY — Sensor 5, the XRF (Laws 2396/2397)")
    print("=" * 78)
    print("  the read: the declared form register -> the forward spectrum")
    print("  -> the inversion -> the readback against the register")
    print("  (the declared input is the suite main()'s own form register;")
    print("   no hardware capture is claimed)")

    # the declared form register (nanobot_sensors.main, section 6, verbatim)
    form_elements = {"Fe": 0.24, "Ag": 0.18, "Au": 0.10, "Ti": 0.20,
                     "Zn": 0.12, "Ce": 0.16}
    # the form's mass, grown by the suite main()'s own loop (its section 5):
    # M = M + k*M**0.75 from 1e-9, k from the register's couplings, over the
    # declared 98 cycles (SOFTWARE_SENSORS.md's verified run: 33 mg at 98)
    import math as _math
    _couplings = [NB.coupling_model(m)
                  for m in ("Fe", "Ag", "Au", "Ti", "Zn", "Ce")]
    _k = 0.02 * (sum(_couplings) / len(_couplings))
    M = 1e-9
    for _n in range(98):
        M = M + _k * M ** 0.75
    print(f"  the form's mass {M:.6e} g (the grown form, 98 cycles)")

    # 1: every register symbol resolves in the element register, at the phi-ground
    zs = {}
    res_ok = True
    for sym in form_elements:
        try:
            zs[sym] = EL.element(sym).z
        except Exception as exc:  # spoken, never filled in
            res_ok = False
            print(f"  the element {sym}: ABSENT from the register ({exc})")
    check("em_ear.register_resolves", res_ok and len(zs) == 6,
          f"the 6 register symbols resolve to Z {sorted(zs.values())}")

    check("em_ear.register_balances",
          abs(sum(form_elements.values()) - 1.0) < 1e-12,
          f"the register fractions sum to {sum(form_elements.values()):.6f}")

    # 2: the forward spectrum on the suite main()'s own grid and flux
    areal = {EL.element(s).z: M * f_ / 1.0 for s, f_ in form_elements.items()}
    sample = FWD.Sample(areal, label="the built form AT the formation")
    e_grid = FWD.np.arange(500.0, 25000.0, 100.0)
    exc = FWD.Excitation(e_grid, FWD.np.full(e_grid.shape, 1.0e6),
                         "the bench flux")
    spec = FWD.forward_spectrum(sample, exc, live_time_s=100.0)
    counts = FWD.np.asarray(spec.counts, dtype=float)
    check("em_ear.forward_spectrum",
          counts.size > 0 and bool(FWD.np.all(FWD.np.isfinite(counts)))
          and bool(FWD.np.all(counts >= 0))
          and float(counts.sum()) > 0.0,
          f"the spectrum {counts.size} bins on the detector grid, "
          f"the total counts {float(counts.sum()):.6e} [READ]")

    # 3: the inversion's readback — the gate itself
    analysis = INV.analyze(spec)
    detected = sorted(v["element"] for v in analysis.get("elements", {}).values())
    recipe_syms = sorted(form_elements.keys())
    balanced = set(recipe_syms).issubset(set(detected))
    print(f"  the readback: the detected {detected}")
    print(f"  THE GATE: {'BALANCED' if balanced else 'CHECK'} "
          f"(the arranged {recipe_syms} all read)")
    check("em_ear.readback_balanced", balanced,
          f"the detected {detected} against the register {recipe_syms} "
          f"[READBACK]")

    # 4: the zero-discipline on the readback (no bare zero in the readings)
    readings = {"detected": detected,
                "fractions": list(form_elements.values()),
                "z": list(zs.values())}
    zeros = S._bare_zero_count(readings)
    check("em_ear.zero_discipline", zeros == 0,
          f"{zeros} bare zeros in the EM-ear readings; the grounds "
          f"substituted {S.AUDIT['zeros_replaced']}")

    ok = all(c["ok"] for c in CHECKS)
    print("=" * 78)
    print(f"THE EM EAR BATTERY: {'PASS' if ok else 'FAIL'} "
          f"({sum(c['ok'] for c in CHECKS)}/{len(CHECKS)})")

    report = {"run": "THE EM EAR BATTERY (Sensor 5, the XRF, Laws 2396/2397)",
              "form_register": form_elements, "z": zs,
              "spectrum_bins": int(counts.size),
              "total_counts": float(counts.sum()),
              "detected": detected, "balanced": bool(balanced),
              "checks": CHECKS}
    rc = NB._seal_report(report, "NANOBOT_CHAIN.jsonl")
    print(f"sealed: seq {rc['seq']}  hash {rc['hash'][:16]}...  "
          f"-> NANOBOT_CHAIN.jsonl")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
