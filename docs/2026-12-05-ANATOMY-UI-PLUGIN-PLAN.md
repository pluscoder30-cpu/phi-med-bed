# THE ANATOMY + UI PLUGIN SYSTEM — PLAN (2026-12-05)

**Updated 2026-12-06:** rewritten to the owner's standard (the device is hardware; the verdict is [MEASURED]; the palette + physics spine) — **P0–P3b are DONE** (Judge-approved `f6d3e31`/`dffa872`; P2 **APPROVE 9/9/9/9/9**; P3a **APPROVE 9/9/9/8/8** + P3b **APPROVE 9/8/9/8/8**); P3c–P6 are the remaining phases.

**The device:** the **Wi‑Fi Field Interactive Nanobot Med‑Bed** (short **MedBed**, system form **PHI‑BED**) — futuristic hardware.
**The hardware:** the bed · the console · the bridge · the lattice · the carriers (the nanoids) · the roster · the ledger · the chain · the ears · the register · the atlas · the governor. Software is named as software; the model only calibrates the field.

**Owner directive.** Hook the anatomy model and the four external engines into the MedBed's UI
as plugins; make the UI show a proper, detailed human with the nanobots visible where they
are supposed to be; test every treatment and every corporate battery through the full UI
modeling system; then run the live tests through it. **This document is the plan.**

**Status:** **P0–P3b are DONE** — see `docs/2026-12-05-EXTERNALS-VERIFICATION.md` and
`docs/2026-12-05-PLUGIN-P2-REPORT.md`. P0+P1 Judge-approved (`f6d3e31` + fix `dffa872`,
**APPROVE 9/8/9/8/9**); P2 landed with the four writers real and read-back-verified
(**APPROVE 9/9/9/9/9** `[DECLARED]`). **P3a** (the layered BodyParts3D anatomy render +
its UI panel) is **DONE** — the artefact `phibed/atlas/results/anatomy_render.json`,
regenerated with `python -m phibed.atlas.anatomy_render` and served at `/api/anatomy`;
**42 structures · 1,705 distinct meshes · 2,033 draws · 4 layers (skin → muscle → bone →
organ) · coverage 2,234 archive / 1,705 drawn / 529 undrawn**. **P3b** (the nanobot
overlay + the real zoom) is **DONE** — `phibed/atlas/nanobot_overlay.py` rides the air
lane's real roster at each structure's mesh-bounds centre, served at
`/api/anatomy/overlay`; the pointer-anchored zoom + the structure naming + the detail
live in `ui/anatomy_geom.mjs` (`zoomAbout`/`structureAt`). P3a Judge-approved **APPROVE 9/9/9/8/8** + P3b **APPROVE 9/8/9/8/8**; the proving suite is **132 tests** (UI 54 + atlas 78). **P3c–P6
are the remaining phases.**

**Standing (2026-12-05):** the campaign is **SHIPPED** — 24/24 tasks Judge-APPROVED;
connectivity **16/16** (`29150ce`); `dod: 7/7`. The battery expansion is **COMPLETE** —
**1293 converted tests, all Judge-approved** (families A–J **535** + quotas Q1–Q4 **758**);
the 40-test nanobot matrix × the 250 medical batteries = **10,000 cross-runs PASS**; UI
**54/54**; the anatomy + atlas proving suite **132 tests** (UI 54 + atlas 78); sniffer
**122/122**.

**Verdict codes:** `[VERIFIED] · [REAL] · [PREDICTED] · [DECLARED] · [MEASURED] · [ABSENT]`;
the marks `[RECORDED] · [SEALED] · [READBACK] · [CALIBRATED]`. `[MEASURED]` = the instrument's
readback of the field, sealed in the receipt chain.

**Physics (never zero):** floors φ⁻¹ = 0.6180339887498949 / φ⁻³ = 0.23606797749979; C_crit =
0.563263; C_TARGET = 0.95; γ = 0.0118; the ladder 528·φⁿ invariant **40134.946166 Hz**; never
`phi_constants.C_CRIT`.

---

## 1. The pieces and where they come from

