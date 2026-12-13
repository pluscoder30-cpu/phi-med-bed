# -*- coding: utf-8 -*-
"""D4 — the TREATMENT STEP REPORT (every step's professional record).

Ten sections: THE ADDRESS · THE TECHNIQUE · THE BEFORE · THE ACTION · THE
AFTER · THE QUORUM · THE VERIFICATION · THE DOSE · THE HOLD · THE SEAL.

The document is built from the cure module's entry + the program it ran. It
adds no number: every value is the module's own computed result. An ABSENT
value reads ``[ABSENT]`` — never a false ``0.000000`` (absent is spoken).
"""
from __future__ import annotations

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI
from phibed.reports.render import register
from phibed.reports.templates import ascii_, fmt_number, new_doc, wrap

#: The invariant, WOVEN from the anchors (never typed as a literal).
LADDER_HZ = F_BASE * PHI ** 9

_STEP_LAW = (
    "the mission READ -> RECOGNIZE (Law 190) -> TARGET (C <= C_crit = "
    f"{C_CRIT}, Law 195) -> SPLICE (the C_crit-guarded digit, Law 171) -> "
    f"RE-COHERE (C += gamma*(C_target - C), gamma = {GAMMA}, "
    f"C_target = {C_TARGET}, Law 206) / Law 2394/2395 (the ladder + the "
    f"invariant 528*phi^9 = {LADDER_HZ:.6f} Hz) / Law 7 (the integer dose "
    "ledger: served + owed == granted) / Law 171 (the never-zero phi^-1 floor)")

_ABSENT = "[ABSENT]"


def _techniques() -> dict:
    """The program's technique roster (empty when the lane is absent)."""
    try:
        from phibed.nanobots.program import TECHNIQUES
    except Exception:  # the roster is absent -> the stage list is spoken
        return {}
    return TECHNIQUES or {}


def _stages(technique: str) -> list:
    """The technique's DECLARED stages (the program's own roster)."""
    spec = _techniques().get(technique) or {}
    return list(spec.get("stages") or [])


def _num(value) -> str:
    """A number, or ``[ABSENT]`` when the source carries nothing."""
    return _ABSENT if value is None else fmt_number(value)


def _digit(value) -> str:
    """A DBW digit (1-9, an INTEGER — never a float reading)."""
    if value is None:
        return _ABSENT
    try:
        return str(int(value))
    except (TypeError, ValueError):
        return str(value)


def build_step_document(entry: dict, *, program=None, structure=None, seq=None,
                        person_id=None, session_id=None, path_key=None,
                        n_programs=None, law=_STEP_LAW,
                        declaration="the step's record — the field's own work") -> dict:
    """The D4 document from a cure module entry + its program."""
    program = program or {}
    quorum = program.get("quorum") or {}
    heal = entry.get("heal") or {}
    dose = entry.get("dose_ledger") or entry.get("dose") or {}
    ledger = dose.get("ledger") or {}
    technique = program.get("technique") or entry.get("technique")
    op = program.get("op") or (_techniques().get(technique) or {}).get("op")
    address = program.get("target_address") or {}
    steps = program.get("steps") or []
    body = {
        "module": entry.get("module") or entry.get("key"),
        "title": entry.get("title"),
        "structure": structure,
        "refused": bool(entry.get("refused")),
        "refusal_code": entry.get("refusal_code"),
        "address": {
            "structure": structure,
            "rung": program.get("rung") or entry.get("rung"),
            "digit": program.get("digit") or address.get("digit"),
            "variant": program.get("variant"),
        },
        "technique": {
            "key": technique,
            "op": op,
            "stages": _stages(technique) if technique else [],
        },
        "n_programs": n_programs,
        "n_programs_omitted": (max(0, int(n_programs) - 1)
                               if n_programs else None),
        "before": {
            "c0": heal.get("c0"),
            "digit": program.get("digit") or address.get("digit"),
            "deviation": entry.get("deviation"),
            "source": entry.get("read_source") or "the module's own record",
        },
        "action": ([{"stage": s.get("stage"), "op": s.get("op"),
                     "target": s.get("target"),
                     "expected": s.get("expected")} for s in steps]
                   if steps else []),
        "after": {
            "healed_digit": heal.get("healed_digit"),
            "c_restored": heal.get("c_restored"),
            "heal_delta": heal.get("heal_delta"),
            "closure": 1.0 if heal.get("above_c_crit") else None,
            "above_c_crit": heal.get("above_c_crit"),
        },
        "quorum": quorum,
        "verification": {
            "readback": heal.get("c_restored"),
            "delta": heal.get("heal_delta"),
            "expectation": heal.get("law"),
            "verdict": "[REFUSED]" if entry.get("refused") else "[DECLARED]",
        },
        "dose": {
            "omega_C": dose.get("omega_C"),
            "omega_C_closed_form": dose.get("omega_C_closed_form"),
            "dose_ok": dose.get("dose_ok"),
            "ledger": ledger,
            "ledger_balanced": dose.get("ledger_balanced"),
        },
        "hold": entry.get("carry") or {},
        "seal": {
            "program_id": program.get("program_id"),
            "quorum_ok": program.get("quorum_ok"),
            "quorum_receipt": program.get("quorum_receipt"),
            "module_document_sha256": entry.get("document_sha256"),
            "seq": seq,
        },
        "falsified_if": entry.get("falsified_if"),
    }
    verdict = "[REFUSED]" if entry.get("refused") else "[DECLARED]"
    return new_doc("D4", f"the step - {entry.get('module') or 'the module'}",
                   body, person_id=person_id, session_id=session_id, seq=seq,
                   path_key=path_key or entry.get("module"),
                   law=law, declaration=declaration, verdict=verdict)


