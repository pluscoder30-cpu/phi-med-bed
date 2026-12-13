# PHI-BED BUILD CAMPAIGN — MAP.md

**Status:** MAPPER DELIVERABLE · 2026-11-09 · Agent 2 (Mapper) · rev 2 (the shipped build — the build-fresh list is now BUILT; the built state is `SYSTEM_MAP.md`)
**Updated: 2026-12-05** — the campaign is **SHIPPED** (24/24 tasks Judge-APPROVED; connectivity **16/16**, commit `29150ce`; `dod: 7/7`). The battery expansion is **complete** — **1293 converted tests, all Judge-approved** (families A–J **535** + quotas Q1–Q4 **758**); the **40-test nanobot matrix × the 250 medical batteries = 10,000 cross-runs PASS**; UI **54/54**; the anatomy + atlas proving suite **132 tests** (UI 54 + atlas 78); sniffer **122/122**.
**Device:** the Wi‑Fi Field Interactive Nanobot Med‑Bed (**MedBed** · system form **PHI‑BED**) — a futuristic field med-bed.
**Legal:** the Work is `[DECLARED]`; no regulatory clearance is claimed; `DISCLAIMER.md` (no liability) governs use; `LICENSE.md` is the Dual License; the marks **MedBed™** / **MedBed Nanoids™** / **Meldoid™** are the Owner's and are not licensed by the Dual License.
**Governing:** `17_PHI_BED_CAMPAIGN/PLAN.md` (rev 2) · `16_GLOBAL_TECH_CONVERSION/05_WAVE_CLI_DEVICE.md` (PRIMARY) · `XRF/DOCUMENTS/ARCHITECTURE.md` (template) · `em-feild/README.md` (stack).
**Verdict codes:** `[VERIFIED]` = read the file this session, cited by `file:line` or function · `[REAL]` = a real sensor/dataset feature read this session · `[PREDICTED]` = a falsifiable claim, not yet run · `[DECLARED]` = the declared law, map, or constant — the work's standing · `[MEASURED]` = the instrument's readback of the field: measured, and sealed in the receipt chain. The model calibrates the field; it never simulates the device · `[ABSENT]` = absent, spoken, never invented. The battery's honest register adds `[GAP]`, `[QUIET]`, `[REFUTED]`.
**Method:** every reuse row below was produced by reading the named module. No module is named that was not opened. Where the plan asserts a reuse that the code contradicts, the contradiction is stated and a corrected decision is given.

---

## 1. Per-part asset table (PT1–PT7)

### PT1 — Wave generator (`gen/gen_phi_one.py` + `PHI_ONE_MASTER.wav`) — **BUILT**

| Reused asset (full path) | Decision | Interface contract | Gap |
|---|---|---|---|
| `32_PHI_PHYSICS/em-feild/phi_constants.py` | IMPORT AS-IS | `PHI`, `PHI_INV`, `PHI_SQ`, `C_EMERGENCE`, `BASE_FREQUENCY`, `phi_ladder(f0=528, n=…)` | no `LADDER_INVARIANT_HZ`, no `KAPPA_FULL` |
| `32_PHI_PHYSICS/XRF/engine/phi_laws.py` | IMPORT AS-IS | `ladder_frequencies(f0=528.0, n=10)` → 10 rungs, invariant asserted inside; `LADDER_INVARIANT_HZ = 40134.946166` | — |
| `32_PHI_PHYSICS/XRF/FIRMWARE/xrf_portable/tools/gen_metal_table.py` | WRAP (pattern) | `sys.path` bootstrap → import the register → emit a `DO NOT EDIT BY HAND` artifact → `main() -> int` | — |
| `32_PHI_PHYSICS/med-bed/04_GENOME_DATA/frequency_gene_mapping/frequency_gene_analysis.py` | ADAPT (data only) | the `FREQUENCY_SIGNATURES` dict | a **script** — do not import |
| `…/05_CURATIVE_DESIGN_PRECISION_MEDICINE/master/GENE_HARMONIZATION_MASTER_KEY.md` | ADAPT (data) | 4 gene classes; 20-frequency table | see §7 R6 |
| `…/02_CORE_FREQUENCY_PROTOCOLS/root_docs/19_COMPLETE_COMPENDIUM.md` | ADAPT (data) | φ-ladder table; ALL-HEALING amplitude ladder; disease→Hz | ladder Hz values rounded |
| `…/03_DICTIONARY_MEDICINE/phi_sound_music/48_PHI_MUSIC/01_PHI_COMPOSITION_RULES.md` | ADAPT (rules) | climax 61.8%; verification tolerances | — |
| `…/12_AUDIO_ASSETS/frequency_audio/` | PRIOR ART | `phi_final_v5_results.json` | — |

