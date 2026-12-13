# Q4 — THE FDA APPROVAL BATTERIES — the claim map + the verified cite register

The owner's 2026-12-03 extension (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md
§7, quota 4): **8 converted tests ON TOP of the estate's** over the estate's
REAL regulatory faces.  The module is `battery/corporate/families/q4_fda.py`;
the proving tests are `battery/corporate/families/tests/test_q4_fda.py`; the
committed MASTER-args acceptance evidence is `battery/results/q4_fda.json`.

## THE CONVERSION RULE (§1, binding)

| Conventional clause | φ-physics conversion |
|---|---|
| zero / ground / reference 0 | the φ⁻¹ floor (0.6180339887498949); the deep floor φ⁻³ = 0.23606797749979.  Zero never appears as a FIELD READING. |
| unity / full-scale / 100 % | a φ-scaled reading vs C_TARGET = 0.95; within-γ = 0.0118 of it. |
| binary / on-off | the floor ladder 528·φⁿ (invariant 40134.946166 Hz). |
| a threshold / limit | a floor that REFUSES as data (`R2_*`). |
| a compliance claim | `[DECLARED]` (the sealed record). |

**THE QMSR HONESTY:** 21 CFR part 820 was rewritten as the Quality Management
System Regulation (QMSR), 89 FR 7523 (Feb. 2, 2024).  The old QSR
design-controls subclauses §820.30(a)–(j) are **RESERVED** in the current
eCFR; the design-and-development hook is §820.10(c) → ISO 13485 Clause 7.3
(incorporated by reference, §820.7).  A cite of "§820.30" would be a
MISLABELLED cite (the B/F/Q1 failure mode).  This battery cites the CURRENT
QMSR clauses only.

**THE PREMARKET HONESTY:** the estate claims **NO clearance**.  The device
batteries carry the `FDA 510(k)` cross-cutting row as `[DECLARED]`, and the
fork record sets `apparatus_classification_claimed = False`.  The 510(k) /
De Novo / PMA disciplines are DECLARATIONS of the estate's own parity
mapping, never an agency clearance.

## THE EIGHT ROWS

