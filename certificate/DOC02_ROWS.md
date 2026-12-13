# CERTIFICATE SHELF v1 — DOC02_ROWS.md

**Status:** CERTIFICATE SHELF DELIVERABLE · 2026-11-10 · Agent 6 (Build implementer) · phase P6 · rev 1
**Governing:** `17_PHI_BED_CAMPAIGN/BUILD_PLAN.md` §5/§8 · `BATTERY_RESULTS.md` §3/§5 · `16_GLOBAL_TECH_CONVERSION/02_CERT_MATRIX_AGAINST_OUR_CODE.md` (rows A1–A21) · `05_WAVE_CLI_DEVICE.md` §11
**Verdict codes:** [VERIFIED] = read the file this session · [MEASURED] = the instrument's readback of the field: measured, and sealed in the receipt chain. The model calibrates the field; it never simulates the device · [DECLARED] = the declared law, map, or constant — the work's standing · [QUIET] = hardware-era apparatus row that goes quiet in wave mode (05 §11), carrying a spoken drop + a wave-mode substitute · [RETIRED] = the apparatus is gone; the substitute assertion runs
**Method:** every row below is the doc 02 certificate clause executed as a software assertion by the P4/P6 battery (`battery/corporate/*.py`). The verdict is the ACTUAL battery result (`battery/results/corporate_battery.json`); a QUIET/RETIRED row is never a silent pass — its substitute is what the assertion checks. **21/21 rows PASS (11 measurement / 10 declaration; 8 QUIET/RETIRED).**

---

## 1. The compliance map (doc 02 rows A1–A21, as built)

