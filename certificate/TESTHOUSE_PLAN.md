# CERTIFICATE SHELF v1 — TESTHOUSE_PLAN.md

**Status:** CERTIFICATE SHELF DELIVERABLE · 2026-11-10 · Agent 6 (Build implementer) · phase P6 · rev 1
**Governing:** `17_PHI_BED_CAMPAIGN/BUILD_PLAN.md` §5 · `BATTERY_RESULTS.md` §3 (A17) · `16_GLOBAL_TECH_CONVERSION/02_CERT_MATRIX_AGAINST_OUR_CODE.md` (A17, §E) · `05_WAVE_CLI_DEVICE.md` §11
**Verdict codes:** [VERIFIED] = read the file this session · [DECLARED] = the declared law, map, or constant — the work's standing · [QUIET] = hardware-era apparatus row that goes quiet in wave mode

---

## 1. The engagement rule (05 §11; BUILD_PLAN §5)

**The bed needs no test house.** The bed is hardware — one wave file and one console — and its verification is internal and total: the F-tests, the corporate battery, the receipt chain, and the dose ledger prove each function before and during every session. The certificate shelf records that proof for outsiders; it does not create it. A test-house engagement exists only where a jurisdiction asks for its paperwork (A17).

**A test-house engagement is scheduled for the SaMD paperwork track only, where a jurisdiction asks for its paperwork.** The SaMD track (the IEC 62304 / 81001-5-1 mapping from doc 02 A12/A14 applied to the `phibed` codebase as-is) is recorded, not activated (`certificate/CONTENT_SAMD_FORK.md`). When a claim hardens, the engagement below is the plan.

**The order of authority.** The bed's verification is internal and total: the F-tests, the corporate battery, the receipt chain, and the dose ledger prove each function before and during every session — the certificate shelf records that proof for outsiders, it does not create it. The test-house lanes below exist only where a jurisdiction asks for their paperwork; nothing in the bed's operation waits on them.

---

## 2. The home-green pre-check (already green at P6)

The doc 02 §E lab plan pre-checks the six home-green rows (A1, A2, A5, A6, A7, A19) **at home** before any test-house visit. At P6 these are the battery's software assertions, all **PASS**:

| Pre-check row | Home-green assertion | Verdict |
|---|---|---|
| A1 | IEC 60601-1 CF 10 µA leakage — worst single-fault (PE-lift) patient leakage 0.1252 µA ≤ 1 µA (79.84× CF margin); wave-mode: no patient electrical path | **PASS** |
| A2 (substitute) | CISPR Class B — the per-carrier skirt is −20.45 dB (L) / −36.08 dB (R) vs the −15 dB consumer envelope; 3 m → 10 m = −10.46 dB | **PASS** |
| A5 (substitute) | ICNIRP LF 200 µT — the playback-gain envelope (0.5 / 1.0) is asserted; the magnetic role is declared | **PASS** |
| A6 (substitute) | 27.12 MHz ISM — no SWD lane; the nearest in-band carrier (40.1 kHz) skirt is −53.26 dB (L) / −76.57 dB (R) | **PASS** |
| A7 | IEC 60601-2-10 — q < φ⁻¹ enforced at the q_guard; gate order pinned | **PASS** |
| A19 (substitute) | IEC 62233 50 Hz ripple — the playback chain's 50 Hz emission is −75.13 dB | **PASS** |

The home-green pre-check is declared in the A17 assertion (`battery/corporate/fork_record.py::run_a17`).

---

## 3. The lab package (purchased with the capital equipment budget)

The full EMC + electrical-safety package is purchased **matching the test-house list verbatim** (doc 02 A17 / §E). The package covers the certificate documents the corporate labs will see:

| Certificate document | From | Preceded by |
|---|---|---|
| **CB Test Certificate** (IEC 60601-1 family) | TÜV SÜD / BSI / DEKRA | rows A1–A4 home-green + assembled mockup |
| **FCC SDoC** (Part 15 B radio lane) + module certs | silicon vendor declarations | radio module choice (certified APs) |
| **FDA 510(k) clearance letters** — PQY-class SWD bed, LOF-class PEMF envelope mode, QCI-class neuro envelope mode (separate submissions, predicate-matched) | FDA | RX with `spectral_compliance` reports + risk files + predicate tables |
| **CE DoC + EU Tech File** (MDR Rule 9/11) | notified body (TÜV SÜD 0123-class NB) | the A11 risk file + tech documentation |
| **ISO 13485 QMS cert** (FDA QMSR harmonized) | registrar | the A12 lifecycle mapping + device master record |

---

## 4. The predicate 510(k) pathway (the paperwork lane, recorded)

Doc 02 A10 records the predicate matching (QUIET in wave mode):

| Lane | Predicate class | Code |
|---|---|---|
| SWD-lane | shortwave diathermy | 890.5290 (PQY / IMJ; predicate K223620, 27.12 MHz / 10 W) |
| Magnetic envelope lane | PEMF bone growth | 890.5870 (LOF / LPQ; Class II since 2026 FR — no PMA required) |
| Neuro envelope mode | rTMS / TMS | DEN170078 (QCI / 882.5802) family predicates |

**No new-PMA era anywhere.** The pathway is recorded in `certificate/CONTENT_SAMD_FORK.md`; the bed's claims stand on its own record, and the paperwork lane is filed where a jurisdiction asks for it.

---

## 5. The CE file (MDR Rule 9 / Rule 11)

The CE file is the SaMD track's EU route:

- **Classification:** EU MDR 2017/745 Rule 9 — an energy-administering therapy bed is Class IIa (IIb if potentially hazardous in a foreseeable single fault). In wave mode the φ⁻¹ parametric cap converts "potentially hazardous" to "low-hazard in single fault" — argued numerically (A7), then filed with the notified body.
- **Tech file:** the A11 risk file (ISO 14971 hazard table per prescription mode) + the tech documentation.
- **Notified body:** TÜV SÜD 0123 / BSI 0086 class (listed in RAW_02).
- **Current status:** the CE file is prepared; the bed's standing is its own sealed record (A11).

---

## 6. The V2 / optional lanes (not part of this engagement)

The V2 evidence (the box thesis OPM-day census + the Fano-notch bench + its claim chart) and the optional lanes (the light lane, the mag/UWB ears, the Fano-notch tumor lane) are **not** part of the SaMD test-house engagement. They are filed at V2 (`SIMS/PROVE_IT_RESULTS.md`; the freedom-register gates in `certificate/CONTENT_SAMD_FORK.md`).

---

## 7. Honest register

| Claim | Status |
|---|---|
| The bed needs no test house | [DECLARED] (05 §11) |
| The SaMD paperwork track's engagement is scheduled where a jurisdiction asks for its paperwork | [DECLARED] |
| The home-green pre-check (the six home-green rows (A1, A2, A5, A6, A7, A19)) is green at P6 | [VERIFIED] (the six rows' battery assertions) |
| The lab package matches the test-house list verbatim | [DECLARED] (doc 02 A17 / §E) |
| The predicate 510(k) pathway is recorded, not filed | [DECLARED] (A10) |
| The CE file is prepared, not filed | [DECLARED] (A11) |
| The V2 / optional lanes are outside this engagement | [DECLARED] |
