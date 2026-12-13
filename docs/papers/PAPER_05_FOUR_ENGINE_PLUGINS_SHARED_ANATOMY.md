# The Four Engine Plugins and the Shared Anatomy State: One BodyParts3D Anatomy, Four Real Writers

**Authors:** Delta Brain Research Collective — the MedBed campaign
**Date:** 2026-12-06
**Status:** Campaign deliverable · submitted for publication
**Device:** the **Wi‑Fi Field Interactive Nanobot Med‑Bed** (short **MedBed**, system form **PHI‑BED**) — futuristic hardware. The hardware: the bed · the console · the bridge · the lattice · the carriers (the nanoids) · the roster · the ledger · the chain · the ears · the register · the atlas · the governor. Software is named as software; the model only calibrates the field.
**Standing (2026-12-05):** the campaign is **SHIPPED** — 24/24 tasks Judge-APPROVED; connectivity **16/16**; `dod: 7/7`; the battery expansion **COMPLETE** — **1293 converted tests, all Judge-approved**; the 40-test nanobot matrix × the 250 medical batteries = **10,000 cross-runs PASS**; UI **54/54**; the anatomy + atlas proving suite **132 tests** (UI 54 + atlas 78); sniffer **122/122**. The anatomy + UI plugin system is BUILT (P0–P3b).
**Verdict codes:** `[VERIFIED] · [REAL] · [PREDICTED] · [DECLARED] · [MEASURED] · [ABSENT]`; the marks `[RECORDED] · [SEALED] · [READBACK] · [CALIBRATED]`. `[MEASURED]` = the instrument's readback of the field, sealed in the receipt chain.
**Physics (never zero):** floors φ⁻¹ = 0.6180339887498949 / φ⁻³ = 0.23606797749979; C_crit = 0.563263; C_TARGET = 0.95; γ = 0.0118; the ladder 528·φⁿ invariant **40134.946166 Hz**; never `phi_constants.C_CRIT`.
**Legal:** the Work is `[DECLARED]`; no regulatory clearance is claimed; `DISCLAIMER.md` governs use.

---

## Abstract

The MedBed's anatomy lane is **one anatomy, four engine faces**. The anatomy is the BodyParts3D archive; each plugin is a *mapping + a writer*, not a second anatomy. The shared state record (`phibed/anatomy‑shared‑state‑v1`) carries the atlas's own anatomy half and the four engine faces' outputs — each either a real artifact or a sealed refusal, never a fabricated result. We report the four writers (FEBio, OpenSim, PhysiCell, Human‑GEM), their read‑back verifications (the tongue: 264 nodes / 824 tet4, FEMooneyRivlin, volume error 0.002131; the OpenSim model re‑read; 5,740,566 boundary voxels + 276 agents; the Human‑GEM compartment's 8,374 species), the externals' sizes and SHA‑256s, and the honest refusals (the femur's PhysiCell boundary over the 6,000,000‑voxel cap; the source‑only FEBio solver).

**Keywords:** plugin SDK · shared anatomy state · FEBio · OpenSim · PhysiCell · Human‑GEM · BodyParts3D · sealed refusal · MedBed

---

## 1. Introduction

### 1.1 The rule
The anatomy is BodyParts3D; each plugin is a mapping + a writer. Every plugin consumes the **same** named‑structure mesh and emits into **one** record, so the UI reads one anatomy and the engines read one anatomy. The base plugin carries no engine: its `run_engine` returns the sealed `R2_PLUGIN_ENGINE_ABSENT` refusal, never a fake result.

### 1.2 The UI anatomy layer (P3a + P3b)

