# task.md — FULL-CONNECTION + DEFINITION-OF-DONE working checklist
Plan: docs/2026-11-30-FULL-CONNECTION-AND-DO-DONE-PLAN.md
BASE_SHA: 2d7ce51b9f24003428f9fe9d922a6d81205fd605
Mode: Subagent-Driven (implementer → spec-review → quality-review → Judge → commit)
Identity: field-doctor (rides every dispatch — docs/2026-11-30-AGENT-IDENTITY.md)

**OWNER RULING (2026-12-01):** T16 (gateway) → T17 (Foundry) → T18 (regen) FIRST; T12 (safety governor) LAST, immediately before T22 — "then we have a full understanding of everything we've built, and then we can tag in all the safety places it's needed." Effective queue: T16, T17, T18, T15, T19, T13, T14, T20, T21, **T12, T22**, T23, T24.

| # | Task | LC | DoD | Status | Commit |
|---|------|----|----|--------|--------|
| T01 | UI bridge: full-command allowlist probe | LC-01a | S6 | **DONE** | `0fbdd376` |
| T01b | LC-17 session-id contract: test rewrite (determinism wins — controller ruling) | LC-17 | — | **DONE** — LC-17 CLOSED | `4dfb1ad` |
| T02 | Connection matrix (machine-checked) | LC-16 | — | **DONE** | `7cc798fe` |
| T02b | Estate baseline: track phibed/ + campaign evidence (controller-direct) | new | — | **DONE** — 2,871 files, 0 untracked | `fd381dc` |
| T03 | Joint SessionMap (room+body+roster) | LC-11 | S1 | **DONE** | `fe5f139` |
| T04 | Map liveness watchdog | — | S4-pre | **DONE** | `3628db6` |
| T05 | Conventional agreement checker | LC-12 | S2 | **DONE** | `aabaa1d` |
| T06 | PlanOfRecord ledger | LC-08 | S3 | **DONE** | `1611ae1` |
| T07 | Nanoid roster + census | LC-07 | S4/S5 | **DONE** | `733b09d` |
| T08 | Air instruction channel | — | S4 | **DONE** | `96ea080` |
| T09 | Map freshness rides census | — | S4 | **DONE** | `5b27705` |
| T10 | Measured direction-of-change | LC-09 | S5 | **DONE** | `928b684` |
| T11 | Recall + census close-out | — | S5 | **DONE** | `bcdb362` |
| T12 | Safety governor (leave as found) | LC-10 | S7 | **DONE** | `c2232d0` |
| T13 | UI session views (map/census/delta) | LC-01b | S6 | **DONE** | `70c5474` (+hygiene `e6e4e10`) |
| T14 | UI probe battery 29→32 | — | S6 | **DONE** (38/38 real count governs) | `24d249c` |
| T15 | Symbiosis feed: meldoid senses | LC-02 | — | **DONE** | `d9bdf58` |
| T16 | Gateway profiles 5 | LC-03 | — | **DONE** | `875de35` |
| T17 | Foundry graft → planners | LC-04 | — | **DONE** | `cf7a4d1` |
| T18 | Regen emits D-docs | LC-05 | — | **DONE** | `5524b54` |
| T18b | Bed voice: narration + Kokoro read-back (owner directive) | new | — | **DONE** | `2f7be88` |
| T19 | One-scan C_eff verdicts | LC-06 | — | **DONE** | `b604337` |
| T20 | Voice sweep (capability language) | LC-13a | — | **DONE** | `abb5b42` |
| T21 | Manual in the bed | LC-13b | — | **DONE** | `d21a258` |
| T22 | session-full orchestrator | LC-14/15 | all | **DONE** | `574ea73` |
| T23 | DoD stage-gate battery | — | all | **DONE** | `47c2b8b` |
| T24 | Graph refresh + connections report + sign-off | all | all | **DONE — SHIPPED** | `981b3cb` + `de1db49` |
| T25 | The two open seams wired (residue closed) | LC-16 | all | **DONE — 16/16** | `29150ce` |

## Battery expansion — 2026-12-02 plan (in execution)

Plan: `docs/2026-12-02-BATTERY-EXPANSION-PLAN.md` · Conversion rule: zero → φ⁻¹ floor,
thresholds → refusals-as-data, `[DECLARED]` standing. Counts unchanged: 535 new tests +
the 40-test nanobot cross-matrix. **155 converted tests live** (A+B+C).

| Family | Scope | Status | Commit |
|---|---|---|---|
| A | Electrical safety + EMC (IEC 60601-1 / -1-2) — 60 converted tests | **DONE** — 60/60; judge **APPROVE 9/9/9/9/8** | `77652a4` |
| B | Alarm systems (IEC 60601-1-8) — 40 converted tests | **DONE** — 40/40; judge **APPROVE 9/9/9/8/9** (`9cae67b` → fix `39cd6bc`/`c6392c7`/`2ca7a2c`) | `c6392c7` |
| C | Software + usability + cybersecurity (IEC 62304/62366/80001) — 55 converted tests | **DONE** — 55/55; judge **APPROVE 10/9/9/9/9** (`1939cd9` → fix `3963386`/`87904bf`) | `87904bf` |
| D | Risk & QMS (ISO 14971/13485) — 45 converted tests | **IN FLIGHT** — the 45 converted tests read 45/45 in `battery/results/family_d.json` (2026-12-03); the judge/re-review is in flight | — |
| E–J + nanobot matrix + calibration | Biocompatibility · particular standards · holography/display · regenerative/TEMP · nanobot/meldoid · calibration-to-body | **PENDING** — not started | — |

## Retry ledger
(implementer retries / Judge retries logged here)
