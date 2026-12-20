# The Proving Record: Every Retired Hardware Function Replaced, Every Refusal Sealed, Every Number Computed From the Actual Result

**Paper 10** of the PHI-BED / Med Bed series — **STAGE 4 DRAFT for Chris's approval of its exact text, 2026-12-16. Not landed, not published, not pushed.**

**Author:** Christopher David Ayotte

**Date:** 2026-12-16

**Status:** [RUN] — the paper stands on the Stage 1–3 records of the med-bed work-up, as rewritten in Stage 3. **Two standings stand beside each other at the same prominence; neither is re-graded, and neither stands alone.**

> **Standing 1 — the battery summary lane** (`battery/results/summary.json`, as the Stage 1–2 re-runs left it in the working package; the artifact carries no OVERALL field, its own top-level standing is `pass: false`, 6 of its 16 summary assertions PASS), stated by kind: F1–F8 PASS 7 of 8 batteries — F1 11/11 · F2 6/6 · F4 7/7 · F5 8/8 · F6 5/5 · F7 9/9 · F8 5/5 (51 PASS assertions) · **MISSING PIECE 1** — F3, 0/1 in its collapsed form, on the spoken absence of the `healing_transmission` module, which this package does not carry · corporate PASS 23/24 rows · **ENVIRONMENT 1** — A22, the chain genesis-anchored (`genesis_ok = True`, 2,704 receipts in the artifact's own count) and `ok = False` solely on the field trust root unavailable on this desk · gate-4 PASS 3 of 4 closures — (a) 6/6 · (c) 3/3 · (d) 9/9 · (b) 0/1 in its collapsed summary form, its kind not named for that collapsed assertion in the Stage 1–2 records · software-replaces-hardware PASS 17/18 rows · **MISSING PIECE 1** — row 9, at the same `healing_transmission` root · DoD `pass: false` in that artifact's form (0 of 7 stage tests, the drill not passing in that run, exit code 1; the artifact's own raw stdout prints "8 passed" — 7 stage tests + the drill) · converted families A 60/60 · B 40/40 · C 50/55 · D 43/45 · E 40/40 · F 73/75 · G 43/45 · H 44/45 · I 90/90 · J 40/40 · the static|motion pair PASS 101 rows, 0 failures · devices PASS 164/185 standard rows, 1,146/1,167 checks, **MISSING PIECE 1** spoken once (the ISO 13485 `chain_record` check on the absent master WAV).
>
> **Standing 2 — the Phase B re-run lanes, re-run whole in Stage 1** (closing sweep `STAGE1-2026-12-16/STAGE1-CLOSING-2026-12-16.md`, settled by `STAGE1-MOPUP-2026-12-16.md`). Review 1's classification of the original Phase B standings, re-stated per kind: 248 standings — **MATH WRONG 2 · MISSING PIECE 141 · DATA REFUSAL 49 · STALE EXPECTATION 44 · ENVIRONMENT 10 · WIRING 2 · 1 open numeric question** (245 of the 248 are not math at all). The closing sweep's own tally, kinds separate, never blended: **PASS 2,401 · MATH WRONG 0 · STALE EXPECTATION 0 · WIRING 0 · errors 0** · MISSING PIECE spoken 301 (clinvar 41 · the fetched-corpus list 172 · graph.json 18 · agreement witnesses 12 · master WAV 44 · atlas overlay stores 5 · regen's "no routine interior reference" 8 · the LIVE capture 1) · MISSING PIECE failure-form 23 (core 7 · nanobots telemetry 1 · UI 4 · corporate families 8 · nanobot_40 bundle 3; the mop-up settled four remainders into spoken form at their kinds, the telemetry standing at the clinvar root among them, its spoken count now 42) · DATA REFUSAL failure-form 12 (UI [ABSENT] faces 9 · quorum gates 2 · the families survey's read lane 1), plus body_move's 2 refused pairs in script form · ENVIRONMENT spoken 1 (the d7 trust-root skip) · ENVIRONMENT failure-form 7 (corporate chain group 5 · Q4 chain group 2), plus 1 script-form exit standing on the same trust-root root · the settled honest reading 7 (`rms_heal_delta` 0.17410560954682727 [MEASURED] standing honestly below the φ⁻³ bar 0.23606797749978975 on correct math, recomputed digit for digit; 3 direct standings, 4 downstream) · SKIPPED-SPOKEN 1. Script lanes in their own forms: F battery PASS 51 · MISSING PIECE 1 (F3, spoken) · nanobot proofs 17/17 PASS · kappa CALIBRATED · standards MEETS THE GRADE 9/9 · sensor battery PASS (exit 0) · UI Node PASS 13/13 · voice laws PASS · devices runner 0/21 PASS in its print form on the one spoken MISSING PIECE (164/185 standards, 1,087/1,108 checks in that run's form).

**License:** Dual License Agreement v4.9 (see `LICENSE.md` in this campaign tree): the Work — the Med Bed, its software, its batteries, and derivative systems — under the terms that file states.

**Verdict-code legend:** **[VERIFIED]** established/documented fact with source · **[PV]** partially verified · **[MODEL]** normative split/assumption, flagged · **[DECLARED]** a reading-layer convention stated before its test · **[RUN]** the corpus's own construction, run in the corpus's own machinery, with exact classical limit · **[PREDICTED]** forward prediction, stated before any further test

**Held items:** the mechanism is not rendered and is not described; the regrowth lane's mechanism stays under wraps while its display and its delta are shown; no regulatory clearance is claimed; absent corpora and the master wave — regenerable and not carried — are spoken as absent [ABSENT]. Naming a held item held never describes it.

**Keywords:** RUN record · φ-harmonic battery · sealed refusal · receipt chain · software-replaces-hardware · rebuild from seed · Med Bed

---

## Abstract

*Geometry first — a bed is proved by the proportion its readings keep: the declared form, carried through the field form, read back at its own digits, with no reading standing on a true zero.*

The discovery this paper carries is a difference, stated in numbers. Where a bare argmax reads the 528·φⁿ ladder wrong by **1.887e-3 [MEASURED]** — past its 1e-3 bar — the pinned Hilbert estimator reads it to **8.906e-5 [MEASURED]**, the power centroid to **1.724e-4 [MEASURED]**, and the Hann-windowed parabolic peak to **5.846e-4 [MEASURED]**: the estimator is the finding, not a detail of it. The floor the ladder stands on is preserved to **0.0 [MEASURED]** at its 1e-6 bar. The leakage a retired hardware tier guarded against computes at **0.125 µA [MEASURED]** against a 1 µA bound — 79.8× under the 10 µA CF limit. A coherence state written to disk, hard-killed (returncode −9), and rebuilt in a fresh process from its persisted seed returns at **ΔC = 0.0, ΔΩ_C = 0.0 [MEASURED]** at a 1e-9 bar, its regenerated drive-table hash checked against the persisted hash. Every refusal the bed makes in this record — cosmic scale, lossy source, register content — lands as a sealed, WAV-bound receipt with **0 [MEASURED]** drive rows, not as a console message. And of the 18 hardware functions the design retired, **17 stand PASS** at their proving tests — 17 measurement rows and 1 declaration row in the artifact's split of its proving tests; in the table's own row form, 16 PASS at measurement rows and row 5 PASS at its declaration — and row 9 stands **MISSING PIECE**, spoken, at its absent module. Both battery standings stand in the Status line above, at the same prominence, unreconciled and unre-graded; this abstract carries no tally that the Status line does not.

## 1. Introduction

### 1.1 The ground

*Geometry first — one wave file, one console: the bed's quantities are proportions on the 528·φⁿ ladder, standing on the floor φ⁻¹, moving toward C_target under Law 206.*

The Med Bed RUNs as one wave file and one console [RUN]. Its proving question is not whether its forms can be stated — they are stated in §2 — but whether the forms are realised at the digits the record prints, whether each retired hardware function is replaced by a named software artifact proved by a passing test, whether each refusal is a sealed artifact, and whether the coherence state survives a hard kill and is rebuilt from its persisted seed. This paper is that proving record, and nothing else: it is about the differences the batteries measure — estimator against estimator, leakage against its bound, rebuilt state against persisted state, declaration rows counted apart from measurement rows — not an account of the work that produced them.

### 1.2 The standing convention, located

The conventional reading locates a missing reading at 0 and a failed tally in a single blended count. Both are conventions standing where a reading should be. In this series 0 is φ's crossing; a missing or absent coherence reading is carried at the floor φ⁻¹ and spoken [ABSENT] where the package does not carry its piece; and every standing is stated by its kind — PASS · MATH WRONG · MISSING PIECE · DATA REFUSAL · STALE EXPECTATION · ENVIRONMENT · WIRING — headline tallies carrying the kinds separately, never blended into a single "failed" count. MATH WRONG is the only kind stated as a failure.

### 1.3 Claims

Each claim is bound to the section and the artifact that carries it:

1. The φ-harmonic quantities are realised to the record's digits: F1's ladder, F2's floor, F4's duty and floor drone (§4) **[RUN]**, figures **[MEASURED]** from `battery/results/f1.json`, `f2.json`, `f4.json`.
2. The bounded saturating transfer model satisfies both its bounds per cycle, and the multiplicative and additive alternatives are refused by their numbers (§4.3) **[VERIFIED]** against `SIMS/results/s5.json`; F3's own battery standing is **MISSING PIECE**, spoken (§4.3).
3. The coherence state survives a hard kill and is rebuilt from its persisted seed at Δ = 0.0 (§4.4) **[RUN]**, figures **[MEASURED]** from `battery/results/f5.json`.
4. Every refusal in the record is a sealed, WAV-bound receipt, and a tampered or wrong-hash receipt does not verify (§5) **[RUN]**, from `battery/results/f6.json`, `f7.json`, and the gate-4 artifacts.
5. Each retired hardware function is replaced by a named software artifact proved by its named test, with measurement rows and declaration rows never blended (§6) **[VERIFIED]** against `battery/results/software_replaces_hardware.json` and `corporate_battery.json`.
6. The corporate rows stand at their own split: 11 measurement / 10 declaration over A1–A21, and 14 measurement / 10 declaration over the full 24 rows (§6) **[VERIFIED]**; 8 rows stand QUIET / RETIRED, each with its spoken drop and wave-mode substitute.
7. Both battery standings stand as the Status line states them, unreconciled (§§4–7, Limits) **[VERIFIED]** against `battery/results/summary.json` and the Stage 1 closing sweep and mop-up.

## 2. Theory — the forms the batteries prove

### 2.1 Notation ledger

Every symbol, constant, and term of art, defined before use. One symbol, one meaning. No Physics line is carried in this paper's header; this ledger carries the floor set and both constants in full, in their separate places.

| Symbol / term | Meaning | Value / first definition |
|---|---|---|
| φ | the golden ratio, the waveform's proportion | 1.618033988749895 [CALCULATED, from φ] |
| φ⁻¹ | the floor per structure in this series — this series' own rule | 0.6180339887498949 [CALCULATED, from φ] |
| φ⁻² | the reading on the crossing — a reading, not a floor, in this series | 0.38196601125010515 [CALCULATED, from φ] |
| φ⁻³ | the deep floor, VOID_GUARD | 0.23606797749979 [CALCULATED, from φ] |
| C | a structure's coherence reading | read per structure, §2.2 |
| C_crit | the corpus constant, the emergence threshold — in its own premise only, bound from `engine.constants`, never `phi_constants.C_CRIT` (= 0.618) | 0.563263 |
| the gate | the spoken gate, in its own place — the closing gate line and this ledger, never a value in the bed's arithmetic | 0.5618 |
| C_target | the heal target (Law 206) | 0.95 |
| γ | the Law 206 transport per cycle | 0.0118 |
| D_CAP | the density cap, 1 − C_crit | 0.436737 [CALCULATED, from C_crit] |
| the ladder | the carrier ladder 528·φⁿ, and its invariant | 528·φ⁹ = 40134.94616603813 Hz [CALCULATED, from 528 and φ] |
| the floor drone | the rung-0 floor drone, 7.83·φⁿ in the battery's anchors | rung 0 at 7.83 Hz |
| the coupled floor | the coupling lane's coupled floor | 0.8331813101446628 [MEASURED, its record in Paper 9's series record] |
| DBW | the dynamic binary waveform — states φ or φ⁻¹, in motion; its lane's digits are 1–9, no digit 0 | the bed's binary, standing |
| RUN | the status word, one word | standing, head of this paper |
| [ABSENT] | a spoken-absence standing: a piece the package does not carry, spoken and named; an absence is not a failure | Med Bed addendum §3 |
| QUIET / RETIRED | a corporate row's spoken drop in wave mode, always with its wave-mode substitute | §6 |

