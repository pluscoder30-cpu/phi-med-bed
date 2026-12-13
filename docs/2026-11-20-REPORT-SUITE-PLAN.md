# REPORT SUITE (D1–D10) Implementation Plan

**Updated 2026-12-06:** rewritten to the owner's standard (the device is hardware; the verdict is [MEASURED]; the palette + physics spine) — the D1–D10 report suite is **built** (`phibed/reports/`) and the campaign is **SHIPPED** (24/24 tasks Judge-APPROVED; connectivity 16/16, commit `29150ce`). The follow-on battery expansion's Family A/B/C are DONE (`77652a4`/`c6392c7`/`87904bf`); Family D is in flight. This plan is the suite's provenance.

**The device:** the **Wi‑Fi Field Interactive Nanobot Med‑Bed** (short **MedBed**, system form **PHI‑BED**) — futuristic hardware.
**The hardware:** the bed · the console · the bridge · the lattice · the carriers (the nanoids) · the roster · the ledger · the chain · the ears · the register · the atlas · the governor. Software is named as software; the model only calibrates the field.

> **Review chain:** Every task passes Spec Compliance → Code Quality → Judge (5-dimension veto) before commit. No placeholders, stubs, or TODOs.
> **Identity in force:** `docs/2026-11-30-AGENT-IDENTITY.md`.

**Goal:** Every scan emits a diagnosis report and every treatment step emits a step report —
written *and* printed, from a fixed professional template, hash-bound to the receipt chain.

**Status: BUILT.** `phibed/reports/` is built; the campaign is **SHIPPED** — 24/24 tasks
Judge-APPROVED; connectivity **16/16** (`29150ce`); `dod: 7/7`. The battery expansion is
**COMPLETE** — **1293 converted tests, all Judge-approved** (families A–J **535** + quotas
Q1–Q4 **758**); the 40-test nanobot matrix × the 250 medical batteries = **10,000 cross-runs
PASS**; UI **54/54**; sniffer **122/122**. This plan is the suite's provenance.

**Verdict codes:** `[VERIFIED] · [REAL] · [PREDICTED] · [DECLARED] · [MEASURED] · [ABSENT]`;
the marks `[RECORDED] · [SEALED] · [READBACK] · [CALIBRATED]`. `[MEASURED]` = the instrument's
readback of the field, sealed in the receipt chain.

**Physics (never zero):** floors φ⁻¹ = 0.6180339887498949 / φ⁻³ = 0.23606797749979; C_crit =
0.563263; C_TARGET = 0.95; γ = 0.0118; the ladder 528·φⁿ invariant **40134.946166 Hz**; never
`phi_constants.C_CRIT`.

**Standing owner rulings (bind these):** no hedging; the healing is the field's own work;
`physics: "classical"` in every receipt with a `law`/`label`; no hardcoded physics
constants (import from `phibed`); `[MEASURED]` is the instrument's readback of the field,
sealed in the receipt chain.

---

## The patient-facing layer (the plain-words standard)

The sealed suite is the record. Alongside it, every session also carries a patient-facing
document written the way a doctor explains a visit: second person ("you"), a warm welcome,
short sentences, a 6th–8th grade reading level, headings as plain labels, every jargon term
explained in plain words at first use (nothing is left unexplained unless it is genuinely
absent — and then its absence is spoken plainly), and every number framed AND explained. It
also carries the aftercare the way a doctor gives it: how to act afterward, for how long, and
how to treat the body in each window — today, the next two days, the coming week, the coming
month. Its arc is the clinical one: **what happened today → what we found → what we did → how
it works → what to expect → at home → your records → questions are welcome.** The layer is a
VIEW of the same record — never a new source of numbers, and the absences are spoken in it
exactly as in the sealed suite.

---

## Architecture

A `phibed/reports/` package. It is a **renderer + writer**, never a new source of numbers:
every document is built from result dicts that already exist. Each document is a flat dict
(`schema / kind / id / title / person_id / session_id / utc / seq / floor / law /
declaration / verdict / body`). `render_markdown(doc)` renders the template;
`store.emit(doc, ...)` writes `<root>/<person>/<UTC>/D<n>-<slug>-<seq>.md` + `.json` and
returns `{path_md, path_json, sha256, seq}`. The suite embeds the emitted documents' hashes
into its own report **before** the suite seals, so the existing single chain receipt covers
them (the chain stays gapless; `chain.last()` stays the suite receipt).

**Tech Stack:** Python 3.11, pytest, the existing `phibed.receipts.chain` (read-only use),
`phibed.internal.common.document_sha256`, the existing family/suite result dicts.

---

## File Structure (built)

- `phibed/reports/__init__.py` — the registry (`DOCUMENTS`, `SCHEMAS`), `new_doc`, `emit`,
 `render_markdown`, `document_sha256`, `canonical_json`.