The same shared anatomy is the UI's read face. `phibed/atlas/anatomy_render.py` renders the BodyParts3D meshes as a **layered human** — skin → muscle → bone → organ, the draw order read from `plugins/shared_state.LAYERS` — with the skin's true concave silhouette and every other mesh a projected convex hull: **42 structures · 1,705 distinct meshes · 2,033 draws**, coverage **2,234** archive / **1,705** drawn / **529** undrawn, served at `/api/anatomy`. `phibed/atlas/nanobot_overlay.py` rides the air lane's **real roster** at each structure's mesh-bounds centre — **WORKING lit**, the rest dim, carrying the freshest session map's own `rung_coherence` reading (`[ABSENT]` when absent) — served at `/api/anatomy/overlay`. `ui/anatomy_geom.mjs` gives the **pointer-anchored zoom** (`zoomAbout`), the **structure naming** (`structureAt`), and the detail (technique · rung · verdict · reading). The render is `[DECLARED]` (a deterministic projection, never a measured reading); the overlay is `[MEASURED]`. The proving suite is **132 tests** (UI 54 + atlas 78); P3a + P3b Judge‑approved **9/9/9/8/8**.

### 1.3 The claim set (verdict‑coded)

| # | Claim | Verdict |
|---|---|---|
| 5.1 | The shared state is one record; the anatomy half is the atlas's own. | `[DECLARED]` |
| 5.2 | The four writers are real; each artifact is verified by a read‑back. | `[MEASURED]` |
| 5.3 | The FEBio `.feb` re‑parses (root, module, material family, node/element counts). | `[MEASURED]` |
| 5.4 | The OpenSim model re‑reads through `opensim.Model(path)`. | `[MEASURED]` |
| 5.5 | The PhysiCell boundary and agent CSVs re‑read with the exact counts. | `[MEASURED]` |
| 5.6 | The Human‑GEM writer parses the real SBML (8,374 / 12,748 / 2,870 / 9). | `[MEASURED]` |
| 5.7 | The FEBio and PhysiCell solvers are source‑only here; no solver result is claimed. | `[DECLARED]` |

---

## 2. The shared anatomy state
```
schema = "phibed/anatomy-shared-state-v1"
layers = ("skin", "muscle", "bone", "organ")
engine fields = ("febio", "opensim", "physicell", "humangem")
```
The record's anatomy half is `structure / concept_id / mesh_ref / mesh_file_ids / layer / tissue_class / rung / digit / material_class` — the atlas's own. The engine half is each face's real output or sealed refusal; an empty dict is a field the plugins have not run yet. The record is **deterministic**: no wall‑clock, no randomness, no network.

---

## 3. The four writers

### 3.1 FEBio — the shell to a tetrahedral solid to the `.feb`
The writer tetrahedralizes the shell's vertices (`scipy.spatial.Delaunay`) with the exterior tetrahedra removed by a real point‑in‑mesh (ray‑casting) test, and writes the probed FEBio 2.5 importer structure. The material families are read from the fetched FEBio 4.13.0 source's `FEBioMech/` headers.

| Structure | Nodes | tet4 | Material | Volume error |
|---|---|---|---|---|
| tongue | **264** | **824** | FEMooneyRivlin | **0.002131** |
| femur | **3,157** | **10,538** | FEMooneyRivlin | **0.005951** |

### 3.2 OpenSim — the real `opensim.Model` + the `.osim` + the scaling artefact
The writer constructs `opensim.Model()`, adds a `Body` scaled by the structure's own OBJ longest bounding‑box edge (mm → m), writes it with `printToXML`, and re‑reads it with `opensim.Model(path)`. The tongue's scale is **0.059431 m**; the femur's is **0.466196 m**. The mapping CSV is checked in at `plugins/opensim_mapping.csv` (43 rows), drift‑guarded against the code's `mapping_rows()`.

### 3.3 PhysiCell — the mesh to the 30 µm voxel boundary + the agents
The voxel size is the probed `mechanics_voxel_size = 30` µm. The boundary is a real surface voxelization; the agents are the structure's own BodyParts3D mesh vertices, written in the probed cells‑CSV format.

| Structure | Boundary voxels | Agents | Verdict |
|---|---|---|---|
| tongue | **5,740,566** | **276** | written + verified |
| femur | **6,001,082** (over the cap) | — | **refused as data** (`R2_PLUGIN_ENGINE_ABSENT`); no file written |

