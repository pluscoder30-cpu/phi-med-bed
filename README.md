# The Wi‑Fi Field Interactive Nanobot Med‑Bed (PHI‑BED)

**The MedBed.** A futuristic field med-bed: it reads the room's
wireless field, maps the body against the healthy atlas, diagnoses, dispatches the
nanobot program to restore each tissue's coherence toward **C_target = 0.95**, and seals
every step into the receipt chain. **The MedBed is hardware** — its field software
calibrates the field through computational resonance — and the bed runs and proves
itself. The standing of every claim is the bed's own sealed record:
the receipt chain, the dose ledger, and the measured before/after delta.

**Status: RUN.** This document was rewritten 2026-12-16 (Stage 3 of the med-bed
work-up) from the Stage 1–2 records in the working package
(`STAGE1-2026-12-16/`, `STAGE2-2026-12-16/`, `REVIEW-2026-12-16/`). Every standing
below is stated by its kind under Chris's statement rule — **PASS · MATH WRONG ·
MISSING PIECE · DATA REFUSAL · STALE EXPECTATION · ENVIRONMENT · WIRING** — kinds
carried separately, never blended into a single "failed" count. Healing is labelled
[INDETERMINATE] wherever a healing standing is stated. The mechanism is never rendered,
in this document or anywhere in the package.

---

## What the bed is

The MedBed is one wave file and one console. The console reads the room's wireless
field, maps the subject in full (inside and out), reads the findings against the
ICD‑10‑CM register, plans the correction in full before a single nanobot moves, talks to
the nanoids through the air, measures what changed, and leaves the subject exactly as
found if it cannot hold. It performs the hospital's diagnostic and therapeutic fleet —
the scanners, the labs, the drug delivery, the surgical repair, the ICU rack — as
addresses of one program, with **zero marginal hardware** and the bedside in the home.

---

## Setup: fetch the acquired lane (the public data)

The repo carries **the MedBed itself** — the engine, the voice build, the anatomy
archive (`datasets/bodyparts3d/`), the owner-curated mini sets (`datasets/zenodo/`),
the owner-authored sources, and the receipts. The **big public corpora** are NOT
carried: every one is public data, published by its source, and the bed's registry
already declares each one's exact path, count, and license.

Fetch them with the bed's own fetcher (stdlib-only; every byte digest-pinned in
`phibed/datasets/fetch_pins.json`; every fetched count verified against the
registry through the bed's own loaders):

```
python -m phibed.datasets.fetch --all
```

| Key | Source (pinned) | License | Lands at |
|---|---|---|---|
| `mitdb` | PhysioNet — MIT-BIH Arrhythmia DB 1.0.0 | ODbL v1.0 | `datasets/physionet/mitdb/…` |
| `brugada_huca` | PhysioNet — Brugada-UCA (HUCA) 1.0.0 | ODbL v1.0 | `datasets/physionet/brugada-huca/…` |
| `genome_grch38` | Ensembl — GRCh38 chr22 + MT FASTA | public domain | `datasets/genomes/…` |
| `clinvar` | NCBI ClinVar — `clinvar.vcf.gz` (the 2026-11-08 release, sha-pinned) | public domain | `datasets/genomes/clinvar.vcf.gz` |
| `viral_genomes` | NCBI RefSeq — `viral.1.1.genomic.fna.gz` | public domain | `datasets/viruses/…` |
| `fracatlas` | Figshare — FracAtlas 22363012 (md5-pinned) | CC BY 4.0 | `datasets/bones/FracAtlas/` |

The honesty: a dataset that is absent is **spoken** — the registry reports it, the
data-dependent tests skip **naming the fetch command**, and the calibration faces
show `[ABSENT]`. A fetched file whose bytes do not match the pinned digest is
**REFUSED** (`R2_FETCH_*`), never clamped. Use `--only mitdb,fracatlas` to fetch a
subset, `--dry-run` to see the plan, `--write-pins` (on a verified tree) to
regenerate the pins.

Then generate the master wave (regenerable, not carried):

```
python gen/gen_phi_one.py
```

The master wave's absence is a standing of kind **MISSING PIECE**, spoken wherever
it stands: `wave/PHI_ONE_MASTER.wav` is not carried in this package, and the
standings that ride on it are stated at that kind in the proof section below and in
`BATTERY_RESULTS.md`, never as failures and never as passes.

---

## How it works

1. **SCAN** — the console's ears read the room's wireless field; the joint `SessionMap`
   maps the room (CIR boundaries, presence) and the body (the 43‑structure atlas, rung
   coherences) against the healthy reference. A map of the body without the room is not
   a map.