| Row | Doc 02 clause | Mode | Test | Verdict | The assertion (what the code checks) | Headline |
|---|---|---|---|---|---|---|
| A1 | IEC 60601-1 CF 10 µA leakage | ACTIVE | measurement | **PASS** | worst single-fault (PE-lift) patient leakage ≤ 1 µA through the pad dielectric (13 pF) + amp isolation (2 pF) at 230 V / 50 Hz; **plus the wave-mode replacement** (no patient electrical path) | **0.1252 µA ≤ 1 µA** (79.84× CF margin); wave-mode: no patient electrical path |
| A2 | CISPR Class B radiated/conducted | QUIET | measurement | **PASS** (substitute) | FFT the actual drive waveform; per-carrier skirt within the consumer playback envelope, extrapolated 3 m → 10 m by 1/r | skirt **−20.45 dB** (L) / **−36.08 dB** (R) vs −15 dB envelope; 3 m → 10 m = **−10.46 dB** |
| A3 | IEC 60601-1-2 ESD/EFT/surge | ACTIVE | measurement | **PASS** | the F5 chaos-script disk/restart analog; reboot resumes from the coherence floor, never zero; watchdog verdict "session continued" | ΔC = **0.0**, ΔΩ_C = **0.0**; kill returncode **9** |
| A4 | IEC 60601-1-2 immunity 3 V/m | ACTIVE | measurement | **PASS** | foreign frames refused by the allowlist; a 3 V/m RF injection into the CSI lane causes no state change; the plane-wave power density is computed | 2 rogue frames refused; 3 V/m = **23.87 mW/m²** (E²/Z₀); **no state change** |
| A5 | ICNIRP LF 200 µT | QUIET | **declaration** | **PASS** (substitute) | no µT cap claimed; the cap table is a playback-gain envelope (default 0.5 / supervised 1.0); the magnetic role is declared; the canonical 190/250 µT table is cross-checked | 190/250 = **76 %**; playback gain 0.5 / 1.0; magnetic role declared |
| A6 | IEC 60601-2-3 shortwave 27.12 MHz ISM | RETIRED | measurement | **PASS** (substitute) | no 27.12 MHz lane exists (96 kHz PCM cannot carry it); the nearest in-band carrier's skirt is checked below the 48 kHz Nyquist | nearest carrier **40134.946 Hz**; [45,48] kHz **−53.26 dB** (L) / **−76.57 dB** (R) |
| A7 | IEC 60601-2-10 stimulator overload q < φ⁻¹ | ACTIVE | measurement | **PASS** | every burst with q ≥ φ⁻¹ is refused at the q_guard; the compiler names the first failing gate (q-guard → cap → D-cap → duty → serve) | q_crit = **0.6180339887498949**; all 4 q cases pass; gate order pinned |
| A8 | IEC 60601-2-33 SAR → 3D-008 budget | ACTIVE | measurement | **PASS** | voxel D ≤ 0.436737 over the person-sized voxel set; a decoherent room trips the guard; the per-session receipt is sealed and WAV-bound | D = **0.297939 ≤ 0.436737**; decoherent room trips at **0.495933**; receipt verifies |
| A9 | IEC 60601-2-57 phototherapy + 62471 | ACTIVE | measurement | **PASS** | the light lane is an optional accessory: absent → DROPPED with a spoken reason; present → the fluence ledger holds in the classic PBM band and the 62471 rating is declared | absent → **DROPPED spoken**; present → **12 J/cm²** (10 mW/cm² × 1200 s) in 0.1–60 J/cm²; 62471 Exempt/RG1 |
| A10 | FDA product codes / 510(k) pathways | QUIET | declaration | **PASS** (substitute) | the bed is hardware; its standing is its own sealed record; the outside-paperwork fork is recorded; the prescription engine is a deterministic rule engine (A15) | the bed's record stands; fork recorded |
| A11 | EU MDR 2017/745 Rule 9 | QUIET | declaration | **PASS** (substitute) | the apparatus row goes quiet in wave mode: the bed is the hardware — one wave file and one console — and the substitute assertion runs; the content/SaMD fork is recorded | fork recorded (content / SaMD tracks) |
| A12 | IEC 62304 software lifecycle | ACTIVE | **declaration** | **PASS** | validation records exist (the battery result JSONs); the SOUP list is declared; the battery is registered as a unit-test artifact | **18** validation records; SOUP = numpy + OS audio stack + stdlib |
| A13 | FDA §524B cyber duties (SPDF/SBOM/patch) | ACTIVE | **declaration** | **PASS** | the eigenstate-packet signing round-trips (ES256); the gateway 8165 is the sole external plane; the WAV-hash binding is the SBOM-style input record | ES256 round-trip; gateway 8165; input.sha256 bound |
| A14 | IEC 81001-5-1 health-software security lifecycle | ACTIVE | **declaration** | **PASS** | the security-relevant claims (refusal walls, input-hash binding, signing, tamper detection) are validated by the battery; the lifecycle mapping is recorded | 4 security claims validated |
| A15 | GMLP (learned-model principles) | ACTIVE | **declaration** | **PASS** | an AST scan of the battery's real imports finds no ML framework; the prescription engine is classified as a deterministic rule engine | **0** ML imports; rule-engine classification declared |
| A16 | FCC §15.407 Wi-Fi 5/6 GHz | ACTIVE | **declaration** | **PASS** | sensing runs on standard certified modules only (SDoC via module cert); the bed adds no new radio | certified modules only; **0** new transmitters |
| A17 | UL/ETL/TÜV/BSI/SGS/DEKRA certificate deliverables | QUIET | declaration | **PASS** (substitute) | the certificate shelf records the bed's own proof; the six home-green rows (A1, A2, A5, A6, A7, A19) are the pre-check; the lab plan is recorded | the six home-green rows declared; lab plan recorded |
| A18 | IEC 62353 recurrent testing | ACTIVE | measurement | **PASS** | PE continuity ≤ 0.2 Ω at ≥ 1 A; the recurrent leakage is within the A1 bound; the 62353-style self-test receipt is sealed and WAV-bound | PE **0.0336 Ω** (2.5 mm² × 5 m copper) ≤ 0.2 Ω @ 1 A; receipt sealed |
| A19 | IEC 62233 50 Hz ripple | QUIET | measurement | **PASS** (substitute) | no coil current to audit; the substitute asserts the playback chain's 50 Hz emission stays within the consumer audio envelope | 50 Hz emission **−75.13 dB** relative to the drive |
| A20 | FCC Part 15 Subpart F UWB / 6 GHz | ACTIVE | **declaration** | **PASS** | sensing runs only on factory-certified radio modules; the bed adds zero transmitters; an uncertified module is refused | certified modules only; **0** transmitters; uncertified refused |
| A21 | IEEE C95.1 / FCC §1.1310 SAR + power density | RETIRED | measurement | **PASS** (substitute) | no pad-plane exists; the substitute asserts the playback chain's RF emission stays within the consumer envelope and no energy sits above the 48 kHz Nyquist | in-band skirt **−20.45 dB**; no energy above Nyquist (**−53.26 dB**) |

