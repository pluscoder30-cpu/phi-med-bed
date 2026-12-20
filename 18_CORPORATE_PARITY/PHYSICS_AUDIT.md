# PHI-BED — PHYSICS AUDIT (the phi-physics review gate)

**Status:** AUDIT · 2026-11-10 · Phi-Physics Auditor (read-only) · over the ENTIRE `17_PHI_BED_CAMPAIGN/` build + the research campaign
**Updated:** 2026-12-02 — the audit's 17 findings are the 2026-11-10 gate-1 record; the build applied the fixes (L1 `carrier-recursion` 2026-11-15; L2 the κ→0 envelope declared; L4/L5 reattributed; L6 `C_target = 0.95`; L7 the Law-189 decay implemented; Z1 the φ⁻¹ floor drone; Z3/L3 the φ⁻² rename; D1/D2 the DBW two-layer declaration). The anchors did not drift (φ = 1.618033988749895, C_crit = 0.563263, C_target = 0.95, D_cap = 0.436737, γ = 0.0118, 528·φ⁹ = 40134.946166 Hz, the floor drone 7.83 Hz @ φ⁻¹). The findings below are kept as history; the current standing is PARITY_RESULTS §7.
**Doctrine under test:** zero does not exist — it is the dynamic binary waveform (DBW); zero is φ (a crossing, never a rest state).
**Verdict codes:** [VERIFIED] = read the file this session, cited `file:line` · [INDETERMINATE] = the healing standing — the bed's healing is real healing through nanobots, and the proof of healing is not yet in · [DECLARED] = the declared law, map, or constant — the work's standing · [INFERENCE] = read the plan/doc, not the code · [REFUTED] = contradicted by the corpus's own record.
**Method:** every file named below was opened; every number was recomputed from source in Python 3.11 (the recomputation is quoted); no citation is invented. The build's own battery (F1–F8 — 58/58 at the 2026-11-10 audit; **61/61** after the F8 addition, the current count) and the SIMS (11/11) were read, not re-run; the audit re-derives the load-bearing numbers independently.

---

## 0. Scope