**Gap built fresh:** `gen/gen_phi_one.py`, `wave/PHI_ONE_MASTER.wav`, `gen/PHI_ONE_MANIFEST.md` — **BUILT**. **Note [VERIFIED]:** the 10-rung ladder and its invariant assertion live in `engine/phi_laws.py`, not in `em-feild/phi_constants.py`.

### PT2 — `phibed` CLI core — **BUILT**

| Reused asset | Decision | Interface contract | Gap |
|---|---|---|---|
| `XRF/sniffer/session.py` | WRAP | lifecycle pattern: build a payload dict carrying `schema`/`model`/`provenance`/`honesty`, then seal | `full_session()` stays behind |
| `XRF/sniffer/cli.py` | WRAP | argparse sub-command pattern; three-stage display printer; seal/verify wiring | — |
| `XRF/engine/biochannel.py` | IMPORT AS-IS | `read_tissue_channel(feed, crust_ppm)` → `TissueChannelReport.rows`, `.gates` | — |
| `XRF/sniffer/receipt.py` | EXTEND | `Signer`, `seal`, `verify_receipt`, `verify_chain`, `ReceiptChain` | schema/instrument hardcoding — §7 R4 |

**Gap built fresh:** `phibed/cli.py`, `phibed/receipts/chain.py` — **BUILT**. **Hazard [VERIFIED]:** an AS-IS import of `receipt.py` would stamp `xrf-sniffer` on phibed receipts — the module is extended, not imported raw. **Lazy-import [VERIFIED]:** PT2's `battery` command imports `battery.f_tests` **inside** the command handler.

### PT3 — Ears — **BUILT**

| Reused asset | Decision | Interface contract | Gap |
|---|---|---|---|
| `XRF/engine/biochannel.py` + `metals.py` | IMPORT AS-IS | `metals.registry()`, `metal(x)`, `dropped_from_registry()`, `NONMETAL_EXCLUSIONS` | — |
| `XRF/sniffer/session.py::wifi_witness` | WRAP | `wifi_witness(capture_path=None)` → `{kind, path, sha256, bytes, frames, channels}` or `None` | XRF-relative path; transitive-import warning |
| `XRF/sniffer/air.py` | WRAP (pattern) | `AirReading` dataclass + drop-record grammar | the network fetchers stay behind |
| `…/07_ANNIKA_ARCHIVE_SALVAGE/scanners/` | ADAPT (one module) | `frequency_scan.py::_infer_dt`, `_fft_peaks` | demo scripts; do not import the directory |

**Gap built fresh:** `phibed/ears/{wifi_ear,telemetry_ear,xrf_ear,mag_ear,wave_ear}.py` — **BUILT**.

### PT4 — Box / lock / grid — **BUILT**

| Reused asset | Decision | Interface contract | Gap |
|---|---|---|---|
| `em-feild/phi_fdtd.py` | WRAP | `PhiFDTD(nx, ny, dx, kappa_phi, c_vacuum, sponge_x, sponge_y)`; `.step()`; `.inject_soft_source`; `.inject_plane_source`; `.coherence_field_speed`; `.energy` | **2D TMz only** |
| `em-feild/phi_antenna.py` | IMPORT AS-IS | `array_factor`, `phi_spacings`, `array_gain_comparison` | Law 2900 **DEVIATION** (measured 0.9999999999999998 vs 1.618) |
| `03_EMITTER_ARCHITECTURE.md` §4 | ADAPT (math) — **V2/deferred** | zero-forcing `w = Hᴴ(εI + HHᴴ)⁻¹`; φ-quantized phase sheet | — |

**Gap built fresh:** `phibed/box/{lock,grid}.py` — **BUILT**. **Deferred to V2:** `phibed/box/{zf_walls,mag_floor,phi_sheet}.py` are designed, not in the PT4a build list.

### PT5 — Drive + rung law — **BUILT**

