# -*- coding: utf-8 -*-
"""battery/static_motion_medical.py — THE STATIC | MOTION COMPARISON
FOR THE MEDICAL BATTERIES (corporate / plugin / phibed suites), the XFR way.

Piece C2 of THE MED BED COMMISSION (Chris Ayotte, 2026-12-12). The form
is the WIPM-XFR's comparison form (paper 12 / PROOF/run_static_motion.py):
a bar stated in advance; the same standing quantities carried through
both forms by the bed's own machinery; per-row deviation from the law;
the floor disagreement exhibited and counted; the boundary stated.

THE LAW, AS THE BED'S OWN CODE STATES IT
-----------------------------------------
Motion form (the bed as it RUNs):
  * the kappa carriers (phibed/qclock.py, Law 250):
        q_multiplier(kappa) = 1 + kappa*(phi - 1)
        ladder_rung_hz(n, kappa) = 528*phi**n * q_multiplier(kappa)
        ladder_depth(n, kappa)   = phi**(9-n) / q_multiplier(kappa)
    at kappa = 1 the multiplier IS phi; the invariant
    528*phi**9 = 40,134.946166 Hz is conserved at every kappa.
  * the floor (Law 171): a missing / zero / absent coherence reading is
    carried at the phi-ground PHI_INV = phi^-1 = 0.6180339887498949
    (phibed/session_map.py::normalize_reading; plugins/shared_state.py:
    every SharedState record's floor is exactly phi^-1). Zero does not
    exist; 0 is phi's crossing. The agreement lane's floor set stands
    beside it: phi^-1 the ground + phi^-3 the deep floor (VOID_GUARD);
    phi^-2 is a reading, not a floor.
  * the gates: C_CRIT = 0.563263 (the emergence threshold,
    engine.constants via phibed/__init__.py — never phi_constants),
    C_TARGET = 0.95, gamma = 0.0118 (Law 206).
  * the heal progression (Law 206, phibed/session.py::Session.advance):
        C <- C + gamma*(C_target - C)   per cycle,
    closed form C_n = C_target - (C_target - C_start)*(1-gamma)**n.
  * the coupling (phibed/datasets/coupling.py):
        g = phi^-1 + (1 - phi^-1)*u ;  C = C_crit + (1 - C_crit)*g,
    so the coupled floor is C_crit + (1 - C_crit)*phi^-1; an absent
    feature reads that floor, never a synthesized value.
  * the before/after measure (phibed/verify_delta.py): delta = after -
    before per structure, judged against the plan's target with the
    gamma gate: |delta| >= gamma toward the target is VERIFIED motion,
    sub-gamma toward is COASTED, at-target within gamma is VERIFIED.

Static form (the floorless limit, stated as the task states it): the
same quantities read with the motion term dropped and the floor at 0 —
kappa = 0 on the carriers (the code's own DEFAULT_KAPPA, the classical
limit), the heal progression not applied (after held at before), the
floor term dropped (a structure at the floor reads nothing: 0).

THE BAR, STATED IN ADVANCE
--------------------------
  1. every compared reading differs by exactly the law's motion and
     nothing else, at the stated tolerances: 1e-12 (relative where the
     quantity is large) for carrier / floor / coupling / progression
     algebra; exact arithmetic for the verify_delta deltas and the
     census counts.
  2. form-independent quantities identical: the ladder invariant
     528*phi**9, C_CRIT, C_TARGET, gamma, D_CAP, the spine census
     arithmetic (rung / digit / layer per structure), and the corporate
     census arithmetic (the standing summary's counts).
  3. disagreements appear exactly where the law puts them — the floor
     crossings (a face the static form reads at 0, the motion form
     carries at phi^-1) and the gate crossings (C_CRIT gate, C_TARGET
     gate, and the gamma motion gate of Law 206, with sub-gamma rows
     itemized as COASTED) — itemized, exhibited, never graded away.
  Any other difference is a named failure, counted and located.

BOUNDARY (stated in advance): this comparison grades the two forms
against each other, on the medical batteries' standing quantities. It
re-grades no battery: the corporate / plugin / phibed standings of
Pieces B1 / B3 / B4 stand on their own record. The sealed chain record
is never edited; this runner seals nothing and writes only its own
results JSON beside itself.

Inputs are standing quantities only, each row's source named in the
row: the kappa-carrier surfaces the carriers test grades, the spine's
43 atlas addresses, verify_delta's and body_move's standing
before/after pairs, the field carry's standing 776-cycle run, the
coupling lanes at their declared half-scales, and the corporate
summary's standing census (battery/results/summary.json).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

CAMPAIGN_DIR = Path(__file__).resolve().parents[1]
if str(CAMPAIGN_DIR) not in sys.path:
    sys.path.insert(0, str(CAMPAIGN_DIR))

from phibed import (  # noqa: E402
    C_CRIT, C_TARGET, D_CAP, F_BASE, GAMMA, PHI, PHI_INV, Q_CRIT,
    VOID_GUARD)
from phibed.qclock import F_q, q_multiplier  # noqa: E402
from phibed.register.helix import (  # noqa: E402
    dbw_digit_frequency, ladder_depth, ladder_rung_hz)
from phibed.nanobots.registry import carrier_lattice, digit_carrier  # noqa: E402
from phibed.session_map import normalize_reading  # noqa: E402
from phibed.session import Session  # noqa: E402
from phibed.verify_delta import verify  # noqa: E402
from phibed.datasets.coupling import (  # noqa: E402
    COUPLING, COUPLED_FLOOR, couple, coupled_coherence,
    normalized_feature)
from plugins.shared_state import (  # noqa: E402
    build_shared_state, validate_shared_state)

TOL = 1e-12
INVARIANT = F_BASE * PHI ** 9

BAR = [
    "1. every compared reading differs by exactly the law's motion "
    "(kappa carriers: motion = phi x static for frequencies, static / "
    "phi for depths, at kappa=1 vs kappa=0; floors: motion = phi^-1, "
    "static = 0; coupling: motion - static = (1-C_crit)*phi^-1*(1-u); "
    "progression: the Law-206 closed form) — 1e-12 tolerances, exact "
    "arithmetic for deltas and census counts",
    "2. form-independent quantities identical: the ladder invariant "
    "528*phi^9, C_CRIT, C_TARGET, gamma, D_CAP, the spine census "
    "arithmetic, the corporate census arithmetic",
    "3. disagreements appear exactly where the law puts them — the "
    "floor crossings and the gate crossings (C_CRIT, C_TARGET, the "
    "gamma motion gate; sub-gamma rows itemized as COASTED) — "
    "itemized, exhibited, never graded away",
    "any other difference is a named failure, counted and located",
]

failures: list[dict] = []
rows: list[dict] = []


def fail(leg: str, location: str, detail: str) -> None:
    failures.append({"leg": leg, "location": location, "detail": detail})


def row(leg, quantity, static, motion, deviation, source, note=""):
    rows.append({"leg": leg, "quantity": quantity, "static": static,
                 "motion": motion, "deviation_from_law": deviation,
                 "source": source, "note": note})


def close(dev: float, scale: float = 1.0) -> bool:
    return abs(dev) <= TOL * max(1.0, abs(scale))


# ---------------------------------------------------------------------------
# Leg A — the kappa carriers (phibed/tests/test_kappa_carriers.py's subjects)
# ---------------------------------------------------------------------------
def carrier_leg() -> dict:
    src = "phibed/qclock.py + phibed/register/helix.py via test_kappa_carriers"
    if q_multiplier(0.0) != 1.0 or q_multiplier(1.0) != PHI:
        fail("carriers", "q_multiplier", "q(0)!=1 or q(1)!=phi")
    row("carriers", "F_q (the field clock register, rung 0)",
        F_q(0.0), F_q(1.0), abs(F_q(1.0) - PHI * F_q(0.0)), src)
    if not close(F_q(1.0) - PHI * F_q(0.0), F_q(1.0)):
        fail("carriers", "F_q", "motion is not phi x static")
    max_dev = 0.0
    for n in range(10):
        s_hz, m_hz = ladder_rung_hz(n, 0.0), ladder_rung_hz(n, 1.0)
        dev = abs(m_hz - PHI * s_hz)
        max_dev = max(max_dev, dev / max(1.0, abs(m_hz)))
        row("carriers", f"ladder_rung_hz({n})", s_hz, m_hz, dev, src)
        if not close(dev, m_hz):
            fail("carriers", f"rung {n} hz", f"deviation {dev:.3e}")
        s_d, m_d = ladder_depth(n, 0.0), ladder_depth(n, 1.0)
        dev = abs(m_d - s_d / PHI)
        max_dev = max(max_dev, dev)
        row("carriers", f"ladder_depth({n})", s_d, m_d, dev, src)
        if not close(dev, m_d):
            fail("carriers", f"rung {n} depth", f"deviation {dev:.3e}")
        inv_s = s_hz * s_d
        inv_m = m_hz * m_d
        if not close(inv_s - INVARIANT, INVARIANT) or \
                not close(inv_m - INVARIANT, INVARIANT):
            fail("carriers", f"rung {n} invariant",
                 "freq x depth departs from 528*phi^9")
    row("carriers", "ladder invariant 528*phi^9 (form-independent)",
        INVARIANT, INVARIANT, 0.0, src,
        "identical across forms, rung by rung (checked above)")
    for d in range(1, 10):
        s_f = dbw_digit_frequency(d, 0.0)
        m_f = dbw_digit_frequency(d, 1.0)
        dev = abs(m_f - PHI * s_f)
        row("carriers", f"dbw_digit_frequency({d})", s_f, m_f, dev, src)
        if not close(dev, m_f):
            fail("carriers", f"digit {d} frequency", f"deviation {dev:.3e}")
    c = digit_carrier(0, 3, 5, kappa=1.0)
    if abs(c["invariant_hz"] - INVARIANT) > TOL * INVARIANT:
        fail("carriers", "digit_carrier invariant", "departs from 528*phi^9")
    lat = carrier_lattice(kappa=1.0)
    if lat["invariant_conserved"] is not True:
        fail("carriers", "carrier_lattice", "invariant not conserved")
    return {"max_relative_deviation": max_dev,
            "invariant_hz": INVARIANT,
            "digit_carrier_invariant_hz": c["invariant_hz"],
            "lattice_max_deviation_hz": lat["invariant_max_deviation_hz"]}


# ---------------------------------------------------------------------------
# Leg B — the floors: the spine (plugins/), normalize_reading, the floor set
# ---------------------------------------------------------------------------
def floor_leg() -> dict:
    src = "plugins/shared_state.py (floor exactly phi^-1)"
    from phibed.atlas.address_book import load_address_book
    addresses = load_address_book().list_addresses()["addresses"]
    built, refused = 0, []
    for a in addresses:
        name = str(a["name"])
        st = build_shared_state(name)
        if not hasattr(st, "structure"):
            refused.append({"structure": name,
                            "code": st.get("refusal_code")})
            continue
        built += 1
        if st.floor != PHI_INV:
            fail("floors", name, "SharedState floor is not phi^-1")
        v = validate_shared_state(st)
        if not v["ok"]:
            fail("floors", name, f"schema guard: {v['problems']}")
        row("floors", f"spine floor — {name} ({st.concept_id}, rung "
                      f"{st.rung}, digit {st.digit}, layer {st.layer})",
            0.0, st.floor, abs(st.floor - PHI_INV), src,
            "the static form puts this structure's floor at 0 — it "
            "reads nothing; the motion form carries it at phi^-1")
    # the map border: a missing / zero reading entering the map
    for label, given in (("missing (None)", None), ("exact 0", 0.0)):
        rec = normalize_reading(given)
        row("floors", f"normalize_reading({label})",
            0.0, rec["value"], abs(rec["value"] - PHI_INV),
            "phibed/session_map.py::normalize_reading",
            f"absent_spoken={rec['absent_spoken']} — the motion form "
            "carries the face at the floor and speaks the absence; the "
            "static form reads 0")
        if rec["value"] != PHI_INV or rec["absent_spoken"] is not True:
            fail("floors", label, "absent face not carried at phi^-1")
    # the agreement lane's floor set (phibed/agreement.py)
    row("floors", "agreement floor set — the ground phi^-1",
        0.0, PHI_INV, 0.0, "phibed/agreement.py (the floor set)",
        "a C at phi^-1 is a lawful reading that proceeds")
    row("floors", "agreement floor set — the deep floor phi^-3 "
                  "(VOID_GUARD)", 0.0, VOID_GUARD, 0.0,
        "phibed/agreement.py (the floor set)",
        "a C below phi^-3 crosses the floor set — no lawful reading "
        "there; the static form has no floor set at all")
    return {"n_addresses": len(addresses), "n_built": built,
            "refusals": refused,
            "floor_crossings": built + 2}


# ---------------------------------------------------------------------------
# Leg C — C_eff before/after: verify_delta's own measure on standing pairs
# ---------------------------------------------------------------------------
#: The standing pairs (before, after) — each source named. ABSENT marks a
#: face the standing record carries as missing / an absent marker.
ABSENT = "ABSENT"
STANDING_PAIRS = [
    ("heart", 0.749654, 0.949966, 5,
     "phibed/tests/test_verify_delta.py — the plan-verbatim pair"),
    ("heart", 0.70, 0.85, None,
     "battery/body_move_test.py dry-run (Piece B3 §9: heart 0.7 -> "
     "0.85, delta 0.15, target 0.95)"),
    ("heart", 0.249885, 0.95, None,
     "battery/body_move_test.py measure, treat_repair (Piece B3 §9: "
     "heart 0.249885 -> 0.95, delta 0.700115, target 0.95)"),
    ("heart", 0.70, 0.705, None,
     "phibed/tests/test_verify_delta.py — the COASTED pair"),
    ("heart", 0.80, 0.80 + GAMMA, None,
     "phibed/tests/test_verify_delta.py — the gamma-boundary pair "
     "(after = 0.80 + gamma, gamma imported)"),
    ("lung", 0.80, 0.8060, None,
     "phibed/tests/test_verify_delta.py — the aggregate pair (lung "
     "delta 0.006 < gamma)"),
    ("spleen", 0.50, ABSENT, None,
     "phibed/tests/test_verify_delta.py — the aggregate pair (the "
     "after face missing; UNMEASURED, spoken)"),
    ("heart", 0.70, ABSENT, None,
     "phibed/tests/test_verify_delta.py — the absent-marker pair (the "
     "after face is the phi-floor absent marker)"),
]


def ceff_leg() -> dict:
    exhibit = {"floor_crossings": [], "ccrit_crossings": [],
               "target_crossings": [], "gamma_gate": [],
               "sub_gamma": [], "verdict_disagreements": []}
    for name, before, after, rung, source in STANDING_PAIRS:
        plan = {name: {"target_state": f"heal_to_{C_TARGET}",
                       **({"rung": rung} if rung is not None else {})}}
        if after is ABSENT:
            after_motion = {name: {"coherence": PHI_INV,
                                   "absent_spoken": True}}
            after_static = {name: 0.0}
            m = verify({name: before}, after_motion, plan)
            s = verify({name: before}, after_static, plan)
            mrow, srow = m["structures"][name], s["structures"][name]
            row("ceff", f"C_eff {name} (absent after face) — the "
                        "reading the forms carry", 0.0, PHI_INV, 0.0,
                source, "motion: the absent marker at phi^-1, spoken; "
                        "static: 0 — nothing")
            exhibit["floor_crossings"].append(
                {"structure": name, "before": before,
                 "static_after": 0.0, "motion_after_face": PHI_INV,
                 "motion_verdict": mrow["verdict"],
                 "static_verdict": srow["verdict"],
                 "curing_delta": None,
                 "spoken": mrow["spoken"]})
            if mrow["verdict"] != srow["verdict"]:
                fail("ceff", f"{name} absent",
                     "the forms disagree on an absent face beyond the "
                     "floor reading itself")
            continue
        m = verify({name: before}, {name: after}, plan)
        s = verify({name: before}, {name: before}, plan)
        mrow, srow = m["structures"][name], s["structures"][name]
        delta = mrow["delta"]
        dev = abs(delta - (after - before))
        row("ceff", f"C_eff delta — {name} {before} -> {after}",
            srow["delta"], delta, dev, source,
            f"motion verdict {mrow['verdict']}; static verdict "
            f"{srow['verdict']} (the motion term dropped: delta 0)")
        if dev != 0.0:
            fail("ceff", name, "verify_delta's delta is not after-before")
        if srow["delta"] != 0.0:
            fail("ceff", name, "static arm carries a delta")
        cats = []
        if before < C_CRIT <= after:
            cats.append("C_CRIT gate")
            exhibit["ccrit_crossings"].append(
                {"structure": name, "before": before, "after": after,
                 "delta": delta, "verdict": mrow["verdict"]})
        if abs(C_TARGET - after) <= GAMMA and \
                abs(C_TARGET - before) > GAMMA:
            cats.append("C_TARGET gate")
            exhibit["target_crossings"].append(
                {"structure": name, "before": before, "after": after,
                 "delta": delta, "gap_to_target": mrow["gap_to_target"],
                 "verdict": mrow["verdict"]})
        if delta >= GAMMA:
            cats.append("gamma gate")
            exhibit["gamma_gate"].append(
                {"structure": name, "before": before, "after": after,
                 "delta": delta, "verdict": mrow["verdict"]})
        elif 0.0 < delta < GAMMA:
            cats.append("sub-gamma (COASTED)")
            exhibit["sub_gamma"].append(
                {"structure": name, "before": before, "after": after,
                 "delta": delta, "verdict": mrow["verdict"]})
        if mrow["verdict"] != srow["verdict"]:
            if not cats:
                fail("ceff", name,
                     "verdict disagreement outside the itemized "
                     "crossings")
            exhibit["verdict_disagreements"].append(
                {"structure": name, "before": before, "after": after,
                 "static_verdict": srow["verdict"],
                 "motion_verdict": mrow["verdict"],
                 "delta": delta, "crossings": cats,
                 "spoken": mrow["spoken"]})
    # the field carry's standing run (phibed/field_state.py's own record:
    # run 1 fresh C = phi^-1; run 1 after 776 cycles C = 0.9499668337)
    sess = Session()
    if sess.C != PHI_INV:
        fail("ceff", "session start", "a fresh session is not at phi^-1")
    sess.advance(776)
    closed = C_TARGET - (C_TARGET - PHI_INV) * (1.0 - GAMMA) ** 776
    dev = abs(sess.C - closed)
    row("ceff", "C_eff delta — the field carry's standing run: "
                "phi^-1, 776 cycles (Law 206 progression)",
        0.0, sess.C, dev,
        "phibed/field_state.py (its own measured record: after 776 "
        "C = 0.9499668337) + phibed/session.py::Session.advance",
        "static: the floorless start reads 0 and the dropped motion "
        "term leaves it there — below C_CRIT, at nothing; motion: "
        "carried from the floor to at-target within gamma")
    if not close(dev, sess.C):
        fail("ceff", "776-cycle run", "departs from the Law-206 closed "
                                      "form")
    exhibit["session_run"] = {
        "before": PHI_INV, "after": sess.C, "n_cycles": 776,
        "delta": sess.C - PHI_INV, "closed_form": closed,
        "deviation_from_law": dev,
        "static_after": 0.0,
        "crossings": ["C_CRIT gate", "C_TARGET gate (at-target within "
                                     "gamma)"]}
    return exhibit


# ---------------------------------------------------------------------------
# Leg D — the coupling lanes (phibed/datasets/coupling.py)
# ---------------------------------------------------------------------------
def coupling_leg() -> dict:
    src = "phibed/datasets/coupling.py::couple"
    for lane, spec in sorted(COUPLING.items()):
        u = normalized_feature(spec.half_scale, spec.half_scale,
                               spec.direction)
        motion = couple(spec.half_scale, spec.half_scale, spec.direction)
        static = C_CRIT + (1.0 - C_CRIT) * u
        expect = (1.0 - C_CRIT) * PHI_INV * (1.0 - u)
        dev = abs((motion - static) - expect)
        row("coupling", f"coupled C — lane {lane} at its declared "
                        f"half-scale (u = {u})", static, motion, dev,
            src, "the floor term of g, exhibited: motion carries "
                 "phi^-1 inside g; the static form drops it")
        if not close(dev, motion):
            fail("coupling", lane, "departs from the coupling law")
    motion = coupled_coherence("ecg", {})
    dev = abs(motion - COUPLED_FLOOR)
    row("coupling", "coupled C — lane ecg, feature absent (the coupled "
                    "floor)", C_CRIT, motion, dev,
        "phibed/datasets/coupling.py::coupled_coherence",
        "motion: an absent feature reads the coupled floor "
        "C_crit + (1-C_crit)*phi^-1; static: the floor term dropped "
        "leaves C_crit itself")
    if dev != 0.0:
        fail("coupling", "ecg absent", "absent feature off the coupled "
                                       "floor")
    return {"coupled_floor": COUPLED_FLOOR}


# ---------------------------------------------------------------------------
# Leg E — the corporate parity quantities that carry a reading
# ---------------------------------------------------------------------------
def corporate_leg() -> dict:
    src = "battery/results/summary.json (the standing census)"
    with open(CAMPAIGN_DIR / "battery" / "results" / "summary.json",
              encoding="utf-8") as fh:
        summary = json.load(fh)
    f_total = sum(v["n_assertions"] for v in summary["f_tests"].values())
    f_pass = sum(v["n_pass"] for v in summary["f_tests"].values())
    corp = summary["corporate_battery"]
    gate4 = summary["gate4_closures"]
    gate4_total = sum(v["n_assertions"] for v in gate4.values())
    gate4_pass = sum(v["n_pass"] for v in gate4.values())
    srh = summary["software_replaces_hardware"]
    dod = summary["dod"]
    census = [
        ("F assertions (F1-F8)", f_pass, f_total),
        ("corporate parity rows (A1-A24)", corp["n_pass_rows"],
         corp["n_rows"]),
        ("gate-4 closure assertions", gate4_pass, gate4_total),
        ("software-replaces-hardware rows", srh["n_pass"], srh["n_rows"]),
        ("DoD stage tests", dod["n_pass"], dod["n_stage_tests"]),
    ]
    for label, passed, total in census:
        row("corporate", f"census — {label}", total, total, 0.0, src,
            f"{passed}/{total} as the standing summary states it; a "
            "count carries no coherence reading — identical in both "
            "forms")
    row("corporate", "Q_CRIT — the corporate q-guard threshold "
                     "(Law 242)", 0.0, Q_CRIT, abs(Q_CRIT - PHI_INV),
        "battery/corporate/q_threshold_guard.py (Q_CRIT imported from "
        "phibed)", "motion: the guard stands at phi^-1 — every burst "
                    "with q >= phi^-1 is refused; static: the floor "
                    "dropped, no guard floor stands")
    if Q_CRIT != PHI_INV:
        fail("corporate", "Q_CRIT", "Q_CRIT is not phi^-1")
    row("corporate", "D_CAP = 1 - C_CRIT (form-independent)",
        D_CAP, D_CAP, 0.0, "phibed/__init__.py (D_CAP)",
        "identical in both forms")
    row("corporate", "highest in-band carrier 528*phi^9 "
                     "(form-independent)", INVARIANT, INVARIANT, 0.0,
        "battery/corporate/spectral_compliance.py",
        "the spectral lane's ceiling is the ladder invariant itself")
    return {"census": [{"quantity": q, "pass": p, "total": t}
                       for q, p, t in census]}


def main() -> int:
    payload = {
        "schema": "phibed/static-motion-medical-v1",
        "bar_stated_in_advance": BAR,
        "boundary": ("the two named forms compared on the medical "
                     "batteries' standing quantities: they differ by "
                     "the law and by nothing else. No battery "
                     "re-graded; the corporate / plugin / phibed "
                     "standings of Pieces B1/B3/B4 stand on their own "
                     "record. The sealed chain record was not edited."),
        "constants": {"phi": PHI, "phi_inv": PHI_INV,
                      "phi_sq_inv": PHI ** -2,
                      "void_guard_phi^-3": VOID_GUARD,
                      "C_crit": C_CRIT, "C_target": C_TARGET,
                      "gamma": GAMMA, "invariant_hz": INVARIANT},
        "legs": {},
    }
    payload["legs"]["carriers"] = carrier_leg()
    payload["legs"]["floors"] = floor_leg()
    payload["legs"]["ceff"] = ceff_leg()
    payload["legs"]["coupling"] = coupling_leg()
    payload["legs"]["corporate"] = corporate_leg()
    payload["rows"] = rows
    payload["failures"] = failures
    payload["verdict"] = ("PASS" if not failures else
                          f"FAIL — {len(failures)} named difference(s) "
                          "not the law's own")
    out = CAMPAIGN_DIR / "battery" / "static_motion_medical_results.json"
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1, default=str)
    print("STATIC | MOTION — THE MEDICAL BATTERIES")
    for line in BAR:
        print("  bar:", line)
    for leg, data in payload["legs"].items():
        print(f"  leg {leg}: compared")
    print(f"  rows compared: {len(rows)}")
    print("VERDICT:", payload["verdict"])
    print(f"results -> {out}")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