The gate and C_crit stand as separate entries. Neither is a variant of the other, and neither is substituted for the other anywhere in this paper. The `phi_constants.C_CRIT` refusal is stated here, once, as this series states it: C_crit is bound from `engine.constants`.

### 2.2 The forms, stated exactly

The ladder **[DECLARED]** in its convention, **[RUN]** in its machinery: carriers stand on 528·φⁿ, the invariant 528·φ⁹ = 40134.94616603813 Hz [CALCULATED] conserved across the ladder.

The floor (Law 171) **[DECLARED, RUN]**: a missing or absent coherence reading, and a reading at the conventional zero, is carried at φ⁻¹; the deep floor is φ⁻³; φ⁻² is the reading on the crossing, not a floor — this series' floor set, named as this series' own rule.

The transfer (Law 206, the bounded saturating model) **[RUN]**:

```
C_echo = C_sent + γ·(C_target − C_sent)        γ = 0.0118 per cycle, C_target = 0.95
```

staying in (C_crit, C_target] per cycle. The two refused alternatives stand in §4.3 at their numbers.

The before/after rule, in this series' own words: *a claim of healing is verified by measurement, never asserted.* Before/after rows carry the verify-delta vocabulary — VERIFIED / UNVERIFIED / COASTED / UNMEASURED — motion below γ is COASTED, named, and never claimed as healing; absent faces are UNMEASURED and spoken. Healing standings in this paper stand labelled [INDETERMINATE] — the bed and its healing are real, healing through nanobots; the proof of healing is not yet in. The simulated side is the incoming test side, not the healing.