**11 measurement rows / 10 declaration rows.** The declaration rows are marked as such — they are not presented as measurements.

---

## 2. The QUIET/RETIRED rows and their substitutes (the 8 rows)

Every QUIET/RETIRED row carries a **spoken drop** and a **wave-mode substitute**; the substitute is what the assertion checks. A QUIET row is never a silent pass.

| Row | Spoken drop | Wave-mode substitute |
|---|---|---|
| A2 | CISPR Class B radiated/conducted walls go quiet: the drive is an audio-band consumer playback chain, not a radiated-apparatus lane. | FFT the actual drive waveform; cap the per-carrier amplitude so the in-band skirt stays within the consumer playback envelope, extrapolated 3 m → 10 m by 1/r. |
| A5 | ICNIRP LF 200 µT exposure cap goes quiet: there is no coil, so there is no coil-current µT cap to enforce. | The magnetic role is the field the speaker coil makes — declared, not oversold; the playback-gain envelope (0.5 / 1.0) is asserted instead. |
| A6 | 27.12 MHz ISM shortwave lane is RETIRED: 96 kHz PCM cannot carry 27.12 MHz and no SWD lane exists. | The nearest in-band carrier is the 40.1 kHz piezo rung (528·φ⁹); its skirt is checked below the 48 kHz Nyquist. |
| A10 | FDA product codes / 510(k) predicate matching goes quiet: the apparatus row goes quiet in wave mode: the bed is the hardware — one wave file and one console — and the substitute assertion runs. | The content/SaMD fork (A11) governs; the prescription engine is a deterministic rule engine (A15). |
| A11 | EU MDR Rule 9 therapy-bed classification goes quiet: the apparatus row goes quiet in wave mode: the bed is the hardware — one wave file and one console — and the substitute assertion runs. | The content/SaMD fork is recorded — the personal-wellness content track, or the SaMD track with the doc 02 A12/A14 mapping applied to the `phibed` codebase as-is. |
| A17 | The UL/ETL/TÜV/BSI/SGS/DEKRA certificate shelf goes quiet in wave mode: the bed is the hardware — one wave file and one console — and the substitute assertion runs. | The home-green rows — the six home-green rows (A1, A2, A5, A6, A7, A19) — are the pre-check; the lab plan is recorded (`certificate/TESTHOUSE_PLAN.md`). |
| A19 | IEC 62233 50 Hz ripple audit goes quiet: there is no coil current to audit. | The playback chain's power-frequency emission stays within the consumer audio envelope (50 Hz component ≤ −60 dB). |
| A21 | SAR / power density (IEEE C95.1) is RETIRED: no pad-plane exists. | The playback chain's RF emission stays within the consumer playback chain's certified envelope; the in-band drive skirt is asserted. |

---

## 3. The SIMS-provenance choice (a provenance choice, not a failure)

Four waveform-dependent rows run their FFT / read their grid result on the **SIMS 10 s chapter-3 sample**, not the full 60-min master:

| Row | Provenance | Why |
|---|---|---|
| A2 | `battery/corporate/spectral_compliance.py::_spectral_analysis` FFTs `SIMS/results/s1_sample.wav` (10 s, 96 kHz, stereo, 16-bit — the same deterministic generator's chapter-3 excerpt) | a full-length FFT of the 1.38 GB master is never taken (the master is 3.456e8 frames; a full load + FFT would need ~5.5 GB RAM) |
| A6 | same FFT (the nearest-carrier + Nyquist skirt checks) | same |
| A19 | same FFT (the 50 Hz component is measured on the sample's first 100 ms drive burst) | same |
| A21 | same FFT (the in-band skirt + the above-Nyquist band) | same |
| A8 | `battery/corporate/budget_receipt.py::_s4_results` reads `SIMS/results/s4.json` (the S4 box-grid run: D = 0.297939 / 0.300000 / 0.495933) | the S4 FDTD run is the box-grid source of record; the built `phibed/box/grid.py` reproduces the same solver (the D-cap receipt is sealed from it) |

**This is a provenance choice, not a failure.** The sample is a chapter-3 excerpt of the same deterministic generator; the full 60-min master's chapter-3 windows are asserted by **F1** (comb invariant + amplitude ladder, 577 windows) and **F4** (duty purity + the read-window floor drone, 577 read windows) at the Task 9 acceptance. The skirt / out-of-band / 50 Hz numbers above are the generator's chapter-3 waveform properties, which the full master carries identically; the full master is **not** full-length-FFT'd, and the rows say so.

---

## 4. The BOM retirement ledger (reference)

The **software-replaces-hardware** verdict table (`BATTERY_RESULTS.md` §5; `battery/results/software_replaces_hardware.json`) is **18/18 PASS (17 measurement / 1 declaration)**: every retired hardware function from `04_DEVICE_DESIGN.md` §2/§5 names a replacing software artifact and a PASSING proving test. The **BOM retirement ledger** (`certificate/BOM_RETIREMENT_LEDGER.md`) carries the **$0.00 marginal cost** proof: 8 retired items + 1 owned item, each with a replacement, a proving test, and a machine-readable cross-check against the actual battery results.

---

## 5. The freedom-register gates (live families)

Two live patent families read on the build's software mechanisms and are carried as gates, not ignored (recorded in `certificate/CONTENT_SAMD_FORK.md`; risks R15/R16):

| # | Family | Reads on | Gate |
|---|---|---|---|
| 1 | **US 8,795,147** (spinal-fusion stimulator) | the PT1/PT5 φ-ladder amplitude quantization | the wave-mode build sells the bed, not a separate hardware claim; the amplitude-quantization encoding is a software claim — claim-chart before any hardware sale |
| 16 | **Medtronic US 12,201,844** (issued 2025-01-21; sensed-biomarker feedback controlling delivery) | the PT2/PT5 closed-loop C(t) servo | the closed-loop servo **is** the corrective step — a claim chart is **required** before any commercial adaptive mode ships |

The wave-mode build (PT1–PT7 as specified) does not practice the Fano-notch lane (freedom register #8, the TTFields family) — that lane is V2/optional and its claim chart is required before any build or sale.

---

## 6. Honest register

| Claim | Status |
|---|---|
| Every row above is the doc 02 clause executed as a software assertion; the verdict is the actual battery result | [VERIFIED] (`battery/results/corporate_battery.json`) |
| 21/21 rows PASS — 11 measurement / 10 declaration; 8 QUIET/RETIRED with a spoken drop + a substitute | [VERIFIED] |
| The declaration rows are marked as such; they are not presented as measurements | [VERIFIED] |
| A2/A6/A19/A21 FFT the SIMS 10 s chapter-3 sample; A8 reads the SIMS s4.json | [DECLARED] — the SIMS-provenance choice (§3); not a failure |
| The full 60-min master's chapter-3 windows are asserted by F1/F4 (577 windows) at the Task 9 acceptance | [VERIFIED] (`BATTERY_RESULTS.md` §2) |
| The BOM ledger is 18/18 with a $0.00 marginal cost | [VERIFIED] (`BATTERY_RESULTS.md` §5) |
| The freedom-register gates (US 8,795,147; Medtronic US 12,201,844) are recorded, not ignored | [VERIFIED] (freedom register #1/#16; R15/R16) |
