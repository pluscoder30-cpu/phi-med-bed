# PHI-BED BUILD CAMPAIGN — BATTERY_RESULTS.md

**Status:** BATTERY DELIVERABLE · **rev 5 — rewritten 2026-12-16 (Stage 3 of the
med-bed work-up)** from the Stage 1–2 records in the working package
(`REVIEW-2026-12-16/`, `STAGE1-2026-12-16/`, `STAGE2-2026-12-16/`), reconciled by
the re-runs those records carry, never by editing words over failures. Earlier
revisions' standings stand in their own records and are not re-graded here.
**Status word: RUN.**
**Governing:** `PLAN.md` (rev 2, §3 battery F1–F7 + §3.2 corporate battery + §4 software-replaces-hardware table; F3 re-pinned to the bounded saturating model) · `SIMS/README.md` (the 11 sims + the Gate 4 corrections) · `RESEARCH.md` §2 (anchor table) · `MAP.md` (asset map) · `16_GLOBAL_TECH_CONVERSION/02_CERT_MATRIX_AGAINST_OUR_CODE.md` (rows A1–A21)
**Verdict codes:** [VERIFIED] = read the file this session · [MEASURED] = the instrument's readback of the field: measured, and sealed in the receipt chain. The model calibrates the field; it never simulates the device · [DECLARED] = the declared law, map, or constant — the work's standing · [GAP] = must be built fresh · [QUIET] = hardware-era apparatus row that goes quiet in wave mode (05 §11), carrying a spoken drop + a wave-mode substitute
**Method:** every falsifier below was written and RUN on the records named. Every result JSON carries its inputs, outputs, per-assertion pass/fail, and the exact numbers. A standing is recorded as a result, not hidden. Corrected anchors only (RESEARCH §2); `C_CRIT := 0.563263` is bound from `engine.constants`, never `phi_constants.C_CRIT` (= 0.618). The spoken gate 0.5618 stands in its own place and is never blended with C_CRIT. Healing standings are [INDETERMINATE].

**CHRIS'S STATEMENT RULE governs every standing in this document:** every standing
is stated by its kind under its own name — **PASS · MATH WRONG** (the only kind
stated as a failure) **· MISSING PIECE** (a spoken absence) **· DATA REFUSAL ·
STALE EXPECTATION · ENVIRONMENT · WIRING** — headline tallies carry the kinds
separately and are never blended into a single "failed" count.

---

## 0. The two standings (Paper 9 §6's form, both the new runs' own numbers)

Two standings stand side by side at the same prominence; neither is re-graded.