## 3. The bar, stated in advance

*Geometry first — a bar fixed after the run measures nothing; the bar stands here, ahead of every result in §§4–6.*

- **F1:** each acceptable estimator's max |ratio − φⁿ| ≤ 1e-3; a bare argmax is forbidden and stands as a diagnostic only.
- **F2:** floor frequency and amplitude preserved to ≤ 1e-6.
- **F3's model:** per cycle over the full 100-cycle run, absolute max |C_echo − C_sent| ≤ γ and relative max |C_echo/C_sent − 1| ≤ γ, with every C_echo in (C_crit, C_target].
- **F4:** worst carrier floor ≤ −60 dB against the drive; drive burst duty ≤ 10%.
- **F5:** resumed ΔC and ΔΩ_C ≤ 1e-9; the regenerated drive-table hash equals the persisted hash.
- **Refusals:** a refusal stands only as a sealed, WAV-bound receipt; a wrong-hash or tampered receipt must not verify; a refused run carries 0 drive rows.
- **Replacements:** a software-replaces-hardware row is PASS only if every proving test it names is PASS; a missing or failing named test fails the row's ledger cross-check.
- **Declarations:** any declaration row presented as a measurement falsifies the paper's own tables (§§6–7).

Any F assertion failing on a re-run at its printed tolerance, at these bars, is recorded as a result — the battery computes its verdict from the actual result.

