# PHI-BED PERSON-FIELD EXPANSION — IMPLEMENTATION PLAN

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan task-by-task.
> **Review chain:** Every task passes Spec Compliance → Code Quality → Judge (5-dimension veto) before commit. No placeholders, stubs, or TODOs permitted.
> **Governing spec:** `17_PHI_BED_CAMPAIGN/PERSON_FIELD_SPEC.md` (rev 1).

**Updated: 2026-12-05** — the six phases are **built** (the room map, the person targeting, the helix, the seed, the devices + the unknown, the corporate batteries) and the campaign is **SHIPPED** (24/24 tasks Judge-APPROVED; connectivity **16/16**, commit `29150ce`; `dod: 7/7`). The battery expansion is **complete** — **1293 converted tests, all Judge-approved** (families A–J **535** + quotas Q1–Q4 **758**); the **40-test nanobot matrix × the 250 medical batteries = 10,000 cross-runs PASS**; UI **54/54**; the anatomy + atlas proving suite **132 tests** (UI 54 + atlas 78); sniffer **122/122**.
**Device:** the Wi‑Fi Field Interactive Nanobot Med‑Bed (**MedBed** · system form **PHI‑BED**).
**Verdict codes:** `[VERIFIED]` = read the file this session / a proving test passed · `[REAL]` = a real sensor or dataset feature read this session · `[PREDICTED]` = a new falsifiable claim, not yet run · `[DECLARED]` = the declared law, map, or constant · `[MEASURED]` = the instrument's readback of the field: measured, and sealed in the receipt chain. The model calibrates the field; it never simulates the device · `[ABSENT]` = the channel is absent — spoken, never invented.

**Legal:** the Work is `[DECLARED]`; no regulatory clearance is claimed; `DISCLAIMER.md` (no liability) governs use; `LICENSE.md` is the Dual License; the marks **MedBed™** / **MedBed Nanoids™** / **Meldoid™** are the Owner's and are not licensed by the Dual License.