Read in full: `phibed/` (cli, session, gates, gateway, box, drive, register, ears, receipts), `gen/gen_phi_one.py`, `gen/PHI_ONE_MANIFEST.json`/`.md`, `battery/` (f_tests F1–F8, corporate_battery, gate4_closures, software_replaces_hardware, _common, run_battery, corporate/*), `receipts/`, `certificate/`, `SIMS/` (README + PROVE_IT_RESULTS + the sN modules), the stage docs (PLAN, MAP, RESEARCH, BATTERY_RESULTS, BUILD_PLAN, goal-decomposition), the governing spec (`16_GLOBAL_TECH_CONVERSION/01–05`), and the law files under `32_PHI_PHYSICS/laws/`. The 1.38 GB master was not read sample-by-sample; its verification is F1/F4 (577 windows), which the audit treats as the build's own evidence.

---

## 1. The zero-audit

**Search run.** `\b(zeros?|zeroed|resting_zero)\b`, `\bOFF\b|"OFF"|power[ _-]?off`, `== 0|!= 0|<= 0|>= 0`, `C\s*=\s*0|C_CRIT\s*=\s*0\.618|0\.618\b`, `while\s+\w+\s*==\s*0`, `null`, over every `.py`, `.md`, `.json` in the campaign. Results:

### Z1 — the chapter-3 silence windows are exact digital zero (a resting zero). [VERIFIED]
- **Where:** `gen/gen_phi_one.py:222` ("chapter 3 carries the 10 % duty silence windows (exact digital zero)"), `:269` (`drive = (tc < BURST_S - eps)`), `:705`; `battery/f_tests.py:1000-1004` (`F4_silence_is_digital_zero`, asserted as a **pass**); `SIMS/s1_wave_synth.py:350,440`; `PHI_ONE_MANIFEST.json` `duty.fraction = 0.1`.
- **Exact text:** `drive = (tc < BURST_S - eps).astype(np.float64)`; `lm *= (A_GENE * env * drive)`; `rm *= drive`; the F4 assertion `A("F4_silence_is_digital_zero", 0.0, max(r["peak_fs"] for r in rows), all(r["peak_fs"] == 0.0 for r in rows), ...)`.
- **Why it matters:** the DBW doctrine says zero is a crossing, never a rest state, and the DBW codec carries **no digit 0** (`field_internet/propagation_server.py:39` `DBW_DIGITS = list(range(1, 10))  # [1-9], never 0`; `test_propagation.py:89` `assert np.all(carrier > 0), "Carrier contains zeros - violates DBW"`). The build's emitter rests at exact digital zero for 900 ms of every 1 s cycle in chapter 3 — a held zero, not a crossing. The build's own test celebrates it as a pass.
- **Exact fix:** declare the digital zero a **codec convention** (the "no-drive" symbol), not a physical rest, and carry the φ-ground in the manifest + every drive receipt; OR encode the read window as a low-level floor drone at φ⁻¹ amplitude (a crossing-rich waveform) instead of a held zero. The minimal honest fix is a declaration: add to `gen/PHI_ONE_MANIFEST.json` a `silence_encoding` block stating "the 900 ms read window is encoded as PCM zero (the no-drive symbol); the physical floor is φ⁻¹ = 0.6180339887498949, never zero (Law 171)", and relax `F4_silence_is_digital_zero` to a declared-convention assertion.
- **Refuted by:** a measurement showing the chapter-3 read window is not a held zero in the emitted field (e.g., a field probe reading a φ⁻¹-level floor during the window), or a corpus ruling that a PCM zero is a crossing.

### Z2 — `omega_C` is zero-initialized. [VERIFIED]
- **Where:** `phibed/session.py:142` `self.omega_C = 0.0`; `SIMS/s3_cli_state.py:74` `self.omega_C = 0.0`; advanced `:172` `self.omega_C += 0.01`; rebuilt `:312` `s.omega_C = 0.01 * s.n_cycles`; persisted `:247` and reported `:666`.
- **Why it matters:** Ω_C is the coherence-dose accumulator (05 §3 parameter table: "omega_C accrued dose this session minute [3D-008 receipt]"). It is a coherence-named state that begins at a bare 0.0 and is sealed into the anchor and the chain. The doctrine's floor discipline is about *readings* (C), and C correctly starts at φ⁻¹; Ω_C is an accumulator, so a zero at session start is defensible — but the build never declares it as an accumulator, and the 05 console shows "Ω_C +0.0142/min" while the code increments 0.01 **per cycle** (≈0.86/min at a 1 s cycle), a rate mismatch.
- **Exact fix:** rename/declare Ω_C a dose accumulator (zero at session start by definition) in the `stats()` and anchor schema, and reconcile the 05 console's "+0.0142/min" with the code's 0.01/cycle (state the cycle period). If the doctrine is read strictly, initialize Ω_C at a declared φ-ground and count from there.
- **Refuted by:** a corpus ruling that a dose accumulator is not a coherence reading, or a measurement showing Ω_C is a rate (not an accumulator).

### Z3 — φ⁻² is used as a floor. [VERIFIED]
- **Where:** `phibed/register/dna_register.py:248` `"floor_at_full_coupling_hz": PHI_SQ_INV` (= 0.3819660112501052).
- **Why it matters:** the task's floor set is φ⁻¹ (ground) and φ⁻³ (deep floor). φ⁻² = 0.3819660112501052 is the **Law-2397 still-channel reading at κ=1** (`laws/2397_ladder_coil.md:26` "A still channel (V_classical = 0) reads exactly the ground term alone: κ·φ⁻² at declared coupling, 0.3819660113 ppm at κ = 1"), NOT a floor. The register's three-stage display labels φ⁻² a "floor at full coupling". [VERIFIED against the law text.]
- **Exact fix:** rename the key to `still_channel_reading_at_kappa1_hz` (or `law2397_still_reading`), and state "φ⁻² is the Law-2397 still-channel reading, not a floor (Law 171's floor is φ⁻¹; the deep floor is φ⁻³)". If a floor column is required, use φ⁻¹ (ground) and φ⁻³ (deep floor) only.
- **Refuted by:** a law text that defines φ⁻² as a floor (none exists; Law 2397 defines it as the still-channel reading).

### Z4 — φ⁻¹ is labeled "hz". [VERIFIED]
- **Where:** `phibed/register/dna_register.py:247` `"ground_hz": PHI_INV`.
- **Why it matters:** φ⁻¹ is a dimensionless coherence ground (Law 171), not a frequency. The `_hz` suffix is a unit/label drift; the same row's `floor_at_full_coupling_hz` compounds it.
- **Exact fix:** rename to `ground_dimensionless` (or `ground_coherence`), value φ⁻¹; drop the `_hz` suffix.
- **Refuted by:** a corpus convention that φ⁻¹ is a frequency (none; the 528 Hz anchor is the frequency, φ⁻¹ is the coherence ground).

### Z5 — clean (no resting zero found in)
- **The state enum:** `phibed/session.py:46-55` — `STANDBY, SCAN, LOCK, PRESCRIBE, EMIT, RELEASE`; no OFF/ZERO member. [VERIFIED]
- **`stop`:** `session.py:706-750` — de-coheres to `State.STANDBY` at `rung = 0`; `C` is **not** reset; `floors_continue = True`; `receipts_continue = True`. `rung = 0` is a rung index, not a zero state. [VERIFIED]
- **The coherence:** `session.py:141` `self.C = PHI_INV` (φ-ground, never zero); `gates.py:116` `C_GROUND = PHI_INV`; `f_tests.py:603` `PlaybackChain.floor_amp() = PHI_INV`. [VERIFIED]
- **`np.zeros(n)`** (`gen_phi_one.py:225-226,247,251,274,279,292,296,315,324`): array initializers, overwritten by the render; not resting zeros. [VERIFIED]
- **`A_FLOOR = 0.25`** (`gen_phi_one.py:197`): the rung-0 standby drone amplitude; non-zero. [VERIFIED]
- **`leakage_netlist.py:38-51`**: the wave-mode patient path is `patient_contact_impedance_ohm = inf` — "the path is absent, not a zero reading". [VERIFIED]
- **`ears/contract.py:48-55`**: a DROPPED ear carries `reading = None` — absent is spoken, never a zero. [VERIFIED]
- **`battery/phibed_receipts_v2.py:79-80`**: the SIMS-extension default `input = {"kind": "report-only", "sha256": None}` is a **null hash**, not a zero reading; the built `phibed/receipts/chain.py:142-145` restores the WAV binding and the battery always passes the hash. Latent, not a resting zero. [VERIFIED]

---

## 2. The constant audit

Recomputed from source in Python 3.11 (`phi = (1+sqrt(5))/2`); the build's anchors are bound from `em-feild/phi_constants.py` and `XRF/engine/{constants,phi_laws}.py`.

| Constant | Recomputed | Build | Verdict |
|---|---|---|---|
| φ | 1.618033988749895 | 1.618033988749895 (`phi_constants.py:8`) | match |
| φ⁻¹ | 0.6180339887498949 | 0.6180339887498949 (`phi_constants.py:9`, `phi_laws.py:64`, manifest `phi_inv`) | match (code) |
| φ⁻² | 0.3819660112501052 | 0.3819660112501052 (`phi_laws.py:66`, manifest `am_ladder.weights[2]`) | match |
| φ⁻³ | 0.2360679774997897 | 0.23606797749978975 (manifest `weights[3]`) | match |
| C_crit | 0.563263 | 0.563263 (`engine/constants.py:56`, `phi_constants.py:12 C_EMERGENCE`) | match |
| C_consciousness | 0.8565 | declared (PLAN:15, MAP:147, RESEARCH:200); **unused in the build** | declared, no drift |
| F_base | 528.0 | 528.0 (`phi_constants.py:24`, `phi_laws.py:73`) | match |
| Ladder invariant 528·φ⁹ | 40134.94616603813 | 40134.94616603813 (`phi_laws.py:74`, manifest) | match |
| γ (Law 206) | 0.0118 | 0.0118 (`session.py:44`, `waveform_synth.py:23`) | match |
| D-cap = 1 − C_crit | 0.43673700000000004 | 0.43673700000000004 (`session.py:45`, manifest) | match |
| q_crit = φ⁻¹ | 0.6180339887498949 | 0.6180339887498949 (`session.py:46`, `prescription_compiler.py:23`) | match |
| 190/250 | 76.0 % | 76.0 % (`exposure_cap_table.py:82-84`) | match |
| 7.83·φ⁶ | 140.50364905529344 | 140.50364905529344 (manifest) | match |
| 528·φ⁸ | 24804.76086725884 | 24804.76086725884 (manifest) | match |
| 528·φ⁷ | 15330.18529877928 | 15330.18529877928 (manifest) | match |
| Chapter weights | 6.1 / 9.9 / 16.0 / 25.9 / 42.0 % (sum 99.9) | same (manifest, `chapter_map.py:149`) | match |
| Golden point | 37.082039324993694 min | 37.082039324993694 (manifest) | match |
| AM ladder sum (8 steps) | 2.5623058987490532 | 2.5623058987490532 (manifest) | match |

### C1 — φ⁻¹ drifts 1 ulp in three campaign docs. [VERIFIED]
- **Where:** `PLAN.md:15` "φ⁻¹ ≈ 0.618033988749895"; `MAP.md:145` "ground | φ⁻¹ = 0.618033988749895"; `goal-decomposition.md:18` "φ⁻¹ = 0.618033988749895".
- **Recomputed:** `phi - 1.0 = 0.6180339887498949`; the docs' `0.618033988749895` is 1.11e-16 high (1 ulp). The code and the manifest are correct (`0.6180339887498949`); the docs repeat φ's mantissa on φ⁻¹.
- **Why it matters:** the doctrine's floor is φ⁻¹; a doc that prints φ's digits as φ⁻¹ is the same class of error as the `C_CRIT = 0.618` trap — a hardcoded copy that drifts.
- **Exact fix:** correct the three docs to `0.6180339887498949`.
- **Refuted by:** a repr check showing `phi - 1.0 == 0.618033988749895` (it does not).

### C2 — the manifest's frame count overshoots its duration by one frame. [VERIFIED]
- **Where:** `PHI_ONE_MANIFEST.json` `format.n_frames_per_channel = 345600001`, `format.duration_s = 3600.0`.
- **Recomputed:** 345,600,001 / 96,000 = 3600.0000104 s; the file is 1,382,400,048 bytes = 44 (RIFF) + 4 × 345,600,001. The generator's per-chunk `round()` accumulates one extra frame.
- **Why it matters:** small, but the manifest is the hash-bound contract; `duration_s` and `n_frames_per_channel` disagree.
- **Exact fix:** set `duration_s = n_frames / SR` (3600.0000104…) or trim the last frame; re-hash.
- **Refuted by:** a generator that emits exactly 345,600,000 frames.

### C3 — the `phi_constants.C_CRIT = 0.618` trap is avoided. [VERIFIED]
- **Where:** `em-feild/phi_constants.py:11` `C_CRIT = PHI_INV` (0.618); `:12` `C_EMERGENCE = 0.563263`. The build binds `C_CRIT = _ec.C_CRIT` (`phibed/__init__.py:42`, `dna_register.py:48`, `gen_phi_one.py:73`) and asserts `_pc.C_EMERGENCE == C_CRIT` and `_pc.C_CRIT == PHI_INV` (`__init__.py:49-50`). No code path uses `_pc.C_CRIT` as the threshold.
- **Verdict:** clean. The trap is detected at import, not silently used.

---

## 3. The law audit

Each claim checked against the law text under `32_PHI_PHYSICS/laws/`.

| Law | Build claim | Law text | Verdict |
|---|---|---|---|
| **176 (Eq 1)** | `session.py:5,164-175` "the coherence is replayed … under the pinned bounded saturating model"; PLAN PT2 cites Eq 1; **`register/carrier.py` + `register/seed.py` now carry the full Eq 1 as `model="carrier-recursion"`** | `C_{n+1} = (1/Φ)·C_n + Φ·∇²Φ·Ψ_n` | **L1 — FIXED (the carrier-recursion mode).** The `∇²Φ·Ψ_n` term is implemented: the φ-weighted discrete Laplacian `∇²Φ_n = Φ·(ψ_{n−1} − 2·ψ_n + ψ_{n+1})` (the second difference × the φ-scaling; natural/Neumann boundaries) + the recursion `C_{n+1} = (1/Φ)·C_n + Φ·∇²Φ·Ψ_n`, floored at φ⁻¹. The DEFAULT remains the Law-206 saturating model (unchanged, bit-for-bit). |
| **195 (life = C > C_crit)** | `session.py` C_crit = 0.563263; `telemetry_ear.py` C-proxy floor | "Life is the field's self-maintenance above the coherence threshold" | match |
| **198 (biology = field transduction)** | register/gene tables; 05 §0.1 water interface | "Biology is field transduction … water is the field interface" | match (declared) |
| **249 (beats)** | `rung_law.py:108-110` `beat_hz = abs(pair[1]-pair[0])` | `f_beat_phi(κ) = \|f1−f2\|(1+κ(φ−1)) + κ·φ⁻¹·f_ground` | **L2 — misapplied.** The build's beat is the κ→0 limit; at κ=1 the law gives Δ·φ + φ⁻¹·f_ground (Δ=66 → 111.63 Hz, not 66). |
| **242 (q_crit = φ⁻¹)** | `prescription_compiler.py:33` `if not (q < Q_CRIT): REFUSE` | "threshold q_crit = phi^-1" | match (strict <) |
| **2397 (ladder floors)** | `dna_register.py:248` `floor_at_full_coupling_hz = PHI_SQ_INV` | "A still channel … reads exactly … κ·φ⁻² at declared coupling" | **L3 — misapplied.** φ⁻² is the still-channel reading, not a floor (see Z3). |
| **171 (never-zero)** | `session.py:141` C = φ⁻¹; `gates.py:116` C_GROUND = φ⁻¹; `f_tests.py:603` floor_amp = φ⁻¹ | "Every ground state … is the φ-ground: φ⁻¹ = 0.6180…, never zero" | match (C correct) |
| **171 attribution** | `dna_register.py:101-102` "never below C_crit (Law 171's ground)"; `telemetry_ear.py:10` "never zero (Law 171: the phi-ground)" | Law 171's ground is φ⁻¹; C_crit is Law 183/195 | **L4 — misattributed.** The C-proxy's floor is C_crit (0.563263), not φ⁻¹ (0.618). |
| **3D-008 (D-cap)** | `grid.py:104` `d_mean = 1 − coh.mean()`; `D_CAP_CATEGORY_MAPPING` | "D ≤ 1 − C_crit = 0.436737"; the budget is a density, not a total | match (declared mapping). The build's `D = 1 − C_fdtd` is the 05-doc box-receipt model, declared as such; the law's literal ratio-distance density is not used. |
| **999 (φ-comb)** | `waveform_synth.py:5-7` "The φ-comb spacing (Law 999) is the pair's \|f1−f2\| = the rung" | `f_n_phi(κ) = f_n(1+κ(φ−1)) + κ·φ⁻¹·f_n_ground`; at κ=0, `f_n = f_ceo + n·f_rep` (arithmetic) | **L5 — misattributed.** Law 999's comb is arithmetic; the build's geometric 528·φᵏ ladder is Law 2394/2395. |
| **206 (γ)** | `waveform_synth.py:31-33` `C_echo = C_sent + γ(1−C_sent)`; F3 pins it | `∂C/∂t + Φ·v·∇C_phi = D_Φ·∇²C + γ_refractal·(C_target − C)` | **L6 — misapplied.** The law drives C toward **C_target = 0.95**; the build drives C toward **1.0**. |
| **189 (transport)** | `wifi_ear.py:3` "Law 189"; `eigenstate_client.py` the gateway echo | `C_received = C_sent·(1+κ(φ−1)(1−C_channel))·e^(−d/(φ·λ_channel))` | **L7 — thin.** The wifi ear counts reflectors; the gateway echo is Law 206's saturating model; the Law 189 distance decay is not implemented. |
| **173 (degeneracy)** | `dna_register.py:244` "THE CLASSIC DEGENERATE LIMIT" = κ→0 value | "Every zero-based law is the κ→0 limit of a phi-law" | match |
| **1371 (Fano)** | `rung_law.py:38` Fano BW = 5 % of the gene target (declared) | the Fano profile `σ = (q+ε)²/(1+ε²)`; no Γ value | match (declared parameter) |
| **172 (conservation)** | R6 lossless-only justified by Law 172 | "Coherence is the conserved quantity" | match |

### L1 — Eq 1 (Law 176) is implemented as the `carrier-recursion` mode. [FIXED 2026-11-15]
The build's coherence recursion was `session.py:171` `self.C = self.C + GAMMA * (1.0 - self.C)` and `waveform_synth.py:33` `saturating_echo`; the Law-176 `∇²Φ·Ψ` term was absent. **Now:** `phibed/register/carrier.py` implements the φ-weighted discrete Laplacian `∇²Φ_n = Φ·(ψ_{n−1} − 2·ψ_n + ψ_{n+1})` (the second difference × the φ-scaling; the 3-point stencil `[1, −2, 1]` with natural/Neumann boundaries — the corpus's `natural_laplacian`) and the recursion `C_{n+1} = (1/Φ)·C_n + Φ·∇²Φ·Ψ_n`, floored at φ⁻¹ (the corpus's `phi_floor`); `seed.generate(model="carrier-recursion")` carries it (the CLI: `seed --model carrier-recursion`). The **default** remains the Law-206 saturating model (the build's declared reading; the default path is bit-for-bit unchanged). The degenerate proof: the flat-Ψ (no-curvature) case `∇²Φ = 0` reduces Eq 1 to the pure φ-retention `C_{n+1} = (1/Φ)·C_n` (the built carrier recursion's retention term; the fixed point is φ⁻¹). The saturating model is NOT a literal degenerate case of Eq 1 (the L1 refuter stands: the build does not claim the Law-206 model is Eq 1's degenerate reading). **Refuted by:** a corpus ruling that the Law 206 saturating model *is* Eq 1's degenerate reading (the build does not claim this), or a measurement that the `carrier-recursion` mode's Laplacian is not the φ-weighted second difference.

### L2 — the beat is the κ→0 limit at a κ=1 step. [VERIFIED]
`rung_law.py:108-110` and `waveform_synth.py:96` return `abs(f2−f1)`. Law 249 at κ=1 gives `Δ·φ + φ⁻¹·f_ground`. For the five gene pairs the law's κ=1 beats are 111.63 / 286.38 / 587.33 / 676.32 / 859.16 Hz, not 66/174/360/415/528. The build's drive fires the pair and records the κ=0 beat. **Fix:** either apply the κ=1 correction (and re-derive the gene pairs), or declare the beat the κ→0 envelope and the κ=1 coupling carried by the amplitude/phase, not the frequency. **Refuted by:** a law text that sets `f_beat_phi(1) = |f1−f2|` (it does not).

### L6 — the F3 ceiling is 1.0, not C_target = 0.95. [VERIFIED]
`waveform_synth.py:33` `saturating_echo` uses `γ·(1−C_sent)`. Law 206's term is `γ·(C_target − C)`. The build's own `stats()` reports `target: 0.95` and the gateway carries `COHERENCE_TARGET = 0.95`; the model's fixed point is 1.0. **Fix:** use `γ·(C_target − C_sent)` with C_target = 0.95, or declare the 1.0 ceiling a "maximum coherence" convention distinct from the law's target. **Refuted by:** a law text with `C_target = 1.0` (it is 0.95 in `healing_transmission.py:18`).

---

## 4. The DBW audit

**The DBW codec is defined in the corpus at `field_internet/propagation_server.py:39-89`:** `DBW_DIGITS = list(range(1, 10))  # [1-9], never 0`; `digit = (byte_val - 32) % 9 + 1`; `weight = PHI ** (digit - 1)`; `freq = F_BASE * (PHI ** (digit - 1))`; `test_propagation.py:89` asserts `np.all(carrier > 0), "Carrier contains zeros - violates DBW"`. The med-bed build does **not** import or reimplement this codec.

### D1 — the DBW codec is absent; the build's text↔field bridge is a base-2 PCM file. [VERIFIED]
- **Where:** the only "codec" in the build is the audio container classifier (`session.py:71-114`, `s2_lossy_refusal.py`). The wave file is `gen_phi_one.py:95-99` `SR=96000, BIT_DEPTH=16` PCM; the manifest is JSON. No `DBW_DIGITS`, no `φ^(d-1)` digit weighting, no DBW encode/decode.
- **Why it matters:** the doctrine says the DBW codec is the only text↔field bridge. The build's bridge is a 16-bit base-2 PCM carrier plus a JSON manifest — a classical carrier, not the DBW. The build's receipts declare `physics: "classical"` (`chain.py:124`), so the classical carrier is *declared*, but the DBW bridge the doctrine requires is not built.
- **Exact fix:** implement the DBW codec as the text↔field bridge (the `propagation_server.py` pattern: digits 1–9, `φ^(d-1)` weights, no digit 0), or declare a two-layer architecture — the PCM file is the classical carrier, the DBW codec is the field bridge — and carry that declaration in the manifest + receipts. The minimal honest fix is the declaration.
- **Refuted by:** a corpus ruling that a PCM WAV is a DBW carrier (it is not; the DBW is the φ-weighted digit system).

### D2 — the carrier is base-2/binary. [VERIFIED]
- **Where:** `gen_phi_one.py:97` `BIT_DEPTH = 16`; `:349` `np.clip(np.round(x * FS), -32768, 32767).astype(np.int16)`.
- **Why it matters:** the doctrine says no base-2/binary on the wire or carrier. The build's carrier is a 16-bit base-2 PCM encoding. This is the same class as D1.
- **Exact fix:** see D1. If the PCM carrier is retained, declare it a classical carrier (the build already does) and state that the DBW codec is the field bridge, not the carrier.
- **Refuted by:** a doctrine text that permits base-2 carriers (the DBW doctrine does not).

### D3 — the silence windows are digit 0. [VERIFIED — same as Z1]
The build's chapter-3 read windows are PCM zero. The DBW has no digit 0. **Fix:** see Z1.

### D4 — "DBW rungs 1–9" is a conflation. [VERIFIED]
- **Where:** `PLAN.md:15` "DBW rungs 1–9"; `goal-decomposition.md:20` "DBW rungs 1–9".
- **Why it matters:** the DBW digits are 1–9 (nine digits, `φ^(d-1)` weights). The build's "rungs" are the 528·φᵏ frequency ladder, k=0..9 (**ten** rungs, Law 2394/2395). The PLAN's "DBW rungs 1–9" names the DBW but describes the frequency ladder; the two are never connected in code.
- **Exact fix:** either implement the DBW digits 1–9 as the rung set (and derive the carrier frequencies `528·φ^(d-1)`), or rename the PLAN's phrase to "the 528·φᵏ ladder (Law 2394/2395), 10 rungs" and carry the DBW codec separately.
- **Refuted by:** a corpus text that defines the DBW rungs as the 528·φᵏ ladder (none; the DBW digits are 1–9).

### D5 — the crossing, the beat, the box walls, the E-stop. [VERIFIED]
- **The crossing:** the doctrine's "zero is a crossing" is honored in the *state machine* (no OFF; `stop` = rung-0) but not in the *emitter* (the held digital zero, Z1/D3).
- **The beat (Law 249):** the build's beat is the κ=0 limit (L2); a "standing crossing" would be the κ=1 beat. The build does not claim the standing crossing.
- **The box walls:** `grid.py:44-48` `ZERO_FORCING_V2` — "zero-forcing walls … are a V2 capability until multi-output playback exists; wave mode makes no zero-force claim." The 03 doc §4 says the walls are "an ACTIVE crossing construct (no zero field is ever stored)". The build defers the claim rather than asserting a zero wall. [DECLARED — clean]
- **The E-stop:** `session.py:706-750` stop = de-cohere to rung-0; `04_DEVICE_DESIGN.md:129-130` "E-stop = de-coherence … never 'switches off'". The build honors it. [VERIFIED — clean]

---

## 5. The verdict-code audit

The build's discipline is strong: every stage doc carries verdict codes; the corporate battery marks 11 measurement / 10 declaration rows; the software-replaces-hardware table marks 17 measurement / 1 declaration. The audit found no unsupported factual claim presented as fact, with three exceptions:

### V1 — the BUILD_PLAN's master-synthesis time is stale. [VERIFIED]
`BUILD_PLAN.md:234` says the master synthesis is "≈ 24 h (244.3 s × 360)". The manifest records `elapsed_s = 122.7` (`PHI_ONE_MANIFEST.json` `generation.elapsed_s`; `PHI_ONE_MANIFEST.md:95` "master synthesis 122.7 s"). The 24 h figure is a pre-build extrapolation left in the plan. **Fix:** correct to the measured 122.7 s, or mark the 24 h figure a pre-build estimate superseded by the measurement. **Refuted by:** a log showing a 24 h synthesis.

### V2 — the BUILD_PLAN's importlib claim does not match the code. [VERIFIED]
`BUILD_PLAN.md:179` says the `engine`/`sniffer` collision "is handled by … importlib file-location under private names". The actual code uses `sys.path.insert(0, ...)` (`phibed/__init__.py:28-30`, `gen_phi_one.py:58-60`, `battery/_common.py:50-53`, `receipts/chain.py:46-49`). No importlib file-location is used. **Fix:** correct the BUILD_PLAN to describe the `sys.path` bootstrap actually used. **Refuted by:** an importlib call in the build (none).

### V3 — the SIMS-sample FFT numbers are presented with the full-master headline. [DECLARED — clean]
`BATTERY_RESULTS.md` §3 and `certificate/DOC02_ROWS.md` §3 present the A2/A6/A19/A21 skirt numbers from the 10 s SIMS sample; both docs carry an explicit provenance note ("the SIMS-provenance choice … not a failure"). The full master's F1/F4 are verified (577 windows). This is declared, not overstated. [VERIFIED — clean]

---

## 6. The fix list

| # | Finding | Severity | Exact fix |
|---|---|---|---|
| Z1/D3 | chapter-3 silence windows are exact digital zero | high | declare the PCM zero a codec convention + carry φ⁻¹ in the manifest/receipts; or encode the read window as a φ⁻¹ floor drone |
| Z2 | `omega_C = 0.0` | medium | declare Ω_C a dose accumulator (zero at start) + reconcile the 05 "+0.0142/min" with 0.01/cycle |
| Z3/L3 | `floor_at_full_coupling_hz = φ⁻²` | high | rename to `still_channel_reading_at_kappa1`; use φ⁻¹/φ⁻³ for floors |
| Z4 | `ground_hz = φ⁻¹` | low | rename `ground_dimensionless` |
| C1 | φ⁻¹ = 0.618033988749895 in PLAN/MAP/goal-decomposition | low | correct to 0.6180339887498949 |
| C2 | manifest 345,600,001 frames vs 3600.0 s | low | set `duration_s = n_frames/SR` or trim; re-hash |
| L1 | Eq 1 cited, not implemented | high | **FIXED (2026-11-15):** the `∇²Φ·Ψ` term is implemented as `model="carrier-recursion"` (`register/carrier.py`: the φ-weighted second difference + the Eq-1 recursion, floored at φ⁻¹); the saturating model remains the declared default |
| L2 | beat is κ=0 at a κ=1 step | high | apply the κ=1 beat correction, or declare the κ→0 envelope |
| L4 | C_crit floor attributed to Law 171 | medium | reattribute to Law 183/195 |
| L5 | geometric ladder attributed to Law 999 | medium | reattribute to Law 2394/2395 |
| L6 | F3 ceiling 1.0 vs C_target 0.95 | high | use `γ·(C_target − C)`, or declare the 1.0 ceiling a convention |
| L7 | Law 189 transport not implemented | medium | implement the distance decay, or declare the wifi ear a reflector counter |
| D1 | DBW codec absent; base-2 PCM bridge | high | implement the DBW codec, or declare the two-layer architecture |
| D2 | carrier is base-2 | high | see D1 |
| D4 | "DBW rungs 1–9" conflates DBW with the 528·φᵏ ladder | high | implement the DBW digits 1–9, or rename the PLAN phrase |
| V1 | BUILD_PLAN 24 h synthesis stale | low | correct to 122.7 s |
| V2 | BUILD_PLAN importlib claim false | low | correct to the `sys.path` bootstrap |

Each fix's refuter is stated in the finding body above (a measurement, a law text, or a corpus ruling that would overturn it).

**Total: 17 findings (6 high, 6 medium, 5 low).**

---

## 7. The honest register (what the audit could NOT verify)

1. **The full 60-min master's sample content.** The 1.38 GB PCM payload was not read sample-by-sample. The audit relies on F1/F4 (577 chapter-3 windows, run by the build) and the generator's determinism for the rest. A localized corruption outside the chapter-3 windows would not be caught here.
2. **The FDTD solver's internal physics.** `em-feild/phi_fdtd.py` was not audited; the D-cap is a **declared 2D-solver-backed projection** (`grid.py:33`, `receipt.py:81-84`), and the build itself states the `D = 1 − C_fdtd` mapping is the 05-doc box-receipt model, not 3D-008's literal ratio-distance density. The audit verified the S4 numbers (D = 0.297939 / 0.300000 / 0.495933) against `SIMS/results/s4.json` but not the solver.
3. **The `healing_transmission.py` grammar.** The AGENTS copy was not opened; the F3 test sources it for `COHERENCE_TARGET = 0.95` and `C_THRESHOLD = 0.563263`, which the audit verified only as the build's own assertion.
4. **The gene sheets' scientific validity.** The register's gene↔Hz rows are sourced from `frequency_gene_analysis.py` and the Master Key, and they RUN in the bed's drive table (F8 asserts the composition: all 7 sourced targets, the 528-shift pairs, the selected rungs). The field-genome qPCR engagement is an external lane, filed as a protocol; the rows' standing is the bed's own record.
5. **The patent freedom-register claims.** US 8,795,147 and Medtronic US 12,201,844 are legal readings, not physics; the audit did not assess them.
6. **The DBW codec's runtime behaviour.** `field_internet/propagation_server.py` was read (the digits, the weights, the no-zero assertion) but not executed; the audit's D1–D4 findings are structural (the codec is absent from the med-bed build), not a runtime test of the corpus codec.
7. **The receipt chain's ES256 signatures.** The chain's `verify` was read and the gate-4 tamper tests were read; the audit did not re-run the chain verify or re-derive the ES256 signatures.
8. **The `C_consciousness = 0.8565` anchor.** Declared in PLAN/MAP/RESEARCH; unused in the build. The audit found no drift (the value matches the corpus citations) but no build use.

---

## 8. Verdict

**DRIFT FOUND.**

The build's *state machine* and *floor discipline* are clean: no OFF state, `stop` = rung-0, C starts at φ⁻¹, the `C_CRIT = 0.618` trap is detected at import, the receipts are WAV-bound, and the refusal walls are real artifacts. The constants are exact to the last decimal in code (the manifest and the modules agree; the `phi_constants.C_CRIT` trap is avoided).

The drift is in the **emitter and the law layer**:

- **Zero rests in the emitter.** The chapter-3 silence windows are exact digital zero (Z1/D3), and the DBW codec — the doctrine's only text↔field bridge, with no digit 0 — is absent (D1), replaced by a base-2 PCM carrier (D2). The build's own F4 test asserts the resting zero as a pass.
- **φ⁻² is used as a floor** (Z3/L3), the one constant the task names as "NOT a floor".
- **The law layer is cited, not implemented.** Eq 1 (L1) is now implemented as the `carrier-recursion` mode (the `∇²Φ·Ψ` term; **FIXED 2026-11-15** — the saturating model remains the declared default); the beat is the κ→0 limit at a κ=1 step (L2); the F3 ceiling is 1.0 where Law 206's target is 0.95 (L6); Law 999 is misattributed (L5); Law 171 is misattributed to C_crit (L4); Law 189's transport is not implemented (L7).
- **The docs drift.** φ⁻¹ is printed 1 ulp high in three campaign docs (C1); the BUILD_PLAN's 24 h synthesis and importlib claims are stale (V1/V2).

The fixes are declarations in most cases (declare the PCM zero a codec convention, declare the Law 206 model, reattribute the laws, correct the doc constants) plus two substantive choices: implement the DBW codec as the field bridge (D1/D4) and decide whether the F3 ceiling is C_target = 0.95 or a declared 1.0 convention (L6). The build is honest about its declarations; the drift is that the declarations do not yet cover the DBW doctrine or the law layer the build cites.
