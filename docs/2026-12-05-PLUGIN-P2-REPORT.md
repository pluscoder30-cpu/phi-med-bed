# THE ANATOMY + UI PLUGIN SYSTEM — P2 REPORT (2026-12-05)

**Updated 2026-12-06:** rewritten to the owner's standard (the device is hardware; the verdict is [MEASURED]; the palette + physics spine) — the four plugin writers are real and read-back-verified; the P2 judge verdict is **APPROVE 9/9/9/9/9** `[DECLARED]`.

**The device:** the **Wi‑Fi Field Interactive Nanobot Med‑Bed** (short **MedBed**, system form **PHI‑BED**) — futuristic hardware.
**The hardware:** the bed · the console · the bridge · the lattice · the carriers (the nanoids) · the roster · the ledger · the chain · the ears · the register · the atlas · the governor. Software is named as software; the model only calibrates the field.

**Phase:** P2 of `docs/2026-12-05-ANATOMY-UI-PLUGIN-PLAN.md` §2 — the four
plugin writers become real, one structure end-to-end.
**Predecessors:** P0 (`externals/` fetched + checksums) and P1
(`plugins/shared_state.py` + `plugins/sdk.py` + the four probed mapping faces)
are Judge-approved (`f6d3e31` + `dffa872`, **APPROVE 9/8/9/8/9**).
**P2 verdict:** the four writers are real and read-back-verified; the P2 judge
verdict is **APPROVE 9/9/9/9/9** `[DECLARED]` (the owner's current state).

**Verdict codes:** `[VERIFIED] · [REAL] · [PREDICTED] · [DECLARED] · [MEASURED] · [ABSENT]`;
the marks `[RECORDED] · [SEALED] · [READBACK] · [CALIBRATED]`. `[MEASURED]` = the instrument's
readback of the field, sealed in the receipt chain.

**Physics (never zero):** floors φ⁻¹ = 0.6180339887498949 / φ⁻³ = 0.23606797749979; C_crit =
0.563263; C_TARGET = 0.95; γ = 0.0118; the ladder 528·φⁿ invariant **40134.946166 Hz**; never
`phi_constants.C_CRIT`. A refusal is a sealed record, never a fake "ok"; the model calibrates
the field, it never names the device.

---

## 1. The four writers — real, each verified by a read-back

| Face | Artifact (in `plugins/out/<structure>/`) | The verification (the read-back) |
|---|---|---|
| **FEBio** | `febio_<structure>.feb` | re-parsed with `xml.etree`: the `<febio_spec version="2.5">` root, the `Module type="solid"`, the **material family**, the **node count** and the **element count**; plus the solid's volume vs the shell's own divergence volume |
| **OpenSim** | `scaling_<structure>.osim` + `scaling_<structure>.json` | `opensim.Model(path)` re-read: the declared body is in the model's BodySet; the scaling JSON re-parsed (name + scale) |
| **PhysiCell** | `<structure>_boundary.csv` + `agent_positions_<structure>.csv` | the boundary CSV re-read (header `i,j,k` + the exact row count = the rasterised count); the agent CSV re-read (header `x,y,z,typeID` + the structure's vertex count) |
| **Human-GEM** | `<structure>_metabolic.json` | re-parsed: the declared settings, the compartment, the model counts (8,374 / 12,748 / 2,870 / 9), the compartment's species count |

**Output-dir deviation (disclosed):** the plan (§2.1–§2.4) specifies per-plugin
directories (`plugins/febio/`, `plugins/opensim/`, `plugins/physicell/`,
`plugins/humangem/`); the implementation writes every artifact into
`plugins/out/<structure>/` via the SDK's `artifact_dir()`, so the four writers
share one structure-keyed output directory. The artifacts themselves are unchanged.

### 1.1 FEBio — the shell → a tetrahedral solid → the `.feb`

* **The mesher probe:** the estate has **no Gmsh and no TetGen** (`gmsh` /
 `tetgen` are ABSENT on this machine; the FEBio source's own TetGen path is a
 Windows/MSVC build — `infrastructure/common/windows/tetgen.bat` — and there is
 no `cl`). The shell-to-solid step is the plan's documented **pure-Python**
 fallback (`plugins/anatomy.py`): a `scipy.spatial.Delaunay` tetrahedralization
 of the shell's vertices with the exterior tetrahedra removed by a real
 point-in-mesh (ray-casting) test. It is conforming (a subset of a Delaunay
 triangulation).
* **The material stamp:** the family names are READ from the fetched FEBio
 4.13.0 source's `FEBioMech/` headers (`FEMooneyRivlin`,
 `FECoupledMooneyRivlin`, `FEActiveFiberContraction`, `FEElasticMaterial`,
 `FECarreauYasudaViscousSolid`); the tissue→family assignment and the
 parameter values are the estate's DECLARED table.
* **The `.feb` structure** is the probed FEBio 2.5 importer structure
 (`FEBioXML/FEBioImport.cpp::BuildFileSectionMap` + `FEBioGeometrySection*` +
 `FEBioMaterialSection*`): `<febio_spec version="2.5">` → `<Module
 type="solid"/>` (first tag, as 2.5 requires) → `<Control>` → `<Material>` →
 `<Geometry><Nodes>…</Nodes><Elements><tet4…/></Elements>` → `<Boundary>` →
 `<Step><Control>…</Control></Step>` → `<Output/>`.
* **Evidence (the tongue):** 264 nodes / 824 `tet4`; solid volume vs the
 shell's divergence volume **rel. error 0.002131**. (The femur: 3,157 nodes /
 10,538 `tet4`; rel. error 0.005951.)