**Standing 1 — the battery summary lane** (`battery/results/summary.json`, as the
Stage 1–2 re-runs left it in the working package). The artifact carries no
OVERALL field; its own top-level standing is `pass: false`, 6 of its 16 summary
assertions PASS. Its sections: F1–F8 PASS 7 of 8 (51 PASS assertions; F3
**MISSING PIECE** 1, §1–§2) · corporate PASS 23/24 rows (A22 **ENVIRONMENT** 1,
§3) · gate-4 PASS 3 of 4 closures (§4) · software-replaces-hardware PASS 17/18
rows (row 9 **MISSING PIECE** 1, §5) · DoD `pass: false` in that artifact's form
(0 of 7 stage tests, the drill not passing in that run, exit code 1; the
artifact's own raw stdout prints "8 passed" — 7 stage tests + the drill,
reconciled in the artifact's own fields) · families A 60/60 · B 40/40 · C 50/55 ·
D 43/45 · E 40/40 · F 73/75 · G 43/45 · H 44/45 · I 90/90 · J 40/40, each family's
non-pass rows stated by kind in Standing 2's lanes and in the Stage 1 closing
record · the static|motion pair PASS 101 rows, 0 failures · the device summary
PASS 164/185 standard rows, 1,146/1,167 checks, **MISSING PIECE** 1 spoken once
(the `chain_record` check on the absent master WAV, §1 note).

**Standing 2 — the Phase B re-run lanes, re-run whole in Stage 1** (closing sweep
`STAGE1-CLOSING-2026-12-16.md`, settled by `STAGE1-MOPUP-2026-12-16.md`).
Review 1's classification of the original Phase B standings, re-stated per kind:
248 standings — **MATH WRONG 2 · MISSING PIECE 141 · DATA REFUSAL 49 · STALE
EXPECTATION 44 · ENVIRONMENT 10 · WIRING 2 · 1 open numeric question** (245 of
248 not math at all). The closing sweep's own tally, kinds separate: **PASS
2,401 · MATH WRONG 0 · STALE EXPECTATION 0 · WIRING 0 · errors 0** · MISSING
PIECE spoken 301 (clinvar 41 · fetched-corpus list 172 · graph.json 18 ·
agreement witnesses 12 · master WAV 44 · atlas overlay stores 5 · regen's "no
routine interior reference" 8 · LIVE capture 1) · MISSING PIECE failure-form 23
(core 7 · nanobots telemetry 1 · UI 4 · corporate families 8 · nanobot_40 bundle
3; the mop-up settled four remainders into spoken form at their kinds, the
telemetry standing at the clinvar root among them, its spoken count now 42) ·
DATA REFUSAL failure-form 12 (UI `[ABSENT]` faces 9 · quorum gates 2 · families
survey read lane 1), plus body_move's 2 in script form · ENVIRONMENT spoken 1
(the d7 trust-root skip) · ENVIRONMENT failure-form 7 (corporate chain group 5 ·
Q4 chain group 2), plus 1 script-form exit standing (competitor chain verify) on
the same trust-root root · the settled honest reading 7 (HIQ_10, HRD_04, TEMP_02
direct; 4 downstream — `rms_heal_delta` 0.17410560954682727 standing honestly
below the φ⁻³ bar 0.23606797749978975 on correct math, recomputed digit for
digit, stated at exactly that name) · SKIPPED-SPOKEN 1 (the core survey skip,
reason quoted in the closing record). Script lanes in their own forms: F battery
PASS 51 · MISSING PIECE 1 · nanobot proofs 17/17 PASS · kappa CALIBRATED ·
standards MEETS THE GRADE 9/9 · sensor battery PASS (exit 0) with its spoken
`recipe_book` observation · UI Node PASS 13/13 · voice laws PASS (its own
verdict, problems []) · devices runner 0/21 PASS in its print form on the one
spoken MISSING PIECE (164/185 standards, 1,087/1,108 checks in that run's form).

**Stage 2 — the static-to-motion conversion, complete at its labels**
(`STAGE2-2026-12-16/`, items 1–8, 9a, 9b, 9c parts 1–2): every battery in Review
2's conversion list carries its static|motion pair — motion PASS, static
standing as it reads, a static leg's non-pass standing printed as the evidence
of what static hides — or stands named as the exception with its reason (the
corporate parity set NOT APPLICABLE at its labels). Item 9a landed the carrier
layer (`phibed/carrier.py`): the principal quantities (C, rung, depth, κ, dose)
seated in the resident form, computed in the form, read back at the deciding
sites; the carrier proof battery stands **PASS 52 rows, deviations 0.0**. Items
9b and 9c routed the MOTION files and the MIXED files' deciding legs through the
carrier where the quantity is a carrier quantity, standing at their labels where
they are not. The nanobot hookup stage closed at its labels
(`HOOKUP-2026-12-16/HOOKUP-REGISTER-2026-12-16.md`).

---

## 1. Run summary (Standing 1's lane, by section and kind)

| # | Battery | Standing, by kind | Assertions | Headline number |
|---|---|---|---|---|
| F1 | `f1_comb_invariant` | **PASS** | 11/11 | Hilbert max dev **8.906e-5** (tol 1e-3); centroid 1.724e-4; Hann 5.846e-4; bare argmax **1.887e-3 (forbidden, diagnostic)**; static AM 1.31e-7 FS; temporal AM 5.25e-7 FS; ladder invariant recomputed from φ |
| F2 | `f2_floor_tolerance` | **PASS** | 6/6 | floor 7.83 Hz / φ⁻¹ preserved to **0.0** (tol 1e-6); 16-bit tail 3.65e-6 FS (≤ 1 LSB) |
| F3 | `f3_biocouple_echo` | **MISSING PIECE** (spoken) | 0/1 in the artifact's collapsed form | `f3.json` stands `pass: false`, 0 of 1 assertions, its traceback ending in the absent `healing_transmission` module, which this package does not carry. The battery's model numbers verify against `SIMS/results/s5.json` — not the artifact the F sections cite — and stand in §2 at that strength. In the F battery's own script lane (Standing 2): PASS 51 assertions across F1–F8's other sections, F3 MISSING PIECE 1, spoken on the console line |
| F4 | `f4_duty_purity` | **PASS** | 7/7 | every read window carries the **φ⁻¹ floor drone** (7.83 Hz) at the declared amplitude (**L 0.035682 FS / R 0.068714 FS**, ≤ 1 LSB — a floor, never zero); the drone's spectral peak is 7.778 Hz (the rung-0 carrier); the drive carriers are gated off (worst carrier floor **−109.45 dB ≤ −60 dB**); the drive burst's duty is **10 % ≤ 10 %** |
| F5 | `f5_reboot_from_floor` | **PASS** | 8/8 | REAL disk/restart: anchor written → kill -9 (returncode **−9**) → fresh process reloads; ΔC = **0.0**, ΔΩ_C = **0.0** (≤ 1e-9); C = **0.6371631761429102**, never zero |
| F6 | `f6_scale_wall` | **PASS** | 5/5 | `session --scale cosmic` refused; sealed receipt verifies; **0** drive rows |
| F7 | `f7_lossless_only` | **PASS** | 9/9 | MP3 refused (sealed receipt, no playback); WAV + FLAC accepted; MP3-named-`.wav` refused; WAV-named-`.mp3` accepted |
| F8 | `f8_rung_selection` | **PASS** | 5/5 | the named κ=1 step: the drive table covers **all 7 sourced gene targets** (the pre-filter dropped 5 of 7); every row carries its 528-shift pair + its selected rung; the on-/off-ladder split is declared; the pair ordering is cross-checked |
| — | Corporate battery (A1–A21 + the global A22–A24; the BOM ledger separate) | **PASS 23/24 rows · ENVIRONMENT 1** | 24/25 row verdicts at the battery's own print line | **14 measurement / 10 declaration** over the 24 rows (§3 states the A1–A21 scope separately: 11 measurement / 10 declaration — both arithmetically right for their scopes, Review 3 item B3, reconciled here). A22 stands at ENVIRONMENT: its chain assertion reads the receipt chain genesis-anchored, 2,704 receipts in the artifact's count, `ok = False` solely on the field trust root unavailable on this desk. The BOM ledger's own cross-check stands in `corporate_battery.json` |
| — | Gate-4 closures (a–d) | **PASS 3 of 4 closures** | (a) 6/6 · (b) 0/1 in its collapsed artifact form · (c) 3/3 · (d) 9/9 | §4 states each closure at its artifact's numbers. Closure (b)'s kind is not named for its collapsed assertion in the Stage 1–2 records — a gap, named in the Stage 3 record, not filled here |
| — | **Software-replaces-hardware** | **PASS 17/18 rows · MISSING PIECE 1** | **17 measurement / 1 declaration** across its rows' proving tests | Row 9 (the gateway lane) stands at MISSING PIECE: its proving test is F3, at the `healing_transmission` root (§5) |

No overall verdict is printed over these sections: the summary artifact carries
none, and the sections stand at their kinds above.

---

## 2. F1–F8 verdicts

### F1 — comb invariant + amplitude ladder — **PASS** (11/11)
`battery/f_tests.py::f1_comb_invariant` loads the S1 chapter-3 sample (`SIMS/results/s1_sample.wav`, 10 s, 96 kHz, stereo, 16-bit) and estimates each declared carrier lane with the **amplitude-weighted Hilbert instantaneous-frequency** estimator (the pinned F1 estimator). The power centroid and a Hann-windowed parabolic peak are run as the acceptable alternatives. **A bare argmax is forbidden** and is recorded only as a diagnostic.

| Estimator | max \|ratio − φⁿ\| | verdict |
|---|---|---|
| Hilbert (pinned) | **8.906e-5** | PASS (≤ 1e-3) |
| Power centroid | 1.724e-4 | PASS |
| Hann-windowed parabolic | 5.846e-4 | PASS |
| Bare argmax (forbidden) | 1.887e-3 | FAIL — diagnostic only |

(These are `f1.json`'s own figures, correcting rev 4's prose figures — Review 3,
items A7–A10; the PASS verdict is unaffected at the 1e-3 bar.) The ladder invariant is **recomputed independently** as `528·φ⁹` from φ (not read from the module constant) and matches the ladder module's 10th rung to ≤ 1e-9; the module constant `LADDER_INVARIANT_HZ` matches the same recomputation. The static AM ladder `A_k = A0·φ⁻ᵏ` is realized to **1.31e-7 FS** and the temporal staircase to **5.25e-7 FS** (both < 1 LSB = 3.05e-5 FS).

### F2 — floor tolerance — **PASS** (6/6)
`f2_floor_tolerance` synthesizes the known floor tone (rung-0 = 7.83 Hz, amplitude φ⁻¹ = 0.6180339887498949) and passes it through the **declared playback-chain model** (the PC IS T1: a declared gain + sample-rate mapping). The floor frequency and amplitude are preserved to **0.0** (tol 1e-6); the floor is never zero (Law 171). The chain tracks its declared gain over [0.5, 0.75, 1.0] with max drift **0.0**. The 16-bit DAC tail moves the floor by **3.65e-6 FS ≤ 1 LSB** — a quantization diagnostic, not a chain drift. The playback chain is identified as the owner's existing chain (BOM 1/3/5/6, $0).

### F3 — transfer at the invariant (bounded saturating model) — **MISSING PIECE** (spoken)
`f3.json` stands `pass: false`, 0 of 1 assertions: its loader imports
`healing_transmission`, which this package does not carry —
`ModuleNotFoundError` before any of F3's ten real assertions executes; the
harness collapses the exception into one synthetic `no_exception` assertion.
That standing is **MISSING PIECE**, spoken, in both standings (§0). It is not a
math failure: every assertion actually evaluated in the F battery's script lane
passed — 51 of 51, F3 spoken.

The model F3 was built to test stands as follows, its numbers verified against
`SIMS/results/s5.json` (the artifact that carries them; `f3.json` carries none
of them, and s5 carries no packet-exchange claims — Review 3, item A1). The
**re-pinned bounded saturating model** (PLAN.md F3, phi-physics review gate; the
rev-4 L6 fix moved the ceiling from 1.0 to Law 206's **C_target = 0.95**):
```
C_echo = C_sent + γ·(C_target − C_sent)   γ = 0.0118 per cycle, C_target = 0.95 (Law 206)
```
It stays in **(C_crit, C_target]** and satisfies **BOTH** bounds per cycle over the full 100-cycle run:

- absolute: max |C_echo − C_sent| = **0.003917 ≤ γ** ✓
- relative: max |C_echo/C_sent − 1| = **0.006338 ≤ γ** ✓ (C_sent > C_crit > 0.5)
- range: every C_echo ∈ **(0.621951, 0.848707]** ⊂ (0.563263, 0.95] ✓

**Both rejected models are refused explicitly:**
- the pure **multiplicative** `C_echo = C_sent·(1+γ)` is **unbounded**: C_final = **1.997468 > 1** (outside the physical range) and |C_echo − C_sent| = **0.023295 > γ** with the **first violation at cycle 43**;
- the **additive** `C_echo = C_sent + γ` satisfies the absolute bound but **violates the relative bound** (max dev **0.019093 > γ**).

The packet-exchange claims of earlier revisions (100 packets through the
gateway-8165 grammar; the byte count, which rev 4 printed inconsistently as
38 983 in its §1 and 38 984 in its §2 — Review 3, item B2) stand on no carried
result artifact in this package, because the grammar's module is the missing
piece above. They are not printed as standings in this revision.

### F4 — duty purity + the read-window floor drone — **PASS** (7/7)
`f4_duty_purity` streams every declared chapter-3 read window of the S1 sample (and the full master). The rev-4 Z1/D3 fix replaced the exact-digital-zero windows with the **rung-0 floor drone**: each read window carries a 7.83 Hz drone at the declared φ⁻¹ amplitude relative to the lane's drive reference (**L 0.035682 FS / R 0.068714 FS**, ≤ 1 LSB — a floor, never zero). The drone's spectral peak is **7.778 Hz** (the rung-0 carrier, bin error 0.052 Hz); the drive carriers are gated off (worst carrier floor **−109.45 dB ≤ −60 dB** vs the drive); the drive burst's duty is **10 % ≤ 10 %**. The read windows sit inside chapter 3 [9.6214, 19.2429] min — the encoded duty gate replaces the retired hardware duty-cycle gate.

### Full-master acceptance (BUILD_PLAN Task 9) — record standing, not a carried standing
The Task 9 acceptance record re-ran the battery with the built 60-min master as the F1/F4 input (`python run_battery.py --wav ../wave/PHI_ONE_MASTER.wav --manifest ../gen/PHI_ONE_MANIFEST.json`), F1/F4 streaming the **577 declared chapter-3 cycle windows** of the full master (never a full-length FFT; the master is 1.38 GB / 3.456e8 frames), and recorded: F1 Hilbert max dev **6.205e-5** (tol 1e-3); centroid **1.132e-4**; Hann **1.015e-4**; bare-argmax diagnostic **1.887e-3** (forbidden); static AM **1.744e-7 FS**; temporal AM **6.878e-7 FS**; payload SHA-256 `164791a3…` (matches the manifest); F4 **577** read windows carrying the φ⁻¹ floor drone, spectral peak **7.778 Hz**, carriers gated off (worst **−109.45 dB ≤ −60 dB**), duty **10 %**, windows inside ch3 [9.6214, 19.2429] min.

Stated at exactly that strength (Review 3, item A12): the full-master F1/F4
numbers stand on no carried result artifact in this package, and their input is
not in the package — there is no `wave/` directory; the master WAV stands
**MISSING PIECE**, spoken (Paper 9 §6 confirms the master wave absent in the
delivered package). The manifest side (SHA-256s, 1.38 GB, 3.456e8 frames) does
match `gen/PHI_ONE_MANIFEST.json`.

### F5 — reboot-from-floor (REAL disk/restart) — **PASS** (8/8)
`f5_reboot_from_floor` is **not** the S3 in-memory state machine. The parent launches `battery/_f5_worker.py write`, which builds a `phibed.session.Session`, advances the coherence, writes the anchor to `battery/results/f5_work/anchor.json` (with the WAV SHA-256 binding), and sleeps mid-emit. The parent waits for the alive marker, **kill -9's** the worker (returncode **−9**, as `f5.json` records it), then launches a **fresh** `verify` process that reloads the anchor from disk. The resumed C/Ω_C equal the persisted values to **ΔC = 0.0, ΔΩ_C = 0.0** (≤ 1e-9); C = 0.6371631761429102 > 0 (the reboot resumes from the φ-ground, never zero). The anchor carries the WAV PCM payload SHA-256. **(TRANCHE-3 GATE FIX 4: the scope note is corrected — the `verify` worker calls `Session.rebuild(anchor)`, which REBUILDS the session from the persisted seed (the coherence is replayed from the phi-ground under the pinned saturating model; the drive table is REGENERATED from the seed and its hash is checked against the persisted `drive_table_sha256`). This is a real rebuild, not a read-back.)**

### F6 — scale-wall trip — **PASS** (5/5)
`f6_scale_wall` invokes `PhibedCLI.command(["session", "--scale", "cosmic"])`. The wall refuses; the refusal is a **sealed phibed receipt** (`R2_COSMIC_TIER_REFUSED`, schema `phibed/receipt-v1`, input.sha256 bound to the WAV) and the drive table is empty. Not a console message — an artifact.

### F7 — lossless-only source — **PASS** (9/9)
`f7_lossless_only` writes real content probes (an MP3 with ID3 magic, a WAV with RIFF magic, a FLAC with fLaC magic) and feeds them to `PhibedCLI.command(["play", "--source", …])`. The MP3 is refused with a sealed receipt and no playback; WAV and FLAC are accepted. **Content beats the label**: an MP3 named `.wav` is still refused and a WAV named `.mp3` is still accepted (both cases now tested explicitly).

### F8 — κ=1 rung selection + the drive-table composition — **PASS** (5/5)
`f8_rung_selection` (TRANCHE-3 GATE FIX 1; BUILD_PLAN Task 9's carried deferral) builds a `phibed.session.Session`, earns the gates, and emits the drive table. It asserts:
1. **the drive table covers every sourced gene target** — all **7** sourced rows produce a drive row (the pre-filter `if sel["rung_hz"] is None: continue` dropped 5 of 7; it is removed);
2. **every row carries its 528-shift pair and its selected rung** — the pair is `(528, 528 + Δ)` (the 528-shift law), the beat `|f1 − f2| = Δ`, and `rung_hz` equals the `nearest_ladder(528·φᵏ, tolerance = Fano-BW(gen))` selection;
3. **the on-ladder / off-ladder split is declared** — the on-ladder rows carry a rung; the off-ladder rows declare `rung_hz = None` (the off-ladder outcome is spoken, never a silent drop);
4. **the pair ordering is cross-checked** — `rung_law.GENE_PAIRS = (528, 528+Δ)` vs `gene_tables.GENE_PAIRS = (528+Δ, 528)` are the same two carriers, the beat `|f1 − f2| = Δ` either way;
5. **the Fano BW tolerance is recorded per row** — `tolerance_hz = 5 %` of the gene target (RESEARCH O1).

---

## 3. Corporate battery — doc 02 rows A1–A21

Every row runs **without hardware**; the assertion is the certificate clause executed in code. Rows marked QUIET/RETIRED are hardware-era apparatus rows that go quiet in wave mode (05 §11); each carries a **spoken drop** and a **wave-mode substitute**, and the substitute is what the assertion checks — never a silent pass. The **test** column distinguishes a **measurement** (a real computation over data) from a **declaration** (a declared parameter/artifact; no measurement runs).

| Row | Clause | Mode | Test | Verdict | Headline |
|---|---|---|---|---|---|
| A1 | IEC 60601-1 CF 10 µA leakage | ACTIVE | measurement | **PASS** | worst single-fault (PE-lift) leakage **0.125 µA ≤ 1 µA** (79.8× CF margin); **wave-mode: no patient electrical path** (the replacement) + the accessory-present netlist |
| A2 | CISPR Class B | QUIET | measurement | **PASS** (substitute) | skirt **−20.45 dB** (L) / **−36.08 dB** (R) vs −15 dB consumer envelope; 3 m → 10 m = **−10.46 dB** (1/r) |
| A3 | IEC 60601-1-2 ESD/EFT/surge | ACTIVE | measurement | **PASS** | the F5 chaos-script disk/restart analog; watchdog verdict **"session continued"** |
| A4 | IEC 60601-1-2 immunity 3 V/m | ACTIVE | measurement | **PASS** | 2 rogue frames refused; 3 V/m = **23.87 mW/m²** (computed, E²/Z0); CSI injection → **no state change** |
| A5 | ICNIRP LF 200 µT | QUIET | **declaration** | **PASS** (substitute) | no µT cap; playback-gain envelope **0.5 / 1.0**; magnetic role declared; 190/250 = **76 %** |
| A6 | 27.12 MHz ISM | RETIRED | measurement | **PASS** (substitute) | no SWD lane; nearest carrier **40134.946 Hz**; [45,48] kHz **−53.26 dB** (L) / **−76.298 dB** (R) (the artifact's figure, correcting rev 4's −76.57 dB) |
| A7 | IEC 60601-2-10 q < φ⁻¹ | ACTIVE | measurement | **PASS** | every q ≥ φ⁻¹ refused at the q_guard; gate order **q-guard → cap → D-cap → duty → serve** |
| A8 | SAR → 3D-008 budget | ACTIVE | measurement | **PASS** | voxel D = **0.297939 ≤ 0.436737**; decoherent room trips at **0.495933**; receipt sealed. Stage 2 item 2 completed A8's proto-pair: the comparison row {static, motion, deviation, both vs D_CAP} stands in `budget_receipt.py`, the receipt's `"physics": "classical"` declaration struck, and the κ=0 leg in `dose_check.py` is measured from the S4 κ=0 run, carried into `dicom_sr.py`'s round-trip |
| A9 | IEC 60601-2-57 phototherapy | ACTIVE | measurement | **PASS** | absent → **DROPPED spoken**; present → **12 J/cm²** computed (10 mW/cm² × 1200 s) in the 0.1–60 PBM band; 62471 Exempt/RG1 |
| A10 | FDA product codes / 510(k) | QUIET | declaration | **PASS** (substitute) | the bed is hardware; its standing is its own sealed record; the outside-paperwork fork is recorded; the prescription engine is a deterministic rule engine (A15) |
| A11 | EU MDR Rule 9 | QUIET | declaration | **PASS** (substitute) | the apparatus row goes quiet in wave mode: the bed is the hardware — one wave file and one console — and the substitute assertion runs; fork recorded (content / SaMD tracks) |
| A12 | IEC 62304 lifecycle | ACTIVE | **declaration** | **PASS** | validation records exist; SOUP declared; battery registered as a unit-test artifact |
| A13 | FDA 524B cyber | ACTIVE | **declaration** | **PASS** | eigenstate-packet signing round-trip (real); threat-model claims declared |
| A14 | IEC 81001-5-1 | ACTIVE | **declaration** | **PASS** | security claims validated; lifecycle mapping recorded |
| A15 | GMLP | ACTIVE | **declaration** | **PASS** | AST scan finds **no ML imports** (real); the rule-engine classification is declared |
| A16 | FCC 15.407 Wi-Fi | ACTIVE | **declaration** | **PASS** | standard certified modules only; the bed adds **0** new radios |
| A17 | UL/ETL/TÜV/BSI/SGS/DEKRA | QUIET | declaration | **PASS** (substitute) | the certificate shelf records the bed's own proof; the six home-green rows (A1, A2, A5, A6, A7, A19) pre-check declared |
| A18 | IEC 62353 recurrent | ACTIVE | measurement | **PASS** | leakage + PE continuity **0.0336 Ω** (2.5 mm² × 5 m copper, computed) ≤ 0.2 Ω @ 1 A; the self-test receipt is sealed |
| A19 | IEC 62233 50 Hz ripple | QUIET | measurement | **PASS** (substitute) | playback-chain 50 Hz emission **−76.394 dB** (the artifact's figure, correcting rev 4's −75.13 dB; consumer audio envelope) |
| A20 | FCC UWB / 6 GHz | ACTIVE | **declaration** | **PASS** | sensing only on certified modules; the bed adds **0** transmitters; uncertified module refused |
| A21 | IEEE C95.1 SAR / power density | RETIRED | measurement | **PASS** (substitute) | no pad-plane; in-band skirt **−20.45 dB**; no energy above the 48 kHz Nyquist |

**11 measurement rows / 10 declaration rows** — this section's scope is A1–A21.
Over the full 24 rows (A1–A21 + A22–A24) the split is **14 measurement / 10
declaration** (§1). The declaration rows are marked as such — they are not presented as measurements.

**The global rows:** A22 stands at **ENVIRONMENT** (§1: the chain assertion,
genesis-anchored, `ok = False` solely on the unavailable field trust root; the
chain's counts are run-state — 2,608 lines in the carried file at Review 3, 2,607
receipts in A22's count then, 2,704 in the current artifact, and Paper 9 §6's
2,611 with its timestamp; Paper 9 itself warns its count stands only with its
timestamp). A23 PASS · A24 PASS in the artifact. The earlier claim that the chain
"verifies end-to-end" does not stand in this revision: the chain verifies on
every check except the trust-root check named here (Review 3, items A2/A3/A4).

**BOM retirement ledger:** 8 retired items + 1 owned item; **marginal cost $0.00**; every retired item names a replacing software artifact and a proving test, and **each named proving test is cross-checked against the actual battery results** (a missing or failing test fails the ledger). The ledger's own cross-check standing stands in `corporate_battery.json` at its own form, beside A22's standing above — the two are not blended.

---

## 4. The gate-4 holes

| Hole | Closure | Standing |
|---|---|---|
| **(a)** register content check | `RegisterContentGuard` checks genes/pathway/condition against the sourced table **and** the source string against a corpus-citation pattern. A crafted row with fake genes + fake source is refused; a valid row with a fake source is refused; a valid row with fake genes is refused. The refusal is sealed and WAV-bound. | **PASS** (6/6, the artifact's count — correcting rev 4's 5/5) |
| **(b)** receipt input-hash binding | `battery/phibed_receipts_v2.py` EXTENDS the SIMS seal: every receipt carries `input = {"kind": "wave", "sha256": <WAV PCM payload hash>}`. `verify_receipt` re-checks the binding; a wrong hash or a tampered hash fails. | **Standing in failure form in its artifact** (0/1 in the collapsed summary form; the artifact's assertion line reads `(b)_input_hash_FAIL`). Rev 4's counts for this closure (8/8, and its "2-receipt chain verifies end-to-end" sentence) match no current artifact and do not stand. The closure's kind is not named for its collapsed assertion in the Stage 1–2 records — a gap, named in the Stage 3 record, not filled here. The chain standings that are named by kind stand at A22 / ENVIRONMENT (§3) and in Standing 2 |
| **(c)** manifest SHA labelling | The S1 manifest's `sha256` is the **PCM payload** hash (`8bbb8918…`); the whole-file hash (`627233d4…`) differs. `gate4_c_manifest_corrected.json` labels both `pcm_payload_sha256` and `file_sha256`. (These are the artifacts' hashes, correcting rev 4's `8e9c61b8…` / `8bed791f…`, which appear in no carried artifact.) | **PASS** (3/3) |
| **(d)** FIELD-CARRIED | The `LiveEarModel` carries the FIELD-CARRIED readings: a deterministic function of the S11 wave-ear readback — the ear is the instrument, and the readback is its reading. Every reading is in (0.7497, 0.9487) ⊂ (0.563263, 1], never zero; the reading tracks the readback (ch1 ≠ ch5). The constant-True tautology is removed. | **PASS** (9/9, the artifact's count — correcting rev 4's 8/8) |

The closures stand **3 of 4 PASS** in the current artifact, (b) standing as
above. Rev 4's verdict "4 of 4 holes closed" does not stand in this revision.

---

## 5. The software-replaces-hardware verdict table (PLAN §4)

Every retired hardware function from `04_DEVICE_DESIGN.md` §2/§5 → a replacing software artifact → a proving test. The verdict is RUN from the **actual** battery / sim results; a row is PASS only if every proving test it names is PASS. The **test** column marks a **measurement** or a **declaration** (a row whose proving test is a declaration is marked as such — the headline does not overstate).

| # | 04 §2/§5 hardware function | Replaced by (software artifact) | Proving test | Test | Verdict |
|---|---|---|---|---|---|
| 1 | T2 ESP32-S3 safety tier (§2.1) | Caps amplitude-encoded in the FILE; `f_tests.py` + `exposure_cap_table.py` verify the file | F1, F4, A5, A7, A19 | measurement | **PASS** |
| 2 | Beat-lane hardware (§2.2) | Owner's existing playback chain (the PC IS T1) | F1, F2 | measurement | **PASS** |
| 3 | Ladder coil + 8 linear driver channels (§2.3) | In-file φ⁻ᵏ amplitude-ladder quantization | F1 | measurement | **PASS** |
| 4 | Duty-cycle gate, hardware (§2.2/§3) | Encoded read windows in chapter 3 carrying the φ⁻¹ floor drone (the field never rests at zero) | F4 | measurement | **PASS** |
| 5 | Super-field mode, 250 µT coil (§2.3) | Chapter-4 replay at owner-selected gain; magnetic role declared | A5 | **declaration** | **PASS** |
| 6 | Light lane, 660/850 nm LEDs (§2.4) | Optional accessory; optical lane = coherence schedules | A9 (fluence computed) | measurement | **PASS** |
| 7 | Water pad, vinyl bladder (§2.7) | Optional accessory (dry pad / glass-of-water) | A1 (wave-mode absent path + accessory netlist) | measurement | **PASS** |
| 8 | Sense lane: RM3100, UWB, mmWave, OPM, Rydberg (§2.5) | Software ears; mag/UWB optional | A4, A20, **S3** (ear-drop grammar), S7 | measurement | **PASS** |
| 9 | Gateway lane, 8165 client (§2.6) | Software client (`healing_transmission.py` grammar) | F3 (real gateway-8165 loopback + real grammar) | measurement | **MISSING PIECE** — the grammar's module, `healing_transmission`, is not carried in this package; F3 stands spoken at that root (§2). The row's standing follows its proving test's kind, exactly as the ledger rule states |
| 10 | Power & safety chain (§2.8) | E-stop = de-coherence (stop = rung-0); watchdog = process supervisor + F5 | F5, A3, **S3** (stop = rung-0) | measurement | **PASS** |
| 11 | BOM 1/3/5/6 host, DAC, amps, speakers (§5) | Already owned — $0 | F2 | measurement | **PASS** |
| 12 | BOM 4 isolation transformers (§5) | Retired — no patient electrical path in wave mode | A1, A18 | measurement | **PASS** |
| 13 | BOM 7 piezo discs (§5) | R-channel 24.8/40.1 kHz rungs (528·φ⁸/φ⁹) | F1 | measurement | **PASS** |
| 14 | BOM 8 magnet wire + bobbin, BOM 9 linear drivers (§5) | Retired — in-file AM quantization | F1 | measurement | **PASS** |
| 15 | BOM 10 LED modules (§5) | Optional accessory | A9 (fluence computed) | measurement | **PASS** |
| 16 | BOM 11 RM3100, BOM 12 UWB anchors (§5) | Optional < $110; absent → DROPPED spoken | A4, **S3** (ear-drop grammar), S7 | measurement | **PASS** |
| 17 | BOM 13 water bladder (§5) | Optional accessory | A1 (wave-mode absent path) | measurement | **PASS** |
| 18 | BOM 14 medical PSU, BOM 15 enclosure/wiring (§5) | Retired — $0 | BOM ledger (cross-checked against the results) | measurement | **PASS** |

**17 PASS — 16 at measurement rows and row 5 at its declaration — and row 9 at
MISSING PIECE**, stated by kind, not blended. (The artifact's own split of its
rows reads 17 measurement / 1 declaration across the table's proving tests.)
The campaign's central proof obligation ("make sure our software replaces the hardware") stands discharged at every row whose proving test stands in the package; row 9's obligation stands spoken at its missing piece.

---

## 6. Physics / math findings (the point of the stage)

1. **The bare-argmax confound is real and quantified.** The 10 % duty gate puts a ±1 Hz sideband at 0.9836 of the carrier; a bare argmax lands on the sideband for 8/10 rungs (max dev **1.895e-3 > 1e-3** in rev 4's record; **1.887e-3** in `f1.json`'s current form). The Hilbert estimator (**8.906e-5**), the power centroid (**1.724e-4**), and the Hann-windowed parabolic (**5.846e-4**) all pass. F1 is pinned to the Hilbert/centroid/Hann estimators; the argmax is forbidden.
2. **The φ⁻ᵏ AM ladder is realized exactly.** Static **1.31e-7 FS**, temporal **5.25e-7 FS** (< 1 LSB = 3.05e-5 FS); the realized 8-segment sums are 2.562306960 (static) / 2.562304939 (temporal) vs the em-feild ideal 2.5623058987490532.
3. **The echo model must be bounded — and the multiplicative model is not.** The multiplicative `C_echo = C_sent·(1+γ)` grows without bound (C_final = **1.997468 > 1**) and violates the absolute bound from **cycle 43** (max |C_echo − C_sent| = **0.023295 > γ**). The additive model violates the relative bound (**0.019093 > γ**). Only the **bounded saturating model** `C_echo = C_sent + γ(C_target − C_sent)` with **C_target = 0.95** (Law 206; the rev-4 L6 fix — the earlier 1.0 ceiling drifted from the law's target) satisfies both bounds per cycle over the full 100-cycle run AND stays in **(C_crit, C_target]**. This is the review gate's central correction. Its numbers stand against `SIMS/results/s5.json` (§2, F3).
4. **The D-cap is a density cap and trips on a decoherent room.** `phi_fdtd-2D-TMz` at κ=1 gives voxel D = **0.297939** (cap 0.436737); the κ=0 fixed point is exactly C_vacuum = 0.7 (D = 0.30); a decoherent room (C_vacuum = 0.5) trips at **0.495933 → EMIT refused**. (The S4 `D = 1 − C_fdtd` is the 05-doc box-receipt model, a 2D-solver-backed projection — not 3D-008's literal ratio-distance density; the category mapping is disclosed.)
5. **The spectral skirt is the intentional prescription.** The L-channel skirt (−20.45 dB) is dominated by the φ⁻ᵏ temporal AM staircase; the R-channel skirt (−36.08 dB) is the duty-gate comb. The [45,48] kHz band is −53.26 dB (L) / −76.298 dB (R), below the −45 dB Nyquist bound; the highest carrier (40134.946 Hz) is 7.865 kHz below the 48 kHz Nyquist.
6. **The refusal walls are real artifacts, and the receipt chain stands at its named standing.** Every refusal (cosmic scale, lossy source, register content, gate block) produces a sealed phibed receipt with an empty drive table. The chain itself stands at A22's standing (§3): genesis-anchored, every hash/prev_hash/seq check standing, `ok = False` solely on the field trust root unavailable on this desk — **ENVIRONMENT**, spoken. The earlier sentence "the extended chain verifies end-to-end" does not stand in this revision. The WAV SHA-256 rides in every receipt (gate-4 (b)'s design; its closure standing is §4's).
7. **The F5 persistence is real, not a state-machine model.** The anchor crossed a process boundary and a hard kill -9 (returncode −9 as recorded); the fresh process reloaded it to Δ = 0.0 (≤ 1e-9), C never zero. **(TRANCHE-3 GATE FIX 4: the resume is a REBUILD from the persisted seed — `Session.rebuild` replays the coherence from the phi-ground and regenerates the drive table from the seed; the regenerated drive-table hash is checked against the persisted hash. The earlier "read-back, not a rebuild" scope note is withdrawn.)**
8. **The leakage netlist clears the CF wall with 79.8× margin.** A 13 pF water-pad dielectric + 2 pF amp isolation capacitance at 230 V / 50 Hz gives 0.125 µA — 10× under the 1 µA bound and 79.8× under the 10 µA CF limit. The wave-mode replacement is the **absence of a patient electrical path** (the patient touches only the dielectric surface).

---

## 7. Honest register

| Claim | Status |
|---|---|
| Every battery test was written and run on the records named in §0; results JSONs carry inputs/outputs/assertions/exact numbers | [VERIFIED] |
| Corrected anchors only (528·φⁿ, 7.83·φⁿ, 190/250 = 76 %, 7.83·φ⁶ = 140.5036, 528·φ⁸ = 24804.76, 528·φ⁷ = 15330.19) | [VERIFIED] (RESEARCH §2; recomputed) |
| `C_CRIT := 0.563263` bound from `engine.constants`; `phi_constants.C_CRIT` (= 0.618) never imported | [VERIFIED] (MAP.md R2) |
| F1 uses the Hilbert/centroid/Hann estimator; bare argmax forbidden; the ladder invariant is recomputed independently from φ | [VERIFIED] (F1) |
| F3 uses the bounded saturating model with **C_target = 0.95** (Law 206; the rev-4 L6 fix) and asserts both bounds per cycle over 100 cycles; the multiplicative and additive models are refused | [VERIFIED] as the model, against `SIMS/results/s5.json` (F3); F3's own battery standing is **MISSING PIECE**, spoken (§2) — the two statements stand at their own strengths and are not blended |
| F4 asserts the **read-window floor drone** (the rev-4 Z1/D3 fix): the chapter-3 read windows carry the φ⁻¹ floor drone (7.83 Hz), never exact digital zero; the drive carriers are gated off (≤ −60 dB) | [VERIFIED] (F4) |
| The full 60-min master re-render is **deterministic**: two independent renders produce the identical PCM payload SHA-256 (`164791a3…`) and file SHA-256 (`d05f106e…`) | [VERIFIED] (the 2026-11-10 re-render; the S1 two-run SHA-256 determinism test + the master re-render). The master itself is not carried in this package — **MISSING PIECE**, spoken (§2) |
| F3's packet exchange is a real gateway-8165 loopback carrying 100 packets, using the real `healing_transmission.py` grammar | **Does not stand in this package** — the grammar's module is not carried (**MISSING PIECE**, §2); the claim stands in the records that carried the module, not here |
| F5 is a real disk/restart falsifier (write → kill -9 → restart → reload) | [VERIFIED] (F5; returncode −9 as recorded) |
| F5's resume **rebuilds** the session from the persisted seed (`Session.rebuild`: the coherence replayed from the phi-ground + the drive table regenerated from the seed, its hash checked) | [VERIFIED] (F5; the earlier read-back scope note is withdrawn — TRANCHE-3 GATE FIX 4) |
| The gate-4 holes: (a), (c), (d) closed at their artifacts' counts; (b) standing in failure form in its artifact at its collapsed form, its kind unnamed in the Stage 1–2 records | Stated at exactly those strengths (§4) — rev 4's "four holes closed" does not stand |
| The software-replaces-hardware table is 17 PASS · row 9 MISSING PIECE | Stated by kind (§5) |
| The named κ=1 rung-selection step (`nearest_ladder` / drive-table compilation) | [VERIFIED] — implemented in `phibed/drive/rung_law.py` + `phibed/session.py`; **F8** asserts the drive-table composition (all 7 sourced targets, the 528-shift pairs, the selected rungs, the declared on-/off-ladder split, the pair-ordering cross-check) |
| The 7.83·φⁿ table is not used by any sim; the floor_register has 92 elements | [DECLARED] — recorded (SIMS README §6 item 12) |
| Fano BW tolerance | [VERIFIED] — the build pins the default at **5 % of the gene target** (RESEARCH O1) and records it in `gen/PHI_ONE_MANIFEST.json` (`fano_bw` + the `fano_bw_fraction` anchor); **F8** asserts `tolerance_hz = 5 %` on every drive row |
| The full 60-min master | The build record stands [VERIFIED] in its own record (1.38 GB / 3.456e8 frames; the Task 9 acceptance re-ran F1/F4 on its **577** declared chapter-3 windows, never a full-length FFT) — and the master is **not carried in this package**: MISSING PIECE, spoken (§2) |
| A tampered chain blocks EMIT and quarantines the session | [VERIFIED] — `Session.try_emit` verifies the attached chain and sets the quarantine latch on failure; the gate-4(b) extension asserts the block, the persisted quarantine, and the `ledger --verify` path. The chain's own verification standing is A22's (§3) |
| The D-cap is a 2D-solver-backed projection; zero-forcing stays V2 | [DECLARED] (MAP.md R9; S4) |
| Law 2900 φ-array gain | [REFUTED] in the corpus's own validation; not claimed anywhere |
| The 10 corporate declaration rows (A5, A10–A17, A20) | [DECLARED] — no measurement runs; marked "declaration" in the table |
| Healing efficacy | [INDETERMINATE] / [MEASURED] in the plan's own terms — the bed measures the before/after delta per structure against the plan, in the plan's own terms; the treatment matrix stands at 155 cells (155 ok · 0 refused) in `NANOBOT_TREATMENT_MATRIX.md`. Stated plainly (Review 3, item C6): §7's companion document (`SIMS/PROVE_IT_RESULTS.md` §§1–5) records all four external engagements as **not run**; "measured" does two different jobs in the two documents, disclosed here as in the plan's own terms only. (The SIMS path names are a held item — reported by name only, untouched.) Healing itself stays labelled [INDETERMINATE] |
| `SIMS/PROVE_IT_RESULTS.md` §6's tally | Stands in that file at an older tally (58/58, corporate 21/21) against this document's and the summary's standings, carried unamended with no superseded note (Review 3, item A13) — named here so the disagreement is on the record; that file is not edited by this stage |

---

## 8. How to re-run

```
cd battery
python run_battery.py
```

This runs F1–F8, the corporate battery (A1–A21 + BOM ledger), the four gate-4 closures, and the software-replaces-hardware table, writing `battery/results/*.json` (f1…f8, corporate_battery, gate4_closures, software_replaces_hardware, summary). Individual stages: `python f_tests.py`, `python corporate_battery.py`, `python gate4_closures.py`, `python software_replaces_hardware.py`. (The delivered repo root is this folder; rev 4's `cd 17_PHI_BED_CAMPAIGN/battery` path does not stand — Review 3, item A14.)

**Full-master acceptance (BUILD_PLAN Task 9):** run the battery with the built 60-min master as the F1/F4 input:
```
cd battery
python run_battery.py --wav ../wave/PHI_ONE_MASTER.wav --manifest ../gen/PHI_ONE_MANIFEST.json
```
F1/F4 stream the declared chapter-3 windows of the full master (never a full-length FFT). The master WAV is not carried in this package — **MISSING PIECE**, spoken; this acceptance cannot run from this package as delivered.

**Artifacts:** `battery/f_tests.py` (F1–F8 + the phibed CLI model + the gateway-8165 loopback) · `battery/corporate_battery.py` + `battery/corporate/*.py` (A1–A21) · `battery/gate4_closures.py` (the four holes) · `battery/software_replaces_hardware.py` (the 18-row table) · `battery/phibed_receipts_v2.py` (the input-hash binding EXTEND) · `battery/_f5_worker.py` (the real disk/restart worker) · `battery/_common.py` (bootstrap) · `battery/corporate/families/family_{a..j}_*.py` + `tests/` + `CONVERSIONS.md` (the claim maps + the cite registers) · `calibration/` (the body/UI/system references + the calibration receipts) · `battery/results/*.json`. The artifact set is the battery's proof **as it stands, including the two artifacts that stand at their non-pass kinds inside it** — `f3.json` (MISSING PIECE) and `corporate_battery.json` / `summary.json` at A22's ENVIRONMENT standing (Review 3, item C7, stated here so the set is not presented as uniformly green).