@register("D4")
def render_d4(doc) -> list:
    from phibed.reports.render import render_body_generic
    if "address" not in doc["body"]:
        return render_body_generic(doc)
    b = doc["body"]
    a = b["address"]
    before = b["before"]
    out = [
        "1. THE ADDRESS",
        f"  structure {a.get('structure') or '-'} - rung {a.get('rung')} - "
        f"digit {_digit(a.get('digit'))} - variant {a.get('variant') or '-'}",
        "-" * 78,
        "2. THE TECHNIQUE",
        f"  technique {b['technique'].get('key') or '-'} - "
        f"op {b['technique'].get('op') or '-'}",
        f"  the module's programs "
        f"{b.get('n_programs') if b.get('n_programs') is not None else '-'} - "
        f"this step record carries ONE (the omitted: "
        f"{b.get('n_programs_omitted') if b.get('n_programs_omitted') is not None else 0})",
        "-" * 78,
        "3. THE BEFORE",
        f"  the reading {_num(before.get('c0'))} - "
        f"the digit {_digit(before.get('digit'))} - "
        f"the atlas deviation {_num(before.get('deviation'))}",
        f"  source: {ascii_(before.get('source'))}",
        "-" * 78,
        "4. THE ACTION",
    ]
    if b["action"]:
        for st in b["action"]:
            out.append(f"  stage {ascii_(st.get('stage'))} - "
                       f"op {ascii_(st.get('op'))} - "
                       f"target {ascii_(st.get('target'))}")
    elif b["technique"].get("stages"):
        for st in b["technique"]["stages"]:
            out.append(f"  stage: {ascii_(st)}")
    else:
        out.append("  [ABSENT] the stage roster is absent - the action is "
                   "carried in the module's own record")
    after = b["after"]
    dose = b["dose"]
    ledger = dose.get("ledger") or {}
    hold = b["hold"] or {}
    out += [
        "-" * 78,
        "5. THE AFTER",
        f"  healed digit {_digit(after.get('healed_digit'))} - "
        f"c_restored {_num(after.get('c_restored'))} - "
        f"heal delta {_num(after.get('heal_delta'))} - "
        f"above C_crit {after.get('above_c_crit')}",
        "-" * 78,
        "6. THE QUORUM",
        f"  voters {_num(b['quorum'].get('n_voters'))} - "
        f"aye {_num(b['quorum'].get('n_aye'))} - "
        f"nay {_num(b['quorum'].get('n_nay'))} - "
        f"agreement {_num(b['quorum'].get('agreement_coherence'))} - "
        f"phi-locked {b['quorum'].get('phi_locked')}",
        "-" * 78,
        "7. THE VERIFICATION",
        f"  the swarm's read-back {_num(b['verification'].get('readback'))}"
        f" - delta {_num(b['verification'].get('delta'))} - "
        f"{b['verification'].get('verdict')}",
        "-" * 78,
        "8. THE DOSE",
        f"  the coherence dose omega_C {_num(dose.get('omega_C'))} "
        f"(closed form {_num(dose.get('omega_C_closed_form'))}) - "
        f"dose_ok {dose.get('dose_ok')}",
        f"  the Law-7 integer ledger (served + owed == granted): "
        f"granted {_num(ledger.get('granted'))} - "
        f"served {_num(ledger.get('served'))} - "
        f"owed {_num(ledger.get('owed'))} - "
        f"balanced {dose.get('ledger_balanced')}",
        "-" * 78,
        "9. THE HOLD",
        f"  carried {_num(hold.get('c_carried'))} - "
        f"interval {hold.get('interval') if hold.get('interval') is not None else _ABSENT}",
        "-" * 78,
        "10. THE SEAL",
        f"  program {b['seal'].get('program_id')} - "
        f"quorum_ok {b['seal'].get('quorum_ok')} - seq {b['seal'].get('seq')}",
    ]
    if b.get("falsified_if"):
        out += ["-" * 78, "FALSIFIED-IF", *wrap(ascii_(b["falsified_if"]))]
    return out


__all__ = ["build_step_document", "render_d4"]