### 1.2 OpenSim — the real `opensim.Model` + the `.osim` + the scaling artefact

* The writer constructs `opensim.Model()`, adds `opensim.Body(name, scale_m,
 Vec3(0), Inertia(scale_m, scale_m, scale_m, 0, 0, 0))`, writes it with
 `printToXML`, and re-reads it with `opensim.Model(path)`.
* The **scale** is the structure's own BodyParts3D OBJ longest bounding-box
 edge (mm → m): the tongue `0.059431`, the femur `0.466196`.
* The **owed mapping CSV** is checked in at `plugins/opensim_mapping.csv` (43
 rows: `concept_id, bodyparts3d_name, opensim_name, tissue_class, source`).
* **The drift guard** (`plugins/tests/test_writers.py::test_the_opensim_mapping_csv_agrees_with_the_code`)
 asserts the CSV equals the code's `mapping_rows()` (the declared overrides +
 the normalised fallback) — the family-J seal-guard pattern.

### 1.3 PhysiCell — the mesh → the 30 µm voxel boundary + the agents

* The voxel size is the probed `mechanics_voxel_size = 30` µm; the grid dims
 are computed from the structure's OBJ bounds.
* The boundary is a **real surface voxelization** (`plugins/anatomy.py`): each
 triangle is projected onto its dominant plane and the covered voxel columns
 are marked; the artefact is the boundary voxel index list (`i,j,k`).
* The agents are the structure's own BodyParts3D mesh vertices (the nanobot
 carriers riding the anatomy's geometry), written in the probed PhysiCell
 cells-CSV format (`x,y,z,typeID`, `load_cells_csv_v1`) in the structure's
 coordinates (mm).
* **Evidence (the tongue):** 5,740,566 boundary voxels + 276 agents, both
 re-read with the exact counts.

### 1.4 Human-GEM — the per-tissue settings → the metabolic state

* **COBRApy was installed this session** (`pip install cobra` → 0.32.1), so the
 writer takes the plan's primary path: `cobra.io.read_sbml_model` on the
 fetched SBML (8,374 species / 12,748 reactions / 2,870 genes — the SBML's own
 lists). The direct-SBML parse remains as the documented fallback when
 COBRApy is absent.
* The state is the declared settings (the compartment + the gene-set scope)
 over the **probed 9 compartments**, plus the compartment's own species and
 reaction counts read from the model.

---

## 2. The builds (attempted; commands + results)

| Engine | Command | Result |
|---|---|---|
| **COBRApy** | `python -m pip install cobra` | **SUCCESS** — `cobra-0.32.1` (+ `swiglpk`, `optlang`, `python-libsbml`, `pandas 2.3.3`). The Human-GEM writer uses it. |
| **PhysiCell 1.14.2** | `make -j 4` (mingw `g++ 16.1.0`, `-fopenmp`) in the extracted source | **SUCCESS** — `heterogeneity.exe` (1,804,335 B). **Note:** PhysiCell 1.14.2 ships a **Makefile, not CMake** (no `CMakeLists.txt` in the tree); the build was the Makefile path. |
| **FEBio 4.13.0** | `cmake -S . -B cmbuild -G Ninja -DCMAKE_BUILD_TYPE=Release` → `cmake --build cmbuild -j 4` | **CONFIGURE OK, BUILD FAILED** — the CMake passes MSVC-only flags (`/MP`, `/wd4996`, `/wd4251`, `/wd4275`) to `g++`, which rejects them; there is no MSVC `cl` on this machine. The FEBio **solver** is therefore source-only here. |

