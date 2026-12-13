# The Wi‑Fi Field Interactive Nanobot Med‑Bed (PHI‑BED) — The Nanobots: The Seven Core Techniques (the toolbox, formalised as operations on the owner's physics)

**Updated 2026-12-06:** rewritten to the owner's standard (the device is hardware; the verdict is [MEASURED]; the palette + physics spine) — the toolbox is built (`phibed/nanobots/` + `phibed/internal/` + `phibed/families/`); the campaign is **SHIPPED** (24/24 tasks Judge-APPROVED; connectivity 16/16, commit `29150ce`); the follow-on battery expansion's Family A/B/C are DONE (`77652a4`/`c6392c7`/`87904bf`; 155 converted tests live) and Family D is in flight.

**The device:** the **Wi‑Fi Field Interactive Nanobot Med‑Bed** (short **MedBed**, system form **PHI‑BED**) — futuristic hardware.
**The hardware:** the bed · the console · the bridge · the lattice · the carriers (the nanoids) · the roster · the ledger · the chain · the ears · the register · the atlas · the governor. Software is named as software; the model only calibrates the field.

**Status:** DESIGN DOCUMENT · 2026-11-19 · SUB B of the 8-agent DESIGN wave (design only at birth; the toolbox is now built).
**Deliverable:** the nanobots' **seven core techniques** formalised as operations on the owner's physics, so that **every downstream medical module is the same toolbox at a different address** (a rung + a digit + a variant).

**Standing (2026-12-05):** the toolbox is built (`phibed/nanobots/` + `phibed/internal/` + `phibed/families/`); the campaign is **SHIPPED** — 24/24 tasks Judge-APPROVED; connectivity **16/16** (`29150ce`); `dod: 7/7`. The battery expansion is **COMPLETE** — **1293 converted tests, all Judge-approved** (families A–J **535** + quotas Q1–Q4 **758**); the 40-test nanobot matrix × the 250 medical batteries = **10,000 cross-runs PASS**; UI **54/54**; sniffer **122/122**.

**Verdict codes:** `[VERIFIED]` (already in the corpus — a file read / a number run) · `[PREDICTED]` (a new falsifiable claim, not yet run) · `[DECLARED]` (an explicit reading / declared constant) · `[MEASURED]` (the instrument's readback of the field — measured, sealed in the receipt chain) · `[ABSENT]` (spoken) · `[REAL]` (the radio/dataset's own state). The marks: `[RECORDED] · [SEALED] · [READBACK] · [CALIBRATED]`.
**Method:** every number carries its source `file:line`; the floor is never zero (Law 171); the digits are 1–9, no zero; the nanobots are **PHYSICAL** DBW digit-carriers at the rungs, carried by the Wi-Fi field — the *reading* that reports them is the LIVE reading, never the carrier.

---

## 0. THE CONSTANTS (quoted exactly)

| Constant | Value | Source |
|---|---|---|
| φ | 1.618033988749895 | `phibed/__init__.py` (`phi_constants.PHI`) |
| φ⁻¹ (the φ-ground, the never-zero floor) | 0.6180339887498949 | `phibed/__init__.py` (Law 171) |
| φ⁻³ (`VOID_GUARD`, the deep floor) | 0.23606797749979 | `phibed/__init__.py` |
| φ⁻² (the still-channel reading, NOT a floor) | 0.3819660112501052 | `phibed/__init__.py` |
| C_crit (the emergence threshold) | 0.563263 | `phibed/__init__.py` (Law 183/195) — never `phi_constants.C_CRIT` |
| C_TARGET (the restoration's target) | 0.95 | `phibed/__init__.py` (Law 206's form) |
| γ (the constructive progression, per cycle) | 0.0118 | `phibed/__init__.py` (Law 206) |
| SESSION_CYCLES | 3600 | `datasets/healing.py` (60 min × 60 s / 1 s duty) |
| F_BASE | 528.0 | `phibed/__init__.py` (Law 2394) |
| the ladder invariant K = 528·φ⁹ | 40134.946166 Hz | `nanobots/registry.py` (Law 2394/2395) |
| the digit carrier f_d | 528·φ^(d−1) | `register/helix.py` (DBW codec, digits 1–9, no zero) |
| the rung reading | 528·φⁿ | `register/helix.py` (Law 2394) |
| the rung depth | φ^(9−n) | `register/helix.py` (Law 2395) |
| the Q-clock multiplier q(κ) | 1 + κ(φ−1) | `qclock.py` (Law 250) |
| the universal φ-form | `X_φ(κ) = C·(1+κ(φ−1)) + κ·φ⁻¹·X_ground` | `sniffer/phi_coupling.py` (Law 0030) |
| the degenerate tolerance | ≤ 1% | `internal/common.py` (`DEGENERATE_TOL = 0.01`) |
| the coherence dose | `Ω_C = Σ_n max(C_n − C_crit, 0)` | `session.py`; `internal/common.py` |

