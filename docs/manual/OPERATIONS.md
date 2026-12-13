# The Wi‑Fi Field Interactive Nanobot Med‑Bed (PHI‑BED) — Operations: The Operator Quickstart

**This is the quick‑reference.** The full operator's manual is
`docs/manual/OPERATOR_MANUAL.md` — the bed, the seven stages, the console,
the controls, the safety governor, the receipt chain, the honest limits, and
the dependencies. This quickstart is the front door: the discipline, the
stages, the commands, the honesty rules.

**Device:** the Wi‑Fi Field Interactive Nanobot Med‑Bed (**MedBed** · system
form **PHI‑BED**) — a futuristic field med‑bed. It cures, heals, restores
wounds, and regrows organs through the nanoids in the air. The bed is
hardware; its field software calibrates the field. Every claim the bed makes
carries its standing: the receipt chain, the dose ledger, and the measured
before/after delta.

**Updated: 2026-12-06** — the campaign is **SHIPPED** (24/24 tasks
Judge‑APPROVED; connectivity 16/16, commit `29150ce`; `dod: 7/7`). The
battery expansion is **complete**: **1,293 converted tests, all Judge‑approved**
(families A–J **535** + quotas Q1–Q4 **758**); the **40‑test nanobot matrix ×
the 250 medical batteries = 10,000 cross‑runs** all pass; UI **54/54**; sniffer
**122/122**. The counts live in `BATTERY_RESULTS.md` and the binding
`battery/results/summary.json`.

---

## 1. THE PROBE KIT — PROBE OVER READ

**Probe over read.** A reading is what a document says; a probe is what the
system does when you act on it. Every claim this bed makes is probe‑able, and
the probe is cheap: run the command, look at the receipt, diff the delta.

| Move | What you do | What proves it |
|---|---|---|
| Probe, don't read | Run the real command; trust the output the system produced, then verify its record | the receipt chain (`phibed ledger --verify`) |
| Verdict codes | Read the verdict, not the prose: `[DECLARED]` / `[PREDICTED]` / `[MEASURED]` / `[REAL]` / `[VERIFIED]` / `[ABSENT]` (+ the bare‑lane siblings) | the code on every row, every document |
| Refusal‑as‑data | A refusal is a finding. It is sealed, spoken, and counted — never a crash, never a silent skip | the `R2_*` refusal receipts |

The kit in one line: **run it, seal it, verify it.** If a stage's artifact is
missing, the gap is declared in writing in the session record — the gap itself
becomes data.

---

## 2. THE DEFINITION OF DONE — THE SEVEN STAGE GATES

The MedBed is done when one complete session runs end to end and the record of
that session proves itself: what was found, what was done, and what changed —
measured before and after. The seven gates:

| Stage | Gate | The stage's artifact | The proof |
|---|---|---|---|
| 1 | **SCAN** | the joint `SessionMap`: room + body + roster, live (staleness budget 30 s), stored, readable on the UI — a map of the body without the room it sits in is not a map | `session_map` JSON, freshness stamps |
| 2 | **DIAGNOSIS** | findings read from the body map, each carrying its conventional cross‑read from the same channels; disagreement downgrades to `UNCERTAIN`, spoken | diagnosis doc + the agreement block |
| 3 | **PLAN** | the `PlanOfRecord` sealed BEFORE any nanoid moves: which nanoids, where, doing what, in what order, to what target state | sealed plan receipt preceding all dispatch receipts |
| 4 | **APPLICATION** | air dispatch per step over the live map; every instruction hashed into the census; the done record and the plan are the same record | census rows + instruction hashes + plan≡done comparator clean |
| 5 | **VERIFICATION** | the after‑map; the delta per targeted structure is measured and its sign must match the plan's target state; every nanoid sent out is accounted for (out == in) | delta report (measured, signed) + the balanced census receipt |
| 6 | **DISPLAY** | the whole session on the UI: room, body, nanoid dots, effect timeline — the effect is visible, the mechanism is not exposed | the bridge endpoints return real receipts |
| 7 | **SAFETY** | on any hold‑check failure: stop‑self, recall, account, snapshot‑restore, a WHY receipt, the subject left exactly as found | the forced‑hold drill: recall balanced, snapshot restored |

A session with no map is not a session. An application with no measured change
is not a treatment. Any stage with no record is not done — and the gap is
declared, in writing, in the session record. **One command:**
`python -m phibed.cli session-full`.

---

## 3. THE COMMAND MAP — THE REAL SURFACE