| Test | External clause | φ conversion | Replacing artifact | Proving test |
|---|---|---|---|---|
| Q4_FORK_01 | 21 CFR 807 (Premarket Notification) §807.87(g) Information required in a premarket notification submission — a significant change or modification that could significantly affect safety or effectiveness requires supporting data | the fork/change record = the estate's A10–A15/A17 change records (the content/SaMD fork, the SOUP list, the ML-import scan, the validation records, the cyber/QMS rows); a significant change is a POSITIVE record (a count), never a silent clamp | corporate/fork_record.py (A10–A15/A17) + battery/results/*.json (the controlled validation records) | `test_q4_fork_change_records_drive_the_real_fork_faces` |
| Q4_DESIGN_01 | 21 CFR 820 (QMSR) §820.10(c) Design and development (ISO 13485 Clause 7.3, incorporated by reference §820.7) | the design-controls file = the estate's A1 traceability matrix (requirement ↔ sealed evidence) + the A5 regulator addendum; a design refusal is a sealed R2_* (the refusal grammar fires) | phibed/regen/compliance.py (_traceability + _a5_regulator_addendum) + phibed/regen/dispatch.py (the refusal grammar) | `test_q4_design_controls_drive_the_real_compliance_faces` |
| Q4_QMS_01 | ISO 13485:2016 §4.2.4 Control of documents + §4.2.5 Control of records | the QMS record = the estate's controlled documents/records (battery/results/*.json) + the 21 device batteries' device-master record set; a positive count, never a zero | battery/results/*.json (the controlled validation records) + battery/results/device_batteries_summary.json (the device-master record set) | `test_q4_qms_clause_map_drives_the_real_qms_faces` |
| Q4_RECCHAIN_01 | 21 CFR 820 (QMSR) §820.35 Control of records | the design-history + device-master records = the estate's WAV-hash-bound, genesis-anchored receipt chain (receipts/PHI_BED_CHAIN.jsonl); the chain verifies end-to-end (a POSITIVE record) | phibed/receipts/chain.py::verify_chain + receipts/PHI_BED_CHAIN.jsonl | `test_q4_receipt_chain_drives_the_real_chain_face` |
| Q4_SWR_01 | IEC 62304:2006+AMD1:2015 §5.5 Software unit implementation and verification + §5.6 Software integration and integration testing + §5.7 Software system testing | the software validation = the estate's 62304 unit-test artifact + the validation records + the SOUP list + the 7-stage integration (map, diagnosis, plan, application, verification, display_ref, safety); a POSITIVE record | corporate/fork_record.py::run_a12 (the 62304 unit-test artifact + the validation records + the SOUP list) + phibed/orchestrate.STAGE_KEYS (the 7-stage integration) | `test_q4_software_validation_drives_the_real_62304_faces` |
| Q4_CYBER_01 | FD&C Act §524B §524B(b) Cybersecurity requirements + §524B(b)(3) software bill of materials | the §524B cyber duties = the SBOM analogue (the estate's module manifest), the eigenstate-packet signing (ES256), the gateway 8165 sole external plane, and the secure default (a bad capture REFUSES sealed, R2_*) | phibed/regen/compliance.py::_a5_regulator_addendum (the SBOM manifest) + corporate/fork_record.py::run_a13/run_a14 (the signing + the gateway + the validated security claims) + phibed/sniffer/live_capture.py::ear_contract_refusal (the secure default) | `test_q4_cyber_524b_drives_the_real_cyber_faces` |
| Q4_PREMK_01 | 21 CFR 807 (Premarket Notification) §807.87 Information required in a premarket notification submission + §807.100 FDA action on a premarket notification | the 510(k) predicate's essential performance = the device's performance criteria (the rung's coherence > C_crit = 0.563263); the estate's device batteries carry the 'FDA 510(k)' row as [DECLARED] and the fork record claims NO apparatus classification / NO clearance — a DECLARATION, never a clearance | battery/corporate/devices/_cross_cutting.py (the 'FDA 510(k)' row, [DECLARED]) + corporate/fork_record.py::FORK (apparatus_classification_claimed = False) | `test_q4_premarket_disciplines_are_declarations_no_clearance` |
| Q4_PREMK_02 | 21 CFR 860 (De Novo Classification) §860.220 De Novo request content + §860.200 Purpose and applicability | the De Novo classification request = the estate's beneficial-risk summary (the hazard register: severity × probability, the residual ≤ 0.25) + the classification recommendation (the coherence floor); the estate's premarket standing is [DECLARED] and NO clearance is claimed — a DECLARATION, never a clearance (the PMA approval discipline, 21 CFR part 814, is the parallel declared discipline) | phibed/regen/compliance.py::_risk_register (the hazard register: the beneficial-risk summary) + corporate/fork_record.py::FORK (apparatus_classification_claimed = False) | `test_q4_premarket_disciplines_are_declarations_no_clearance` |

## THE PROVING TESTS

`battery/corporate/families/tests/test_q4_fda.py` — 22 tests: the RED
convention (8 tests, the explicit φ anchor, the exact constants, the computed
verdict, the widened zero guard, the three verdict codes, the green run), the
seven sub-groups' real-face drives, the convention's hard checks (the
zero-anchor / zero-assertion / zero-reading / unregistered-cite refusals),
the TEMP-path result writer + the MASTER binding + the parity guard, the
cite-register guard, the claim-map drift guard (every column — the clause, the
φ conversion, the Replacing artifact, the proving test — with its RED proof),
and the register-table guard (with its RED proof).

## THE HONESTY

* The external clauses are the CLAIM MAP, `[DECLARED]` — never sold as
  validated.  The φ conversion is `[PREDICTED]`; the build's artifacts are
  `[VERIFIED]`.
* The premarket disciplines are DECLARATIONS: the estate claims **NO
  clearance** (`apparatus_classification_claimed = False`).
* No FIELD READING is zero; discrete counts are counts (labelled); a zero
  difference is exact agreement.
* The hardware is replaced by the field software — said without apology.
* The cite register pins the CURRENT 21 CFR part 820 (QMSR) clauses; the old
  QSR §820.30 design controls are RESERVED.

## THE VERIFIED CITE REGISTER

| Standard | Verified subclauses |
|---|---|
| FD&C Act §524B | §524B |
| 21 CFR 820 (QMSR) | §820.1 · §820.7 · §820.10 · §820.35 · §820.45 |
| 21 CFR 807 (Premarket Notification) | §807.87 · §807.100 |
| 21 CFR 860 (De Novo Classification) | §860.200 · §860.220 |
| 21 CFR 814 (Premarket Approval) | §814.20 |
| ISO 13485:2016 | §4.2.4 · §4.2.5 |
| IEC 62304:2006+AMD1:2015 | §5.5 · §5.6 · §5.7 |
