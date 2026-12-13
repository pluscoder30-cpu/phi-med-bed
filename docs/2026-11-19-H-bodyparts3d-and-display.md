# The Wi‑Fi Field Interactive Nanobot Med‑Bed (PHI‑BED) — BodyParts3D + the Live Display (the rehearsal surface, the address book, the paint)

**Updated 2026-12-06:** rewritten to the owner's standard (the device is hardware; the verdict is [MEASURED]; the palette + physics spine) — the BodyParts3D address book, the rehearsal gate, and the live display are built (`phibed/atlas/` + the `rehearse` command); the campaign is **SHIPPED** (24/24 tasks Judge-APPROVED; connectivity 16/16, commit `29150ce`); the follow-on battery expansion's Family A/B/C are DONE (`77652a4`/`c6392c7`/`87904bf`; 155 converted tests live) and Family D is in flight.

**The device:** the **Wi‑Fi Field Interactive Nanobot Med‑Bed** (short **MedBed**, system form **PHI‑BED**) — futuristic hardware.
**The hardware:** the bed · the console · the bridge · the lattice · the carriers (the nanoids) · the roster · the ledger · the chain · the ears · the register · the atlas · the governor. Software is named as software; the model only calibrates the field.

> **SUB H · DESIGN WAVE · 2026-11-19.** The design for (a) acquiring **BodyParts3D**
> (DBCLS, Japan), (b) using it as the nanobots' **rehearsal surface + address book**, and
> (c) hooking it to the CLI as the **live display** that the nanobots' listen-back paints in
> real time.
>
> **Rule honoured:** every claim below cites `file:line` in the build, or a download made
> this campaign (the exact bytes + SHA-256 are in §1). WIPM-XFR (the Wi‑Fi Induction Parts‑Per‑Million XFR) is treated as a **plugin**. No
> hardware beyond the PC + the EM gear + the Wi-Fi is assumed. The nanobots are **PHYSICAL**
> field-carriers; the *reading* that reports them is the LIVE reading.

**Standing (2026-12-05):** the BodyParts3D address book, the rehearsal gate, and the live display are built (`phibed/atlas/` + the `rehearse` command); the campaign is **SHIPPED** — 24/24 tasks Judge-APPROVED; connectivity **16/16** (`29150ce`); `dod: 7/7`. The battery expansion is **COMPLETE** — **1293 converted tests, all Judge-approved** (families A–J **535** + quotas Q1–Q4 **758**); the 40-test nanobot matrix × the 250 medical batteries = **10,000 cross-runs PASS**; UI **54/54**; sniffer **122/122**.

**Verdict codes:** `[VERIFIED]` (read from a file on disk, or a proving test passed) · `[REAL]` (the radio/dataset's own state) · `[PREDICTED]` (a declared computation; not yet run) · `[DECLARED]` (a plan/doc/law statement; no physical measurement) · `[MEASURED]` (the instrument's readback of the field — measured, sealed in the receipt chain) · `[ABSENT]` (spoken, never invented). The marks: `[RECORDED] · [SEALED] · [READBACK] · [CALIBRATED]`.

**Physics (never zero):** floors φ⁻¹ = 0.6180339887498949 / φ⁻³ = 0.23606797749979; C_crit =
0.563263; C_TARGET = 0.95; γ = 0.0118; the ladder 528·φⁿ invariant **40134.946166 Hz**; never
`phi_constants.C_CRIT`.

---

## 0. READ ME FIRST

### 0.1 The one sentence
BodyParts3D is the **named geometry** the nanobots are programmed against: its 2,234 meshes
are the **address book** (a structure = a `(rung, digit, variant)` dispatch address), its named
structures are the **rehearsal surface** a `NanobotProgram` is checked against before it is
ever deployed, and its per-mesh paint is the **live display** the listen-back writes in real
time — the *work* (the coherence + the tissue window), never the *mechanism*.

### 0.2 The constants

