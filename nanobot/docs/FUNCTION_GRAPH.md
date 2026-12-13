# NANOBOT FUNCTION GRAPH

*Every nanobot function, where it lives, and what calls what. Generated
2026-12-05 from an AST walk of the reorganized tree (553 top-level defs,
794 resolved internal call edges). Line numbers from the pre-reorg read;
the 2026-12-05 reorg moved files into folders and did not edit function
bodies (only bootstraps/paths + one dead function removed).*

## 1. The module dependency graph (module-level, arrows = imports + calls)

```mermaid
graph TD
    make_room_model["make_room_model"] -->|1 calls| nanobot_plugin["nanobot_plugin"]
    make_room_model["make_room_model"] -->|1 calls| nanobot_sensors["nanobot_sensors"]
    nanobot_calibration["nanobot_calibration"] -->|1 calls| nanobot_growth_test["nanobot_growth_test"]
    nanobot_calibration["nanobot_calibration"] -->|8 calls| nanobot_plugin["nanobot_plugin"]
    nanobot_calibration["nanobot_calibration"] -->|6 calls| nanobot_sensors["nanobot_sensors"]
    nanobot_competitor_tests["nanobot_competitor_tests"] -->|6 calls| nanobot_operation_sim["nanobot_operation_sim"]
    nanobot_competitor_tests["nanobot_competitor_tests"] -->|6 calls| nanobot_plugin["nanobot_plugin"]
    nanobot_competitor_tests["nanobot_competitor_tests"] -->|10 calls| nanobot_sensors["nanobot_sensors"]
    nanobot_field_test["nanobot_field_test"] -->|2 calls| nanobot_plugin["nanobot_plugin"]
    nanobot_flash["nanobot_flash"] -->|4 calls| nanobot_field_test["nanobot_field_test"]
    nanobot_flash["nanobot_flash"] -->|2 calls| nanobot_plugin["nanobot_plugin"]
    nanobot_fleet["nanobot_fleet"] -->|3 calls| nanobot_field_test["nanobot_field_test"]
    nanobot_fleet["nanobot_fleet"] -->|3 calls| nanobot_plugin["nanobot_plugin"]
    nanobot_fleet["nanobot_fleet"] -->|6 calls| nanobot_sensors["nanobot_sensors"]
    nanobot_growth_test["nanobot_growth_test"] -->|4 calls| nanobot_plugin["nanobot_plugin"]
    nanobot_kappa["nanobot_kappa"] -->|2 calls| nanobot_plugin["nanobot_plugin"]
    nanobot_operation_sim["nanobot_operation_sim"] -->|2 calls| nanobot_plugin["nanobot_plugin"]
    nanobot_proofs["nanobot_proofs"] -->|5 calls| nanobot_field_test["nanobot_field_test"]
    nanobot_proofs["nanobot_proofs"] -->|3 calls| nanobot_plugin["nanobot_plugin"]
    nanobot_proofs["nanobot_proofs"] -->|4 calls| nanobot_sensors["nanobot_sensors"]
    nanobot_room_sim["nanobot_room_sim"] -->|3 calls| nanobot_plugin["nanobot_plugin"]
    nanobot_sensors["nanobot_sensors"] -->|6 calls| nanobot_plugin["nanobot_plugin"]
    nanobot_simulations["nanobot_simulations"] -->|3 calls| nanobot_plugin["nanobot_plugin"]
    nanobot_smallest_recipe["nanobot_smallest_recipe"] -->|5 calls| nanobot_plugin["nanobot_plugin"]
    nanobot_smallest_recipe["nanobot_smallest_recipe"] -->|1 calls| nanobot_room_sim["nanobot_room_sim"]
    nanobot_smallest_recipe["nanobot_smallest_recipe"] -->|8 calls| nanobot_sensors["nanobot_sensors"]
    nanobot_sort["nanobot_sort"] -->|4 calls| nanobot_plugin["nanobot_plugin"]
    nanobot_standards["nanobot_standards"] -->|3 calls| nanobot_field_test["nanobot_field_test"]
    nanobot_standards["nanobot_standards"] -->|1 calls| nanobot_flash["nanobot_flash"]
    nanobot_standards["nanobot_standards"] -->|3 calls| nanobot_plugin["nanobot_plugin"]
    nanobot_standards["nanobot_standards"] -->|3 calls| nanobot_sensors["nanobot_sensors"]
    nanobot_start_run["nanobot_start_run"] -->|5 calls| nanobot_plugin["nanobot_plugin"]
    nanobot_survey["nanobot_survey"] -->|2 calls| nanobot_plugin["nanobot_plugin"]
    nanobot_survey["nanobot_survey"] -->|5 calls| nanobot_sensors["nanobot_sensors"]
    sc_room["sc_room"] -->|4 calls| nanobot_sensors["nanobot_sensors"]
    seal_competitor_bench["seal_competitor_bench"] -->|1 calls| nanobot_plugin["nanobot_plugin"]
    seal_risk_register["seal_risk_register"] -->|1 calls| nanobot_plugin["nanobot_plugin"]
```