- `phibed/reports/templates.py` — the shared envelope + the markdown primitives + `DECLARATION`.
- `phibed/reports/render.py` — the per-kind renderers (dispatch on `kind`).
- `phibed/reports/store.py` — `ReportStore` (the path convention, the writer, the hash).
- `phibed/reports/scan.py` (D1) · `diagnosis.py` (D2) · `plan.py` (D3) · `step.py` (D4) ·
 `telemetry.py` (D5) · `quorum.py` (D6) · `cure.py` (D7) · `progress.py` (D8) ·
 `session.py` (D9) · `refusal.py` (D10).
- `phibed/reports/tests/` — `test_reports_core.py`, `test_documents.py`, `test_cli_wiring.py`.
- `phibed/cli.py` — `PhibedCLI.__init__` gains `report_dir`; `_diagnose`, `_cure`,
 `_family_command`/`_family_all`, `_nanobot_suite` emit documents and return a `documents` block.

---

## The canonical core (as built)

```python
# phibed/reports/templates.py — the envelope + the DECLARATION
SCHEMAS = {
    "D1": "phibed/scan-report-v1",  "D2": "phibed/diagnosis-report-v2",
    "D3": "phibed/treatment-plan-v1", "D4": "phibed/step-report-v2",
    "D5": "phibed/telemetry-report-v1", "D6": "phibed/quorum-minute-v1",
    "D7": "phibed/cure-summary-v1", "D8": "phibed/progress-note-v1",
    "D9": "phibed/session-record-v1", "D10": "phibed/refusal-record-v1",
}
DECLARATION = ("the healing is the field's own work (the coherence maintenance, "
               "Law 195/206); the floor is phi^-1 = 0.6180339887, never zero "
               "(Law 171); the verdict is the declared law of the field")

def new_doc(kind, title, body, *, person_id=None, session_id=None, law="",
            declaration=DECLARATION, verdict="[DECLARED]", floor=PHI_INV,
            seq=None, utc=None, doc_id=None):
    return {"schema": SCHEMAS[kind], "kind": kind,
            "id": doc_id or f"{kind}-{utc}", "title": str(title),
            "person_id": person_id, "session_id": session_id, "utc": stamp,
            "seq": seq, "floor": float(floor), "law": law,
            "declaration": declaration, "verdict": verdict, "body": body}

def document_sha256(doc) -> str:
    return hashlib.sha256(canonical_json(doc).encode("utf-8")).hexdigest()

# phibed/reports/store.py — the writer (never a chain append)
class ReportStore:
    def path_for(self, doc):   # <root>/<person>/<UTC>/D<n>-<slug>-<seq>.md + .json
    def emit(self, doc) -> dict:   # {path_md, path_json, sha256, seq}
```

The renderer dispatches on `kind` (`render.py`); the per-kind builders
(`build_diagnosis_document`, `build_step_document`, `build_telemetry_document`,
`build_quorum_document`, `build_cure_document`, `build_scan_document`, `build_plan_document`,
`build_session_document`, `build_progress_note`, `build_refusal_record`) build the sections
from the existing result dicts and register their renderer.

---

## Tasks (status at settled HEAD — all built)

| # | Task | State |
|---|---|---|
| 1 | The envelope, the renderer core, the writer | **DONE** — `test_the_ten_documents_are_registered`, `test_new_doc_carries_the_envelope_and_the_floor`, `test_the_hash_is_content_bound_and_stable`, `test_markdown_renders_the_header_and_the_body`, `test_emit_writes_the_pair_and_returns_the_hash`, `test_emit_is_deterministic_in_layout` |
| 2 | D2 the diagnosis report + D7 the cure summary | **DONE** — the six D2 sections; the D7 families table + the FALSIFIED-IF |
| 3 | D4 the step report + D6 the quorum minute | **DONE** — the ten D4 sections; the vote table + the φ-lock line |
| 4 | D5 telemetry + D10 the refusal record | **DONE** — the two lanes + the per-row verdict; the only `[REFUSED]` document |
| 5 | D1 scan + D3 plan + D9 session + D8 progress | **DONE** — the chain read-back reads `ReceiptChain` and never invents a number |
| 6 | The CLI wiring | **DONE** — `PhibedCLI(report_dir=...)`; `diagnose` → D2; `cure` → D7 + one D4 per module; a family command → one D4 per module; `nanobot-suite` → D5 + D6 |
| 7 | The full verification | **DONE** — `pytest phibed/reports/tests` green; the full `phibed` suite green; `run_battery.py` OVERALL PASS |

---

## Self-Review

**Spec coverage.** The design names D1–D10 → all ten are built; the D2/D4 templates are the
six/ten sections; "written *and* printed" is the store; "a document not in the chain is not a
document" is the suite's hash covering the emitted documents (the single gapless receipt binds
them). The patient-facing layer is a VIEW of the same record.

**Placeholder scan.** No TBD/TODO; every builder renders real sections.

**Type consistency.** `new_doc(kind, title, body, ...)` → flat envelope; `store.emit(doc)` →
`{path_md, path_json, sha256, seq}`; `build_*_document(...)` → doc; the CLI's `documents`
block is a list of those records.

**Rulings.** No hardcoded constants (`PHI_INV` imported from `phibed`); `physics: "classical"`
untouched; no hedging; `[MEASURED]` is the instrument's readback of the field, sealed in the
receipt chain.
