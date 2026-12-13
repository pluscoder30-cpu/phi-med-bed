# -*- coding: utf-8 -*-
"""
phibed/drive/prescription_compiler.py — the 04 §3 compiler (PT5; Task 5).

The compiler gate order (04_DEVICE_DESIGN.md:152-161):

 q-guard -> cap -> D-cap -> duty -> serve

 1. q-guard ``q < φ⁻¹`` (Law 242; every burst pre-checked)
 2. cap  ``amps <= EXPOSURE_CAP[mode][rung]`` (the ONE canonical table)
 3. D-cap ``D <= 0.436737`` (3D-008)
 4. duty  ``duty <= 10 %`` (04:144,159; 02:50-55)
 5. serve the drive row is emitted

The first failing gate is named, so a burst failing several gates is refused
at the earliest gate in the order.
"""
from __future__ import annotations

from phibed import PHI_INV, C_CRIT, D_CAP
from .exposure_cap_table import EXPOSURE_CAP, cap_for

Q_CRIT = PHI_INV    # Law 242
DUTY_MAX = 0.10    # 04:144,159; 02:50-55
GATE_ORDER = ("q_guard", "cap", "D_cap", "duty", "serve")


def compile_burst(q: float, amplitude_ut: float, D: float, duty: float,
     mode: str = "default", rung: int = 0) -> dict:
 """Compile one burst through the gate order; the first failing gate is named."""
 gates: list[str] = []
 # 1. q-guard (Law 242: q_crit = phi^-1; strict q < phi^-1)
 if not (q < Q_CRIT):
  return {"verdict": "REFUSE", "failing_gate": "q_guard",
    "reason": f"q={q:.9f} >= q_crit={Q_CRIT:.9f} (Law 242)",
    "gates_checked": ["q_guard"]}
 gates.append("q_guard")
 # 2. cap (the ONE canonical EXPOSURE_CAP[mode][rung])
 cap = cap_for(mode, rung)
 if amplitude_ut > cap:
  return {"verdict": "REFUSE", "failing_gate": "cap",
    "reason": f"{amplitude_ut} uT > {cap} uT "
       f"(EXPOSURE_CAP[{mode}][{rung}])",
    "gates_checked": gates + ["cap"]}
 gates.append("cap")
 # 3. D-cap (3D-008)
 if D > D_CAP:
  return {"verdict": "REFUSE", "failing_gate": "D_cap",
    "reason": f"D={D:.6f} > {D_CAP:.6f} (3D-008)",
    "gates_checked": gates + ["D_cap"]}
 gates.append("D_cap")
 # 4. duty (04:144,159; 02:50-55)
 if duty > DUTY_MAX:
  return {"verdict": "REFUSE", "failing_gate": "duty",
    "reason": f"duty={duty} > {DUTY_MAX}",
    "gates_checked": gates + ["duty"]}
 gates.append("duty")
 # 5. serve
 return {"verdict": "SERVE", "failing_gate": None,
   "reason": "all gates met",
   "gates_checked": gates + ["serve"],
   "drive_row": {"q": float(q), "amplitude_ut": float(amplitude_ut),
       "D": float(D), "duty": float(duty), "mode": mode,
       "rung": int(rung), "cap_ut": float(cap)}}


def compile_drive_table(rows: list[dict], mode: str = "default") -> dict:
 """Compile a list of burst rows; every row is pre-checked."""
 compiled, refusals = [], []
 for i, row in enumerate(rows):
  r = compile_burst(q=row["q"], amplitude_ut=row["amplitude_ut"],
       D=row["D"], duty=row["duty"], mode=mode,
       rung=row.get("rung", 0))
  if r["verdict"] == "SERVE":
   compiled.append(r["drive_row"])
  else:
   refusals.append({"row": i, "failing_gate": r["failing_gate"],
        "reason": r["reason"]})
 return {"verdict": "SERVE" if not refusals else "REFUSE",
   "n_rows": len(rows), "n_served": len(compiled),
   "n_refused": len(refusals), "drive_table": compiled,
   "refusals": refusals, "gate_order": list(GATE_ORDER)}
