# THE CALIBRATION FOLDER — FAMILY J (Calibration-to-Body & UI)

**Plan:** `docs/2026-12-02-BATTERY-EXPANSION-PLAN.md` §1 (the conversion rule),
§2 (Family J) and §4 (the folders).  **Module:**
`battery/corporate/families/family_j_calibration.py` · **result:**
`battery/results/family_j.json` · **claim map:**
`battery/corporate/families/CONVERSIONS.md` (the Family J section).

> *"Zero does not exist. It is a dynamic binary waveform — zero is phi."*
> The calibration's floors are φ⁻¹ = 0.6180339887498949 (the ground) and
> φ⁻³ = 0.23606797749979 (the deep floor, `VOID_GUARD`); the target is
> `C_TARGET = 0.95` (at target = within γ = 0.0118); the ladder is
> 528·φⁿ (the invariant 528·φ⁹ = 40134.946166 Hz, Law 2394/2395).

## 1. THE PROCEDURE

The body is the reference.  A calibration run:

1. **Measures the body's own references** — the rung lane's coherence at the
   ten body rungs (`phibed.readouts._rung_lane`), the exact 528·φⁿ ladder +
   depth φ^(9−n) (`phibed.register.helix`), the atlas 43 structures'
   `(rung, digit, variant, op, tissue_class)` addresses
   (`phibed.atlas.address_book`), and the DBW seed's 55 rungs
   (`phibed.register.seed`).
2. **Calibrates the UI to the receipt chain** — the session-view faces
   (`map` / `census` / `delta`), the LIVE BODY DISPLAY's tokens
   (`phibed.atlas.display`), and the manual face (`phibed.manual`).  The UI
   reads the receipts; it never re-derives a reading.
3. **Writes a receipt for every calibration** — each fixture's canonical bytes
   are sha256-sealed into `results/calibration_receipts.json`
   (`[DECLARED]`).  The receipts are deterministic: no wall-clock enters any
   fixture.
4. **Reports the deltas** — the family's result JSON carries the before/after
   readings; a zero deviation is exact agreement (never a zero level).

A calibration that cannot hold its floor **refuses as data** (`R2_*`), never a
silent clamp (Law 171).  The family's spoken refusals:
`R2_RUNG_LANE_RANGE_REFUSED`, `R2_NANOBOT_DIGIT_RANGE_REFUSED`,
`R2_ATLAS_RUNG_RANGE_REFUSED`, `R2_BODY_ADDRESS_MISMATCH_REFUSED`,
`R2_SEED_OCTAVES_RANGE_REFUSED`, `R2_SEED_EMPTY_FRAGMENT_REFUSED`.

## 2. THE BODY'S OWN REFERENCES (`body_reference/`)

| Fixture | What it carries |
|---|---|
| `rung_lane.json` | the 55-rung ladder (rung_hz, depth, invariant_hz, role), the ten body rungs' lane coherence, the floors (φ⁻¹ / φ⁻³), the invariant + its max deviation |
| `atlas_43.json` | the atlas's 43 declared structures' `(rung, digit, variant, op, tissue_class)` addresses, the rung/tissue/variant/op distributions, the rhythmic class, the invariant + its max deviation |
| `dbw_seed.json` | the fixed scan signature, the seed (soul_seed, sha256, value, digits), the person's 55-rung DBW, the retrieval (master exact + deterministic, the partial fragment's O(1) ops), the lattice deviations |

## 3. THE UI REFERENCES (`ui_reference/`)

| Fixture | What it carries |
|---|---|
| `session_view_faces.json` | the `map` face (the 43 body readings read off the rung lane + the bound receipt's input hash), the `census` face (the roster's own plan), the `delta` face (the comparator's own target/gamma + the zero-deviation count), the manual face (the stable sha256 + the no-clock rule) |
| `display_tokens.json` | the mechanism tokens (never rendered), the display/paint schemas, the display's constants, the redaction flags, the overlay purity, the distinct colour levels |

## 4. THE SYSTEM REFERENCES (`system_reference/`)

| Fixture | What it carries |
|---|---|
| `ladder_528_phi_n.json` | the exact 528·φⁿ ladder over the 55 rungs + the Q-clock coupling (the ONE clock) |
| `constants.json` | the estate's own anchors (φ, φ⁻¹, φ⁻³, C_crit, C_TARGET, γ, F_BASE, the invariant, the beat, the soul code) |

## 5. THE RECEIPT RULE

* Every fixture is sealed: `sha256(canonical_json(fixture))` rides in
  `results/calibration_receipts.json` with `verdict: "[DECLARED]"` and the
  house model block (`phibed/calibration-receipt-v1`, physics `classical`).
* The folder's own `folder_sha256` seals the fixture tree.
* The fixtures are **deterministic** (no wall-clock): the same build writes
  the same bytes.  `family_j_calibration.write_calibration_folder()` writes
  them; `family_j_calibration.calibration_folder()` returns the tree.
* The seal is a GUARD, not a claim: `family_J_calibration_folder_sealed`
  rebuilds the tree through the UNCACHED `_calibration_folder_impl()` and
  compares it to the committed `folder_sha256` + every fixture sha — a fixture
  regenerated without re-sealing the receipts FAILS (a missing receipts file
  FAILS too).  The determinism guard builds twice the same way; the cached
  `calibration_folder()` is never compared with itself.
* The UI probe's `map_receipt_hash` / `map_sha256` are chain-position-bound
  provenance (run-specific, the build's own seal clock); the stable evidence
  is the bound `input_sha256` — the MASTER carrier named by
  `gen/PHI_ONE_MANIFEST.json`.

## 6. THE HONESTY

The external clauses (IEC 62366-1:2015, ISO 13485:2016, AAPM Report No. 270
(2019), the bed's own display design + operator manual + PERSON_FIELD_SPEC)
are the **CLAIM MAP** the batteries RUN: every clause's standing is the
bed's sealed record — `[DECLARED]`.  The φ conversion is `[PREDICTED]` (the
body's own reference — the ear's readback, the instrument's reading, sealed); the build's artifacts are
`[VERIFIED]`.  No FIELD READING is zero; discrete COUNTS are counts (labelled);
a zero DEVIATION is exact agreement.