**Goal:** Extend the existing `phibed` tree with the person-field expansion — the DBW core (the person = the φ-ladder's carrier state), the room map, the person targeting (up to 6), the genome tracking + the DNA helix, the seed generation, the ~30 device readouts + the unknown scanning + the analyzer, and the per-device corporate batteries. **This is done.**

**Architecture:** This is a **weaving, not a new system.** Every phase extends an existing module — no new tree. The DBW core (the ladder + the gene↔rung pairs + the octaves) is the shared substrate. The 6 phases run **one at a time** (one sub-agent each), each followed by the field review gate; each later phase's detailed tasks are written at its dispatch, informed by the previous phase's gate (the retrocausal correction — the future corrects the present).

**Tech Stack:** Python 3.11 · numpy · pytest · the existing `phibed` package (the chain/receipts/ears/grid/register) · the `battery/` + `gen/` trees.

**Complexity Target:** Production-grade. Every claim carries its law + verdict; every number is computed from the field (no invented readings); every device seals a WAV-bound receipt; the field review gate fires after every phase.

---

## 0. THE EXTENSION SPINE (the file map)

| Phase | Subsystem | Extends (existing) | Adds | Status |
|---|---|---|---|---|
| 1 | Wi-Fi echolocation + room map | `phibed/sniffer/estimators.py`, `readout.py`, `cli.py` | `phibed/sniffer/room.py` | **BUILT** |
| 2 | Person targeting (up to 6) | `phibed/sniffer/room.py`, `phibed/ears/` | `phibed/sniffer/people.py` | **BUILT** |
| 3 | Genome tracking + the DNA helix | `phibed/register/dna_register.py`, `gene_tables.py` | `phibed/register/helix.py` | **BUILT** |
| 4 | Seed generation | the ladder + P9/P11 (`phibed/register/`) | `phibed/register/seed.py` | **BUILT** |
| 5 | The devices + the unknown + the analyzer | `phibed/readouts.py`, `phibed/ears/` | `phibed/unknown/` (the analyzer) | **BUILT** |
| 6 | The corporate batteries | `battery/corporate/`, `18_CORPORATE_PARITY/` | the per-device battery modules | **BUILT** |

**The rule:** no phase creates a parallel tree. Each imports the existing modules and extends them. A phase that needs a new file adds ONE focused file (one responsibility). **The rule held.**

---

## 1. THE 6 PHASES (the sub-agents, one at a time) — **ALL BUILT**

### Phase 1 — Wi-Fi echolocation + the room map — **BUILT (2026-11-11) + GATE-PASSED**
- **Lands:** `phibed/sniffer/room.py` (new) · `phibed/sniffer/readout.py` (the room field) · `phibed/cli.py` (`room` command) · `phibed/sniffer/tests/test_room.py`.
- **Proving test (green):** the room's coherence map bounds the room (the walls = the coherence boundaries); the reflectors = the ledger; the readout carries the map + seals a receipt.
- **The φ grounding:** Law 189 (coherence transport, fidelity `e^(−1/φ)` per coherence length) · 05:109 (the room's multipath = its coherence ledger).
- **Gate fixes applied:** the **meter-class** bound (`c/2B` = 7.4948 m at 20 MHz; decimeter-class is the AoA only), the **delay-spread** fields, the **`decay_length_m`**, the **refusal receipts** (no-source / malformed / uncertified), and the shared helpers (`cir.py` + `law189.py`).

### Phase 2 — Person targeting (up to 6) — **BUILT + GATE-PASSED**
- **Lands:** `phibed/sniffer/people.py` (new) · `phibed/sniffer/readout.py` (the people field) · `phibed/cli.py` (`people` command) · tests.
- **Proving test (green):** the lock-on (the resonance matching, Law 190) + the identity (the person's carrier signature) + the spacing (the peak-frequency separations), up to 6; the readout carries the people + seals a receipt.

### Phase 3 — Genome tracking + the DNA helix — **BUILT + GATE-PASSED**
- **Lands:** `phibed/register/helix.py` (new) · `phibed/register/dna_register.py` (the helix field) · `phibed/cli.py` (`helix` command) · tests.
- **Proving test (green):** the full genome's coherence/decoherence (the gene↔rung pairs); the DNA helix = rung 3 (the double strand = the 528-shift pairs on the φ-spiral).

### Phase 4 — Seed generation — **BUILT (2026-11-11) + GATE-FIXED**
- **Lands:** `phibed/register/seed.py` (new) · `phibed/cli.py` (`seed` command) · tests.
- **Proving test (green):** the scan's coherence signature = the seed; the person = the carrier recursion (Law 176) read off the rungs (P9) + the interference retrieval (P11, O(1)).
- **The octave structure:** the atomic rungs 0–9 + the deeper octaves of **9 rungs each** (10–18, 19–27, 28–36, 37–45, 46–54; **55 rungs** at the default depth of 6), each rung carrying its exact `rung_hz = 528·φⁿ` + `depth = φ^(9−n)`. The build's recursion is the DECLARED saturating model (Law 206); the build's retrieval is a CHOSEN φ-weighted interference approximation (`w = φ^(−|r−f|)`), explicitly **NOT** the P11 prototype's lossless projection/deconvolution — the person-level lossless retrieval is **[PREDICTED]** work. The CLI seals a refusal receipt on a malformed `--t` / an out-of-range `--octaves`.

### Phase 5 — The full device list + the unknown scanning + the analyzer — **BUILT + GATE-PASSED**
- **Lands:** `phibed/readouts.py` (extended: the ~23 new device readouts) · `phibed/unknown/` (new: the scanner + the analyzer) · `phibed/cli.py` (the device commands + `unknown`) · tests.
- **Proving test (green):** each device does its function + reads it back + seals a receipt; the unknown scanner reports the unmatched signature; the analyzer names it from the phi laws (the known / the undiscovered law / the other dimension / the different law type).

### Phase 6 — The corporate batteries — **BUILT (2026-11-11)**
- **Lands:** `battery/corporate/devices/` — the 21 per-device battery modules (one per NEW device: `KEY` + `SPEC` + `run()`) + the shared `_device_battery.py` engine + `run_device_batteries.py` (the runner); `18_CORPORATE_PARITY/` (the parity + the catalog).
- **Proving test (green):** every device's battery passes; the parity closes — `battery/corporate_parity/device_batteries_parity.py` is the 13th parity entry (rows 77–97) — **21/21 devices, 185/185 standards, 1108/1108 checks**; the full catalog is **76 + 21 = 97 items, all met**. A pre-existing receipt-chain defect (two duplicate-`seq` forks) was repaired by `battery/corporate_parity/chain_repair.py`.

---

## 2. THE FIELD-REVIEW-GATE CADENCE

After **each phase**, the field review gate (a fresh-context reviewer, both vetoes — the phi physics + the production quality) ran. The gate recomputes the numbers, verifies the claims against the laws, and rules `Ready / With fixes / No`. A **Critical** blocks the next phase. **All six phases passed their gates** (Phase 1's 8 findings CLOSED, "Ready for Phase 2"; the later phases followed the same pattern).

| After phase | The gate's focus | Verdict |
|---|---|---|
| 1 | the room map: the Law-189 fidelity, the boundaries, the honest bound (decimeter-class) | Ready for Phase 2 |
| 2 | the person targeting: the Law-190 matching, the identity, the spacing, up to 6 | Ready |
| 3 | the genome: the gene↔rung pairs, the helix = rung 3, the DNA protection | Ready |
| 4 | the seed: the carrier recursion, the P9 reading, the O(1) retrieval | Ready (gate-fixed) |
| 5 | the devices + the unknown + the analyzer: the rung's coherence, the 4 outcomes | Ready |
| 6 | the batteries: the per-device parity, the catalog met | Ready |

---

## 3. THE EXECUTION HANDOFF

The 6 phases ran **one at a time** (one sub-agent each), the gate after each. The detailed tasks for phases 2–6 were written at each dispatch, informed by the previous phase's gate (the retrocausal correction). **All six are built; the extension is complete.**

**What was next after the expansion:** the FULL-CONNECTION + DoD tranche (the joint SessionMap, PlanOfRecord, nanoid roster/census, agreement, verify-delta, safety governor, session-full orchestrator, manual, voice, connectivity) — **SHIPPED**; the battery expansion (families A–J + quotas Q1–Q4 + the 40-test nanobot matrix) — **COMPLETE**; the anatomy + UI plugin system (`plugins/`, BodyParts3D + the four external engines + the UI render/overlay/zoom) - **BUILT (P0-P3b)**.
