# THE ANATOMY + UI PLUGIN SYSTEM — P0 EXTERNALS VERIFICATION (2026-12-05)

**Updated 2026-12-06:** rewritten to the owner's standard (the device is hardware; the verdict is [MEASURED]; the palette + physics spine) — this record is the Phase-0 fetch/verify of the four external engines + the in-repo BodyParts3D anatomy probe; every size is the real byte count and every SHA-256 is computed from the bytes on disk.

**The device:** the **Wi‑Fi Field Interactive Nanobot Med‑Bed** (short **MedBed**, system form **PHI‑BED**) — futuristic hardware.
**The hardware:** the bed · the console · the bridge · the lattice · the carriers (the nanoids) · the roster · the ledger · the chain · the ears · the register · the atlas · the governor. Software is named as software; the model only calibrates the field.

**The plan:** `docs/2026-12-05-ANATOMY-UI-PLUGIN-PLAN.md`. **This record:** the Phase-0
fetch/verify of the four external engines + the in-repo BodyParts3D anatomy probe. Every size
is the real `Content-Length`/on-disk byte count; every SHA-256 is computed from the bytes on
disk. The binaries live under `externals/` (gitignored — third-party, large); the committed
record is this document + `plugins/externals.py`.

**Probe-first discipline:** each download's size was probed before the fetch; the two artifacts
over the line were **not** fetched (the exact command, the expected size, and the reason are
recorded below).

**Verdict codes:** `[VERIFIED] · [REAL] · [PREDICTED] · [DECLARED] · [MEASURED] · [ABSENT]`;
the marks `[RECORDED] · [SEALED] · [READBACK] · [CALIBRATED]`. `[MEASURED]` = the instrument's
readback of the field, sealed in the receipt chain.

**Physics (never zero):** floors φ⁻¹ = 0.6180339887498949 / φ⁻³ = 0.23606797749979; C_crit =
0.563263; C_TARGET = 0.95; γ = 0.0118; the ladder 528·φⁿ invariant **40134.946166 Hz**; never
`phi_constants.C_CRIT`.

---

## 1. The externals table

| engine | version | fetched? | bytes | SHA-256 | real format |
|---|---|---|---|---|---|
| **Human‑GEM** | 2.1.1 | ✅ | 9,216,252 | `62a99070bc017a0b46cdb34a1d1cb9fc3391be9f3171cf0756ebd9c7f789ee9f` | SBML L3V1 — `model/Human-GEM.xml` (8,374 species / 12,748 reactions / 2,870 genes / 9 compartments) |
| **PhysiCell** | 1.14.2 | ✅ | 12,390,760 | `48b7d1f3f0209f1af3666ec50586797df1943640e4c47ceb7a1c56013fecf176` | C++ source — `BioFVM/` + `core/PhysiCell.h` + `sample_projects/` (the samples declare `mechanics_voxel_size = 30` µm) |
| **FEBio** | 4.13.0 | ✅ | 56,443,484 | `367e23249f39bfc7d4ee0e0a582dc59854176e4b5bb433eeab39ad1f181403ce` | C++ source — `FEBio-develop/FEBioLib/` + `FEBio-develop/FEBioMech/` + `FEBio-develop/FEBioFluid/` + … + `CMakeLists.txt` (the material families `FEMooneyRivlin`, `FEActiveFiberContraction`, …) |
| **OpenSim** (Python API) | 4.6 | ✅ | 78,012,930 | `fe836f983c268bd6283f65563e33ddf153a2456e734d9d645cafe6b7397cc52c` | Python wheel `opensim-4.6-2-cp311-cp311-win_amd64.whl`; the API reports `4.6-2026-06-22-85aaf64` |
| **OpenSim GUI** | 4.6 | ⛔ skip | 530,391,291 (505.8 MiB) | — | `OpenSim-4.6-win64.exe` — **over the ~300 MB line** |
| **FEBio installer** | 4.13.0 | ⛔ skip | — | — | behind a free febio.org registration (no anonymous link) |

Fetched total: **156,063,426 bytes** (148.8 MiB).

### 1.0 The file formats, verified

| format | how verified | the real shape |
|---|---|---|
| Human‑GEM SBML | the fetched ZIP's `model/Human-GEM.xml` parsed | `<sbml level="3" version="1"><model id="HumanGEM">`; the notes say `version: 2.1.1`, `date: 2026-10-07` |
| PhysiCell layout | the ZIP's central directory | `BioFVM/` (the microenvironment core) + `core/PhysiCell.h` (the cell core) + `sample_projects/` |
| OpenSim `.osim` | a real `opensim.Model` printed to XML this session | `<OpenSimDocument Version="40600"><Model name="…"><BodySet>…</BodySet></Model>` |
| FEBio `.feb` | the fetched source's `FEBio-develop/FEBioXML/FEBioImport.cpp` | XML root `<febio_spec version="…">`; FEBio4 reads file versions 1.2 / 2.0 / 2.5 / 3.0 / 4.0 (the source ships **no** sample `.feb`) |

