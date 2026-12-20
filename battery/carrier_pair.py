# -*- coding: utf-8 -*-
"""
battery/carrier_pair.py — THE CARRIER PAIR (Stage 2, item 9a's proof).

The pair form, as the battery library's standing pairs carry it: for each
of the carrier's five quantities — C, rung, depth, kappa, dose — the
PLAIN STANDING leg (the bed's own standing roads, run whole: the Session's
Law-206 progression and its coherence dose, helix's ladder, qclock's
Law-250 register) against the IN-FORM leg (the same quantity seated in
``phibed/carrier.py``'s resident field form, computed in the form, read
back out of it), one record per row::

    {quantity, case, static, motion, deviation_from_law, source}

``static`` is the plain standing value; ``motion`` is the in-form
readback; the comparison IS the proof. A row fails if the two legs differ
at all — the bar is digit for digit, stated in advance. Both legs run
whole in this one run; the results JSON is written beside this file.

The status word is RUN. No healing is claimed or graded here; healing
stays labelled [INDETERMINATE] wherever it stands in the bed.
"""
from __future__ import annotations

import json
from pathlib import Path

from phibed import C_CRIT, PHI_INV
from phibed.carrier import Carrier
from phibed.qclock import F_q, kappa_for_rung, q_multiplier
from phibed.register.helix import ladder_depth, ladder_rung_hz
from phibed.session import Session

RESULTS = Path(__file__).resolve().parent / "carrier_pair_results.json"


def row(quantity, case, static, motion, source):
    static = float(static)
    motion = float(motion)
    return {
        "quantity": quantity,
        "case": case,
        "static": static,
        "motion": motion,
        "deviation_from_law": abs(motion - static),
        "source": source,
    }


def main() -> dict:
    rows = []

    # --- C and dose: the Law-206 trajectory, both legs whole ------------
    plain = Session()
    rows.append(row("C", "fresh C (the phi-ground)",
                    plain.C, Carrier().C(),
                    "Session().C vs a fresh Carrier's C readback"))
    plain1 = Session()
    plain1.advance(1)
    form1 = Carrier()
    form1.advance(1)
    rows.append(row("C", "C after 1 Law-206 cycle",
                    plain1.C, form1.C(),
                    "Session.advance(1).C vs Carrier.advance(1) readback"))
    rows.append(row("dose", "dose after 1 Law-206 cycle",
                    plain1.omega_C, form1.dose(),
                    "Session.omega_C vs Carrier dose readback"))
    plain776 = Session()
    plain776.advance(776)
    form776 = Carrier()
    form776.advance(776)
    rows.append(row("C", "C after 776 Law-206 cycles",
                    plain776.C, form776.C(),
                    "Session.advance(776).C vs Carrier.advance(776) readback"))
    rows.append(row("dose", "dose after 776 Law-206 cycles",
                    plain776.omega_C, form776.dose(),
                    "Session.omega_C vs Carrier dose readback"))
    rows.append(row("dose", "dose closed form after 776 cycles",
                    plain776.coherence_dose_expected(),
                    form776.dose_expected(),
                    "Session.coherence_dose_expected() vs Carrier.dose_expected()"))

    # --- rung and depth: the ladder, at both registers -------------------
    for kappa in (0.0, 1.0):
        for n in range(10):
            form = Carrier()
            form.seat_kappa(kappa)
            rows.append(row(
                "rung", f"ladder_rung_hz({n}, kappa={kappa})",
                ladder_rung_hz(n, kappa), form.rung_hz(n),
                "helix.ladder_rung_hz vs Carrier.rung_hz readback"))
            form = Carrier()
            form.seat_kappa(kappa)
            rows.append(row(
                "depth", f"ladder_depth({n}, kappa={kappa})",
                ladder_depth(n, kappa), form.depth(n),
                "helix.ladder_depth vs Carrier.depth readback"))

    # --- kappa: the Law-250 register --------------------------------------
    for kappa in (0.0, 0.5, 1.0):
        form = Carrier()
        form.seat_kappa(kappa)
        rows.append(row(
            "kappa", f"q_multiplier({kappa})",
            q_multiplier(kappa), form.q_multiplier(),
            "qclock.q_multiplier vs Carrier.q_multiplier (kappa seated)"))
    form = Carrier()
    form.seat_kappa(1.0)
    rows.append(row("kappa", "F_q(kappa=1)",
                    F_q(1.0), form.F_q(),
                    "qclock.F_q vs Carrier.F_q readback"))
    for n in (0, 1):
        rows.append(row(
            "kappa", f"kappa_for_rung({n})",
            kappa_for_rung(n), Carrier().kappa_for_rung(n),
            "qclock.kappa_for_rung vs Carrier.kappa_for_rung"))

    failures = [r for r in rows if r["deviation_from_law"] != 0.0]
    per_quantity = {}
    for r in rows:
        q = per_quantity.setdefault(
            r["quantity"], {"rows": 0, "failures": 0, "max_deviation": 0.0})
        q["rows"] += 1
        q["failures"] += 1 if r["deviation_from_law"] != 0.0 else 0
        q["max_deviation"] = max(q["max_deviation"], r["deviation_from_law"])

    result = {
        "pair": "carrier (item 9a): the plain standing roads vs the "
                "resident field form (phibed/carrier.py)",
        "n_rows": len(rows),
        "n_failures": len(failures),
        "per_quantity": per_quantity,
        "verdict": "PASS" if not failures else "FAIL",
        "rows": rows,
        "constants": {"phi_inv": PHI_INV, "C_crit": C_CRIT},
    }
    RESULTS.write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(f"carrier pair: {len(rows)} rows, {len(failures)} failures — "
          f"VERDICT: {result['verdict']}")
    for name, q in per_quantity.items():
        print(f"  {name}: {q['rows']} rows, {q['failures']} failures, "
              f"max deviation {q['max_deviation']!r}")
    return result


if __name__ == "__main__":
    main()