Legend: solid edges are resolved internal call/import edges counted by the
AST walk (alias-aware: `NB.foo()` resolves to `nanobot_plugin.foo`).

## 2. Modules by folder

### `core/`

| module | top-level functions/consts/classes |
| :--- | :--- |
| `nanobot_field_test.py` | 7: `field_packet`, `gradient_step_magnitude`, `hebbian_train`, `main`, `make_pattern`, `round_trip`, `tilted_pattern` |
| `nanobot_plugin.py` | 16: `_areal_from_read`, `_bench_excitation`, `_print_detection`, `_seal_report`, `coil_class`, `coupling`, `coupling_model`, `detect_air`, `endmember_fractions`, `forward_signature`, `main`, `particle_count`, `programmable`, `readback`, `readback_gate`, `trainable` |
| `nanobot_sensors.py` | 58: `_bare_zero_count`, `_canon`, `_cell_centre`, `_cell_index`, `_distance_transform`, `_distance_transform_compute`, `_free_cells`, `_los_blocked`, `_mean`, `_multilaterate`, `_nearest_wall`, `_node_field_compute`, `_occ_key`, `_occupied_components`, `_old_grid_accuracy`, `_ray_hit`, `_require_map`, `_room_geometry_compute`, `_room_mode_spectrum_compute`, `_round`, `_slot_lattice_metrics`, `_unwrap_phase`, `beam_lattice`, `cavity_frequency_phi`, `clear_caches`, `csi_phase_range`, `drive_paths`, `dynamic_binary_waveform`, `fine_range`, `fingerprint_fix`, `fingerprint_fix_report`, `formation_slots`, `free_volume_cells`, `free_volume_centroid`, `fspl_db`, `golden_index`, `golden_indices`, `ground_truth`, `grounded`, `main`, `mapping_report`, `model_data`, `model_digest`, `multipath_coherence`, `nearest_node`, `node_field`, `perf_report`, `quasi_neuron_node`, `room_geometry`, `room_mode_spectrum`, `selftest`, `sense_aoa`, `sense_csi_phase`, `sense_echolocation`, `sense_echolocation_report`, `sense_node_location`, `sense_radio_map`, `sense_range_tracking` |

### `programs/`

| module | top-level functions/consts/classes |
| :--- | :--- |
| `nanobot_flash.py` | 2: `flash_program`, `main` |
| `nanobot_fleet.py` | 1: `main` |

### `simulations/`

| module | top-level functions/consts/classes |
| :--- | :--- |
| `nanobot_growth_test.py` | 5: `dbw`, `grounded`, `main`, `run_stage`, `stage_nodes` |
| `nanobot_operation_sim.py` | 6: `NB_retilt`, `arrange`, `hashlib_sha256`, `hebbian_emerge_step`, `main`, `make_pattern` |
| `nanobot_room_sim.py` | 6: `clearance_at`, `ground_truth`, `grow_the_form`, `log_odds`, `main`, `map_room` |
| `nanobot_simulations.py` | 4: `collective_construction`, `collective_transport`, `main`, `morphogenesis` |
| `nanobot_smallest_recipe.py` | 5: `main`, `pick_the_smallest`, `readback`, `recipe_table`, `run_chain` |
| `nanobot_start_run.py` | 5: `dynamic_binary_waveform`, `ground_truth`, `grounded`, `main`, `map_room` |
| `nanobot_survey.py` | 4: `accumulate`, `bot_ray_walk`, `main`, `survey` |