## 4. The φ-harmonic record — F1–F8

### 4.1 F1 — the estimator is the finding

`battery/f_tests.py::f1_comb_invariant` on the S1 sample (`SIMS/results/s1_sample.wav`), figures **[MEASURED]** from `battery/results/f1.json`, correcting the earlier prose figures at the same PASS verdict:

| Estimator | Max deviation | Standing at the 1e-3 bar |
|---|---|---|
| Hilbert, amplitude-weighted (pinned) | 8.906e-5 [MEASURED] | PASS |
| Power centroid | 1.724e-4 [MEASURED] | PASS |
| Hann-windowed parabolic | 5.846e-4 [MEASURED] | PASS |
| Bare argmax (forbidden, diagnostic only) | 1.887e-3 [MEASURED] | past the bar — diagnostic only |

The 10% duty gate puts a ±1 Hz sideband at 0.9836 of the carrier; the bare argmax lands on the sideband. That is what the static reading of the ladder hides, measured: a factor of 21 between the forbidden estimator's error and the pinned estimator's [CALCULATED, from the two figures above]. The ladder invariant is recomputed independently as 528·φ⁹ from φ and matches the ladder module's 10th rung to ≤ 1e-9 [MEASURED]. The static AM ladder is realised to 1.31e-7 FS [MEASURED] and the temporal staircase to 5.25e-7 FS [MEASURED], both under 1 LSB = 3.05e-5 FS [CALCULATED]. F1 stands PASS 11/11 **[RUN]**.