| Piece | Role | Source |
|---|---|---|
| **BodyParts3D** | the anatomy — the full body as ~2,234 individually named meshes | **already in the estate** (`med-bed/datasets/bodyparts3d`, restored 2026-12-05); documented `docs/2026-11-19-H-bodyparts3d-and-display.md` |
| **Human‑GEM v2.1.1** | the genome‑level metabolic model | `github.com/SysBioChalmers/Human-GEM/archive/refs/tags/v2.1.1.zip` |
| **PhysiCell 1.14.2** | the agent‑level (cell/agent) engine | `github.com/MathCancer/PhysiCell/archive/refs/tags/1.14.2.zip` (tag archive; the full source + sample projects) |
| **OpenSim 4.6** | the musculoskeletal scaling/kinematics | the GUI from `opensim-gui`'s GitHub releases; the Python API `pip install opensim` |
| **FEBio** | the continuum/biomechanics solver | source `github.com/febiosoftware/FEBio`; the ready installer is behind a free febio.org registration (no anonymous link) |

**Build reality:** Human‑GEM runs through COBRApy (`pip`, installed this campaign — `cobra-0.32.1`);
PhysiCell builds from source (its **Makefile**, not CMake — `heterogeneity.exe` built);
OpenSim's Python API is pip‑installable (the wheel fetched and installed; `import opensim`
works, no Java); FEBio configures under CMake but its build fails here (MSVC-only flags to
`g++`, no `cl`) — the FEBio solver is **source-only** on this machine, spoken, never faked.

## 2. The plugin architecture — one anatomy, four faces

```
                    ┌──────────────────────────────┐
                    │  BodyParts3D (2,234 meshes)   │  ← the anatomy source of truth
                    └──────────────┬───────────────┘
                           structure name / mesh
        ┌──────────────┬───────┴────────┬──────────────┐
        │              │                │              │
   FEBio face    OpenSim face   PhysiCell face  Human‑GEM face
   (shell→solid  (name↔name map  (mesh→voxel    (per‑structure
    →material→    + scaling nums) boundary;      settings table →
    .feb file)                    agents→coords) metabolic state)
        │              │                │              │
        └──────────────┴───────┬────────┴──────────────┘
                               ▼
                     the UI anatomy layer
        (BodyParts3D render + nanobot overlay + zoom + regrowth)
```

**The rule:** the anatomy is **BodyParts3D**; each plugin is a *mapping + a writer*, not a
second anatomy. Every plugin consumes the **same** named‑structure mesh and emits into the
MedBed's **shared state format** (`plugins/shared_state.py`), so the UI reads one anatomy and
the engines read one anatomy. The four faces are **software**; the bed, the lattice, and the
carriers are hardware.

### 2.1 Anatomy → FEBio face
Takes a named structure's shell (the BodyParts3D mesh) → the mesher (the plan's documented
pure-Python `scipy.spatial.Delaunay` fallback; Gmsh/TetGen are absent on this machine) →
stamps the material properties (the structure's tissue class → the estate's material table)
→ exports the `.feb` file. **Output:** `plugins/out/<structure>/febio_<structure>.feb`.