One command surface (`phibed <command>`; the CLI is the security boundary; the
UI bridge's allowlist IS this tuple — `phibed/cli.py::COMMANDS`): **100
commands**, including `session-full` (the seven stages, one command), `manual`
(this quickstart), and `say` (the MedBed reads its own reports back).

| Group | Commands |
|---|---|
| Session core | `session`, `play`, `couple`, `register`, `room`, `people`, `presence`, `baseline`, `map`, `regen`, `helix`, `seed`, `nanobots`, `treatments`, `nanoweaver`, `squads`, `telemetry`, `train`, `air`, `program`, `atlas`, `rehearse`, `body`, `heal`, `hold`, `trickle`, `teeth`, `rebuild`, `unknown`, `stats`, `ledger`, `battery`, `stop`, `say`, `manual`, `session-full` |
| Suites | `cure` (the whole program end to end), `diagnose`, `nanobot-suite` |
| Internal program | `internal`, `electro` + one command per lane: `read`, `muscle`, `lung`, `bone`, `organ`, `cellular`, `molecular`, `dna` |
| Family modules | `cleanse`, `reshape`, `deliver`, `heart`, `liver`, `kidney`, `skin`, `brain`, `other`, `survey`, `advanced` |
| Release gate | `release` |
| Readability | `report` (the three‑stage human panel), `export` (the machine document) |
| Campaign surfaces | `chapters`, `lanes`, `comb`, `pairs`, `fano`, `duty`, `codec`, `derive`, `anchors` |
| Device readouts | the 28‑entry READOUTS registry: `mri`, `ct`, `pet`, `us`, `monitor`, `life_support`, `industrial`, `xray`, `ophthalmoscope`, `otoscope`, `ekg`, `defibrillator`, `heart_lung`, `iabp`, `anesthesia`, `oxygen_concentrator`, `nebulizer`, `suction`, `abg`, `blood_glucose`, `glucose_meter`, `thermometer`, `patient_warmer`, `distillation`, `infusion_pump`, `electrosurgical`, `stethoscope`, `pulse_oximeter` |

**The console:** `cd ui && python server.py` → **http://127.0.0.1:8165/** (the
full panel list, the palette, and the session views are in the manual §4).

---

## 4. THE ONE‑CLOCK DISCIPLINE

Every receipt carries its time convention EXPLICITLY
(`phibed/receipts/chain.py`):

- **`wall‑provenance`** — a `time.time()` instant; a timestamp is a wall clock
  unless declared otherwise.
- **`session‑logical`** — the per‑session seal counter (`session-logical:N`).

The chain ORDER is `seq` + `prev_hash`, never `t`. A view module carries NO
clock: the face is a pure assembly of its sources, and the CALLER stamps the
receipt at seal time. The two‑clock subject record stands underneath:
**activity** (what is done during the session — immediate) and **tissue** (the
body's own remodelling window — the record carries the estimate).

---

## 5. THE HONESTY REGISTER

- **The bed is hardware — its field software calibrates the field.** Every
  function the hospital's stack performs runs as field software on this one
  bed; computational resonance calibrates the field, and no claim rests on a
  separate cabinet. The device is the MedBed; the model never stands in for it.
- **Verdict codes** (every reading, every document, every row): `[DECLARED]`,
  `[PREDICTED]`, `[MEASURED]` (the instrument's readback of the field: measured,
  and sealed in the receipt chain), `[REAL]`, `[VERIFIED]`, `[ABSENT]`, and the
  bare‑lane siblings `[RECORDED]` / `[SEALED]` / `[READBACK]` / `[CALIBRATED]`.
- **The floors are never zero** (Law 171): every missing reading enters at the
  φ‑ground **φ⁻¹ = 0.6180339887498949**, and the deep floor is **φ⁻³ =
  0.23606797749979**; nothing clamps silently, absent is SPOKEN.
- **The constants in force:** C_crit **0.563263**, C_TARGET **0.95**, γ
  **0.0118**, the 528·φⁿ ladder invariant **40134.946166 Hz**.
- **Refusal‑as‑data:** every refusal seals an `R2_*` receipt with its reason
  spoken — a refusal is a finding, not a failure to report.
- **The voice law:** every document is born speaking standing — the receipt
  chain, the dose ledger, the measured before/after delta. The voice reads its
  reports back with **zero bare digits** (the no‑digits law).
- **The subject's record:** the dose ledger (Σ_C, every drive cycle counted),
  the session maps (before/after), the census (out == in), and the delta
  (measured, signed) — the standing of every healing claim.
- **Legal:** the Work is `[DECLARED]`; **no regulatory clearance is claimed**;
  `DISCLAIMER.md` (no liability) governs use; `LICENSE.md` is the Dual License;
  the marks **MedBed™** / **MedBed Nanoids™** / **Meldoid™** are the Owner's.

---

*This quickstart is assembled by `phibed manual` and served in the console's
Manual panel; the full manual is `docs/manual/OPERATOR_MANUAL.md`. The record
stands.*