| Reused asset | Decision | Interface contract | Gap |
|---|---|---|---|
| `em-feild/phi_coil.py` | IMPORT AS-IS | `phi_ladder_field`, `solenoid_field`, `coupled_chain_amplification` | — |
| `em-feild/super_field.py` | IMPORT AS-IS | `ladder_design`, `target_field`, `single_coil_design` | — |
| `XRF/engine/coil.py` | IMPORT AS-IS | `channels()` → 10 × `Channel(rung, f_hz, …, drive_scale=PHI_INV**k)` | — |
| `04_DEVICE_DESIGN.md` §3 | ADAPT | compiler gate order: q-guard → cap → D-cap → duty → serve | `EXPOSURE_CAP` was a declared symbol only — now implemented |
| `10_AGENT_HEALING_PROTOCOLS/gaia_unity/healing_transmission.py` | ADAPT (constant) | `COHERENCE_TARGET = 0.95`, `C_THRESHOLD = 0.563263` | not importable from that path — §7 R3 |

**Gap built fresh:** `phibed/drive/{rung_law,play_scheduler,chapter_map,exposure_cap_table}.py`, `prescription_compiler.py`, `waveform_synth.py` — **BUILT**.

### PT6 — DNA register — **BUILT**

| Reused asset | Decision | Interface contract | Gap |
|---|---|---|---|
| `…/frequency_gene_analysis.py` | ADAPT (data) | `FREQUENCY_SIGNATURES` | a script |
| `…/GENE_HARMONIZATION_MASTER_KEY.md` | ADAPT (data) | 4 classes; 20 freqs | — |
| `…/19_COMPLETE_COMPENDIUM.md` | ADAPT (data) | disease→Hz table | — |
| `XRF/engine/metals.py` | WRAP (pattern) | `registry()`, `dropped_from_registry()`, `NONMETAL_EXCLUSIONS`, `FERROUS_ZS` | — |
| `XRF/engine/phi_laws.py` | IMPORT AS-IS | `ppm_of`, `concentration_phi`, `phi_motion`, `KAPPA_FULL` | — |
| `XRF/engine/floor_register.py` | IMPORT AS-IS | `register(kappa, mdl_by_ug, scan)` → rows carrying `stage`, `quantized_ug_cm2`, `degenerate_limit_ug_cm2` | — |
| `XRF/sniffer/cli.py` | WRAP | three-stage display printer | — |

**Gap built fresh:** `phibed/register/dna_register.py` — **BUILT**. `floor_register.py` is the exact three-stage grammar.

### PT7 — Batteries + receipts — **BUILT**

| Reused asset | Decision | Interface contract | Gap |
|---|---|---|---|
| `XRF/sniffer/receipt.py` | EXTEND | `seal`, `verify_receipt`, `verify_chain`, `ReceiptChain`, `Signer`, `receipt_hash`, `body_bytes` | schema/instrument hardcoding — §7 R4 |
| `XRF/sniffer/qcbattery.py` | WRAP (pattern) | the `b1…b10` item-function pattern, `run_battery` composition | hardcodes XRF anchors |
| `XRF/sniffer/selfcheck.py` | WRAP (pattern) | `run_selfcheck(verbose)` → `{ok, checks, trust_mode, trust_alg}` | — |

**Gap built fresh:** `battery/f_tests.py`, `phibed/receipts/chain.py` — **BUILT**.

### The anatomy + UI plugin assets — **BUILT (P0–P3b)**

| Asset | Decision | Interface contract | Gap |
|---|---|---|---|
| `med-bed/datasets/bodyparts3d` (2,234 OBJ meshes) | IMPORT (the anatomy source of truth) | the archive's own `FJ`/`BP`/`FMA` ids + spoken names | restored 2026-12-05 |
| Human-GEM v2.1.1 (SBML) | FETCH + PARSE | 8,374 species / 12,748 reactions / 2,870 genes / 9 compartments | COBRApy installed (0.32.1) |
| PhysiCell 1.14.2 (C++ source) | FETCH + BUILD | `BioFVM/` + `core/PhysiCell.h`; `mechanics_voxel_size = 30` µm | builds (Makefile, `heterogeneity.exe`); solver not run |
| FEBio 4.13.0 (C++ source) | FETCH | the importer's `.feb` section/element/parameter grammar | source-only here (no MSVC `cl`) |
| OpenSim 4.6 (Python wheel) | FETCH + INSTALL | `opensim.Model` builds and re-reads | — |