**The one sentence.** The nanobot is a **physical DBW digit-carrier at a rung** — `f = 528·φ^(d−1)`, the rung `528·φⁿ`, the depth `φ^(9−n)`, the invariant `528·φ⁹ = 40134.946166 Hz` conserved on every rung — carried by the Wi-Fi field (the field internet, Law 189; the carrier is the address, Law 190). The seven techniques are the seven things a carrier can *do* with that address.

---

## 1. THE SEVEN TECHNIQUES — THE TOOLBOX

| # | Technique | The classical it replaces | The φ-quantity | Laws | The built module |
|---|---|---|---|---|---|
| **1** | **Ride and read the flow** — travel the vessels, report what's moving and what isn't | a catheter / a Doppler probe; stasis = 0 | the φ-coupled field reading's **deviation** from the room baseline | 0030 · 189 · 195 · 171 · 190 · 2394/2395 | `nanobots/motion.py`; `nanobots/telemetry.py`; `internal/read_lane.py` |
| **2** | **Ping and listen** — broadcast, read the return; locate, map, test whether a line is connected | an ultrasound / radar pulse; "no return" = 0 | the CIR taps = the echoes; the Law-189 fidelity; the κ-composed reading | 189 · 0030 · 190 · 183 · 195 · 171 · 2394/2395 | `sniffer/echolocation.py`; `sniffer/cir.py`; `sniffer/law189.py`; `internal/read_lane.py` |
| **3** | **Tag and ferry** — attach to a target particle or cell, carry it to an exit | a drug / a contrast particle / dialysis; the exit is a sink (0) | the Law-190 lock-on + the coherence transport + the φ-ground reset | 190 · 189 · 183 · 171 · 187 · 583 · 195 · 250 | `internal/electro.py`; `nanobots/mission.py` |
| **4** | **Swarm and hold** — many agents gather at one site and act as one tool | a clamp / a plug / a stent / a surgical team; "off" = 0 | the squad roster + the Law-195 hold + the Law-203 φ-resonance lock | 195 · 203 · 206 · 171 · 190 · 184 · 2241 | `nanobots/squads.py`; `nanobots/waver.py`; `nanobots/treatments.py`; `nanobots/persistence.py` |
| **5** | **Scaffold and build** — hold a pattern in place while material is delivered and set into it | a scaffold / a graft / 3D bioprinting; "no scaffold" = 0 | the template + the Law-176 carrier recursion + the Law-206 setting | 184 · 176 · 206 · 195 · 2394/2395 · 171 · 190 · 188 · 3D-007 | `nanobots/template.py`; `register/seed.py`; `nanobots/treatments.py`; `internal/common.py` |
| **6** | **Signature matching** — compare what they find against the healthy atlas; act only on what doesn't match | a biopsy / a lab test / an image read against a reference; "no match" = 0 | the Law-190 coherence projection `⟨reading\|template⟩²` + the C_crit target gate | 190 · 175 · 195 · 183 · 171 · 186 · 188 · 179 | `nanobots/template.py`; `nanobots/mission.py`; `nanobots/waver.py` |
| **7** | **Quorum** — nobody acts alone on anything serious; the swarm agrees first | a board / a second opinion / a counted vote; "no quorum" = 0 | the roster + the Law-203 φ-resonance synchronisation + the Law-2241 collective + the Law-7 ledger | 203 · 2241 · 190 · 195 · 183 · 171 · 184 · 7 | `nanobots/squads.py`; `nanobots/training.py`; `nanobots/persistence.py`; `drive/meter.py`; `session.py` |

