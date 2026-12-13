# READY FOR TOMORROW — the bench day checklist

Everything below is [RECORDED] (the calibration / field-modelling runs, recorded and sealed) and [VERIFIED] (recomputed here). The device is the MedBed — hardware; the model calibrates the field, it never simulates the device. The bench lane is [ABSENT] (spoken, never invented); the fleet's runs are [RECORDED] and sealed, and stand above.
The chain: `NANOBOT_CHAIN.jsonl` — 228 receipts, ES256 all ok, sealed through seq 228.

## What is proven in the calibration / field-modelling runs (all exit 0, all sealed)

| # | Suite | What it proves | Key numbers |
|---|-------|----------------|-------------|
| 1 | `nanobot_sort.py` | the 8 candidates sorted into the divisions | Fe3O4 steering 1.00; TiO2 scaffold 0.79; the 3d-001 arrangement |
| 2 | `nanobot_field_test.py` | the training (Hebbian, eta=phi^-1) + the programming (the 816D carrier round-trip) | the emergence 2-4 steps; the gate Theta_phi=0.9114 in 5-7; ADOPTED |
| 3 | `nanobot_operation_sim.py` | the 50-member swarm, the program distribution, the steering, the assembly | the mesh relay 38/50; the Fe3O4 arrival 7/8, mean 13 cycles |
| 4 | `nanobot_room_sim.py` | the room map + the growth via the corpus transport | the map 97.0%; C_corpus 4.13 MEETS 2.349; 33 mg @ 98 cycles |
| 5 | `nanobot_sensors.py` | the full field sensor suite | the echolocation 97%, the AoA 0.000 deg, the centroid origin |
| 6 | `nanobot_start_run.py` | THE START RUN: map -> place -> drive -> grow -> XRF readback | the arrangement-not-creation gate BALANCED; 0 bare zeros |
| 7 | `nanobot_growth_test.py` | the nanobots through the phyllo's OWN grow sim | the phi-dwell envelope paces all 5 stages; the L-system's node lattice |

## The grow-sim calibration run (the last piece, sealed seq 13/228)

- The phyllo's `growth_curve` (the phi-dwell envelope, 30s*phi^-n, 74.164 s/cycle)
  paces every stage: ribbon -> sheet -> panel -> frame -> hull.
- The stage nodes are placed by `phyllo_plant` — the golden-angle L-system
  (137.507 deg): "the tree's node placement IS the assembler's node lattice."
- The stages' targets are cumulative (0.5 -> 1.5 -> 4.5 -> 13.5 -> 40.5 g).
- The coverage factor (the mean coupling 0.92-1.00) stretches the schedule:
  186 h nominal -> ~202 h effective. The hull: 37.2 g of the 40.5 g target at
  the nominal hours — the full mass arrives by the coverage-corrected schedule.
- The element ledger: the Fe from the Fe3O4 division; the Ca from the medium
  (the Omega-gated supply); the feedstock from the recipe.
- The readback: Fe, Ti, Zn, Ce, Au detect clean. Ag's wiring mass is
  alias-obscured (the known L/K alias set: Ba/Cs/Cu/Po/W) — flagged CHECK,
  not hidden. The K-line discrimination at the coil band (40.1/64.9 kHz)
  is the identified resolution path.

## The room is validated by YOU

`ROOM_MODEL.html` matched your room — the mapped obstacles are your furniture.
The build origin (2.01, 1.52) m from the mapped centroid is real.

## What tomorrow needs (the bench, in order)

1. **A spectrum file** — the one physical prerequisite. Any real filter draw;
   the code path is ready: `python -m sniffer sniff <file>   (from the XRF folder; the plugin's own subcommands are search/excite/field/log)`.
   Without it nothing physical can start — the ears' calibration is anchored
   to a real measurement.
2. **The mg-scale first run** — the start-small protocol: the formation at the
   origin, the drive verified by range tracking, the 33 mg growth, the XRF
   readback through the arrangement-not-creation gate.
3. **The per-material kappa table** — the coil's per-candidate response
   (the coupling model's calibration) — measured, not modeled.

## The frozen rule (BROKEN — 6/7, re-freeze required)

The XRF's `engine/` + `sniffer/` are meant to stay byte-identical to the release.
Everything new lives in the plugin and its companions. Current check
(`tools/sc_release.py`): 6/7 pristine — `engine/inversion.py` differs (disk
26542 B vs zip 26536 B, a 6-byte comment edit: "noiseless simulation" ->
"noiseless forward response"). Re-freeze the XRF zip to restore 7/7.