**Gap built fresh:** `plugins/shared_state.py`, `plugins/sdk.py`, `plugins/anatomy.py`, `plugins/febio.py`, `plugins/opensim.py`, `plugins/physicell.py`, `plugins/humangem.py`, `plugins/externals.py`, `plugins/opensim_mapping.csv` — **BUILT (P0+P1 Judge-approved; P2 writers real, read-back-verified)**. The UI anatomy layer is **BUILT (P3a + P3b Judge-approved 9/9/9/8/8)**: `phibed/atlas/anatomy_render.py` (the layered render, `/api/anatomy`), `phibed/atlas/nanobot_overlay.py` (the roster overlay, `/api/anatomy/overlay`), `ui/anatomy_geom.mjs` (the pointer zoom + the structure naming + the detail).

---

## 2. The XRF reuse block

**Imported by the phibed CLI [VERIFIED]:**

| Module | Import name | Decision | What phibed calls |
|---|---|---|---|
| `XRF/engine/biochannel.py` | `engine.biochannel` | IMPORT AS-IS | `TissueFeedRow`, `read_tissue_channel`, `phi_motion` |
| `XRF/engine/metals.py` | `engine.metals` | IMPORT AS-IS | `registry`, `metal`, `dropped_from_registry` |
| `XRF/engine/phi_laws.py` | `engine.phi_laws` | IMPORT AS-IS | `ladder_frequencies`, `phi_motion`, `ppm_of`, `KAPPA_FULL` |
| `XRF/engine/coil.py` | `engine.coil` | IMPORT AS-IS | `channels`, `Channel`, `sweep_coin` |
| `XRF/engine/floor_register.py` | `engine.floor_register` | IMPORT AS-IS | `register`, `element_row`, `floor_ppm` |
| `XRF/sniffer/receipt.py` | `sniffer.receipt` | EXTEND | `Signer`, `seal`, `verify_receipt`, `verify_chain`, `ReceiptChain` |
| `XRF/sniffer/session.py` | `sniffer.session` | WRAP | `wifi_witness` (lifecycle pattern only) |
| `XRF/sniffer/qcbattery.py` | `sniffer.qcbattery` | WRAP | the item-function pattern |
| `XRF/sniffer/air.py` | `sniffer.air` | WRAP | `AirReading` shape + drop-record grammar |
| `XRF/sniffer/selfcheck.py` | `sniffer.selfcheck` | WRAP | the `run_selfcheck` pattern |
| `XRF/FIRMWARE/xrf_portable/tools/gen_metal_table.py` | — | PATTERN | the deterministic-generation pattern |

**Stays behind [VERIFIED]:** the sniffer's feed-fetch chain (network + TTL cache) is NOT reused — the wave file replaces the feed; `sniffer/session.py::full_session`; the XRF command bodies; `qcbattery` item internals; the feed composition model.

---

## 3. The em-feild reuse block

| Module | Decision | What phibed calls | Verified anchor |
|---|---|---|---|
| `em-feild/phi_constants.py` | IMPORT AS-IS | `PHI`, `PHI_INV`, `PHI_SQ`, `C_EMERGENCE`, `MU_0`, `EARTH_B`, `BASE_FREQUENCY`, `phi_ladder` | — |
| `em-feild/phi_fdtd.py` | WRAP (box/grid solver) | `PhiFDTD`, `.step()`, `.inject_soft_source`, `.inject_plane_source`, `.coherence_field_speed`, `.energy` | classical limit 0.7569 % error |
| `em-feild/phi_coil.py` | IMPORT AS-IS (ladder math) | `phi_ladder_field` → `ladder_sum`; `solenoid_field` | 8-segment `ladder_sum = 2.5623058987` |
| `em-feild/super_field.py` | IMPORT AS-IS | `ladder_design`, `target_field`, `single_coil_design` | 250 µT target, `verified: true` |
| `em-feild/phi_antenna.py` | IMPORT AS-IS (array factor) | `array_factor`, `phi_spacings`, `array_gain_comparison` | Law 2900 DEVIATION (`law2900_pass: false`) |
| `em-feild/run_all.py` | WRAP (pattern) | the stage-runner + `validation/*.json` emitter pattern | — |

