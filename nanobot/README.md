# nanobot/ — the map

*The airborne nanobots' software: the Wi-Fi is the instrument, the code is the
sensor. Corpus physics only. Zero does not exist — it is the dynamic binary
waveform (φ⁻¹ ↔ φ⁻² at the 528 Hz anchor's phase, average 0.5 exactly).*

Reorganized **2026-12-05** (backup of the pre-reorg tree:
`../BACKUPS/nanobot_pre_reorg_2026-12-04.zip`, plus a copy of the plugin).
The sealed chain moved to `data/` **byte-identical** (sha256
`6ffbf75e5a55dc2fd4ee358e6632d125cc240f5be06781c84f4d6a49ae1f4325`,
228 receipts, `verify_chain` ok, genesis ok).

## Folders

| folder | what lives there |
| :--- | :--- |
| `core/` | the library every other module imports: `nanobot_plugin.py` (endmembers, forward signature, coupling/carrier model, the arrangement-not-creation readback, the **sealer**), `nanobot_sensors.py` (the Wi-Fi sensor suite: echolocation, radio map, CSI phase, range tracking, AoA, node field, mode spectrum, geometry), `nanobot_field_test.py` (Hebbian training + 816D program round-trip primitives) |
| `programs/` | `nanobot_flash.py` (the five controller programs: DRIVE/EAR/FORM/LEARN/BUILD), `nanobot_fleet.py` (the flashed-fleet capability exercise) |
| `simulations/` | the in-room calibration runs: `nanobot_simulations.py` (the three in-room proofs), `nanobot_operation_sim.py` (50-member swarm), `nanobot_room_sim.py` (map + growth), `nanobot_smallest_recipe.py` (MAGNET_CHAIN_v0 end-to-end), `nanobot_start_run.py` (the start-small protocol), `nanobot_growth_test.py` (through the phyllo's own grow sim), `nanobot_survey.py` (the fleet flies the room) |
| `batteries/` | the proving suites: `nanobot_sort.py`, `nanobot_proofs.py`, `nanobot_standards.py`, `nanobot_competitor_tests.py`, `nanobot_calibration.py` (writes the manifest), `nanobot_kappa.py` (coil readout) |
| `tools/` | `make_room_model.py` (builds `../data/ROOM_MODEL.html`), `sc_room.py` + `sc_release.py` (system checks), `seal_competitor_bench.py` + `seal_risk_register.py` (sealers) |
| `docs/` | every narrative doc: plan, manual, sensors, the three in-room proofs, smallest recipe, bench checklist, gauntlet, calibration manifest, competitor bench, risk register, plugin |
| `data/` | the sealed records: `NANOBOT_CHAIN.jsonl` (228 receipts), `BENCH_SPECTRUM.json` + report + receipt, `ROOM_MODEL.html`, `RISK_REGISTER.json` |

Excluded from this campaign copy: `dead_code/` (dead) and
`.field_review_state.json` (the field-review-gate's review metadata).

## The one path rule

Every module bootstraps `core/` and imports the ONE shared resolver,
`core/nanobot_paths.py`:

```python
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
from nanobot_paths import NB_ROOT, PHYLLO_DIR, XRF_DIR, register_paths

register_paths()
```

`nanobot_paths` walks UP from the plugin's own root until it finds each
sibling, so the copy works from any home in the estate:

| root | resolved by | env override |
| :--- | :--- | :--- |
| `NB_ROOT` | the plugin's own root | `NANOBOT_ROOT` |
| `XRF_DIR` | the nearest ancestor holding `XRF/engine` (the frozen instrument) | `XRF_DIR` |
| `PHYLLO_DIR` | the nearest ancestor holding `assembler/phyllo/phyllo_portable/sim` (recipe book, corpus transport, grow sim) | `PHYLLO_DIR` (legacy `PHYLLO_SIM`) |

**WIPM-XFR (the Wi‑Fi Induction Parts‑Per‑Million XFR) is a separate project.** The plugin imports the instrument read-only
(`engine/` + `sniffer/`, frozen byte-identical); it does not ship it. Clone it
and point `XRF_DIR` at the directory holding `engine/` (in the GitHub layout
that is `04_INSTRUMENT_PYTHON/`):

```
git clone https://github.com/pluscoder30-cpu/Portable-XRF
export XRF_DIR=/path/to/Portable-XRF/04_INSTRUMENT_PYTHON   # optional; auto-resolved
```

`register_paths()` puts `core/ programs/ simulations/ batteries/ tools/`,
`XRF_DIR`, `PHYLLO_DIR`, and the campaign root on `sys.path`, so the flat
imports (`import nanobot_plugin as NB`) and the siblings (`engine`, `sniffer`,
`recipe_book`, `corpus_transport`, `ship_growth_sim`, `phyllo_lsystem`) work
from any folder. The chain home is `NB_ROOT/data/NANOBOT_CHAIN.jsonl`.

## The verdict palette (the owner's standard)

The device is the **MedBed** — the Wi‑Fi Field Interactive Nanobot Med‑Bed
(MedBed / PHI‑BED) — hardware. The field software calibrates the field; it
never simulates the device. Every run carries one of these hardware verdicts:

| verdict | meaning |
| :--- | :--- |
| `[MEASURED]` | the instrument's readback of the field: measured, and sealed in the receipt chain (the primary verdict on a run) |
| `[RECORDED]` | the calibration / field-modelling run is recorded (the declared synthetic recorder, the rehearsal loopback row) |
| `[SEALED]` | the receipt-chain seal on the artifact |
| `[READBACK]` | the instrument readback surface (WIPM-XFR's element register; the display's paint) |
| `[CALIBRATED]` | the calibration proper, never the device |
| `[ABSENT]` | the channel is absent — spoken, never invented |

A "simulated" verdict is not a verdict here. The calibration runs are named as
calibration / field-modelling; the device is never called a simulation.

## How to run

From the `nanobot/` folder (any cwd works — paths are file-relative):

```
python core/nanobot_plugin.py log          # the endmember library (no seal)
python batteries/nanobot_calibration.py    # the calibration table (no seal)
python batteries/nanobot_sort.py            # the sort + arrangement  (seals)
python simulations/nanobot_smallest_recipe.py   # MAGNET_CHAIN_v0     (seals)
python tools/sc_release.py                 # release-integrity check — currently 6/7
                                           # (engine/inversion.py: disk 26542 B vs zip 26536 B;
                                           #  re-freeze the WIPM-XFR release zip to restore 7/7 — see The freeze)
python tools/sc_room.py                    # recompute the sensor run vs the HTML
python -c "import sys; sys.path.insert(0,'core'); from nanobot_paths import register_paths; register_paths(); import sniffer.receipt as r; v=r.verify_chain('data/NANOBOT_CHAIN.jsonl'); print('receipts', v['n'], 'ok', v['ok'], 'genesis_ok', v['genesis_ok'])"
```

Anything with `(seals)` appends a receipt to `data/NANOBOT_CHAIN.jsonl`.
Never edit that file or the two `BENCH_SPECTRUM*.json` inputs by hand.

## The freeze (BROKEN — 6/7, re-freeze required)

`tools/sc_release.py` now reports `ALL_7_IDENTICAL False`: 6 of the 7 core
files are byte-identical to `XRF_RELEASE_2026-11-09.zip`, but
`engine/inversion.py` differs — disk_len 26542 vs zip_len 26536, a 6-byte
comment edit ("noiseless simulation" -> "noiseless forward response") made
concurrently in the XRF tree. The other six (`sniffer/cli.py`,
`sniffer/receipt.py`, `sniffer/session.py`, `engine/constants.py`,
`engine/forward.py`, `engine/elements.py`) still PASS. The WIPM-XFR release zip must be
re-frozen from the current instrument to restore 7/7. The nanobot tree
imports the instrument read-only; nothing here writes to WIPM-XFR.

## Known cosmetic stale reference

`XRF/watch_portable/nanobot_bridge.py` docstring still says
`assembler/nanobot/nanobot_plugin.py` (now `assembler/nanobot/core/nanobot_plugin.py`).
It is a comment in the XRF tree; WIPM-XFR is never edited, so it stays.
The bridge imports nothing from this folder (it is its own stdlib mirror).

## Read next

- `../SESSION_STATE.md` — how the whole project runs, the Wi-Fi discipline,
  the ten sensors, the DICTIONARY state, what's next
- `../PLANS/2026-12-05-WIFI_SENSOR_PLAN.md` — the sensor-fix + corporate-battery plan
- `docs/THE_NANOBOT_PLAN.md` → `docs/NANOBOT_MANUAL.md` for the how-it-works
# **SOUL VECTOR TECH — SELF-FUNDED LAB**