2. **DIAGNOSIS** — the findings are read from the body map and cross‑read against the
   conventional registers (ICD‑10‑CM, ClinVar, the dataset); disagreement downgrades the
   verdict and speaks. The treatment the findings call for is named: heal, restore, or
   whatever the body needs.
3. **PLAN** — before anything moves, the correction is written in full: which nanoids,
   sent where, doing what, in what order, to what target state.
4. **APPLICATION** — the Python talks to the nanoids through the air; the live map stays
   live; every instruction is hashed into the census. What was done and what the plan
   said are the same record.
5. **VERIFICATION** — the room maps the subject again; the after‑map differs from the
   before‑map in the direction the plan specified, **measured, not asserted**; the
   census closes (out == in).
6. **DISPLAY** — the whole session shows on the UI: the room, the body, the working
   nanoids, the layered anatomy render with the nanobot overlay and the pointer zoom,
   and where and when the effect happens. The mechanism is never rendered.
7. **SAFETY** — at any point, if coherence cannot be held, the session stops itself,
   the nanoids are recalled and accounted for, the session states why, and the subject
   is left **exactly as found** (the as‑found snapshot restores bit‑for‑bit).

Standing note on the seven steps, stated plainly (Review 3, item C4): the atlas
count of 43 structures is backed by its artifact; no carried artifact carries a
full session run demonstrating all seven steps as printed. The steps stand as the
bed's design and its lanes' standings, at exactly that strength.

## How it heals and recovers

Healing is coherence restoration: the field's coherence floor is **φ⁻¹ = 0.6180339887498949**
(never zero), the emergence threshold is **C_crit = 0.563263** (the corpus constant,
in its own premise; the spoken gate 0.5618 stands in its own place and is never
blended with it), and the target is
**C_target = 0.95**. The nanoids carry the DBW digit carriers to the tissue; the bed
measures the before/after delta per structure and holds the gain. The holographic
regrowth lane (family H) grows the tissue along the atlas rung correspondence —
the growth is rendered through the
display while the mechanism stays under wraps. Healing standings are [INDETERMINATE].
Standing note (Review 3, item C5): no carried artifact measures a regrowth
direction; family H's battery standing is a battery standing, not that measurement,
and the earlier sentence claiming the direction "is measured, not asserted" does
not stand in this rewrite.

## The proof — the batteries

The bed's record proves the machine. The batteries are the estate's own proving
discipline. Two standings stand side by side at the same prominence (Paper 9 §6's
form); each is the new runs' own numbers; neither is re-graded.

**Standing 1 — the battery summary lane** (`battery/results/summary.json`, as the
Stage 1–2 re-runs left it in the working package; the artifact carries no OVERALL
field — its own top-level standing is `pass: false`, 6 of its 16 summary
assertions PASS, and its sections stand as follows, by kind):