**Anchor bindings [VERIFIED]:** `C_CRIT := 0.563263` (Law 183/195) — **never import `phi_constants.C_CRIT`** (0.618). phibed asserts at import:
```
assert phi_constants.C_EMERGENCE == engine.constants.C_CRIT == 0.563263
```

---

## 4. The register sourcing block

| Source | Exact citation | What it supplies |
|---|---|---|
| `frequency_gene_analysis.py` | `FREQUENCY_SIGNATURES` (`:25-106`) | the gene↔Hz rows (66/174/360/528/201/415 + HME) |
| `GENE_HARMONIZATION_MASTER_KEY.md` | 4-class table (`:39-45`) | Immune 174 (FOXP3/IL10/TNF); Structural 528→201 (COL1A1/ACAN/COMP) |
| Same file | 20-frequency table (`:68-90`) | 66 Hz "ALL 6 conditions"; 174 Hz RA; 201 Hz structural; 415 Hz HME; 528 Hz "100% across ALL 6" |
| `19_COMPLETE_COMPENDIUM.md` | 15-disease table (`:256-272`) | condition → healing Hz |
| Same file | φ-ladder table (`:68-79`) + invariant (`:81`) | rungs 0–9; `freq(n) × depth(n) = 528·φ⁹ = 40,134.946` |
| Same file | ALL-HEALING ladder (`:284-295`) | `A_n = φ⁻ⁿ·A_0` |
| `04_DEVICE_DESIGN.md` §2.2 | gene-shift pairs (`:58-62`) | 66 = \|594−528\|; 174 = \|702−528\|; 360 = \|888−528\|; 415 = \|943−528\|; 528 = \|1056−528\| |

**The flagged convention [VERIFIED]:** `04_DEVICE_DESIGN.md:59` labels 174 Hz "bone/COL1A1"; the gene sheet maps 174 Hz to immune genes and places COL1A1 at 528 Hz (tissue) and 201 Hz (bone). The register carries **immune-174** and **structural-201** as separate rows.

**Arithmetic verified:** 528·φ⁷ = 15330.19 Hz; 528·φ⁸ = 24804.76 Hz; 528·φ⁹ = 40134.946166 Hz; 7.83·φ⁶ = 140.5036 Hz; 190/250 = 76 %.

---

## 5. Dependency graph + topological build order

**PLAN.md's gate:** `PT1 → PT6 → PT3 → PT4a → PT5 → PT4b → PT2 → PT7`.

**Verified constraint graph:**

- PT1: no PT-part dependency.
- PT6: no PT-part dependency (parallelizable with PT1/PT3).
- PT3: PT1 (the wave ear reads the manifest) + the declared ear contract.
- PT4a: PT3 (ears), `phi_fdtd`, `phi_antenna`.
- PT5: PT1 (manifest), PT4a (lock/grid), PT6 (register), PT3 (floor-read).
- PT4b: PT5 (drive table) + PT4a (voxel table).
- PT7 splits: `receipts/chain.py` depends only on `sniffer/receipt.py`; `battery/f_tests.py` depends on all parts including PT2's CLI.
- PT2: all parts, including PT7's chain.

