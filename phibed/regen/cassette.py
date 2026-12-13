# phibed/regen/cassette.py
# -*- coding: utf-8 -*-
"""phibed/regen/cassette.py — THE CASSETTE'S D-DOCUMENT LANE (LC-05).

The regen estate GROWS the lattice — and a growth without a record is a
growth nobody can audit. T18's glue: the cassette path's stage facts
reach the house's D-document record lane (``reports.store.emit``), so
the session record can CITE the regen's work instead of trusting it.

THE D-GRAMMAR (the canonical definitions live in ``phibed/reports`` —
the D1-D10 suite; see ``phibed/reports/templates.py`` ``SCHEMAS`` and
``phibed/reports/__init__.py``):

  D4  the step report (``phibed/step-report-v2``) — every step's
      professional record; here, the STEP TEMPLATE of one cassette
      stage (the stage's name/order, its parameters, its computed
      facts, the seat/cast reference — T17's ``cast_ref`` when a stage
      consumed a published cast, ABSENT-spoken when it did not).
  D5  the telemetry report (``phibed/telemetry-report-v1``) — the
      watch path's beat record; built in ``regen/monitor.py`` by
      lifting the EXISTING beat bodies verbatim (body parity, no new
      computation).
  D7  the cure summary (``phibed/cure-summary-v1``) — the whole
      program's sealed close; here, the regen run's completion record
      (the stage summary, the counts, the emitted documents'
      kinds/shas, the final coherence state spoken — chain-cite-able
      for the session record).

The builders ADD NO NUMBER: every fact is the stage's own computed
result (the house rule — the suite is a renderer + a writer, never a
new source of numbers). The CALLER (``phibed/cli.py``'s regen lane)
emits through ``reports.store.emit`` and seals ONE chain receipt that
carries every document it emitted.
"""
from __future__ import annotations

from phibed import C_CRIT, C_TARGET, F_BASE, PHI

#: The invariant, WOVEN from the anchors (never typed as a literal).
LADDER_HZ = F_BASE * PHI ** 9

#: The regen record lane's law (the ladder + the coherence laws + the
#: never-zero floor; the C-crit is Law 183's 0.563263, never the
#: wrong phi_constants.C_CRIT).
REGEN_DOC_LAW = (
    "Law 195/206 (the fold's coherence work, recorded per stage) + "
    "Law 183 (C_crit = 0.563263) + Law 2394/2395 (the ladder + the "
    f"invariant 528*phi^9 = {LADDER_HZ:.6f} Hz) / Law 171 (the "
    "never-zero phi^-1 floor; absent is spoken, never invented)")

#: The regen record lane's standing declaration (the honesty invariant).
REGEN_DOC_DECLARATION = (
    "a growth without a record is unauditable — every cassette stage's "
    "template facts are written and hash-bound to the receipt chain; "
    "the mechanism is [DECLARED], the numbers [MEASURED] until a live "
    "drive runs them; the C_target is "
    f"{C_TARGET} and the C_crit is {C_CRIT} (Law 183)")

#: The spoken cast absence (the T17 interplay): the cassette path
#: computes its register INLINE (the Foundry's ``canon_register``) — no
#: published cast envelope is consumed, so no stage may carry a cast
#: ref it does not hold.
CAST_ABSENT_SPOKEN = (
    "cast_ref [ABSENT] - this stage consumed no published cast "
    "envelope (the cassette's register is computed inline by the "
    "Foundry's canon_register); absent is spoken, never invented "
    "(Law 171)")


def build_stage_document(stage: dict, *, seq=None, person_id=None,
                         session_id=None, law=REGEN_DOC_LAW,
                         declaration=REGEN_DOC_DECLARATION) -> dict:
    """The D4 step-template document from ONE cassette stage's facts.

    ``stage`` carries the template facts — no new number:
      {"stage": the stage's name, "order": its position (1-based),
       "organ": the organ key, "parameters": the stage's inputs,
       "facts": the stage's own computed results,
       "cast_ref": the published cast's sha256 (None when no cast was
                   consumed), "cast_spoken": the cast reference's spoken
                   state, "refused": the stage's refusal (the dispatch's
                   shortfall speaks its code, never silent),
       "path_key": the unique file stem}.
    """
    body = {
        "stage": stage.get("stage"),
        "order": stage.get("order"),
        "organ": stage.get("organ"),
        "parameters": stage.get("parameters") or {},
        "facts": stage.get("facts") or {},
        "cast": {
            "cast_ref": stage.get("cast_ref"),
            "spoken": (stage.get("cast_spoken") or CAST_ABSENT_SPOKEN),
        },
    }
    verdict = "[REFUSED]" if stage.get("refused") else "[DECLARED]"
    return _new_d4(
        f"the cassette stage - {stage.get('organ')} - "
        f"{stage.get('stage')} (order {stage.get('order')})",
        body, verdict=verdict, path_key=stage.get("path_key"),
        person_id=person_id, session_id=session_id, seq=seq,
        law=law, declaration=declaration)


def build_completion_document(summary: dict, *, seq=None, person_id=None,
                              session_id=None, law=REGEN_DOC_LAW,
                              declaration=REGEN_DOC_DECLARATION) -> dict:
    """The D7 completion document: the regen run's sealed close.

    ``summary`` carries the run's own facts:
      {"organ", "sex", "n_stages", "stage_names", "counts": {...},
       "documents": [{"kind", "id", "sha256"} ...] (the stage D4s, whose
       content hashes were taken at build time — the D7's own record
       rides the same receipt, its hash carried by the receipt's
       documents block, never self-referential),
       "final_coherence": {"c_carried", "c_target", "c_crit",
       "verdict"} (spoken), "refused", "refusal_code", "spoken"}.
    """
    body = {
        "organ": summary.get("organ"),
        "sex": summary.get("sex"),
        "n_stages": summary.get("n_stages"),
        "stage_names": summary.get("stage_names") or [],
        "counts": summary.get("counts") or {},
        "documents": summary.get("documents") or [],
        "final_coherence": summary.get("final_coherence") or {},
        "refused": bool(summary.get("refused")),
        "refusal_code": summary.get("refusal_code"),
        "spoken": summary.get("spoken") or "",
    }
    verdict = "[REFUSED]" if summary.get("refused") else "[DECLARED]"
    return _new_d7(
        f"the regen completion - {summary.get('organ')}", body,
        verdict=verdict, path_key=summary.get("path_key"),
        person_id=person_id, session_id=session_id, seq=seq,
        law=law, declaration=declaration)


def _new_d4(title, body, *, verdict, path_key, person_id, session_id,
            seq, law, declaration) -> dict:
    from phibed.reports.templates import new_doc  # noqa: PLC0415
    return new_doc("D4", title, body, person_id=person_id,
                   session_id=session_id, seq=seq, path_key=path_key,
                   law=law, declaration=declaration, verdict=verdict)


def _new_d7(title, body, *, verdict, path_key, person_id, session_id,
            seq, law, declaration) -> dict:
    from phibed.reports.templates import new_doc  # noqa: PLC0415
    return new_doc("D7", title, body, person_id=person_id,
                   session_id=session_id, seq=seq, path_key=path_key,
                   law=law, declaration=declaration, verdict=verdict)


__all__ = ["CAST_ABSENT_SPOKEN", "REGEN_DOC_DECLARATION", "REGEN_DOC_LAW",
           "build_completion_document", "build_stage_document"]
