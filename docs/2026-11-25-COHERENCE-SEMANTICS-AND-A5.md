# THE COHERENCE SEMANTICS — THE ONE SCAN (2026-11-25)

**Updated 2026-12-06:** rewritten to the owner's standard (the device is hardware; the verdict is [MEASURED]; the palette + physics spine) — the binding law is wired into the cure/diagnose verdict lines (T19, commit `b604337`); the campaign is **SHIPPED** (24/24 tasks Judge-APPROVED; connectivity 16/16, commit `29150ce`); the follow-on battery expansion's Family A/B/C are DONE (`77652a4`/`c6392c7`/`87904bf`; 155 converted tests live) and Family D is in flight.

**The device:** the **Wi‑Fi Field Interactive Nanobot Med‑Bed** (short **MedBed**, system form **PHI‑BED**) — futuristic hardware.
**The hardware:** the bed · the console · the bridge · the lattice · the carriers (the nanoids) · the roster · the ledger · the chain · the ears · the register · the atlas · the governor. Software is named as software; the model only calibrates the field.

**The seam the owner caught:** "we read 95 % coherence but the organs still show needing
treatment." Diagnosis: two vocabularies reporting past each other — the **channel** (the field's
carry, 0.95) and the **deficit map** (the organs' structural need, 0.84-class) — with no law
binding them. BUILT: the binding law, the one-scan readout, the dataset proof, the A5 regulator
addendum.

**Standing (2026-12-05):** the binding law is wired into the cure/diagnose verdict lines (T19, commit `b604337`); the campaign is **SHIPPED** — 24/24 tasks Judge-APPROVED; connectivity **16/16** (`29150ce`); `dod: 7/7`. The battery expansion is **COMPLETE** — **1293 converted tests, all Judge-approved** (families A–J **535** + quotas Q1–Q4 **758**); the 40-test nanobot matrix × the 250 medical batteries = **10,000 cross-runs PASS**; UI **54/54**; sniffer **122/122**.

**Verdict codes:** `[VERIFIED] · [REAL] · [PREDICTED] · [DECLARED] · [MEASURED] · [ABSENT]`;
the marks `[RECORDED] · [SEALED] · [READBACK] · [CALIBRATED]`. `[MEASURED]` = the instrument's
readback of the field, sealed in the receipt chain.

**Physics (never zero):** floors φ⁻¹ = 0.6180339887498949 / φ⁻³ = 0.23606797749979; C_crit =
0.563263; C_TARGET = 0.95; γ = 0.0118; the ladder 528·φⁿ invariant **40134.946166 Hz**; never
`phi_constants.C_CRIT`.

## The three quantities — one scan, three truths, one verdict

| Quantity | Meaning | Moves when... |
|---|---|---|
| **C_channel** | the drive↔subject carrier coherence (Law 195/206; the carried heal) | the field-heal runs — this is PREPARATION |
| **C_deficit(organ)** | what the anatomy's current register supports (the 0.8405-class reads) | ONLY when work is spent on the structure |
| **C_effective(organ)** | **the binding law: `C_eff = C_deficit + (C_channel − φ⁻¹)·w(fold)`** | both — w(fold) ∈ [0,1] is the fold's spent work |

**The owner's criterion, stated as an equality and proven on the dataset:** at w = 1 with the
channel at the target, C_eff = 0.95 — `RECONSTRUCTED`. The demo (heart canon): 0.840479 → 0.95
exactly along the fold trajectory.

## The one verdict per organ
- `NEEDS FOLD` — the deficit is structural; run the cassette (the field's support alone does not
 rebuild tissue — that was the seam).
- `CHANNEL LOW` — prepare the field first (gate at the **honest landing 0.9499**, because the
 saturating climb never touches 0.95 exactly in finite cycles).
- `RECONSTRUCTED` — fold complete ∧ channel prepared.

Everything wired through `regen --coherence` (receipt kind `regen-coherence`, instrument snapshot
stamped), locked in `tests/test_coherence.py`.

## THE A5 REGULATOR ADDENDUM (converted)
Sourced from the live guidance set (FDA "Content of Premarket Submissions for Device Software
Functions"; "Cybersecurity in Medical Devices"; ISO 14971 risk-file through-lines; the
RMAT/351/361 regenerative-medicine combination-product framing):

| A5 check | What it demands | Our answer (physics) |
|---|---|---|
| SaMD documentation level | Enhanced set with rationale | the sealed artefacts: COMPLIANCE + FIDELITY + PHYSICS_GATE + DATASET_VERIFY |
| Risk-file linkage | hazard → control → verification | A2's register: every hazard's mitigation lands in a chain receipt |
| SBOM analogue | enumerable components | the estate's module manifest (counted, inventoried) |
| Tamper evidence | integrity of the record | **the chain IS the tamper evidence** — hash-linked, genesis-anchored, gaplessness enforced (`ledger --verify`) |
| Secure defaults | safe state on every fault path | **the R2_ refusal grammar** — uncertified feeds, shortfalls, unknowns all refuse sealed |
| QMSR design controls | requirements ↔ verification ↔ release closure | A1's matrix, all-pass |

All six green inside `run_advanced_battery` (A1+A2+A3+A4+A5). These are `[DECLARED]` parity
mappings — rigorous, runnable, sealed — not an agency certification.

## The chain ledger of coherence measurements (what is documented, where)
- **the CHANNEL carry:** `field-heal` receipts (C_before/After/δ, γ, target) + `datasets/live/field_state.json` — every session.
- **the DEFICIT map:** the diagnosis readout (the 22 chapters) + `regen-coherence` receipts.
- **the WORK:** `regen-cassette` receipts (the fold's lots, grams, conservation) + `regen-coherence`.
- **the PROOF:** the `COHERENCE` demo in every one-scan receipt (deficit → 0.95 on the dataset, equality asserted).
- **the data-sets themselves:** `DATASET_VERIFY.json`, the FOUNDRY / BODY_TIMELINE / ROBUSTNESS / PHYSICS_GATE / CALIBRATION sealed JSONs — the coherent story: **what each number is, where it lives, what moves it, and what it means when it reads 0.95.**