### 2.2 Anatomy → OpenSim face
A **mapping table**: BodyParts3D's name for a muscle or bone ↔ OpenSim's name, plus the
scaling numbers (the structure's OBJ longest bounding-box edge, mm → m). Light code, heavy
table. **Output:** `plugins/out/<structure>/scaling_<structure>.osim` + `.json`, and the
checked‑in drift-guarded `plugins/opensim_mapping.csv` (43 rows).

### 2.3 Anatomy → PhysiCell face
Rasterizes a structure's mesh into PhysiCell's **voxel world as the boundary** (the probed
`mechanics_voxel_size = 30` µm); on the way back, exports the agent positions into the
structure's coordinates so the UI can draw them. **Output:**
`plugins/out/<structure>/<structure>_boundary.csv` + `agent_positions_<structure>.csv`.

### 2.4 Anatomy → Human‑GEM face
A **per-structure settings table** — which tissue extraction, which gene set — and it writes
the metabolic state in the shared format. **Output:** `plugins/out/<structure>/<structure>_metabolic.json`.

## 3. The UI anatomy layer (the hardest part — the detailing)

- **The render — DONE (P3a).** `phibed/atlas/anatomy_render.py` renders the BodyParts3D
 meshes (2,234 in the archive) as a **proper human**, layered — skin → muscle → bone →
 organ, the draw order read from `plugins/shared_state.LAYERS` — not jumbled. The skin is
 painted first as the silhouette base and the deeper layers read on top; the skin's outline
 is its true **concave** silhouette (rasterised + marching-squares contoured), every other
 mesh a **projected convex hull**. The payload (`phibed/anatomy-render-v1`) carries
 **42 structures · 1,705 distinct meshes · 2,033 draws**, and speaks its coverage
 (**2,234** archive / **1,705** drawn / **529** undrawn, no declared row/layer). Served at
 `/api/anatomy`; drawn in the UI's `#panel-anatomy` / `#anatomy-canvas`. The render is
 `[DECLARED]` — a deterministic projection, never a measured reading.
- **The nanobot overlay — DONE (P3b).** `phibed/atlas/nanobot_overlay.py` rides the air
 lane's **real roster** (`phibed/nanoid/roster.py`): each nanoid's `address.structure` maps
 to the anatomy structure of that name and is drawn at the **centre of its own mesh bounds**
 (`bounds_mm`) in mm. The verdict is the roster row's **own state** — **WORKING lit**, the
 others dim (the `renderWatchDots` discipline). The freshest session map's own
 `rung_coherence` is the measured reading; an absent structure or reading is `[ABSENT]`,
 never invented. Served at `/api/anatomy/overlay`; the overlay is `[MEASURED]`.
- **Zoom — DONE (P3b).** `ui/anatomy_geom.mjs` (`zoomAbout`/`structureAt`): the canvas
 scales **about the pointer** (the mm point under the pointer is invariant; clamped to the
 fit..8× band); the structure under the pointer **names itself** (`#anatomy-structure`);
 the nanobots at it enlarge and the detail (`#anatomy-detail`) shows the **technique · the
 target rung · the verdict · the measured reading** (`[ABSENT]` for a missing datum).
- **The holographic regrowth — P3c (remaining).** family H's growth render — the tissue
 grows along the atlas rung correspondence, rendered **through** the anatomy layer (the
 growth is visible; the mechanism never).

## 4. The calibration + the test‑through‑the‑UI loop

1. **Calibration:** every plugin's outputs are calibrated to the body's own references
 (`calibration/`): the BodyParts3D mesh ↔ the atlas 43 structures ↔ the rung lanes ↔ the
 DBW seed. A plugin that drifts fails the calibration guard (the family‑J pattern:
 a sealed folder + a seal guard). The calibration is `[CALIBRATED]`; a drifted output is
 `[ABSENT]`-spoken, never a silent clamp.
2. **Every corporate battery through the full UI system:** the estate's batteries
 (F1–F8 · corporate · gate‑4 · SW‑replaces‑HW · DoD · families A–J · quotas Q1–Q4) run
 against the **full UI modeling system** — the UI is the read face, the plugins the
 engines; a battery's verdict is computed from the UI's rendered/readback state (the
 T13 rule: the UI reads the receipts, never re‑derives).
3. **Every treatment:** each treatment module runs through the UI modeling system and is
 asserted detail‑by‑detail (the treatment's steps ↔ the plan ↔ the census ↔ the measured delta).
4. **The vision probe:** the owner's own probe — the model looks like a proper human; the
 nanobots are visible where they should be; the zoom shows what they are doing; the
 holographic regrowth reads as growth.
5. **Then the live tests** — through the UI modeling system, only after 1–4 are green.

## 5. Sequencing (the plan's phases)

| Phase | Deliverable | Gate | Status |
|---|---|---|---|
| P0 | fetch/verify the four externals (Human‑GEM, PhysiCell, OpenSim, FEBio source); BodyParts3D verified in‑repo | present + checksums | **DONE** |
| P1 | the shared state format + the plugin SDK (one anatomy, four faces) | a sample structure round‑trips | **DONE** |
| P2 | the four plugins, one structure end‑to‑end (mesh → engine → shared state) | each plugin's writer green | **DONE** |
| P3a | the layered BodyParts3D render + its UI panel | the render's schema/draw‑order/determinism/contour tests green; the vision probe (a proper human) | **DONE** (Judge **9/9/9/8/8**) |
| P3b | the nanobot overlay + the real zoom | the overlay's roster‑source/mapping/verdict/reading tests + the zoom invariance green | **DONE** (Judge **9/8/9/8/8**) |
| P3c | the holographic regrowth rendered through the anatomy layer | the growth reads as growth | the remaining phase |
| P4 | the calibration + every corporate battery through the full UI system | the batteries green against the UI | the remaining phase |
| P5 | every treatment through the UI system + the holographic regrowth test | the treatment assertions green | the remaining phase |
| P6 | the live tests through the UI modeling system | live green | the remaining phase |

**The rule throughout:** the MedBed's physics does not change (floors φ⁻¹/φ⁻³ never zero,
C_crit 0.563263, C_TARGET 0.95); the plugins are **consumers** of the anatomy, not new
physics; and the owner's probe — *does it look like a proper human, and can I see the
nanobots doing what they are supposed to do* — is the acceptance test of P3a + P3b (both
DONE, Judge **9/9/9/8/8** for P3a + **9/8/9/8/8** for P3b); P3c renders the growth through the same layer.
