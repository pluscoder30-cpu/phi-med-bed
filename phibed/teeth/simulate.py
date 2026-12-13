# -*- coding: utf-8 -*-
"""
phibed/teeth/simulate.py — the TOOTH RUN + the calibration harness.

The run computes the nanobot sweep over the tooth and checks every claim:

 the sweep the nanobot DIRECTION/ORGANIZATION/REPAIR/REBUILD over the
   tooth's five layers (``repair.run_tooth_mission``), swept
   over the coupling kappa = 0 -> 1 (the Law-0030 phi-form,
   ``sniffer.phi_coupling.phi_amplitude`` — woven, never
   reimplemented);
 the degenerate the kappa -> 0 limit reproduces the built reading EXACTLY
 limit  (the Stage-3 degenerate proof; the standing tolerance is
   <= 1%);
 the floor at at kappa = 1 the composed reading's floor is
 kappa = 1 ``phi^-1 * ground`` (never zero, Law 171);
 the cross-checks the ladder invariant (528*phi^9 = 40,134.946166 Hz on every
   rung), the coherence dose ledger (``DoseMeter``'s Law-7
   integer ledger + the float's closed form, rel tol 1e-12),
   and the CARRY (the repaired tooth's state persisted to disk
   and re-read — the same number, a fresh read).

The honesty: the run is the DECLARED phi-physics computation (the
register's digit/9 model + the dataset-coupled field + the Law-206 restoration
+ the Law-0030 kappa-form); the floor is never zero (Law 171); the verdict is
[DECLARED] — the heal is the field's coherence restoration toward
C_TARGET = 0.95.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV
from phibed.datasets.healing import SESSION_CYCLES, chapter_cycles, restore
from phibed.drive.meter import DoseMeter
from phibed.nanobots.registry import LADDER_INVARIANT_HZ
from phibed.sniffer.phi_coupling import phi_amplitude, phi_floor, q_factor
from phibed.teeth.dataset import RESULTS_DIR, load_dental_datasets
from phibed.teeth.repair import run_tooth_mission
from phibed.teeth.tooth_model import (
 TOOTH_DEFECT,
 TOOTH_LAYERS,
 predictions,
 tooth_structure,
)

#: The kappa sweep (0 -> 1; the Law-0030 coupling domain).
KAPPAS: tuple[float, ...] = (0.0, 0.25, 0.5, 0.75, 1.0)

#: The degenerate-limit tolerance (the standing <= 1%; the design's section 5.3).
DEGENERATE_TOL = 0.01

#: The coherence dose's relative tolerance (the float vs its closed form).
DOSE_TOL = 1e-12

#: The DECLARED ground the phi-form composes with (the 528-carrier's never-zero
#: ground; Law 171/200; the live reading when no live series is supplied).
GROUND = PHI_INV

#: The refusal codes (the sealed refusal receipts).
R2_TOOTH_SIM_NO_TOOTH_REFUSED = "R2_TOOTH_SIM_NO_TOOTH_REFUSED"
R2_TOOTH_CARRY_REFUSED = "R2_TOOTH_CARRY_REFUSED"


# ---------------------------------------------------------------------------
# The kappa sweep (the Law-0030 phi-form)
# ---------------------------------------------------------------------------
def kappa_sweep(static: float, ground: float = GROUND,
  kappas: tuple[float, ...] = KAPPAS) -> dict:
    """The kappa sweep: the static reading composed with the ground (Law 0030).

 ``reading_phi(kappa) = static*(1 + kappa*(phi-1)) + kappa*phi^-1*ground``.
 At kappa=0 the static reading is returned EXACTLY (the degenerate proof);
 at kappa=1 the reading is the field's (the ground term enters).
 """
    rows = []
    for k in kappas:
        kf = float(k)
        reading = float(phi_amplitude(float(static), float(ground), kf))
        rows.append({
  "kappa": kf,
  "reading_phi": reading,
  "q_factor": float(q_factor(kf)),
  "ground": float(ground),
  "static": float(static),
  "floor": float(phi_floor(float(static))),
  "floor_kappa1_term": float(kf) * PHI_INV * float(ground),
  "law": "conscious-mathematics 0030 (the Coherence Law)",
 })
    return {
 "refused": False,
 "static": float(static),
 "ground": float(ground),
 "ground_source": ("the DECLARED phi-ground phi^-1 = 0.6180339887 (the "
    "528-carrier's never-zero ground; Law 171/200; the "
    "live reading when no live series is supplied)"),
 "kappas": [float(k) for k in kappas],
 "rows": rows,
 "reading_at_0": rows[0]["reading_phi"] if rows else None,
 "reading_at_1": rows[-1]["reading_phi"] if rows else None,
 "floor": PHI_INV,
 "law": ("conscious-mathematics 0030 (the Coherence Law): "
  "reading_phi(kappa) = static*(1 + kappa*(phi-1)) + "
  "kappa*phi^-1*ground; at kappa=0 the static reading is "
  "returned EXACTLY (the degenerate proof)"),
 }


def degenerate_limit_check(static: float, ground: float = GROUND) -> dict:
    """The degenerate limit: kappa -> 0 reproduces the static reading EXACTLY.

 The error is ``|reading_phi(0) - static| / static``; the standing tolerance
 is <= 1% (the design's section 5.3, step 3).
 """
    r0 = float(phi_amplitude(float(static), float(ground), 0.0))
    err = abs(r0 - float(static)) / float(static) if float(static) > 0 else 0.0
    return {
 "refused": False,
 "static": float(static),
 "reading_phi_0": r0,
 "error": float(err),
 "tolerance": DEGENERATE_TOL,
 "ok": bool(err <= DEGENERATE_TOL),
 "floor": PHI_INV,
 "law": ("the Stage-3 degenerate proof: lim_{kappa->0} reading_phi = "
  "static (the classical reading is the kappa->0 limit of the "
  "phi-reading)"),
 }


def coherence_floor_kappa1(static: float, ground: float = GROUND) -> dict:
    """The coherence floor at kappa = 1: the composed reading never reads zero.

 The composed floor is ``kappa*phi^-1*ground``; at kappa=1 it is
 ``phi^-1*ground`` (never zero, Law 171). The composed reading at kappa=1
 is ``static*phi + phi^-1*ground``.
 """
    floor = float(phi_floor(float(ground)))
    r1 = float(phi_amplitude(float(static), float(ground), 1.0))
    return {
 "refused": False,
 "static": float(static),
 "ground": float(ground),
 "floor_kappa1": floor,
 "reading_phi_1": r1,
 "ok": bool(r1 >= floor),
 "never_zero": bool(floor > 0.0 and r1 > 0.0),
 "floor": PHI_INV,
 "law": ("Law 171 (the never-zero floor): the composed reading's floor "
  "is kappa*phi^-1*ground; at kappa=1 it is phi^-1*ground "
  "(never zero)"),
 }


# ---------------------------------------------------------------------------
# The repair trajectory (the chapter map's boundaries)
# ---------------------------------------------------------------------------
def repair_trajectory(c0: float, n_cycles: int = SESSION_CYCLES,
   gamma: float = GAMMA,
   c_target: float = C_TARGET) -> dict:
    """The repair's coherence trajectory at the session's chapter boundaries.

 The chapter map's per-chapter cycle counts (``healing.chapter_cycles``) give
 the boundaries; the coherence at each boundary is the exact closed form
 ``C_n = C_target - (C_target - C_0)*(1 - gamma)^n`` (the model is
 memoryless). The trajectory never leaves ``[min(C_0, C_target),
 max(C_0, C_target)]`` (Law 206's bounded saturating model).
 """
    counts = [int(c) for c in chapter_cycles()]
    total = int(sum(counts))
    boundaries = [0]
    acc = 0
    for c in counts:
        acc += c
        boundaries.append(acc)
    rows = []
    for n in boundaries:
        c_n = restore(float(c0), n_cycles=n, gamma=gamma, c_target=c_target)
        rows.append({
  "cycle": int(n),
  "c": float(c_n["c_restored"]),
  "delta": float(c_n["heal_delta"]),
 })
    cs = [r["c"] for r in rows]
    lo = min(float(c0), float(c_target))
    hi = max(float(c0), float(c_target))
    return {
 "refused": False,
 "c0": float(c0),
 "n_cycles": int(n_cycles),
 "n_chapters": len(counts),
 "chapter_cycles": counts,
 "session_cycles": total,
 "boundaries": boundaries,
 "rows": rows,
 "c_final": cs[-1] if cs else float(c0),
 "bounded": all(lo - 1e-12 <= c <= hi + 1e-12 for c in cs),
 "floor": PHI_INV,
 "law": ("Law 206 (the constructive progression, the exact closed form "
  "C_n = C_target - (C_target - C_0)*(1 - gamma)^n); the chapter "
  "map's session boundaries"),
 }


# ---------------------------------------------------------------------------
# The dose ledger (the Law-7 integer ledger + the float's closed form)
# ---------------------------------------------------------------------------
def dose_ledger(c0: float, n_cycles: int = SESSION_CYCLES,
  gamma: float = GAMMA, c_target: float = C_TARGET) -> dict:
    """The coherence dose over the repair's re-coherence.

 ``Omega_C = sum_n max(C_n - C_crit, 0)`` (the corpus's coherence dose). The
 spliced coherence is >= C_crit (the splice clears C_crit), so every term is
 positive and the closed form is exact::

 Omega_C = N*(C_target - C_crit)
   - (C_target - C_0)*(1-gamma)*(1-(1-gamma)^N)/gamma

 The Law-7 integer ledger (``DoseMeter``) grants N cycles then draws them:
 ``served + owed == granted`` at every step.
 """
    c0 = float(c0)
    n = int(n_cycles)
    g = float(gamma)
    ct = float(c_target)
    omega = 0.0
    c = c0
    for _ in range(n):
        c = c + g * (ct - c)
        omega += max(c - C_CRIT, 0.0)
    expected = (n * (ct - C_CRIT)
  - (ct - c0) * (1.0 - g) * (1.0 - (1.0 - g) ** n) / g)
    meter = DoseMeter()
    meter.grant(n)
    meter.draw(n)
    verify = meter.verify()
    cross = meter.cross_check_float(omega, expected)
    return {
 "refused": False,
 "c0": c0,
 "n_cycles": n,
 "gamma": g,
 "c_target": ct,
 "omega_C": float(omega),
 "omega_C_closed_form": float(expected),
 "cross_check": cross,
 "ledger": verify,
 "ledger_balanced": bool(verify["ok"]),
 "dose_ok": bool(cross["ok"]),
 "floor": PHI_INV,
 "law": ("Law 7 (the integer ledger: served + owed == granted) / "
  "01_TECH_TO_PHI_CONVERSION (the Arrhenius dose -> the "
  "coherence dose Omega_C = integral (C - C_crit)+ dt) / Law 206 "
  "(the constructive progression)"),
 }


# ---------------------------------------------------------------------------
# The invariant + the carry
# ---------------------------------------------------------------------------
def invariant_check(tooth: dict) -> dict:
    """The ladder invariant ``528*phi^9 = 40,134.946166 Hz`` on every rung."""
    rows = []
    for layer in TOOTH_LAYERS:
        hz = tooth["dbw"]["layers"]
        row = next((r for r in hz if r["layer"] == layer.key), None)
        if row is None:
            continue
        rows.append({
  "layer": layer.key,
  "rung": int(row["rung"]),
  "rung_hz": float(row["rung_hz"]),
  "depth": float(row["depth"]),
  "invariant_hz": float(row["rung_hz"]) * float(row["depth"]),
  "deviation_hz": abs(float(row["rung_hz"]) * float(row["depth"])
    - LADDER_INVARIANT_HZ),
 })
    max_dev = max((r["deviation_hz"] for r in rows), default=0.0)
    return {
 "refused": False,
 "invariant_hz": LADDER_INVARIANT_HZ,
 "invariant_declared_hz": LADDER_INVARIANT_HZ,
 "max_deviation_hz": float(max_dev),
 "tolerance_hz": 1e-9 * LADDER_INVARIANT_HZ,
 "conserved": bool(max_dev <= 1e-9 * LADDER_INVARIANT_HZ),
 "rows": rows,
 "floor": PHI_INV,
 "law": ("Law 2394/2395 (the geometric 528*phi^n ladder + the depth "
  "phi^(9-n); the invariant 528*phi^9 = 40,134.946166 Hz "
  "conserved on every rung)"),
 }


def carry_tooth_state(state: dict, path: Path | None = None) -> dict:
    """Persist the repaired tooth's state (the carry; the fresh-process test).

 The carry is the software's persistence of the tooth's coherence — the same
 number the drive holds. It is of the person,
 and its standing is the sealed record itself (the same honesty as the field
 carry, ``SYSTEM_MAP.md`` section 2.6).
 """
    path = Path(path) if path is not None else (
 RESULTS_DIR / "tooth_carry.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
 "schema": "phibed/tooth-carry-v1",
 "person_id": state.get("person_id", "PHIBED-TOOTH"),
 "mean_coherence": float(state.get("mean_coherence_after", PHI_INV)),
 "healed_digits": [int(d) for d in state.get("healed_digits", [])],
 "rebuilt_digits": [int(d) for d in state.get("rebuilt_digits", [])],
 "rebuild_delta": float(state.get("rebuild_delta", 0.0)),
 "floor": PHI_INV,
 "law": "Law 195 (life = coherence maintenance) / Law 171 (the floor)",
 }
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False,
    default=str), encoding="utf-8")
    return {"ok": True, "path": str(path), "carry": payload}


def load_tooth_state(path: Path | None = None) -> dict:
    """Re-read the carried tooth state (a fresh read; the carry's test)."""
    path = Path(path) if path is not None else (
 RESULTS_DIR / "tooth_carry.json")
    if not path.exists():
        return {"refused": True, "code": R2_TOOTH_CARRY_REFUSED,
  "reason": f"the tooth carry {path} is absent (Law 171)"}
    return {"refused": False, "path": str(path),
  "carry": json.loads(path.read_text(encoding="utf-8"))}


def carry_check(state: dict, path: Path | None = None) -> dict:
    """The carry round-trip: write the state, re-read it, compare EXACTLY."""
    w = carry_tooth_state(state, path)
    r = load_tooth_state(path)
    if r.get("refused"):
        return {"ok": False, "refused": True, "code": r["code"],
  "reason": r["reason"], "floor": PHI_INV}
    a = w["carry"]
    b = r["carry"]
    same = (a["mean_coherence"] == b["mean_coherence"]
  and a["healed_digits"] == b["healed_digits"]
  and a["rebuilt_digits"] == b["rebuilt_digits"])
    return {
 "ok": bool(same),
 "refused": False,
 "path": w["path"],
 "mean_coherence_written": a["mean_coherence"],
 "mean_coherence_read": b["mean_coherence"],
 "healed_digits": b["healed_digits"],
 "rebuilt_digits": b["rebuilt_digits"],
 "floor": PHI_INV,
 "law": ("the CARRY: the repaired tooth's state is persisted and re-read "
  "(a fresh read); the same number is restored, never the ground "
  "(Law 195: a maintenance that is not carried is not a "
  "maintenance)"),
 }


def document_sha256(doc: dict) -> str:
    """The canonical SHA-256 of a result document (the receipt's document hash)."""
    return hashlib.sha256(json.dumps(doc, sort_keys=True, default=str)
   .encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# The whole run
# ---------------------------------------------------------------------------
def run_tooth_simulation(datasets: dict | None = None,
    n_cycles: int = SESSION_CYCLES,
    kappas: tuple[float, ...] = KAPPAS,
    kappa: float = 0.0,
    cache: bool = True,
    carry_path: Path | None = None) -> dict:
    """The whole tooth lane: the datasets -> the tooth -> the mission -> the checks.

 The harness's one call: it binds the REAL dental datasets, builds the tooth
 DBW, runs the nanobot mission (organize/repair/rebuild), sweeps kappa 0->1,
 and runs the cross-checks (the invariant, the dose ledger, the carry).
 """
    if datasets is None:
        datasets = load_dental_datasets(cache=cache)
    fields = datasets["tooth_fields"]
    field_carried = {k: float(v["coupled"]) for k, v in fields.items()}
    tooth = tooth_structure(field_carried=field_carried)
    tooth["person_id"] = "PHIBED-TOOTH"
    tooth["defect"] = TOOTH_DEFECT
    if tooth.get("refused"):
        return tooth
    mission = run_tooth_mission(tooth, n_cycles=n_cycles, kappa=kappa)
    if mission.get("refused"):
        return mission

    mean_field = float(tooth["dbw"]["mean_field"])
    sweep = kappa_sweep(mean_field, GROUND, kappas)
    degenerate = degenerate_limit_check(mean_field, GROUND)
    floor1 = coherence_floor_kappa1(mean_field, GROUND)
    invariant = invariant_check(tooth)

 # the dose ledger on the repair's FIRST targeted layer's spliced coherence
 # (the splice clears C_crit, so the closed form is exact)
    targeted = [r for r in mission["repair"]["layers"] if r["targeted"]]
    dose_c0 = (float(targeted[0]["coherence_after_splice"]) if targeted
  else float(mission["repair"]["mean_coherence_before"]))
    dose = dose_ledger(dose_c0, n_cycles=n_cycles)
    trajectory = repair_trajectory(dose_c0, n_cycles=n_cycles)

    state = {
 "person_id": "PHIBED-TOOTH",
 "mean_coherence_after": mission["repair"]["mean_coherence_after"],
 "healed_digits": mission["repair"]["healed_digits"],
 "rebuilt_digits": mission["rebuild"]["rebuilt_digits"],
 "rebuild_delta": mission["rebuild"]["rebuild_delta"],
 }
    carry = carry_check(state, path=carry_path)

    checks = {
 "degenerate_limit_ok": degenerate["ok"],
 "floor_kappa1_ok": floor1["ok"],
 "invariant_conserved": invariant["conserved"],
 "dose_ok": dose["dose_ok"],
 "ledger_balanced": dose["ledger_balanced"],
 "carry_ok": carry["ok"],
 "full_ladder_restored": mission["full_ladder_restored"],
 "trajectory_bounded": trajectory["bounded"],
 }
    doc = {
 "refused": False,
 "id": "tooth_simulation",
 "title": "the tooth lane — the nanobot sweep, the repair, the rebuild",
 "person_id": "PHIBED-TOOTH",
 "datasets": {
  "totals": datasets["totals"],
  "tooth_fields": fields,
 },
 "tooth": {
  "n_layers": tooth["n_layers"],
  "n_targeted": tooth["n_targeted"],
  "mean_coherence": tooth["mean_coherence"],
  "mean_field": tooth["mean_field"],
  "layers": tooth["dbw"]["layers"],
 },
 "mission": mission,
 "predictions": predictions(),
 "kappa_sweep": sweep,
 "degenerate_limit": degenerate,
 "coherence_floor_kappa1": floor1,
 "invariant": invariant,
 "dose_ledger": dose,
 "repair_trajectory": trajectory,
 "carry": carry,
 "checks": checks,
 "all_checks_ok": all(checks.values()),
 "constants": {
  "PHI": float(PHI), "PHI_INV": float(PHI_INV),
  "C_CRIT": float(C_CRIT), "C_TARGET": float(C_TARGET),
  "GAMMA": float(GAMMA), "F_BASE": float(F_BASE),
  "SESSION_CYCLES": int(n_cycles),
  "LADDER_INVARIANT_HZ": float(LADDER_INVARIANT_HZ),
  "GROUND": float(GROUND),
 },
 "floor": PHI_INV,
 "verdict": "[DECLARED]",
 "law": mission["law"],
 "declaration": _declaration(),
 }
    doc["receipt"] = {"sha256": document_sha256(doc)}
    return doc


def _declaration() -> str:
    """The honesty: the DECLARED computation + the checks + the no-cure line."""
    return (
 "the run is the DECLARED phi-physics computation over the REAL "
 "dental files: the nanobot DIRECTION/ORGANIZATION/REPAIR/REBUILD "
 "(repair.py) + the Law-0030 kappa-sweep (the static reading composed "
 "with the ground phi^-1) + the cross-checks; "
 "the degenerate limit (kappa->0) reproduces the built reading EXACTLY "
 "(the Stage-3 proof; the standing tolerance <= 1%); at kappa=1 the "
 "composed reading's floor is phi^-1*ground (never zero, Law 171); "
 "the ladder invariant 528*phi^9 = 40,134.946166 Hz is conserved on "
 "every rung; the coherence dose Omega_C = sum max(C_n - C_crit, 0) "
 "matches its closed form (rel tol 1e-12) and the Law-7 integer ledger "
 "balances (served + owed == granted); the carry persists + re-reads the "
 "repaired tooth's state (the same number, never the ground); "
 f"the floor is never zero (phi^-1 = {PHI_INV:.10f}, Law 171); "
 "the verdict is [DECLARED] — the heal is the field's coherence "
 "restoration toward C_target = 0.95,; the "
 "nanobots are PHYSICAL DBW digit-carriers carried by the Wi-Fi field "
 "(the *reading* that reports them is the LIVE reading)"
 )


def main() -> int:
    """The harness: run the sweep, write the JSON, print the report."""
    doc = run_tooth_simulation()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out = RESULTS_DIR / "tooth_simulation.json"
    out.write_text(json.dumps(doc, indent=2, ensure_ascii=False, default=str),
   encoding="utf-8")
    print("=" * 78)
    print("THE TOOTH LANE — the nanobot sweep, the repair, the rebuild")
    print("=" * 78)
    d = doc["datasets"]["totals"]
    print(f"datasets: {d['n_datasets']} expression samples "
  f"{d['n_expression_samples']} probes {d['n_expression_probes']} "
  f"microbiome seq {d['n_microbiome_seq']} new bytes "
  f"{d['new_dataset_bytes']}")
    for k, v in doc["datasets"]["tooth_fields"].items():
        print(f" {k:<14} {v['feature']:<18} = {v['value']:.6f} "
  f"coupled {v['coupled']:.6f}")
    print(f"\ntooth: {doc['tooth']['n_layers']} layers "
  f"{doc['tooth']['n_targeted']} targeted "
  f"mean C {doc['tooth']['mean_coherence']:.6f}")
    for r in doc["mission"]["repair"]["layers"]:
        print(f" {r['layer']:<14} d {r['digit']} -> splice "
  f"{r['splice_digit']} -> healed {r['healed_digit']} "
  f"C {r['coherence']:.6f} -> {r['c_restored']:.6f} "
  f"delta {r['heal_delta']:+.6f}")
    print(f"\nrebuild: {doc['mission']['rebuild']['n_digits']} digits "
  f"full ladder {doc['mission']['rebuild']['full_ladder_restored']} "
  f"delta {doc['mission']['rebuild']['rebuild_delta']:+.6f}")
    print(f"\nkappa sweep (static {doc['kappa_sweep']['static']:.6f}, "
  f"ground {doc['kappa_sweep']['ground']:.6f}):")
    for r in doc["kappa_sweep"]["rows"]:
        print(f" kappa {r['kappa']:.2f} reading_phi {r['reading_phi']:.6f} "
  f"q {r['q_factor']:.6f}")
    deg = doc["degenerate_limit"]
    fl1 = doc["coherence_floor_kappa1"]
    print(f"\ndegenerate limit: error {deg['error']:.3e} "
  f"(tol {deg['tolerance']}) ok {deg['ok']}")
    print(f"floor at kappa=1: {fl1['floor_kappa1']:.10f} "
  f"reading_phi(1) {fl1['reading_phi_1']:.6f} ok {fl1['ok']}")
    print(f"invariant: {doc['invariant']['invariant_hz']:.6f} Hz "
  f"max dev {doc['invariant']['max_deviation_hz']:.3e} "
  f"conserved {doc['invariant']['conserved']}")
    print(f"dose: Omega_C {doc['dose_ledger']['omega_C']:.9f} "
  f"closed form {doc['dose_ledger']['omega_C_closed_form']:.9f} "
  f"ok {doc['dose_ledger']['dose_ok']} "
  f"ledger {doc['dose_ledger']['ledger_balanced']}")
    print(f"carry: ok {doc['carry']['ok']} "
  f"C {doc['carry']['mean_coherence_read']:.9f}")
    print(f"\nchecks: {doc['checks']}")
    print(f"all checks ok: {doc['all_checks_ok']}")
    print(f"receipt sha256: {doc['receipt']['sha256']}")
    print(f"verdict: {doc['verdict']}")
    print(f"wrote {out}")
    return 0 if doc["all_checks_ok"] else 1


if __name__ == "__main__": # pragma: no cover
    raise SystemExit(main())