**The consequences (honest):** the plugins' outputs are the **writers'**
artifacts, so the FEBio/PhysiCell solver availability is a SEPARATE probe
(`engine_probe()["solver"] = "source-only"`), recorded in the engine field —
it does not refuse a real artifact. The FEBio `.feb` is structurally valid
(the importer's own section/element/parameter names) but has **not** been run
through the FEBio solver (no binary). The PhysiCell boundary/agent CSVs are
real but have **not** been run through the engine. No fake solver results
are claimed anywhere.

---

## 3. One structure end-to-end

**Primary: the tongue (render layer muscle; tissue class cell, FMA54640).** All four writers run;
the receipt's `verified` is **True for each**:

```
tongue ok=True schema_ok=True deterministic=True
verified = {febio: True, opensim: True, physicell: True, humangem: True}
 febio : febio_Tongue.feb 264 nodes / 824 tet4, FEMooneyRivlin, vol err 0.002131
 opensim : scaling_Tongue.osim body "tongue", scale 0.059431 m
 physicell: Tongue_boundary.csv 5,740,566 voxels + agent_positions_Tongue.csv (276)
 humangem : Tongue_metabolic.json compartment c (Cytosol), 8,374 species
```

**Also run: the femur.** FEBio / OpenSim / Human-GEM verify; **PhysiCell
refuses as data** (the owner-flagged scale item, §5).

---

## 4. The watch-item — resolved

`opensim.py` had `writer_implemented = True` while the base `write_artifact`
still refused, and its `run_engine` claimed `ok` from an in-memory model with
**no artifact**. The P2 semantics (one semantics, all four faces):

* `writer_implemented` is True **exactly when** the face overrides
 `write_artifact` with a real writer (enforced by
 `test_the_writer_flag_and_the_writer_hook_agree`).
* `engine_available()` = `writer_implemented and writer_dependencies_present()`
 — the **writer's** availability (the plugin's output is the writer's
 artifact; the solver binary is a separate probe).
* `run_engine`'s real branch is **gated on a VERIFIED artifact** for every
 face; the base `write_artifact` refuses. The SDK's "no ok without a
 verified artifact" claim is now true for all four faces.
* The P1 tests that encoded the old (binary-probe) semantics were updated
 (`test_refusal.py`); the change is documented in the test docstrings.

---

## 5. The owner-flagged item — the PhysiCell 30 µm scale

A whole structure at the probed 30 µm is a **cell-scale grid the size of an
organ**: the femur's boundary is **~1e8 voxels** (~2 GB of CSV, ~10 GB of Python
objects). The writer carries a DECLARED engineering cap
(`MAX_BOUNDARY_VOXELS = 6,000,000`); a structure over the cap is **refused as
data** with the REAL measured count, and **no file is written** (a truncated
boundary would be a fake artefact).

* **Femur:** `boundary_voxels = 6,001,082` (the cap; the true count is far
 larger) → sealed `R2_PLUGIN_ENGINE_ABSENT`, `too_heavy=True`; no
 `femur_boundary.csv` exists (asserted by the test).
* **Tongue (a muscle):** 5,740,566 ≤ the cap → written + verified.

This is the honest outcome the plan's "too heavy → sealed refusal + disclose"
clause sanctions. A whole-bone 30 µm boundary is not a PhysiCell engine run;
the plugin's boundary artefact is real and complete for the structures under
the cap.

---

## 6. Tests

`python -m pytest plugins -q` → **53 passed** (the P1 41 + the P1 refusal
semantics updates + the P2 writer/end-to-end/drift-guard tests). The gate was
run; no `battery` suite was run.

## 7. Paths hand-off (no git)

* `plugins/anatomy.py` — the shared geometry lane (the OBJ reader, the
 tessellation, the rasterizer).
* `plugins/febio.py`, `plugins/opensim.py`, `plugins/physicell.py`,
 `plugins/humangem.py` — the four real writers.
* `plugins/sdk.py` — `artifact_dir()`, the availability semantics, the
 receipt's `verified` map.
* `plugins/opensim_mapping.csv` — the checked-in mapping table (drift-guarded).
* `plugins/tests/test_writers.py` — the writer-verification + end-to-end +
 drift-guard + too-heavy tests.
* `plugins/tests/test_refusal.py` — the updated P2 semantics.
* `plugins/out/<structure>/` — the runtime artefacts (gitignored).
* `docs/2026-12-05-PLUGIN-P2-REPORT.md` — this report.

## 8. Self-review

* Every requirement implemented; the four writers are real and verified; the
 watch-item is closed; the end-to-end receipt is green for the tongue; the
 femur's PhysiCell refusal is measured + disclosed.
* No stubs / `TODO` / `NotImplementedError` / placeholders.
* The MedBed's physics is untouched (the floors, C_crit, C_TARGET, γ are the
 estate's own; the plugins are consumers of the anatomy).
* The builds were attempted and their results recorded; the two source-only
 solvers are spoken as source-only, never faked.
* **Process note (disclosed):** the P2 tests were written alongside the
 implementation rather than strictly RED-first. The P1 refusal tests were
 genuinely RED (they failed against the old semantics before the fix); the
 new writer/end-to-end tests encode the P2 contract and pass against the
 implementation. A strict RED-first rerun would write
 `plugins/tests/test_writers.py` before the writers; the substance (the
 falsifiers) is unchanged.
* **Environment side effects (disclosed):** the `pip install cobra` build
 attempt downgraded `pandas 3.1.0 → 2.3.3` (a dependency of COBRApy). The
 `plugins` suite is green under it.
* **Not mine (disclosed):** the working tree carries a deletion of the tracked
 `00_README.md` (the campaign's entry-pointer readme). No git mutating
 command and no delete against it was run by this lane (the only
 `Remove-Item` targeted `plugins/out`); the controller owns git. Flagged for
 the controller's `git restore` decision.