### 1.1 The exact fetch commands

```powershell
cd 17_PHI_BED_CAMPAIGN
curl -sL -o externals/humangem-v2.1.1.zip https://github.com/SysBioChalmers/Human-GEM/archive/refs/tags/v2.1.1.zip
curl -sL -o externals/physicell-1.14.2.zip https://github.com/MathCancer/PhysiCell/archive/refs/tags/1.14.2.zip
curl -sL -o externals/febio-develop.zip https://github.com/febiosoftware/FEBio/archive/refs/heads/develop.zip
python -m pip download opensim --no-deps -d externals # -> opensim-4.6-2-cp311-cp311-win_amd64.whl
```

### 1.2 The skips (disclosed; the owner's action)

| artifact | exact command | expected size | reason |
|---|---|---|---|
| OpenSim GUI (win64) | `curl -L -o externals/OpenSim-4.6-win64.exe https://github.com/opensim-org/opensim-gui/releases/download/4.6/OpenSim-4.6-win64.exe` | 530,391,291 B (505.8 MiB) | over the ~300 MB line (the Linux zip is 967 MiB, the pkg 469 MiB). **Owner fetch.** |
| FEBio installer | `https://febio.org/downloads/` | — | behind a free febio.org registration (no anonymous link). **Owner fetch.** The SOURCE is fetched instead. |

---

## 2. The engine builds (what is present, what is absent — updated after P2)

| engine | present as | runnable here? | the face's standing |
|---|---|---|---|
| Human‑GEM | SBML source (fetched) + **COBRApy installed in P2** (`cobra-0.32.1`) | **yes** — `cobra.io.read_sbml_model` reads the SBML | per‑structure settings table (the 9 compartments + counts) → a real metabolic state |
| PhysiCell | C++ source (fetched) + **built in P2** (`heterogeneity.exe`, 1,804,335 B; the Makefile path) | **the engine builds; the solver is a separate probe** | mesh→voxel boundary + agents → a real artifact |
| FEBio | C++ source (fetched) | **no** — CMake configures, the build fails (MSVC-only flags to `g++`; no `cl`) | the `.feb` is structurally valid (the importer's own sections); **source-only solver** — spoken, never faked |
| OpenSim | Python wheel (fetched **and installed**) | **yes** — `import opensim` works (no Java needed) | name↔name table + the scale from the OBJ bounds → **real output** |

**Owner/build flags:** the OpenSim **GUI** (505.8 MiB) and the **FEBio installer**
(registration) are the two downloads the owner must make. The FEBio solver's absence is a
**separate probe** (`engine_probe()["solver"] = "source-only"`), recorded in the engine field;
it does not refuse a real writer artifact. No fake solver results are claimed anywhere.

**The P2 consequence:** the OpenSim mapping table's checked‑in CSV + its drift guard landed
(`plugins/opensim_mapping.csv`, 43 rows); the P1 face's name↔name table + OBJ‑bounds scale
are the data the CSV is drift-guarded against.

---

## 3. The BodyParts3D anatomy probe (in‑repo, the source of truth)

Path: `med-bed/datasets/bodyparts3d` (restored 2026‑12‑05; the campaign's sibling
under `med-bed/`). The archive's own record is
`docs/2026-11-19-H-bodyparts3d-and-display.md`.

| probe | value |
|---|---|
| mesh format | **Wavefront OBJ** (`v`/`vn`/`f v//vn`; one `g` + one `usemtl`; no `mtllib`, no UVs) |
| IS‑A archive | `isa_BP3D_4.0_obj_99.zip` — **2,234** OBJ entries (the mesh set) |
| PART‑OF archive | `partof_BP3D_4.0_obj_99.zip` — **1,258** OBJ entries (a strict subset; byte-identical geometry, a different `BP` id) |
| union | **2,234** distinct `FJ` ids (976 IS‑A‑only, 0 PART‑OF‑only) |
| OBJ header | self-describing: `File ID` (`FJxxxx`), `Representation ID` (`BPxxxx`), `Build-up logic`, `Concept ID` (`FMAxxxxxx`), `English name`, `Bounds(mm)`, `Volume(cm3)` |
| units | millimetres (bounds); cm³ (volume) |
| metadata tables | 6 `.txt` (parts lists, element tables, inclusion relations) + 2 `.html` |

**The atlas 43 ↔ BodyParts3D names.** The atlas's declared 43 structures
(`phibed/atlas/address_book.py`) were checked against the archive's own spoken
names: **42/43 match** (case-insensitive); the one exception is the whole‑body
key `*`, which is **by design** the union of all 2,234 meshes, not a named
archive concept. This is the drift guard in `plugins/tests/test_drift.py`.

**The round-trip structure.** `femur` → concept `FMA9611`, rung 3, digit 8,
tissue class `mineral`, layer `bone`, meshes `FJ3259` ("Left femur") +
`FJ3365` ("Right femur"). The atlas resolves it in ~0.75 s (the archive read).