### `batteries/`

| module | top-level functions/consts/classes |
| :--- | :--- |
| `nanobot_calibration.py` | 18: `_fmt_match`, `_readback`, `build_manifest`, `calibrate_detector`, `calibrate_dwell`, `calibrate_golden_angle`, `calibrate_growth`, `calibrate_inversion`, `calibrate_kappa`, `calibrate_ladder`, `calibrate_sensors`, `coil_measurement_design`, `main`, `print_table`, `render_manifest`, `seal`, `seal_status`, `verify_chain` |
| `nanobot_competitor_tests.py` | 39: `ENDEMMEMBERS`, `_adoption_census`, `_core_state`, `_drive_arrival`, `_ensure_map`, `_formation`, `_golden_lattice`, `_lattice_uniformity`, `_multilaterate`, `_origin`, `_radial_cv`, `_radio_maps`, `build_form`, `dynamic_binary_waveform`, `grounded`, `growth_curve`, `main`, `run_one`, `stage_nodes`, `test_01_localization`, `test_02_stiffness`, `test_03_pattern_fidelity`, `test_04_yield`, `test_05_throughput`, `test_06_repeatability`, `test_07_drift`, `test_08_calibration_transfer`, `test_09_defect_density`, `test_10_alignment`, `test_11_chain_morphology`, `test_12_dynamic_response`, `test_13_dielectric_cm`, `test_14_deposit_uniformity`, `test_15_rlt`, `test_16_ler`, `test_17_pattern_transfer`, `test_18_failure_modes`, `test_19_functionality`, `test_20_thermal` |
| `nanobot_kappa.py` | 2: `main`, `readout_kappa` |
| `nanobot_proofs.py` | 2: `check`, `main` |
| `nanobot_sort.py` | 2: `arrange`, `main` |
| `nanobot_standards.py` | 1: `main` |

### `tools/`

| module | top-level functions/consts/classes |
| :--- | :--- |
| `make_room_model.py` | 3: `_recipe_block`, `build_model`, `main` |
| `sc_release.py` | 1: `main` |
| `sc_room.py` | 6: `_close`, `_selftest`, `_verdict`, `checks`, `extract`, `main` |
| `seal_competitor_bench.py` | 1: `main` |
| `seal_risk_register.py` | 1: `main` |

## 3. Never-called internals (candidates: entry points, mains, dispatch registries)

From the AST pass; `main` on every runner is invoked by the `__main__` guard,
`test_*`/`calibrate_*` are dispatched via registries (`TESTS`, `build_manifest`).

- `nanobot_competitor_tests.test_01_localization` (line ~511)
- `nanobot_competitor_tests.test_02_stiffness` (line ~577)
- `nanobot_competitor_tests.test_03_pattern_fidelity` (line ~604)
- `nanobot_competitor_tests.test_04_yield` (line ~657)
- `nanobot_competitor_tests.test_05_throughput` (line ~689)
- `nanobot_competitor_tests.test_06_repeatability` (line ~731)
- `nanobot_competitor_tests.test_07_drift` (line ~748)
- `nanobot_competitor_tests.test_08_calibration_transfer` (line ~777)
- `nanobot_competitor_tests.test_09_defect_density` (line ~800)
- `nanobot_competitor_tests.test_10_alignment` (line ~822)
- `nanobot_competitor_tests.test_11_chain_morphology` (line ~846)
- `nanobot_competitor_tests.test_12_dynamic_response` (line ~868)
- `nanobot_competitor_tests.test_13_dielectric_cm` (line ~893)
- `nanobot_competitor_tests.test_14_deposit_uniformity` (line ~906)
- `nanobot_competitor_tests.test_15_rlt` (line ~935)
- `nanobot_competitor_tests.test_16_ler` (line ~944)
- `nanobot_competitor_tests.test_17_pattern_transfer` (line ~953)
- `nanobot_competitor_tests.test_18_failure_modes` (line ~973)
- `nanobot_competitor_tests.test_19_functionality` (line ~987)
- `nanobot_competitor_tests.test_20_thermal` (line ~1010)
- `nanobot_smallest_recipe.readback` (line ~123)