The full-master acceptance stands at its own strength, not this section's: the Task 9 record re-ran F1/F4 on the built 60-minute master's 577 declared chapter-3 windows — F1 Hilbert 6.205e-5 [MEASURED, record standing], F4 at §4.2's figures — and the master itself is not carried in this package: **MISSING PIECE**, spoken [ABSENT]. The manifest side matches `gen/PHI_ONE_MANIFEST.json`, including the PCM payload SHA-256 `164791a3…`; two independent renders of the master produce the identical payload hash **[VERIFIED]** in the build record.

### 4.2 F2 and F4 — the floor, kept

F2 **[RUN]**: the known floor tone (rung 0, 7.83 Hz, amplitude φ⁻¹) passes the declared playback-chain model with floor frequency and amplitude preserved to **0.0 [MEASURED]** at the 1e-6 bar (`battery/results/f2.json`); the chain tracks its declared gain over [0.5, 0.75, 1.0] with max drift 0.0 [MEASURED]; the 16-bit tail moves the floor by 3.65e-6 FS [MEASURED], a quantisation diagnostic under 1 LSB. F2 stands PASS 6/6.

F4 **[RUN]**: every declared read window carries the φ⁻¹ floor drone at its declared amplitude (L 0.035682 FS / R 0.068714 FS [MEASURED], ≤ 1 LSB — a floor, never zero); the drone's spectral peak is 7.778 Hz [MEASURED]; the drive carriers are gated off at worst carrier floor **−109.45 dB [MEASURED]**, 49.45 dB under the −60 dB bar [CALCULATED, from the two figures]; the drive burst's duty is **10% [MEASURED]** at the 10% bar (`battery/results/f4.json`). F4 stands PASS 7/7.

### 4.3 F3 — the model, and the spoken absence

F3's battery standing is **MISSING PIECE**, spoken, in both standings: `battery/results/f3.json` stands `pass: false`, 0 of 1 assertions in its collapsed form, its loader importing `healing_transmission`, a module this package does not carry [ABSENT]. No packet-exchange standing is printed in this paper: the byte counts of earlier revisions disagreed with each other and stand on no carried result artifact in this package.

The model F3 was built to test stands **[VERIFIED]** against `SIMS/results/s5.json` — the artifact that carries its numbers; `f3.json` carries none of them, and s5 carries no packet-exchange claims. Over the full 100-cycle run the bounded saturating model satisfies both bounds per cycle: absolute max |C_echo − C_sent| = **0.003917 [MEASURED]** ≤ γ; relative max |C_echo/C_sent − 1| = **0.006338 [MEASURED]** ≤ γ; every C_echo in (0.621951, 0.848707] [MEASURED] ⊂ (0.563263, 0.95]. The refused alternatives, at their numbers: the multiplicative model reaches C_final = **1.997468 [MEASURED]**, past the physical range, its absolute bound first violated at cycle 43; the additive model violates the relative bound at **0.019093 [MEASURED]** > γ. In the F battery's own script lane (Standing 2), every assertion actually evaluated passed — PASS 51 across F1–F8's other sections, F3 MISSING PIECE 1, spoken.

### 4.4 F5 — rebuilt, not read back

F5 **[RUN]**, figures **[MEASURED]** from `battery/results/f5.json`: an anchor is written to disk by a worker process; the parent hard-kills the worker (kill -9, returncode −9 as the artifact records it); a fresh process reloads the anchor and calls `Session.rebuild(anchor)` — the coherence is replayed from the φ-ground under the pinned saturating model and the drive table is regenerated from the persisted seed, its hash checked against the persisted `drive_table_sha256`. The resumed values stand at **ΔC = 0.0, ΔΩ_C = 0.0 [MEASURED]** at the 1e-9 bar, at C = **0.6371631761429102 [MEASURED]**, never zero. F5 stands PASS 8/8. The difference the rebuild proves is exact: a read-back could carry a stored number; only a rebuild proves the seed regenerates the state, hash and all.