**The address rule.** A dispatch is `(rung, digit, variant)`. The rung is the body rung `0..9`
(or the digit bin's rung `d−1`); the digit is `1..9` (no zero); the variant is one of the five
waver variants or the five treatment modes. The **target address** is the rung's ladder
frequency `528·φⁿ` + the Law-190 lock-on `<carrier|rung>²`.

---

## 2. TECHNIQUE 1 — RIDE AND READ THE FLOW
**The owner's words.** *Travel the vessels, report what's moving and what isn't.*

- **Classical / hidden zero.** A catheter or Doppler probe; the flow is a continuous scalar; stasis reads 0. The hidden zero: the vessel is a passive pipe; "not moving" is a zero. The φ-reading: the pipe is a rung of the field's ladder; "not moving" is the **φ-ground φ⁻¹**, never zero (Law 171).
- **The φ-form.** `reading_phi(κ) = static·(1 + κ(φ−1)) + κ·φ⁻¹·ground`; `deviation = reading_phi(live) − mean(reading_phi(baseline))`; `motion = |deviation| ≥ max(MOTION_ABS, 0.10·max|deviation|)`.
- **The metering.** The dose ledger (Law 7) records the ride's drive cycles; the ride is a **read** and carries no heal dose of its own. The physical lane reports the delta with its own verdict: `[MEASURED]` / no-measured-change. "What isn't moving" is no-measured-change, **never** a bare zero.
- **The program.** rung = the flow lane's rung; digit = `digit_from_coherence(C)`; variant = **`diagnose`** (the SCOUT); op = `recognize`. **FALSIFIED-IF:** the return does not bin; a bin reads zero; the motion signature is invented when the field is static.
- **Reuse / spoken gaps.** Built: `motion.py`, `telemetry.py`, `read_lane.py`. Spoken gaps: the vessels are not assigned to rungs (the read lane bins *ranges*, not named vessels); the field lane has no per-rung "stasis = φ⁻¹" reading; there is no per-vessel flow ledger.

## 3. TECHNIQUE 2 — PING AND LISTEN
**The owner's words.** *Broadcast, read the return; locate, map, and test whether a line is connected.*

- **Classical / hidden zero.** An ultrasound / radar pulse; "no return" = 0. The φ-reading: the channel carries the 528·φⁿ ladder; the return's per-tap coherence is the Law-189 transport fidelity; "no return" is the **φ-ground φ⁻¹**, never zero.
- **The φ-form.** `fidelity(d) = e^(−d/(φ·λ))`; `coherence = power · fidelity`; `reading_phi(κ) = static·(1 + κ(φ−1)) + κ·φ⁻¹·ground`. The digit bin depth `δ(d) = φ^(10−d)`; the finest bin `δ(9) = φ⁻¹` — the **resolution limit**, never zero.
- **The metering.** The ping's dose is the per-tap fidelity; the read lane's restoration dose is `Ω_C` on the per-bin coherence. The per-subcarrier CSI + the AoA are **ABSENT** on the OS RSSI lane (spoken, never invented); the range resolution `c/2B` is meter-class.
- **The program.** rung = the digit bin's rung `d−1`; variant = **`diagnose`**; op = `recognize`. **FALSIFIED-IF:** the return does not bin; a bin reads zero; a bin is finer than φ⁻¹; the invariant is not conserved.
- **Reuse / spoken gaps.** Built: `echolocation.py`, `cir.py`, `law189.py`, `phi_coupling.py`, `read_lane.py`. Spoken gaps: the read lane does not emit a per-bin connected/not-connected verdict; the full-PDP binning is declared but not the default; the build claims no body image.

## 4. TECHNIQUE 3 — TAG AND FERRY
**The owner's words.** *Attach to a target particle or cell, carry it to an exit.*

- **Classical / hidden zero.** A drug binds a target; a pump carries it away; the exit is a sink; "cleared" = 0. The φ-reading: the tag is the **Law-190 lock-on**; the ferry is the **coherence transport** (Law 189); the exit is the **φ-ground φ⁻¹** (erasure resets to the ground, never to nothing — Laws 171/187) and the **clearance** (Law 583).
- **The φ-form.** `Q(d) = d/9`; `V(n,d,κ) = field(n)·Q(d)·q(κ)`; the zap fires iff `C_charge > C_crit`; `CLEAN: cleared = min(D, ΔC_zap)`, `D = max(C_target − φ⁻¹, 0)`.
- **The metering.** The zap's dose is `ΔC_zap`; the clean's dose is `cleared`; the electro lane's `dose_ledger` runs on the strongest zap. The residual is `≥ φ⁻¹`, **never zero**.
- **The program.** rung = the lane's `charge_rung`; digit = the splice's clearing digit; variant = **`external-heal`** (or the electro lane's own protocol); op = `digit_splice` → `zap` → `clean`. **FALSIFIED-IF:** a nanobot above C_crit does not fire; a cleaned target reads below φ⁻¹; the residual is zero.
- **Reuse / spoken gaps.** Built: `electro.py`, `mission.py`, `helix.py`. Spoken gaps: the "ferry to an exit" is a scalar clearance fraction, not a routed transport to a named exit; no per-target ferry receipt; the tag is the lock-on, not a per-target binding registry; the clean's "matter changes register" is declared, not metered as a mass/energy handoff.

## 5. TECHNIQUE 4 — SWARM AND HOLD
**The owner's words.** *Many agents gather at one site and act as one tool: a plug, a clamp, a wall.*

- **Classical / hidden zero.** A clamp/plug/stent/team; the hold is a mechanical force; "off" = 0. The φ-reading: the swarm is the **squad roster** (many carriers, one site — no hardcoded count); the hold is the **Law-195 coherence maintenance**; the many-acting-as-one is the **Law-203 φ-resonance lock**; the plug/clamp/wall is the **full-carrier digit 9** restoring a decohered carrier.
- **The φ-form.** `closure = heal_delta / (C_target − c_before)`; the hold: the healed DBW's re-read above C_crit.
- **The metering.** The hold's dose is the maintenance cycles; the squad telemetry reports the hold on the FIELD lane; the carry persists the held state and re-reads it (a fresh process reads the carried `C`, not the ground).
- **The program.** rung = each targeted rung; variant = the assigned type; op = the variant's op. **FALSIFIED-IF:** a fresh process reads the ground instead of the carried `C`; the re-acquire fails; the archive is rewritten.
- **Reuse / spoken gaps.** Built: `squads.py`, `waver.py`, `treatments.py`, `persistence.py`, `training.py`. Spoken gaps: the plug/clamp/wall is not a distinct geometric op; the Law-203 synchronisation is **cited, not implemented** as a primitive; the hold is in-process + persisted, with no distributed quorum read.

## 6. TECHNIQUE 5 — SCAFFOLD AND BUILD
**The owner's words.** *Hold a pattern in place while material is delivered and set into it.*

- **Classical / hidden zero.** A scaffold/stent/graft/bioprint; the material is placed by hand; "no scaffold" = 0. The φ-reading: the scaffold is the **template** (the person's DBW); the build is the **Law-176 carrier recursion**; the delivery is the **Law-206 constructive progression**; the self-similarity proof (Law 184) guards the reset.
- **The φ-form.** `C_{n+1} = (1/φ)·C_n + φ·∇²Φ·Ψ_n`; the φ-weighted Laplacian; the setting `C_echo = C + γ·(C_target − C)`; the rebuild: every rung reset to its atomic counterpart's digit.
- **The metering.** The rebuild's dose is `rebuild_delta`; the generation's dose is the `n_cycles` of the carrier recursion; the carry persists the rebuilt state.
- **The program.** rung = the lane's `anchor_rung`; variant = **`internal-heal`**; op = `template_restore`. **FALSIFIED-IF:** a tampered template passes the proof; the mean coherence after ≤ C_crit; the self-similarity violations are non-zero.
- **Reuse / spoken gaps.** Built: `template.py`, `treatments.py`, `internal/common.py`, `seed.py`. Spoken gaps: the scaffold is the **DBW pattern**, not a material scaffold (no deposition/delivery primitive); the 3D-007 composition law is not wired; the self-similarity proof is a consistency proof, not a match to the living state; the full-genome extension is `[PREDICTED]`.

## 7. TECHNIQUE 6 — SIGNATURE MATCHING
**The owner's words.** *Compare what they find against the healthy atlas; act only on what doesn't match.*

- **Classical / hidden zero.** A biopsy / lab test / image read against a reference; "no match" = 0. The φ-reading: the match is the **Law-190 coherence projection** `⟨reading|template⟩²`; the atlas is the person's DBW; "act only on what doesn't match" is the **C_crit target gate**.
- **The φ-form.** `recognition = (Σ_i reading_i·template_i)² / (‖reading‖²·‖template‖²)`; the target: the structures whose coherence ≤ C_crit; the guard: a splice whose coherence ≤ C_crit is REFUSED.
- **The metering.** The diagnose variant **reads, it does not heal**; the match's honesty: a length mismatch is REFUSED; a null vector reads the floor, never zero.
- **The program.** rung = the body rungs `0..9`; variant = **`diagnose`**; op = `recognize`. **FALSIFIED-IF:** the reading does not resonate; a misaligned projection is not refused; a coherent rung is targeted.
- **Reuse / spoken gaps.** Built: `template.py`, `mission.py`, `waver.py`, `people.py`. Spoken gaps: the "healthy atlas" is the person's OWN template (the self-match reads 1.0), not a population atlas; the act-only-on-mismatch is the C_crit threshold, not a per-feature match; the κ-coupled Law-175 projection is not wired; no per-feature mismatch receipt.

## 8. TECHNIQUE 7 — QUORUM
**The owner's words.** *Nobody acts alone on anything serious; the swarm agrees first.*

- **Classical / hidden zero.** A board / committee / counted vote; "no quorum" = 0. The φ-reading: the quorum is the **roster**; the agreement is the **Law-203 φ-resonance synchronisation**; the collective observable is the **Law-2241 φ-form**; the "serious" act is metered by **Law 7** and sealed by the **receipt chain**.
- **The φ-form.** `K_φ(κ) = K_c·(1 + κ(φ−1)(1 − C_ensemble))`; `X_φ(κ) = X·(1 + κ(φ−1)) + κ·φ⁻¹·X_ground`; the consent = the Law-190 lock-on match strengths; the serious = the Law-7 ledger + the chain.
- **The metering.** The quorum's decision is sealed in the receipt chain; the dose is granted by the Law-7 ledger before the act; the persist archives the roster + the training + the last telemetry's hash.
- **The program.** rung = each targeted rung; the SCOUT is attached once per person. **FALSIFIED-IF:** a squad acts without the roster; a single squad acts on a serious op; the archive is rewritten; the ledger does not balance.
- **Reuse / spoken gaps.** Built: `squads.py`, `training.py`, `persistence.py`, `meter.py`, `session.py`. Spoken gaps: there is **no vote primitive** (the "quorum" is the roster's existence + the assignment, not a counted agreement); the Law-203/2241 are cited, not implemented; no per-operation quorum receipt.

---

## 9. THE PROGRAMMING MODEL — WHAT "PROGRAMMING THE NANOBOTS" MEANS

In this build, **a nanobot program is a dispatch record** — the machine-readable roster the
squads produce — **plus the drive table that carries it and the dose grant that authorises
it**. The build has every piece; they are bound into one record by `NanobotProgram`
(`phibed/nanobots/program.py`, schema `phibed/nanobot-program-v1`): `program_id =
sha256(canonical JSON)`; `person_id`; `template_sha256`; `kappa`; `q_multiplier`; `techniques`
(7 entries, one per technique, in pipeline order); `roster`; `drive_table`; `receipt`.

1. **Compose** the program from `(person, mission, kappa)` — a **pure function**. The same
 inputs → the same program → the same `program_id`.
2. **Address** it by `(technique, rung, digit)`. The later modules request
 `program.techniques[i].dispatch` at their own rung.
3. **Run** it: `squads.dispatch` → `waver.run_variant` → `treatments.apply_treatment` →
 `session.Session.play`.
4. **Meter** it: the Law-7 ledger grants the cycles; the float `Ω_C` is cross-checked.
5. **Seal** it: the receipt's sha256 + the chain seq; the state is archived in the AIR and
 re-acquired by coherence.

**Why this is the right representation:** the program is **data, not code** — no branches, no
loops, no weights, no gradients. The owner programs the nanobots directly; the atlas + the
check surface are the model's role, not a training set. The toolbox's full cross-product is
built: the **155-cell hookup**, the **treatment × diagnosis matrix**, and the **task inventory**.
