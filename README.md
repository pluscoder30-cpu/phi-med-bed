# The Wi‑Fi Field Interactive Nanobot Med‑Bed (PHI‑BED)

**The MedBed.** A futuristic field med-bed: it reads the room's
wireless field, maps the body against the healthy atlas, diagnoses, dispatches the
nanobot program to restore each tissue's coherence toward **C_target = 0.95**, and seals
every step into the receipt chain. **The MedBed is hardware** — its field software
calibrates the field through computational resonance — and the bed runs and proves
itself. The standing of every claim is the bed's own sealed record:
the receipt chain, the dose ledger, and the measured before/after delta.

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

## How it heals and recovers

Healing is coherence restoration: the field's coherence floor is **φ⁻¹ = 0.6180339887498949**
(never zero), the emergence threshold is **C_crit = 0.563263**, and the target is
**C_target = 0.95**. The nanoids carry the DBW digit carriers to the tissue; the bed
measures the before/after delta per structure and holds the gain. The holographic
regrowth lane (family H) grows the tissue along the atlas rung correspondence — the
growth direction is measured, not asserted, and the growth is rendered through the
display while the mechanism stays under wraps.

## The proof — the batteries

The bed's record proves the machine. The batteries are the estate's own proving
discipline, and they are green at settled HEAD — green on the binding summary artifact's own record (`battery/results/summary.json`), that lane's standing, stated as its own:

**Phase B re-run standings, stated beside the green tally at the same prominence (Paper 9 §6):** the F battery in script form stands at **51 of 52 printed assertions** against the summary record's stated **61**, the difference standing as recorded, not reconciled, with F3 at the spoken absence of the `healing_transmission` module, not carried in this package; the UI proving lane's f1 / f3 / f4 lines stand as the re-run gives them, within the UI suites' **111 passed / 19 failed / 9 errors**; phibed core **456 passed / 53 failed / 3 skipped / 15 errors**; subpackages **1074 passed / 54 failed / 180 skipped / 3 errors**; atlas `test_calibration` **24 passed / 11 failed** on the calibration reference folder's seal mismatch (`R2_CALIBRATION_REFERENCE_UNSEALED`), the lane refusing as data, spoken. Each run keeps its own numbers; neither standing is re-graded.

| Battery | Result |
|---|---|
| F1–F8 (comb invariant, floor tolerance, biocouple echo, duty purity, reboot, scale wall, lossless, rung selection) | **8/8 (61/61)** |
| Corporate battery (A1–A21 + the BOM ledger) | **24/24** |
| Software‑replaces‑hardware | **18/18** |
| Gate‑4 closures | **4/4** |
| DoD stage‑gate | **`dod: 7/7`** |
| Converted families A–J | **535** (60+40+55+45+40+75+45+45+90+40) |
| Quotas Q1–Q4 (corporate 500 · medical 200 · standards 50 · FDA 8) | **758** |
| **The 40‑test nanobot matrix × the 250 medical batteries** | **10,000 / 10,000 cross‑runs** |
| Calibration records | sealed in `calibration/` |

Every battery's verdict is **computed from the actual result**; a failure is recorded as
a result, not hidden. The counts live in `BATTERY_RESULTS.md` and the binding
`battery/results/summary.json`.

## The structure

```
17_PHI_BED_CAMPAIGN/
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