## 4. Truly dead code

Attribute-aware scan (Name + Attribute + kw occurrences): **zero** unreferenced
top-level names in the whole tree, except one —

- `nanobot_smallest_recipe.readback` (was line ~123): never called (all
  readbacks go through `NB.readback`, the bench head). Archived at
  `dead_code/smallest_recipe_readback.py`; review Minor-8.

Duplicated helpers that are EACH LIVE inside their own file (not dead):
`arrange` (sort + operation_sim), `map_room` (room_sim + start_run),
`ground_truth`/`dynamic_binary_waveform`/`grounded` (sensors + companions),
`_multilaterate` (sensors + competitor_tests).

## 5. The hub functions (most-called internals)

| target | called by N internals | folder |
| :--- | ---: | :--- |
| `math.hypot` | 36 | ? |
| `math.sin` | 34 | ? |
| `math.cos` | 32 | ? |
| `math.sqrt` | 25 | ? |
| `nanobot_plugin.coupling_model` | 23 | core |
| `nanobot_plugin._seal_report` | 21 | core |
| `math.exp` | 17 | ? |
| `numpy.zeros` | 15 | ? |
| `nanobot_sensors.grounded` | 15 | core |
| `nanobot_sensors.ground_truth` | 14 | core |
| `nanobot_plugin.coupling` | 13 | core |
| `math.log` | 13 | ? |
| `json.dumps` | 12 | ? |
| `numpy.array` | 11 | ? |
| `recipe_book.preflight` | 10 | ? |
| `hashlib.sha256` | 10 | ? |
| `engine.element` | 9 | ? |
| `nanobot_sensors.sense_echolocation` | 9 | core |
| `nanobot_sensors.sense_range_tracking` | 9 | core |
| `corpus_transport.corpus_concentration` | 8 | ? |
| `math.radians` | 8 | ? |
| `nanobot_sensors.sense_csi_phase` | 8 | core |
| `math.ceil` | 7 | ? |
| `nanobot_field_test.make_pattern` | 7 | core |
| `nanobot_sensors.node_field` | 7 | core |
| `nanobot_sensors.model_data` | 6 | core |
| `engine.Sample` | 6 | ? |
| `engine.forward_spectrum` | 6 | ? |
| `math.degrees` | 6 | ? |
| `nanobot_competitor_tests.ENDEMMEMBERS` | 6 | batteries |

## 6. The run pipelines (entry point → the chain)

```
plugins   nanobot_plugin  ──imports──▶ XRF/engine (frozen) + XRF/sniffer (seal)
          nanobot_sensors ──imports──▶ plugin + engine.forward/inversion
          nanobot_field_test ────────▶ plugin (Hebbian + 816D round-trip)

runs      simulations/* ──▶ plugin, sensors, field_test
          smallest_recipe ──▶ room_sim + phyllo recipe_book/corpus_transport
          growth_test ────▶ phyllo ship_growth_sim + phyllo_lsystem

batteries  standards ──▶ fleet ──▶ flash ──▶ field_test, operation_sim
           competitor_tests ──▶ operation_sim + engine.coil
           calibration ──▶ growth_test + sniffer.sniffer

tools      make_room_model ──▶ sensors → writes data/ROOM_MODEL.html
           sc_room ──▶ sensors (recompute vs HTML)   sc_release ──▶ release zip
           seal_* ──▶ plugin._seal_report ──▶ sniffer.receipt.seal
                                └── appends to data/NANOBOT_CHAIN.jsonl
```