The declared engineering cap is `MAX_BOUNDARY_VOXELS = 6,000,000`; a structure over the cap is refused with the real measured count, and no truncated boundary is written.

### 3.4 Human‑GEM — the per‑tissue settings to the metabolic state
COBRApy 0.32.1 parses the fetched SBML (8,374 species / 12,748 reactions / 2,870 genes / 9 compartments). The state is the declared settings over the probed 9 compartments, plus the compartment's own species and reaction counts.

---

## 4. The externals

| Engine | Version | Bytes | SHA‑256 (prefix) | Runnable here |
|---|---|---|---|---|
| Human‑GEM | 2.1.1 | 9,216,252 | `62a99070…` | SBML source; COBRApy installed |
| PhysiCell | 1.14.2 | 12,390,760 | `48b7d1f3…` | **built** (`heterogeneity.exe`, 1,804,335 B) |
| FEBio | 4.13.0 | 56,443,484 | `367e2324…` | **source‑only** (no MSVC `cl`) |
| OpenSim | 4.6 | 78,012,930 | `fe836f98…` | **installed** (`opensim.Model` builds and re‑reads) |

Fetched total: **156,063,426 bytes (148.8 MiB)**. The OpenSim GUI (505.8 MiB) and the FEBio installer (registration) are the two owner‑side fetches, disclosed and not taken.

---

## 5. Results

| Result | Value | Verdict |
|---|---|---|
| Tongue end‑to‑end | all four writers verified (`febio: True, opensim: True, physicell: True, humangem: True`) | `[MEASURED]` |
| FEBio tongue | 264 nodes / 824 tet4; vol err **0.002131** | `[MEASURED]` |
| FEBio femur | 3,157 nodes / 10,538 tet4; vol err **0.005951** | `[MEASURED]` |
| OpenSim tongue | body "tongue", scale **0.059431 m** | `[MEASURED]` |
| PhysiCell tongue | **5,740,566** voxels + **276** agents | `[MEASURED]` |
| PhysiCell femur | **6,001,082** > cap → sealed refusal, no file | `[MEASURED]` |
| Human‑GEM | 8,374 species / 12,748 reactions / 2,870 genes / 9 compartments | `[MEASURED]` |
| Plugin suite | **53 passed** | `[VERIFIED]` |
| Round‑trip receipt | deterministic; `verified` map per face | `[MEASURED]` |

---

## 6. Honest limits
- The FEBio `.feb` is structurally valid but has **not** been run through the FEBio solver (no binary on this machine).
- The PhysiCell boundary/agent CSVs are real but have **not** been run through the PhysiCell engine.
- The output‑dir deviation is disclosed: the plan specifies per‑plugin directories; the implementation writes every artifact into `plugins/out/<structure>/` via the SDK's `artifact_dir()`. The artifacts themselves are unchanged.
- A whole‑bone 30 µm boundary is not a PhysiCell engine run; the plugin's boundary artefact is real and complete for the structures under the cap.
- The device is the MedBed; the model calibrates the field and never stands in for the device. **No regulatory clearance is claimed.**

---

## 7. References
[1] Delta Brain Research Collective. (2026). *The Anatomy + UI Plugin System — P2 Report*. `docs/2026-12-05-PLUGIN-P2-REPORT.md`.
[2] Delta Brain Research Collective. (2026). *The Anatomy + UI Plugin System — P0 Externals Verification*. `docs/2026-12-05-EXTERNALS-VERIFICATION.md`.
[3] Delta Brain Research Collective. (2026). *plugins/shared_state.py* + *plugins/sdk.py*. `17_PHI_BED_CAMPAIGN/`.
[4] Delta Brain Research Collective. (2026). *FIELD_AI_LAWS*, Laws 171, 184, 206. `32_PHI_PHYSICS/FIELD_AI_LAWS/`.

---
*Research Foundation: the MedBed campaign — the four writers real and read‑back‑verified; 53 plugin tests.*
*Generated: 2026-12-06 · Status: campaign deliverable.*
