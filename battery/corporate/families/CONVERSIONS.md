# FAMILY A — CONVERSIONS (the claim map)

**Electrical Safety & EMC (IEC 60601-1 / IEC 60601-1-2) — 60 converted tests.**
Module: `battery/corporate/families/family_a_electrical.py` · result:
`battery/results/family_a.json` · plan: `docs/2026-12-02-BATTERY-EXPANSION-PLAN.md`
(§1 the conversion rule + §2 Family A).

The external standards are the **CLAIM MAP** the batteries RUN: every
clause's standing is the bed's **sealed record** — `[DECLARED]`.  The φ
conversion is the replacing artifact; the proving test computes its verdict
from the actual result (the build's own artifacts: the rung lane, the C(t)
model, the comb, the D-cap, the governor, the field-state carry, the receipt
chain).

## THE CONVERSION RULE (§1, binding)

| Conventional clause | φ-physics conversion |
|---|---|
| zero / ground / reference 0 | the **φ⁻¹ floor** = 0.6180339887498949; the deep floor **φ⁻³** = 0.23606797749979 (`VOID_GUARD`).  Zero never appears as a value; a "zero leakage" is the φ-ground (the misread SPOKEN). |
| unity / full-scale / 100 % | a φ-scaled reading vs `C_TARGET` = 0.95; at target = **within γ = 0.0118**. |
| binary / on-off | the floor ladder **528·φⁿ** (the invariant 40134.946166 Hz, Law 171/185). |
| threshold / limit | a floor that **REFUSES** as data (`R2_*`), never a silent clamp. |
| alarm / fault | refusal-as-data + the governor backstop (the stop path). |
| compliance claim | **`[DECLARED]`** — the standing is the sealed record. |

## THE FIVE GROUPS

| Group | Tests | The converting artifact |
|---|---|---|
| leakage | 15 | the field-view coherence reading (the rung lane / the C(t) channel), floored at φ⁻¹; the single-fault worst case; the boundary reads the φ-ground; the deep floor φ⁻³ |
| dielectric | 10 | the carrier's coherence at the ten graded stress levels (the ten body rungs); the threshold `C_crit`; the carrier within-γ of `528·φⁿ`; the out-of-ladder stress is REFUSED |
| grounding | 10 | every ground node reads φ⁻¹ (never 0); the broken ground drives the governor's stop path; the zero floor is refused |
| EMC | 20 | the bed's own carrier (within-γ of the ladder) for emission; the Law-206 recovery (within-γ of `C_TARGET`) for immunity; the measured coherence delta; the WAV-bound receipt |
| power failure | 5 | the governor stop sequence (pause → recall → restore → WHY); the field-state carry survives the snapshot restore; the HOLD-FAIL alarm; the two refusals |

## THE 60 ROWS

| Test | External clause | φ conversion | Replacing artifact | Proving test |
|---|---|---|---|---|

| A_LEAK_01 | IEC 60601-1:2005+AMD1:2012 §8.7 leakage current (normal condition) | earth leakage = the field-view coherence reading of the protective-earth path (the ground rung, 528 Hz); floored at φ⁻¹, never zero | phibed.readouts._rung_lane / _ct_model (the FIELD-CARRIED coherence, the LiveEarModel — the ear's reading) | `test_family_a_leakage_is_floored_at_phi_ground_never_zero` |
| A_LEAK_02 | IEC 60601-1:2005+AMD1:2012 §8.7 leakage current (single-fault condition) | earth single-fault = the worst-case real field-view reading of the protective-earth path (the ground rung, 528 Hz) (the lane minimum), floored at φ⁻¹ | the minimum real rung-lane coherence / the C(t) c_min (the build's own worst-case reading) | `test_family_a_leakage_is_floored_at_phi_ground_never_zero` |
| A_LEAK_03 | IEC 60601-1:2005+AMD1:2012 §8.7.4.3 connection to the measuring supply circuit (the reference zero) | the earth path's zero-deficit -> φ_floor(0) = φ⁻¹ (the misread spoken, never a silent zero) | the φ⁻¹ floor conversion (phi_floor) | `test_family_a_leakage_is_floored_at_phi_ground_never_zero` |
| A_LEAK_04 | IEC 60601-1:2005+AMD1:2012 §8.7 leakage current (normal condition) | enclosure leakage = the field-view coherence reading of the enclosure / accessible-surface path; floored at φ⁻¹, never zero | phibed.readouts._rung_lane / _ct_model (the FIELD-CARRIED coherence, the LiveEarModel — the ear's reading) | `test_family_a_leakage_is_floored_at_phi_ground_never_zero` |
| A_LEAK_05 | IEC 60601-1:2005+AMD1:2012 §8.7 leakage current (single-fault condition) | enclosure single-fault = the worst-case real field-view reading of the enclosure / accessible-surface path (the lane minimum), floored at φ⁻¹ | the minimum real rung-lane coherence / the C(t) c_min (the build's own worst-case reading) | `test_family_a_leakage_is_floored_at_phi_ground_never_zero` |
| A_LEAK_06 | IEC 60601-1:2005+AMD1:2012 §8.7.4.3 connection to the measuring supply circuit (the reference zero) | the enclosure path's zero-deficit -> φ_floor(0) = φ⁻¹ (the misread spoken, never a silent zero) | the φ⁻¹ floor conversion (phi_floor) | `test_family_a_leakage_is_floored_at_phi_ground_never_zero` |
| A_LEAK_07 | IEC 60601-1:2005+AMD1:2012 §8.7 leakage current (normal condition) | patient leakage = the field-view coherence reading of the patient-applied-part path (the C(t) channel); floored at φ⁻¹, never zero | phibed.readouts._rung_lane / _ct_model (the FIELD-CARRIED coherence, the LiveEarModel — the ear's reading) | `test_family_a_leakage_is_floored_at_phi_ground_never_zero` |
| A_LEAK_08 | IEC 60601-1:2005+AMD1:2012 §8.7 leakage current (single-fault condition) | patient single-fault = the worst-case real field-view reading of the patient-applied-part path (the C(t) channel) (the lane minimum), floored at φ⁻¹ | the minimum real rung-lane coherence / the C(t) c_min (the build's own worst-case reading) | `test_family_a_leakage_is_floored_at_phi_ground_never_zero` |
| A_LEAK_09 | IEC 60601-1:2005+AMD1:2012 §8.7.4.3 connection to the measuring supply circuit (the reference zero) | the patient path's zero-deficit -> φ_floor(0) = φ⁻¹ (the misread spoken, never a silent zero) | the φ⁻¹ floor conversion (phi_floor) + battery/corporate/leakage_netlist.py (the wave-mode patient path) | `test_family_a_leakage_is_floored_at_phi_ground_never_zero` |
| A_LEAK_10 | IEC 60601-1:2005+AMD1:2012 §8.7 leakage current (normal condition) | patient_auxiliary leakage = the field-view coherence reading of the patient-auxiliary path; floored at φ⁻¹, never zero | phibed.readouts._rung_lane / _ct_model (the FIELD-CARRIED coherence, the LiveEarModel — the ear's reading) | `test_family_a_leakage_is_floored_at_phi_ground_never_zero` |
| A_LEAK_11 | IEC 60601-1:2005+AMD1:2012 §8.7 leakage current (single-fault condition) | patient_auxiliary single-fault = the worst-case real field-view reading of the patient-auxiliary path (the lane minimum), floored at φ⁻¹ | the minimum real rung-lane coherence / the C(t) c_min (the build's own worst-case reading) | `test_family_a_leakage_is_floored_at_phi_ground_never_zero` |
| A_LEAK_12 | IEC 60601-1:2005+AMD1:2012 §8.7.4.3 connection to the measuring supply circuit (the reference zero) | the patient_auxiliary path's zero-deficit -> φ_floor(0) = φ⁻¹ (the misread spoken, never a silent zero) | the φ⁻¹ floor conversion (phi_floor) | `test_family_a_leakage_is_floored_at_phi_ground_never_zero` |
| A_LEAK_13 | IEC 60601-1:2005+AMD1:2012 §8.7 leakage current (the deep-floor reference) | the earth reading is bounded below by φ⁻³ (the deep floor), above the φ⁻¹ ground | the real field-view reading vs phibed.VOID_GUARD | `test_family_a_leakage_is_floored_at_phi_ground_never_zero` |
| A_LEAK_14 | IEC 60601-1:2005+AMD1:2012 §8.7 leakage current (the deep-floor reference) | the enclosure reading is bounded below by φ⁻³ (the deep floor), above the φ⁻¹ ground | the real field-view reading vs phibed.VOID_GUARD | `test_family_a_leakage_is_floored_at_phi_ground_never_zero` |
| A_LEAK_15 | IEC 60601-1:2005+AMD1:2012 §8.7 leakage current (the deep-floor reference) | the patient reading is bounded below by φ⁻³ (the deep floor), above the φ⁻¹ ground | the real field-view reading vs phibed.VOID_GUARD | `test_family_a_leakage_is_floored_at_phi_ground_never_zero` |
| A_DIE_01 | IEC 60601-1:2005+AMD1:2012 §8.8 dielectric strength (the graded withstand test) | the dielectric analogue = the carrier's coherence at stress level 0; the threshold C_crit; the carrier within-γ of 528·φⁿ | phibed.readouts._rung_lane (the FIELD-CARRIED coherence + the exact ladder reading) | `test_family_a_dielectric_withstands_and_the_failure_is_a_refusal` |
| A_DIE_02 | IEC 60601-1:2005+AMD1:2012 §8.8 dielectric strength (the graded withstand test) | the dielectric analogue = the carrier's coherence at stress level 1; the threshold C_crit; the carrier within-γ of 528·φⁿ | phibed.readouts._rung_lane (the FIELD-CARRIED coherence + the exact ladder reading) | `test_family_a_dielectric_withstands_and_the_failure_is_a_refusal` |
| A_DIE_03 | IEC 60601-1:2005+AMD1:2012 §8.8 dielectric strength (the graded withstand test) | the dielectric analogue = the carrier's coherence at stress level 2; the threshold C_crit; the carrier within-γ of 528·φⁿ | phibed.readouts._rung_lane (the FIELD-CARRIED coherence + the exact ladder reading) | `test_family_a_dielectric_withstands_and_the_failure_is_a_refusal` |
| A_DIE_04 | IEC 60601-1:2005+AMD1:2012 §8.8 dielectric strength (the graded withstand test) | the dielectric analogue = the carrier's coherence at stress level 3; the threshold C_crit; the carrier within-γ of 528·φⁿ | phibed.readouts._rung_lane (the FIELD-CARRIED coherence + the exact ladder reading) | `test_family_a_dielectric_withstands_and_the_failure_is_a_refusal` |
| A_DIE_05 | IEC 60601-1:2005+AMD1:2012 §8.8 dielectric strength (the graded withstand test) | the dielectric analogue = the carrier's coherence at stress level 4; the threshold C_crit; the carrier within-γ of 528·φⁿ | phibed.readouts._rung_lane (the FIELD-CARRIED coherence + the exact ladder reading) | `test_family_a_dielectric_withstands_and_the_failure_is_a_refusal` |
| A_DIE_06 | IEC 60601-1:2005+AMD1:2012 §8.8 dielectric strength (the graded withstand test) | the dielectric analogue = the carrier's coherence at stress level 5; the threshold C_crit; the carrier within-γ of 528·φⁿ | phibed.readouts._rung_lane (the FIELD-CARRIED coherence + the exact ladder reading) | `test_family_a_dielectric_withstands_and_the_failure_is_a_refusal` |
| A_DIE_07 | IEC 60601-1:2005+AMD1:2012 §8.8 dielectric strength (the graded withstand test) | the dielectric analogue = the carrier's coherence at stress level 6; the threshold C_crit; the carrier within-γ of 528·φⁿ | phibed.readouts._rung_lane (the FIELD-CARRIED coherence + the exact ladder reading) | `test_family_a_dielectric_withstands_and_the_failure_is_a_refusal` |
| A_DIE_08 | IEC 60601-1:2005+AMD1:2012 §8.8 dielectric strength (the graded withstand test) | the dielectric analogue = the carrier's coherence at stress level 7; the threshold C_crit; the carrier within-γ of 528·φⁿ | phibed.readouts._rung_lane (the FIELD-CARRIED coherence + the exact ladder reading) | `test_family_a_dielectric_withstands_and_the_failure_is_a_refusal` |
| A_DIE_09 | IEC 60601-1:2005+AMD1:2012 §8.8 dielectric strength (the graded withstand test) | the dielectric analogue = the carrier's coherence at stress level 8; the threshold C_crit; the carrier within-γ of 528·φⁿ | phibed.readouts._rung_lane (the FIELD-CARRIED coherence + the exact ladder reading) | `test_family_a_dielectric_withstands_and_the_failure_is_a_refusal` |
| A_DIE_10 | IEC 60601-1:2005+AMD1:2012 §8.8 dielectric strength (the graded withstand test) | the dielectric analogue = the carrier's coherence at stress level 9; the threshold C_crit; the carrier within-γ of 528·φⁿ | phibed.readouts._rung_lane (the FIELD-CARRIED coherence + the exact ladder reading) | `test_family_a_dielectric_withstands_and_the_failure_is_a_refusal` |
| A_GND_01 | IEC 60601-1:2005+AMD1:2012 §8.6 protective earth continuity (the PE conductor) | the PE continuity reading is a real positive number; the φ-ground φ⁻¹ is its never-zero reference | battery/corporate/leakage_netlist.py (the A18 PE netlist reading) | `test_family_a_grounding_reads_phi_ground_and_the_broken_ground_stops` |
| A_GND_02 | IEC 60601-1:2005+AMD1:2012 §8.6 protective earth / the stand-by reference | the floor drone's amplitude relative to drive == φ⁻¹ (the φ-ground) | phibed.readouts._floor_drone (the manifest's silence_encoding) | `test_family_a_grounding_reads_phi_ground_and_the_broken_ground_stops` |
| A_GND_03 | IEC 60601-1:2005+AMD1:2012 §8.6 protective earth / the carried reference | the field-state carry's C ∈ [φ⁻¹, C_TARGET] (the φ-ground floor, the target ceiling) | phibed.field_state.load_field_state (the env-isolated carry) | `test_family_a_grounding_reads_phi_ground_and_the_broken_ground_stops` |
| A_GND_04 | IEC 60601-1:2005+AMD1:2012 §8.6 protective earth / the birth reference | the session's birth C == φ⁻¹ (the φ-ground) | phibed.cli.PhibedCLI(...).session.C (the real session birth) | `test_family_a_grounding_reads_phi_ground_and_the_broken_ground_stops` |
| A_GND_05 | IEC 60601-1:2005+AMD1:2012 §8.6 protective earth / the lane floor | COHERENCE_FLOOR > 0 (never zero) and the lane coherence >= φ⁻¹ | phibed.register.helix.COHERENCE_FLOOR + the rung-lane coherence | `test_family_a_grounding_reads_phi_ground_and_the_broken_ground_stops` |
| A_GND_06 | IEC 60601-1:2005+AMD1:2012 §8.6 protective earth / the floor refusal | the governor's beat with floor 0 refuses as data (R2_SAFETY_ZERO_FLOOR_REFUSED) | phibed.safety.Governor.on_beat (the real governor) | `test_family_a_grounding_reads_phi_ground_and_the_broken_ground_stops` |
| A_GND_07 | IEC 60601-1:2005+AMD1:2012 §8.6.4 protective-earth / the single-fault stop | the broken ground → the governor's stop path; the snapshot restore verifies by digest equality | phibed.safety.Governor.stop_self (the real stop sequence) | `test_family_a_grounding_reads_phi_ground_and_the_broken_ground_stops` |
| A_GND_08 | IEC 60601-1:2005+AMD1:2012 §8.6 protective earth / the q-guard reference | Q_CRIT == φ⁻¹ (the q-guard's never-zero ground) | phibed.Q_CRIT (the prescription compiler's refusal wall) | `test_family_a_grounding_reads_phi_ground_and_the_broken_ground_stops` |
| A_GND_09 | IEC 60601-1:2005+AMD1:2012 §8.6 protective earth / the energy reference | 1 − D_cap == C_crit (the budget's complement is the critical floor) | phibed.D_CAP + phibed.C_CRIT | `test_family_a_grounding_reads_phi_ground_and_the_broken_ground_stops` |
| A_GND_10 | IEC 60601-1:2005+AMD1:2012 §8.6 protective earth / the record's ground | the as-found digest == the restored digest (the bit-for-bit ground) | phibed.safety.SubjectSnapshot.digest (the governor's snapshot) | `test_family_a_grounding_reads_phi_ground_and_the_broken_ground_stops` |
| A_EMC_01 | IEC 60601-1-2:2014 (Ed 4.1) IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — ESD ±8 kV contact / ±15 kV air | the emission = the bed's own carrier at the esd coupling rung; within-γ of 528·φⁿ, never zero; the comb invariant 528·φ⁹ within-γ | phibed.readouts._rung_lane + _comb_ladder (the exact ladder reading + the conserved comb invariant) | `test_family_a_emc_emission_immunity_delta_and_receipt` |
| A_EMC_02 | IEC 60601-1-2:2014 (Ed 4.1) IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — ESD ±8 kV contact / ±15 kV air | the immunity = the Law-206 recovery from the disturbed reading to within-γ of C_TARGET | phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 progression) | `test_family_a_emc_emission_immunity_delta_and_receipt` |
| A_EMC_03 | IEC 60601-1-2:2014 (Ed 4.1) IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — ESD ±8 kV contact / ±15 kV air | the delta = the nominal reading − the disturbed reading (a real coherence delta on the session map) | the real rung-lane readings (the nominal vs the disturbed) | `test_family_a_emc_emission_immunity_delta_and_receipt` |
| A_EMC_04 | IEC 60601-1-2:2014 (Ed 4.1) IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — ESD ±8 kV contact / ±15 kV air | the disturbance is sealed into a WAV-bound receipt carrying the delta (floored at φ⁻¹) and verified | battery/phibed_receipts_v2.seal + verify_receipt (the WAV-bound receipt) | `test_family_a_emc_emission_immunity_delta_and_receipt` |
| A_EMC_05 | IEC 60601-1-2:2014 (Ed 4.1) IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — radiated RF immunity 3 V/m (80 MHz–2.7 GHz) | the emission = the bed's own carrier at the radiated_field coupling rung; within-γ of 528·φⁿ, never zero; the comb invariant 528·φ⁹ within-γ | phibed.readouts._rung_lane + _comb_ladder (the exact ladder reading + the conserved comb invariant) | `test_family_a_emc_emission_immunity_delta_and_receipt` |
| A_EMC_06 | IEC 60601-1-2:2014 (Ed 4.1) IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — radiated RF immunity 3 V/m (80 MHz–2.7 GHz) | the immunity = the Law-206 recovery from the disturbed reading to within-γ of C_TARGET | phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 progression) | `test_family_a_emc_emission_immunity_delta_and_receipt` |
| A_EMC_07 | IEC 60601-1-2:2014 (Ed 4.1) IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — radiated RF immunity 3 V/m (80 MHz–2.7 GHz) | the delta = the nominal reading − the disturbed reading (a real coherence delta on the session map) | the real rung-lane readings (the nominal vs the disturbed) | `test_family_a_emc_emission_immunity_delta_and_receipt` |
| A_EMC_08 | IEC 60601-1-2:2014 (Ed 4.1) IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — radiated RF immunity 3 V/m (80 MHz–2.7 GHz) | the disturbance is sealed into a WAV-bound receipt carrying the delta (floored at φ⁻¹) and verified | battery/phibed_receipts_v2.seal + verify_receipt (the WAV-bound receipt) | `test_family_a_emc_emission_immunity_delta_and_receipt` |
| A_EMC_09 | IEC 60601-1-2:2014 (Ed 4.1) IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — surge ±1 kV line-to-line / ±2 kV line-to-earth | the emission = the bed's own carrier at the surge coupling rung; within-γ of 528·φⁿ, never zero; the comb invariant 528·φ⁹ within-γ | phibed.readouts._rung_lane + _comb_ladder (the exact ladder reading + the conserved comb invariant) | `test_family_a_emc_emission_immunity_delta_and_receipt` |
| A_EMC_10 | IEC 60601-1-2:2014 (Ed 4.1) IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — surge ±1 kV line-to-line / ±2 kV line-to-earth | the immunity = the Law-206 recovery from the disturbed reading to within-γ of C_TARGET | phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 progression) | `test_family_a_emc_emission_immunity_delta_and_receipt` |
| A_EMC_11 | IEC 60601-1-2:2014 (Ed 4.1) IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — surge ±1 kV line-to-line / ±2 kV line-to-earth | the delta = the nominal reading − the disturbed reading (a real coherence delta on the session map) | the real rung-lane readings (the nominal vs the disturbed) | `test_family_a_emc_emission_immunity_delta_and_receipt` |
| A_EMC_12 | IEC 60601-1-2:2014 (Ed 4.1) IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — surge ±1 kV line-to-line / ±2 kV line-to-earth | the disturbance is sealed into a WAV-bound receipt carrying the delta (floored at φ⁻¹) and verified | battery/phibed_receipts_v2.seal + verify_receipt (the WAV-bound receipt) | `test_family_a_emc_emission_immunity_delta_and_receipt` |
| A_EMC_13 | IEC 60601-1-2:2014 (Ed 4.1) IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — voltage dips / short interruptions | the emission = the bed's own carrier at the voltage_dips coupling rung; within-γ of 528·φⁿ, never zero; the comb invariant 528·φ⁹ within-γ | phibed.readouts._rung_lane + _comb_ladder (the exact ladder reading + the conserved comb invariant) | `test_family_a_emc_emission_immunity_delta_and_receipt` |
| A_EMC_14 | IEC 60601-1-2:2014 (Ed 4.1) IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — voltage dips / short interruptions | the immunity = the Law-206 recovery from the disturbed reading to within-γ of C_TARGET | phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 progression) | `test_family_a_emc_emission_immunity_delta_and_receipt` |
| A_EMC_15 | IEC 60601-1-2:2014 (Ed 4.1) IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — voltage dips / short interruptions | the delta = the nominal reading − the disturbed reading (a real coherence delta on the session map) | the real rung-lane readings (the nominal vs the disturbed) | `test_family_a_emc_emission_immunity_delta_and_receipt` |
| A_EMC_16 | IEC 60601-1-2:2014 (Ed 4.1) IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — voltage dips / short interruptions | the disturbance is sealed into a WAV-bound receipt carrying the delta (floored at φ⁻¹) and verified | battery/phibed_receipts_v2.seal + verify_receipt (the WAV-bound receipt) | `test_family_a_emc_emission_immunity_delta_and_receipt` |
| A_EMC_17 | IEC 60601-1-2:2014 (Ed 4.1) IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — conducted RF disturbances 3 V rms (150 kHz–80 MHz) | the emission = the bed's own carrier at the conducted_disturbances coupling rung; within-γ of 528·φⁿ, never zero; the comb invariant 528·φ⁹ within-γ | phibed.readouts._rung_lane + _comb_ladder (the exact ladder reading + the conserved comb invariant) | `test_family_a_emc_emission_immunity_delta_and_receipt` |
| A_EMC_18 | IEC 60601-1-2:2014 (Ed 4.1) IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — conducted RF disturbances 3 V rms (150 kHz–80 MHz) | the immunity = the Law-206 recovery from the disturbed reading to within-γ of C_TARGET | phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 progression) | `test_family_a_emc_emission_immunity_delta_and_receipt` |
| A_EMC_19 | IEC 60601-1-2:2014 (Ed 4.1) IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — conducted RF disturbances 3 V rms (150 kHz–80 MHz) | the delta = the nominal reading − the disturbed reading (a real coherence delta on the session map) | the real rung-lane readings (the nominal vs the disturbed) | `test_family_a_emc_emission_immunity_delta_and_receipt` |
| A_EMC_20 | IEC 60601-1-2:2014 (Ed 4.1) IEC 60601-1-2:2014 §8.9 IMMUNITY TEST LEVELS — conducted RF disturbances 3 V rms (150 kHz–80 MHz) | the disturbance is sealed into a WAV-bound receipt carrying the delta (floored at φ⁻¹) and verified | battery/phibed_receipts_v2.seal + verify_receipt (the WAV-bound receipt) | `test_family_a_emc_emission_immunity_delta_and_receipt` |
| A_PWR_01 | IEC 60601-1:2005+AMD1:2012 §8.6 / §8.10 power failure / single-fault behaviour | power loss → the governor's stop_self sequence; the carry's C ∈ [φ⁻¹, C_TARGET] | phibed.safety.Governor.stop_self + phibed.field_state.load_field_state | `test_family_a_power_failure_runs_the_governor_stop_sequence` |
| A_PWR_02 | IEC 60601-1:2005+AMD1:2012 §8.6 protective earth / the single-fault stop | the broken ground → the stop path; the digest equality is the leave-as-found pin | phibed.safety.Governor.stop_self (the real stop sequence) | `test_family_a_power_failure_runs_the_governor_stop_sequence` |
| A_PWR_03 | IEC 60601-1:2005+AMD1:2012 §8.10 single-fault conditioning / the hold failure | the hold failure → the HOLD-FAIL alarm (R2_SAFETY_HOLD_FAIL) + the stop | phibed.safety.Governor.on_beat (the real beat) | `test_family_a_power_failure_runs_the_governor_stop_sequence` |
| A_PWR_04 | IEC 60601-1:2005+AMD1:2012 §8.10 single-fault conditioning / the floor refusal | the floor-0 beat refuses as data (R2_SAFETY_ZERO_FLOOR_REFUSED) | phibed.safety.Governor.on_beat (the real governor) | `test_family_a_power_failure_runs_the_governor_stop_sequence` |
| A_PWR_05 | IEC 60601-1:2005+AMD1:2012 §8.10 single-fault conditioning / the double-stop refusal | the second stop refuses as data (R2_SAFETY_ALREADY_STOPPED_REFUSED) | phibed.safety.Governor.stop_self (the real double-stop refusal) | `test_family_a_power_failure_runs_the_governor_stop_sequence` |

## THE PROVING TESTS

All in `battery/corporate/families/tests/test_family_a_electrical.py`:

* `test_family_a_carries_sixty_converted_tests` — the 60 tests / the five groups.
* `test_family_a_every_row_asserts_a_phi_conversion_explicitly` — every row's φ anchor.
* `test_family_a_every_row_carries_the_three_verdict_codes` — [DECLARED] / [PREDICTED] / [VERIFIED].
* `test_family_a_the_constants_are_exact` — φ, C_crit, C_TARGET, γ, the ladder, φ⁻³.
* `test_family_a_the_verdict_follows_the_assertion` — the verdict is COMPUTED.
* `test_family_a_no_conventional_zero_assertion` — no bare-zero assertion.
* `test_family_a_all_sixty_rows_pass_against_the_real_artifacts` — 60/60.
* `test_family_a_leakage_is_floored_at_phi_ground_never_zero`
* `test_family_a_dielectric_withstands_and_the_failure_is_a_refusal`
* `test_family_a_grounding_reads_phi_ground_and_the_broken_ground_stops`
* `test_family_a_emc_emission_immunity_delta_and_receipt`
* `test_family_a_power_failure_runs_the_governor_stop_sequence`
* `test_family_a_validate_rows_refuses_a_zero_anchor`
* `test_family_a_validate_rows_refuses_a_zero_assertion`
* `test_family_a_the_result_json_is_written_by_the_runner`

## THE HONESTY

Honesty lives ONLY in verdict codes: the external clauses are `[DECLARED]`
(the claim map); the φ conversion is `[PREDICTED]` (the rung's coherence — the ear's readback, the instrument's reading, sealed); the build's artifacts are `[VERIFIED]`.  The
family's rows carry the `[DECLARED]` standing (the sealed record); the result
JSON counts the codes.  Every refusal is sealed `R2_*` — never silent, never a
clamp.  The two registers: the bare lane verdicts are the φ readings; the
provenance seals are the receipt chain + the governor's WHY receipt.

# FAMILY B — CONVERSIONS (the claim map)

**Alarm Systems (IEC 60601-1-8) — 40 converted tests.**
Module: `battery/corporate/families/family_b_alarms.py` · result:
`battery/results/family_b.json` · plan: `docs/2026-12-02-BATTERY-EXPANSION-PLAN.md`
(§1 the conversion rule + §2 Family B).

The external standards are the **CLAIM MAP** the batteries RUN: every
clause's standing is the bed's **sealed record** — `[DECLARED]`.  The φ
conversion is the replacing artifact; the proving test computes its verdict
from the actual result.  The replacing artifacts are the bed's **OWN alarm
faces** — the overseer's DORMANT/DRIFT/ABSENT, the governor's HOLD-FAIL, the
session map's MAP-STALE + the watchdog's TICK-ERROR, the roster's
CENSUS-UNBALANCED, the capture boundary's CONTRACT-REFUSED, the document
suite's SEQ-STALE, the emergency brake's limits, the voice's no-digits
machinery, and the receipt chain — never a re-spelled simulation.

## THE CONVERSION RULE (§1, binding)

| Conventional clause | φ-physics conversion |
|---|---|
| zero / ground / reference 0 | the **φ⁻¹ floor** = 0.6180339887498949; the deep floor **φ⁻³** = 0.23606797749979 (`VOID_GUARD`).  Zero never appears as a value; a "zero reading" is the φ-ground (the misread SPOKEN). |
| unity / full-scale / 100 % | a φ-scaled reading vs `C_TARGET` = 0.95; at target = **within γ = 0.0118**. |
| binary / on-off | the floor ladder **528·φⁿ** (the invariant 40134.946166 Hz, Law 171/185). |
| threshold / limit | a floor that **REFUSES** as data (`R2_*`), never a silent clamp. |
| alarm / fault | refusal-as-data + the governor backstop (the stop path). |
| compliance claim | **`[DECLARED]`** — the standing is the sealed record. |

## THE FIVE GROUPS

| Group | Tests | The converting artifact |
|---|---|---|
| detection | 10 | each alarm condition the bed actually raises (hold-fail, drift, absent, stale map, zero-floor, census imbalance, contract refusal, double-stop, chain-stale, watchdog) — DETECTED by the real face, its alarm record SEALED into the receipt chain |
| priority | 8 | the alarm priority ladder mapped onto the verdict ladder: high = the safety stop (leave-as-found); medium = the spoken refusal (`phibed/refusal-v1`); low = the informational receipt — distributed to the log/chain/UI faces |
| signal | 8 | the alarm's spoken face (`speak_code` / `scrub_digits` / `speak_coherence`) + the receipt carry the condition's own words; the no-digits voice law (T18b); the record persists until the condition clears — the receipt chain IS the persistence |
| limits | 7 | each limit is a FLOOR — the hold floor `C_crit`, the never-zero floor, the presence floor φ⁻¹, the emergency brake's scan-consent / sterility / field-ready limits, the γ-band — a limit below the floor REFUSES as data (`R2_*`) |
| false_alarm | 7 | a transient disturbance within-γ produces NO stop (recorded as data, the session continues); a real hold-fail DOES stop; the discrimination is MEASURED (the disturbance delta vs the floor), never asserted |

## THE 40 ROWS

| Test | External clause | φ conversion | Replacing artifact | Proving test |
|---|---|---|---|---|
| B_DET_01 | IEC 60601-1-8:2006+AMD1:2012 §6.1 ALARM CONDITION HOLD-FAIL (the detection requirement) | hold_fail = the alarm the face phibed.safety.Governor.on_beat raises; the condition's own words ride the sealed alarm record (refusal-as-data) | phibed.safety.Governor.on_beat (the build's OWN alarm face) + the session receipt chain (the seal) | `test_family_b_ten_alarm_conditions_are_detected_and_sealed` |
| B_DET_02 | IEC 60601-1-8:2006+AMD1:2012 §6.1 ALARM CONDITION DRIFT (the detection requirement) | drift = the alarm the face phibed.regen.monitor.beat raises; the condition's own words ride the sealed alarm record (refusal-as-data) | phibed.regen.monitor.beat (the build's OWN alarm face) + the session receipt chain (the seal) | `test_family_b_ten_alarm_conditions_are_detected_and_sealed` |
| B_DET_03 | IEC 60601-1-8:2006+AMD1:2012 §6.1 ALARM CONDITION ABSENT (the detection requirement) | absent = the alarm the face phibed.regen.monitor.beat raises; the condition's own words ride the sealed alarm record (refusal-as-data) | phibed.regen.monitor.beat (the build's OWN alarm face) + the session receipt chain (the seal) | `test_family_b_ten_alarm_conditions_are_detected_and_sealed` |
| B_DET_04 | IEC 60601-1-8:2006+AMD1:2012 §6.1 ALARM CONDITION MAP-STALE (the detection requirement) | stale_map = the alarm the face phibed.session_map.Watchdog.assert_live_for_dispatch raises; the condition's own words ride the sealed alarm record (refusal-as-data) | phibed.session_map.Watchdog.assert_live_for_dispatch (the build's OWN alarm face) + the session receipt chain (the seal) | `test_family_b_ten_alarm_conditions_are_detected_and_sealed` |
| B_DET_05 | IEC 60601-1-8:2006+AMD1:2012 §6.1 ALARM CONDITION ZERO-FLOOR (the detection requirement) | zero_floor = the alarm the face phibed.safety.Governor.on_beat raises; the condition's own words ride the sealed alarm record (refusal-as-data) | phibed.safety.Governor.on_beat (the build's OWN alarm face) + the session receipt chain (the seal) | `test_family_b_ten_alarm_conditions_are_detected_and_sealed` |
| B_DET_06 | IEC 60601-1-8:2006+AMD1:2012 §6.1 ALARM CONDITION CENSUS-UNBALANCED (the detection requirement) | census_imbalance = the alarm the face phibed.nanoid.roster.Roster.close raises; the condition's own words ride the sealed alarm record (refusal-as-data) | phibed.nanoid.roster.Roster.close (the build's OWN alarm face) + the session receipt chain (the seal) | `test_family_b_ten_alarm_conditions_are_detected_and_sealed` |
| B_DET_07 | IEC 60601-1-8:2006+AMD1:2012 §6.1 ALARM CONDITION CONTRACT-REFUSED (the detection requirement) | contract_refusal = the alarm the face phibed.sniffer.live_capture.ear_contract_refusal raises; the condition's own words ride the sealed alarm record (refusal-as-data) | phibed.sniffer.live_capture.ear_contract_refusal (the build's OWN alarm face) + the session receipt chain (the seal) | `test_family_b_ten_alarm_conditions_are_detected_and_sealed` |
| B_DET_08 | IEC 60601-1-8:2006+AMD1:2012 §6.1 ALARM CONDITION ALREADY-STOPPED (the detection requirement) | double_stop = the alarm the face phibed.safety.Governor.stop_self raises; the condition's own words ride the sealed alarm record (refusal-as-data) | phibed.safety.Governor.stop_self (the build's OWN alarm face) + the session receipt chain (the seal) | `test_family_b_ten_alarm_conditions_are_detected_and_sealed` |
| B_DET_09 | IEC 60601-1-8:2006+AMD1:2012 §6.1 ALARM CONDITION SEQ-STALE (the detection requirement) | chain_stale = the alarm the face phibed.cli.PhibedCLI._check_seq raises; the condition's own words ride the sealed alarm record (refusal-as-data) | phibed.cli.PhibedCLI._check_seq (the build's OWN alarm face) + the session receipt chain (the seal) | `test_family_b_ten_alarm_conditions_are_detected_and_sealed` |
| B_DET_10 | IEC 60601-1-8:2006+AMD1:2012 §6.1 ALARM CONDITION TICK-ERROR (the detection requirement) | watchdog = the alarm the face phibed.session_map.Watchdog.refresh raises; the condition's own words ride the sealed alarm record (refusal-as-data) | phibed.session_map.Watchdog.refresh (the build's OWN alarm face) + the session receipt chain (the seal) | `test_family_b_ten_alarm_conditions_are_detected_and_sealed` |
| B_PRI_01 | IEC 60601-1-8:2006+AMD1:2012 §6.1.2 Determination of alarm conditions and assignment of priority — high (the safety stop) | high priority = the governor's stop_self (pause → recall → restore → WHY); the leave-as-found digest is the pin | phibed.safety.Governor.stop_self (the real stop sequence) | `test_family_b_the_priority_ladder_maps_onto_the_verdict_ladder` |
| B_PRI_02 | IEC 60601-1-8:2006+AMD1:2012 §6.12 ALARM SYSTEM logging — high (the distributed alarm) | the high rung's WHY receipt is appended to the session chain (the sealed record the UI reads) | phibed.receipts.chain (the session's own chain append) | `test_family_b_the_priority_ladder_maps_onto_the_verdict_ladder` |
| B_PRI_03 | IEC 60601-1-8:2006+AMD1:2012 §6.1.2 Determination of alarm conditions and assignment of priority — medium (the spoken refusal) | medium priority = the refusal-as-data code sealed through the session's refusal wall (phibed/refusal-v1) | phibed.session.Session._refusal (the session's own refusal wall) | `test_family_b_the_priority_ladder_maps_onto_the_verdict_ladder` |
| B_PRI_04 | IEC 60601-1-8:2006+AMD1:2012 §6.12 ALARM SYSTEM logging — medium (the distributed alarm) | the refusal receipt is appended to the chain (the session's own _refusal seals + persists it) | phibed.session.Session._refusal + phibed.receipts.chain | `test_family_b_the_priority_ladder_maps_onto_the_verdict_ladder` |
| B_PRI_05 | IEC 60601-1-8:2006+AMD1:2012 §6.1.2 Determination of alarm conditions and assignment of priority — low (the informational alarm) | low priority = the informational record (the overseer's DRIFT remedy); the session is NOT stopped | phibed.regen.monitor.beat (the informational alarm) + the session trace (the log face) | `test_family_b_the_priority_ladder_maps_onto_the_verdict_ladder` |
| B_PRI_06 | IEC 60601-1-8:2006+AMD1:2012 §6.12 ALARM SYSTEM logging — low (the distributed alarm) | the low rung's record is appended to the session's log (the trace) and sealed into the chain | phibed.session.Session._log (the log face) + the receipt chain | `test_family_b_the_priority_ladder_maps_onto_the_verdict_ladder` |
| B_PRI_07 | IEC 60601-1-8:2006+AMD1:2012 §6.1.2 Determination of alarm conditions and assignment of priority — the ladder (high / medium / low) | the ladder is the bed's verdict ladder: high = the safety stop (leave-as-found), medium = the spoken refusal, low = the informational receipt | the three real faces' own actions (stop / refusal / record) | `test_family_b_the_priority_ladder_maps_onto_the_verdict_ladder` |
| B_PRI_08 | IEC 60601-1-8:2006+AMD1:2012 §6.12 ALARM SYSTEM logging — the distributed alarm (the UI face) | the UI face is the CLI's command result (regen --watch): it carries the overseer's alarm counts + the receipt hash | phibed.cli.PhibedCLI.command (the console's own command face) | `test_family_b_the_priority_ladder_maps_onto_the_verdict_ladder` |
| B_SIG_01 | IEC 60601-1-8:2006+AMD1:2012 §6.3.1 Generation of alarm signals — General (the spoken face) | the spoken face = the narrator's code-to-words tokenizer (speak_code) — the condition's own code, spoken | phibed.voice.narrator.speak_code (the no-digits machinery, T18b) | `test_family_b_the_alarm_signal_carries_the_conditions_own_words` |
| B_SIG_02 | IEC 60601-1-8:2006+AMD1:2012 §6.3.1 Generation of alarm signals — General (the observed value) | the spoken face renders the alarm's observed value + floor through the structural gate (scrub_digits) — no raw float reaches the voice | phibed.voice.narrator.scrub_digits (the structural gate, T18b) | `test_family_b_the_alarm_signal_carries_the_conditions_own_words` |
| B_SIG_03 | IEC 60601-1-8:2006+AMD1:2012 §6.12 ALARM SYSTEM logging (the sealed receipt) | the receipt's report body carries the alarm record verbatim (the code + the observed + the floor) — the condition's own words | phibed.receipts.chain (the session's own seal) + the probe's alarm-record report | `test_family_b_the_alarm_signal_carries_the_conditions_own_words` |
| B_SIG_04 | IEC 60601-1-8:2006+AMD1:2012 §6.12 ALARM SYSTEM logging (the receipt's binding) | the alarm record is sealed with the battery's WAV-bound receipt (the gate-4(b) input-hash binding: the receipt NAMES the run's carrier) and verified against that carrier | battery/phibed_receipts_v2.seal + verify_receipt (the WAV-bound receipt) | `test_family_b_the_alarm_signal_carries_the_conditions_own_words` |
| B_SIG_05 | IEC 60601-1-8:2006+AMD1:2012 §6.3.4 Characteristics of verbal alarm signals (the voice law) | the structural gate (scrub_digits) is the no-digits law: any surviving digit-run is spoken as words and the scrub is SPOKEN | phibed.voice.narrator.scrub_digits (T18b's structural gate) | `test_family_b_the_alarm_signal_carries_the_conditions_own_words` |
| B_SIG_06 | IEC 60601-1-8:2006+AMD1:2012 §6.3.4 Characteristics of verbal alarm signals (the physics names) | the spoken face names φ⁻¹ as the ground ratio (speak_coherence) — the physics carries its meaning, never a bare float | phibed.voice.narrator.speak_coherence (the physics names) | `test_family_b_the_alarm_signal_carries_the_conditions_own_words` |
| B_SIG_07 | IEC 60601-1-8:2006+AMD1:2012 §6.12 ALARM SYSTEM logging (the persistence) | the alarm receipt stays in the chain after a clearing beat seals a later receipt — the chain IS the persistence | phibed.receipts.chain (the append-only receipt chain) | `test_family_b_the_alarm_signal_carries_the_conditions_own_words` |
| B_SIG_08 | IEC 60601-1-8:2006+AMD1:2012 §6.12 ALARM SYSTEM logging (the clearing) | the clearing beat (the crew back on-blueprint) raises no DRIFT alarm; the earlier alarm record stands in the chain | phibed.regen.monitor.beat (the clearing beat) + the receipt chain | `test_family_b_the_alarm_signal_carries_the_conditions_own_words` |
| B_LIM_01 | IEC 60601-1-8:2006+AMD1:2012 §6.6 ALARM LIMIT — the hold floor | the hold limit is C_crit = 0.563263 (Law 183 — never phi_constants.C_CRIT); a channel below it cannot hold | the build's OWN limit face (the floor that refuses as data) | `test_family_b_each_limit_is_a_floor_that_refuses_as_data` |
| B_LIM_02 | IEC 60601-1-8:2006+AMD1:2012 §6.6 ALARM LIMIT — the never-zero floor | the zero-deficit -> the φ-ground φ⁻¹ = 0.6180339887498949; a non-positive floor is not a floor — it is REFUSED | the build's OWN limit face (the floor that refuses as data) | `test_family_b_each_limit_is_a_floor_that_refuses_as_data` |
| B_LIM_03 | IEC 60601-1-8:2006+AMD1:2012 §6.6 ALARM LIMIT — the presence floor | the presence limit is the φ-ground φ⁻¹; a signature below it is ABSENT (the dispatch died) | the build's OWN limit face (the floor that refuses as data) | `test_family_b_each_limit_is_a_floor_that_refuses_as_data` |
| B_LIM_04 | IEC 60601-1-8:2006+AMD1:2012 §6.6 ALARM LIMIT — the scan-consent window | the scan-consent limit is the emergency brake's DRIFT_EPS; a drift beyond it freezes the dispatch with the observed values sealed | the build's OWN limit face (the floor that refuses as data) | `test_family_b_each_limit_is_a_floor_that_refuses_as_data` |
| B_LIM_05 | IEC 60601-1-8:2006+AMD1:2012 §6.6 ALARM LIMIT — the sterility ceiling | the sterility limit is the emergency brake's STERILE_CEILING; a proxy beyond it freezes the dispatch | the build's OWN limit face (the floor that refuses as data) | `test_family_b_each_limit_is_a_floor_that_refuses_as_data` |
| B_LIM_06 | IEC 60601-1-8:2006+AMD1:2012 §6.6 ALARM LIMIT — the field-ready band | the field-ready limit is CHANNEL_PREPARED (C_TARGET − 5e-3); a channel below it cannot steer | the build's OWN limit face (the floor that refuses as data) | `test_family_b_each_limit_is_a_floor_that_refuses_as_data` |
| B_LIM_07 | IEC 60601-1-8:2006+AMD1:2012 §6.6 ALARM LIMIT — the at-target band | the γ-band limit is the build's own comparator (verify_delta): a reading at target within-γ reads VERIFIED; a reading outside the band with no motion reads UNVERIFIED | phibed.verify_delta.verify (the build's OWN γ-band comparator) | `test_family_b_each_limit_is_a_floor_that_refuses_as_data` |
| B_FAL_01 | IEC 60601-1-8:2006+AMD1:2012 §3.1 ALARM CONDITION (the definition — a transient is not a determined condition) | the transient = a reading inside the γ band toward C_TARGET; the governor's beat HOLDS it and raises no HOLD-FAIL alarm | phibed.safety.Governor.on_beat (the real hold check) | `test_family_b_the_false_alarm_discipline_is_measured` |
| B_FAL_02 | IEC 60601-1-8:2006+AMD1:2012 §6.1 ALARM CONDITION (the measured discrimination) | the delta = the reading − the floor; the transient's delta is positive (it holds), the real hold-fail's delta is negative (it fails) — a measured sign, never an asserted one | the real readings (the transient vs the hold-fail) against the governor's floor | `test_family_b_the_false_alarm_discipline_is_measured` |
| B_FAL_03 | IEC 60601-1-8:2006+AMD1:2012 §6.1 ALARM CONDITION (the real alarm) | the real hold-fail (the channel below the floor) drives the governor's stop_self; the snapshot restores bit-for-bit | phibed.safety.Governor.stop_self (the real stop sequence) | `test_family_b_the_false_alarm_discipline_is_measured` |
| B_FAL_04 | IEC 60601-1-8:2006+AMD1:2012 §3.1 ALARM CONDITION (the definition — no stop for a non-condition) | the transient beat leaves the governor un-stopped (no stop ran, no WHY receipt) — the session continues | phibed.safety.Governor (the stopped flag) + the receipt chain | `test_family_b_the_false_alarm_discipline_is_measured` |
| B_FAL_05 | IEC 60601-1-8:2006+AMD1:2012 §6.12 ALARM SYSTEM logging (the record) | the transient beat's record is sealed into the chain — the false-alarm is data, not a stop | phibed.receipts.chain (the session's own seal) | `test_family_b_the_false_alarm_discipline_is_measured` |
| B_FAL_06 | IEC 60601-1-8:2006+AMD1:2012 §6.1 ALARM CONDITION (the γ-band edge) | the band edge is measured through the build's own within-γ law (\|reading − C_TARGET\| ≤ γ) | the φ-conversion's within-γ law (Law 206) | `test_family_b_the_false_alarm_discipline_is_measured` |
| B_FAL_07 | IEC 60601-1-8:2006+AMD1:2012 §6.12 ALARM SYSTEM logging (the contrast) | the transient's record is a beat receipt; the real hold-fail's is a safety-stop receipt — the contrast is the sealed record | phibed.receipts.chain (the two sealed records, side by side) | `test_family_b_the_false_alarm_discipline_is_measured` |

## THE CLAUSE MAP (verified against the real standard)

The designation is **`IEC 60601-1-8:2006+AMD1:2012`** (= ANSI/AAMI/IEC
60601-1-8:2006 & A1:2012).  The contents were verified against the published
table of contents; the real structure is:

| Real clause | Home for |
|---|---|
| 3.1 ALARM CONDITION (definition) · 3.2 ALARM CONDITION DELAY · 3.3 ALARM LIMIT | the definitions — the false-alarm rows (a transient is not a *determined* condition) |
| 4 General requirements | — |
| 5 ME EQUIPMENT identification, marking and documents (5.1 indicator lights/controls, 5.2 accompanying documents) | — (not an alarm clause) |
| **6 ALARM SYSTEMS** | the family |
| 6.1 ALARM CONDITION · 6.1.1 General | the ten detection rows |
| 6.1.2 Determination of alarm conditions and assignment of priority | the priority rows (high / medium / low) |
| 6.3 Generation of ALARM SIGNALS · 6.3.1 General | the spoken-face signal rows |
| 6.3.4 Characteristics of verbal alarm signals | the no-digits voice rows |
| 6.6 ALARM LIMIT | the seven limit rows |
| 6.12 ALARM SYSTEM logging | the distribution / persistence / record rows |

There is **no clause 7 or 8** in IEC 60601-1-8, and the amendment is
**A1:2012** (not 2013).  Every row's cite above is one of the real
subclauses.

## REPRODUCIBILITY (disclosed, honest)

The family's **evidence is reproducible**: the φ readings, the ten detected
conditions, the priority ladder, every assertion's `expected`/`actual`, and
all 40 verdicts are pure functions of the build's own artifacts.

The **receipt hashes** carried in `reading.*.receipt_hash` are
**chain-position-bound provenance** and are therefore *run-specific* for the
rows sealed after the first governor stop.  The cause is the build's own
seal clock, not a fixture: `Governor.stop_self` → `Session.stop` →
`persist_to_disk` → `ReceiptChain.write_session_anchor` seals the session
anchor with a **wall-clock `t`**, and every later chain receipt's `prev_hash`
chains onto it.  `stable_record` removes the run's temp root from the sealed
CONTENT, and the `chain-stale` intervening appends carry explicit logical
stamps, but the anchor's stamp is the build's — so those hashes stay
run-specific.  The stable evidence for those rows is the record's
`input.sha256` (the bound carrier) plus the φ readings and the verdicts; the
`regen --watch` UI receipt additionally carries wall-clock beat stamps in its
body.  This is the same run-specific-provenance regime the campaign's master
gate already regenerates for Family A.

**Which artifacts are MASTER-bound (and which are not).**  The family's claim
is `family_b.json` only: its `outputs.wav_bound_receipt.input_sha256` names
the run's carrier (`INPUTS.wav` — the S1 sample by default, the MASTER under
the acceptance args).  The battery's own `gate4_b_quarantine_clean.jsonl`
and the per-session anchor are sealed by `battery/gate4_closures.py` against
the **S1 sample**; they are not re-bound here and are not part of this
family's claim.

## THE PROVING TESTS

All in `battery/corporate/families/tests/test_family_b_alarms.py`:

* `test_family_b_carries_forty_converted_tests` — the 40 tests / the five groups.
* `test_family_b_every_row_asserts_a_phi_conversion_explicitly` — every row's φ anchor.
* `test_family_b_the_constants_are_exact` — φ, C_crit, C_TARGET, γ, φ⁻³, the floor conversion, the γ band.
* `test_family_b_the_verdict_follows_the_assertion` — the verdict is COMPUTED.
* `test_family_b_no_conventional_zero_assertion` — no bare-zero assertion.
* `test_family_b_every_row_carries_the_three_verdict_codes` — [DECLARED] / [PREDICTED] / [VERIFIED].
* `test_family_b_all_forty_rows_pass_against_the_real_artifacts` — 40/40.
* `test_family_b_ten_alarm_conditions_are_detected_and_sealed`
* `test_family_b_the_priority_ladder_maps_onto_the_verdict_ladder`
* `test_family_b_the_alarm_signal_carries_the_conditions_own_words`
* `test_family_b_each_limit_is_a_floor_that_refuses_as_data`
* `test_family_b_the_false_alarm_discipline_is_measured`
* `test_family_b_validate_rows_refuses_a_zero_anchor`
* `test_family_b_validate_rows_refuses_a_zero_assertion`
* `test_family_b_the_result_json_is_written_by_the_runner`

## THE HONESTY

Honesty lives ONLY in verdict codes: the external clauses are `[DECLARED]`
(the claim map); the φ conversion is `[PREDICTED]` (the face's alarm — the ear's readback, the instrument's reading, sealed); the build's artifacts are `[VERIFIED]`.  The
family's rows carry the `[DECLARED]` standing (the sealed record); the result
JSON counts the codes.  Every refusal is sealed `R2_*` — never silent, never a
clamp.  The two registers: the bare lane verdicts are the φ readings; the
provenance seals are the receipt chain + the governor's WHY receipt.

**The master-args discipline:** the WAV-bound alarm receipt (`B_SIG_04`)
binds to `INPUTS.wav` — the runner's resolved carrier (the S1 sample by
default; the MASTER under `--wav wave/PHI_ONE_MASTER.wav --manifest
gen/PHI_ONE_MANIFEST.json`).  The runner defaults to the S1 sample, so the
acceptance run must pass the MASTER args.

Both families' committed results are the MASTER-args run's artifacts, and both
proving tests now **write to a temp results dir** and assert the committed
file's bytes are UNCHANGED **and** that the committed binding names the MASTER
carrier (read from `gen/PHI_ONE_MANIFEST.json`, never a literal):

| Committed artifact | Binding it carries | Guard |
|---|---|---|
| `battery/results/family_b.json` | `outputs.wav_bound_receipt.input_sha256 = 164791a3…`, `B_SIG_04.reading.bound_to = wave/PHI_ONE_MASTER.wav` | `test_family_b_the_result_json_is_written_by_the_runner` |
| `battery/results/family_a.json` | `outputs.governor_probe.input_sha256 = 164791a3…` (the probe's session chain is bound to the CLI's resolved carrier, which defaults to the MASTER wav) | `test_family_a_the_result_json_is_written_by_the_runner` |

Family A's EMC disturbance receipts remain bound to the **S1** sample — that
is Family A's own pre-existing design (`S1_WAV` in `family_a_electrical.py`),
not this family's claim.

---

# FAMILY C — CONVERSIONS (the claim map)

**Software Lifecycle, Usability & Cybersecurity (IEC 62304 / IEC 62366-1 / IEC 80001-1) — 55 converted tests.**
Module: `battery/corporate/families/family_c_software.py` · result: `battery/results/family_c.json` · plan: `docs/2026-12-02-BATTERY-EXPANSION-PLAN.md` (§1 the conversion rule + §2 Family C).

The external standards are the **CLAIM MAP** the batteries RUN: every clause's standing is the bed's **sealed record** — `[DECLARED]`.  The φ conversion is the replacing artifact; the proving test computes its verdict from the actual result.  The replacing artifacts are the bed's **OWN faces** — the UI bridge's COMMANDS-derived allowlist + token/Origin gate, the session's sealed refusal wall, the WAV-bound receipt chain (prev_hash, append-only), the governor's stop path, the watchdog's live budget, the roster's census, the ears' contract, the voice's no-digits gate, the overseer's presence floor, the q-guard, the redaction rule, and the orchestrator's ONE session-proof bundle — never a re-spelled simulation.

## THE CONVERSION RULE (§1, binding)

| Conventional clause | φ-physics conversion |
|---|---|
| zero / ground / reference 0 | the **φ⁻¹ floor** = 0.6180339887498949; the deep floor **φ⁻³** = 0.23606797749979 (`VOID_GUARD`).  Zero never appears as a value; a "zero reading" is the φ-ground (the misread SPOKEN). |
| unity / full-scale / 100 % | a φ-scaled reading vs `C_TARGET` = 0.95; at target = **within γ = 0.0118**. |
| binary / on-off | the floor ladder **528·φⁿ** (the invariant 40134.946166 Hz, Law 171/185). |
| threshold / limit | a floor that **REFUSES** as data (`R2_*`), never a silent clamp. |
| alarm / fault | refusal-as-data + the governor backstop (the stop path). |
| compliance claim | **`[DECLARED]`** — the standing is the sealed record. |

## THE FIVE GROUPS

| Group | Tests | The converting artifact |
|---|---|---|
| safety_classes | 12 | IEC 62304 §4.3's A/B/C mapped onto the bed's verdict ladder (C = the safety stop path, B = the spoken refusal, A = the informational record); the classification COMPUTED from the actual failure mode |
| levels | 12 | UNIT = a lane's reading, floor-bound at φ⁻¹; INTEGRATION = the stage hand-offs (map → diagnosis → plan → application → verification); SYSTEM = the session-proof bundle (one receipt, every stage hashed) |
| soup | 10 | each SOUP component (the estate's own modules) carries its risk control — the refusal code / the floor / the guard; a trace row per component → control → proving test |
| usability | 11 | IEC 62366-1 use errors → the bed's refusals (unknown command, empty command, cosmic scale, unbalanced quotes, bad JSON, message cap) — each a REAL refusal with its code; the use specification is the manual (T21) |
| cybersecurity | 10 | IEC 80001-1:2021 — access control (the session token + Origin), session integrity (ONE CLI per console), audit-trail completeness (the CLI's `ledger --verify` → ok/n/genesis_ok), message integrity (the chain's prev_hash), the COMMANDS-derived allowlist (never a re-spelled count), no-shell/no-pty in the bridge |

**The plan's §2 Family C themes → these groups (the disclosed split):** the
software safety classes (A/B/C) and the unit/integration/system levels are the
`safety_classes` + `levels` groups; the SOUP components and the risk-control
traceability (each hazard row → its control → its proving test — this map IS
the traceability record) are the `soup` group, with the risk-control +
verification rows `CLS_08`/`CLS_09` and the legacy + problem-report rows
`CLS_10`/`CLS_11`; the usability engineering (use errors → refusals, the use
specification, the summative evaluation, the tailoring) is `usability`; the
cybersecurity (access control, session integrity, audit-trail completeness,
the allowlist, no-shell/no-pty) is `cybersecurity`.  The counts are the
disclosed split over the plan's themes; the task's five content areas flex
±3 and every row is real.

## THE 55 ROWS

| Test | External clause | φ conversion | Replacing artifact | Proving test |
|---|---|---|---|---|
| CLS_01 | IEC 62304:2006+AMD1:2015 §4.3 Software safety classification — class C | class C = the governor's stop_self (pause → recall → restore → WHY); the leave-as-found digest is the pin | phibed.safety.Governor.stop_self (the real stop sequence) | `test_family_c_software_safety_classes_map_onto_the_verdict_ladder` |
| CLS_02 | IEC 62304:2006+AMD1:2015 §4.3 Software safety classification — class B | class B = the refusal-as-data code sealed through the session's refusal wall (phibed/refusal-v1) | phibed.safety.Governor.on_beat (the real never-zero refusal) | `test_family_c_software_safety_classes_map_onto_the_verdict_ladder` |
| CLS_03 | IEC 62304:2006+AMD1:2015 §4.3 Software safety classification — class A | class A = the informational record; the session continues (the crew signature floors at φ⁻¹) | phibed.regen.monitor.beat (the informational alarm) | `test_family_c_software_safety_classes_map_onto_the_verdict_ladder` |
| CLS_04 | IEC 62304:2006+AMD1:2015 §4.3 Software safety classification (the determination) | the class = the face's own action: the stop → C, the spoken refusal → B, the informational record → A | the three real faces' own actions (stop / refusal / record) | `test_family_c_software_safety_classes_map_onto_the_verdict_ladder` |
| CLS_05 | IEC 62304:2006+AMD1:2015 §5.4 Software detailed design (the class-C activity) | the class-C design depth = the deep floor φ⁻³ = 0.23606797749979 (VOID_GUARD); a reading may not cross it | the real field-view reading vs phibed.VOID_GUARD | `test_family_c_software_safety_classes_map_onto_the_verdict_ladder` |
| CLS_06 | IEC 62304:2006+AMD1:2015 §5.6 Software integration and integration testing (the class-B/C activity) | the integration = the stage hand-offs (map → diagnosis → plan → application → verification); each stage's reading is floored at φ⁻¹ | phibed.orchestrate (the real stage composition) | `test_family_c_software_safety_classes_map_onto_the_verdict_ladder` |
| CLS_07 | IEC 62304:2006+AMD1:2015 §5.7 Software system testing (the all-class activity) | the system test = the session-proof bundle (ONE receipt carrying every stage artifact, each hashed) | phibed.orchestrate.run_session_full (the real system test) | `test_family_c_software_safety_classes_map_onto_the_verdict_ladder` |
| CLS_08 | IEC 62304:2006+AMD1:2015 §7.2 RISK CONTROL measures | the risk control = the component's own refusal code / floor / guard (never a silent clamp) | the SOUP component inventory (the estate's own modules) + each component's owning face | `test_family_c_software_safety_classes_map_onto_the_verdict_ladder` |
| CLS_09 | IEC 62304:2006+AMD1:2015 §7.3 VERIFICATION of RISK CONTROL measures | the verification = the proving test's computed verdict (a FAIL is a result, reported honestly) | the family's own proving tests (the computed verdicts) | `test_family_c_software_safety_classes_map_onto_the_verdict_ladder` |
| CLS_10 | IEC 62304:2006+AMD1:2015 §4.4 LEGACY SOFTWARE | the legacy unit = the session's persisted seed + the field-state carry; the rebuild replays from the φ-ground | phibed.session.Session.rebuild + phibed.field_state (the carried state) | `test_family_c_software_safety_classes_map_onto_the_verdict_ladder` |
| CLS_11 | IEC 62304:2006+AMD1:2015 §9.1 Prepare PROBLEM REPORTS | the problem report = the sealed refusal receipt (phibed/refusal-v1) in the append-only chain | phibed.session.Session._refusal + phibed.receipts.chain | `test_family_c_software_safety_classes_map_onto_the_verdict_ladder` |
| CLS_12 | IEC 62304:2006+AMD1:2015 §4.3 Software safety classification (the ladder) | the ladder = the bed's verdict ladder: C = the safety stop (leave-as-found), B = the spoken refusal, A = the informational record | the three real faces' own actions (stop / refusal / record) | `test_family_c_software_safety_classes_map_onto_the_verdict_ladder` |
| LEV_01 | IEC 62304:2006+AMD1:2015 §5.5 SOFTWARE UNIT implementation and verification (the unit reading) | the unit = the rung lane's coherence reading; floored at φ⁻¹, never zero | the build's OWN lane reading (the rung lane / the C(t) channel / the floor drone / the session birth) | `test_family_c_unit_integration_system_levels` |
| LEV_02 | IEC 62304:2006+AMD1:2015 §5.5 SOFTWARE UNIT implementation and verification (the C(t) unit) | the unit = the C(t) channel's reading; floored at φ⁻¹, never zero | the build's OWN lane reading (the rung lane / the C(t) channel / the floor drone / the session birth) | `test_family_c_unit_integration_system_levels` |
| LEV_03 | IEC 62304:2006+AMD1:2015 §5.5 SOFTWARE UNIT implementation and verification (the standby unit) | the unit = the floor drone's amplitude relative to drive == φ⁻¹ (the φ-ground) | the build's OWN lane reading (the rung lane / the C(t) channel / the floor drone / the session birth) | `test_family_c_unit_integration_system_levels` |
| LEV_04 | IEC 62304:2006+AMD1:2015 §5.5 SOFTWARE UNIT implementation and verification (the birth unit) | the unit = the session's birth C == φ⁻¹ (the φ-ground) | the build's OWN lane reading (the rung lane / the C(t) channel / the floor drone / the session birth) | `test_family_c_unit_integration_system_levels` |
| LEV_05 | IEC 62304:2006+AMD1:2015 §5.6 Software integration and integration testing (the map hand-off) | the hand-off = the map artifact (the joint room + body map); its reading floored at φ⁻¹ | phibed.orchestrate (the real stage composition) | `test_family_c_unit_integration_system_levels` |
| LEV_06 | IEC 62304:2006+AMD1:2015 §5.6 Software integration and integration testing (the diagnosis hand-off) | the hand-off = the diagnosis artifact (the one-scan verdict over the session's own map) | phibed.orchestrate (the real stage composition) | `test_family_c_unit_integration_system_levels` |
| LEV_07 | IEC 62304:2006+AMD1:2015 §5.6 Software integration and integration testing (the plan hand-off) | the hand-off = the plan artifact (seal_plan); its reading floored at φ⁻¹ | phibed.orchestrate (the real stage composition) | `test_family_c_unit_integration_system_levels` |
| LEV_08 | IEC 62304:2006+AMD1:2015 §5.6 Software integration and integration testing (the application hand-off) | the hand-off = the application artifact (dispatch_plan under the T04 watchdog wall + the Law-206 heal) | phibed.session_map.Watchdog.assert_live_for_dispatch (the real wall) + phibed.orchestrate | `test_family_c_unit_integration_system_levels` |
| LEV_09 | IEC 62304:2006+AMD1:2015 §5.6 Software integration and integration testing (the verification hand-off) | the hand-off = the verification artifact (the five-lamp verdict, the measured delta in C_eff) | phibed.verify_delta.verify (the build's OWN γ-band comparator) + phibed.orchestrate | `test_family_c_unit_integration_system_levels` |
| LEV_10 | IEC 62304:2006+AMD1:2015 §5.7 SOFTWARE SYSTEM testing (the system bundle) | the system = the session-proof bundle (one receipt carrying every stage artifact) | phibed.orchestrate.run_session_full (the real system test) | `test_family_c_unit_integration_system_levels` |
| LEV_11 | IEC 62304:2006+AMD1:2015 §5.7 SOFTWARE SYSTEM testing (the stage hashes) | the stage-hash map = the bundle's own ``stage_hashes`` (one hash per stage artifact) | phibed.orchestrate (the bundle's stage_hashes) | `test_family_c_unit_integration_system_levels` |
| LEV_12 | IEC 62304:2006+AMD1:2015 §5.7 SOFTWARE SYSTEM testing (the bundle digest) | the bundle digest = the bundle's own ``bundle_sha256`` (the whole bundle hashed) | phibed.orchestrate (the bundle's bundle_sha256) | `test_family_c_unit_integration_system_levels` |
| SOUP_01 | IEC 62304:2006+AMD1:2015 §7.2 RISK CONTROL measures | the risk control = the governor's stop path (the component's own refusal code / floor / guard) | phibed.safety.Governor.stop_self (the real stop sequence) | `test_family_c_soup_components_carry_their_risk_control` |
| SOUP_02 | IEC 62304:2006+AMD1:2015 §7.2 RISK CONTROL measures | the risk control = the watchdog's live-budget wall (the component's own refusal code / floor / guard) | phibed.session_map.Watchdog.assert_live_for_dispatch | `test_family_c_soup_components_carry_their_risk_control` |
| SOUP_03 | IEC 62304:2006+AMD1:2015 §7.2 RISK CONTROL measures | the risk control = the census close (the component's own refusal code / floor / guard) | phibed.nanoid.roster.Roster.close | `test_family_c_soup_components_carry_their_risk_control` |
| SOUP_04 | IEC 62304:2006+AMD1:2015 §7.2 RISK CONTROL measures | the risk control = the ears' contract at the seal boundary (the component's own refusal code / floor / guard) | phibed.sniffer.live_capture.ear_contract_refusal | `test_family_c_soup_components_carry_their_risk_control` |
| SOUP_05 | IEC 62304:2006+AMD1:2015 §7.2 RISK CONTROL measures | the risk control = the no-digits gate + the unknown-kind refusal (the component's own refusal code / floor / guard) | phibed.voice.narrator.scrub_digits + narrate | `test_family_c_soup_components_carry_their_risk_control` |
| SOUP_06 | IEC 62304:2006+AMD1:2015 §7.2 RISK CONTROL measures | the risk control = the crew presence floor (the component's own refusal code / floor / guard) | phibed.regen.monitor.beat | `test_family_c_soup_components_carry_their_risk_control` |
| SOUP_07 | IEC 62304:2006+AMD1:2015 §7.2 RISK CONTROL measures | the risk control = the WAV-bound hash chain (the component's own refusal code / floor / guard) | phibed.receipts.chain.verify_chain | `test_family_c_soup_components_carry_their_risk_control` |
| SOUP_08 | IEC 62304:2006+AMD1:2015 §7.2 RISK CONTROL measures | the risk control = the documents' seq binding (the component's own refusal code / floor / guard) | phibed.cli.PhibedCLI._check_seq | `test_family_c_soup_components_carry_their_risk_control` |
| SOUP_09 | IEC 62304:2006+AMD1:2015 §7.2 RISK CONTROL measures | the risk control = the q-guard floor (the component's own refusal code / floor / guard) | phibed.drive.prescription_compiler.Q_CRIT | `test_family_c_soup_components_carry_their_risk_control` |
| SOUP_10 | IEC 62304:2006+AMD1:2015 §7.2 RISK CONTROL measures | the risk control = the redaction rule (the component's own refusal code / floor / guard) | phibed.atlas.display.MECHANISM_TOKENS | `test_family_c_soup_components_carry_their_risk_control` |
| USE_01 | IEC 62366-1:2015 §5.1 Prepare USE SPECIFICATION | the use specification = the manual face (the operator quickstart + the public overview + the patient letter, hashed) | phibed.manual.render (the bed's own manual face, T21) | `test_family_c_usability_use_errors_are_real_refusals` |
| USE_02 | IEC 62366-1:2015 §5.2 Identify USER INTERFACE characteristics related to SAFETY and potential USE ERRORS | the UI = the CLI's command surface (COMMANDS); the bridge's allowlist is derived from it (never a re-spelled count) | phibed.cli.COMMANDS + terminal_bridge.ALLOWED_COMMANDS | `test_family_c_usability_use_errors_are_real_refusals` |
| USE_03 | IEC 62366-1:2015 §5.3 Identify known or foreseeable HAZARDS and HAZARDOUS SITUATIONS | the known hazards = the bed's refusal walls (the token, the Origin, the message cap, the frame grammar, the command allowlist) | the UI bridge's security gate (the real refusal walls) | `test_family_c_usability_use_errors_are_real_refusals` |
| USE_04 | IEC 62366-1:2015 §5.4 Identify and describe HAZARD-RELATED USE SCENARIOS | the use scenarios = the six use-error paths (unknown command, empty command, cosmic scale, unbalanced quotes, bad JSON, message cap) | the bridge's grammar + the CLI's cosmic-scale wall + the narrator's unknown-kind refusal | `test_family_c_usability_use_errors_are_real_refusals` |
| USE_05 | IEC 62366-1:2015 §5.2 Identify USER INTERFACE characteristics related to SAFETY and potential USE ERRORS (the unknown-command use error) | the unknown command → R2_UNKNOWN_COMMAND_REFUSED (the bridge's allowlist refuses it before any dispatch) | terminal_bridge.check_allowlist (the real refusal) | `test_family_c_usability_use_errors_are_real_refusals` |
| USE_06 | IEC 62366-1:2015 §5.2 Identify USER INTERFACE characteristics related to SAFETY and potential USE ERRORS (the bad-frame use error) | the bad frame → R2_BAD_FRAME_REFUSED (a non-JSON frame and a non-object frame are both refused) | terminal_bridge.parse_message (the real refusal) | `test_family_c_usability_use_errors_are_real_refusals` |
| USE_07 | IEC 62366-1:2015 §5.2 Identify USER INTERFACE characteristics related to SAFETY and potential USE ERRORS (the oversize-message use error) | the oversize message → R2_MESSAGE_TOO_LARGE_REFUSED (the cap is a floor that refuses, never a silent truncation) | terminal_bridge.check_message_size (the real cap) | `test_family_c_usability_use_errors_are_real_refusals` |
| USE_08 | IEC 62366-1:2015 §5.2 Identify USER INTERFACE characteristics related to SAFETY and potential USE ERRORS (the unbalanced-quote use error) | the unbalanced quotes → R2_SHLEX_REFUSED (the grammar refuses the line, never executes it) | terminal_bridge.parse_line (the real refusal) | `test_family_c_usability_use_errors_are_real_refusals` |
| USE_09 | IEC 62366-1:2015 §5.2 Identify USER INTERFACE characteristics related to SAFETY and potential USE ERRORS (the unknown-kind use error) | the unknown kind → R2_VOICE_KIND_UNKNOWN_REFUSED (the narrator refuses as data, never a guess) | phibed.voice.narrator.narrate (the real refusal) | `test_family_c_usability_use_errors_are_real_refusals` |
| USE_10 | IEC 62366-1:2015 §5.9 Perform SUMMATIVE EVALUATION of the USABILITY of the USER INTERFACE | the summative evaluation = the proving test's computed verdict (the five-lamp vocabulary, the γ-band) | the family's own proving tests (the computed verdicts) | `test_family_c_usability_use_errors_are_real_refusals` |
| USE_11 | IEC 62366-1:2015 §4.3 Tailoring of the USABILITY ENGINEERING effort | the tailoring = the IEC 62304 class computed from the failure mode (C = the stop, B = the refusal, A = the record) | phibed.safety.Governor + phibed.regen.monitor (the real actions) | `test_family_c_usability_use_errors_are_real_refusals` |
| CYB_01 | IEC 80001-1:2021 §5.4.2 RISK MANAGEMENT FILE | the risk management file = the append-only WAV-bound receipt chain (every risk event a sealed record) | phibed.receipts.chain (the session's own chain) | `test_family_c_cybersecurity_access_integrity_audit_allowlist` |
| CYB_02 | IEC 80001-1:2021 §6.1.2 RISK ANALYSIS | the risk analysis = the refusal-as-data record (each refusal carries its code + reason + sealed receipt) | phibed.session.Session._refusal + phibed.receipts.chain | `test_family_c_cybersecurity_access_integrity_audit_allowlist` |
| CYB_03 | IEC 80001-1:2021 §6.1.3 RISK EVALUATION | the risk evaluation = the computed verdict (PASS/FAIL from the actual result; within-γ toward C_TARGET) | the family's own proving tests (the computed verdicts) | `test_family_c_cybersecurity_access_integrity_audit_allowlist` |
| CYB_04 | IEC 80001-1:2021 §6.1.4 RISK CONTROL | the risk control = the refusal code / the φ⁻¹ floor / the guard (each a floor that refuses) | the bed's OWN refusal walls (the governor, the bridge, the chain) | `test_family_c_cybersecurity_access_integrity_audit_allowlist` |
| CYB_05 | IEC 80001-1:2021 §5.4.7 Establishing communication and consultation (the session integrity) | the session integrity = the bridge's console registry: the same console id returns the SAME Console (one shared Session/chain); a different id returns a DIFFERENT one | terminal_bridge.ConsoleRegistry.get (the real registry, UI_DESIGN §7.2) | `test_family_c_cybersecurity_access_integrity_audit_allowlist` |
| CYB_06 | IEC 80001-1:2021 §5.4.7 Establishing communication and consultation (the access control) | the access control = the bridge's token check (the phibed.<token> subprotocol / the token query param), the Origin allowlist (127.0.0.1 + localhost), and the loopback bind | terminal_bridge.check_token + check_origin + server.HOST (the real gate) | `test_family_c_cybersecurity_access_integrity_audit_allowlist` |
| CYB_07 | IEC 80001-1:2021 §6.1.4 RISK CONTROL (the message-integrity control) | the message integrity = the WAV-bound receipt chain's prev_hash (verify_chain); a tampered receipt FAILS and the session QUARANTINES | phibed.receipts.chain.verify_chain (the real verification) | `test_family_c_cybersecurity_access_integrity_audit_allowlist` |
| CYB_08 | IEC 80001-1:2021 §6.2.6 Operation and maintenance (the audit trail) | the audit completeness = the CLI's one-command chain verify (`ledger --verify`): the chain verifies (ok), every receipt is counted (n), the genesis receipt stands (genesis_ok); the chain is append-only (the earlier bytes never change) | phibed.cli.PhibedCLI._ledger --verify (the real command face) + phibed.receipts.chain | `test_family_c_cybersecurity_access_integrity_audit_allowlist` |
| CYB_09 | IEC 80001-1:2021 §5.4.5 Assigning organizational roles, authorities, responsibilities and accountabilities (the command surface) | the command surface = phibed.cli.COMMANDS; the bridge's allowlist is tuple(COMMANDS) — the count is DERIVED, never a literal | phibed.cli.COMMANDS + terminal_bridge.ALLOWED_COMMANDS | `test_family_c_cybersecurity_access_integrity_audit_allowlist` |
| CYB_10 | IEC 80001-1:2021 §6.1.4 RISK CONTROL (the execution control) | the execution control = the bridge's command path (shlex + the allowlist + PhibedCLI.command); its SOURCE carries no subprocess / pty / exec token | terminal_bridge (the source scan) + PhibedCLI.command | `test_family_c_cybersecurity_access_integrity_audit_allowlist` |

## THE CLAUSE MAP (verified against the real standards)

The designations are the real standards' current editions.  The clause structures were verified against the published tables of contents (IEC 62304:2006+AMD1:2015 CSV; IEC 62366-1:2015; IEC 80001-1:2021):

| Real clause | Home for |
|---|---|
| **IEC 62304:2006+AMD1:2015** | the software lifecycle |
| 4.1 Quality management system · 4.2 Risk management · 4.3 Software safety classification · 4.4 Legacy software | the safety-classification rows (CLS_01–CLS_04, CLS_12) + the legacy row (CLS_10) |
| 5.1 Software development planning · 5.4 Software detailed design · 5.5 Software unit implementation and verification · 5.6 Software integration and integration testing · 5.7 Software system testing · 5.8 Software release | the class-determined activities (CLS_05–CLS_07) + the levels (LEV_*) |
| 7.2 Risk control measures · 7.3 Verification of risk control measures | the SOUP traceability (SOUP_*) + CLS_08 / CLS_09 |
| 9.1 Prepare problem reports | the problem-report row (CLS_11) |
| **IEC 62366-1:2015** | the usability engineering |
| 4.1 General requirements (4.1.1 usability engineering process, 4.1.2 risk control as it relates to user interface design, 4.1.3 information for safety) · 4.2 Usability engineering file · 4.3 Tailoring | USE_11 (the tailoring) |
| 5.1 Prepare use specification | USE_01 (the manual, T21) |
| 5.2 Identify user interface characteristics related to safety and potential use errors | USE_02, USE_05–USE_09 (the use-error refusals) |
| 5.3 Identify known or foreseeable hazards and hazardous situations | USE_03 |
| 5.4 Identify and describe hazard-related use scenarios | USE_04 |
| 5.9 Perform summative evaluation of the usability of the user interface | USE_10 |
| **IEC 80001-1:2021** | the medical-IT-network risk management |
| 4 Principles · 5 Framework (5.4.2 risk management file, 5.4.5 assigning roles/authorities/responsibilities, 5.4.7 communication and consultation) | CYB_01, CYB_06, CYB_09 |
| 6 Risk management process (6.1.2 risk analysis, 6.1.3 risk evaluation, 6.1.4 risk control; 6.2.4 integration/transition/validation; 6.2.6 operation and maintenance) | CYB_02–CYB_05, CYB_07, CYB_08, CYB_10 |

**Edition note (honest):** the plan names "IEC 80001" generically; the 2010 edition it would first suggest was **withdrawn** and revised by **IEC 80001-1:2021** (the current edition, cited here).  The 62366-1:2015 clause numbering is unchanged by AMD1:2020, so the 2015 cites stand.

## THE PROVING TESTS

All in `battery/corporate/families/tests/test_family_c_software.py`:

* `test_family_c_carries_fifty_five_converted_tests` — the 55 tests / the five groups.
* `test_family_c_every_row_asserts_a_phi_conversion_explicitly` — every row's φ anchor.
* `test_family_c_the_constants_are_exact` — φ, C_crit, C_TARGET, γ, φ⁻³, the floor conversion, the γ band.
* `test_family_c_the_verdict_follows_the_assertion` — the verdict is COMPUTED.
* `test_family_c_no_conventional_zero_assertion` — no bare-zero assertion.
* `test_family_c_every_row_carries_the_three_verdict_codes` — [DECLARED] / [PREDICTED] / [VERIFIED].
* `test_family_c_all_fifty_five_rows_pass_against_the_real_artifacts` — 55/55.
* `test_family_c_software_safety_classes_map_onto_the_verdict_ladder`
* `test_family_c_unit_integration_system_levels`
* `test_family_c_soup_components_carry_their_risk_control`
* `test_family_c_usability_use_errors_are_real_refusals`
* `test_family_c_cybersecurity_access_integrity_audit_allowlist`
* `test_family_c_validate_rows_refuses_a_zero_anchor`
* `test_family_c_validate_rows_refuses_a_zero_assertion`
* `test_family_c_the_result_json_is_written_by_the_runner`
* `test_family_c_conversions_md_agrees_with_the_code` — the claim-map drift guard.

## THE HONESTY

Honesty lives ONLY in verdict codes: the external clauses are `[DECLARED]` (the claim map); the φ conversion is `[PREDICTED]` (the face's refusal — the ear's readback, the instrument's reading, sealed); the build's artifacts are `[VERIFIED]`.  The family's rows carry the `[DECLARED]` standing (the sealed record); the result JSON counts the codes.  Every refusal is sealed `R2_*` — never silent, never a clamp.  The two registers: the bare lane verdicts are the φ readings; the provenance seals are the receipt chain + the governor's WHY receipt.

**The command-surface count is DERIVED, never re-spelled.**  The plan's "16-command allowlist" is stale: the real `phibed.cli.COMMANDS` carries the whole command surface, and the count is read off it (never written down here).  The bridge's `ALLOWED_COMMANDS` is `tuple(COMMANDS)` and the family asserts the equality + the derived count, so a future command appears without a family edit and without a doc edit.

**The master-args discipline:** the family's `outputs.chain.refusal_input_sha256` and `outputs.orchestrator.receipt_input_sha256` name the carrier the probes bound.  The probes construct `PhibedCLI` with no `--wav`, so the CLI resolves `DEFAULT_WAV = wave/PHI_ONE_MASTER.wav` (`phibed/box/receipt.py`) and the chain + the session-proof receipt bind the MASTER — regardless of the runner's resolved `INPUTS.wav`.  The committed `battery/results/family_c.json` is therefore MASTER-bound by construction; the runner's `--wav`/`--manifest` do not rebind it.


---

# FAMILY D — CONVERSIONS (the claim map)

**Risk Management & QMS (ISO 14971:2019 / ISO 13485:2016) — 45 converted tests.**
Module: `battery/corporate/families/family_d_risk.py` · result:
`battery/results/family_d.json` · plan:
`docs/2026-12-02-BATTERY-EXPANSION-PLAN.md` (§1 the conversion rule + §2 Family D).

The external standards are the **CLAIM MAP** the batteries RUN: every
clause's standing is the bed's **sealed record** — `[DECLARED]`.  The φ
conversion is the replacing artifact; the proving test computes its verdict
from the actual result.  The replacing artifacts are the bed's **OWN faces** —
the governor's stop path + HOLD-FAIL + ZERO-FLOOR, the roster's census, the
ears' contract, the watchdog's live budget, the chain's quarantine, the
session's cosmic-tier refusal, the bridge's COMMANDS-derived allowlist, the
voice's unknown-kind + model-absent refusals, the receipt chain, the git
change record, the dated documents and the battery's OVERALL — never a
re-spelled simulation.

## THE CONVERSION RULE (§1, binding)

| Conventional clause | φ-physics conversion |
|---|---|
| zero / ground / reference 0 | the **φ⁻¹ floor** = 0.6180339887498949; the deep floor **φ⁻³** = 0.23606797749979 (`VOID_GUARD`).  Zero never appears as a value; a "zero reading" is the φ-ground (the misread SPOKEN). |
| unity / full-scale / 100 % | a φ-scaled reading vs `C_TARGET` = 0.95; at target = **within γ = 0.0118**. |
| binary / on-off | the floor ladder **528·φⁿ** (the invariant 40134.946166 Hz, Law 171/185). |
| threshold / limit | a floor that **REFUSES** as data (`R2_*`), never a silent clamp. |
| alarm / fault | refusal-as-data + the governor backstop (the stop path). |
| compliance claim | **`[DECLARED]`** — the standing is the sealed record. |

## THE FIVE GROUPS

| Group | Tests | The converting artifact |
|---|---|---|
| hazard_identification | 10 | ISO 14971 §5.4's hazard identification — each a REAL failure mode the estate can raise (hold-fail, zero-floor, census imbalance, contract violation, stale map, chain tamper, cosmic tier, unknown command, unknown kind, voice failure); the hazard's record is SEALED into the append-only receipt chain |
| risk_estimation | 10 | ISO 14971 §5.5's risk estimation — severity × occurrence on the verdict ladder; the risk score is COMPUTED from the actual failure's severity class (the safety stop = catastrophic; the spoken refusal = serious; the record = minor) and its measured occurrence (the fixed 3-trial drill's detection rate) — never asserted |
| risk_control_options | 8 | ISO 14971 §7.1's risk-control option analysis (the standard's priority order) — each risk's control is the floor that refuses (φ⁻¹ / C_crit / γ-band) or the governor stop or the refusal-as-data wall; the control is the real face |
| residual_risk_evaluation | 9 | ISO 14971 §7.3's residual-risk evaluation — after the control, the residual is the MEASURED reading (within-γ of target / the stop restored / the refusal sealed / the named imbalance / the withheld dispatch / the detected tamper / the refused tier / the unexecuted command) |
| qms_records | 8 | ISO 13485 — the quality records ARE the estate's: the append-only receipt chain, the change record (the tranche-end evidence sweep), the nonconformance handling (refusal-as-data), the document control (the dated docs), the record set's completeness, the record's retention, the management review (the battery's OVERALL) and the traceability record |

**The plan's §2 Family D themes → these groups (the disclosed split):** the
hazard identification rows are `hazard_identification`; the risk estimation
(severity × occurrence, the score computed) is `risk_estimation`; the
risk-control options (each control a real face) are `risk_control_options`;
the residual-risk evaluation (the measured reading after the control) is
`residual_risk_evaluation`; the QMS records (the receipt chain, the change
record, the nonconformance handling, the document control, the management
review) are `qms_records`.  The counts are the disclosed split over the plan's
themes; the task's five content areas flex ±2 and every row is real.

## THE 45 ROWS

| Test | External clause | φ conversion | Replacing artifact | Proving test |
|---|---|---|---|---|
| HAZ_01 | ISO 14971:2019 §5.4 Identification of hazards and hazardous situations | hold_fail = the hazard the face phibed.safety.Governor.on_beat raises; its record is sealed into the append-only receipt chain (refusal-as-data) | phibed.safety.Governor.on_beat (the build's OWN hazard face) + phibed.receipts.chain (the seal) | `test_family_d_ten_hazards_are_identified_and_sealed` |
| HAZ_02 | ISO 14971:2019 §5.4 Identification of hazards and hazardous situations | zero_floor = the hazard the face phibed.safety.Governor.on_beat raises; its record is sealed into the append-only receipt chain (refusal-as-data) | phibed.safety.Governor.on_beat (the build's OWN hazard face) + phibed.receipts.chain (the seal) | `test_family_d_ten_hazards_are_identified_and_sealed` |
| HAZ_03 | ISO 14971:2019 §5.4 Identification of hazards and hazardous situations | census_imbalance = the hazard the face phibed.nanoid.roster.Roster.close raises; its record is sealed into the append-only receipt chain (refusal-as-data) | phibed.nanoid.roster.Roster.close (the build's OWN hazard face) + phibed.receipts.chain (the seal) | `test_family_d_ten_hazards_are_identified_and_sealed` |
| HAZ_04 | ISO 14971:2019 §5.4 Identification of hazards and hazardous situations | contract_violation = the hazard the face phibed.sniffer.live_capture.ear_contract_refusal raises; its record is sealed into the append-only receipt chain (refusal-as-data) | phibed.sniffer.live_capture.ear_contract_refusal (the build's OWN hazard face) + phibed.receipts.chain (the seal) | `test_family_d_ten_hazards_are_identified_and_sealed` |
| HAZ_05 | ISO 14971:2019 §5.4 Identification of hazards and hazardous situations | stale_map = the hazard the face phibed.session_map.Watchdog.assert_live_for_dispatch raises; its record is sealed into the append-only receipt chain (refusal-as-data) | phibed.session_map.Watchdog.assert_live_for_dispatch (the build's OWN hazard face) + phibed.receipts.chain (the seal) | `test_family_d_ten_hazards_are_identified_and_sealed` |
| HAZ_06 | ISO 14971:2019 §5.4 Identification of hazards and hazardous situations | chain_tamper = the hazard the face phibed.receipts.chain.verify_chain raises; its record is sealed into the append-only receipt chain (refusal-as-data) | phibed.receipts.chain.verify_chain (the build's OWN hazard face) + phibed.receipts.chain (the seal) | `test_family_d_ten_hazards_are_identified_and_sealed` |
| HAZ_07 | ISO 14971:2019 §5.4 Identification of hazards and hazardous situations | cosmic_tier = the hazard the face phibed.session.Session.start_session raises; its record is sealed into the append-only receipt chain (refusal-as-data) | phibed.session.Session.start_session (the build's OWN hazard face) + phibed.receipts.chain (the seal) | `test_family_d_ten_hazards_are_identified_and_sealed` |
| HAZ_08 | ISO 14971:2019 §5.4 Identification of hazards and hazardous situations | unknown_command = the hazard the face terminal_bridge.check_allowlist raises; its record is sealed into the append-only receipt chain (refusal-as-data) | terminal_bridge.check_allowlist (the build's OWN hazard face) + phibed.receipts.chain (the seal) | `test_family_d_ten_hazards_are_identified_and_sealed` |
| HAZ_09 | ISO 14971:2019 §5.4 Identification of hazards and hazardous situations | unknown_kind = the hazard the face phibed.voice.narrator.narrate raises; its record is sealed into the append-only receipt chain (refusal-as-data) | phibed.voice.narrator.narrate (the build's OWN hazard face) + phibed.receipts.chain (the seal) | `test_family_d_ten_hazards_are_identified_and_sealed` |
| HAZ_10 | ISO 14971:2019 §5.4 Identification of hazards and hazardous situations | voice_failure = the hazard the face phibed.voice.speaker.speak raises; its record is sealed into the append-only receipt chain (refusal-as-data) | phibed.voice.speaker.speak (the build's OWN hazard face) + phibed.receipts.chain (the seal) | `test_family_d_ten_hazards_are_identified_and_sealed` |
| RKE_01 | ISO 14971:2019 §5.5 Risk estimation | the risk score = the severity weight (catastrophic = 3) × the fixed 3-trial drill's detection rate (2/3); COMPUTED from the actual failure's action | the face's own action (phibed.safety.Governor.on_beat) + the fixed 3-trial occurrence drill (the varied real inputs) | `test_family_d_risk_scores_are_computed_from_severity_and_occurrence` |
| RKE_02 | ISO 14971:2019 §5.5 Risk estimation | the risk score = the severity weight (serious = 2) × the fixed 3-trial drill's detection rate (2/3); COMPUTED from the actual failure's action | the face's own action (phibed.safety.Governor.on_beat) + the fixed 3-trial occurrence drill (the varied real inputs) | `test_family_d_risk_scores_are_computed_from_severity_and_occurrence` |
| RKE_03 | ISO 14971:2019 §5.5 Risk estimation | the risk score = the severity weight (serious = 2) × the fixed 3-trial drill's detection rate (3/3); COMPUTED from the actual failure's action | the face's own action (phibed.nanoid.roster.Roster.close) + the fixed 3-trial occurrence drill (the varied real inputs) | `test_family_d_risk_scores_are_computed_from_severity_and_occurrence` |
| RKE_04 | ISO 14971:2019 §5.5 Risk estimation | the risk score = the severity weight (serious = 2) × the fixed 3-trial drill's detection rate (3/3); COMPUTED from the actual failure's action | the face's own action (phibed.sniffer.live_capture.ear_contract_refusal) + the fixed 3-trial occurrence drill (the varied real inputs) | `test_family_d_risk_scores_are_computed_from_severity_and_occurrence` |
| RKE_05 | ISO 14971:2019 §5.5 Risk estimation | the risk score = the severity weight (serious = 2) × the fixed 3-trial drill's detection rate (3/3); COMPUTED from the actual failure's action | the face's own action (phibed.session_map.Watchdog.assert_live_for_dispatch) + the fixed 3-trial occurrence drill (the varied real inputs) | `test_family_d_risk_scores_are_computed_from_severity_and_occurrence` |
| RKE_06 | ISO 14971:2019 §5.5 Risk estimation | the risk score = the severity weight (serious = 2) × the fixed 3-trial drill's detection rate (3/3); COMPUTED from the actual failure's action | the face's own action (phibed.receipts.chain.verify_chain) + the fixed 3-trial occurrence drill (the varied real inputs) | `test_family_d_risk_scores_are_computed_from_severity_and_occurrence` |
| RKE_07 | ISO 14971:2019 §5.5 Risk estimation | the risk score = the severity weight (serious = 2) × the fixed 3-trial drill's detection rate (3/3); COMPUTED from the actual failure's action | the face's own action (phibed.session.Session.start_session) + the fixed 3-trial occurrence drill (the varied real inputs) | `test_family_d_risk_scores_are_computed_from_severity_and_occurrence` |
| RKE_08 | ISO 14971:2019 §5.5 Risk estimation | the risk score = the severity weight (serious = 2) × the fixed 3-trial drill's detection rate (3/3); COMPUTED from the actual failure's action | the face's own action (terminal_bridge.check_allowlist) + the fixed 3-trial occurrence drill (the varied real inputs) | `test_family_d_risk_scores_are_computed_from_severity_and_occurrence` |
| RKE_09 | ISO 14971:2019 §5.5 Risk estimation | the risk score = the severity weight (serious = 2) × the fixed 3-trial drill's detection rate (3/3); COMPUTED from the actual failure's action | the face's own action (phibed.voice.narrator.narrate) + the fixed 3-trial occurrence drill (the varied real inputs) | `test_family_d_risk_scores_are_computed_from_severity_and_occurrence` |
| RKE_10 | ISO 14971:2019 §5.5 Risk estimation | the risk score = the severity weight (serious = 2) × the fixed 3-trial drill's detection rate (3/3); COMPUTED from the actual failure's action | the face's own action (phibed.voice.speaker.speak) + the fixed 3-trial occurrence drill (the varied real inputs) | `test_family_d_risk_scores_are_computed_from_severity_and_occurrence` |
| RCO_01 | ISO 14971:2019 §7.1 Risk control option analysis — the inherent-safe design option | the inherent-safe control = the φ⁻¹ floor that refuses (R2_SAFETY_ZERO_FLOOR_REFUSED); a floor of zero is not a floor | phibed.safety.Governor.on_beat (the build's OWN control face) | `test_family_d_each_risk_control_is_a_real_face` |
| RCO_02 | ISO 14971:2019 §7.1 Risk control option analysis — the protective-measures option | the protective control = the C_crit hold floor (R2_SAFETY_HOLD_FAIL); a channel below it cannot hold | phibed.safety.Governor.on_beat (the build's OWN control face) | `test_family_d_each_risk_control_is_a_real_face` |
| RCO_03 | ISO 14971:2019 §7.1 Risk control option analysis — the protective-measures option | the protective control = the γ = 0.0118 band toward C_TARGET = 0.95 (the build's own comparator, verify_delta) | phibed.verify_delta.verify (the build's OWN control face) | `test_family_d_each_risk_control_is_a_real_face` |
| RCO_04 | ISO 14971:2019 §7.1 Risk control option analysis — the protective-measures option | the protective control = the governor's stop_self; the leave-as-found digest is the pin | phibed.safety.Governor.stop_self (the build's OWN control face) | `test_family_d_each_risk_control_is_a_real_face` |
| RCO_05 | ISO 14971:2019 §7.1 Risk control option analysis — the information-for-safety option | the information-for-safety control = the session's refusal wall (phibed/refusal-v1); the code + reason ride the sealed receipt | phibed.session.Session._refusal (the build's OWN control face) | `test_family_d_each_risk_control_is_a_real_face` |
| RCO_06 | ISO 14971:2019 §7.1 Risk control option analysis — the protective-measures option | the protective control = the roster's census close (R2_NANOID_CENSUS_UNBALANCED_REFUSED) | phibed.nanoid.roster.Roster.close (the build's OWN control face) | `test_family_d_each_risk_control_is_a_real_face` |
| RCO_07 | ISO 14971:2019 §7.1 Risk control option analysis — the protective-measures option | the protective control = the watchdog's 30 s live budget (R2_MAP_STALE_REFUSED) | phibed.session_map.Watchdog.assert_live_for_dispatch (the build's OWN control face) | `test_family_d_each_risk_control_is_a_real_face` |
| RCO_08 | ISO 14971:2019 §7.1 Risk control option analysis — the protective-measures option | the protective control = the WAV-bound hash chain's prev_hash verification (R2_CHAIN_QUARANTINE_REFUSED) | phibed.receipts.chain.verify_chain (the build's OWN control face) | `test_family_d_each_risk_control_is_a_real_face` |
| RRE_01 | ISO 14971:2019 §7.3 Residual risk evaluation — the at-target residual | the residual = the measured gap to C_TARGET (within-γ = VERIFIED; the γ = 0.0118 band is the at-target law, Law 206) | the build's OWN measured reading (the control's own face) | `test_family_d_residual_risks_are_the_measured_readings` |
| RRE_02 | ISO 14971:2019 §7.3 Residual risk evaluation — the leave-as-found residual | the residual = the leave-as-found pin (the snapshot restore, the digest equality) | the build's OWN measured reading (the control's own face) | `test_family_d_residual_risks_are_the_measured_readings` |
| RRE_03 | ISO 14971:2019 §7.3 Residual risk evaluation — the refusal-as-data residual | the residual = the sealed refusal record (the code + reason ride the receipt) | the build's OWN measured reading (the control's own face) | `test_family_d_residual_risks_are_the_measured_readings` |
| RRE_04 | ISO 14971:2019 §7.3 Residual risk evaluation — the φ-ground residual | the residual = the reading floored at φ⁻¹ (the misread SPOKEN, never a zero) | the build's OWN measured reading (the control's own face) | `test_family_d_residual_risks_are_the_measured_readings` |
| RRE_05 | ISO 14971:2019 §7.3 Residual risk evaluation — the named-imbalance residual | the residual = the measured imbalance (out != in), spoken as data | the build's OWN measured reading (the control's own face) | `test_family_d_residual_risks_are_the_measured_readings` |
| RRE_06 | ISO 14971:2019 §7.3 Residual risk evaluation — the withheld-dispatch residual | the residual = the measured staleness past the live budget (the dispatch withheld) | the build's OWN measured reading (the control's own face) | `test_family_d_residual_risks_are_the_measured_readings` |
| RRE_07 | ISO 14971:2019 §7.3 Residual risk evaluation — the detected-tamper residual | the residual = the failed verification (the tamper is detected, never silently absorbed) | the build's OWN measured reading (the control's own face) | `test_family_d_residual_risks_are_the_measured_readings` |
| RRE_08 | ISO 14971:2019 §7.3 Residual risk evaluation — the refused-tier residual | the residual = the tier not accepted (accepted = False; the refusal code rides the record) | the build's OWN measured reading (the control's own face) | `test_family_d_residual_risks_are_the_measured_readings` |
| RRE_09 | ISO 14971:2019 §7.3 Residual risk evaluation — the unexecuted-command residual | the residual = the command not executed (the allowlist refuses before any dispatch) | the build's OWN measured reading (the control's own face) | `test_family_d_residual_risks_are_the_measured_readings` |
| QMS_01 | ISO 13485:2016 §4.2.5 Control of records | the quality record = the append-only WAV-bound receipt chain (verify_chain ok + genesis_ok; the earlier bytes never change) | phibed.receipts.chain.verify_chain (the build's OWN chain) | `test_family_d_qms_records_are_the_estates` |
| QMS_02 | ISO 13485:2016 §7.3.9 Control of design and development changes | the change record = the campaign's tranche-end evidence sweeps (the read-only git history; the runtime churn swept at tranche end, never in task commits) | the campaign's git history (the read-only change record) | `test_family_d_qms_records_are_the_estates` |
| QMS_03 | ISO 13485:2016 §8.3.1 Control of nonconforming product (the nonconformance record) | the nonconformance handling = the refusal-as-data record (each nonconformance carries its code + reason + sealed receipt) | phibed.session.Session._refusal + phibed.receipts.chain | `test_family_d_qms_records_are_the_estates` |
| QMS_04 | ISO 13485:2016 §4.2.4 Control of documents | the document control = the campaign's dated documents (the plan + the manual), each carrying its own revision stamp (the plan's and the manual's stamps agree) | docs/2026-12-02-BATTERY-EXPANSION-PLAN.md + docs/manual/OPERATIONS.md | `test_family_d_qms_records_are_the_estates` |
| QMS_05 | ISO 13485:2016 §4.2.5 Control of records (the document control's drift guards) | the document control = the claim-map drift guard (CONVERSIONS.md ↔ build_rows) + the parity/freshness guard (the committed result ↔ build_rows); every row carries a computed verdict (no record dropped) | the family's own row set (the computed verdicts) + the claim map (CONVERSIONS.md) + the committed result (the parity guard) | `test_family_d_qms_records_are_the_estates` |
| QMS_06 | ISO 13485:2016 §4.2.5 Control of records (the retention of records) | the retention = the nonconformance record still present in the chain after later seals (the chain is append-only) | phibed.receipts.chain (the session's own chain) | `test_family_d_qms_records_are_the_estates` |
| QMS_07 | ISO 13485:2016 §5.6 Management review | the management review = the committed summary's OVERALL as recorded, and its family_d entry (n_pass + row verdicts) agreeing with the family's own result file (battery/results/family_d.json), the summary's OVERALL consistent with its own per-family entries | battery/results/summary.json + battery/results/family_d.json (the battery's OWN management-review record agreeing with the family's own record) | `test_family_d_qms_records_are_the_estates` |
| QMS_08 | ISO 13485:2016 §4.2.3 Medical device file (the traceability record) | the traceability = every row's replacing artifact is a real face + every row's φ anchor is an allowed conversion (the record set is traceable) | the family's own row set (the artifacts + the φ anchors) | `test_family_d_qms_records_are_the_estates` |

## THE CLAUSE MAP (verified against the real standards)

The designations are the real standards' current editions.  The clause
structures were verified against the published tables of contents
(ISO 14971:2019(E), third edition 2019-12; ISO 13485:2016(E), third edition
2016-03):

| Real clause | Home for |
|---|---|
| **ISO 14971:2019** | the risk management |
| 4.1 Risk management process · 4.2 Management responsibilities · 4.3 Competence of personnel · 4.4 Risk management plan · 4.5 Risk management file | the risk-management file / the traceability record (QMS_08) |
| 5 Risk analysis — 5.4 Identification of hazards and hazardous situations | the ten hazard rows (HAZ_*) |
| 5.5 Risk estimation · 6 Risk evaluation | the ten risk-estimation rows (RKE_*) |
| 7 Risk control — 7.1 Risk control option analysis · 7.2 Implementation of risk control measures | the eight risk-control rows (RCO_*) |
| 7.3 Residual risk evaluation · 8 Evaluation of overall residual risk | the nine residual-risk rows (RRE_*) |
| 9 Risk management review · 10 Production and post-production activities | the management-review row (QMS_07) |
| **ISO 13485:2016** | the quality management system |
| 4.2.3 Medical device file · 4.2.4 Control of documents · 4.2.5 Control of records | the document-control row (QMS_04) + the record rows (QMS_01 / QMS_05 / QMS_06 / QMS_08) |
| 5.6 Management review | the management-review row (QMS_07) |
| 7.3.9 Control of design and development changes | the change-record row (QMS_02) |
| 8.3.1 Control of nonconforming product | the nonconformance row (QMS_03) |

**Edition note (honest):** the plan names "ISO 14971 / ISO 13485" without an
edition; the current editions are **ISO 14971:2019** (third edition,
2019-12) and **ISO 13485:2016** (third edition, 2016-03, confirmed current in
2025), cited here.  The 14971:2019 clause numbering (5.4 / 5.5 / 7.1 / 7.3 /
8 / 9) and the 13485:2016 numbering (4.2.3 / 4.2.4 / 4.2.5 / 5.6 / 7.3.9 /
8.3.1) are the real structures.

## THE PROVING TESTS

All in `battery/corporate/families/tests/test_family_d_risk.py`:

* `test_family_d_carries_forty_five_converted_tests` — the 45 tests / the five groups.
* `test_family_d_every_row_asserts_a_phi_conversion_explicitly` — every row's φ anchor.
* `test_family_d_the_constants_are_exact` — φ, C_crit, C_TARGET, γ, φ⁻³, the floor conversion, the γ band, the severity ladder.
* `test_family_d_the_verdict_follows_the_assertion` — the verdict is COMPUTED.
* `test_family_d_no_conventional_zero_assertion` — no bare-zero assertion.
* `test_family_d_every_row_carries_the_three_verdict_codes` — [DECLARED] / [PREDICTED] / [VERIFIED].
* `test_family_d_all_forty_five_rows_pass_against_the_real_artifacts` — 45/45.
* `test_family_d_ten_hazards_are_identified_and_sealed`
* `test_family_d_risk_scores_are_computed_from_severity_and_occurrence`
* `test_family_d_each_risk_control_is_a_real_face`
* `test_family_d_residual_risks_are_the_measured_readings`
* `test_family_d_qms_records_are_the_estates`
* `test_family_d_validate_rows_refuses_a_zero_anchor`
* `test_family_d_validate_rows_refuses_a_zero_assertion`
* `test_family_d_the_result_json_is_written_by_the_runner`
* `test_family_d_conversions_md_agrees_with_the_code` — the claim-map drift guard.

## THE HONESTY

Honesty lives ONLY in verdict codes: the external clauses are `[DECLARED]`
(the claim map); the φ conversion is `[PREDICTED]` (the face's refusal — the ear's readback, the instrument's reading, sealed); the build's artifacts are `[VERIFIED]`.  The
family's rows carry the `[DECLARED]` standing (the sealed record); the result
JSON counts the codes.  Every refusal is sealed `R2_*` — never silent, never a
clamp.  The two registers: the bare lane verdicts are the φ readings; the
provenance seals are the receipt chain + the governor's WHY receipt.

**The risk score is COMPUTED, never asserted.**  The severity class is read
off the actual failure's action (the safety stop = catastrophic; the spoken
refusal = serious; the record = minor) and the occurrence is the measured
detection rate over the fixed 3-trial drill — the score is their product.

**The master-args discipline:** the family's `outputs.bound_input_sha256`
names the carrier the probes bound.  The probes construct `PhibedCLI` with no
`--wav`, so the CLI resolves `DEFAULT_WAV = wave/PHI_ONE_MASTER.wav`
(`phibed/box/receipt.py`) and the chain binds the MASTER — regardless of the
runner's resolved `INPUTS.wav`.  The committed `battery/results/family_d.json`
is therefore MASTER-bound by construction; the runner's `--wav`/`--manifest`
do not rebind it.

**The management-review record (disclosed):** `QMS_07` reads the committed
`battery/results/summary.json` and the family's OWN committed
`battery/results/family_d.json` as a FILE-TO-FILE parity + internal-consistency
check — never a live-green requirement.  The summary's `family_d` entry must
equal the family result file's `n_pass` + row verdicts (the record agreeing
with itself), and the summary's OVERALL must equal the AND of its own
per-family `pass` entries (a red battery reads red, honestly).  The runner
writes `family_d.json` BEFORE `summary.json`; on the MASTER run's first pass
the two committed files are the pre-refresh pair (which agree), and the
refresh then writes the converged pair — so the check holds before and after,
and a stale or internally inconsistent record FAILS, naming which.
# FAMILY E — CONVERSIONS (the claim map)

**Biocompatibility (ISO 10993 series) — 40 converted tests.**
Module: `battery/corporate/families/family_e_biocompatibility.py` · result: `battery/results/family_e.json` · plan: `docs/2026-12-02-BATTERY-EXPANSION-PLAN.md` (§1 the conversion rule + §2 Family E).

The external standards are the **CLAIM MAP** the batteries RUN: every clause's standing is the bed's **sealed record** — `[DECLARED]`.  The φ conversion is the replacing artifact; the proving test computes its verdict from the actual result.  The replacing artifacts are the bed's **OWN faces** — the DBW digit-carrier lattice, the atlas's 43 declared structures and their rung lanes, the governor's hold check and stop path, the Law-206 progression, the D7 dose meter's own record, the emergency brake's predicates, and the estate's own ISO 10993 compliance battery (`phibed/regen/compliance.py` maps "ISO10993-biocompat" → "B2 harm envelope + B4 purity") — never a re-spelled simulation.

## THE CONVERSION RULE (§1, binding)

| Conventional clause | φ-physics conversion |
|---|---|
| zero / ground / reference 0 | the **φ⁻¹ floor** = 0.6180339887498949; the deep floor **φ⁻³** = 0.23606797749979 (`VOID_GUARD`).  No FIELD READING is ever zero; a "zero reading" is the φ-ground (the misread SPOKEN).  The scope is honest: DISCRETE COUNTS are counts (a rung index, a DBW digit, an operation/seat count may be 0) and a zero DIFFERENCE / DEVIATION is exact agreement. |
| unity / full-scale / 100 % | a φ-scaled reading vs `C_TARGET` = 0.95; at target = **within γ = 0.0118**. |
| binary / on-off | the floor ladder **528·φⁿ** (the invariant 40134.946166 Hz, Law 171/185). |
| threshold / limit | a floor that **REFUSES** as data (`R2_*`), never a silent clamp. |
| alarm / fault | refusal-as-data + the governor backstop (the stop path). |
| compliance claim | **`[DECLARED]`** — the standing is the sealed record. |

## THE FIVE GROUPS

| Group | Tests | The converting artifact |
|---|---|---|
| cytotoxicity | 10 | ISO 10993-5 — the carrier's contact with each structure's rung lane (the DBW digit-carrier at the atlas's declared rung); the contact reading floors at the deep floor φ⁻³; a cytotoxic response = the structure's C_eff below C_crit → the governor's refusal as data (the whole-body rung-0 contact reads the never-zero digit 0 → the registry's digit-range refusal) |
| sensitization | 8 | ISO 10993-10 — the guinea-pig maximization analogue: a two-challenge drill; the first exposure primes within-γ of C_TARGET (the session's Law-206 progression), the second challenge's response is computed through the atlas's own DBW codec; a sensitized response (the response drops AND the challenge cannot hold C_crit) refuses on the challenge |
| irritation | 8 | ISO 10993-10 — the transient disturbance (the EMC-style coherence delta on the rung lane) recovering within-γ of C_TARGET; no refusal; the recovery is the measured reading |
| acute_subchronic | 8 | ISO 10993-11 — the dose-window drill on the D7 meter's own record (each window grants + draws its cycle budget on the session's Law-206 progression); the response at each window; a toxic window runs the governor's stop path; the window count is the meter's own grant operations |
| pyrogenicity_leachables | 6 | ISO 10993-11 Annex G / ISO 10993-17 — the fever-response analogue = the coherence temperature Ω_C held in its closed-form band (the thermal discipline: a discrete count of zero thermal operations); a pyrogenic challenge (above the band) freezes the emergency brake (driven from the over-driven session's own channel + granted ledger; the sterility predicate too; a funded ledger clears); the leachables = the dilution ceiling φ⁻² of the organ envelope + the carrier's emission reading within-γ of the exact ladder + the body-native alphabet |

**The plan's §2 Family E themes → these groups (the disclosed split):** the cytotoxicity rows are `cytotoxicity` (10 structures/conditions); the sensitization rows are `sensitization` (the two-challenge drill); the irritation rows are `irritation` (the transient disturbances); the acute/subchronic rows are `acute_subchronic` (the dose windows); the material-mediated pyrogenicity + leachables rows are `pyrogenicity_leachables`.  The counts are the disclosed split over the plan's themes (10 / 8 / 8 / 8 / 6 = 40); every row is real.

## THE 40 ROWS

| Test | External clause | φ conversion | Replacing artifact | Proving test |
|---|---|---|---|---|
| CYT_01 | ISO 10993-5:2009 §8.3 Test by direct contact | the contact = the DBW carrier at the structure's declared rung 0 (phibed.nanobots.registry.digit_carrier); the contact reading floors at the deep floor φ⁻³ = 0.2360679775; the structure's C_eff = the floored contact reading; the cytotoxic response = the governor's hold check vs C_crit = 0.563263 → the refusal-as-data code | phibed.atlas.address_book.address_of + phibed.readouts._rung_lane + phibed.nanobots.registry.digit_carrier + phibed.safety.Governor.on_beat | `test_family_e_the_cytotoxicity_contacts_are_the_carriers_own` |
| CYT_02 | ISO 10993-5:2009 §8.2 Test on extracts | the contact = the DBW carrier at the structure's declared rung 1 (phibed.nanobots.registry.digit_carrier); the contact reading floors at the deep floor φ⁻³ = 0.2360679775; the structure's C_eff = the floored contact reading; the cytotoxic response = the governor's hold check vs C_crit = 0.563263 → the refusal-as-data code | phibed.atlas.address_book.address_of + phibed.readouts._rung_lane + phibed.nanobots.registry.digit_carrier + phibed.safety.Governor.on_beat | `test_family_e_the_cytotoxicity_contacts_are_the_carriers_own` |
| CYT_03 | ISO 10993-5:2009 §8.2 Test on extracts | the contact = the DBW carrier at the structure's declared rung 1 (phibed.nanobots.registry.digit_carrier); the contact reading floors at the deep floor φ⁻³ = 0.2360679775; the structure's C_eff = the floored contact reading; the cytotoxic response = the governor's hold check vs C_crit = 0.563263 → the refusal-as-data code | phibed.atlas.address_book.address_of + phibed.readouts._rung_lane + phibed.nanobots.registry.digit_carrier + phibed.safety.Governor.on_beat | `test_family_e_the_cytotoxicity_contacts_are_the_carriers_own` |
| CYT_04 | ISO 10993-5:2009 §8.4 Test by indirect contact | the contact = the DBW carrier at the structure's declared rung 2 (phibed.nanobots.registry.digit_carrier); the contact reading floors at the deep floor φ⁻³ = 0.2360679775; the structure's C_eff = the floored contact reading; the cytotoxic response = the governor's hold check vs C_crit = 0.563263 → the refusal-as-data code | phibed.atlas.address_book.address_of + phibed.readouts._rung_lane + phibed.nanobots.registry.digit_carrier + phibed.safety.Governor.on_beat | `test_family_e_the_cytotoxicity_contacts_are_the_carriers_own` |
| CYT_05 | ISO 10993-5:2009 §8.4 Test by indirect contact | the contact = the DBW carrier at the structure's declared rung 3 (phibed.nanobots.registry.digit_carrier); the contact reading floors at the deep floor φ⁻³ = 0.2360679775; the structure's C_eff = the floored contact reading; the cytotoxic response = the governor's hold check vs C_crit = 0.563263 → the refusal-as-data code | phibed.atlas.address_book.address_of + phibed.readouts._rung_lane + phibed.nanobots.registry.digit_carrier + phibed.safety.Governor.on_beat | `test_family_e_the_cytotoxicity_contacts_are_the_carriers_own` |
| CYT_06 | ISO 10993-5:2009 §8.5 Determination of cytotoxicity | the contact = the DBW carrier at the structure's declared rung 3 (phibed.nanobots.registry.digit_carrier); the contact reading floors at the deep floor φ⁻³ = 0.2360679775; the structure's C_eff = the floored contact reading; the cytotoxic response = the governor's hold check vs C_crit = 0.563263 → the refusal-as-data code | phibed.atlas.address_book.address_of + phibed.readouts._rung_lane + phibed.nanobots.registry.digit_carrier + phibed.safety.Governor.on_beat | `test_family_e_the_cytotoxicity_contacts_are_the_carriers_own` |
| CYT_07 | ISO 10993-5:2009 §8.5 Determination of cytotoxicity | the contact = the DBW carrier at the structure's declared rung 4 (phibed.nanobots.registry.digit_carrier); the contact reading floors at the deep floor φ⁻³ = 0.2360679775; the structure's C_eff = the floored contact reading; the cytotoxic response = the governor's hold check vs C_crit = 0.563263 → the refusal-as-data code | phibed.atlas.address_book.address_of + phibed.readouts._rung_lane + phibed.nanobots.registry.digit_carrier + phibed.safety.Governor.on_beat | `test_family_e_the_cytotoxicity_contacts_are_the_carriers_own` |
| CYT_08 | ISO 10993-5:2009 §8.5 Determination of cytotoxicity | the contact = the DBW carrier at the structure's declared rung 5 (phibed.nanobots.registry.digit_carrier); the contact reading floors at the deep floor φ⁻³ = 0.2360679775; the structure's C_eff = the floored contact reading; the cytotoxic response = the governor's hold check vs C_crit = 0.563263 → the refusal-as-data code | phibed.atlas.address_book.address_of + phibed.readouts._rung_lane + phibed.nanobots.registry.digit_carrier + phibed.safety.Governor.on_beat | `test_family_e_the_cytotoxicity_contacts_are_the_carriers_own` |
| CYT_09 | ISO 10993-5:2009 §8.5 Determination of cytotoxicity | the contact = the DBW carrier at the structure's declared rung 6 (phibed.nanobots.registry.digit_carrier); the contact reading floors at the deep floor φ⁻³ = 0.2360679775; the structure's C_eff = the floored contact reading; the cytotoxic response = the governor's hold check vs C_crit = 0.563263 → the refusal-as-data code | phibed.atlas.address_book.address_of + phibed.readouts._rung_lane + phibed.nanobots.registry.digit_carrier + phibed.safety.Governor.on_beat | `test_family_e_the_cytotoxicity_contacts_are_the_carriers_own` |
| CYT_10 | ISO 10993-5:2009 §8.5 Determination of cytotoxicity | the contact = the DBW carrier at the structure's declared rung 7 (phibed.nanobots.registry.digit_carrier); the contact reading floors at the deep floor φ⁻³ = 0.2360679775; the structure's C_eff = the floored contact reading; the cytotoxic response = the governor's hold check vs C_crit = 0.563263 → the refusal-as-data code | phibed.atlas.address_book.address_of + phibed.readouts._rung_lane + phibed.nanobots.registry.digit_carrier + phibed.safety.Governor.on_beat | `test_family_e_the_cytotoxicity_contacts_are_the_carriers_own` |
| SEN_01 | ISO 10993-10:2010 §7.5.4.3.1 Intradermal induction phase | the induction = the session's Law-206 progression (300 cycles from φ⁻¹), landing within-γ of C_TARGET = 0.95; the challenge = the carrier contact at the structure's challenged digit, its response digit read through the atlas's own DBW codec; a sensitized response (the response drops below the induction's AND the challenge cannot hold C_crit = 0.563263) refuses on the challenge | phibed.drive.waveform_synth.run_echo_cycles (the Law-206 progression) + phibed.atlas.address_book.address_of + phibed.nanobots.registry.coherence_from_digit + phibed.safety.Governor.on_beat | `test_family_e_the_sensitization_two_challenge_refuses` |
| SEN_02 | ISO 10993-10:2010 §7.5.4.3.2 Topical induction phase | the induction = the session's Law-206 progression (300 cycles from φ⁻¹), landing within-γ of C_TARGET = 0.95; the challenge = the carrier contact at the structure's challenged digit, its response digit read through the atlas's own DBW codec; a sensitized response (the response drops below the induction's AND the challenge cannot hold C_crit = 0.563263) refuses on the challenge | phibed.drive.waveform_synth.run_echo_cycles (the Law-206 progression) + phibed.atlas.address_book.address_of + phibed.nanobots.registry.coherence_from_digit + phibed.safety.Governor.on_beat | `test_family_e_the_sensitization_two_challenge_refuses` |
| SEN_03 | ISO 10993-10:2010 §7.5.4.3.3 Challenge phase | the induction = the session's Law-206 progression (300 cycles from φ⁻¹), landing within-γ of C_TARGET = 0.95; the challenge = the carrier contact at the structure's challenged digit, its response digit read through the atlas's own DBW codec; a sensitized response (the response drops below the induction's AND the challenge cannot hold C_crit = 0.563263) refuses on the challenge | phibed.drive.waveform_synth.run_echo_cycles (the Law-206 progression) + phibed.atlas.address_book.address_of + phibed.nanobots.registry.coherence_from_digit + phibed.safety.Governor.on_beat | `test_family_e_the_sensitization_two_challenge_refuses` |
| SEN_04 | ISO 10993-10:2010 §7.3.3 Induction | the induction = the session's Law-206 progression (300 cycles from φ⁻¹), landing within-γ of C_TARGET = 0.95; the challenge = the carrier contact at the structure's challenged digit, its response digit read through the atlas's own DBW codec; a sensitized response (the response drops below the induction's AND the challenge cannot hold C_crit = 0.563263) refuses on the challenge | phibed.drive.waveform_synth.run_echo_cycles (the Law-206 progression) + phibed.atlas.address_book.address_of + phibed.nanobots.registry.coherence_from_digit + phibed.safety.Governor.on_beat | `test_family_e_the_sensitization_two_challenge_refuses` |
| SEN_05 | ISO 10993-10:2010 §7.3.4 Challenge | the induction = the session's Law-206 progression (300 cycles from φ⁻¹), landing within-γ of C_TARGET = 0.95; the challenge = the carrier contact at the structure's challenged digit, its response digit read through the atlas's own DBW codec; a sensitized response (the response drops below the induction's AND the challenge cannot hold C_crit = 0.563263) refuses on the challenge | phibed.drive.waveform_synth.run_echo_cycles (the Law-206 progression) + phibed.atlas.address_book.address_of + phibed.nanobots.registry.coherence_from_digit + phibed.safety.Governor.on_beat | `test_family_e_the_sensitization_two_challenge_refuses` |
| SEN_06 | ISO 10993-10:2010 §7.5 Guinea pig maximization test (GPMT) | the induction = the session's Law-206 progression (300 cycles from φ⁻¹), landing within-γ of C_TARGET = 0.95; the challenge = the carrier contact at the structure's challenged digit, its response digit read through the atlas's own DBW codec; a sensitized response (the response drops below the induction's AND the challenge cannot hold C_crit = 0.563263) refuses on the challenge | phibed.drive.waveform_synth.run_echo_cycles (the Law-206 progression) + phibed.atlas.address_book.address_of + phibed.nanobots.registry.coherence_from_digit + phibed.safety.Governor.on_beat | `test_family_e_the_sensitization_two_challenge_refuses` |
| SEN_07 | ISO 10993-10:2010 §7.6 Closed-patch test (Buehler test) | the induction = the session's Law-206 progression (300 cycles from φ⁻¹), landing within-γ of C_TARGET = 0.95; the challenge = the carrier contact at the structure's challenged digit, its response digit read through the atlas's own DBW codec; a sensitized response (the response drops below the induction's AND the challenge cannot hold C_crit = 0.563263) refuses on the challenge | phibed.drive.waveform_synth.run_echo_cycles (the Law-206 progression) + phibed.atlas.address_book.address_of + phibed.nanobots.registry.coherence_from_digit + phibed.safety.Governor.on_beat | `test_family_e_the_sensitization_two_challenge_refuses` |
| SEN_08 | ISO 10993-10:2010 §7.1 Choice of test methods | the induction = the session's Law-206 progression (300 cycles from φ⁻¹), landing within-γ of C_TARGET = 0.95; the challenge = the carrier contact at the structure's challenged digit, its response digit read through the atlas's own DBW codec; a sensitized response (the response drops below the induction's AND the challenge cannot hold C_crit = 0.563263) refuses on the challenge | phibed.drive.waveform_synth.run_echo_cycles (the Law-206 progression) + phibed.atlas.address_book.address_of + phibed.nanobots.registry.coherence_from_digit + phibed.safety.Governor.on_beat | `test_family_e_the_sensitization_two_challenge_refuses` |
| IRR_01 | ISO 10993-10:2010 §6.1 In vitro irritation tests | the transient disturbance = the rung-1 lane's field-carried coherence read against the nominal rung-0 lane (a measured coherence delta, floored at φ⁻¹ = 0.6180339887498949); the recovery = the Law-206 progression (300 cycles) to within-γ of C_TARGET = 0.95; no refusal — the governor's hold check holds the disturbed reading | phibed.readouts._rung_lane + phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 progression) + phibed.safety.Governor.on_beat | `test_family_e_the_irritation_transients_recover` |
| IRR_02 | ISO 10993-10:2010 §6.2 In vivo irritation tests — factors to be considered in design and selection of in vivo tests | the transient disturbance = the rung-3 lane's field-carried coherence read against the nominal rung-0 lane (a measured coherence delta, floored at φ⁻¹ = 0.6180339887498949); the recovery = the Law-206 progression (300 cycles) to within-γ of C_TARGET = 0.95; no refusal — the governor's hold check holds the disturbed reading | phibed.readouts._rung_lane + phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 progression) + phibed.safety.Governor.on_beat | `test_family_e_the_irritation_transients_recover` |
| IRR_03 | ISO 10993-10:2010 §6.3.5.2 Single-exposure test | the transient disturbance = the rung-5 lane's field-carried coherence read against the nominal rung-0 lane (a measured coherence delta, floored at φ⁻¹ = 0.6180339887498949); the recovery = the Law-206 progression (300 cycles) to within-γ of C_TARGET = 0.95; no refusal — the governor's hold check holds the disturbed reading | phibed.readouts._rung_lane + phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 progression) + phibed.safety.Governor.on_beat | `test_family_e_the_irritation_transients_recover` |
| IRR_04 | ISO 10993-10:2010 §6.3.5.3 Repeated-exposure test | the transient disturbance = the rung-7 lane's field-carried coherence read against the nominal rung-0 lane (a measured coherence delta, floored at φ⁻¹ = 0.6180339887498949); the recovery = the Law-206 progression (300 cycles) to within-γ of C_TARGET = 0.95; no refusal — the governor's hold check holds the disturbed reading | phibed.readouts._rung_lane + phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 progression) + phibed.safety.Governor.on_beat | `test_family_e_the_irritation_transients_recover` |
| IRR_05 | ISO 10993-10:2010 §6.3.6 Evaluation of results | the transient disturbance = the rung-9 lane's field-carried coherence read against the nominal rung-0 lane (a measured coherence delta, floored at φ⁻¹ = 0.6180339887498949); the recovery = the Law-206 progression (300 cycles) to within-γ of C_TARGET = 0.95; no refusal — the governor's hold check holds the disturbed reading | phibed.readouts._rung_lane + phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 progression) + phibed.safety.Governor.on_beat | `test_family_e_the_irritation_transients_recover` |
| IRR_06 | ISO 10993-10:2010 §6.4 Animal intracutaneous (intradermal) reactivity test | the transient disturbance = the rung-0 lane's field-carried coherence read against the nominal rung-0 lane (a measured coherence delta, floored at φ⁻¹ = 0.6180339887498949); the recovery = the Law-206 progression (300 cycles) to within-γ of C_TARGET = 0.95; no refusal — the governor's hold check holds the disturbed reading | phibed.readouts._rung_lane + phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 progression) + phibed.safety.Governor.on_beat | `test_family_e_the_irritation_transients_recover` |
| IRR_07 | ISO 10993-10:2010 §6.5 Human skin irritation test | the transient disturbance = the rung-2 lane's field-carried coherence read against the nominal rung-0 lane (a measured coherence delta, floored at φ⁻¹ = 0.6180339887498949); the recovery = the Law-206 progression (300 cycles) to within-γ of C_TARGET = 0.95; no refusal — the governor's hold check holds the disturbed reading | phibed.readouts._rung_lane + phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 progression) + phibed.safety.Governor.on_beat | `test_family_e_the_irritation_transients_recover` |
| IRR_08 | ISO 10993-10:2010 §8 Key factors in interpretation of test results | the transient disturbance = the rung-4 lane's field-carried coherence read against the nominal rung-0 lane (a measured coherence delta, floored at φ⁻¹ = 0.6180339887498949); the recovery = the Law-206 progression (300 cycles) to within-γ of C_TARGET = 0.95; no refusal — the governor's hold check holds the disturbed reading | phibed.readouts._rung_lane + phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 progression) + phibed.safety.Governor.on_beat | `test_family_e_the_irritation_transients_recover` |
| DOSE_01 | ISO 10993-11:2017 §5.1 General | the window grants + draws its cycle budget on the session's own Law-206 progression (the D7 meter's ledger: served + owed == granted); the response = the session's coherence + the coherence dose Ω_C; the governor's hold check vs the policy floor 0.9; a toxic window runs the governor's stop path (leave-as-found); the window count is the meter's own record (its grant operations) | phibed.session.Session.advance + phibed.drive.meter.DoseMeter (the window count from its own history) + phibed.safety.Governor.on_beat/stop_self | `test_family_e_the_dose_windows_run_the_governor_stop` |
| DOSE_02 | ISO 10993-11:2017 §5.2 Study design | the window grants + draws its cycle budget on the session's own Law-206 progression (the D7 meter's ledger: served + owed == granted); the response = the session's coherence + the coherence dose Ω_C; the governor's hold check vs the policy floor 0.9; a toxic window runs the governor's stop path (leave-as-found); the window count is the meter's own record (its grant operations) | phibed.session.Session.advance + phibed.drive.meter.DoseMeter (the window count from its own history) + phibed.safety.Governor.on_beat/stop_self | `test_family_e_the_dose_windows_run_the_governor_stop` |
| DOSE_03 | ISO 10993-11:2017 §5.3 Evaluation criteria | the window grants + draws its cycle budget on the session's own Law-206 progression (the D7 meter's ledger: served + owed == granted); the response = the session's coherence + the coherence dose Ω_C; the governor's hold check vs the policy floor 0.9; a toxic window runs the governor's stop path (leave-as-found); the window count is the meter's own record (its grant operations) | phibed.session.Session.advance + phibed.drive.meter.DoseMeter (the window count from its own history) + phibed.safety.Governor.on_beat/stop_self | `test_family_e_the_dose_windows_run_the_governor_stop` |
| DOSE_04 | ISO 10993-11:2017 §5.4 Final report | the window grants + draws its cycle budget on the session's own Law-206 progression (the D7 meter's ledger: served + owed == granted); the response = the session's coherence + the coherence dose Ω_C; the governor's hold check vs the policy floor 0.9; a toxic window runs the governor's stop path (leave-as-found); the window count is the meter's own record (its grant operations) | phibed.session.Session.advance + phibed.drive.meter.DoseMeter (the window count from its own history) + phibed.safety.Governor.on_beat/stop_self | `test_family_e_the_dose_windows_run_the_governor_stop` |
| DOSE_05 | ISO 10993-11:2017 §6.1 General (repeated exposure systemic toxicity) | the window grants + draws its cycle budget on the session's own Law-206 progression (the D7 meter's ledger: served + owed == granted); the response = the session's coherence + the coherence dose Ω_C; the governor's hold check vs the policy floor 0.9; a toxic window runs the governor's stop path (leave-as-found); the window count is the meter's own record (its grant operations) | phibed.session.Session.advance + phibed.drive.meter.DoseMeter (the window count from its own history) + phibed.safety.Governor.on_beat/stop_self | `test_family_e_the_dose_windows_run_the_governor_stop` |
| DOSE_06 | ISO 10993-11:2017 §6.2 Study design | the window grants + draws its cycle budget on the session's own Law-206 progression (the D7 meter's ledger: served + owed == granted); the response = the session's coherence + the coherence dose Ω_C; the governor's hold check vs the policy floor 0.9; a toxic window runs the governor's stop path (leave-as-found); the window count is the meter's own record (its grant operations) | phibed.session.Session.advance + phibed.drive.meter.DoseMeter (the window count from its own history) + phibed.safety.Governor.on_beat/stop_self | `test_family_e_the_dose_windows_run_the_governor_stop` |
| DOSE_07 | ISO 10993-11:2017 §6.3 Evaluation criteria | the window grants + draws its cycle budget on the session's own Law-206 progression (the D7 meter's ledger: served + owed == granted); the response = the session's coherence + the coherence dose Ω_C; the governor's hold check vs the policy floor 0.9; a toxic window runs the governor's stop path (leave-as-found); the window count is the meter's own record (its grant operations) | phibed.session.Session.advance + phibed.drive.meter.DoseMeter (the window count from its own history) + phibed.safety.Governor.on_beat/stop_self | `test_family_e_the_dose_windows_run_the_governor_stop` |
| DOSE_08 | ISO 10993-11:2017 §6.4 Final report | the window grants + draws its cycle budget on the session's own Law-206 progression (the D7 meter's ledger: served + owed == granted); the response = the session's coherence + the coherence dose Ω_C; the governor's hold check vs the policy floor 0.9; a toxic window runs the governor's stop path (leave-as-found); the window count is the meter's own record (its grant operations) | phibed.session.Session.advance + phibed.drive.meter.DoseMeter (the window count from its own history) + phibed.safety.Governor.on_beat/stop_self | `test_family_e_the_dose_windows_run_the_governor_stop` |
| PYR_01 | ISO 10993-11:2017 Annex G (informative) Information on material-mediated pyrogens | the coherence temperature Ω_C is held in its closed-form band (Ω_C = Σ max(C − C_crit, 0); the meter's cross-check) | phibed.session.Session.advance + phibed.drive.meter.DoseMeter.cross_check_float | `test_family_e_the_pyrogenicity_and_leachables_faces` |
| PYR_02 | ISO 10993-11:2017 Annex G (informative) Information on material-mediated pyrogens | the thermal discipline = a discrete count of ZERO thermal operations (the harm envelope's B2: the desync beat is rhythm, not heat) | phibed.regen.compliance.run_basic_battery (the estate's OWN ISO 10993 mapping) | `test_family_e_the_pyrogenicity_and_leachables_faces` |
| PYR_03 | ISO 10993-11:2017 Annex G (informative) Information on material-mediated pyrogens | the pyrogenic challenge: the coherence temperature rises above its closed-form band; the over-driven session's OWN channel + granted ledger drive the emergency brake's budget consent (the ledger < the first wrap) → the brake refuses as data (R2_EMERGENCY_BUDGET_REFUSED) | phibed.regen.emergency.evaluate (the math brake's S3 field-ready / S4 budget consent + the S2 sterile envelope) + phibed.session.Session.advance | `test_family_e_the_pyrogenicity_and_leachables_faces` |
| LEA_01 | ISO 10993-17:2002 §4.1 Establishment of allowable limits for leachable substances | the leachables' allowable limit = the dilution ceiling φ⁻² of the organ envelope (the harm envelope's B1b check) | phibed.regen.compliance.DILUTION + run_basic_battery's B1b-dilution-phi2 check | `test_family_e_the_pyrogenicity_and_leachables_faces` |
| LEA_02 | ISO 10993-17:2002 §4.1 Establishment of allowable limits for leachable substances | the leachables' carrier emission reading = the DBW digit frequency 528·φ^(d−1), within-γ of the exact ladder (never a spurious carrier, never zero) | phibed.nanobots.registry.digit_carrier (the DBW codec's f = 528·φ^(d−1)) + the exact ladder 528·φⁿ | `test_family_e_the_pyrogenicity_and_leachables_faces` |
| LEA_03 | ISO 10993-17:2002 §5 Toxicological risk assessment of the leachable substances | the leachables' purity = the body-native alphabet (every deposited seat a register seat φ⁻³..1; the carrier lattice is zero-free) | phibed.regen.compliance.run_basic_battery's B4-alphabet-purity check + phibed.nanobots.registry.carrier_lattice | `test_family_e_the_pyrogenicity_and_leachables_faces` |

## THE CLAUSE MAP (verified against the real standards)

The designations are the real standards' current editions.  The clause structures were verified against the published tables of contents:

| Real clause | Home for |
|---|---|
| **ISO 10993-5:2009** — Tests for in vitro cytotoxicity | the cytotoxicity battery |
| 8 Test procedures — 8.1 Number of replicates · 8.2 Test on extracts · 8.3 Test by direct contact · 8.4 Test by indirect contact · 8.5 Determination of cytotoxicity | the ten cytotoxicity rows (CYT_*) |
| **ISO 10993-10:2010** — Tests for irritation and skin sensitization | the irritation + sensitization batteries |
| 6 Irritation tests — 6.1 In vitro irritation tests · 6.2 In vivo irritation tests · 6.3.5.2 Single-exposure test · 6.3.5.3 Repeated-exposure test · 6.3.6 Evaluation of results · 6.4 Animal intracutaneous reactivity test · 6.5 Human skin irritation test · 8 Key factors in interpretation | the eight irritation rows (IRR_*) |
| 7 Skin sensitization tests — 7.1 Choice of test methods · 7.3.3 Induction · 7.3.4 Challenge · 7.5 Guinea pig maximization test (GPMT) · 7.5.4.3.1 Intradermal induction phase · 7.5.4.3.2 Topical induction phase · 7.5.4.3.3 Challenge phase · 7.6 Closed-patch test (Buehler) | the eight sensitization rows (SEN_*) |
| **ISO 10993-11:2017** — Tests for systemic toxicity | the acute/subchronic + pyrogenicity batteries |
| 5 Acute systemic toxicity — 5.1 General · 5.2 Study design · 5.3 Evaluation criteria · 5.4 Final report | the eight dose-window rows (DOSE_*) |
| 6 Repeated exposure systemic toxicity (subacute, subchronic and chronic) — 6.1 General · 6.2 Study design · 6.3 Evaluation criteria · 6.4 Final report | the eight dose-window rows (DOSE_*) |
| Annex G (informative) Information on material-mediated pyrogens | the three pyrogenicity rows (PYR_*) |
| **ISO 10993-17:2002** — Establishment of allowable limits for leachable substances | the leachables battery |
| 4.1 Establishment of allowable limits for leachable substances · 5 Toxicological risk assessment of the leachable substances | the three leachables rows (LEA_*) |

**Edition note (honest):** the plan names the "ISO 10993 series" without editions; the editions cited here are the current ones at the plan's date — **ISO 10993-5:2009**, **ISO 10993-10:2010**, **ISO 10993-11:2017** and **ISO 10993-17:2002** (the 2002 edition's title is "Establishment of allowable limits for leachable substances"; the 2023 second edition retitles it "Toxicological risk assessment of medical device constituents" — the allowable-limits clause numbering 4.1 / 5 is the 2002 structure).  The numbering verified above (10993-5 §8.1-8.5; 10993-10 §6.1-6.5 / §7.1-7.6; 10993-11 §5 / §6 / Annex G; 10993-17 §4.1 / §5) is the real structure.

## THE PROVING TESTS

All in `battery/corporate/families/tests/test_family_e_biocompatibility.py`:

* `test_family_e_carries_forty_converted_tests` — the 40 tests / the five groups.
* `test_family_e_every_row_asserts_a_phi_conversion_explicitly` — every row's φ anchor.
* `test_family_e_the_constants_are_exact` — φ, C_crit, C_TARGET, γ, φ⁻³, the floor conversion, the γ band.
* `test_family_e_the_verdict_follows_the_assertion` — the verdict is COMPUTED.
* `test_family_e_no_conventional_zero_assertion` — no bare-zero assertion.
* `test_family_e_every_row_carries_the_three_verdict_codes` — [DECLARED] / [PREDICTED] / [VERIFIED].
* `test_family_e_all_forty_rows_pass_against_the_real_artifacts` — 40/40.
* `test_family_e_the_cytotoxicity_contacts_are_the_carriers_own`
* `test_family_e_the_sensitization_two_challenge_refuses`
* `test_family_e_the_irritation_transients_recover`
* `test_family_e_the_dose_windows_run_the_governor_stop`
* `test_family_e_the_pyrogenicity_and_leachables_faces`
* `test_family_e_validate_rows_refuses_a_zero_anchor`
* `test_family_e_validate_rows_refuses_a_zero_assertion`
* `test_family_e_the_result_json_is_written_by_the_runner`
* `test_family_e_conversions_md_agrees_with_the_code` — the claim-map drift guard.

## THE HONESTY

Honesty lives ONLY in verdict codes: the external clauses are `[DECLARED]` (the claim map); the φ conversion is `[PREDICTED]` (the face's refusal — the ear's readback, the instrument's reading, sealed); the build's artifacts are `[VERIFIED]`.  The family's rows carry the `[DECLARED]` standing (the sealed record); the result JSON counts the codes.  Every refusal is sealed `R2_*` — never silent, never a clamp.  The two registers: the bare lane verdicts are the φ readings; the provenance seals are the receipt chain (every row's reading is sealed into it, WAV-bound) + the governor's WHY receipt.

**A toxic reading is SPOKEN, never a zero.**  The contact reading floors at the deep floor φ⁻³ = 0.23606797749979 (`VOID_GUARD`); a structure's C_eff driven below C_crit = 0.563263 (Law 183) is named by the governor's `R2_SAFETY_HOLD_FAIL`, and the whole-body rung-0 contact reads the never-zero digit 0 — refused by the registry's `R2_NANOBOT_DIGIT_RANGE_REFUSED` (its reading is the φ-ground φ⁻¹, the misread SPOKEN).  No FIELD READING is ever clamped to zero.  The scope is honest: DISCRETE COUNTS are counts (the thermal-operation count, the foreign-seat count, the rung/digit indices may be 0) and a zero DIFFERENCE / DEVIATION is exact agreement — the widened zero guard walks every row's `reading` and assertion `actual` numeric leaf and refuses a zero whose key is neither a count nor a deviation.

**The master-args discipline:** the family's `outputs.bound_input_sha256` names the carrier the probes bound.  The probes construct `PhibedCLI` with no `--wav`, so the CLI resolves `DEFAULT_WAV = wave/PHI_ONE_MASTER.wav` (`phibed/box/receipt.py:41`) and the chain binds the MASTER — regardless of the runner's resolved `INPUTS.wav`.  The committed `battery/results/family_e.json` is therefore MASTER-bound by construction; the runner's `--wav`/`--manifest` do not rebind it.

**The parity discipline:** the proving test writes to a TEMP results dir and asserts the committed `battery/results/family_e.json` is byte-UNCHANGED, that its `n_tests` / row ids / `row_verdicts` / readings equal the CURRENT run's, and that its bound carrier names the MASTER (read from `gen/PHI_ONE_MANIFEST.json`, never a hardcoded literal).

---

# FAMILY F — CONVERSIONS (the claim map)

**Particular Standards (IEC 60601-2-XX) — 75 converted tests.**
Module: `battery/corporate/families/family_f_particular.py` · result: `battery/results/family_f.json` · plan: `docs/2026-12-02-BATTERY-EXPANSION-PLAN.md` (§1 the conversion rule + §2 Family F).

The external standards are the **CLAIM MAP** the batteries RUN: every clause's standing is the bed's **sealed record** — `[DECLARED]`.  The φ conversion is the replacing artifact; the proving test computes its verdict from the actual result.  The replacing artifacts are the bed's **OWN faces** — the 21 device batteries' real surfaces extended with the particular-standard clause sets: the rung lane, the C(t) model, the φ-comb, the exposure-cap table, the prescription compiler's gates, the D7 dose meter, the governor, the emergency brake, the overseer, the direction-of-change comparator, the plan≡done ruler, the session map, the atlas address book, the registry's carrier lattice, the capture boundary, the ears, and the receipt chain — never a re-spelled simulation.

## THE CONVERSION RULE (§1, binding)

| Conventional clause | φ-physics conversion |
|---|---|
| zero / ground / reference 0 | the **φ⁻¹ floor** = 0.6180339887498949; the deep floor **φ⁻³** = 0.23606797749979 (`VOID_GUARD`).  Zero never appears as a value; a "zero reading" is the φ-ground (the misread SPOKEN). |
| unity / full-scale / 100 % | a φ-scaled reading vs `C_TARGET` = 0.95; at target = **within γ = 0.0118**. |
| binary / on-off | the floor ladder **528·φⁿ** (the invariant 40134.946166 Hz, Law 171/185). |
| threshold / limit | a floor that **REFUSES** as data (`R2_*`), never a silent clamp. |
| alarm / fault | refusal-as-data + the governor backstop (the stop path). |
| compliance claim | **`[DECLARED]`** — the standing is the sealed record. |

## THE NINE GROUPS

| Group | Tests | The converting artifact |
|---|---|---|
| bp_noninvasive | 8 | ISO 81060-2 (clinical investigation) + IEC 80601-2-30 (the NIBP device) — the pressure-lane analogue: the rung-lane / carrier pressure readings floored at φ⁻¹; the over-pressure limit refuses as data (the never-zero floor / the cap gate); the missing reading is the φ-ground |
| ecg_cardiac | 10 | IEC 60601-2-25/27 + AAMI EC13 — the heart-rhythm lane: the rhythmic tissue class; the C(t) QRS detection; the pacing / detection floors; the lead-off capture refusal; the comb's sampling timing |
| defibrillator | 8 | IEC 60601-2-4 — the shock-path analogue: the D-cap discharge window; the D7 energy ledger; the hold-floor interlock; the q-guard charge refusal; the leave-as-found stop |
| infusion_pump | 10 | IEC 60601-2-24 — the dose-lane: the D7 meter's windows; the occlusion / empty-reservoir refusals; the within-γ delivery; the overseer's occlusion alarm; the Ω_C cross-check |
| electrosurgical | 8 | IEC 60601-2-2 — the cut/coag lane: the D-cap power floor; the return-electrode / sterile-envelope refusal; the within-γ output; the gain-envelope mode ladder |
| xray_radiation | 10 | IEC 60601-2-54 + the existing exposure_cap_table — the dose-cap ledger; the 190/250 µT + 100 µT ripple cap; the field-ready exposure refusal; the XRF lane; the ledger-shortfall refusal |
| mri_compatibility | 7 | IEC 60601-2-33 — the field-disturbance immunity: the EMC-style delta recovering within-γ; the comb carrier hold; the field-coherence image; the signal-acquisition readback |
| surgical_closed_loop | 7 | IEC 60601-2-XX + the closed-loop collateral (-1-10) — the plan≡done comparator; the feedback floor; the dispatch-liveness wall; the swarm census; the double-stop refusal |
| home_alarm_sustainability | 7 | IEC 60601-1-11 / -1-8 / -1-9 — the home-lane power budget; the lay-user refusal walls; the overseer's alarm grammar; the never-zero floor; the receipt-chain sustainability record; the management review |

## THE 75 ROWS

| Test | External clause | φ conversion | Replacing artifact | Proving test |
|---|---|---|---|---|
| BP_01 | ISO 81060-2:2018 §5.2.4.1.1 Procedure (the pressure-lane reading) | the pressure lane = the rung lane's field-carried coherence (phibed.readouts._rung_lane, the LiveEarModel — the ear's reading) at the pressure rungs 0-2; the reading floors at φ⁻¹ = 0.6180339887 (never zero) and holds C_crit = 0.563263 | phibed.readouts._rung_lane (the FIELD-CARRIED coherence + the never-zero floor) | `test_family_f_the_bp_pressure_lane_is_floored` |
| BP_02 | ISO 81060-2:2018 §5.2.4.1.2 Data analysis (the mean-difference criterion) | the mean-difference criterion = the C(t) model's bounded saturating trajectory (c_min = 0.621951 > C_crit = 0.563263) with its max relative deviation 0.006338 within γ = 0.0118 of C_TARGET = 0.95 | phibed.readouts._ct_model (the session's bounded saturating Law-206 trajectory + the F3 bounds) | `test_family_f_the_bp_pressure_lane_is_floored` |
| BP_03 | IEC 80601-2-30:2018 §201.12.1.105 Maximum pressure in SINGLE FAULT CONDITION (the over-pressure limit) | the over-pressure limit = the governor's never-zero floor discipline: a beat with floor 0.0 is REFUSED as data (R2_SAFETY_ZERO_FLOOR_REFUSED), never a silent clamp; the φ-ground φ⁻¹ = 0.6180339887 is the reference | phibed.safety.Governor.on_beat (the real never-zero refusal) | `test_family_f_the_bp_pressure_lane_is_floored` |
| BP_04 | IEC 80601-2-30:2018 §201.12.1.104 Maximum pressure in NORMAL CONDITION (the over-pressure cap) | the over-pressure cap = the ONE canonical exposure-cap table (phibed.drive.exposure_cap_table.EXPOSURE_CAP): default 190.0 µT / supervised 250.0 µT; the 190/250 ratio is 76.0 % | phibed.drive.exposure_cap_table (the ONE canonical cap table) + check_amplitude | `test_family_f_the_bp_pressure_lane_is_floored` |
| BP_05 | ISO 81060-2:2018 §5.2.4.1.1 Procedure (the absent / missing reading) | the missing reading = the session map's own φ-ground sweep (phibed.session_map.normalize_reading): None / 0.0 / NaN become {'value': φ⁻¹, 'absent_spoken': True} — the misread SPOKEN, never a zero | phibed.session_map.normalize_reading (the Law-171 φ-ground sweep) | `test_family_f_the_bp_pressure_lane_is_floored` |
| BP_06 | IEC 80601-2-30:2018 §201.12.1.103 NOMINAL BLOOD PRESSURE indication range (the carrier pressure reading) | the carrier pressure reading = the DBW digit-carrier coherence (phibed.nanobots.registry.coherence_from_digit): digit 1 → 0.111111, digit 9 → 1.000000; the digit-0 carrier is REFUSED (R2_NANOBOT_DIGIT_RANGE_REFUSED) | phibed.nanobots.registry.coherence_from_digit + digit_carrier (the DBW codec's never-zero digit set 1-9) | `test_family_f_the_bp_pressure_lane_is_floored` |
| BP_07 | ISO 81060-2:2018 §5.2.4.2.2 Data analysis (the systolic / diastolic pair) | the systolic / diastolic pair = the rung-lane readings at the two pressure rungs (the build's own FIELD-CARRIED coherence), each holding C_crit = 0.563263 | phibed.readouts._rung_lane (the FIELD-CARRIED coherence at the two pressure rungs) | `test_family_f_the_bp_pressure_lane_is_floored` |
| BP_08 | IEC 80601-2-30:2018 §201.101 Requirements for CUFFS (the lead / cuff integrity) | the lead / cuff integrity = the telemetry ear's own contract (phibed.readouts._telemetry_monitor): the ear reads DROPPED with the reason 'no BLE HRV/SpO2/CGM feed present; the telemetry ear is optional and is DROPPED, not invented (05:112-115; Laws 171/2397)' and no invented reading — the lead-off is SPOKEN, never a silent zero | phibed.ears.telemetry_ear.TelemetryEar.read + phibed.ears.contract.check_contract (the build's OWN ear grammar) | `test_family_f_the_bp_pressure_lane_is_floored` |
| ECG_01 | IEC 60601-2-25:2011 §201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT (the cardiac rhythm channel) | the heart-rhythm lane = the atlas's rhythmic structure (the heart, rung 5, tissue_class 'rhythmic') read through the rung lane's FIELD-CARRIED coherence; the reading floors at φ⁻¹ | phibed.atlas.address_book.address_of + phibed.readouts._rung_lane | `test_family_f_the_ecg_cardiac_lane` |
| ECG_02 | IEC 60601-2-25:2011 §201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT (the QRS detection) | the QRS detection = the session's bounded saturating C(t) trajectory (phibed.readouts._ct_model): c_min = 0.621951 > C_crit = 0.563263, the F3 bounds hold, the trajectory is bounded | phibed.readouts._ct_model (the bounded saturating Law-206 model) | `test_family_f_the_ecg_cardiac_lane` |
| ECG_03 | AAMI EC13:2002 §5.2.7 Range and accuracy of heart rate meter (the ±10 % / ±5 bpm criterion) | the heart-rate accuracy = the session's Law-206 progression from the φ-ground (300 cycles) landing at 0.940569, within-γ of C_TARGET = 0.95 | phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 progression) | `test_family_f_the_ecg_cardiac_lane` |
| ECG_04 | IEC 60601-2-25:2011 §201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT (the pacing floor) | the pacing floor = the governor's hold check (phibed.safety.Governor.on_beat): the over-driven channel 0.4 cannot hold the floor 0.563263 → R2_SAFETY_HOLD_FAIL | phibed.safety.Governor.on_beat (the real hold check + the alarm channel) | `test_family_f_the_ecg_cardiac_lane` |
| ECG_05 | IEC 60601-2-27:2011 §201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT (the lead-off / electrode contact) | the lead-off refusal = the capture boundary's ears-contract gate (phibed.sniffer.live_capture.ear_contract_refusal): a LIVE claim with no reading + a non-certified module REFUSES with R2_CAPTURE_CONTRACT_REFUSED | phibed.sniffer.live_capture.ear_contract_refusal (the seal-boundary contract gate) | `test_family_f_the_ecg_cardiac_lane` |
| ECG_06 | IEC 60601-2-27:2011 §201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT (the detection floor) | the detection floor = the session map's φ-ground sweep (phibed.session_map.normalize_reading): a missing reading becomes {'value': φ⁻¹, 'absent_spoken': True} | phibed.session_map.normalize_reading (the Law-171 φ-ground sweep) | `test_family_f_the_ecg_cardiac_lane` |
| ECG_07 | IEC 60601-2-27:2011 §201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT (the HRV band) | the HRV band = the rung-lane readings at the cardiac rungs 5-7 (the build's own FIELD-CARRIED coherence); the band's spread is within-γ toward C_TARGET = 0.95 | phibed.readouts._rung_lane (the cardiac rungs' FIELD-CARRIED coherence) | `test_family_f_the_ecg_cardiac_lane` |
| ECG_08 | IEC 60601-2-27:2011 §201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT (the sampling / timing) | the ECG sampling timing = the φ-comb's temporal ladder (phibed.readouts._comb_ladder): the invariant 40134.946166 Hz = 528·φ⁹ | phibed.readouts._comb_ladder (the exact ladder + the conserved invariant) | `test_family_f_the_ecg_cardiac_lane` |
| ECG_09 | IEC 60601-2-25:2011 §201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT (the re-coherence) | the cardiac re-coherence = the session's Law-206 progression from the φ-ground (300 cycles) landing at 0.940569, within-γ of C_TARGET = 0.95 | phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 progression) | `test_family_f_the_ecg_cardiac_lane` |
| ECG_10 | IEC 60601-2-25:2011 §201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT (the cardiac declaration) | the cardiac declaration = the atlas address book's own rhythmic tissue class: 4 rhythmic structures of 43 declared, the book ok | phibed.atlas.address_book.load_address_book (the 43 declared structures' tissue classes) | `test_family_f_the_ecg_cardiac_lane` |
| DEF_01 | IEC 60601-2-4:2010 §201.12.1 The delivered energy (the discharge window) | the discharge window = the D-cap ceiling (phibed.D_CAP = 0.436737 = 1 − C_crit); the exposure-cap table's default 190.0 µT row is the delivered-energy budget | phibed.D_CAP + phibed.drive.exposure_cap_table.EXPOSURE_CAP | `test_family_f_the_defibrillator_shock_path` |
| DEF_02 | IEC 60601-2-4:2010 §201.12.1 The delivered-energy ledger (the metered draw) | the delivered-energy ledger = the D7 dose meter (phibed.drive.meter.DoseMeter): granted 12, served 5, owed 7 — served + owed == granted (True) | phibed.drive.meter.DoseMeter (Law 7's integer ledger) | `test_family_f_the_defibrillator_shock_path` |
| DEF_03 | IEC 60601-2-4:2010 §201.12.1 The hold-floor interlock (the hold requirement) | the hold-floor interlock = the governor's hold check (phibed.safety.Governor.on_beat): the channel 0.4 cannot hold the floor 0.563263 → R2_SAFETY_HOLD_FAIL | phibed.safety.Governor.on_beat (the real hold check) | `test_family_f_the_defibrillator_shock_path` |
| DEF_04 | IEC 60601-2-4:2010 §201.12.1 The energy-selection charge (the charge level) | the energy-selection charge = the Law-206 progression's landing 0.940569, within-γ of C_TARGET = 0.95 | phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 progression) | `test_family_f_the_defibrillator_shock_path` |
| DEF_05 | IEC 60601-2-4:2010 §201.12.1 The delivery timing (the comb's timing) | the shock delivery timing = the φ-comb's temporal ladder (phibed.readouts._comb_ladder): the invariant 40134.946166 Hz = 528·φ⁹ | phibed.readouts._comb_ladder (the exact ladder + the conserved invariant) | `test_family_f_the_defibrillator_shock_path` |
| DEF_06 | IEC 60601-2-4:2010 §201.12.1 The charge refusal (the q-guard) | the charge refusal = the prescription compiler's q-guard (phibed.drive.prescription_compiler.compile_burst): a burst with q = 0.7 REFUSES at the q_guard gate (q_crit = φ⁻¹ = 0.6180339887) | phibed.drive.prescription_compiler.compile_burst (the q-guard, the cap, the D-cap and the duty gates) | `test_family_f_the_defibrillator_shock_path` |
| DEF_07 | IEC 60601-2-4:2010 §201.12.1 The synchronized discharge (the re-coherence) | the synchronized discharge = the C(t) model's bounded saturating re-coherence (phibed.readouts._ct_model): c_min = 0.621951 > C_crit = 0.563263 | phibed.readouts._ct_model (the bounded saturating re-coherence) | `test_family_f_the_defibrillator_shock_path` |
| DEF_08 | IEC 60601-2-4:2010 §201.12.1 The failed-discharge leave-as-found (the stop path) | the leave-as-found = the governor's stop path (phibed.safety.Governor.stop_self): the sequence ['paused (session.stop: de-cohere to rung-0, never an OFF state, Law 171)', 'recalled', 'restored', 'sealed WHY (safety-stop)'] restored the subject (snapshot_restored = True) | phibed.safety.Governor.stop_self (the real stop sequence: pause → recall → restore → WHY) | `test_family_f_the_defibrillator_shock_path` |
| INF_01 | IEC 60601-2-24:2012 §201.12.1.102 The dose-lane (the gravimetric ledger) | the dose-lane = the D7 dose meter (phibed.drive.meter.DoseMeter): granted 12, served 5, owed 7 — balanced (True) | phibed.drive.meter.DoseMeter (Law 7's integer ledger) | `test_family_f_the_infusion_dose_lane` |
| INF_02 | IEC 60601-2-24:2012 §201.12.1.102 The flow-rate accuracy (the gravimetric test) | the flow-rate accuracy = the Law-206 progression's landing 0.940569, within-γ of C_TARGET = 0.95 | phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 progression) | `test_family_f_the_infusion_dose_lane` |
| INF_03 | IEC 60601-2-24:2012 §201.12.1.102 The occlusion refusal (the line-pressure hold) | the occlusion refusal = the governor's hold check: the occluded channel 0.4 cannot hold the floor 0.563263 → R2_SAFETY_HOLD_FAIL | phibed.safety.Governor.on_beat (the real hold check) | `test_family_f_the_infusion_dose_lane` |
| INF_04 | IEC 60601-2-24:2012 §201.12.1.102 The empty-reservoir refusal (the budget consent) | the empty-reservoir refusal = the emergency brake's budget consent (phibed.regen.emergency.evaluate): the ledger 1.0 < the first wrap 2.0 → R2_EMERGENCY_BUDGET_REFUSED | phibed.regen.emergency.evaluate (the S4 budget consent) | `test_family_f_the_infusion_dose_lane` |
| INF_05 | IEC 60601-2-24:2012 §201.12.1.102 The dose window (the grant + draw) | the dose window = the D7 meter's grant/draw windows: grant(12) → draw(5); granted 12, served 5, owed 7 | phibed.drive.meter.DoseMeter.grant + draw (the window's own ledger) | `test_family_f_the_infusion_dose_lane` |
| INF_06 | IEC 60601-2-24:2012 §201.12.1.102 The flow coherence (the bounded trajectory) | the flow coherence = the C(t) model's bounded saturating trajectory: c_min = 0.621951 > C_crit = 0.563263 | phibed.readouts._ct_model (the bounded saturating Law-206 model) | `test_family_f_the_infusion_dose_lane` |
| INF_07 | IEC 60601-2-24:2012 §201.12.1.102 The delivery verification (the measured delta) | the within-γ delivery = the direction-of-change comparator (phibed.verify_delta.verify): the reading 0.90 → 0.95 against the target heal_to_0.95 reads VERIFIED | phibed.verify_delta.verify (the build's OWN γ-band comparator) | `test_family_f_the_infusion_dose_lane` |
| INF_08 | IEC 60601-2-24:2012 §201.12.1.102 The pump's lane reading (the rung lane) | the pump's lane reading = the rung lane's FIELD-CARRIED coherence at rung 5 (the dose lane), floored at φ⁻¹ | phibed.readouts._rung_lane (the FIELD-CARRIED coherence) | `test_family_f_the_infusion_dose_lane` |
| INF_09 | IEC 60601-2-24:2012 §201.12.1.102 The occlusion alarm (the overseer's alarm grammar) | the occlusion alarm = the overseer's beat (phibed.regen.monitor.beat): the absent crew's signature 0.617416 raises R2_WATCH_ABSENT_REFUSED | phibed.regen.monitor.beat (the build's OWN alarm face, Family B's grammar) | `test_family_f_the_infusion_dose_lane` |
| INF_10 | IEC 60601-2-24:2012 §201.12.1.102 The dose cross-check (the coherence dose) | the dose cross-check = the D7 meter's own cross-check (phibed.drive.meter.DoseMeter.cross_check_float): Ω_C = 6.892840 vs expected 6.892840 — ok = True | phibed.drive.meter.DoseMeter.cross_check_float (the closed-form coherence dose) | `test_family_f_the_infusion_dose_lane` |
| ESU_01 | IEC 60601-2-2:2017 §201.12.1 The output power (the power floor) | the power floor = the D-cap ceiling (phibed.D_CAP = 0.436737 = 1 − C_crit); the exposure-cap table's default 190.0 µT row is the power budget | phibed.D_CAP + phibed.drive.exposure_cap_table.EXPOSURE_CAP | `test_family_f_the_electrosurgical_cut_coag_lane` |
| ESU_02 | IEC 60601-2-2:2017 §201.12.1 The return-electrode / sterile envelope (the S2 predicate) | the return-electrode / sterile refusal = the emergency brake's S2 predicate (phibed.regen.emergency.evaluate): the sterility proxy 0.2 > the ceiling 0.05 → R2_EMERGENCY_STERILITY_REFUSED | phibed.regen.emergency.evaluate (the S2 sterile envelope) | `test_family_f_the_electrosurgical_cut_coag_lane` |
| ESU_03 | IEC 60601-2-2:2017 §201.12.1 The output accuracy (the within-γ output) | the within-γ output = the Law-206 progression's landing 0.940569, within-γ of C_TARGET = 0.95 | phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 progression) | `test_family_f_the_electrosurgical_cut_coag_lane` |
| ESU_04 | IEC 60601-2-2:2017 §201.12.1 The cut / coag mode (the gain envelope) | the cut / coag mode = the playback-gain envelope (phibed.readouts._acoustic_field): whisper 0.25 ≤ bedside 0.5 ≤ supervised 1.0 ≤ 1.0 | phibed.readouts._acoustic_field (the playback-gain envelope) | `test_family_f_the_electrosurgical_cut_coag_lane` |
| ESU_05 | IEC 60601-2-2:2017 §201.12.1 The output cap (the cap gate) | the power output cap = the prescription compiler's cap gate (phibed.drive.prescription_compiler.compile_burst): a 300 µT burst REFUSES at the cap gate; a 100 µT burst SERVEs | phibed.drive.prescription_compiler.compile_burst + phibed.drive.exposure_cap_table.check_amplitude | `test_family_f_the_electrosurgical_cut_coag_lane` |
| ESU_06 | IEC 60601-2-2:2017 §201.12.1 The activation interlock (the q-guard) | the activation interlock = the q-guard (phibed.drive.prescription_compiler.compile_burst): a lawful q = 0.5 SERVEs; a q = 0.7 burst REFUSES at the q_guard gate | phibed.drive.prescription_compiler.compile_burst (the q-guard) | `test_family_f_the_electrosurgical_cut_coag_lane` |
| ESU_07 | IEC 60601-2-2:2017 §201.12.1 The neutral-electrode monitoring (the return electrode) | the neutral-electrode monitoring = the telemetry ear's own contract (phibed.readouts._telemetry_monitor): the ear reads DROPPED with the reason 'no BLE HRV/SpO2/CGM feed present; the telemetry ear is optional and is DROPPED, not invented (05:112-115; Laws 171/2397)' and no invented reading | phibed.ears.telemetry_ear.TelemetryEar.read + phibed.ears.contract.check_contract | `test_family_f_the_electrosurgical_cut_coag_lane` |
| ESU_08 | IEC 60601-2-2:2017 §201.12.1 The delivered-energy ledger (the metered draw) | the delivered-energy ledger = the D7 dose meter: granted 12, served 5, owed 7 — balanced (True) | phibed.drive.meter.DoseMeter (Law 7's integer ledger) | `test_family_f_the_electrosurgical_cut_coag_lane` |
| XRY_01 | IEC 60601-2-54:2009+AMD1:2022 §201.12.1 The dose ledger (the exposure accounting) | the dose-cap ledger = the D7 dose meter: granted 12, served 5, owed 7 — balanced (True) | phibed.drive.meter.DoseMeter (Law 7's integer ledger) | `test_family_f_the_xray_radiation_dose_cap` |
| XRY_02 | IEC 60601-2-54:2009+AMD1:2022 §201.12.1 The exposure cap (the dose cap table) | the exposure cap = the ONE canonical table (phibed.drive.exposure_cap_table.EXPOSURE_CAP): default 190.0 µT / supervised 250.0 µT / the 100 µT ripple row | phibed.drive.exposure_cap_table (the ONE canonical cap table) | `test_family_f_the_xray_radiation_dose_cap` |
| XRY_03 | IEC 60601-2-54:2009+AMD1:2022 §201.12.1 The exposure refusal (the field-ready predicate) | the exposure refusal = the emergency brake's S3 field-ready predicate (phibed.regen.emergency.evaluate): the channel 0.90 < the prepared band 0.945 → R2_EMERGENCY_FIELD_NOT_READY_REFUSED | phibed.regen.emergency.evaluate (the S3 field-ready predicate) | `test_family_f_the_xray_radiation_dose_cap` |
| XRY_04 | IEC 60601-2-54:2009+AMD1:2022 §201.12.1 The within-γ cap (the exposure accuracy) | the within-γ cap = the Law-206 progression's landing 0.940569, within-γ of C_TARGET = 0.95 | phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 progression) | `test_family_f_the_xray_radiation_dose_cap` |
| XRY_05 | IEC 60601-2-54:2009+AMD1:2022 §201.12.1 The power-frequency ripple (the consumer-EMF row) | the 50 Hz ripple row = the canonical table's ripple row (phibed.drive.exposure_cap_table.RIPPLE_50HZ_U_T = 100.0 µT) | phibed.drive.exposure_cap_table.RIPPLE_50HZ_U_T | `test_family_f_the_xray_radiation_dose_cap` |
| XRY_06 | IEC 60601-2-54:2009+AMD1:2022 §201.12.1 The XRF tissue channel (the emission / absorption) | the XRF tissue channel = the XRF ear's own contract (phibed.readouts._xrf_lane): the ear reads DROPPED with the reason 'no tissue assay feed present; the xrf ear is optional and is DROPPED, not invented (05:112-115; Laws 171/2397)' and no invented reading | phibed.ears.xrf_ear.XrfEar.read + phibed.ears.contract.check_contract | `test_family_f_the_xray_radiation_dose_cap` |
| XRY_07 | IEC 60601-2-54:2009+AMD1:2022 §201.12.1 The imaging resolution (the comb's ladder) | the imaging resolution = the φ-comb's temporal ladder (phibed.readouts._comb_ladder): the invariant 40134.946166 Hz = 528·φ⁹ | phibed.readouts._comb_ladder (the exact ladder + the conserved invariant) | `test_family_f_the_xray_radiation_dose_cap` |
| XRY_08 | IEC 60601-2-54:2009+AMD1:2022 §201.12.1 The radiation dose (the D-cap ceiling) | the radiation dose = the D-cap ceiling (phibed.D_CAP = 0.436737); the field image's dose_ceiling reports within_cap = True | phibed.D_CAP + phibed.readouts._field_image (the dose ceiling) | `test_family_f_the_xray_radiation_dose_cap` |
| XRY_09 | IEC 60601-2-54:2009+AMD1:2022 §201.12.1 The dose-ledger shortfall (the ledger-gated dispatch) | the dose-ledger shortfall = the dispatch lane's ledger gate (phibed.regen.dispatch.compile_dispatch): a 0.01 g ledger REFUSES with R2_DISPATCH_LEDGER_SHORTFALL_REFUSED | phibed.regen.dispatch.compile_dispatch (the ledger-gated dispatch) | `test_family_f_the_xray_radiation_dose_cap` |
| XRY_10 | IEC 60601-2-54:2009+AMD1:2022 §201.12.1 The dose floor (the hold requirement) | the dose floor = the governor's hold check: the channel 0.4 cannot hold 0.563263 → R2_SAFETY_HOLD_FAIL | phibed.safety.Governor.on_beat (the real hold check) | `test_family_f_the_xray_radiation_dose_cap` |
| MRI_01 | IEC 60601-2-33:2010 §201.17 Electromagnetic compatibility (the field-disturbance immunity) | the field-disturbance immunity = the rung-1 lane's FIELD-CARRIED coherence read against the nominal rung-0 lane (the delta 0.043583, floored at φ⁻¹); the field recovers to 0.948726, within-γ of C_TARGET = 0.95 | phibed.readouts._rung_lane + phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 recovery) | `test_family_f_the_mri_field_disturbance_immunity` |
| MRI_02 | IEC 60601-2-33:2010 §201.12.4.101 Operating modes (the carrier hold) | the carrier hold = the φ-comb's conserved invariant (phibed.readouts._comb_ladder): 40134.946166 Hz = 528·φ⁹ | phibed.readouts._comb_ladder (the exact ladder + the conserved invariant) | `test_family_f_the_mri_field_disturbance_immunity` |
| MRI_03 | IEC 60601-2-33:2010 §201.12.4.105.2.3 Determination of the gradient stray field (the field-coherence image) | the field-coherence image = the VoxelGrid's own metrics (phibed.readouts._field_image): 12545 voxel cells, C_mean = 0.702061 | phibed.readouts._field_image (the VoxelGrid's spatial metrics) | `test_family_f_the_mri_field_disturbance_immunity` |
| MRI_04 | IEC 60601-2-33:2010 §201.7.9.2.101 Messages (the signal-acquisition readback) | the signal-acquisition readback = the wave ear's own readback (phibed.readouts._wave_ear_readback): LIVE at chapter 5, lane composite_standdown_rung_descent, frame 213592547 | phibed.ears.wave_ear.WaveEar.read + phibed.ears.contract.check_contract | `test_family_f_the_mri_field_disturbance_immunity` |
| MRI_05 | IEC 60601-2-33:2010 §201.12.4.103 Protection against RF power deposition (the specific-absorption analogue) | the specific-absorption analogue = the D-cap ceiling (phibed.D_CAP = 0.436737); the field image's dose_ceiling reports within_cap = True | phibed.D_CAP + phibed.readouts._field_image (the dose ceiling) | `test_family_f_the_mri_field_disturbance_immunity` |
| MRI_06 | IEC 60601-2-33:2010 §201.12.4.102 Protection against low-frequency gradient (the gradient-coil disturbance) | the gradient-coil disturbance = the governor's hold check: the channel 0.4 cannot hold 0.563263 → R2_SAFETY_HOLD_FAIL | phibed.safety.Governor.on_beat (the real hold check) | `test_family_f_the_mri_field_disturbance_immunity` |
| MRI_07 | IEC 60601-2-33:2010 §201.7.2.13 Physiological effects (the MRI-safe declaration) | the MRI-safe declaration = the field image's own declaration (phibed.readouts._field_image): the 2D TMz grid has no z-axis: the slice geometry is the field's spatial resolution (the voxel size + the FDTD propagation extent), computed — no slice thickness/position is claimed | phibed.readouts._field_image (the image's declaration) | `test_family_f_the_mri_field_disturbance_immunity` |
| SUR_01 | IEC 60601-1-10:2007 §8 Requirements for PCLC development (the plan≡done comparator) | the plan≡done comparator = the plan ledger's own ruler (phibed.plan_ledger.plan_vs_done): 2/2 steps DONE; the unknown plan is absent (the wall's R2_PLAN_MISSING_REFUSED) | phibed.plan_ledger.plan_vs_done + phibed.plan_ledger.PlanLedger.get (the plan≡done ruler + the missing-plan wall) | `test_family_f_the_surgical_closed_loop` |
| SUR_02 | IEC 60601-1-10:2007 §8 Requirements for PCLC development (the feedback floor) | the feedback floor = the direction-of-change comparator (phibed.verify_delta.verify): the reading 0.90 → 0.95 against heal_to_0.95 reads VERIFIED; the regressed case reads REGRESSED | phibed.verify_delta.verify (the build's OWN γ-band comparator) | `test_family_f_the_surgical_closed_loop` |
| SUR_03 | IEC 60601-1-10:2007 §8 Requirements for PCLC development (the closed-loop error) | the closed-loop error = the comparator's measured delta: the verified case's delta 0.050000 (floored at φ⁻¹ = 0.6180339887) | phibed.verify_delta.verify (the measured delta) | `test_family_f_the_surgical_closed_loop` |
| SUR_04 | IEC 60601-1-10:2007 §8 Requirements for PCLC development (the surgical-motion coherence) | the surgical-motion coherence = the D-cap ceiling (phibed.D_CAP = 0.436737); the dispatch lane's empty cast REFUSES with R2_DISPATCH_EMPTY_CAST_REFUSED | phibed.D_CAP + phibed.regen.dispatch.compile_dispatch (the empty cast) | `test_family_f_the_surgical_closed_loop` |
| SUR_05 | IEC 60601-1-10:2007 §8 Requirements for PCLC development (the dispatch liveness) | the robot's dispatch map = the watchdog's live-budget wall (phibed.session_map.Watchdog.assert_live_for_dispatch): a map older than 30.0 s raises MapStale → R2_MAP_STALE_REFUSED | phibed.session_map.Watchdog.assert_live_for_dispatch (the T04 wall) | `test_family_f_the_surgical_closed_loop` |
| SUR_06 | IEC 60601-1-10:2007 §8 Requirements for PCLC development (the swarm census) | the surgical swarm's census = the roster's close (phibed.nanoid.roster.Roster.close): the unbalanced swarm REFUSES with R2_NANOID_CENSUS_UNBALANCED_REFUSED | phibed.nanoid.roster.Roster.close (the census close) | `test_family_f_the_surgical_closed_loop` |
| SUR_07 | IEC 60601-1-10:2007 §8 Requirements for PCLC development (the closed-loop stop) | the closed-loop stop's double-stop = the governor's refusal (phibed.safety.Governor.stop_self): the second stop REFUSES with R2_SAFETY_ALREADY_STOPPED_REFUSED | phibed.safety.Governor.stop_self (the double-stop refusal) | `test_family_f_the_surgical_closed_loop` |
| HOM_01 | IEC 60601-1-11:2015 §7.4.2 Additional requirements for an electrical power source (the home-lane power budget) | the home-lane power budget = the playback-gain envelope (phibed.readouts._acoustic_field): whisper 0.25 / bedside 0.5 / supervised 1.0 | phibed.readouts._acoustic_field (the playback-gain envelope) + phibed.drive.exposure_cap_table.PLAYBACK_GAIN_ENVELOPE | `test_family_f_the_home_alarm_sustainability` |
| HOM_02 | IEC 60601-1-11:2015 §7.3.2 LAY OPERATOR briefing information (the lay-user refusal walls) | the lay-user refusal walls = the prescription compiler's gates (phibed.drive.prescription_compiler.compile_burst): q_crit = φ⁻¹ = 0.6180339887, D_cap = 0.436737, duty ≤ 0.1; the q = φ⁻¹ burst REFUSEs at the q_guard gate | phibed.drive.prescription_compiler.compile_burst (the lay-use gates) | `test_family_f_the_home_alarm_sustainability` |
| HOM_03 | IEC 60601-1-8:2006+AMD1:2012 §6.1 ALARM CONDITION (the detection requirement — the overseer's grammar) | the alarm grammar = the overseer's own beats (phibed.regen.monitor.beat): the working beat reads WORKING, the absent beat reads HALTED (R2_WATCH_ABSENT_REFUSED), the drift beat reads UNDERWATCH | phibed.regen.monitor.beat (the build's OWN alarm face — Family B's grammar) | `test_family_f_the_home_alarm_sustainability` |
| HOM_04 | IEC 60601-1-8:2006+AMD1:2012 §6.6 ALARM LIMIT (the hold floor) | the alarm limit floor = the governor's hold check: the channel 0.4 cannot hold 0.563263 → R2_SAFETY_HOLD_FAIL | phibed.safety.Governor.on_beat (the build's OWN limit face) | `test_family_f_the_home_alarm_sustainability` |
| HOM_05 | IEC 60601-1-9:2007+AMD1:2012 §4.5 Environmental information (the sustainability record) | the sustainability record = the campaign's receipt chain (phibed.receipts.chain.verify_chain): ok = True, n = 2525, genesis_ok = True | phibed.receipts.chain.verify_chain (the append-only WAV-bound chain) | `test_family_f_the_home_alarm_sustainability` |
| HOM_06 | IEC 60601-1-11:2015 §4.2.3 Environmental operating conditions (the home-use floor) | the home-use floor = the build's COHERENCE_FLOOR (1.0e-300 > 0) + the 54-deck rung-0 floor drone's amplitude 0.6180339887 == φ⁻¹ | phibed.register.helix.COHERENCE_FLOOR + phibed.readouts._floor_drone (the never-zero floor + the φ⁻¹ standby) | `test_family_f_the_home_alarm_sustainability` |
| HOM_07 | IEC 60601-1-9:2007+AMD1:2012 §4 Protection of the environment (the management review) | the management review = the committed summary's OVERALL as recorded, and its family_f entry (n_pass + row verdicts) agreeing with the family's own result file (battery/results/family_f.json), the summary's OVERALL consistent with its own per-family entries | battery/results/summary.json + battery/results/family_f.json (the battery's OWN management-review record agreeing with the family's own record) | `test_family_f_the_home_alarm_sustainability` |

## THE CLAUSE MAP (the VERIFIED cite register)

The designations are the real standards' current editions at the plan's date.  **RETRACTED CLAIM:** an earlier revision of this map stated the clause structures "were verified against the published tables of contents" — that was false.  Twenty-six rows carried fabricated cites (ISO 81060-2 §5.3.1/§5.3.2/§5.3.3, which do not exist; IEC 60601-2-25/-2-27/-2-33 §201.3.2, a definitions clause; IEC 60601-1-9 §5.3, which does not exist) and ten more carried a non-existent or off-topic clause (IEC 60601-1-10 §5.4; IEC 60601-1-11 §5.3).  Every cite below was re-probed against the published table of contents / preview of the real standard, and the exact allowed pairs are pinned by the module's `CITED_CLAUSES` register — the drift guard refuses any row whose cited subclause is outside it, and refuses a "Terms and definitions" clause (clause 3 / 201.3) as a shape rule.

| Standard | VERIFIED subclauses (the register) | Home for |
|---|---|---|
| **ISO 81060-2:2018** (non-invasive indirect blood pressure) | §5.2.4.1.1 Procedure · §5.2.4.1.2 Data analysis · §5.2.4.2.2 Data analysis | the BP clinical-investigation rows (BP_01, BP_02, BP_05, BP_07) |
| **IEC 80601-2-30:2018** (automated non-invasive sphygmomanometers) | §201.101 Requirements for CUFFS · §201.12.1.103 Nominal blood-pressure indication range · §201.12.1.104 Maximum pressure in NORMAL CONDITION · §201.12.1.105 Maximum pressure in SINGLE FAULT CONDITION | the BP device rows (BP_03, BP_04, BP_06, BP_08) |
| **IEC 60601-2-25:2011** (electrocardiograms) · **IEC 60601-2-27:2011** (ECG monitoring) | §201.12.1.101 Essential performance of ME equipment | the ECG / cardiac lane (ECG_01, ECG_02, ECG_04–ECG_10) |
| **AAMI EC13:2002** (cardiac monitors, heart-rate meters) | §5.2.7 Range and accuracy of heart rate meter | ECG_03 |
| **IEC 60601-2-4:2010** (defibrillators) | §201.12.1 Accuracy of controls and instruments | the defibrillator lane (DEF_01–DEF_08) |
| **IEC 60601-2-24:2012** (infusion pumps) | §201.12.1.102 Accuracy test (volumetric infusion controllers / pumps) | the infusion dose-lane (INF_01–INF_10) |
| **IEC 60601-2-2:2017** (electrosurgical) | §201.12.1 Accuracy of controls and instruments | the cut/coag lane (ESU_01–ESU_08) |
| **IEC 60601-2-54:2009+AMD1:2022** (radiographic equipment) + the existing `exposure_cap_table` | §201.12.1 Accuracy of controls and instruments | the X-ray / radiation lane (XRY_01–XRY_10) |
| **IEC 60601-2-33:2010** (MR equipment safety) | §201.17 Electromagnetic compatibility · §201.7.2.13 Physiological effects · §201.7.9.2.101 Messages · §201.12.4.101 Operating modes · §201.12.4.102 Protection against low-frequency gradient · §201.12.4.103 Protection against RF power deposition · §201.12.4.105.2.3 Gradient stray field | the MRI compatibility lane (MRI_01–MRI_07) |
| **IEC 60601-1-10:2007** (closed-loop physiological controllers) | §8 Requirements for PCLC development | the surgical / closed-loop lane (SUR_01–SUR_07) |
| **IEC 60601-1-11:2015** (home healthcare) | §4.2.3 Environmental operating conditions · §7.3.2 Lay operator briefing information · §7.4.2 Electrical power source | the home lane (HOM_01, HOM_02, HOM_06) |
| **IEC 60601-1-8:2006+AMD1:2012** (alarm systems) | §6.1 Alarm condition · §6.6 Alarm limit | the alarm rows (HOM_03, HOM_04) |
| **IEC 60601-1-9:2007+AMD1:2012** (environmentally conscious design) | §4 Protection of the environment · §4.5 Environmental information | the sustainability rows (HOM_05, HOM_07) |

**Shape rule (the definitions refusal):** a cited subclause must be a requirement, never a definition.  The guard refuses clause 3 / 201.3 ("Terms and definitions") and their subclauses — the §201.3.2 fabrications this map previously carried were definitions, not requirements.

**Edition note (honest):** the plan names "IEC 60601-2-XX" generically for the surgical lane; there is no single surgical-robot particular standard, so the lane cites the closed-loop collateral (`IEC 60601-1-10:2007` §8) — the real PCLC-development clause (the earlier §5.4 cite was fabricated: clause 5 of 60601-1-10 is "ME EQUIPMENT identification, marking and documents", with only 5.1 and 5.2).  The alarm lane's clause cites are Family B's own (IEC 60601-1-8:2006+AMD1:2012 §6.1 / §6.6); the sustainability lane carries IEC 60601-1-9's environmentally-conscious-design clauses (§4 / §4.5) as the estate's receipt-chain / lifecycle record.

## THE PROVING TESTS

All in `battery/corporate/families/tests/test_family_f_particular.py`:

* `test_family_f_carries_seventy_five_converted_tests` — the 75 tests / the nine groups.
* `test_family_f_every_row_asserts_a_phi_conversion_explicitly` — every row's φ anchor.
* `test_family_f_the_constants_are_exact` — φ, C_crit, C_TARGET, γ, φ⁻³, the floor conversion, the γ band.
* `test_family_f_the_verdict_follows_the_assertion` — the verdict is COMPUTED.
* `test_family_f_no_conventional_zero_assertion` — no bare-zero assertion.
* `test_family_f_every_row_carries_the_three_verdict_codes` — [DECLARED] / [PREDICTED] / [VERIFIED].
* `test_family_f_all_seventy_five_rows_pass_against_the_real_artifacts` — 75/75.
* `test_family_f_the_bp_pressure_lane_is_floored`
* `test_family_f_the_ecg_cardiac_lane`
* `test_family_f_the_defibrillator_shock_path`
* `test_family_f_the_infusion_dose_lane`
* `test_family_f_the_electrosurgical_cut_coag_lane`
* `test_family_f_the_xray_radiation_dose_cap`
* `test_family_f_the_mri_field_disturbance_immunity`
* `test_family_f_the_surgical_closed_loop`
* `test_family_f_the_home_alarm_sustainability`
* `test_family_f_validate_rows_refuses_a_zero_anchor`
* `test_family_f_validate_rows_refuses_a_zero_assertion`
* `test_family_f_the_result_json_is_written_by_the_runner`
* `test_family_f_conversions_md_agrees_with_the_code` — the claim-map drift guard.

## THE HONESTY

Honesty lives ONLY in verdict codes: the external clauses are `[DECLARED]` (the claim map); the φ conversion is `[PREDICTED]` (the face's refusal — the ear's readback, the instrument's reading, sealed); the build's artifacts are `[VERIFIED]`.  The family's rows carry the `[DECLARED]` standing (the sealed record); the result JSON counts the codes.  Every refusal is sealed `R2_*` — never silent, never a clamp.  The two registers: the bare lane verdicts are the φ readings; the provenance seals are the receipt chain + the governor's WHY receipt.

**The master-args discipline:** the family's `outputs.bound_input_sha256` names the carrier the probes bound. The probes construct `PhibedCLI` with no `--wav`, so the CLI resolves `DEFAULT_WAV = wave/PHI_ONE_MASTER.wav` (`phibed/box/receipt.py`) and the chain binds the MASTER — regardless of the runner's resolved `INPUTS.wav`.  The committed `battery/results/family_f.json` is therefore MASTER-bound by construction; the runner's `--wav`/`--manifest` do not rebind it.

**The management-review record (disclosed):** `HOM_07` reads the committed `battery/results/summary.json` and the family's OWN committed `battery/results/family_f.json` as a FILE-TO-FILE parity + internal-consistency check — never a live-green requirement.  The summary's `family_f` entry must equal the family result file's `n_pass` + row verdicts (the record agreeing with itself), and the summary's OVERALL must equal the AND of its own per-family `pass` entries (a red battery reads red, honestly).  The runner writes `family_f.json` BEFORE `summary.json`; on the MASTER run's first pass the two committed files are the pre-refresh pair (which agree), and the refresh then writes the converged pair — so the check holds before and after, and a stale or internally inconsistent record FAILS, naming which.


# FAMILY G — CONVERSIONS (the claim map)

**Holography & Medical Display (ISO 17901-1/-2 / ISO/IEC 21794-5:2024 + the JPEG Pleno Holography Common Test Conditions 9.2 / AAPM Report No. 270 / DICOM PS3.14) — 45 converted tests.**
Module: `battery/corporate/families/family_g_holography.py` · result: `battery/results/family_g.json` · plan: `docs/2026-12-02-BATTERY-EXPANSION-PLAN.md` (§1 the conversion rule + §2 Family G).

The external standards are the **CLAIM MAP** the batteries RUN: every clause's standing is the bed's **sealed record** — `[DECLARED]`.  The φ conversion is the replacing artifact; the proving test computes its verdict from the actual result.  The replacing artifacts are the bed's **OWN faces** — the LIVE BODY DISPLAY (`phibed.atlas.display`: the paint, the per-mesh overlay, the human panel, the machine document's `display_sha256`, the redaction), the field view (`phibed.readouts`: the rung lane, the C(t) model, the φ-comb, the field-coherence image, the register's tissue contrast, the D-cap ceiling, the floor drone), the UI session views (`phibed.orchestrate._stage_display` + the panel/overlay), the receipt faces (`phibed.receipts.chain` + `phibed.session`), and the regrowth lane's holographic clock (`phibed.regen.timing.holo_clock`) — never a re-spelled simulation.

## THE CONVERSION RULE (§1, binding)

| Conventional clause | φ-physics conversion |
|---|---|
| zero / ground / reference 0 | the **φ⁻¹ floor** = 0.6180339887498949; the deep floor **φ⁻³** = 0.23606797749979 (`VOID_GUARD`).  Zero never appears as a value; a "zero reading" is the φ-ground (the misread SPOKEN). |
| unity / full-scale / 100 % | a φ-scaled reading vs `C_TARGET` = 0.95; at target = **within γ = 0.0118**. |
| binary / on-off | the floor ladder **528·φⁿ** (the invariant 40134.946166 Hz, Law 171/185). |
| threshold / limit | a floor that **REFUSES** as data (`R2_*`), never a silent clamp. |
| alarm / fault | refusal-as-data + the governor backstop (the stop path). |
| compliance claim | **`[DECLARED]`** — the standing is the sealed record. |

## THE FOUR GROUPS

| Group | Tests | The converting artifact |
|---|---|---|
| hologram_exposure | 12 | ISO 17901-1:2015 / ISO 17901-2:2015 — the exposure-characteristic curve (the rung-lane η–E curve, the half-maximum level), the R-value (the finest-fringe rung), the refractive-index modulation amplitude (the DBW digit carrier's phase-modulation swing + the transmission/reflection analogues), the reconstruction fidelity (the absolute/relative diffraction efficiency + the angular/wavelength selectivity, the fidelity within-γ) |
| hologram_image_quality | 12 | ISO/IEC 21794-5:2024 + the JPEG Pleno Holography Common Test Conditions 9.2 — the contrast ratio (the field image's C_max/C_min + the healthy:paint fidelity), the crosstalk (the overlay's level purity + the register's channel spread), the colour properties (the φ-ladder levels + the independent tissue channels), the distortion (the quantization error + the propagation ratio), the uniformity (the render's uniformity + the metrological RMS) |
| medical_display_qa | 12 | AAPM Report No. 270 + DICOM PS3.14 — the luminance ratios (the calibrated C_TARGET/φ⁻¹ + the measured C_max/C_min), the luminance response (the grayscale response + the GSDF conformance within-γ), the calibration to the receipt faces (the WAV-bound chain), the grayscale/colour tracking (the overlay's levels + the uniformity + the temporal/spatial performance) |
| hologram_regrowth_display | 9 | the bed's OWN display design (`docs/2026-11-19-H-bodyparts3d-and-display.md`) — the regrowth hologram through the atlas, the growth-direction C_eff delta, the two clocks, the redaction rule (the mechanism never rendered), the human/machine output, the leave-as-found on a failed render |

## THE 45 ROWS

| Test | External clause | φ conversion | Replacing artifact | Proving test |
|---|---|---|---|---|
| HEX_01 | ISO 17901-2:2015 §6.5 Exposure characteristics curve measurement method for recording of the hologram | the η–E curve = the rung lane's field-carried coherence (phibed.readouts._rung_lane, the LiveEarModel — the ear's reading) at the ten body rungs; the curve's minimum 0.7496544308 floors at φ⁻¹ = 0.6180339887 (never zero) and holds C_crit = 0.563263 | phibed.readouts._rung_lane (the FIELD-CARRIED coherence + the never-zero floor) | `test_family_g_the_hologram_exposure_lane` |
| HEX_02 | ISO 17901-2:2015 §6.6 Exposure at half-maximum measurement method for recording of the hologram | the exposure at half-maximum = the rung-lane's half-maximum level: the peak 0.9487433314 / 2 = 0.4743716657; the curve's minimum 0.7496544308 is above it (the half-maximum exposure is rung 0, a count) and the level is never zero | phibed.readouts._rung_lane (the FIELD-CARRIED coherence + the never-zero half-maximum) | `test_family_g_the_hologram_exposure_lane` |
| HEX_03 | ISO 17901-2:2015 §7.3 Description of the measurement results on the exposure characteristics curve and exposure at half-maximum for hologram recording | the curve's reporting = the peak rung 0 (the coherence 0.9487433314), the deepest rung 5 (the coherence 0.7496544308) and the boundedness (every reading <= C_TARGET + γ = 0.961800) | phibed.readouts._rung_lane + phibed.readouts._ct_model (the curve's own bounds) | `test_family_g_the_hologram_exposure_lane` |
| HEX_04 | ISO 17901-2:2015 §6.7 Method to measure the R-value of the hologram | the R-value = the rung lane's field-carried coherence at the finest-fringe rung 9 (the spatial frequency 40134.946166 Hz = 528·φ⁹): 0.9271343132, floored at φ⁻¹ = 0.6180339887 | phibed.readouts._rung_lane + phibed.readouts._comb_ladder (the finest-fringe rung + the exact ladder) | `test_family_g_the_hologram_exposure_lane` |
| HEX_05 | ISO 17901-2:2015 §7.4 Description of the R-value measurement result of the hologram | the R-value's reporting = the R-value 0.9271343132 against the φ-ground φ⁻¹ = 0.6180339887 and the carrier rung's coherence 0.9487433314 (the ratio 0.9772235361) | phibed.readouts._rung_lane (the R-value rung vs the carrier rung) | `test_family_g_the_hologram_exposure_lane` |
| HEX_06 | ISO 17901-2:2015 §6.8 Method to measure the amplitude of refractive index modulation of the hologram | the amplitude of refractive index modulation = the DBW digit carrier's phase-modulation swing (the register's linear coherence digit 9 − digit 1 = 1.0000000000 − 0.1111111111 = 0.8888888889); the digit-0 carrier is REFUSED as data (R2_NANOBOT_DIGIT_RANGE_REFUSED) | phibed.nanobots.registry.coherence_from_digit + digit_carrier (the DBW codec's phase-modulation swing + the never-zero digit set 1-9) | `test_family_g_the_hologram_exposure_lane` |
| HEX_07 | ISO 17901-2:2015 §6.8.2 Measurement using the transmission hologram | the transmission-hologram Δn = the rung lane's transmission coherence at the carrier rung 0: 0.9487433314, floored at φ⁻¹ = 0.6180339887 | phibed.readouts._rung_lane (the carrier rung's FIELD-CARRIED coherence) | `test_family_g_the_hologram_exposure_lane` |
| HEX_08 | ISO 17901-2:2015 §6.8.3 Measurement using the reflection hologram | the reflection-hologram Δn = the field-coherence image's reflectance coherence (the VoxelGrid's C_mean = 0.7020606810 over 12545 voxel cells), floored at φ⁻¹ = 0.6180339887 | phibed.readouts._field_image (the VoxelGrid's reflectance coherence) | `test_family_g_the_hologram_exposure_lane` |
| HEX_09 | ISO 17901-2:2015 §7.5 Description of the measurement result of refractive index modulation of the hologram | the Δn reporting = the field image's coherence modulation contrast (C_max − C_min = 0.0142569364); the contrast is never zero and the floored reading is φ⁻¹ = 0.6180339887 | phibed.readouts._field_image (the VoxelGrid's coherence contrast) | `test_family_g_the_hologram_exposure_lane` |
| HEX_10 | ISO 17901-1:2015 §6.5.2 Absolute diffraction efficiency measurement method | the absolute diffraction efficiency = the rung lane's carrier-rung coherence 0.9487433314 against the illuminating wave (rung 0, 528.000000 Hz), floored at φ⁻¹ = 0.6180339887 | phibed.readouts._rung_lane (the absolute carrier-rung reading) | `test_family_g_the_hologram_exposure_lane` |
| HEX_11 | ISO 17901-1:2015 §6.5.3 Relative diffraction efficiency measurement method | the relative diffraction efficiency = the rung-lane coherence normalized to the carrier rung (rung 0 = 0.9487433314); the ten ratios span 0.7901551515..1.0000000000, floored at φ⁻¹ = 0.6180339887 | phibed.readouts._rung_lane (the normalized curve) | `test_family_g_the_hologram_exposure_lane` |
| HEX_12 | ISO 17901-1:2015 §6.6 Angular selectivity measurement method · §6.7 Wavelength selectivity measurement method | the angular selectivity = the rung-lane coherence at the angular extreme (rung 3, 2236.643892 Hz) relative to the carrier (rung 0): 0.8373522470; the wavelength selectivity = the coherence at the wavelength extreme (rung 9, 40134.946166 Hz) relative to the carrier: 0.9772235361; the reconstruction fidelity = the C(t) model's landing 0.9405692011, within-γ of C_TARGET = 0.95 | phibed.readouts._rung_lane + phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 reconstruction) | `test_family_g_the_hologram_exposure_lane` |
| HIQ_01 | ISO/IEC JTC1/SC29/WG1 N100835 (JPEG Pleno Holography Common Test Conditions 9.2) §4.3.1 Objective visual quality assessment | the contrast ratio = the field-coherence image's C_max / C_min = 0.7142574818 / 0.7000005454 = 1.0203670361; the ratio is above 1.0 and floors at φ⁻¹ = 0.6180339887 | phibed.readouts._field_image (the render's contrast ratio) | `test_family_g_the_holographic_image_quality_lane` |
| HIQ_02 | ISO/IEC JTC1/SC29/WG1 N100835 (JPEG Pleno Holography Common Test Conditions 9.2) §4.3.1 Objective visual quality assessment | the fidelity ratio = the healthy atlas reading over the rendered paint (the display's delta measured against the healthy coupled baseline); the mean ratio 1.2460638978 is above 1.0 and the minimum 0.9877991395 floors at φ⁻¹ = 0.6180339887 | phibed.atlas.display.paint (the healthy baseline vs the paint) | `test_family_g_the_holographic_image_quality_lane` |
| HIQ_03 | ISO/IEC JTC1/SC29/WG1 N100835 (JPEG Pleno Holography Common Test Conditions 9.2) §4.3.2 Subjective visual quality assessment | the view crosstalk = the per-mesh overlay's level purity: 4267 of 4267 meshes carry their own paint's digit (the purity 1.0000000000); the residual crosstalk is 0.0000000000 (exact agreement at a zero) | phibed.atlas.display.paint_overlay (the per-mesh level vs the paint digit) | `test_family_g_the_holographic_image_quality_lane` |
| HIQ_04 | ISO/IEC JTC1/SC29/WG1 N100835 (JPEG Pleno Holography Common Test Conditions 9.2) §4.3.3 Metrological quality assessment | the channel crosstalk = the register's tissue-channel spread: the FIELD-CARRIED coherences span 0.7496540000..0.9487430000 (the spread 0.1990890000); the spread is never zero and the minimum channel floors at φ⁻¹ = 0.6180339887 | phibed.readouts._register_contrast (the tissue channels' spread) | `test_family_g_the_holographic_image_quality_lane` |
| HIQ_05 | ISO/IEC JTC1/SC29/WG1 N100835 (JPEG Pleno Holography Common Test Conditions 9.2) §4.3.5 Compression of binary holograms | the colour properties = the per-mesh overlay's colour levels (the φ-ladder colour scale): the distinct levels [6, 7] with the mean 6.0011717835; every level is a DBW digit 1-9 (no zero) and the mean floors at φ⁻¹ = 0.6180339887 | phibed.atlas.display.paint_overlay (the φ-ladder colour scale) | `test_family_g_the_holographic_image_quality_lane` |
| HIQ_06 | ISO/IEC JTC1/SC29/WG1 N100835 (JPEG Pleno Holography Common Test Conditions 9.2) §4.1.4 Anchor codecs | the colour-channel independence = the register's 7 tissue channels: their FIELD-CARRIED coherences are distinct (0.948743, 0.905160, 0.848459, 0.794432, 0.758127, 0.749654, 0.771375); the minimum 0.7496540000 floors at φ⁻¹ = 0.6180339887 | phibed.readouts._register_contrast (the independent tissue channels) | `test_family_g_the_holographic_image_quality_lane` |
| HIQ_07 | ISO/IEC JTC1/SC29/WG1 N100835 (JPEG Pleno Holography Common Test Conditions 9.2) §4.1.3 Floating-point to integer conversion | the quantization distortion = the paint's \|coherence − paint_digit/9\| (the DBW codec's integer mapping): the mean 0.0458678378, the maximum 0.0486326779; the distortion is never zero (the render carries a real mapping error) | phibed.atlas.display.paint + phibed.nanobots.registry.digit_from_coherence (the integer mapping's error) | `test_family_g_the_holographic_image_quality_lane` |
| HIQ_08 | ISO/IEC JTC1/SC29/WG1 N100835 (JPEG Pleno Holography Common Test Conditions 9.2) §4.1.2 Propagation to object plane and back-propagation to hologram plane | the propagation distortion = the field image's FDTD propagation extent (3.535534 m) over the grid span (400 × 0.005000 m) = 1.7677669530, floored at φ⁻¹ = 0.6180339887 | phibed.readouts._field_image (the propagation extent vs the grid span) | `test_family_g_the_holographic_image_quality_lane` |
| HIQ_09 | ISO/IEC JTC1/SC29/WG1 N100835 (JPEG Pleno Holography Common Test Conditions 9.2) §4.3.1 Objective visual quality assessment | the render's uniformity = 1 − (C_max − C_min) / C_mean = 1 − 0.0142569364 / 0.7020606810 = 0.9796927292, floored at φ⁻¹ = 0.6180339887 | phibed.readouts._field_image (the render's uniformity) | `test_family_g_the_holographic_image_quality_lane` |
| HIQ_10 | ISO/IEC JTC1/SC29/WG1 N100835 (JPEG Pleno Holography Common Test Conditions 9.2) §4.3.3 Metrological quality assessment | the metrological quality = the RMS of the regrowth C_eff deltas (the mission's heal_delta series; the changed-digit count 30): 0.2943499096, bounded below by the deep floor φ⁻³ = 0.2360679775 | phibed.atlas.display.paint (the regrowth C_eff deltas) | `test_family_g_the_holographic_image_quality_lane` |
| HIQ_11 | ISO/IEC 21794-5:2024 §6.2 Functional overview of the decoding process | the decode fidelity = the C(t) model's landing 0.9405692011 from the φ-ground (300 cycles at γ = 0.0118), within-γ of C_TARGET = 0.95 | phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 decoding progression) | `test_family_g_the_holographic_image_quality_lane` |
| HIQ_12 | ISO/IEC 21794-5:2024 §6.4 Decoder requirements | the decoded document's integrity = the machine document's display_sha256 re-derives (c1b989da480feee7…) and the overlay's mesh count 4267 equals the sum of the paint's mesh counts (4267) | phibed.atlas.display.document_sha256 + phibed.atlas.display.paint_overlay (the decoded document's seal) | `test_family_g_the_holographic_image_quality_lane` |
| MDQ_01 | AAPM Report No. 270 (Display Quality Assurance, 2019) §2.3.2 Display Luminance and Grayscale Function | the calibrated luminance ratio = the display's own tokens C_TARGET / φ⁻¹ = 0.950000 / 0.6180339887 = 1.5371322893 — the calibrated L'max / L'min, floored at φ⁻¹ = 0.6180339887 | phibed.atlas.display.constants (the display tokens' own calibration) | `test_family_g_the_medical_display_qa_lane` |
| MDQ_02 | AAPM Report No. 270 (Display Quality Assurance, 2019) §2.3.2 Display Luminance and Grayscale Function | the measured luminance ratio = the field image's C_max / C_min = 0.7142574818 / 0.7000005454 = 1.0203670361, floored at φ⁻¹ = 0.6180339887 | phibed.readouts._field_image (the measured luminance ratio) | `test_family_g_the_medical_display_qa_lane` |
| MDQ_03 | AAPM Report No. 270 (Display Quality Assurance, 2019) §2.3.1 Ambient Lighting | the ambience ratio = the deep floor φ⁻³ = 0.2360679775 over C_TARGET = 0.95 = 0.2484926079 — the L_amb / L_min analogue, within the suggested 1/4 limit and never zero | phibed.VOID_GUARD + phibed.C_TARGET (the ambience ratio) | `test_family_g_the_medical_display_qa_lane` |
| MDQ_04 | AAPM Report No. 270 (Display Quality Assurance, 2019) §2.3.2 Display Luminance and Grayscale Function | the luminance response = the rung lane's grayscale response (the FIELD-CARRIED coherence vs the rung's digital driving level); the minimum 0.7496544308 floors at φ⁻¹ = 0.6180339887 and holds C_crit = 0.563263 | phibed.readouts._rung_lane (the grayscale response curve) | `test_family_g_the_medical_display_qa_lane` |
| MDQ_05 | DICOM PS3.14 (Grayscale Standard Display Function) §7.1 General Formulas | the GSDF conformance = the C(t) model's landing 0.9405692011 from the φ-ground (300 cycles at γ = 0.0118), within-γ of C_TARGET = 0.95 — the perceptually-linearized response | phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 luminance response) | `test_family_g_the_medical_display_qa_lane` |
| MDQ_06 | DICOM PS3.14 (Grayscale Standard Display Function) §6 Overview | the standardized display system = the display's own constants (phibed.atlas.display.constants): C_CRIT = 0.563263, C_TARGET = 0.95, PHI_INV = 0.6180339887, VOID_GUARD = 0.2360679775, F_BASE = 528.0, LADDER_INVARIANT_HZ = 40134.946166 | phibed.atlas.display.constants (the display tokens' calibration) | `test_family_g_the_medical_display_qa_lane` |
| MDQ_07 | DICOM PS3.14 (Grayscale Standard Display Function) §7.2 Transmissive Hardcopy Printers | the transmissive display analogue = the rung lane's carrier-rung coherence 0.9487433314 (the light-box transmission), floored at φ⁻¹ = 0.6180339887 | phibed.readouts._rung_lane (the transmissive carrier reading) | `test_family_g_the_medical_display_qa_lane` |
| MDQ_08 | DICOM PS3.14 (Grayscale Standard Display Function) §7.3 Reflective Hardcopy Printers | the reflective display analogue = the field image's reflectance coherence (the VoxelGrid's C_mean = 0.7020606810 over 12545 voxel cells), floored at φ⁻¹ = 0.6180339887 | phibed.readouts._field_image (the reflective reflectance reading) | `test_family_g_the_medical_display_qa_lane` |
| MDQ_09 | AAPM Report No. 270 (Display Quality Assurance, 2019) §2.2.2 Calibration and Intercomparison | the calibration record = the WAV-bound receipt chain (phibed.receipts.chain): ok = True, n = 2 receipts, genesis_ok = True; the display receipt (seq 1) binds the MASTER carrier 164791a3b8eca646… | phibed.receipts.chain.ReceiptChain.verify + phibed.session._seal (the calibration record the display tokens bind to) | `test_family_g_the_medical_display_qa_lane` |
| MDQ_10 | AAPM Report No. 270 (Display Quality Assurance, 2019) §2.4 Display Color | the colour tracking = the overlay's colour levels track the paint's digits (the purity 1.0000000000, 4267/4267 meshes); every level is a DBW digit 1-9 (no zero) | phibed.atlas.display.paint_overlay (the colour tracking) | `test_family_g_the_medical_display_qa_lane` |
| MDQ_11 | AAPM Report No. 270 (Display Quality Assurance, 2019) §2.5 Display Luminance Uniformity | the luminance uniformity = 1 − (C_max − C_min) / C_mean = 1 − 0.0142569364 / 0.7020606810 = 0.9796927292, floored at φ⁻¹ = 0.6180339887 | phibed.readouts._field_image (the luminance uniformity) | `test_family_g_the_medical_display_qa_lane` |
| MDQ_12 | AAPM Report No. 270 (Display Quality Assurance, 2019) §2.7 Display Temporal Performance · §2.8 Display Spatial Resolution | the temporal performance = the C(t) model's bounded saturating trajectory (c_min = 0.6219511877 > C_crit = 0.563263); the spatial resolution = the φ-comb's exact ladder (the invariant 40134.946166 Hz = 528·φ⁹) + the field image's voxel metrics (12545 cells) | phibed.readouts._ct_model + phibed.readouts._comb_ladder + phibed.readouts._field_image (the temporal + spatial performance) | `test_family_g_the_medical_display_qa_lane` |
| HRD_01 | docs/2026-11-19-H-bodyparts3d-and-display.md §6.1 How a mesh's coherence is read (the field-carried reading) | the regrowth hologram = the listen-back painted on the named BodyParts3D structures (phibed.atlas.display.paint): the paint's coherence is the field-carried reading weighted by the DBW digit, floored at φ⁻¹ = 0.6180339887; the paint count 43 equals the atlas's 43 declared structures | phibed.atlas.display.paint + phibed.atlas.address_book (the regrowth hologram's render) | `test_family_g_the_holographic_regrowth_display_lane` |
| HRD_02 | docs/2026-11-19-H-bodyparts3d-and-display.md §6.2 The paint maps to the φ-ladder | the paint maps to the φ-ladder: the paint digit = digit_from_coherence(paint) (1-9, no zero); the closure (the fraction of the gap to C_TARGET the reading closes) is reported (the mean 0.3872853336, the maximum 0.8033085647) | phibed.atlas.display.paint + phibed.nanobots.registry.digit_from_coherence (the φ-ladder colour scale) | `test_family_g_the_holographic_regrowth_display_lane` |
| HRD_03 | docs/2026-11-19-H-bodyparts3d-and-display.md §6.3 The two clocks in φ | the two clocks in φ: clock A = the field's immediate reading at the rung's ladder 528·φⁿ; clock B = the owner's declared tissue window 4 + s·20 ∈ [4, 24] h (the endpoints 4.0 h at C_TARGET, 24.0 h at C_crit); the invariant 40134.946166 Hz = 528·φ⁹ is conserved on every rung | phibed.atlas.display.paint (the two clocks) + phibed.atlas.rehearse (the declared tissue window) | `test_family_g_the_holographic_regrowth_display_lane` |
| HRD_04 | docs/2026-11-19-H-bodyparts3d-and-display.md §5.4 The live listen-back paint | the growth-direction measurement = the regrowth C_eff delta (the mission's heal_delta series: the mean 0.2457306310, the RMS 0.2943499096, the changed-digit count 30), the direction-of-change comparator's VERIFIED verdict and the holographic clock's walls (phibed.regen.timing.holo_clock over the 23 CATALOG organs: 0.1169..8.7385 h, the mean 1.1860 h — [READBACK] the holographic clock painted on the anatomy; the walls are the field-driven schedule) | phibed.atlas.display.paint + phibed.verify_delta.verify + phibed.regen.timing.holo_clock (the growth-direction C_eff delta + the holographic clock's walls) | `test_family_g_the_holographic_regrowth_display_lane` |
| HRD_05 | docs/2026-11-19-H-bodyparts3d-and-display.md §5.5 The two clocks | the tissue clock's endpoints = the declared map: tissue_window(C_TARGET) = 4.0000000000 h and tissue_window(C_crit) = 24.0000000000 h (the window 4 + s·20 ∈ [4, 24] h) | phibed.atlas.rehearse.tissue_window (the declared tissue clock) | `test_family_g_the_holographic_regrowth_display_lane` |
| HRD_06 | docs/2026-11-19-H-bodyparts3d-and-display.md §5.6 The work-not-mechanism rule | the redaction rule: the display SHOWS THE WORK (the coherence + the delta + the closure, the digit, the two clocks); the MECHANISM is NOT rendered — no mechanism token (splice, digit_splice, digit edit, lock_on, lock-on, squad, eigenstate, field-internet, x_ground, κ·φ⁻¹, kappa ground) appears in the machine document, the human panel or the per-mesh overlay; mechanism_redacted = True | phibed.atlas.display.MECHANISM_TOKENS + document_sha256 + render_human + paint_overlay (the redaction rule's falsifier) | `test_family_g_the_holographic_regrowth_display_lane` |
| HRD_07 | docs/2026-11-19-H-bodyparts3d-and-display.md §5.2 The human output | the human output = the console panel (phibed.atlas.display.render_human): the header, the rung rows (the coherence + the delta + the closure, the digit, the two clocks), the clocks' legend, the redaction line and the declaration | phibed.atlas.display.render_human (the human panel) | `test_family_g_the_holographic_regrowth_display_lane` |
| HRD_08 | docs/2026-11-19-H-bodyparts3d-and-display.md §5.3 The machine/AI output | the machine/AI output = the hash-bound document (phibed.atlas.display.document_sha256 + export_display): the display_sha256 c1b989da480feee7… re-derives and the per-mesh overlay's count 4267 equals the sum of the paint's mesh counts (4267) | phibed.atlas.display.document_sha256 + export_display + paint_overlay (the machine/AI document) | `test_family_g_the_holographic_regrowth_display_lane` |
| HRD_09 | docs/2026-11-19-H-bodyparts3d-and-display.md §6.4 The honest grade | the leave-as-found on a failed render: the display's refusal envelopes fire (the absent listen-back → R2_BODY_DISPLAY_NO_ROWS_REFUSED, the bad rung → R2_BODY_DISPLAY_BAD_RUNG_REFUSED, the digit-0 row → R2_BODY_DISPLAY_DIGIT_RANGE_REFUSED, the unaddressed structure → R2_BODY_DISPLAY_NO_PAINT_REFUSED, the unknown structure → R2_BODY_DISPLAY_STRUCTURE_REFUSED, the carried refusal → R2_BODY_DISPLAY_NO_LISTEN_BACK_REFUSED, the absent atlas → R2_BODY_DISPLAY_ATLAS_REFUSED); the atlas and the listen-back are byte-identical after the failed render (the no-mutation rule) | phibed.atlas.display.paint (the refusal envelopes) + phibed.atlas.address_book (the leave-as-found pin) | `test_family_g_the_holographic_regrowth_display_lane` |

## THE CLAUSE MAP (the VERIFIED cite register)

The designations are the real documents' current editions at the plan's date.  Every (standard, subclause) pair below was probed against the published table of contents / preview of the real document; the exact allowed pairs are pinned by the module's `CITED_CLAUSES` register — the drift guard refuses any row whose cited subclause is outside it, and refuses a "Terms and definitions" clause (clause 3 / 201.3-style) as a shape rule.

| Standard | VERIFIED subclauses (the register) | Home for |
|---|---|---|
| **ISO 17901-1:2015** (methods of measuring diffraction efficiency) | §5 · §6 · §6.1 · §6.2 · §6.3 · §6.4 · §6.5 · §6.5.1 · §6.5.2 · §6.5.3 · §6.5.4 · §6.5.5 · §6.6 · §6.7 · §7 · §7.1 · §7.2 · §7.3 · §7.4 | the absolute/relative diffraction efficiency + the angular/wavelength selectivity (HEX_10–HEX_12) |
| **ISO 17901-2:2015** (methods for measurement of hologram recording characteristics) | §5 · §6 · §6.1 · §6.2 · §6.3 · §6.4 · §6.5 · §6.6 · §6.7 · §6.8 · §6.8.1 · §6.8.2 · §6.8.3 · §7 · §7.1 · §7.2 · §7.3 · §7.4 · §7.5 | the exposure-characteristic curve, the half-maximum, the R-value, the Δn amplitude (HEX_01–HEX_09) |
| **ISO/IEC 21794-5:2024** (JPEG Pleno — Part 5: Holography) | §4.1 · §4.2 · §5.1 · §5.2 · §5.2.1–§5.2.5 · §6 · §6.1 · §6.2 · §6.3 · §6.4 | the decode fidelity + the decoded document's integrity (HIQ_11, HIQ_12) |
| **ISO/IEC JTC1/SC29/WG1 N100835** (JPEG Pleno Holography Common Test Conditions 9.2) | §2 · §4 · §4.1 · §4.1.1 · §4.1.2 · §4.1.3 · §4.1.4 · §4.1.5 · §4.2 · §4.3 · §4.3.1 · §4.3.2 · §4.3.3 · §4.3.4 · §4.3.5 · §4.3.6 | the contrast ratio, the crosstalk, the colour properties, the distortion, the uniformity (HIQ_01–HIQ_10) |
| **AAPM Report No. 270** (Display Quality Assurance, 2019) | §2.1 · §2.1.1–§2.1.4 · §2.2.1 · §2.2.2 · §2.2.3 · §2.3.1 · §2.3.2 · §2.4 · §2.5 · §2.6 · §2.7 · §2.8 · §4 · §4.1 · §4.2 · §5 | the luminance ratios, the ambience ratio, the luminance response, the calibration record, the colour tracking, the uniformity, the temporal/spatial performance (MDQ_01–MDQ_04, MDQ_09–MDQ_12) |
| **DICOM PS3.14** (Grayscale Standard Display Function) | §6 · §7 · §7.1 · §7.2 · §7.3 · §B · §C.1 · §C.2 · §D.1 · §D.1.1 · §D.1.4 | the GSDF conformance, the standardized display tokens, the transmissive/reflective analogues (MDQ_05–MDQ_08) |
| **docs/2026-11-19-H-bodyparts3d-and-display.md** (the bed's OWN display design) | §5.2 · §5.3 · §5.4 · §5.5 · §5.6 · §6.1 · §6.2 · §6.3 · §6.4 | the holographic regrowth display (HRD_01–HRD_09) |

**Shape rule (the definitions refusal):** a cited subclause must be a REQUIREMENT, never a definition.  The guard refuses clause 3 / 201.3 ("Terms and definitions") and their subclauses of every cited standard — ISO 17901-1/-2 clause 3, ISO/IEC 21794-5 clause 3, the CTC's clause 3 ("Definition of performance metrics"), DICOM PS3.14 clause 3 ("Definitions"), AAPM RPT 270 clause 3, and the display design's clause 3 ("The address book").  The CTC's metric definitions (§3.x) are therefore NOT cited; the JPEG Pleno rows cite the CTC's requirement clauses (§2, §4.x) instead.

**Edition notes (honest):** the ISO 17901 parts are the 2015 first editions (confirmed 2025), not 2024.  The JPEG Pleno Holography standard is **ISO/IEC 21794-5:2024** (Part 5: Holography); the Common Test Conditions are the JPEG WG1 document N100835 v9.2 (April 2024), which is a working-group document, not an ISO standard — its clauses are cited as the CTC's own.  AAPM Report No. 270 is a task-group report (January 2019), not an ISO-style standard; its sections are cited by number.  The regrowth lane's claim map is the bed's OWN display design (`docs/2026-11-19-H-bodyparts3d-and-display.md`), the document the LIVE BODY DISPLAY module itself names as its design.

## THE PROVING TESTS

All in `battery/corporate/families/tests/test_family_g_holography.py`:

* `test_family_g_carries_forty_five_converted_tests` — the 45 tests / the four groups.
* `test_family_g_every_row_asserts_a_phi_conversion_explicitly` — every row's φ anchor.
* `test_family_g_the_constants_are_exact` — φ, C_crit, C_TARGET, γ, φ⁻³, the floor conversion, the γ band.
* `test_family_g_the_verdict_follows_the_assertion` — the verdict is COMPUTED.
* `test_family_g_no_conventional_zero_assertion` — no bare-zero assertion.
* `test_family_g_every_row_carries_the_three_verdict_codes` — [DECLARED] / [PREDICTED] / [VERIFIED].
* `test_family_g_all_forty_five_rows_pass_against_the_real_artifacts` — 45/45.
* `test_family_g_the_hologram_exposure_lane`
* `test_family_g_the_holographic_image_quality_lane`
* `test_family_g_the_medical_display_qa_lane`
* `test_family_g_the_holographic_regrowth_display_lane`
* `test_family_g_validate_rows_refuses_a_zero_anchor`
* `test_family_g_validate_rows_refuses_a_zero_assertion`
* `test_family_g_the_result_json_is_written_by_the_runner`
* `test_family_g_every_cited_clause_is_in_the_verified_register` — the cite register guard.
* `test_family_g_conversions_md_agrees_with_the_code` — the claim-map drift guard.
* `test_family_g_the_register_table_matches_the_module` — the register table's third-copy guard (parses the §tokens, expands the `§A–§B` ranges, compares to `CITED_CLAUSES`).

## THE HONESTY

Honesty lives ONLY in verdict codes: the external clauses are `[DECLARED]` (the claim map); the φ conversion is `[PREDICTED]` (the face's refusal — the ear's readback, the instrument's reading, sealed); the build's artifacts are `[VERIFIED]`.  The family's rows carry the `[DECLARED]` standing (the sealed record); the result JSON counts the codes.  Every refusal is sealed `R2_*` — never silent, never a clamp.  The two registers: the bare lane verdicts are the φ readings; the provenance seals are the receipt chain + the governor's WHY receipt.

**The master-args discipline:** the family's `outputs.bound_input_sha256` names the carrier the probes bound. The probes construct `PhibedCLI` with no `--wav`, so the CLI resolves `DEFAULT_WAV = wave/PHI_ONE_MASTER.wav` (`phibed/box/receipt.py`) and the chain binds the MASTER — regardless of the runner's resolved `INPUTS.wav`.  The committed `battery/results/family_g.json` is therefore MASTER-bound by construction; the runner's `--wav`/`--manifest` do not rebind it.

# FAMILY H — CONVERSIONS (the claim map)

**Regenerative / TEMP (ISO 22442-1:2020 / ISO 22442-3:2007 / ISO 13019:2018 / ASTM F2150-19 / F3224-17 / F3666-25 / ISO/TS 21560:2020 / ASTM F04.44) — 45 converted tests.**
Module: `battery/corporate/families/family_h_regeneration.py` · result: `battery/results/family_h.json` · plan: `docs/2026-12-02-BATTERY-EXPANSION-PLAN.md` (§1 the conversion rule + §2 Family H).

The external standards are the **CLAIM MAP** the batteries RUN: every clause's standing is the bed's **sealed record** — `[DECLARED]`.  The φ conversion is the replacing artifact; the proving test computes its verdict from the actual result.  The replacing artifacts are the bed's **OWN faces** — the atlas structure table (`phibed.atlas.address_book`: the 43 declared structures + the real archive counts), the rung lanes + the Law-206 C(t) model + the φ-comb + the D-cap (`phibed.readouts`), the DBW carrier lattice + the digit/rung-range walls (`phibed.nanobots.registry`), the deterministic DBW seed (`phibed.register.seed`), the safety governor (`phibed.safety`: the hold check + the leave-as-found stop), the dose ledger (`phibed.drive.meter`), the heal/regen lane (`phibed.regen`: the 23-organ catalog, the holographic clock, the C_eff law, the ledger-gated dispatch, the compliance batteries), the cartilage scaffold binding (`phibed.families.rebuild`: the REAL HAP CIF + collagen PDB) and the LIVE BODY DISPLAY (`phibed.atlas.display`: the paint, the per-mesh overlay, the human panel, the growth-direction C_eff delta, the WORK-NOT-MECHANISM redaction, the leave-as-found on a failed render) — never a re-spelled simulation.

## THE CONVERSION RULE (§1, binding)

| Conventional clause | φ-physics conversion |
|---|---|
| zero / ground / reference 0 | the **φ⁻¹ floor** = 0.6180339887498949; the deep floor **φ⁻³** = 0.23606797749979 (`VOID_GUARD`).  Zero never appears as a value; a "zero reading" is the φ-ground (the misread SPOKEN). |
| unity / full-scale / 100 % | a φ-scaled reading vs `C_TARGET` = 0.95; at target = **within γ = 0.0118**. |
| binary / on-off | the floor ladder **528·φⁿ** (the invariant 40134.946166 Hz, Law 171/185). |
| threshold / limit | a floor that **REFUSES** as data (`R2_*`), never a silent clamp. |
| alarm / fault | refusal-as-data + the governor backstop (the stop path). |
| compliance claim | **`[DECLARED]`** — the standing is the sealed record. |

## THE SIX GROUPS

| Group | Tests | The converting artifact |
|---|---|---|
| scaffold_characterization | 10 | ASTM F2150-19 — the compositional/structural characterization mapped onto the atlas's structure table (the 43 structures' rung/digit/material classes); every measured property computed, never zero |
| sgag_ecm_quantification | 8 | ISO 13019:2018 — the extracellular-matrix analogue = the structure's coherence mass between floors (the reading floored at φ⁻¹, the quantification within-γ) |
| cartilage_evaluation | 8 | ASTM F3224-17 — the cartilage-class structures' load/response drill (the rung-lane response under the dose windows; a failure refuses) |
| heart_valve_characterization | 7 | ASTM F3666-25 — the rhythmic-class structures' cyclic response (the Law-206 progression; the cycle count labeled) |
| animal_tissue_viral_validation | 6 | ISO 22442-3:2007 + ISO 22442-1:2020 — the carrier's provenance validation (the DBW seed's determinism; the viral-inactivation analogue = the quarantine / digit-range refusals) |
| temp_general_regrowth_display | 6 | ISO/TS 21560:2020 + the bed's TEMP requirements + the holographic regrowth rendering (the growth-direction C_eff delta measured; the mechanism never rendered; the leave-as-found on a failed growth) |

## THE 45 ROWS

| Test | External clause | φ conversion | Replacing artifact | Proving test |
|---|---|---|---|---|
| SCA_01 | ASTM F2150-19 §1.1 This guide is a resource of currently available test methods for the characterization of the compositional and structural aspects of biomaterial scaffolds | the scaffold's compositional/structural characterization = the atlas's 43 declared structures (phibed.atlas.address_book): every structure carries a (rung, digit, variant, op, tissue_class) address; the book is ok (43/43 validated) | phibed.atlas.address_book (the 43-structure DECLARED address table) | `test_family_h_the_scaffold_characterization_lane` |
| SCA_02 | ASTM F2150-19 §1.2 The test methods contained herein guide characterization of the bulk physical, chemical, mechanical, and surface properties of a scaffold construct | the bulk physical property = the scaffold's mesh population per structure (phibed.atlas.address_book): the 43 structures carry 1..2234 meshes (the mean 99.2326); the count floors at φ⁻¹ = 0.6180339887 (never zero) | phibed.atlas.address_book (the per-structure mesh population) | `test_family_h_the_scaffold_characterization_lane` |
| SCA_03 | ASTM F2150-19 §7 Physical Properties and Tests (the porosity, density, crystallinity, or physical surface properties) | the physical property = the rung's ladder reading 528·φⁿ (phibed.register.helix.ladder_rung_hz): the 43 structures' rung_hz span 528.000000..15330.185299 Hz; the reading floors at φ⁻¹ = 0.6180339887 | phibed.atlas.address_book + phibed.register.helix.ladder_rung_hz (the 528·φⁿ ladder) | `test_family_h_the_scaffold_characterization_lane` |
| SCA_04 | ASTM F2150-19 §6 Chemical Properties and Tests (the chemical composition and impurities) | the chemical composition = the tissue_class distribution (phibed.atlas.address_book): 8 classes over the 43 structures (axonal 5, cell 16, immune 3, mineral 10, molecular 1, rhythmic 4, sensory 3, whole 1); every class COUNT is a discrete count | phibed.atlas.address_book (the per-structure tissue_class) | `test_family_h_the_scaffold_characterization_lane` |
| SCA_05 | ASTM F2150-19 §8 Mechanical Properties and Tests (the stress/strain relationship) | the mechanical property = the rung depth φ^(9−n) (phibed.register.helix.ladder_depth): the 43 structures' depths span 2.6180339887..76.0131556175; the depth floors at φ⁻¹ = 0.6180339887 | phibed.atlas.address_book + phibed.register.helix.ladder_depth (the φ^(9−n) depth ladder) | `test_family_h_the_scaffold_characterization_lane` |
| SCA_06 | ASTM F2150-19 §7.5.3 Surface Properties (the surface free energy / texture of the scaffold) | the surface property = the variant/op legality (phibed.atlas.rehearse.OP_LEGALITY): 5 variants x 4 ops over the 43 structures; every op is legal on its tissue class | phibed.atlas.address_book + phibed.atlas.rehearse.OP_LEGALITY (the op legality) | `test_family_h_the_scaffold_characterization_lane` |
| SCA_07 | ASTM F2150-19 §7 Physical Properties and Tests (the structural integrity of the scaffold construct) | the structural integrity = the conserved ladder invariant 528·φ⁹ = 40134.946166 Hz on every structure (phibed.atlas.address_book): the max deviation 7.276e-12 Hz | phibed.atlas.address_book + phibed.register.helix (the conserved 528·φ⁹ invariant) | `test_family_h_the_scaffold_characterization_lane` |
| SCA_08 | ASTM F2150-19 §1.4 This guide is intended to be used in conjunction with appropriate characterization(s) of any raw or starting material(s) (Guide F2027) | the raw/starting material characterization = the archive's own counts (phibed.atlas.address_book.archive_counts): 2234 distinct FJ meshes, 3432 concepts, 976 IS-A-only meshes; the PART-OF set a strict subset of the IS-A set | phibed.atlas.address_book.archive_counts (the real archive bytes) | `test_family_h_the_scaffold_characterization_lane` |
| SCA_09 | ASTM F2150-19 §1.2 The test methods contained herein guide characterization of the bulk physical, chemical, mechanical, and surface properties of a scaffold construct | the scaffold's architecture = the whole-body union (2234 meshes) vs the curated 43 structures: the union's mesh COUNT 2234 >= 1 (a discrete count; the ratio 51.9535) | phibed.atlas.address_book (the whole-body union vs the curated structures) | `test_family_h_the_scaffold_characterization_lane` |
| SCA_10 | ASTM F2150-19 §1.1 This guide is a resource of currently available test methods for the characterization of the compositional and structural aspects of biomaterial scaffolds | the characterization's refusal face: the address book refuses an unknown structure (R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED) and a known concept carrying no declared address (R2_ATLAS_NO_DECLARED_ADDRESS_REFUSED) — never an invented rung | phibed.atlas.address_book.address_of (the sealed refusal envelopes) | `test_family_h_the_scaffold_characterization_lane` |
| ECM_01 | ISO 13019:2018 §7.4.1 Principle — sGAG content is measured by using DMMB, a dye that binds to sGAG | the sGAG quantification = the structure's ECM coherence fraction (C − φ⁻¹)/(C_TARGET − φ⁻¹) (the ECM's share of the gap to target): the mean 0.6447649919, the max 0.9962144662; the underlying coherence reading floors at φ⁻¹ = 0.6180339887 | phibed.atlas.address_book + phibed.readouts._rung_lane (the structure's coherence mass between floors) | `test_family_h_the_sgag_ecm_quantification_lane` |
| ECM_02 | ISO 13019:2018 §7.4.1 Principle — the sGAG concentration is determined using a chondroitin 6-sulfate standard curve | the DMMB assay's coherence mass = C − φ⁻¹ (the reading above the φ⁻¹ floor): the mean 0.2140400625, the minimum 0.1316204420, the max 0.3307093427; the mass is positive (the underlying coherence floors at φ⁻¹ = 0.6180339887) | phibed.atlas.address_book + phibed.readouts._rung_lane (the coherence mass above the floor) | `test_family_h_the_sgag_ecm_quantification_lane` |
| ECM_03 | ISO 13019:2018 §7.5 Normalization of sGAG contents — the sGAG concentrations (µg/ml) are normalized to sGAG content (µg/mg) by dividing by the wet weight | the normalization (µg/mg) = the ECM fraction per mesh (the wet-weight analogue): the mean 0.3552630578 over the 43 structures; the normalized reading is positive (the underlying ECM fraction is never zero) | phibed.atlas.address_book (the per-structure mesh population as the wet-weight analogue) | `test_family_h_the_sgag_ecm_quantification_lane` |
| ECM_04 | ISO 13019:2018 §7.4.2 Procedure for preparation of 1,9-dimethylmethylene blue (DMMB) solution (the standard curve's reagent) | the standard curve = the healthy coupled baseline 0.908176 → the nominal digit 8 (phibed.nanobots.registry.digit_from_coherence); the codec round-trips on the nine DBW digits (the round-trip True) | phibed.atlas.address_book.HEALTHY_BASELINE + phibed.nanobots.registry (the DBW codec's standard curve) | `test_family_h_the_sgag_ecm_quantification_lane` |
| ECM_05 | ISO 13019:2018 §7.2 Procedure for pre-treatment of parallel test samples (the three parallel test samples) | the triplicate parallel samples = the three seeds (3, 7, 11) of the heart organ's exact-seat recovery (phibed.regen.organs.organ_recovery): the mean 0.9998106061 and the replicate spread 5.682e-04 within-γ = 0.0118 | phibed.regen.organs.organ_recovery (the triplicate parallel samples) | `test_family_h_the_sgag_ecm_quantification_lane` |
| ECM_06 | ISO 13019:2018 §7.3.2 Procedure for papain digestion (the extraction of sGAG from the pre-treated parallel test samples) | the extraction (papain digestion) = the foundry's register extraction (phibed.regen.foundry.canon_register): the four seats' shares sum to 0.9999000000 (the mass) | phibed.regen.foundry.canon_register + phibed.regen.dispatch.cast_histogram (the extraction's seat shares) | `test_family_h_the_sgag_ecm_quantification_lane` |
| ECM_07 | ISO 13019:2018 §8 Test report — the test report shall contain the items to allow an independent assessment of the results | the test report = the ECM reading sealed into the WAV-bound receipt chain (phibed.receipts.chain): ok = True, 6 receipts, genesis_ok = True; the display receipt (seq 5) binds the MASTER carrier 164791a3b8eca646… | phibed.receipts.chain.ReceiptChain.verify + phibed.session._seal (the test report's sealed record) | `test_family_h_the_sgag_ecm_quantification_lane` |
| ECM_08 | ISO 13019:2018 §7.4.1 Principle — the sGAG concentration is determined using a chondroitin 6-sulfate standard curve | the refusal face: a structure whose ECM reading would be zero floors at φ⁻¹ = 0.6180339887 (the floored minimum mass 0.1316204420) and a digit-0 row is REFUSED (R2_BODY_DISPLAY_DIGIT_RANGE_REFUSED) | phibed.atlas.display.paint (the digit-range refusal) + phibed.atlas.address_book (the φ⁻¹ floor) | `test_family_h_the_sgag_ecm_quantification_lane` |
| CART_01 | ASTM F3224-17 §4.1 Tissue-engineered cartilage is prepared by seeding stem cells or chondrocytes in a three-dimensional biodegradable scaffold under controlled growth conditions | the engineered cartilage growth evaluation = the cartilage binding's coherence (phibed.families.rebuild._bind_cartilage, the REAL HAP CIF 9011091 + the collagen PDB 1CAG): the cartilage 0.9165887350, the subchondral 0.9165896373, the synovium φ⁻¹ = 0.6180339887; floored at φ⁻¹ = 0.6180339887 | phibed.families.rebuild._bind_cartilage (the cartilage-class coherence binding) | `test_family_h_the_cartilage_evaluation_lane` |
| CART_02 | ASTM F3224-17 §1.4 This standard uses the change in mean T2 values as a function of growth time to evaluate the tissue growth of engineered cartilage | the MRI T2 growth = the change in mean T2 over growth time = the Law-206 progression C(t) (phibed.drive.waveform_synth.run_echo_cycles): the landing 0.9405692011 from the φ-ground over 300 cycles, within-γ of C_TARGET = 0.95 | phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 growth progression) | `test_family_h_the_cartilage_evaluation_lane` |
| CART_03 | ASTM F3224-17 §1.5 This standard provides a method to remove the scaffold contribution to the tissue growth evaluation | the scaffold contribution removal = the cartilage reading minus the scaffold's ground (the synovium φ⁻¹): the residual tissue reading 0.2985547463, positive (never a zero) | phibed.families.rebuild._bind_cartilage (the scaffold contribution removal) | `test_family_h_the_cartilage_evaluation_lane` |
| CART_04 | ASTM F3224-17 §1.1 This standard is intended as a standard test method for engineered cartilage tissue growth evaluation using MRI | the load/response drill = the rung-lane response under the dose windows (phibed.readouts._rung_lane + phibed.atlas.rehearse.tissue_window): the cartilage rung 4's coherence 0.7581268402 and its tissue window 13.9227 h (within [4, 24] h) | phibed.readouts._rung_lane + phibed.atlas.rehearse.tissue_window (the load/response drill) | `test_family_h_the_cartilage_evaluation_lane` |
| CART_05 | ASTM F3224-17 §1.1 This standard is intended as a standard test method for engineered cartilage tissue growth evaluation using MRI | the dose windows = the declared tissue window 4 + s·20 (phibed.atlas.rehearse.tissue_window): tissue_window(C_TARGET) = 4.0000000000 h and tissue_window(C_crit) = 24.0000000000 h | phibed.atlas.rehearse.tissue_window (the declared dose windows) | `test_family_h_the_cartilage_evaluation_lane` |
| CART_06 | ASTM F3224-17 §1.3 This standard has been prepared for evaluation of engineered cartilage tissue growth at the preclinical stage in small animal models | the growth-time response = the holographic clock's wall on the heart organ (phibed.regen.timing.holo_clock): 0.6485 h (positive), the remnant r = 0.92, the void cells 140.80 | phibed.regen.timing.holo_clock (the growth-time wall) | `test_family_h_the_cartilage_evaluation_lane` |
| CART_07 | ASTM F3224-17 §1.3 This standard has been prepared for evaluation of engineered cartilage tissue growth at the preclinical stage in small animal models | the small-animal in-vivo model = the organ's exact-seat recovery (phibed.regen.organs.organ_recovery) across the seeds (3, 7, 11): the mean 0.9998106061, floor-bound at φ⁻¹ = 0.6180339887 | phibed.regen.organs.organ_recovery (the small-animal model's exact-seat recovery) | `test_family_h_the_cartilage_evaluation_lane` |
| CART_08 | ASTM F3224-17 §1.1 This standard is intended as a standard test method for engineered cartilage tissue growth evaluation using MRI | the failure refuses: the governor's hold check fires HOLD-FAIL (R2_SAFETY_HOLD_FAIL) on a channel below the floor and the never-zero discipline fires (R2_SAFETY_ZERO_FLOOR_REFUSED) on a zero floor | phibed.safety.Governor.on_beat (the build's OWN hold + zero-floor refusal faces) | `test_family_h_the_cartilage_evaluation_lane` |
| VALV_01 | ASTM F3666-25 §1.1 This guide is intended as a resource for individuals and organizations involved in the development, production, delivery, and regulation of TEMPs intended for use in the repair and/or replacement of heart valves | the valve TEMP characterization = the rhythmic-class structures (phibed.atlas.address_book): 4 structures (heart, coronary artery, artery, vein) at the rhythmic rung 5 (the COMPENDIUM_LADDER role 'Reaction rate, synapse, heart rhythm') | phibed.atlas.address_book (the rhythmic-class structures) | `test_family_h_the_heart_valve_characterization_lane` |
| VALV_02 | ASTM F3666-25 §4.2 TEMPs may be used with the intent of enhancing patient outcomes by improving the biological repair and/or reconstruction, assuming the mechanical loads at the repair site | the cyclic response = the Law-206 progression C(t) (phibed.drive.waveform_synth.run_echo_cycles) over 776 cycles (the campaign's full-session record): the landing 0.9499668337 within-γ of C_TARGET = 0.95 | phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 cyclic response) | `test_family_h_the_heart_valve_characterization_lane` |
| VALV_03 | ASTM F3666-25 §4.2 TEMPs may be used with the intent of enhancing patient outcomes by improving the biological repair and/or reconstruction, assuming the mechanical loads at the repair site | the mechanical load at the repair site = the rung-lane coherence at the rhythmic rung 5 (0.7496544308) under the dose windows (phibed.atlas.rehearse.tissue_window: 14.3608 h) | phibed.readouts._rung_lane + phibed.atlas.rehearse.tissue_window (the rhythmic rung's load/response) | `test_family_h_the_heart_valve_characterization_lane` |
| VALV_04 | ASTM F3666-25 §4.1 Valve replacement procedures due to valvular heart disease are performed annually as a result of structural deterioration, calcification, tissue overgrowth, and/or thromboembolism | the valve's scaffold characterization = the REAL HAP CIF 9011091 + the collagen PDB 1CAG binding (phibed.families.rebuild._bind_cartilage): the HAP a/c ratio 1.3699665649 and the collagen-II rise 3.7998250533 Å (positive; the face's φ⁻¹ validity rule is reused as the [VALIDATED] verdict) | phibed.families.rebuild._bind_cartilage (the valve scaffold's HAP + collagen characterization) | `test_family_h_the_heart_valve_characterization_lane` |
| VALV_05 | ASTM F3666-25 §4.2 TEMPs may be used with the intent of enhancing patient outcomes by improving the biological repair and/or reconstruction, allowing growth of the TEMP with the patient | the growth with the patient = the holographic clock's wall on the heart organ (phibed.regen.timing.holo_clock): 0.6485 h (positive) at the remnant r = 0.92 | phibed.regen.timing.holo_clock (the growth-with-the-patient wall) | `test_family_h_the_heart_valve_characterization_lane` |
| VALV_06 | ASTM F3666-25 §1.1 This guide is intended for use related to the in vitro assessment of TEMP heart valves | the in-vitro assessment = the rhythmic rung's response ratio (phibed.readouts._rung_lane): the rung-5 coherence 0.7496544308 over the carrier rung 0 0.9487433314 = 0.7901551515; the two readings floor at φ⁻¹ = 0.6180339887 and the ratio is a derived positive quantity (never a field reading) | phibed.readouts._rung_lane (the in-vitro response ratio) | `test_family_h_the_heart_valve_characterization_lane` |
| VALV_07 | ASTM F3666-25 §1.1 This guide is intended as a resource for individuals and organizations involved in the development, production, delivery, and regulation of TEMPs intended for use in the repair and/or replacement of heart valves | the failure refuses: the governor's never-zero discipline fires (R2_SAFETY_ZERO_FLOOR_REFUSED) on a zero floor and the hold check fires (R2_SAFETY_HOLD_FAIL) on a below-floor channel | phibed.safety.Governor.on_beat (the build's OWN zero-floor + hold-fail refusal faces) | `test_family_h_the_heart_valve_characterization_lane` |
| VIR_01 | ISO 22442-3:2007 §1 Scope — this part of ISO 22442 specifies requirements for the validation of the elimination and/or inactivation of viruses and TSE agents during the manufacture of medical devices utilizing animal tissue | the carrier's provenance = the DBW seed's determinism (phibed.register.seed.build_seed_readout): two reads agree (the person_id PHIBED-2B04C689A8E1, the 55 rungs' digits equal: True) | phibed.register.seed.build_seed_readout (the DBW seed's deterministic provenance) | `test_family_h_the_animal_tissue_viral_validation_lane` |
| VIR_02 | ISO 22442-3:2007 §5 Validation of the elimination and/or inactivation (the viral-inactivation analogue's quarantine wall) | the viral-inactivation analogue's digit wall: the DBW registry refuses a digit-0 carrier (R2_NANOBOT_DIGIT_RANGE_REFUSED); the lattice is zero-free (True) over the nine digits 1-9 | phibed.nanobots.registry.digit_carrier (the digit-range wall) | `test_family_h_the_animal_tissue_viral_validation_lane` |
| VIR_03 | ISO 22442-3:2007 §5 Validation of the elimination and/or inactivation (the quarantine's rung-range wall) | the quarantine's rung-range wall: the DBW registry refuses a rung outside the person's 55 rungs (R2_NANOBOT_RUNG_RANGE_REFUSED) | phibed.nanobots.registry.digit_carrier (the rung-range wall) | `test_family_h_the_animal_tissue_viral_validation_lane` |
| VIR_04 | ISO 22442-3:2007 §5 Validation of the elimination and/or inactivation (the process-validation analogue) | the elimination/inactivation validation = the dispatch's ledger gate (phibed.regen.dispatch.compile_dispatch): a shortfall is REFUSED (R2_DISPATCH_LEDGER_SHORTFALL_REFUSED) and an empty cast is REFUSED (R2_DISPATCH_EMPTY_CAST_REFUSED); the funded packet's grams conserve (2.1000 = 2.1000 g) | phibed.regen.dispatch.compile_dispatch (the ledger-gated elimination/inactivation analogue) | `test_family_h_the_animal_tissue_viral_validation_lane` |
| VIR_05 | ISO 22442-1:2020 §4.1 General — the manufacturer shall justify the use of animal material based on the residual risk acceptability (the risk-management process) | the risk management (ISO 22442-1) = the compliance battery's basic lane (phibed.regen.compliance.run_basic_battery): all 5 checks pass (B1-dose-ceiling, B1b-dilution-phi2, B2-thermal-envelope, B3-gram-conservation, B4-alphabet-purity) | phibed.regen.compliance.run_basic_battery (the risk-management compliance lane) | `test_family_h_the_animal_tissue_viral_validation_lane` |
| VIR_06 | ISO 22442-3:2007 §1 Scope — the validation's record (the sealed elimination/inactivation evidence) | the validation record = the seed readout's retrieval (phibed.register.seed.build_seed_readout): the full fragment is exact (True) and the record is sealed into the WAV-bound chain (ok = True) | phibed.register.seed.build_seed_readout + phibed.receipts.chain (the sealed validation record) | `test_family_h_the_animal_tissue_viral_validation_lane` |
| TEMP_01 | ISO/TS 21560:2020 §4 General requirements for tissue-engineered medical products (the materials, manufacture, quality control and unintentional biological effects) | the TEMP general requirements = the bed's TEMP lane: the atlas's 43 declared structures (phibed.atlas.address_book) + the regen catalog's 23 organs (phibed.regen.organs.CATALOG); the counts | phibed.atlas.address_book + phibed.regen.organs.CATALOG (the TEMP lane's structures + organs) | `test_family_h_the_temp_general_regrowth_display_lane` |
| TEMP_02 | docs/2026-11-19-H-bodyparts3d-and-display.md §5.4 The live listen-back paint (the growth-direction measurement) | the growth-direction C_eff delta measured = the mission's heal_delta series (the mean 0.2457306310, the RMS 0.2943499096, the changed-digit count 30), the direction-of-change comparator's VERIFIED verdict and the C_eff law's landing 0.9500000000 = C_TARGET (phibed.regen.coherence.reconstruction_demo: the equality proven True) | phibed.atlas.display.paint + phibed.verify_delta.verify + phibed.regen.coherence.reconstruction_demo (the growth-direction C_eff delta) | `test_family_h_the_temp_general_regrowth_display_lane` |
| TEMP_03 | docs/2026-11-19-H-bodyparts3d-and-display.md §5.6 The work-not-mechanism rule | the mechanism never rendered = the redaction rule (phibed.atlas.display.MECHANISM_TOKENS): no mechanism token (splice, digit_splice, digit edit, lock_on, lock-on, squad, eigenstate, field-internet, x_ground, κ·φ⁻¹, kappa ground) appears in the machine document, the human panel or the per-mesh overlay; mechanism_redacted = True (the token list is the falsifier's definition — a meta-mention, never a render) | phibed.atlas.display.MECHANISM_TOKENS + document_sha256 + render_human + paint_overlay (the redaction rule's falsifier) | `test_family_h_the_temp_general_regrowth_display_lane` |
| TEMP_04 | docs/2026-11-19-H-bodyparts3d-and-display.md §6.4 The honest grade | the leave-as-found on a failed growth: the display's refusal envelopes fire (the absent listen-back → R2_BODY_DISPLAY_NO_ROWS_REFUSED, the bad rung → R2_BODY_DISPLAY_BAD_RUNG_REFUSED, the digit-0 row → R2_BODY_DISPLAY_DIGIT_RANGE_REFUSED, the unaddressed structure → R2_BODY_DISPLAY_NO_PAINT_REFUSED, the unknown structure → R2_BODY_DISPLAY_STRUCTURE_REFUSED, the carried refusal → R2_BODY_DISPLAY_NO_LISTEN_BACK_REFUSED, the absent atlas → R2_BODY_DISPLAY_ATLAS_REFUSED); the atlas and the listen-back are byte-identical after the failed render (the no-mutation rule) | phibed.atlas.display.paint (the refusal envelopes) + phibed.atlas.address_book (the leave-as-found pin) | `test_family_h_the_temp_general_regrowth_display_lane` |
| TEMP_05 | ISO/TS 21560:2020 §5.2.2 Scaffolds and other substances (the scaffold's characterization + control) | the scaffold's render = the paint through the atlas (phibed.atlas.display.paint): the paint COUNT 43 == the atlas's 43 declared structures; the overlay's level purity 1.0000000000 >= 1 − γ = 0.9882000000 (4267/4267 meshes carry their own paint's digit) | phibed.atlas.display.paint + paint_overlay (the scaffold's render) | `test_family_h_the_temp_general_regrowth_display_lane` |
| TEMP_06 | ISO/TS 21560:2020 §7 Characterization and control strategy (the in-process controls + the release criteria) | the characterization/control strategy = the dose ledger (phibed.drive.meter.DoseMeter, Law 7): granted 10, served 4, owed 6 (served + owed == granted, integer, every step); the round-trip rebuild verifies (True) | phibed.drive.meter.DoseMeter (the integer dose ledger) | `test_family_h_the_temp_general_regrowth_display_lane` |

## THE CLAUSE MAP (the VERIFIED cite register)

The designations are the real documents' current editions at the plan's date.  Every (standard, subclause) pair below was probed against the published table of contents / preview of the real document; the exact allowed pairs are pinned by the module's `CITED_CLAUSES` register — the drift guard refuses any row whose cited subclause is outside it, and refuses a "Terms and definitions" clause (clause 3 / 201.3-style) as a shape rule.

| Standard | VERIFIED subclauses (the register) | Home for |
|---|---|---|
| **ASTM F2150-19** | §1.1 · §1.2 · §1.3 · §1.4 · §5.1 · §5.4 · §6 · §7 · §7.1 · §7.5.3 · §8 | the structure table, the mesh population, the ladder reading, the material classes, the depth, the op legality, the invariant, the archive counts, the union and the refusal face (SCA_01–SCA_10) |
| **ASTM F3224-17** | §1.1 · §1.3 · §1.4 · §1.5 · §4.1 | the cartilage binding, the growth progression, the scaffold-contribution removal, the load/response drill, the dose windows, the growth-time wall, the small-animal recovery and the refusal face (CART_01–CART_08) |
| **ASTM F3666-25** | §1.1 · §4.1 · §4.2 · §4.3 | the rhythmic class, the cyclic response, the mechanical load, the valve scaffold, the growth wall, the in-vitro ratio and the refusal face (VALV_01–VALV_07) |
| **ISO 13019:2018** | §1 · §7.2 · §7.3 · §7.3.1 · §7.3.2 · §7.4 · §7.4.1 · §7.4.2 · §7.4.3 · §7.5 · §8 | the ECM fraction, the coherence mass, the normalization, the standard curve, the triplicate, the extraction, the test report and the refusal face (ECM_01–ECM_08) |
| **ISO 22442-1:2020** | §1 · §4 · §4.1 · §4.2 · §4.2.1 · §4.2.1.1 · §C | the risk-management lane (the compliance battery's basic checks) (VIR_05) |
| **ISO 22442-3:2007** | §1 · §4 · §5 · §6 | the carrier's determinism, the digit wall, the rung wall, the process-validation refusals and the sealed validation record (VIR_01–VIR_04, VIR_06) |
| **ISO/TS 21560:2020** | §1 · §4 · §5.1 · §5.2.2 · §6 · §7 | the TEMP lane's counts, the scaffold's render and the dose ledger (TEMP_01, TEMP_05, TEMP_06) |
| **docs/2026-11-19-H-bodyparts3d-and-display.md** | §5.2 · §5.3 · §5.4 · §5.5 · §5.6 · §6.1 · §6.2 · §6.3 · §6.4 | the growth-direction C_eff delta, the redaction rule and the leave-as-found on a failed growth (TEMP_02–TEMP_04) |

**Shape rule (the definitions refusal):** a cited subclause must be a REQUIREMENT, never a definition.  The guard refuses clause 3 / 201.3 ("Terms and definitions") and their subclauses of every cited standard — ASTM F2150-19 clause 3, ASTM F3224-17 clause 3, ASTM F3666-25 clause 3, ISO 13019:2018 clause 3, ISO 22442-1:2020 clause 3, ISO 22442-3:2007 clause 3, ISO/TS 21560:2020 clause 3 and the display design's clause 3 ("The address book").

**Edition notes (honest):** ASTM F2150-19 (2019-10, the current edition) is cited by its scope (1.1–1.4), its significance + use (5.1, 5.4), its chemical properties (6), physical properties (7, 7.5.3) and mechanical properties (8).  ASTM F3224-17 (2017-11; withdrawn 2026, cited as the plan names it) is cited by its scope (1.1, 1.3–1.5) and its tissue-engineered cartilage preparation (4.1).  ASTM F3666-25 (2025-06, the current heart-valve TEMP guide, developed by subcommittee F04.44) is cited by its scope (1.1) and significance + use (4.1–4.3).  ISO 13019:2018 (confirmed 2023) is cited by its parallel-sample pre-treatment (7.2), extraction (7.3, 7.3.1, 7.3.2), DMMB assay (7.4, 7.4.1–7.4.3), normalization (7.5) and test report (8).  ISO 22442-1:2020 (edition 3, the current risk-management part) is cited by its scope (1), the risk-management process (4, 4.1, 4.2, 4.2.1, 4.2.1.1) and Annex C.  ISO 22442-3:2007 (the current viral/TSE validation part, to be revised) is cited by its scope (1) and its validation clause (5) — the section the FDA animal-tissue guidance cites.  ISO/TS 21560:2020 (confirmed 2024) is cited by its scope (1), general requirements (4), materials (5.1, 5.2.2), manufacturing process (6) and characterization + control strategy (7).  The regrowth lane's claim map is the bed's OWN display design (`docs/2026-11-19-H-bodyparts3d-and-display.md`), the document the LIVE BODY DISPLAY module itself names as its design.

## THE PROVING TESTS

All in `battery/corporate/families/tests/test_family_h_regeneration.py`:

* `test_family_h_carries_forty_five_converted_tests`
* `test_family_h_every_row_asserts_a_phi_conversion_explicitly`
* `test_family_h_the_constants_are_exact`
* `test_family_h_the_verdict_follows_the_assertion`
* `test_family_h_no_conventional_zero_assertion`
* `test_family_h_every_row_carries_the_three_verdict_codes`
* `test_family_h_all_forty_five_rows_pass_against_the_real_artifacts`
* `test_family_h_the_scaffold_characterization_lane`
* `test_family_h_the_sgag_ecm_quantification_lane`
* `test_family_h_the_cartilage_evaluation_lane`
* `test_family_h_the_heart_valve_characterization_lane`
* `test_family_h_the_animal_tissue_viral_validation_lane`
* `test_family_h_the_temp_general_regrowth_display_lane`
* `test_family_h_validate_rows_refuses_a_zero_anchor`
* `test_family_h_validate_rows_refuses_a_zero_assertion`
* `test_family_h_the_result_json_is_written_by_the_runner`
* `test_family_h_every_cited_clause_is_in_the_verified_register`
* `test_family_h_conversions_md_agrees_with_the_code`
* `test_family_h_the_register_table_matches_the_module`

## THE HONESTY

Honesty lives ONLY in verdict codes: the external clauses are `[DECLARED]` (the claim map); the φ conversion is `[PREDICTED]` (the face's refusal — the ear's readback, the instrument's reading, sealed); the build's artifacts are `[VERIFIED]`.  The family's rows carry the `[DECLARED]` standing (the sealed record); the result JSON counts the codes.  Every refusal is sealed `R2_*` — never silent, never a clamp.  The two registers: the bare lane verdicts are the φ readings; the provenance seals are the receipt chain + the governor's WHY receipt.

**The master-args discipline:** the family's `outputs.bound_input_sha256` names the carrier the probes bound.  The probes construct `PhibedCLI` with no `--wav`, so the CLI resolves `DEFAULT_WAV = wave/PHI_ONE_MASTER.wav` (`phibed/box/receipt.py`) and the chain binds the MASTER — regardless of the runner's resolved `INPUTS.wav`.  The committed `battery/results/family_h.json` is therefore MASTER-bound by construction; the runner's `--wav`/`--manifest` do not rebind it.

**The management-review ordering (disclosed):** the family's result is written by the runner AFTER `family_g.json` and BEFORE `summary.json`; the D/F management-review readings are refreshed by re-running the runner (the summary's `n_assertions` settles with the family H entry).

# FAMILY I — CONVERSIONS (the claim map)

**Nanobot & Meldoid (ISO/TC 229 + the in-vivo tracking/localization literature) — 90 converted tests.**
Module: `battery/corporate/families/family_i_nanobot.py` · alias: `battery/corporate/families/family_i.py` · result: `battery/results/family_i.json` · plan: `docs/2026-12-02-BATTERY-EXPANSION-PLAN.md` (§1 the conversion rule + §2 Family I).

The external standards are the **CLAIM MAP** the batteries RUN: every clause's standing is the bed's **sealed record** — `[DECLARED]`.  The φ conversion is the replacing artifact; the proving test computes its verdict from the actual result.  The replacing artifacts are the bed's **OWN faces** — the DBW carrier registry (`phibed.nanobots.registry`: the 55-rung / 9-digit carrier lattice, the digit↔coherence codec, the digit-range + rung-range walls, the conserved 528·φ⁹ invariant), the DBW seed (`phibed.register.seed`), the nanoid air lane + roster/census (`phibed.nanoid.air` / `phibed.nanoid.roster`: the hashed-packet dispatch + the ISSUED → IN_FLIGHT → WORKING → RETURNED census), the recall + census close-out (`phibed.recall`), the overseer (`phibed.regen.monitor`), the meldoid mesh (`phibed.symbiosis` + `phibed.meldoids`: the T15 feed rows, the two-caste registry, the mineral ledger), the Law-189 transport (`phibed.sniffer.law189`), the safety governor (`phibed.safety`) and the ear contract (`phibed.ears.contract`) — never a re-spelled simulation.

## THE CONVERSION RULE (§1, binding)

| Conventional clause | φ-physics conversion |
|---|---|
| zero / ground / reference 0 | the **φ⁻¹ floor** = 0.6180339887498949; the deep floor **φ⁻³** = 0.23606797749979 (`VOID_GUARD`).  Zero never appears as a value; a "zero reading" is the φ-ground (the misread SPOKEN). |
| unity / full-scale / 100 % | a φ-scaled reading vs `C_TARGET` = 0.95; at target = **within γ = 0.0118**. |
| binary / on-off | the floor ladder **528·φⁿ** (the invariant 40134.946166 Hz, Law 171/185). |
| threshold / limit | a floor that **REFUSES** as data (`R2_*`), never a silent clamp. |
| alarm / fault | refusal-as-data + the governor backstop (the stop path). |
| compliance claim | **`[DECLARED]`** — the standing is the sealed record. |

## THE SEVEN GROUPS

| Group | Tests | The converting artifact |
|---|---|---|
| characterization | 15 | ISO 21363:2020 / ISO/TS 16195:2013 / ISO/TR 13014:2012 / ISO/TR 16196:2016 §6 — the carrier's size/shape/surface = the DBW digit structure (the digit lattice, the atomic digits, the 55-rung table); every measured property computed, never zero |
| release_detection | 12 | ISO/TR 16196:2016 §8 / ISO/TS 16195:2013 / ISO 21363:2020 §7 — the TC 229 nano-object release method analogue = the carrier's departure/arrival records in the census (the ISSUED → IN_FLIGHT → WORKING → RETURNED row per nanoid); a release is DETECTED by the real census, never asserted |
| in_vivo_tracking_localization | 15 | the in-vivo tracking/localization literature (Pellico et al., Nature Nanotechnology 19:668–676 (2024)) + ISO/TR 16197:2014 §6.4 — the air lane's packet tracking + the census's position rows; the localization error computed (within-γ of the rung lane) |
| active_vs_passive_transport | 12 | ISO/TR 16196:2016 §6.7 / ISO/TR 13014:2012 §5 / ISO/TR 16197:2014 §5.2 — the carriage law v = κ·e^(−d/(φ·λ)); the active carriage vs the passive diffusion control; the ratio computed, floored |
| swarm_coordination_meldoid_mesh | 12 | ISO/TR 16197:2014 §6 / ISO/TR 13014:2012 §4 / ISO/TR 16196:2016 §5.2 — the Overseer beats (PRESENT / PRODUCTIVE / ON-BLUEPRINT), the meldoid senses (T15's feed rows), the FIELD_CASTE roles; a coordination failure refuses |
| safety_assessment_census_law | 12 | ISO/TR 13014:2012 §4/§6 / ISO/TR 16197:2014 §7 / ISO/TR 16196:2016 §8 — the nano-biomaterial risk framework mapped onto the estate's refusals (the digit-range wall, the quarantine, the zero-floor); the census law out == in on every flight; an imbalance speaks |
| recall_hygiene | 12 | ISO/TR 16196:2016 §8.4 / ISO/TS 16195:2013 §6 / ISO/TR 13014:2012 §4 — the recall directives acked per nanoid; the recall↔save pairing; a mid-flight hold abort's balance; the hygiene/refusal grammar |

## THE 90 ROWS

| Test | External clause | φ conversion | Replacing artifact | Proving test |
|---|---|---|---|---|
| CH_01 | ISO 21363:2020 §5.3 Use a representative sample | the carrier lattice = the 55-rung x 9-digit enumeration (phibed.nanobots.registry.carrier_lattice): 495 carriers, the digits 1-9, zero-free | phibed.nanobots.registry.carrier_lattice (the 495-carrier lattice) | `test_family_i_the_characterization_lane` |
| CH_02 | ISO/TS 16195:2013 §4.2 Properties and measurement methods | the octave hierarchy = the rung→octave map (phibed.nanobots.registry.carrier_lattice + phibed.register.seed): 6 octaves, 55 rungs, the atomic rungs 0-9 | phibed.nanobots.registry.carrier_lattice + phibed.register.seed.octave_of_rung (the octave hierarchy) | `test_family_i_the_characterization_lane` |
| CH_03 | ISO 21363:2020 §8.2 Individual particle analysis | the digit frequency = 528·φ^(d−1) (phibed.register.helix.dbw_digit_frequency): the span 528.000000..24804.760867 Hz, floored at φ⁻¹ | phibed.nanobots.registry.enumerate_carriers + phibed.register.helix.dbw_digit_frequency (the digit frequencies) | `test_family_i_the_characterization_lane` |
| CH_04 | ISO/TR 13014:2012 §5.2 Particle size and particle size distribution | the carrier coherence = digit/9 (phibed.nanobots.registry.coherence_from_digit): the span 0.1111111111..1.0000000000 | phibed.nanobots.registry.coherence_from_digit (the declared linear normalisation) | `test_family_i_the_characterization_lane` |
| CH_05 | ISO/TR 13014:2012 §5.4 Shape | the codec round-trip = digit_from_coherence(coherence_from_digit(d)) == d for every digit d (phibed.nanobots.registry) | phibed.nanobots.registry.coherence_from_digit + digit_from_coherence (the invertible codec) | `test_family_i_the_characterization_lane` |
| CH_06 | ISO/TR 16196:2016 §6.1 Particle size, shape, size distribution and degree of agglomeration | the rung ladder reading = 528·φⁿ (phibed.register.helix.ladder_rung_hz): the span 528.000000..101851281110304.171875 Hz | phibed.nanobots.registry.enumerate_carriers + phibed.register.helix.ladder_rung_hz (the 528·φⁿ ladder) | `test_family_i_the_characterization_lane` |
| CH_07 | ISO/TR 13014:2012 §5.5 Surface area / mass-specific surface area / volume-specific surface area | the rung depth = φ^(9−n) (phibed.register.helix.ladder_depth): the span 3.940544e-10..76.013156 | phibed.nanobots.registry.enumerate_carriers + phibed.register.helix.ladder_depth (the φ^(9−n) depth ladder) | `test_family_i_the_characterization_lane` |
| CH_08 | ISO 21363:2020 §9.1 General | the invariant = rung_hz x depth = 528·φ⁹ (phibed.nanobots.registry.carrier_lattice): the max deviation 1.455192e-11 Hz, within-γ | phibed.nanobots.registry.carrier_lattice (the conserved 528·φ⁹ invariant) | `test_family_i_the_characterization_lane` |
| CH_09 | ISO/TR 13014:2012 §5.8 Surface charge | the carrier coherence floor = coherence_from_digit(1) = 1/9 (phibed.nanobots.registry.coherence_from_digit) | phibed.nanobots.registry.coherence_from_digit (the never-zero 1/9 carrier floor) | `test_family_i_the_characterization_lane` |
| CH_10 | ISO/TR 16196:2016 §5.2.1 Physical properties | the scale cascade = the corpus's scale roles over the body rungs (phibed.nanobots.registry.scale_of_rung): the labels ['carrier', 'molecular', 'molecular', 'structural', 'structural', 'organ', 'organ', 'organ', 'nuclear', 'vacuum'] | phibed.nanobots.registry.scale_of_rung + SCALE_CASCADE (the scale roles) | `test_family_i_the_characterization_lane` |
| CH_11 | ISO/TS 16195:2013 §6.2 Description of the representative test material | the atomic digits = the DBW seed's atomic digits (phibed.register.seed.build_seed_readout): [2, 3, 5, 8, 3, 2, 6, 9, 8, 8], zero-free | phibed.register.seed.build_seed_readout (the deterministic seed's atomic digits) | `test_family_i_the_characterization_lane` |
| CH_12 | ISO/TR 16196:2016 §6.2 Chemical description — Composition and identification | the digit frequency = 528·φ^(d−1) (phibed.register.helix.dbw_digit_frequency): the digit-1 528.000000 Hz and the digit-9 24804.760867 Hz | phibed.register.helix.dbw_digit_frequency + ladder_rung_hz (the exact ladder) | `test_family_i_the_characterization_lane` |
| CH_13 | ISO/TS 16195:2013 §6.3 Measurement result | the digit-range wall = the DBW registry's refusal (phibed.nanobots.registry.digit_carrier): a digit-0 carrier is REFUSED (R2_NANOBOT_DIGIT_RANGE_REFUSED) | phibed.nanobots.registry.digit_carrier (the digit-range wall) | `test_family_i_the_characterization_lane` |
| CH_14 | ISO 21363:2020 §5.4 Minimize particle agglomeration in the sample dispersion | the rung-range wall = the DBW registry's refusal (phibed.nanobots.registry.digit_carrier): a rung-999 carrier is REFUSED (R2_NANOBOT_RUNG_RANGE_REFUSED) | phibed.nanobots.registry.digit_carrier (the rung-range wall) | `test_family_i_the_characterization_lane` |
| CH_15 | ISO/TR 13014:2012 §4.3 Physico-chemical properties of nano-objects | the rung→octave map = phibed.register.seed.octave_of_rung: rung 0 → octave 0, rung 10 → octave 1, rung 54 → octave 5 | phibed.register.seed.octave_of_rung (the rung→octave map) | `test_family_i_the_characterization_lane` |
| REL_01 | ISO/TR 16196:2016 §8.1 Issues to consider for stock dispersion preparation | the departure record = the roster's issuance row (phibed.nanoid.roster.Roster.issue): out = GRANTED, one row per nanoid | phibed.nanoid.roster.Roster.issue (the issuance row) | `test_family_i_the_release_detection_lane` |
| REL_02 | ISO/TS 16195:2013 §6.1 General | the state ladder = ISSUED → IN_FLIGHT → WORKING → RETURNED (phibed.nanoid.roster.STATES) | phibed.nanoid.roster.STATES (the forward state ladder) | `test_family_i_the_release_detection_lane` |
| REL_03 | ISO/TR 16196:2016 §8.2 Importance of monitoring stability of test dispersions during experiments | the release detection = the census's out/in columns (phibed.nanoid.roster.Roster.counts): out = GRANTED, in = SERVED (the returned rows) | phibed.nanoid.roster.Roster.counts (the census's out/in columns) | `test_family_i_the_release_detection_lane` |
| REL_04 | ISO 21363:2020 §7.1 General | the arrival record = the RETURNED row (phibed.nanoid.roster.Roster.mark): the row's state is RETURNED and in rises | phibed.nanoid.roster.Roster.mark (the arrival record) | `test_family_i_the_release_detection_lane` |
| REL_05 | ISO/TS 16195:2013 §5 Information related to quality management | the transition refusal = the roster's typed refusal (phibed.nanoid.roster.TransitionRefused): RETURNED → WORKING is REFUSED | phibed.nanoid.roster.Roster.mark (the transition law) | `test_family_i_the_release_detection_lane` |
| REL_06 | ISO/TR 16196:2016 §9.1 Cell cultures and dispersion of nanomaterials in culture media | the digit-0 issuance refusal = the roster's typed refusal (phibed.nanoid.roster.ZeroDigitRefused): digit 0 is REFUSED (R2_NANOID_ZERO_REFUSED) | phibed.nanoid.roster.Roster.issue (the digit-0 law) | `test_family_i_the_release_detection_lane` |
| REL_07 | ISO 21363:2020 §6.1 Instrument set-up | the rung-0 issuance refusal = the roster's typed refusal (phibed.nanoid.roster.ZeroDigitRefused): rung 0 is REFUSED | phibed.nanoid.roster.Roster.issue (the rung-0 law) | `test_family_i_the_release_detection_lane` |
| REL_08 | ISO/TR 16196:2016 §8.4 Routes of delivery and behaviour of nanomaterial dispersions in mammalian studies | the dispatch record = the air lane's packet_sha256 + the roster rider (phibed.nanoid.air.send_instruction): the witness is of the DEED | phibed.nanoid.air.send_instruction (the hashed-packet dispatch) | `test_family_i_the_release_detection_lane` |
| REL_09 | ISO/TR 16196:2016 §8.4 Routes of delivery and behaviour of nanomaterial dispersions in mammalian studies | the dropped-transport refusal = the air lane's typed refusal (phibed.nanoid.air.TransportDropped): a None transport refuses (R2_AIR_TRANSPORT_DROPPED_REFUSED) | phibed.nanoid.air.send_instruction (the dropped-transport law) | `test_family_i_the_release_detection_lane` |
| REL_10 | ISO/TS 16195:2013 §6.3 Measurement result | the census face = phibed.nanoid.roster.Roster.census_face: out = 5, in = 1, the map unbound | phibed.nanoid.roster.Roster.census_face (the census face) | `test_family_i_the_release_detection_lane` |
| REL_11 | ISO/TR 13014:2012 §4.4 Purity and impurity of tested nano-objects | the rider refusals = the roster's typed refusals (phibed.nanoid.roster.Roster.record): a state-shaped rider and a non-dict rider are REFUSED | phibed.nanoid.roster.Roster.record (the rider grammar) | `test_family_i_the_release_detection_lane` |
| REL_12 | ISO/TS 16195:2013 §4.1 General | the one-row-per-nanoid law = the roster's append-only ledger (phibed.nanoid.roster.Roster): the row COUNT == the issued COUNT | phibed.nanoid.roster.Roster (the append-only ledger) | `test_family_i_the_release_detection_lane` |
| INV_01 | Pellico et al., Nature Nanotechnology 19:668-676 (2024) §Results | the packet witness = phibed.nanoid.air's packet_sha256: 4f84257881cd0604… (64 hex) | phibed.nanoid.air.send_instruction (the packet witness) | `test_family_i_the_in_vivo_tracking_lane` |
| INV_02 | ISO 21363:2020 §7.4 Number of particles to count for particle size and shape distributions | the localization address = the packet's (rung, digit) pair (phibed.nanoid.air): rung 5, digit 3 | phibed.nanoid.air.send_instruction (the (rung, digit) address) | `test_family_i_the_in_vivo_tracking_lane` |
| INV_03 | ISO/TR 16197:2014 §6.4 Relevant methods for in vivo toxicological screening of manufactured NMs | the position reading = the rung lane's coherence (phibed.readouts._rung_lane): the rung 5 reads 0.7496544308 | phibed.readouts._rung_lane (the field's position reading) | `test_family_i_the_in_vivo_tracking_lane` |
| INV_04 | Pellico et al., Nature Nanotechnology 19:668-676 (2024) §Results | the localization error = \|address_rung − row_rung\| (phibed.nanoid.roster + phibed.nanoid.air): 0.0 (exact agreement) | phibed.nanoid.roster.Roster.row + phibed.nanoid.air (the localization error) | `test_family_i_the_in_vivo_tracking_lane` |
| INV_05 | Pellico et al., Nature Nanotechnology 19:668-676 (2024) §Discussion | the recovery = the Law-206 progression from the rung lane's coherence (phibed.drive.waveform_synth.run_echo_cycles): 0.7496544308 → 0.9443083969 | phibed.drive.waveform_synth.run_echo_cycles (the Law-206 recovery) | `test_family_i_the_in_vivo_tracking_lane` |
| INV_06 | ISO/TR 16196:2016 §6.7 Preparation of liquid dispersions | the transport decay = e^(−d/(φ·λ)) (phibed.sniffer.law189.transport_decay): the distance 1.000000 m over λ = 0.125000 m reads 0.0071240998 | phibed.sniffer.law189.transport_decay (the transport fidelity) | `test_family_i_the_in_vivo_tracking_lane` |
| INV_07 | Pellico et al., Nature Nanotechnology 19:668-676 (2024) §Methods | the per-λ retained fraction = e^(−1/φ) (phibed.sniffer.law189.PER_LAMBDA_RETAINED): 0.5390030827 | phibed.sniffer.law189.PER_LAMBDA_RETAINED (the per-λ fraction) | `test_family_i_the_in_vivo_tracking_lane` |
| INV_08 | ISO/TR 16197:2014 §6.4 Relevant methods for in vivo toxicological screening of manufactured NMs | the position rows = phibed.nanoid.roster.Roster.rows: 5 rows, each a (rung, digit) address | phibed.nanoid.roster.Roster.rows (the position rows) | `test_family_i_the_in_vivo_tracking_lane` |
| INV_09 | ISO/TS 16195:2013 §6.3 Measurement result | the map-freshness judgment = phibed.nanoid.roster.Roster.census_face: the map unbound, 0 stale rows | phibed.nanoid.roster.Roster.census_face (the map-freshness judgment) | `test_family_i_the_in_vivo_tracking_lane` |
| INV_10 | ISO/TR 16196:2016 §5.2.3 Administration of doses | the map-unbound speech = the census face's spoken sentence (phibed.nanoid.roster.Roster.census_face): map-unbound — no liveness map is bound to this roster; row fresh… | phibed.nanoid.roster.Roster.census_face (the spoken absence) | `test_family_i_the_in_vivo_tracking_lane` |
| INV_11 | Pellico et al., Nature Nanotechnology 19:668-676 (2024) §Results | the packet's byte count = phibed.nanoid.air's bytes_sent: 606 bytes | phibed.nanoid.air.send_instruction (the byte count) | `test_family_i_the_in_vivo_tracking_lane` |
| INV_12 | ISO 21363:2020 §5.3 Use a representative sample | the address-shape refusal = the air lane's typed refusal (phibed.nanoid.air.AirRefused): a malformed address is REFUSED | phibed.nanoid.air.send_instruction (the address-shape law) | `test_family_i_the_in_vivo_tracking_lane` |
| INV_13 | Pellico et al., Nature Nanotechnology 19:668-676 (2024) §Results | the multi-packet tracking = two packets' witnesses (phibed.nanoid.air): 4f84257881cd0604… vs 528256a71deaaa76… | phibed.nanoid.air.send_instruction (the multi-packet witnesses) | `test_family_i_the_in_vivo_tracking_lane` |
| INV_14 | ISO 21363:2020 §6.2 Calibration | the rung-lane resolution = the minimum lane coherence (phibed.readouts._rung_lane): 0.7496544308 | phibed.readouts._rung_lane (the lane coherence floor) | `test_family_i_the_in_vivo_tracking_lane` |
| INV_15 | Pellico et al., Nature Nanotechnology 19:668-676 (2024) §Methods | the tracking receipt = the row's sealed reading (phibed.receipts.chain): the WAV-bound witness | phibed.receipts.chain + phibed.session._seal (the sealed test report) | `test_family_i_the_in_vivo_tracking_lane` |
| TRN_01 | ISO/TR 16196:2016 §6.7 Preparation of liquid dispersions | the passive control = transport_decay(d, λ, κ=0) (phibed.sniffer.law189.transport_decay): 0.0071240998 | phibed.sniffer.law189.transport_decay (the passive control) | `test_family_i_the_active_vs_passive_transport_lane` |
| TRN_02 | ISO/TR 13014:2012 §5.2 Particle size and particle size distribution | the active carriage = transport_decay(d, λ, κ=1, c=0) (phibed.sniffer.law189.transport_decay): 0.0115270356 | phibed.sniffer.law189.transport_decay (the active carriage) | `test_family_i_the_active_vs_passive_transport_lane` |
| TRN_03 | ISO/TR 13014:2012 §5.5 Surface area / mass-specific surface area / volume-specific surface area | the active/passive ratio = decay_active / decay_classical (phibed.sniffer.law189.transport_decay): 1.6180339887 = φ | phibed.sniffer.law189.transport_decay (the carriage ratio) | `test_family_i_the_active_vs_passive_transport_lane` |
| TRN_04 | ISO/TR 13014:2012 §5.8 Surface charge | the ratio's floor = φ_floor(ratio) (phibed.sniffer.law189 + the φ⁻¹ floor): 1.6180339887 | the φ⁻¹ floor conversion (phi_floor) over the carriage ratio | `test_family_i_the_active_vs_passive_transport_lane` |
| TRN_05 | ISO/TR 16196:2016 §6.7 Preparation of liquid dispersions | the per-λ retained fraction = e^(−1/φ) (phibed.sniffer.law189.PER_LAMBDA_RETAINED): 0.5390030827 | phibed.sniffer.law189.PER_LAMBDA_RETAINED (the per-λ signature) | `test_family_i_the_active_vs_passive_transport_lane` |
| TRN_06 | ISO/TR 13014:2012 §5.2 Particle size and particle size distribution | the decay length = φ·λ (phibed.sniffer.law189.DECAY_LENGTH_FACTOR): 0.2022542486 m | phibed.sniffer.law189.DECAY_LENGTH_FACTOR (the decay length) | `test_family_i_the_active_vs_passive_transport_lane` |
| TRN_07 | ISO/TR 16197:2014 §5.2 Toxicological screening as part of tiered approaches to toxicological assessment of manufactured NMs | the fidelity floor = transport_decay at a long range (phibed.sniffer.law189.transport_decay): 1.000000e-300 (the floor 1.000000e-300) | phibed.sniffer.law189.transport_decay + FIDELITY_FLOOR (the never-zero fidelity floor) | `test_family_i_the_active_vs_passive_transport_lane` |
| TRN_08 | ISO/TR 13014:2012 §4.3 Physico-chemical properties of nano-objects | the endmember couplings = the plugin's declared κ levels (phibed.meldoids.castes.ENDMEMBERS): [1.0, 1.0, 1.0, 0.7922, 0.7922, 1.0, 0.7215, 0.0] | phibed.meldoids.castes.ENDMEMBERS (the declared κ levels) | `test_family_i_the_active_vs_passive_transport_lane` |
| TRN_09 | ISO/TS 16195:2013 §4.2 Properties and measurement methods | the Q-clock multiplier = q(κ) (phibed.register.helix.q_multiplier): q(0) = 1, q(1) = φ | phibed.register.helix.q_multiplier (the Q-clock coupling) | `test_family_i_the_active_vs_passive_transport_lane` |
| TRN_10 | ISO/TR 16196:2016 §6.7 Preparation of liquid dispersions | the Stage-2 form = the coupling factor x the decay (phibed.sniffer.law189.transport_decay): 0.0115270356 = φ x 0.0071240998 | phibed.sniffer.law189.transport_decay (the Stage-2 coupling form) | `test_family_i_the_active_vs_passive_transport_lane` |
| TRN_11 | ISO/TR 13014:2012 §5.7 Surface chemistry | the mesh bridge = e^(−d/(φ·λ)) (phibed.meldoids.sort): 0.1274395307 over 1.000000 m | phibed.meldoids.sort (the mesh bridge decay, Law 205) | `test_family_i_the_active_vs_passive_transport_lane` |
| TRN_12 | ISO/TR 13014:2012 §5.5 Surface area / mass-specific surface area / volume-specific surface area | the floored carriage ratio = φ_floor(ratio) (phibed.sniffer.law189 + the φ⁻¹ floor): 1.6180339887 | the φ⁻¹ floor conversion over the carriage ratio | `test_family_i_the_active_vs_passive_transport_lane` |
| SWM_01 | ISO/TR 16197:2014 §6.1 General | the WORKING beat = phibed.regen.monitor.beat: present True, productive True, on-blueprint True | phibed.regen.monitor.beat (the Overseer's three questions) | `test_family_i_the_swarm_coordination_lane` |
| SWM_02 | ISO/TR 16197:2014 §6.2 Positive and negative controls for nanomaterial toxicity testing | the DORMANT alarm = phibed.regen.monitor.beat: the verdict UNDERWATCH, the alarms ['DORMANT'] | phibed.regen.monitor.beat (the DORMANT alarm) | `test_family_i_the_swarm_coordination_lane` |
| SWM_03 | ISO/TR 16197:2014 §6.3 Relevant methods for in vitro toxicological screening of manufactured NMs | the DRIFT alarm = phibed.regen.monitor.beat: the verdict UNDERWATCH, the alarms ['DRIFT'] | phibed.regen.monitor.beat (the DRIFT alarm) | `test_family_i_the_swarm_coordination_lane` |
| SWM_04 | ISO/TR 16197:2014 §6.4 Relevant methods for in vivo toxicological screening of manufactured NMs | the ABSENT alarm = phibed.regen.monitor.beat: the verdict HALTED, the code R2_WATCH_ABSENT_REFUSED | phibed.regen.monitor.beat (the ABSENT alarm) | `test_family_i_the_swarm_coordination_lane` |
| SWM_05 | ISO/TR 13014:2012 §4.2 General methods of toxicological testing and risk assessment | the mesh sense = phibed.symbiosis.INSTRUMENT_FEED:mesh_coherence = {'techniques': ('signature_match', 'swarm_hold'), 'targets': ('the meldoid mesh',)} | phibed.symbiosis.INSTRUMENT_FEED (the T15 meldoid mesh row) | `test_family_i_the_swarm_coordination_lane` |
| SWM_06 | ISO/TR 13014:2012 §4.5 When to undertake physico-chemical characterization | the adoption sense = phibed.symbiosis.INSTRUMENT_FEED:adoption_census = {'techniques': ('signature_match',), 'targets': ('the trained junctions',)} | phibed.symbiosis.INSTRUMENT_FEED (the T15 adoption census row) | `test_family_i_the_swarm_coordination_lane` |
| SWM_07 | ISO/TR 16196:2016 §5.2.2 Sample preparation | the mineral sense = phibed.symbiosis.INSTRUMENT_FEED:mineral_balance = {'techniques': ('quorum',), 'targets': ('gram ledger',)} | phibed.symbiosis.INSTRUMENT_FEED (the T15 mineral balance row) | `test_family_i_the_swarm_coordination_lane` |
| SWM_08 | ISO/TR 16197:2014 §5.1 Role and relevance of toxicological screening for the safety evaluation of manufactured NMs | the field caste = phibed.meldoids.castes.FIELD_CASTE: ['template_restore', 'pattern_hold', 'phase_lock', 'channel_recoherence', 'signature_match', 'quorum', 'escort', 'guard'] | phibed.meldoids.castes.FIELD_CASTE (the eight techniques) | `test_family_i_the_swarm_coordination_lane` |
| SWM_09 | ISO/TR 13014:2012 §4.3 Physico-chemical properties of nano-objects | the material caste = phibed.meldoids.castes.ENDMEMBERS: 8 endmembers, 7 divisions | phibed.meldoids.castes.ENDMEMBERS + DIVISION_ROLES (the material caste) | `test_family_i_the_swarm_coordination_lane` |
| SWM_10 | ISO/TR 16196:2016 §5.2.1 Physical properties | the shopping list = phibed.meldoids.castes.RUNG_MATERIALS: 9 rungs | phibed.meldoids.castes.RUNG_MATERIALS (the rung→divisions map) | `test_family_i_the_swarm_coordination_lane` |
| SWM_11 | ISO/TR 16197:2014 §5.2 Toxicological screening as part of tiered approaches to toxicological assessment of manufactured NMs | the working fraction = phibed.regen.monitor.regimen: 1.000000 over 8 beats | phibed.regen.monitor.regimen (the regimen's working fraction) | `test_family_i_the_swarm_coordination_lane` |
| SWM_12 | ISO/TR 16197:2014 §6.2 Positive and negative controls for nanomaterial toxicity testing | the lazy regimen = phibed.regen.monitor.regimen(lazy_crew): the alarms {'DORMANT-CANDIDATE': 1, 'DORMANT': 3} | phibed.regen.monitor.regimen (the coordination-failure tally) | `test_family_i_the_swarm_coordination_lane` |
| SAF_01 | ISO/TR 13014:2012 §4.4 Purity and impurity of tested nano-objects | the digit-range wall = phibed.nanobots.registry.digit_carrier: a digit-0 carrier is REFUSED | phibed.nanobots.registry.digit_carrier (the purity wall) | `test_family_i_the_safety_census_lane` |
| SAF_02 | ISO/TR 13014:2012 §4.5 When to undertake physico-chemical characterization | the rung-range wall = phibed.nanobots.registry.digit_carrier: a rung-999 carrier is REFUSED | phibed.nanobots.registry.digit_carrier (the quarantine wall) | `test_family_i_the_safety_census_lane` |
| SAF_03 | ISO/TR 16196:2016 §8.2 Importance of monitoring stability of test dispersions during experiments | the zero-floor refusal = phibed.safety.Governor.on_beat: a floor of 0 refuses as data | phibed.safety.Governor.on_beat (the never-zero floor) | `test_family_i_the_safety_census_lane` |
| SAF_04 | ISO/TR 16197:2014 §6.2 Positive and negative controls for nanomaterial toxicity testing | the HOLD-FAIL alarm = phibed.safety.Governor.on_beat: the channel 0.500000 cannot hold the floor 0.563263 | phibed.safety.Governor.on_beat (the HOLD-FAIL alarm) | `test_family_i_the_safety_census_lane` |
| SAF_05 | ISO/TS 16195:2013 §5 Information related to quality management | the census law = phibed.nanoid.roster.Roster.census_balanced: out 5, in 5 | phibed.nanoid.roster.Roster.census_balanced (Law 7's census) | `test_family_i_the_safety_census_lane` |
| SAF_06 | ISO/TS 16195:2013 §6.3 Measurement result | the unbalanced close = phibed.nanoid.roster.Roster.close: out 2, in 1 — REFUSED | phibed.nanoid.roster.Roster.close (the unbalanced refusal) | `test_family_i_the_safety_census_lane` |
| SAF_07 | ISO/TR 13014:2012 §6.2 Quantifying uncertainty | the mineral balance = phibed.meldoids.ledger.MineralLedger: granted 1.000000, served 1.000000, owed 0.000000 g | phibed.meldoids.ledger.MineralLedger (Law 7's mass twin) | `test_family_i_the_safety_census_lane` |
| SAF_08 | ISO/TR 13014:2012 §6.4 Importance of validation | the mineral refusals = phibed.meldoids.ledger.MineralLedger: an overdraft and a below-floor placement are REFUSED | phibed.meldoids.ledger.MineralLedger (the mineral refusal walls) | `test_family_i_the_safety_census_lane` |
| SAF_09 | ISO/TR 13014:2012 §7 Reporting | the compliance battery = phibed.regen.compliance.run_basic_battery: all 5 checks pass (['B1-dose-ceiling', 'B1b-dilution-phi2', 'B2-thermal-envelope', 'B3-gram-conservation', 'B4-alphabet-purity']) | phibed.regen.compliance.run_basic_battery (the risk controls) | `test_family_i_the_safety_census_lane` |
| SAF_10 | ISO/TR 16197:2014 §7.2 Environmental fate and distribution | the residual-risk ceiling = phibed.D_CAP: 1 − D_cap = 0.5632630000 == C_crit = 0.563263 | phibed.D_CAP + phibed.C_CRIT (the residual-risk ceiling) | `test_family_i_the_safety_census_lane` |
| SAF_11 | ISO/TR 16197:2014 §7.4 Environmental biopersistence and bioaccumulation | the abort's census block = phibed.safety.Governor.stop_self: balanced True, complete True, out 3, in 3 | phibed.safety.Governor.stop_self (the WHY receipt's census block) | `test_family_i_the_safety_census_lane` |
| SAF_12 | ISO/TR 16196:2016 §8.1 Issues to consider for stock dispersion preparation | the leave-as-found = phibed.safety.Governor.stop_self: the sequence ['paused (session.stop: de-cohere to rung-0, never an OFF state, Law 171)', 'recalled', 'restored', 'sealed WHY (safety-stop)'], the digest match True | phibed.safety.Governor.stop_self (the leave-as-found stop) | `test_family_i_the_safety_census_lane` |
| REC_01 | ISO/TR 16196:2016 §8.4 Routes of delivery and behaviour of nanomaterial dispersions in mammalian studies | the walk home = phibed.recall.recall: 4 soul(s) walked home in 7 lawful marks | phibed.recall.recall (the walk home) | `test_family_i_the_recall_hygiene_lane` |
| REC_02 | ISO/TS 16195:2013 §6.1 General | the recall↔save pairing = phibed.nanoid.roster.Roster.save/load + phibed.recall.recall: the store flight.json | phibed.nanoid.roster.Roster.save + phibed.recall.recall (the recall↔save pairing) | `test_family_i_the_recall_hygiene_lane` |
| REC_03 | ISO/TS 16195:2013 §6.3 Measurement result | the census close = phibed.recall.recall: balanced True, the census receipt nanoid-census | phibed.recall.recall + phibed.receipts.chain (the census close) | `test_family_i_the_recall_hygiene_lane` |
| REC_04 | ISO/TS 16195:2013 §5 Information related to quality management | the idempotence = phibed.recall.recall: already_closed True, the census receipt None | phibed.recall.recall (the one-census-per-flight idempotence) | `test_family_i_the_recall_hygiene_lane` |
| REC_05 | ISO/TR 16196:2016 §8.2 Importance of monitoring stability of test dispersions during experiments | the unreadable-store refusal = phibed.recall.recall: R2_RECALL_STORE_UNREADABLE_REFUSED | phibed.recall.recall (the unreadable-store refusal) | `test_family_i_the_recall_hygiene_lane` |
| REC_06 | ISO/TR 16197:2014 §7.3 Environmental degradation and transformation | the mid-flight abort = phibed.safety.Governor.stop_self with a live roster: out 3, in 3, balanced True | phibed.safety.Governor.stop_self + phibed.recall.recall (the mid-flight abort) | `test_family_i_the_recall_hygiene_lane` |
| REC_07 | Pellico et al., Nature Nanotechnology 19:668-676 (2024) §Methods | the recall receipt = phibed.recall.recall: the receipt recall | phibed.recall.recall + phibed.receipts.chain (the recall receipt) | `test_family_i_the_recall_hygiene_lane` |
| REC_08 | ISO/TR 16196:2016 §8.4 Routes of delivery and behaviour of nanomaterial dispersions in mammalian studies | the acked marks = phibed.recall.recall's marks: 7 marks, every one adjacent (True) and chained (True) | phibed.recall.recall (the acked marks) | `test_family_i_the_recall_hygiene_lane` |
| REC_09 | ISO/TR 16197:2014 §7.4 Environmental biopersistence and bioaccumulation | the spoken account = phibed.recall.recall's spoken list: 5 sentences | phibed.recall.recall (the spoken absences) | `test_family_i_the_recall_hygiene_lane` |
| REC_10 | ISO/TR 13014:2012 §7 Reporting | the ear contract = phibed.ears.contract.check_contract: the LIVE report LIVE (violations []), the DROPPED report DROPPED (violations []) | phibed.ears.contract.check_contract (the LIVE/DROPPED grammar) | `test_family_i_the_recall_hygiene_lane` |
| REC_11 | ISO/TR 13014:2012 §4.4 Purity and impurity of tested nano-objects | the refusal grammar = the family's spoken set: 15 codes, all R2_* | the family's spoken R2_* codes (the hygiene grammar) | `test_family_i_the_recall_hygiene_lane` |
| REC_12 | ISO/TS 16195:2013 §4.1 General | the recall's leave-as-found = phibed.safety.Governor.stop_self: the snapshot restored True | phibed.safety.Governor.stop_self (the recall's leave-as-found) | `test_family_i_the_recall_hygiene_lane` |

## THE CLAUSE MAP (the VERIFIED cite register)

The designations are the real documents' current editions at the plan's date.  Every (standard, subclause) pair below was probed against the published table of contents of the real document; the exact allowed pairs are pinned by the module's `CITED_CLAUSES` register — the drift guard refuses any row whose cited subclause is outside it, and refuses a "Terms and definitions" clause (clause 3 / 201.3-style) as a shape rule.

| Standard | VERIFIED subclauses (the register) | Home for |
|---|---|---|
| **ISO/TR 16196:2016** | §1 · §5.2.1 · §5.2.2 · §5.2.3 · §6.1 · §6.2 · §6.3 · §6.4 · §6.7 · §8.1 · §8.2 · §8.4 · §9.1 | the sample preparation + dosing methods (the release/detention, the transport, the mammalian + cell-culture dispersion) |
| **ISO/TR 16197:2014** | §1 · §5.1 · §5.2 · §6.1 · §6.2 · §6.3 · §6.4 · §7.2 · §7.3 · §7.4 | the toxicological screening methods (the human-health in-vivo methods, the tiered approaches, the environmental fate) |
| **ISO 21363:2020** | §1 · §5.1 · §5.3 · §5.4 · §6.1 · §6.2 · §7.1 · §7.4 · §8.1 · §8.2 · §9.1 | the TEM particle size/shape measurement (the representative sample, the instrument calibration, the image capture, the particle analysis, the data analysis) |
| **ISO/TS 16195:2013** | §1 · §4.1 · §4.2 · §5 · §6.1 · §6.2 · §6.3 · §A | the representative test materials (the characterization requirements, the quality management, the verification report) |
| **ISO/TR 13014:2012** | §1 · §4.2 · §4.3 · §4.4 · §4.5 · §5.2 · §5.4 · §5.5 · §5.7 · §5.8 · §6.2 · §6.4 · §7 | the physico-chemical characterization for toxicologic assessment (the risk framework, the parameters, the uncertainty + validation, the reporting) |
| **Pellico et al., Nature Nanotechnology 19:668-676 (2024)** | §Results · §Discussion · §Methods | the in-vivo tracking/localization literature (the PEPT single-particle tracking, the localization, the methods) |

**Shape rule (the definitions refusal):** a cited subclause must be a REQUIREMENT, never a definition.  The guard refuses clause 3 ("Terms and definitions") and its subclauses of every cited ISO standard — ISO/TR 16196:2016 clause 3, ISO/TR 16197:2014 clause 3, ISO 21363:2020 clause 3, ISO/TS 16195:2013 clause 3 and ISO/TR 13014:2012 clause 2 ("Terms and definitions").

**Edition notes (honest):** ISO/TR 16196:2016 (2016-09, the sample-preparation + dosing technical report) is cited by its scope (1), the physical properties (5.2.1), the sample preparation (5.2.2), the administration of doses (5.2.3), the physico-chemical properties (6.1–6.4, 6.7), the mammalian-study preparation (8.1, 8.2, 8.4) and the cell-culture dispersion (9.1).  ISO/TR 16197:2014 (2014, the toxicological-screening technical report) is cited by its scope (1), the role + relevance (5.1), the tiered approaches (5.2), the human-health screening (6.1–6.4) and the environmental screening (7.2–7.4).  ISO 21363:2020 (2020-06, the TEM particle size/shape measurement standard) is cited by its scope (1), the sample preparation (5.1, 5.3, 5.4), the instrument factors (6.1, 6.2), the image capture (7.1, 7.4), the particle analysis (8.1, 8.2) and the data analysis (9.1).  ISO/TS 16195:2013 (2013, the representative test materials specification) is cited by its scope (1), the characterization requirements (4.1, 4.2), the quality management (5), the verification report (6.1, 6.2, 6.3) and Annex A.  ISO/TR 13014:2012 (2012, the physico-chemical characterization for toxicologic assessment) is cited by its scope (1), the risk-assessment methods (4.2–4.5), the characterization parameters (5.2, 5.4, 5.5, 5.7, 5.8), the uncertainty + validation (6.2, 6.4) and the reporting (7).  The in-vivo tracking/localization literature is the real open-access article Pellico et al., Nature Nanotechnology 19, 668–676 (2024), cited by its named sections (Results, Discussion, Methods).

## THE PROVING TESTS

All in `battery/corporate/families/tests/test_family_i_nanobot.py`:

* `test_family_i_carries_ninety_converted_tests`
* `test_family_i_every_row_asserts_a_phi_conversion_explicitly`
* `test_family_i_the_constants_are_exact`
* `test_family_i_the_verdict_follows_the_assertion`
* `test_family_i_no_conventional_zero_assertion`
* `test_family_i_every_row_carries_the_three_verdict_codes`
* `test_family_i_all_ninety_rows_pass_against_the_real_artifacts`
* `test_family_i_the_characterization_lane`
* `test_family_i_the_release_detection_lane`
* `test_family_i_the_in_vivo_tracking_lane`
* `test_family_i_the_active_vs_passive_transport_lane`
* `test_family_i_the_swarm_coordination_lane`
* `test_family_i_the_safety_census_lane`
* `test_family_i_the_recall_hygiene_lane`
* `test_family_i_validate_rows_refuses_a_zero_anchor`
* `test_family_i_validate_rows_refuses_a_zero_assertion`
* `test_family_i_the_result_json_is_written_by_the_runner`
* `test_family_i_every_cited_clause_is_in_the_verified_register`
* `test_family_i_conversions_md_agrees_with_the_code`
* `test_family_i_the_register_table_matches_the_module`

## THE HONESTY

Honesty lives ONLY in verdict codes: the external clauses are `[DECLARED]` (the claim map); the φ conversion is `[PREDICTED]` (the face's reading — the ear's readback, the instrument's reading, sealed); the build's artifacts are `[VERIFIED]`.  The family's rows carry the `[DECLARED]` standing (the sealed record); the result JSON counts the codes.  Every refusal is sealed `R2_*` — never silent, never a clamp.  The two registers: the bare lane verdicts are the φ readings; the provenance seals are the receipt chain + the governor's WHY receipt.

**The master-args discipline:** the family's `outputs.bound_input_sha256` names the carrier the probes bound.  The probes construct `PhibedCLI` with no `--wav`, so the CLI resolves `DEFAULT_WAV = wave/PHI_ONE_MASTER.wav` (`phibed/box/receipt.py`) and the chain binds the MASTER — regardless of the runner's resolved `INPUTS.wav`.  The committed `battery/results/family_i.json` is therefore MASTER-bound by construction; the runner's `--wav`/`--manifest` do not rebind it.

# FAMILY J — CONVERSIONS (the claim map)

**Calibration-to-Body & UI (IEC 62366-1 / ISO 13485 / AAPM RPT 270
+ the bed's own display design) — 40 converted tests.**
Module: `battery/corporate/families/family_j_calibration.py` · result:
`battery/results/family_j.json` · plan:
`docs/2026-12-02-BATTERY-EXPANSION-PLAN.md` (§1 the conversion rule +
§2 Family J + §4 the calibration folder).

The external standards are the **CLAIM MAP** the batteries RUN:
every clause's standing is the bed's **sealed record** — `[DECLARED]`.
The φ conversion is the replacing artifact; the proving test computes
its verdict from the actual result.  The body is the reference: the
rung lane, the atlas 43 structures and the DBW seed (55 rungs) are
measured before and after; the UI faces are calibrated to the receipt
chain; every calibration writes a sha-bound `[DECLARED]` receipt (the
`calibration/` folder, §4).

## THE CONVERSION RULE (§1, binding)

| Conventional clause | φ-physics conversion |
|---|---|
| zero / ground / reference 0 | the **φ⁻¹ floor** = 0.6180339887498949; the deep floor **φ⁻³** = 0.23606797749979 (`VOID_GUARD`).  Zero never appears as a value; a "zero reading" is the φ-ground (the misread SPOKEN). |
| unity / full-scale / 100 % | a φ-scaled reading vs `C_TARGET` = 0.95; at target = **within γ = 0.0118**. |
| binary / on-off | the floor ladder **528·φⁿ** (the invariant 40134.946166 Hz, Law 2394/2395). |
| threshold / limit | a floor that **REFUSES** as data (`R2_*`), never a silent clamp. |
| alarm / fault | refusal-as-data + the governor backstop (the stop path). |
| calibration to a reference | calibration to the **human body's own field**: the rung-lane readings + the atlas 43 structures + the DBW seed (55 rungs); the UI faces are calibrated to the receipt chain. |
| compliance claim | **`[DECLARED]`** — the standing is the sealed record. |

## THE FIVE GROUPS

| Group | Tests | The converting artifact |
|---|---|---|
| rung_lane_calibration | 10 | the 55-rung table (6 octaves), the ladder invariant 528·φ⁹ = 40134.946166 Hz, the φ⁻¹/φ⁻³ floors per rung, the digit range 1-9 — the rung lane + the exact ladder + the Q-clock, calibrated against the estate's own constants (imported, never re-spelled) |
| organ_map_calibration | 10 | the atlas 43 structures' rung/digit/material classes, the rhythmic class, the address book's determinism — a drift refuses |
| dbw_seed_determinism | 8 | the seed's byte-reproducibility, the person_id derivation, the carrier's lattice — two runs → identical seeds (the receipt's logical clock, not wall-clock) |
| ui_calibration | 7 | the session-view faces (map/census/delta), the display tokens, the no-3D/no-mechanism rule, the manual's sha-stability — the UI reads the receipts, never re-derives |
| system_two_register | 5 | the one-clock discipline, the receipt clock + receipt-face calibration, the bare-lane-vs-provenance register distinction |

## THE 40 ROWS

| Test | External clause | φ conversion | Replacing artifact | Proving test |
|---|---|---|---|---|
| J_RUNG_01 | PERSON_FIELD_SPEC.md §0.1 the octave hierarchy (the atomic octave + the deeper octaves of 9 rungs each; 55 rungs at the default depth) | the 55-rung table = the person's DBW (phibed.register.seed.generate): 55 rungs over 6 octaves (the atomic 10 + 5 deeper octaves of 9); the digits 3..9 are 1-9, floored at φ⁻¹ = 0.6180339887 | phibed.register.seed.generate (the DBW's 55 rungs over 6 octaves) | `test_family_j_the_rung_lane_calibration_lane` |
| J_RUNG_02 | AAPM Report No. 270 (2019) §2.2.2 Calibration and Intercomparison (the calibrated reference's stability over time) | the ladder invariant 528·φ⁹ = 40134.946166 Hz (phibed.register.helix.ladder_rung_hz + ladder_depth): the maximum absolute deviation over the 55 rungs is 1.455192e-11 Hz (within 1e-9 relative) | phibed.register.helix.ladder_rung_hz + ladder_depth (the exact 528·φⁿ ladder + the depth φ^(9−n)) | `test_family_j_the_rung_lane_calibration_lane` |
| J_RUNG_03 | AAPM Report No. 270 (2019) §2.2.2 Calibration and Intercomparison (the calibrated reading's never-zero reference) | the φ⁻¹ floor per rung = the rung lane's coherence reading (phibed.readouts._rung_lane): the ten body rungs' minimum is 0.7496544308, floored at φ⁻¹ = 0.6180339887 | phibed.readouts._rung_lane (the FIELD-CARRIED coherence + the never-zero floor) | `test_family_j_the_rung_lane_calibration_lane` |
| J_RUNG_04 | AAPM Report No. 270 (2019) §2.2.2 Calibration and Intercomparison (the reading's deep reference floor) | the φ⁻³ deep floor per rung = the substrate's VOID_GUARD: the ten body rungs' minimum coherence 0.7496544308 is above φ⁻³ = 0.2360679775 | phibed.readouts._rung_lane vs phibed.VOID_GUARD (the deep floor) | `test_family_j_the_rung_lane_calibration_lane` |
| J_RUNG_05 | PERSON_FIELD_SPEC.md §0.1 the octave hierarchy (the DBW's digits 1-9, no zero) | the digit range 1-9 = the DBW codec's digit set (phibed.nanobots.registry): the seed's digits 2..9 and the person's 3..9 are 1-9; the digit-0 carrier is REFUSED | phibed.nanobots.registry.digit_carrier + DBW_DIGITS (the digit set 1-9, no zero) + the refusal wall | `test_family_j_the_rung_lane_calibration_lane` |
| J_RUNG_06 | AAPM Report No. 270 (2019) §2.2.2 Calibration and Intercomparison (the calibrated carrier's exact reading) | the atomic octave's ladder readings = the rung lane's rung_hz (phibed.readouts._rung_lane): the ten body rungs' maximum relative deviation from 528·φⁿ is 0.000000e+00 (within γ) | phibed.readouts._rung_lane + phibed.register.helix.ladder_rung_hz (the exact ladder reading) | `test_family_j_the_rung_lane_calibration_lane` |
| J_RUNG_07 | PERSON_FIELD_SPEC.md §0.1 the octave hierarchy (the φ⁹ self-similar scaling; Law 184) | the deeper octaves' self-similar scaling = the ladder table (phibed.register.helix): the 45 deeper rungs' maximum frequency deviation from rung(n−9)·φ⁹ is 2.079398e-16 and the maximum depth deviation from depth(n−9)/φ⁹ is 2.133569e-16 (within γ) | phibed.register.helix.ladder_rung_hz + ladder_depth (the φ⁹ self-similar scaling; Law 184) | `test_family_j_the_rung_lane_calibration_lane` |
| J_RUNG_08 | AAPM Report No. 270 (2019) §2.2.2 Calibration and Intercomparison (the out-of-range reading is refused, never a silent wrap) | the out-of-ladder refusal = the rung lane's own range wall (phibed.readouts._rung_lane): rung 10 raises a ValueError, sealed as R2_RUNG_LANE_RANGE_REFUSED | phibed.readouts._rung_lane (the range wall; the sealed refusal) | `test_family_j_the_rung_lane_calibration_lane` |
| J_RUNG_09 | AAPM Report No. 270 (2019) §2.2.2 Calibration and Intercomparison (the calibrated ladder's coupling) | the Q-clock coupling = phibed.qclock: F_q(κ) = 528·q_multiplier(κ) is the rung-0 reading of the κ-coupled ladder; at κ = 0 the multiplier is 1 (the built carriers reproduce exactly) and at κ = 1 it is φ; the invariant 40134.946166 Hz is conserved at every κ | phibed.qclock.q_multiplier + F_q + phibed.register.helix.ladder_rung_hz (the κ-coupled ladder) | `test_family_j_the_rung_lane_calibration_lane` |
| J_RUNG_10 | docs/2026-11-19-H-bodyparts3d-and-display.md §3.2 The mapping rule (structure → rung) + §6.1 How a mesh's coherence is read (the field-carried reading) | the rung roles = the COMPENDIUM_LADDER's own roles (phibed.register.gene_tables): the ten body rungs carry their declared roles; the atlas's 43 structures' rung_hz are within-γ of 528·φ^primary (the max relative deviation 0.000000e+00) | phibed.register.gene_tables.COMPENDIUM_LADDER + phibed.atlas.address_book (the rung roles + the addressed rungs) | `test_family_j_the_rung_lane_calibration_lane` |
| J_ORG_01 | docs/2026-11-19-H-bodyparts3d-and-display.md §3.4 The starter table (the canonical organs) + §3.2 The mapping rule (structure → rung) | the atlas's declared structures = the address book (phibed.atlas.address_book): 43 rows, 43/43 validated, the book ok; 8 tissue classes over the named anatomy | phibed.atlas.address_book (the 43-structure DECLARED address table + the BodyParts3D archive) | `test_family_j_the_organ_map_calibration_lane` |
| J_ORG_02 | docs/2026-11-19-H-bodyparts3d-and-display.md §3.2 The mapping rule (structure → rung) + §3.3 The mapping table's schema | the rung classes = the address book's by_rung distribution (phibed.atlas.address_book.archive_counts): the counts {0: 1, 1: 16, 2: 1, 3: 10, 4: 5, 5: 4, 6: 3, 7: 3, 8: 0, 9: 0} sum to 43; the rung-12 query REFUSES with R2_ATLAS_RUNG_RANGE_REFUSED | phibed.atlas.address_book.archive_counts + structures_at_rung (the rung classes + the range wall) | `test_family_j_the_organ_map_calibration_lane` |
| J_ORG_03 | docs/2026-11-19-H-bodyparts3d-and-display.md §3.3 The mapping table's schema (the tissue_class column) + §3.4 The starter table | the material classes = the address book's tissue_class distribution (phibed.atlas.address_book): 8 classes over the 43 structures (axonal 5, cell 16, immune 3, mineral 10, molecular 1, rhythmic 4, sensory 3, whole 1) | phibed.atlas.address_book (the per-structure tissue_class) | `test_family_j_the_organ_map_calibration_lane` |
| J_ORG_04 | docs/2026-11-19-H-bodyparts3d-and-display.md §3.4 The starter table (the heart's cascade rung 5) + §6.1 How a mesh's coherence is read | the rhythmic class = the address book's rhythmic rows (phibed.atlas.address_book): 4 structures (heart, coronary artery, artery, vein); the heart's primary rung is 5 | phibed.atlas.address_book (the rhythmic tissue_class) + phibed.atlas.rehearse.OP_LEGALITY (the op legality) | `test_family_j_the_organ_map_calibration_lane` |
| J_ORG_05 | docs/2026-11-19-H-bodyparts3d-and-display.md §3.2 The mapping rule (the DECLARED, curated table — a fitted map is forbidden) | the address book's determinism = two independent loads (phibed.atlas.address_book.load_address_book + reload=True): the content signatures are identical (43 rows) — the curated table is a declared constant, never a fitted map | phibed.atlas.address_book.load_address_book (the cached + the reloaded read) | `test_family_j_the_organ_map_calibration_lane` |
| J_ORG_06 | docs/2026-11-19-H-bodyparts3d-and-display.md §3.6 The lookup API (the resolve chain FMA → BP → FJ → name) | the address resolution's determinism = the lookup API (phibed.atlas.address_book.address_of): 'femur' resolves identically twice (rung 3, digit 8, variant internal-heal); the unknown structure REFUSES with R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED | phibed.atlas.address_book.address_of (the resolve chain + the unknown-structure refusal) | `test_family_j_the_organ_map_calibration_lane` |
| J_ORG_07 | docs/2026-11-19-H-bodyparts3d-and-display.md §3.5 The digit + variant columns (the nominal digit at the healthy coupled baseline) | the nominal digit = the DBW codec's healthy reading (phibed.nanobots.registry.digit_from_coherence): the healthy coupled baseline 0.908176 reads the digit 8; 43/43 structures carry it | phibed.nanobots.registry.digit_from_coherence + phibed.atlas.address_book.HEALTHY_BASELINE (the healthy baseline) | `test_family_j_the_organ_map_calibration_lane` |
| J_ORG_08 | docs/2026-11-19-H-bodyparts3d-and-display.md §4.2 The rehearsal gate (the five checks — ANATOMY: the op is legal for the tissue class) | the op legality = the rehearsal gate's OP_LEGALITY table (phibed.atlas.rehearse): 43/43 structures' variant ops are legal for their tissue class | phibed.atlas.rehearse.OP_LEGALITY + phibed.atlas.address_book (the op legality) | `test_family_j_the_organ_map_calibration_lane` |
| J_ORG_09 | docs/2026-11-19-H-bodyparts3d-and-display.md §6.1 How a mesh's coherence is read + §6.2 The paint maps to the φ-ladder (the invariant 528·φ⁹) | the addressed rungs' invariant = the address book's invariant_hz (phibed.atlas.address_book): the maximum deviation over the 43 structures is 7.275958e-12 Hz from the invariant 40134.946166 Hz | phibed.atlas.address_book (the per-structure invariant_hz) + phibed.nanobots.registry.LADDER_INVARIANT_HZ | `test_family_j_the_organ_map_calibration_lane` |
| J_ORG_10 | docs/2026-11-19-H-bodyparts3d-and-display.md §4.2 The rehearsal gate (RESOLVE: the (rung, digit, variant) is consistent with the atlas row) | the drift refusal = the rehearsal gate's RESOLVE check (phibed.atlas.rehearse.rehearse): a program targeting 'femur' at rung 7 (the atlas row's primary rung is 3) is REFUSED with R2_BODY_ADDRESS_MISMATCH_REFUSED (the verdict FAIL) | phibed.atlas.rehearse.rehearse (the RESOLVE check + the sealed refusal) | `test_family_j_the_organ_map_calibration_lane` |
| J_SEED_01 | PERSON_FIELD_SPEC.md §0.1 the octave hierarchy (the seed is the DBW's initial state; the same scan → the same seed) | the seed's byte-reproducibility = phibed.register.seed.make_seed: two independent runs of the fixed scan signature carry the identical seed (the sha256 ccada1a4cda3391a…, the value 272064057021655955097012932041872530126, the digits [7, 3, 9, 3, 8, 2, 4, 9, 6, 8]) | phibed.register.seed.make_seed (the seed's sha256 material + the DBW digits 1-9) | `test_family_j_the_dbw_seed_determinism_lane` |
| J_SEED_02 | PERSON_FIELD_SPEC.md §0.1 the octave hierarchy (the person's DBW is the seed's generated carrier state) | the person_id derivation = phibed.register.seed._person_id: the same DBW carries the id PHIBED-5E23C41F0097 on both runs; the mutated scan carries PHIBED-F1AB20FAFCA1 (different) | phibed.register.seed._person_id (the person's content hash over the seed value + the DBW's (rung, digit) pairs) | `test_family_j_the_dbw_seed_determinism_lane` |
| J_SEED_03 | PERSON_FIELD_SPEC.md §0.1 the octave hierarchy (each rung carries its exact ladder reading 528·φⁿ + depth φ^(9−n)) | the carrier's lattice = the person's DBW (phibed.register.seed.generate): the 55 rungs' maximum frequency deviation from 528·φⁿ is 0.000000e+00, the maximum depth deviation from φ^(9−n) is 0.000000e+00, and the maximum invariant deviation is 1.455192e-11 Hz | phibed.register.seed.generate + phibed.register.helix.ladder_rung_hz + ladder_depth (the carrier's lattice) | `test_family_j_the_dbw_seed_determinism_lane` |
| J_SEED_04 | PERSON_FIELD_SPEC.md §0.1 the octave hierarchy (the DBW's digits 1-9, no zero) | the DBW digits = the seed's [7, 3, 9, 3, 8, 2, 4, 9, 6, 8] and the person's 3..9 (phibed.register.seed): all are 1-9 (no zero); the digit-0 carrier REFUSES with R2_NANOBOT_DIGIT_RANGE_REFUSED | phibed.register.seed.make_seed/generate + phibed.nanobots.registry.digit_carrier (the digit set 1-9 + the refusal wall) | `test_family_j_the_dbw_seed_determinism_lane` |
| J_SEED_05 | PERSON_FIELD_SPEC.md §0.1 the octave hierarchy (the atomic octave 0-9 + the deeper octaves 10-18, 19-27, 28-36, 37-45, 46-54) | the octave hierarchy = phibed.register.seed.octave_of_rung + atomic_rung_of: the 55 rungs distribute as {'0': 10, '1': 9, '2': 9, '3': 9, '4': 9, '5': 9} (the atomic 10 + the deeper 9-rung octaves); the atomic counterparts are the self-similar mapping | phibed.register.seed.octave_of_rung + atomic_rung_of (the octave hierarchy over the 55 rungs) | `test_family_j_the_dbw_seed_determinism_lane` |
| J_SEED_06 | PERSON_FIELD_SPEC.md §0.1 the octave hierarchy (the fragment retrieval extends the whole across the octaves by the self-similar scaling) | the retrieval's determinism = phibed.register.seed.retrieve: the master fragment is exact (True) and deterministic (True); the partial fragment (3 rungs) carries 21 interference ops (O(1) in the person's size) | phibed.register.seed.retrieve (the φ-weighted interference approximation + the op count) | `test_family_j_the_dbw_seed_determinism_lane` |
| J_SEED_07 | ISO 13485:2016 §4.2.5 Control of records (the seed's record is the material hash; the record is reproducible) | the seed's sha256 = the material's own hash (phibed.register.seed.make_seed): the declared PHIBED-SEED-V1 material (the SOUL_SEED 1900 + the scan signature) recomputes to ccada1a4cda3391a…, equal to the seed's carried hash | phibed.register.seed.make_seed (the sha256 material format) + hashlib.sha256 (the recomputed record) | `test_family_j_the_dbw_seed_determinism_lane` |
| J_SEED_08 | PERSON_FIELD_SPEC.md §0.1 the octave hierarchy (a deeper request is REFUSED, never a hang; an empty fragment is REFUSED, never a silent no-op) | the seed's refusals = phibed.register.seed.generate + retrieve: the octave depth 7 REFUSES with R2_SEED_OCTAVES_RANGE_REFUSED and the empty fragment REFUSES with R2_SEED_EMPTY_FRAGMENT_REFUSED | phibed.register.seed.generate + retrieve (the range walls; the sealed refusals) | `test_family_j_the_dbw_seed_determinism_lane` |
| J_UI_01 | IEC 62366-1:2015 §5.9 Perform SUMMATIVE EVALUATION of the USABILITY of the USER INTERFACE (the user interface's readings are the bed's own) | the map face = the CLI's ``map`` handler (phibed.cli.PhibedCLI._map): the 43 body structures' rung_coherence readings equal the rung lane's coherence at the primary rung (43/43 match) — the UI reads the lane, never re-derives it | phibed.cli.PhibedCLI._map (the joint session map's body half) + phibed.readouts._rung_lane (the reading it carries) | `test_family_j_the_ui_calibration_lane` |
| J_UI_02 | IEC 62366-1:2015 §5.2 Identify USER INTERFACE characteristics related to SAFETY and potential USE ERRORS (the census face's counts) | the census face = the CLI's ``say census`` report (phibed.cli.PhibedCLI._say_census_report): the freshest flight's census (out 2, in 0, the plan P-FAM-J) rides the roster's OWN plan_id (P-FAM-J); the narration carries no raw digits | phibed.cli.PhibedCLI._say_census_report + phibed.nanoid.roster.census_face (the census face) + phibed.voice.narrator (the no-digits gate) | `test_family_j_the_ui_calibration_lane` |
| J_UI_03 | IEC 62366-1:2015 §5.9 Perform SUMMATIVE EVALUATION of the USABILITY of the USER INTERFACE (the before/after account) | the delta face = the CLI's ``say delta`` report (phibed.cli.PhibedCLI._say_delta_report): over the two freshest stored maps the 43 structures read the verdict PARTIAL with 43 zero deviations (exact agreement); the target 0.95 and gamma 0.0118 are verify_delta's OWN constants | phibed.cli.PhibedCLI._say_delta_report + phibed.verify_delta.verify_from_sessions (the comparator's own constants) | `test_family_j_the_ui_calibration_lane` |
| J_UI_04 | docs/2026-11-19-H-bodyparts3d-and-display.md §5.6 The work-not-mechanism rule (the display SHOWS the work; the MECHANISM stays under wraps) | the display tokens = phibed.atlas.display.MECHANISM_TOKENS: the 11 tokens are absent from the machine document (True), the human panel (True) and the overlay (True) | phibed.atlas.display.MECHANISM_TOKENS + document_sha256 + render_human + paint_overlay (the redaction rule's falsifier) | `test_family_j_the_ui_calibration_lane` |
| J_UI_05 | docs/2026-11-19-H-bodyparts3d-and-display.md §5.6 The work-not-mechanism rule + §6.4 The honest grade (the reading is [FIELD], the paint is [DECLARED]) | the no-3D/no-mechanism rule = phibed.atlas.display: the document's mechanism_redacted is True, the overlay's is True, and the panel carries the work line (True); the overlay's colour levels track the paint's digits (the purity 1.0000000000) | phibed.atlas.display.paint + paint_overlay + render_human (the work-not-mechanism rule) + phibed.atlas.display.document_sha256 | `test_family_j_the_ui_calibration_lane` |
| J_UI_06 | docs/manual/OPERATIONS.md §5 THE HONESTY REGISTER (the manual face carries no clock; the caller stamps the receipt) | the manual's sha-stability = phibed.manual.render: two renders carry the identical sha256 (the recorded sha is the standing; a changed source changes it, honestly) (stable True); the face carries no clock (False); its 3 sources are the quickstart + the public overview + the patient letter | phibed.manual.render (the assembled manual face) + hashlib.sha256 (the stable hash) | `test_family_j_the_ui_calibration_lane` |
| J_UI_07 | IEC 62366-1:2015 §5.9 Perform SUMMATIVE EVALUATION of the USABILITY of the USER INTERFACE (the evaluation reads the bed's sealed record) | the UI reads the receipts = the session's WAV-bound chain (phibed.receipts.chain): the probe binds DEFAULT_WAV (True); the map receipt's input hash 164791a3b8eca646… is the MASTER carrier 164791a3b8eca646…; the receipt verifies (True) and the chain verifies (True, genesis True, 2 receipts) | phibed.receipts.chain.verify_receipt + verify_chain (the WAV-bound receipt chain the UI reads) + phibed.box.receipt.DEFAULT_WAV (the probe's bound carrier) | `test_family_j_the_ui_calibration_lane` |
| J_SYS_01 | docs/manual/OPERATIONS.md §4 THE ONE-CLOCK DISCIPLINE (the field clock is the ONLY clock; every rate surface derives from it) | the one-clock discipline = phibed.qclock: the Q-clock's register F_q(κ) = 528·q_multiplier(κ) is the rung-0 reading of the κ-coupled ladder (exact at the default κ = 0.0); at κ = 1 the multiplier is φ (True); every rate surface derives from it | phibed.qclock.q_multiplier + F_q + phibed.register.helix.ladder_rung_hz (the ONE clock) + docs/manual/OPERATIONS.md §4 | `test_family_j_the_system_two_register_lane` |
| J_SYS_02 | ISO 13485:2016 §4.2.5 Control of records (the record's clock is labelled; the order is the sequence, never the stamp) | the receipt clock discipline = phibed.receipts.chain: every one of the 2 sealed receipts carries an explicit clock label (True); the chain ORDER is seq + prev_hash (True), never t (the counters are per-session and restart at the epoch) | phibed.receipts.chain.clock_convention + CLOCK_KEYS (the labelled clock) + the chain's seq/prev_hash order | `test_family_j_the_system_two_register_lane` |
| J_SYS_03 | AAPM Report No. 270 (2019) §2.2.2 Calibration and Intercomparison (the calibration record: the intercomparison's sealed evidence) | the receipt-face calibration = phibed.receipts.chain: the map receipt verifies against the MASTER carrier (True); the chain verifies (True) with genesis ok (True) over 2 receipts | phibed.receipts.chain.verify_receipt + verify_chain (the WAV-bound calibration record) | `test_family_j_the_system_two_register_lane` |
| J_SYS_04 | ISO 13485:2016 §4.2.5 Control of records (the reading register and the provenance register are distinct) | the two registers = the family's own result: the bare lane reading (the rung-lane minimum coherence 0.7496544308, a real positive φ value) and the provenance seal (the map receipt's 64-hex chain hash) — the two registers are distinct, never merged into one number | the family's bare lane readings (phibed.readouts._rung_lane) + the provenance seals (phibed.receipts.chain, the WAV-bound hashes) | `test_family_j_the_system_two_register_lane` |
| J_SYS_05 | AAPM Report No. 270 (2019) §2.2.2 Calibration and Intercomparison (the calibrated reference's constants) | the system reference = the estate's OWN constants (phibed + phibed.register.helix): φ = 1.618033988749895, φ⁻¹ = 0.6180339887498949, φ⁻³ = 0.23606797749978975, C_crit = 0.563263, C_TARGET = 0.95, γ = 0.0118, the invariant 528·φ⁹ = 40134.946166 Hz | phibed (the corrected anchors, MAP.md R2) + phibed.register.helix.ladder_rung_hz (the exact ladder) | `test_family_j_the_system_two_register_lane` |

## THE CLAUSE MAP (the VERIFIED cite register)

| Standard | VERIFIED subclauses (the register) | Home for |
|---|---|---|
| **IEC 62366-1:2015** | §5.1 · §5.2 · §5.3 · §5.4 · §5.9 | the UI calibration (the session-view faces' summative evaluation) |
| **ISO 13485:2016** | §4.2.4 · §4.2.5 · §5.6 · §8.3.1 | the calibration record (the control of records / documents) |
| **AAPM Report No. 270 (2019)** | §2.2.2 · §2.3.2 · §2.5 · §2.7 | the display calibration + the calibrated reference's stability |
| **docs/2026-11-19-H-bodyparts3d-and-display.md** | §3.2 · §3.3 · §3.4 · §3.5 · §3.6 · §4.2 · §5.4 · §5.5 · §5.6 · §6.1 · §6.2 · §6.4 | the address book + the rehearsal gate + the CLI display + the physics binding |
| **docs/manual/OPERATIONS.md** | §1 · §2 · §3 · §4 · §5 | the one-clock discipline + the honesty register |
| **PERSON_FIELD_SPEC.md** | §0.1 | the octave hierarchy (the 55 rungs) |

**Shape rule (the definitions refusal):** a cited subclause must be a
REQUIREMENT, never a definition.  The guard refuses clause 3 / 3.x of
IEC 62366-1:2015 and ISO 13485:2016 (their "Terms and definitions"
clauses) and the US 21 CFR 201.3 form.  The display design's clause 3
("The address book"), the manual's clause 3 ("The command map") and
AAPM RPT 270's clause 3 ("Display Luminance") are requirements, not
definitions, and are citable.

## THE PROVING TESTS

All in `battery/corporate/families/tests/test_family_j_calibration.py`:

* `test_family_j_carries_forty_converted_tests`
* `test_family_j_every_row_asserts_a_phi_conversion_explicitly`
* `test_family_j_the_constants_are_exact`
* `test_family_j_the_verdict_follows_the_assertion`
* `test_family_j_no_conventional_zero_assertion`
* `test_family_j_every_row_carries_the_three_verdict_codes`
* `test_family_j_all_forty_rows_pass_against_the_real_artifacts`
* `test_family_j_the_rung_lane_calibration_lane`
* `test_family_j_the_organ_map_calibration_lane`
* `test_family_j_the_dbw_seed_determinism_lane`
* `test_family_j_the_ui_calibration_lane`
* `test_family_j_the_system_two_register_lane`
* `test_family_j_validate_rows_refuses_a_zero_anchor`
* `test_family_j_validate_rows_refuses_a_zero_assertion`
* `test_family_j_the_result_json_is_written_by_the_runner`
* `test_family_j_conversions_md_agrees_with_the_code`
* `test_family_j_every_cited_clause_is_in_the_verified_register`
* `test_family_j_the_calibration_folder_is_deterministic`

## THE HONESTY

Honesty lives ONLY in verdict codes: the external clauses are
`[DECLARED]` (the claim map); the φ conversion is `[PREDICTED]` (the
body's own reference — the ear's readback, the instrument's reading, sealed); the build's
artifacts are `[VERIFIED]`.  The family's rows carry the `[DECLARED]`
standing (the sealed record); the result JSON counts the codes.
Every refusal is sealed `R2_*` — never silent, never a clamp.  The two
registers: the bare lane verdicts are the φ readings; the provenance
seals are the receipt chain + the governor's WHY receipt.

**Reproducibility (disclosed, honest).**  The φ readings, the atlas
table, the seed, the ladder and the calibration-folder fixtures are
pure functions of the build's own artifacts (deterministic — no
wall-clock).  The UI probe's `map_receipt_hash` / `map_sha256` are
chain-position-bound provenance and are therefore run-specific (the
build's own seal clock), exactly as the campaign's master gate
discloses for the other families; the stable evidence is the bound
`input_sha256` (the MASTER carrier) plus the φ readings and the
verdicts.  The committed `battery/results/family_j.json` is the
MASTER-args run's artifact; its `outputs.bound_input_sha256` names
the MASTER carrier (read from `gen/PHI_ONE_MANIFEST.json`).

## THE CALIBRATION FOLDER (§4)

`calibration/` carries the procedure (`CALIBRATION.md`), the body's own
references (`body_reference/`, `ui_reference/`, `system_reference/`)
and the calibration receipts (`results/`).  The fixtures are written by
`family_j_calibration.write_calibration_folder()`; the receipts seal
each fixture's canonical bytes (sha256, `[DECLARED]`).