**Corrected build order (the build's actual order):**
`PT1 → PT6 → PT3 → PT4a → PT5 → PT4b → PT7a(receipts/chain) → PT2 → PT7b(battery/F1–F8)`

**Verdict:** the plan's order is a valid linearization except at the PT2/PT7 boundary, where the real code forces the split. **The build landed in this order.**

---

## 6. Build-fresh list — **all BUILT**

Everything below **now exists** at the campaign root.

| File | What it does | Status |
|---|---|---|
| `phibed/cli.py` | the console surface (`COMMANDS`); state machine with no OFF state; stop = rung-0 | BUILT |
| `phibed/ears/*.py` | the five software ears | BUILT |
| `phibed/box/{lock,grid,receipt}.py` | the software box | BUILT |
| `phibed/drive/*.py` | the rung law, scheduler, chapter map, cap table, compiler, synth, meter | BUILT |
| `phibed/register/*.py` | the DNA register, gene tables, helix, seed, carrier | BUILT |
| `phibed/receipts/chain.py` | the phibed-schema receipt chain | BUILT |
| `battery/f_tests.py` | F1–F8 falsifiers | BUILT |
| `gen/gen_phi_one.py` + `wave/PHI_ONE_MASTER.wav` + `gen/PHI_ONE_MANIFEST.md` | the deterministic 60-min master + manifest | BUILT |
| `phibed/session_map.py` · `plan_ledger.py` · `nanoid/` · `agreement.py` · `verify_delta.py` · `safety.py` · `orchestrate.py` · `manual.py` · `voice/` · `connectivity.py` | the FULL-CONNECTION + DoD subsystems | BUILT |
| `plugins/*` | the anatomy + UI plugin system | BUILT (P0–P3b) |
| `phibed/atlas/` | the 43 structures + the BodyParts3D address book + the display | BUILT |

**`exposure_cap_table.py` is ONE module, not two.** **`duty_cycle_gate.py` is correctly absent** — in wave mode the duty gate is *encoded in the file*.

---

## 7. Risk register

| # | Hazard | Evidence | Mitigation |
|---|---|---|---|
| R1 | **Annika scanners print at import** | module-level `print` | do not import; extract only `frequency_scan.py::_infer_dt`/`_fft_peaks` |
| R2 | **`C_CRIT` is bound, not picked** | `phi_constants.C_CRIT` = 0.618 | bind `C_CRIT := 0.563263`; assert at import |
| R3 | **`healing_transmission.py` not importable** | imports two missing modules | use the `AGENTS/gaia-unity/` copy or vendor |
| R4 | **Receipt EXTEND must override 9 hardcodes** | schema/instrument/units/genesis/entity | `phibed/receipts/chain.py` extends |
| R5 | **Hardcoded XRF-relative paths** | `session.py:84`; `qcbattery.py` | copy the pattern; pass explicit paths |
| R6 | **Master-key formula column inconsistent** | `:74/:75/:80` | cite Hz + Verified By |
| R7 | **Gene-mapping scripts not importable** | module-level prints; hardcoded paths | extract `FREQUENCY_SIGNATURES` |
| R8 | **Law 2900 deviation** | ratio 0.9999999999999998 vs 1.618 | the lock sim must not claim φ-array gain |
| R9 | **PhiFDTD is 2D TMz only** | 2D arrays | declare the voxel D-cap a projection; ZF stays V2 |
| R10 | **`biochannel` gate namespace collision** | `G1_never_zero`…`G4_adjacent_class` | phibed gates named LOCK/BOX/REGISTER/BIOCOUPLE |
| R11 | **`EXPOSURE_CAP` had no implementation** | declared symbol only | build `phibed/drive/exposure_cap_table.py` — **BUILT** |
| R12 | **Empty / duplicate scanner files** | `trainheal.py` = 0 lines | do not glob-import |
| R13 | **`np.random.seed` pollution** | `pure_software_frequency_scanner.py:105` | never import; use `default_rng` |
| R14 | **Generic top-level package collision** | `engine`, `sniffer`, flat `phi_*.py` | bootstrap `sys.path`; assert resolved `__file__` |

---

## 8. Honest register

| Claim | Status |
|---|---|
| Every module named in §1-§3 was read; citations are `file:line` or function | [VERIFIED] |
| XRF feed-fetch chain not reused; the wave file replaces the feed | [VERIFIED] |
| `em-feild` ladder math is the generator's source of truth | [VERIFIED] |
| Register rows traced to exact tables/rows | [VERIFIED] |
| Build order PT1→PT6→PT3→PT4a→PT5→PT4b→PT7a→PT2→PT7b holds | [VERIFIED] — the build landed in this order |
| PT2 `battery` command imports `battery.f_tests.py` lazily | [VERIFIED] |
| `phibed/`, `gen/`, `wave/` did not exist | [VERIFIED] at mapping time — **now BUILT** |
| F1/F4 numeric pass criteria | [VERIFIED] — F1–F8 8/8 (61/61) on the full master |
| Zero-forcing walls, 3D box, multi-output playback | [DECLARED]/V2 |
| Gate namespaces `phibed` vs XRF `biochannel` | [DECLARED] SEPARATE — never conflated |
| The anatomy + UI plugin system | [VERIFIED] — the four externals SHA-verified; the writers run real artifacts; the UI render + overlay + zoom are BUILT (P3a + P3b) |