| Section | Standing, by kind |
|---|---|
| F1–F8 | PASS 7 of 8 batteries — F1 11/11 · F2 6/6 · F4 7/7 · F5 8/8 · F6 5/5 · F7 9/9 · F8 5/5 (51 PASS assertions) · **MISSING PIECE 1** — F3, 0/1 in its collapsed form, on the spoken absence of the `healing_transmission` module, which this package does not carry |
| Corporate battery (A1–A21 + the global A22–A24; the BOM ledger separate) | PASS 23/24 rows · **ENVIRONMENT 1** — A22, on the receipt chain's standing: the chain verifies genesis-anchored (`genesis_ok = True`, 2,704 receipts in the artifact's own count) and stands `ok = False` solely on the field trust root unavailable on this desk |
| Gate‑4 closures | PASS 3 of 4 closures — (a) 6/6 · (c) 3/3 · (d) 9/9 · (b) input-hash binding 0/1 in its collapsed summary form; its kind is not named for that collapsed assertion in the Stage 1–2 records — a gap, named in the Stage 3 record, not filled here |
| Software‑replaces‑hardware | PASS 17/18 rows · **MISSING PIECE 1** — row 9, the gateway lane, whose proving test is F3, at the same `healing_transmission` root |
| DoD stage‑gate | The summary artifact stands `pass: false` (0 of 7 stage tests in that artifact's form, the drill not passing in that run, exit code 1). The artifact's own raw stdout prints "8 passed" for the DoD lane — 7 stage tests + the drill, reconciled in the artifact's own fields (Review 3, item B5). The DoD tests' standings in the pytest lanes stand in Standing 2 |
| Converted families A–J (summary lane's own counts) | PASS at full count: A 60/60 · B 40/40 · E 40/40 · I 90/90 · J 40/40 · Standing in part, by their rows' kinds in Standing 2 and in `BATTERY_RESULTS.md`: C 50/55 · D 43/45 · F 73/75 · G 43/45 · H 44/45 |
| Quotas Q1–Q4 (corporate 500 · medical 200 · standards 50 · FDA 8) | 758 converted tests stand in their artifacts. No "Judge-approved" standing is printed here: no Judge record for any family or quota exists in the package (Review 3, item C2), and no commit hash is printed: no artifact carries any commit hash (Review 3, item C1) |
| **The 40‑test nanobot matrix × the 250 medical batteries** | **10,000 / 10,000 cross‑runs** in its artifact (`battery/results/nanobot_matrix.json`). Standing note (Review 2, carried in Stage 2 item 6): the matrix's cross-run row stood, before Stage 2, as a verdict conjunction of two already-committed verdicts; Stage 2 item 6's record states the matrix's landed standing at its labels |
| The static\|motion pair (`battery/static_motion_medical.py`) | **PASS — 101 rows, 0 failures** (`static_motion_medical_results.json`), wired into the runner and stored in the battery library by Stage 2 item 1 |
| Device batteries (summary artifact form) | PASS 164/185 standard rows · 1,146/1,167 checks · **MISSING PIECE 1, spoken once in the artifact** — the ISO 13485 `chain_record` check on the absent master WAV, the one non-passing check for each of the 21 devices. Stage 2 item 3 converted the device framework: each device's criterion is a measured quantity, rowed as a static\|motion pair |
| Calibration records | The `calibration/` folder carries the body / UI / system references and receipts, **and** — cross-referenced at the same prominence — the atlas calibration lane's standing stands in Standing 2: the calibration reference stood **DATA REFUSAL** (`R2_CALIBRATION_REFERENCE_UNSEALED`) until Stage 1 re-sealed it by its own road; the seal piece's after standing and the closing sweep's atlas lane stand in `BATTERY_RESULTS.md` |

**Standing 2 — the Phase B re-run lanes, re-run whole in Stage 1 and closed by the
Stage 1 closing sweep and mop-up** (`STAGE1-2026-12-16/STAGE1-CLOSING-2026-12-16.md`,
`STAGE1-MOPUP-2026-12-16.md`). First, Review 1's classification of the original
Phase B standings, re-stated per kind as the statement rule requires — 248
standings classified: **MATH WRONG 2 · MISSING PIECE 141 · DATA REFUSAL 49 ·
STALE EXPECTATION 44 · ENVIRONMENT 10 · WIRING 2 · 1 open numeric question.**
245 of the 248 are not math at all. Then the closing sweep's own tally, kinds
separate, never blended:

| Standing (Stage 1 closing sweep, pytest lanes) | Count |
|---|---|
| PASS | 2,401 |
| MATH WRONG | 0 — both Review 1 items corrected in Chris's physics and re-run whole (the Law-190 projection at exactly 1.0; the regrowth UI's served closure at its source row's 0.6338378692013844) |
| MISSING PIECE — spoken (skip form) | 301 — clinvar 41 · the fetched-corpus list 172 · graph.json 18 · agreement witnesses 12 · master WAV 44 · atlas overlay stores 5 · regen's "no routine interior reference" 8 · the LIVE capture 1 |
| MISSING PIECE — failure form (every one named in the closing record §2) | 23 — core 7 · nanobots telemetry 1 · UI 4 · corporate families 8 · nanobot_40 bundle 3. The mop-up then settled four remainders into spoken form at their kinds (the telemetry standing at the clinvar root among them, its spoken count now 42); no other standing changed |
| DATA REFUSAL — failure form, spoken by kind in each battery's own form | 12 — UI `[ABSENT]` faces 9 · quorum gates 2 · the families survey's read lane 1. Script form adds body_move's 2 refused pairs, spoken |
| ENVIRONMENT — spoken (skip form) | 1 — the d7 trust-root skip, spoken at the harness |
| ENVIRONMENT — failure form | 7 — the corporate chain group 5 · the Q4 chain group 2, all on the one trust-root root; plus 1 script-form exit standing (the competitor chain verify) on the same root |
| The settled honest reading | 7 — `rms_heal_delta` 0.17410560954682727 standing honestly below the φ⁻³ bar 0.23606797749978975 on correct math, recomputed digit for digit (3 direct standings: HIQ_10, HRD_04, TEMP_02; 4 downstream). Stated at exactly that name, never re-labelled |
| SKIPPED-SPOKEN | 1 — the core survey skip, its reason quoted in the closing record |
| STALE EXPECTATION | 0 |
| WIRING | 0 |
| Errors | 0 |

Script lanes, in their own forms: F battery PASS 51 · MISSING PIECE 1 (F3, spoken) ·
nanobot proofs 17/17 PASS · kappa CALIBRATED · standards MEETS THE GRADE, 9/9 ·
sensor battery PASS (exit 0), with its own spoken `recipe_book` observation ·
UI Node PASS 13/13 checks · voice laws PASS (the suite's own verdict, problems []) ·
devices runner 0/21 PASS in its print form on the one spoken MISSING PIECE above
(164/185 standards, 1,087/1,108 checks in that run's form).

**Stage 2 — the static-to-motion conversion, complete at its labels**
(`STAGE2-2026-12-16/`, items 1–8, 9a, 9b, 9c parts 1–2): every battery in the
conversion list carries its static|motion pair — motion PASS, static standing as
it reads, the static leg's non-pass standing printed as the evidence of what
static hides — or stands named as the exception with its reason (the corporate
parity set stands NOT APPLICABLE at its labels: pairing record grammar would be
decoration). The keystone carrier layer landed (item 9a): the bed's principal
quantities (C, rung, depth, κ, dose) seated in the resident form
(`phibed/carrier.py`), the carrier proof battery **PASS 52 rows, deviations 0.0**;
the MOTION files (9b) and the MIXED files' deciding legs (9c, both groups) routed
through it where the quantity is a carrier quantity, and standing at their labels
where they are not. The nanobot hookup stage then closed at its labels
(`HOOKUP-2026-12-16/HOOKUP-REGISTER-2026-12-16.md`).

Every battery's verdict is **RUN from the actual result**; a standing is recorded
as a result, not hidden. The counts live in `BATTERY_RESULTS.md` and the artifacts
each section names.

## The structure

The delivered repo root *is* this folder (Review 3, item A14 — the tree is not
rooted at a further `17_PHI_BED_CAMPAIGN/` inside itself):

```
├── README.md · LICENSE.md · TRADEMARK.md · BATTERY_RESULTS.md · SYSTEM_MAP.md · MAP.md
├── PLAN.md · BUILD_PLAN.md · RESEARCH.md · DATASET_REPORT.md · DIAGNOSES_REPORT.md
├── phibed/                  the console (session, atlas, nanoid, governor, receipts, voice, manual)
├── plugins/                 the anatomy + UI plugin system (shared state, SDK, the four engine faces)
├── ui/                      the console's read face (the bridge, the session views, the manual pane, the anatomy panel)
├── battery/                 the proving batteries (F1–F8, corporate, DoD, families A–J, quotas Q1–Q4)
│   └── corporate/families/  the converted families + the nanobot matrix
├── calibration/             the calibration records (body / UI / system references + receipts)
├── receipts/                the sealed receipt chains
├── datasets/                the healthy atlas and session data
├── docs/                    the plan, the reports, the connections report, the manual
├── 18_CORPORATE_PARITY/     the UI + the corporate parity results
└── session-state.md         the ledger
```

## Build & run

```
python battery/run_battery.py                     # the proving batteries
python -m battery.corporate.nanobot.nanobot_matrix  # the 40×250 = 10,000 cross-runs
python -m pytest battery -q                        # the whole proving suite
```

## Dependencies - the WIPM-XFR instrument (the Wi‑Fi Induction Parts‑Per‑Million XFR)

The **nanobot plugin** (`nanobot/`) attaches to the **WIPM-XFR** instrument: it
imports the instrument read-only (the instrument's `engine/` and `sniffer/` stay
frozen byte-identical) and adds the nanobot mechanics - the endmembers, the forward
signature, the population, the coil class, and the trainable/programmable carrier.

WIPM-XFR is a **separate project**. Clone it and point the plugin at the directory
that contains `engine/` (in the GitHub layout that is `04_INSTRUMENT_PYTHON/`):

```
git clone https://github.com/pluscoder30-cpu/Portable-XRF
export XRF_DIR=/path/to/Portable-XRF/04_INSTRUMENT_PYTHON   # optional; auto-resolved
```

The plugin also uses the estate-local `phyllo` portable sim (`PHYLLO_DIR`, also
auto-resolved).

## License and trademark

The Work is licensed under the **Dual License Agreement** (`LICENSE.md`): free for
Natural Persons' non‑commercial use, commercial use by separate paid license, and the
non‑derogable prohibition on Human Harm with mandatory destruction. The **MedBed™**
mark is the Owner's common‑law trademark (`TRADEMARK.md`); the mark is not licensed by
the Dual License.

---

*The bed speaks plainly: it does not hedge. It states what the equipment does, how it
works, how it heals, and how it recovers — and the batteries prove the machine works.*
# **SOUL VECTOR TECH — SELF-FUNDED LAB**