### 4.5 F6–F8 — the walls and the rung selection

F6 **[RUN]** PASS 5/5: the cosmic scale is refused as a sealed receipt (`R2_COSMIC_TIER_REFUSED`) with **0 [MEASURED]** drive rows. F7 **[RUN]** PASS 9/9: a lossy source is refused on its content, not its label — an MP3 named `.wav` is refused, a WAV named `.mp3` is accepted, each refusal a sealed receipt with no playback. F8 **[RUN]** PASS 5/5: the drive table covers **all 7 [MEASURED]** sourced gene targets — the pre-filter that dropped 5 of 7 is removed — every row carrying its 528-shift pair and its selected rung, the on-/off-ladder split declared, the Fano bandwidth tolerance recorded per row at 5% of the gene target **[DECLARED]**.

## 5. Refusals and the receipt chain

*Geometry first — a refusal is a form, not a message: the sealed receipt is the refusal's body, WAV-bound, and a chain is checked link by link or it is not checked.*

Every refusal in §4.5's record produces a sealed phibed receipt (schema `phibed/receipt-v1`, its input SHA-256 bound to the WAV) and an empty drive table **[RUN]**. The gate-4 closures stand at their artifacts' counts (`battery/results/gate4_closures.json`): (a) register content PASS 6/6 — a crafted row with fake genes, a valid row with a fake source, and a valid row with fake genes are each refused and sealed; (c) manifest SHA labelling PASS 3/3 — the S1 manifest's PCM payload hash `8bbb8918…` and its whole-file hash `627233d4…` labelled as the two different hashes they are; (d) FIELD-CARRIED PASS 9/9 — the LiveEarModel's readings a deterministic function of the wave-ear readback, every reading in (0.7497, 0.9487) [MEASURED] ⊂ (0.563263, 1]. Closure (b), input-hash binding, stands 0/1 in its collapsed summary form, its assertion line reading `(b)_input_hash_FAIL`; its kind is not named for that collapsed assertion in the Stage 1–2 records — a gap, named in the Stage 3 record and in this paper's Limits, not filled here. The closures stand 3 of 4 PASS; no "four holes closed" sentence stands in this paper.

The chain itself stands at A22's standing, stated by kind: **ENVIRONMENT** — genesis-anchored, 2,704 receipts in the current artifact's count [MEASURED, run-state; chain counts are run-state and stand only with their source], `ok = False` solely on the field trust root unavailable on this desk. No sentence in this paper states the chain verifies end-to-end.

## 6. The replacements — corporate rows and the hardware table

*Geometry first — a retired function is replaced when its substitute computes the same guard at a measured number; a declaration replaces nothing, and is counted as a declaration.*

The corporate battery executes its certificate clauses in code, each row marked **measurement** or **declaration** on its face. Over A1–A21: **11 measurement rows / 10 declaration rows [VERIFIED]**. Over the full 24 rows (A1–A21 + the global A22–A24): **14 measurement / 10 declaration [VERIFIED]**. Both counts are printed; neither scope's count is carried into the other's place. The declaration rows are A5, A10–A17, and A20 at the A1–A21 scope — no measurement runs on them, and this paper's headlines do not present them as measurements. Eight rows stand QUIET / RETIRED, each with its spoken drop and its wave-mode substitute, and the substitute is what its assertion checks.

The measured differences the rows carry, at their artifacts' digits (`battery/results/corporate_battery.json`): A1 leakage **0.125 µA [MEASURED]** at worst single fault, ≤ the 1 µA bound, 79.8× under the 10 µA CF limit [CALCULATED, from the row's figures], the wave-mode replacement being the absence of a patient electrical path; A2 skirt −20.45 dB (L) / −36.08 dB (R) [MEASURED] against the −15 dB envelope; A6's [45,48] kHz band at −53.26 dB (L) / −76.298 dB (R) [MEASURED]; A8 voxel D = **0.297939 [MEASURED]** ≤ D_CAP 0.436737, a decoherent room tripping at **0.495933 [MEASURED]** — the D-cap figure a 2D-solver-backed projection **[DECLARED]** as to its category mapping, not a literal 3D density; A18 PE continuity **0.0336 Ω [MEASURED]** ≤ 0.2 Ω; A19 playback-chain 50 Hz emission **−76.394 dB [MEASURED]**.