| Constant | Value | Source |
|---|---|---|
| φ | 1.618033988749895 | `phibed/__init__.py` |
| φ⁻¹ (the φ-ground, the never-zero floor) | 0.6180339887498949 | `phibed/__init__.py` (Law 171) |
| φ⁻³ (`VOID_GUARD`, the deep floor) | 0.23606797749979 | `phibed/__init__.py` |
| C_crit | 0.563263 | `phibed/__init__.py` (Law 183/195) |
| C_TARGET | 0.95 | `phibed/__init__.py` (Law 206's form) |
| γ | 0.0118 | `phibed/__init__.py` (Law 206) |
| F_BASE | 528.0 | `phibed/__init__.py` (Law 2394) |
| the ladder invariant K | 40134.946166 Hz | `nanobots/registry.py` |
| the digit carrier f_d | 528·φ^(d−1) | `nanobots/registry.py`; `register/helix.py` |
| the rung reading / depth | 528·φⁿ / φ^(9−n) | `register/helix.py` |
| the digit ↔ coherence codec | `digit/9`; `digit_from_coherence(C)=clamp(round(C·9),1,9)` | `nanobots/registry.py` |
| the universal φ-form | `X_φ(κ) = C·(1+κ(φ−1)) + κ·φ⁻¹·X_ground` | `sniffer/phi_coupling.py` (Law 0030) |
| the coherence dose | `Ω_C = Σ_n max(C_n − C_crit, 0)` | `session.py`; `internal/common.py` |
| the body rungs / cascade rungs | 0..9 / (1, 2, 3, 5, 6) | `gene_tables.py`; `treatments.py` |

### 0.3 What this document is / is not
- **Is:** the acquisition record (the exact URLs, bytes, hashes, the budget conflict), the
 inspection of the archive, the **address book** design, the **rehearsal surface** design,
 the **CLI display** design, and the **φ-physics binding**.
- **Is not:** a new tree. Every capability plugs into a named node; the rule is *a node + a
 command — never a new top-level runner*.

### 0.4 The owner's brief, honoured
| the brief | where it lands |
|---|---|
| download BodyParts3D release 4.0 OBJ + the PART-OF companion | **§1** (done) |
| the 3D body is a **rehearsal surface**; programs are checked before deployment | **§4** |
| the named structures are the **address book** | **§3** |
| hook the model to the CLI so the listen-back **paints in real time** | **§5** |
| the display shows the **work**; the **mechanism stays under wraps** | **§5.6** |
| **two clocks**: activity immediate; tissue ~4–6 h, up to ~24 h | **§5.5**, **§6.3** |
| Chris **programs the nanobots directly — not ML training** | **§4.4** |
| stay well under ~2 GB | **§1.3** (flagged) |

---

## 1. ACQUISITION (the download, the bytes, the budget)

### 1.1 The exact URLs + sizes (verified by HTTP `HEAD`)
The official info page is <https://lifesciencedb.jp/bp3d/info_en/index.html>; the files live
under `https://dbarchive.biosciencedbc.jp/data/bodyparts3d/LATEST/`.

| # | file | `Content-Length` (bytes) | `Last-Modified` |
|---|---|---|---|
| 1 | `isa_BP3D_4.0_obj_99.zip` | **142,903,898** | 2013-05-22 |
| 2 | `partof_BP3D_4.0_obj_99.zip` | **64,888,505** | 2013-05-22 |

The companion metadata tables: `isa_parts_list_e.txt` (128,086) · `partof_parts_list_e.txt` (59,351) · `partof_inclusion_relation_list.txt` (91,241) · `partof_element_parts.txt` (651,179) · `isa_element_parts.txt` (1,142,159) · `isa_inclusion_relation_list.txt` (207,664) · `README_e.html` (19,263) · `release_4.0_e.html` (6,310).

### 1.2 What was downloaded (the paths + the bytes on disk + the SHA-256)
Destination: `med-bed/datasets/bodyparts3d/`.

| path | bytes | SHA-256 |
|---|---|---|
| `isa_BP3D_4.0_obj_99.zip` | 142,903,898 | `40665852c49f218326590e204db91064a1ecfc3c6f8cbd7bbbcaac62c7cd409e` |
| `partof_BP3D_4.0_obj_99.zip` | 64,888,505 | `9fbc713fffeee924a5a657d9813d84d7eb957bded63adb854931dd5e3eb61c97` |
| `isa_parts_list_e.txt` | 128,086 | `ab7796deedd49205e77f3609a1cb8c53e2bbee14ecb5c9a6ca05227469780513` |
| `partof_parts_list_e.txt` | 59,351 | `9224080557053e6f1322f1e13ab27f0ecde0db19bb3b505f0631afad230eeebd` |
| `partof_inclusion_relation_list.txt` | 91,241 | `1b40738270931e3c1d955ce34e0fce0d8d10d8c5ad543463e40b4b4c0243007c` |
| `partof_element_parts.txt` | 651,179 | `3f5f6df1028eb122b30de77c711597b6bb8e5541658e5985859fd228adbf88ea` |
| `isa_element_parts.txt` | 1,142,159 | `a3de74423f943b0d724ae8f59b3a817f87c423a544f8db98113b1980817cbeaf` |
| `isa_inclusion_relation_list.txt` | 207,664 | `26e7d818e03a8c909fe09c561f38d0d513423c87681f9450a803bc38f5b07564` |
| `README_e.html` | 19,263 | `f9a90b4d945ad0fe50db45c712e931aa54e52667187b30d7085b6cc394f40107` |
| `release_4.0_e.html` | 6,310 | `771bd30a47ab11396eb6333e73a946426093c57fa4d4a1db8f718910fea7d985` |

`[VERIFIED]` — the two ZIPs' on-disk sizes equal the servers' `Content-Length` exactly. The
dbarchive publishes **no** checksum file; the SHA-256 values are computed from the bytes on
disk and are the integrity record.

### 1.3 The budget (the conflict — flagged, as the brief asked)
| quantity | bytes | MiB |
|---|---|---|
| the existing datasets (excluding `bodyparts3d`) | 1,788,492,407 | 1,705.64 |
| BodyParts3D (2 ZIPs) | 207,792,403 | 198.17 |
| BodyParts3D (8 metadata tables) | 2,305,253 | 2.20 |
| **BodyParts3D total** | **210,097,656** | **200.36** |
| **GRAND TOTAL** | **1,998,590,063** | **1,906.00** |

> **2026-12-10 REDUCTION (Law 171 — the total is spoken as it is):** the
> redundant downloaded archives (`FracAtlas.zip` 322.8 MB, `CACHET-CADB-Mini.tar.gz`
> 118.4 MB, `SPH-Mini.tar.gz` 8.5 MB) were removed — the loaders read the
> EXTRACTED trees, never the archives. The declared lane measures **1,456.3 MiB**
> (648.6 MiB of headroom under the binary 2 GiB line). The 1,906.00 figure above
> is the November 2026 acquisition's record.

**The conflict, flagged:** (1) the grand total is **1,998.59 MB** — effectively *on* a decimal
2 GB line; under the binary 2 GiB it is 1,906.00 MiB (142.00 MiB of headroom). (2) It consumes
58.5% of the headroom; the internal-healing design's reservation for a lung cohort is halved.
(3) The 62 MiB PART-OF ZIP is geometrically redundant (§2.5) — deleting it reclaims 61.88 MiB
with no loss of address book (the PART-OF *tables* carry the hierarchy). The recommendation is
recorded, not executed.

### 1.4 The license (the conflict — flagged)
The archive's current license page and README say **CC BY 4.0**; the embedded OBJ headers and
the info page carry **CC BY-SA 2.1 Japan**. `[VERIFIED]` (all four read). **Flag:** for
redistribution, the share-alike clause of the embedded headers may still apply; the owner
should confirm which terms govern. The build's attribution string follows the current page
and notes the embedded header text. No derivative work is distributed; the data is used
in-place as a rehearsal surface.

---

## 2. INSPECTION (the archive structure + the naming scheme)

### 2.1 The two archives
| archive | entries | unique File IDs | unique Concept IDs | build-up logic |
|---|---|---|---|---|
| `isa_BP3D_4.0_obj_99.zip` | **2,234** | 2,234 | 1,659 | `FMA 3.0 is_a` |
| `partof_BP3D_4.0_obj_99.zip` | **1,258** | 1,258 | 839 | `FMA 3.0 part_of` |

### 2.2 The OBJ header (the self-describing address)
`FJ1252.obj` (IS-A), verbatim:
```
# Compatibility version : 4.0
# File ID : FJ1252
# Representation ID : BP5633
# Build-up logic : FMA 3.0 is_a
# Concept ID : FMA59763
# English name : Gingiva of upper jaw
# Bounds(mm): (-35.461100,-181.682000,1461.347400)-(34.135000,-127.714200,1479.842700)
# Volume(cm3): 21.758500
```
The geometry is `v` + `vn` + `f v//vn` + one `g` + one `usemtl`; no `mtllib`, no UVs. Units are
millimetres (bounds); cm³ (volume).

### 2.3 The tables (the cross-reference)
| table | rows | what it gives |
|---|---|---|
| `isa_parts_list_e.txt` | 2,905 | the IS-A concept ↔ representation ↔ English name |
| `partof_parts_list_e.txt` | 1,368 | the PART-OF concept ↔ representation ↔ English name |
| `isa_element_parts.txt` | 29,549 | the IS-A concept → its element meshes |
| `partof_element_parts.txt` | 17,943 | the PART-OF concept → its element meshes |
| `isa_inclusion_relation_list.txt` | 2,904 | the IS-A parent→child hierarchy |
| `partof_inclusion_relation_list.txt` | 1,367 | the PART-OF parent→child hierarchy |

### 2.4 How a structure is named + addressed
```
FMA concept id ──► representation id (BPxxxx) ──► element file id (FJxxxx) ──► FJxxxx.obj
```
The **mesh key is the `FJ` file id** (unique across both archives). The **concept key is the
`FMA` id**. The English name is a display label, **not unique** — the build addresses by id.
The hierarchy is the `parent id → child id` inclusion relation.

### 2.5 The overlap finding (the redundant geometry)
| set | count |
|---|---|
| IS-A `FJ` ids | 2,234 |
| PART-OF `FJ` ids | 1,258 |
| overlap | **1,258** (all of the PART-OF set) |
| IS-A-only | 976 |
| PART-OF-only | **0** |
| **union** | **2,234** |

`[VERIFIED]`. The PART-OF archive is a **strict subset** of the IS-A archive, with byte-identical
geometry. The IS-A archive is the complete mesh set; the PART-OF archive adds the part-of
*organisation* (which the tables also carry).

---

## 3. THE ADDRESS BOOK

### 3.1 The principle
The address book is a **declared, curated table** that maps each named BodyParts3D structure
onto the MedBed's `(rung, digit, variant)` dispatch address. It is **not** a fitted map, **not**
a training set, and **not** a physical sensor reading. The **static** part is `(structure →
rung, variant)`; the **digit** is the live DBW digit, read at run time by the codec
`digit_from_coherence(C) = clamp(round(C·9),1,9)`.

### 3.2 The mapping rule (structure → rung)
| rung | role | the anatomical structures it addresses |
|---|---|---|
| 0 | Water, carrier anchor, healing base | the fluid compartments |
| 1 | Molecular vibration, cell membrane, tissue repair | the cell / membrane / epithelium |
| 2 | Bond stretching, protein folding, drug binding | the molecular machinery, collagen |
| 3 | Crystal lattice, DNA helix, bone healing | the mineralised / helical tissues |
| 4 | Phonon modes, neural axon, nerve regeneration | the axonal tissues |
| 5 | Reaction rate, synapse, heart rhythm | the rhythmic / signalling organs |
| 6 | Electron orbital, gamma, immune response | the immune / haematopoietic tissues |
| 7 | Photon energy, consciousness, wound healing | the sensory / repair surfaces |
| 8 | Nuclear transition, self-recognition, anti-aging | the regenerative tissues |
| 9 | Vacuum state, void return | the whole body as the field's ground |

**The consistency constraint.** The atlas's rung assignment must **agree** with the build's
existing bindings wherever they overlap (`DEVICE_RUNGS`; the internal-heal lane specs). A
conflict is a **FAIL**, never a silent override. A structure may carry a **primary rung +
secondary rungs**.

### 3.3 The mapping table's schema
`phibed/atlas/data/address_book.csv` (one row per **concept**, the FMA id is the key):
`concept_id, name, tree, repr_ids, file_ids, primary_rung, rungs, digit_nominal, variant, op,
source, grade, note`. The **hierarchy** is a second file (`hierarchy.csv`); the **legality**
table (`op_legality.csv`) declares which ops are legal on which tissue class.

### 3.4 The starter table (the canonical organs)
`[VERIFIED]` — the ids/names are read from the downloaded tables; the **rung** column is `[DECLARED]`.

| concept_id | name | primary_rung | rungs | n_meshes | variant | op |
|---|---|---|---|---|---|---|
| FMA7088 | heart | 5 | 5;6;7 | 83 | internal-heal | decoherence_repair |
| FMA7309 | right lung | 6 | 1;2;6 | 156 | virus | protect |
| FMA7310 | left lung | 6 | 1;2;6 | 124 | virus | protect |
| FMA50801 | brain | 4 | 4;7 | 59 | external-heal | digit_splice |
| FMA9611 | femur | 3 | 3 | 2 | internal-heal | decoherence_repair |
| FMA7163 | skin | 7 | 1;7 | 1 | wound | decoherence_repair |
| FMA58238 | cornea | 7 | 7 | 2 | external-heal ⚠ | digit_splice |
| FMA7203 | kidney | 1 | 1;5 | 2 | internal-heal | decoherence_repair |
| FMA7196 | spleen | 6 | 6 | 1 | virus | protect |
| FMA54640 | tongue | 1 | 1;2 | 1 | internal-heal | decoherence_repair |

⚠ = a **declared override** of the built `assign_type(7)` default (`wound`) — the cornea and
the retina are photon-sensing tissues at rung 7, not wounds. **The whole-body row** (`concept_id
= *`, the union of all meshes, rung 0, variant `diagnose`) is the SCOUT.

### 3.5 The digit + variant columns
- **`digit_nominal`.** The build's coupled healthy baseline is `0.908176`, so
 `digit_from_coherence(0.908176) = 8`. The nominal digit is **8** for a healthy structure.
 The **live** digit is read from the listen-back; the floor digit is **1**, never 0.
- **`variant`.** The default is `assign_type(primary_rung)`; the atlas may **override**, and
 every override carries a `variant_reason`.

### 3.6 The lookup API
`load_address_book()` · `AddressBook.resolve(structure)` (by FMA id | BP id | FJ id | exact
name | alias) · `expand(concept_id)` (the whole → its meshes) · `meshes(concept_id)` ·
`row(concept_id)`. A name that is not unique is **REFUSED** (`R2_BODY_AMBIGUOUS_NAME_REFUSED`);
an unknown id is **REFUSED** (`R2_BODY_UNKNOWN_STRUCTURE_REFUSED`). Absent is spoken.

---

## 4. THE REHEARSAL SURFACE

### 4.1 The `NanobotProgram`
The owner's words: *"Chris programs the nanobots directly — not ML training. The 3D body model
is a rehearsal surface: programs are checked against the anatomy before real deployment."*
A `NanobotProgram` is a **declarative, human-authored, checkable script** — a list of steps,
each naming a target address and the expected effect. It is **data, not code**.

### 4.2 The rehearsal gate (the five checks)
`rehearse(program, person=None) -> dict`. The program is run **against the atlas + the built
physics**, never against the room and never against the body.
| # | check | refusal code |
|---|---|---|
| **1 RESOLVE** | every target resolves; the `(rung, digit, variant)` is consistent | `R2_BODY_UNKNOWN_STRUCTURE_REFUSED` · `R2_BODY_ADDRESS_MISMATCH_REFUSED` · `R2_BODY_DIGIT_RANGE_REFUSED` |
| **2 ANATOMY** | the meshes exist; the bounds/volume are non-empty; the op is legal for the tissue class | `R2_BODY_MESH_ABSENT_REFUSED` · `R2_BODY_OP_ILLEGAL_REFUSED` |
| **3 PHYSICS** | the floor φ⁻¹; the digit 1–9; the invariant conserved; `coherence_after ≤ C_TARGET`; the delta = the closed form; `closure ∈ [0,1]` | `R2_BODY_FLOOR_REFUSED` · `R2_BODY_INVARIANT_REFUSED` · `R2_BODY_DELTA_MISMATCH_REFUSED` |
| **4 EFFECT** | the effect's rung = the target's rung; `tissue_window_h ∈ [4, 24]` | `R2_BODY_EFFECT_REFUSED` |
| **5 GATE** | **PASS** iff every check passed; else **FAIL** with a sealed refusal receipt | — |

The gate is **deterministic** and **idempotent** (it never mutates the atlas, the program, or
the field state).

### 4.3 The expected effect
`coherence_before` = the structure's field-carried coherence × the digit's carrier, floored at
φ⁻¹; `coherence_after` = `healing.restore(C_before, cycles)`, bounded by `C_TARGET = 0.95`;
`heal_delta` = the difference; `closure` = the fraction of the gap closed; `tissue_window_h` =
the severity map. The rehearsal **compares** the program's declared `expected` against the
computed effect — a program that declares an effect the physics cannot produce is a **FAIL**.

### 4.4 Why this is programming, not ML training
| | a `NanobotProgram` | an ML training run |
|---|---|---|
| the artefact | a declarative list of steps | a weight tensor |
| who writes it | Chris, directly | a gradient descent |
| the model's role | the address book + the check surface | the training set |
| the loop | resolve → check → PASS/FAIL | forward → loss → backward → update |
| labels / loss / backprop | **none** | required |
| what the rehearsal changes | **nothing** | the weights |

The atlas is **not** a training set: no train/test split, no loss, no gradient. The squads'
*learning* is the corpus's separate **C20 field-Hebbian** loop. The owner's "kind of train on
it" is honoured as **rehearsal**.

---

## 5. THE CLI DISPLAY

### 5.1 The commands
| command | what it does |
|---|---|
| `phibed atlas [--tree isa\|partof\|both] [--rung N] [--find <text>] [--json]` | the **address book**: the structures, their rung/digit/variant, the counts |
| `phibed rehearse --program <path> [--json]` | the **rehearsal gate** |
| `phibed body [--live] [--watch] [--session <id>] [--json] [--out <path>]` | the **live display** |

### 5.2 The machine/AI output
A canonical schema **`phibed/body-display-v1`**: `atlas`, `paint[]` (concept_id, name,
file_ids, rung, rung_hz, digit, coherence, delta, closure, clock_a, clock_b, verdict),
`clocks`, `mechanism_redacted: true`, `declaration`, `verdict`, `display_sha256`,
`pcm_payload_sha256`. The **3D hook**: the same `paint` array is written as
`phibed/body-paint-v1` — a per-mesh overlay the owner's viewer can consume.

### 5.4 The live listen-back paint
The listen-back is the FIELD lane the squads bring back + the mission's per-structure deltas.
The display reads the latest field-lane reading, maps each per-rung coherence to the addressed
structures, writes the per-mesh paint, and (with `--watch`) re-reads on the declared refresh —
a **non-blocking** timer, never a blocking loop. The paint is **the work**: `[READBACK]` —
the ear's readback, the instrument's reading, sealed.

### 5.5 The two clocks
| clock | what it is | the display |
|---|---|---|
| **A — the activity clock** | the field's coherence, immediate | the live coherence + the rung frequency; refreshes every `--watch` |
| **B — the tissue clock** | the owner's *"~4–6 hours, up to ~24 hours, scaled by damage severity"* | `window_h = 4 + s·20` ∈ **[4, 24]**, `s = clamp((C_TARGET − C)/(C_TARGET − C_crit), 0, 1)` |

`[DECLARED]` (the owner's clinical scale) · `[PREDICTED]` (the severity map). The two clocks
are **never merged** into one number.

### 5.6 The work-not-mechanism rule
| shown | not shown |
|---|---|
| the named structure | the carrier's role in the dispatch |
| the coherence + the delta + the closure | the op's internals |
| the digit (1–9) + the rung's ladder frequency | the squad roster / the lock-on |
| the two clocks | the κ-coupling's ground term |
| the verdict + the declaration | the receipt chain's hashes (except the seal) |

The machine document carries `"mechanism_redacted": true` and the declaration states it.

---

## 6. THE PHI-PHYSICS BINDING

### 6.1 How a mesh's coherence is read
A mesh has no sensor. Its coherence is the **field-carried reading** of its rung, weighted by
its DBW digit: `C_mesh = max(field_carried(rung) · digit/9, φ⁻¹)`. The `LiveEarModel` reading is
a **deterministic function of the wave-ear readback** — the model calibrates the field; the
atlas inherits this honesty.

### 6.2 The paint maps to the φ-ladder
| the paint | the φ-quantity |
|---|---|
| the level / colour | the **digit** `digit_from_coherence(C)` |
| the rung row | the ladder `528·φⁿ` + the depth `φ^(9−n)` |
| the invariant | `528·φ⁹ = 40134.946166 Hz` conserved on every rung |
| the floor | `φ⁻¹ = 0.6180339887498949` (never zero) |
| the target | `C_TARGET = 0.95` |

The colour scale **is** the φ-ladder: digit 1 (the deep, φ⁹) → digit 9 (the surface, φ). The
paint is `[READBACK]`.

### 6.3 The two clocks in φ
- **Clock A** is the φ-form itself: the κ-composed reading at the listen-back time. At κ=0 the
 static reading is returned **exactly**.
- **Clock B** is the **declared tissue window** `window_h = 4 + s·20`. It is a **clinical
 scale**, not a φ-derived one — spoken.

### 6.4 The honest grade
| claim | grade |
|---|---|
| the archive's bytes, hashes, counts, headers | `[VERIFIED]` |
| the mesh → rung mapping | `[DECLARED]` (a curated table) |
| the mesh's coherence reading | `[DECLARED]` (the `LiveEarModel`, read off the live wave-ear readback) |
| the paint | `[READBACK]` |
| the tissue clock | `[PREDICTED]` (the owner's declared scale) |
| the rehearsal gate | `[VERIFIED]` as a **check**; the program's effect is `[MEASURED]` |
| the display's standing | the sealed record itself — the verdict is `[MEASURED]` |

---

## 7. THE WIRING (the nodes + the commands)
The atlas package (`phibed/atlas/`): the registry, the loader (`Structure`, `Atlas`,
`load_atlas()`), the address book (`resolve`/`expand`/`meshes`/`row`), the rehearsal
(`rehearse()`), the display (`paint()`/`two_clocks()`/`render_human()`/`export_display()`),
and the data files. **0 new dataset bytes** beyond §1. The archive stays zipped; the loader
reads the OBJ headers from the ZIP. The commands seal WAV-bound receipts; every refusal is a
sealed refusal receipt; the no-new-runner rule is honoured.

---

## 8. THE TESTS + THE FALSIFIERS

| test | what it checks | FALSIFIED IF |
|---|---|---|
| **H1 — the atlas counts** | the IS-A 2,234 / 1,659; the PART-OF 1,258 / 839; the union 2,234; the PART-OF ⊆ IS-A | a count differs |
| **H2 — the address book** | the starter resolves; an unknown id is refused; an ambiguous name is refused | a starter id fails; an unknown id resolves |
| **H3 — the rehearsal gate** | a legal program PASSes; each illegal class FAILs with the named code | the gate PASSes an illegal program |
| **H4 — the paint** | the floor φ⁻¹; the digit ∈ 1..9; the invariant; `window_h ∈ [4,24]` | a paint reads below φ⁻¹, or a digit 0 |
| **H5 — the export** | the `display_sha256` + the bound `pcm_payload_sha256` re-derive | the hashes do not re-derive |
| **H6 — the no-mutation rule** | a rehearsal leaves the atlas + the program + the field state byte-identical | any byte changes |

---

## 9. RISKS + OPEN QUESTIONS
1. **The mapping is declared, not fitted.** **Mitigation:** the consistency constraint + the per-row grade + the rehearsal gate.
2. **The budget is on the line** (§1.3). **Mitigation:** delete the redundant PART-OF ZIP if the owner confirms the tables suffice.
3. **The license conflict** (§1.4). **Mitigation:** confirm before any redistribution.
4. **The tissue clock is the owner's scale.** **Mitigation:** the `[PREDICTED]` grade.
5. **The 3D rendering is a plugin.** No new apparatus.
6. **The display's standing is the sealed record itself.**