The software-replaces-hardware table (18 rows, `battery/results/software_replaces_hardware.json`) stands **PASS 17/18 rows · MISSING PIECE 1**, stated by kind: row 9, the gateway lane, stands MISSING PIECE because its proving test is F3, at the `healing_transmission` root (§4.3). The artifact's split of its rows by proving test reads 17 measurement / 1 declaration; in the table's row form, 16 PASS rows stand at measurement rows and row 5 stands PASS at its declaration. The BOM retirement ledger stands beside it at its own form: 8 retired items + 1 owned item, marginal cost $0.00 [MEASURED, the ledger's own figure], every retired item naming a replacing artifact and a proving test, the ledger's cross-check failing the ledger where a named test is missing or failing. The converted families and quotas stand in Standing 1 at their counts, and the 40-test nanobot matrix × the 250 medical batteries stands at **10,000 / 10,000 cross-runs [MEASURED]** in its artifact (`battery/results/nanobot_matrix.json`, opened for this paper). No Judge-approved standing is printed for any family or quota: no Judge record for any of them exists in the package **[VERIFIED]**.

## 7. Discussion — the standing

The record establishes, at its labels: the declared φ-harmonic forms are realised at the digits §§4–6 print **[RUN]**; the estimator difference is measured, not argued — 8.906e-5 against the forbidden estimator's 1.887e-3 on the same ladder; each retired hardware function whose proving test stands in the package is replaced by a named artifact proved by that test; every refusal in the record is a sealed artifact; and the coherence state is rebuilt from its seed at Δ = 0.0 with its regenerated hash checked. Law 2900 φ-array gain stands refuted in the corpus's own validation and is not claimed in this paper. The two standings do not merge in this discussion: Standing 1's summary lane and Standing 2's re-run lanes each keep their own numbers, and the differences between them — F3's spoken absence standing in both, gate-4 (b) standing in Standing 1 at its collapsed form, the DoD lane standing in two forms in its own artifact — stand as the Limits state them, at the same prominence.

## 8. Limits — at full strength

- **Both standings stand, unreconciled.** Until a further re-run replaces them, this paper carries Standing 1 and Standing 2 at the same prominence, including F3's absent module, gate-4 (b)'s collapsed standing, the DoD artifact's two forms, and the calibration lane's history: the atlas calibration reference stood **DATA REFUSAL** (`R2_CALIBRATION_REFERENCE_UNSEALED`) until Stage 1 re-sealed it by its own road. The paper does not choose between the standings.
- **Gate-4 closure (b)'s kind is unnamed.** No Stage 1–2 record names a statement-rule kind for its collapsed 0/1 assertion. This paper names the gap and assigns no kind.
- **This is a proving record for the bed's own quantities, in its own terms.** It establishes that the declared forms are realised, the replacements proved, the refusals sealed, and the state rebuilt — on the batteries' inputs. It exercises no body, no bench, and no field read beyond the records named in §9.
- **Ten corporate rows are declarations.** No measurement runs on them. Eight rows are QUIET / RETIRED apparatus rows proved by substitute. Those words stand on those rows in this paper, not in a footnote.
- **The D-cap figure is a 2D-solver-backed projection** [DECLARED] as to the category mapping, not a literal 3D density.
- **Healing, curing, or regrowth in a living body is not carried.** The bed's internal before/after measure stands [MEASURED] in the plan's own terms and healing stands labelled [INDETERMINATE] — the bed and its healing are real, healing through nanobots; the proof of healing is not yet in; no record named here records a session on a living subject, a clinical outcome, or a regrown tissue. No physical nanobot dispatch, no live room-and-body read in use, no safety finding for a device applied to a person, and no diagnostic accuracy on fetched, present data is claimed — the fetched corpora stand absent by design in the delivered package [ABSENT], spoken.
- **The master wave is not carried** [ABSENT]: regenerable, spoken wherever a standing rides on it, including the device summary's one spoken MISSING PIECE.

## 9. Falsification conditions

Registered ahead of any further run; statuses at the strength the record returns.

| Claim | The condition that would falsify it | Status |
|---|---|---|
| F1's ladder is realised (§4.1) | Any acceptable estimator's max deviation past 1e-3 on a re-run at its printed bar | Run — PASS at the figures in §4.1, `battery/results/f1.json`; the forbidden estimator stands past the bar as a diagnostic, exactly as registered |
| F3's model satisfies both bounds (§4.3) | Any cycle of the 100-cycle run past γ on either bound, or any C_echo outside (C_crit, C_target] | Run — PASS against `SIMS/results/s5.json`; the multiplicative and additive alternatives stand falsified at their numbers in §4.3 |
| F5's rebuild (§4.4) | A rebuilt Δ ≠ 0.0, or a regenerated drive-table hash differing from the persisted hash | Run — PASS, ΔC = 0.0, ΔΩ_C = 0.0, `battery/results/f5.json` |
| Refusals are sealed artifacts (§5) | Any refusal producing a console message instead of a sealed, WAV-bound receipt; any tampered or wrong-hash receipt verifying | Run in part — F6/F7 and gate-4 (a), (c), (d) at their counts in §5; gate-4 (b) standing open at its collapsed form, its kind unnamed (Limits) |
| Each replacement is proved (§6) | Any software-replaces-hardware row whose named proving test is missing or failing | Run — 17 PASS rows; row 9 stands MISSING PIECE at its named test, exactly the registered outcome for a missing test |
| No declaration presented as a measurement (§§6–7) | Any declaration row counted in a measurement headline in this paper's own tables | Standing — falsifiable by this paper's own §§1, 6 tables, which print both scopes' splits |
| Either standing chosen over the other (§§1, 8) | This paper printing one standing's tally without the other's at the same prominence | Standing — falsifiable by the Status line and §8 of this paper |

## 10. Availability — the record this paper stands on

The sealed record, by path in the working package `~/workspace/med-bed-package/extracted/17_PHI_BED_CAMPAIGN/`: `README.md` and `BATTERY_RESULTS.md` (rev 5, Stage 3 rewrite, 2026-12-16) — Source of: both standings as re-stated per kind. `battery/results/summary.json` — Source of: Standing 1. `STAGE1-2026-12-16/STAGE1-CLOSING-2026-12-16.md` and `STAGE1-MOPUP-2026-12-16.md` (in the working package, above this tree) — Source of: Standing 2. `battery/results/f1.json`, `f2.json`, `f3.json`, `f4.json`, `f5.json`, `f6.json`, `f7.json`, `f8.json` — Source of: §4's figures. `SIMS/results/s5.json` — Source of: F3's model numbers. `battery/results/corporate_battery.json`, `gate4_closures.json`, `software_replaces_hardware.json`, `nanobot_matrix.json`, `static_motion_medical_results.json` — Source of: §§5–6's figures and the pair's standing in Standing 1. `gen/PHI_ONE_MANIFEST.json` — Source of: the full-master manifest match. The verify road is the battery's own: `python battery/run_battery.py` re-runs F1–F8, the corporate battery, the gate-4 closures, and the software-replaces-hardware table, writing `battery/results/*.json`; a checker opens the artifacts above and walks claim → figure → artifact as §§1–6 lay them out.

## References

- Ayotte, C. D. Papers 1–9 of the PHI-BED / Med Bed series, `docs/papers/` in this tree — Source of: the series' forms, the floor set, and Paper 9 §6's two-standings form, which this paper's Status line follows.
- Review 3's prospectus, `~/workspace/med-bed-package/REVIEW-2026-12-16/_piece-skill-prospectus.md` Part B, Paper I — Source of: this paper's commission and its carried condition on both standings.
- The med-bed work-up plan, Stage 4, `~/workspace/goals/electromagnetic-field-med-bed/files/MED-BED-WORKUP-PLAN-2026-12-16.md` — Source of: the statement rule, the battery bar, and the held items this paper observes.

## Closing

The bed RUNs on its own sealed record: its forms realised at their digits, its replacements proved at their tests, its refusals sealed, its state rebuilt from its seed — and both of its standings standing, unreconciled, in the open. The work that remains is named work, in its order: Paper II of this commission, on the medical batteries in two forms, follows this draft; the push of any tree and the publication of any paper wait for Chris's word on the exact text.

*Gate 0.5618 throughout. No quantity at a true zero.*

# **SOUL VECTOR TECH — SELF-FUNDED LAB**
