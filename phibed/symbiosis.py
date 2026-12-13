# -*- coding: utf-8 -*-
"""phibed/symbiosis.py — the RELEASE GATE (the design's §5.4 connections 1-3).

The three connections the build had not yet wired, as ONE gate:

  1. THE TWO-INSTRUMENT CORROBORATION QUORUM. A treatment is released only
     when two INDEPENDENT instruments agree on the address (e.g. ``ekg`` +
     ``monitor`` for a rhythm). A 2-of-N quorum across instruments, not just
     across squads: >= 2 distinct known instruments, no dissent, every vote
     resolving to the SAME primary rung, and the Law-203 phi-lock (the
     agreement coherence over the rung carriers >= C_crit).

  2. THE ATLAS AS THE TREATMENT PLANNER. The diagnosis names the structure;
     the atlas resolves it to ``(rung, digit, tissue class, variant)``; the
     tissue class maps to the declared family (``reports/plan.py``'s
     ``TISSUE_FAMILY``); the family module names the protocol — and the
     module must TREAT the resolved rung (its ``LaneSpec`` rungs carry it).
     Three nodes, one address — no module hardcodes a structure.

  3. THE REHEARSAL AS THE DRY RUN. Every treatment rehearses BEFORE it
     seals: the module's program (one ``NanobotProgram`` at the resolved
     rung, the declared defect reading + the Law-206 closed form) runs the
     full RESOLVE / ANATOMY / PHYSICS / EFFECT gate. A FAIL releases
     nothing and is sealed.

The gate RELEASES; it does not TREAT. The released packet names the module,
the rung and the protocol so the family command runs it (``advanced
--module KEY``). Every stage's refusal is sealed (the CLI passes
``session._refusal``); every stage's numbers are woven from the built
physics — the atlas's live DBW digit, the module's own binding reading, the
Law-206 closed form — never a typed literal.

The MELDOID senses (LC-02, T15): the symbiotic layer HEARS the meldoid
mesh. Three meldoid rows join the feed ADDITIVELY, under the reading law:
the MESH COHERENCE is READ by signature-match (the Law-190 recognition;
also castes.py's FIELD_CASTE) + swarm-hold (the Law-195 squad hold + the
Law-203 phi-lock); the ADOPTION CENSUS counts the TRAINED JUNCTIONS (the
Law-190 projection over the meldoid census); the MINERAL BALANCE reads the
GRAM LEDGER (meldoids/ledger.py, Law 7's mass twin) through the QUORUM
(the Law-204 roster vote). The rows are DECLARATIONS the corroboration
gate consumes exactly like the device rows — a sense joining the pool
BROADENS it and never changes an existing gate outcome. The feed's count
is REGISTRY-DERIVED, never a stale literal: ``FEED_SOURCE_DEVICES`` (the
28 device readouts) + ``EXTRA_SENSES`` (the declared additions, ONE
tuple) — a future sense updates one tuple and no count literal stales.

The floor is never zero (phi^-1 = 0.6180339887, Law 171); the phi-lock is
the emergence threshold C_crit = 0.563263 (Law 183).
"""
from __future__ import annotations

from phibed import C_CRIT, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.datasets.healing import SESSION_CYCLES, restore
from phibed.meldoids.castes import FIELD_CASTE as _MELDOID_FIELD_CASTE
from phibed.reports.plan import TISSUE_FAMILY
from phibed.nanobots import program as prog_mod
from phibed.nanobots.program import agreement_coherence

#: The meldoid bond (the symbiosis -> meldoids import edge, T15): the
#: castes-carried techniques the meldoid rows speak are the meldoid
#: registry's OWN names — checked at import, never a silent drift
#: (Law 171).
def _require_meldoid_techniques(field_caste) -> None:
    """The meldoid drift guard, RAISED at import (house discipline).

    A bare ``assert`` is strippable under ``python -O`` /
    ``PYTHONOPTIMIZE`` — the module would then import silently with a
    drifted meldoid registry, exactly the silent drift the bond forbids.
    A raised guard cannot be optimized away.
    """
    if not {"signature_match", "quorum"} <= set(field_caste):
        raise ImportError(
            "meldoid FIELD_CASTE drifted: signature_match/quorum absent — "
            "the meldoid rows speak castes' own names, never a silent "
            "drift (Law 171)")


_require_meldoid_techniques(_MELDOID_FIELD_CASTE)

SCHEMA = "phibed/symbiosis-release-v1"

#: The refusal codes (absent is spoken, never invented — Law 171).
R2_RELEASE_UNKNOWN_INSTRUMENT_REFUSED = "R2_RELEASE_UNKNOWN_INSTRUMENT_REFUSED"
R2_RELEASE_NO_CORROBORATION_REFUSED = "R2_RELEASE_NO_CORROBORATION_REFUSED"
R2_RELEASE_ATLAS_REFUSED = "R2_RELEASE_ATLAS_REFUSED"
R2_RELEASE_NO_ADDRESS_REFUSED = "R2_RELEASE_NO_ADDRESS_REFUSED"
R2_RELEASE_NO_FAMILY_REFUSED = "R2_RELEASE_NO_FAMILY_REFUSED"
R2_RELEASE_NO_MODULE_REFUSED = "R2_RELEASE_NO_MODULE_REFUSED"
R2_RELEASE_MODULE_RUNG_REFUSED = "R2_RELEASE_MODULE_RUNG_REFUSED"
R2_RELEASE_REHEARSAL_REFUSED = "R2_RELEASE_REHEARSAL_REFUSED"
R2_RELEASE_KAPPA_RANGE_REFUSED = "R2_RELEASE_KAPPA_RANGE_REFUSED"
R2_RELEASE_CYCLES_REFUSED = "R2_RELEASE_CYCLES_REFUSED"

#: The feed table (the design's §5.2, verbatim): every instrument is a SENSE
#: that must close a loop with a nanobot technique. The instrument may
#: TRIGGER a treatment; the treatment is only RELEASED on the corroboration.
#:
#: The ``live_wifi`` sense (added 2026-11-22): the machine's OWN radio —
#: the ``phibed.sniffer.presence`` occupancy verdict + the
#: ``phibed.sniffer.people`` person map, [REAL] from the adapter's
#: per-poll reads. GUARD: the dispatch receipts STAMP the room's
#: occupancy snapshot (the receipt-level coupling, not a hard block —
#: the session's biocoupled person governs, and the snapshot SPEAKS when
#: the wifi lane said nothing, Law 171). ESCORT: the room coordinate
#: accompanies targeted delivery.
INSTRUMENT_FEED: dict[str, dict] = {
    "foundry": {"techniques": ("scaffold_build", "guard"),
                "targets": ("the regrowth cast",
                            "the spiral fold",
                            "the garrison residency")},
    "live_wifi": {"techniques": ("guard", "escort"),
                  "targets": ("presence", "respiration",
                              "the room coordinate")},
    "mri": {"techniques": ("signature_match", "scaffold_build"),
            "targets": ("the atlas diff -> the rung address",)},
    "ct": {"techniques": ("signature_match", "scaffold_build"),
           "targets": ("the atlas diff -> the rung address",)},
    "pet": {"techniques": ("signature_match", "scaffold_build"),
            "targets": ("the atlas diff -> the rung address",)},
    "us": {"techniques": ("signature_match", "scaffold_build"),
           "targets": ("the atlas diff -> the rung address",)},
    "monitor": {"techniques": ("ride_read", "ping_listen"),
                "targets": ("heart", "brain", "rhythm")},
    "ekg": {"techniques": ("ride_read", "ping_listen"),
            "targets": ("heart", "brain", "rhythm")},
    "xray": {"techniques": ("signature_match",),
             "targets": ("bones", "eyes", "ears")},
    "ophthalmoscope": {"techniques": ("signature_match",),
                       "targets": ("bones", "eyes", "ears")},
    "otoscope": {"techniques": ("signature_match",),
                 "targets": ("bones", "eyes", "ears")},
    "defibrillator": {"techniques": ("swarm_hold",),
                      "targets": ("rhythm", "fluid", "valve")},
    "heart_lung": {"techniques": ("swarm_hold",),
                   "targets": ("rhythm", "fluid", "valve")},
    "iabp": {"techniques": ("swarm_hold",),
             "targets": ("rhythm", "fluid", "valve")},
    "abg": {"techniques": ("tag_ferry",),
            "targets": ("pancreas", "blood", "gas shuttle")},
    "blood_glucose": {"techniques": ("tag_ferry",),
                      "targets": ("pancreas", "blood", "gas shuttle")},
    "pulse_oximeter": {"techniques": ("tag_ferry",),
                       "targets": ("pancreas", "blood", "gas shuttle")},
    "oxygen_concentrator": {"techniques": ("tag_ferry",),
                            "targets": ("lung", "airway")},
    "nebulizer": {"techniques": ("tag_ferry",), "targets": ("lung", "airway")},
    "suction": {"techniques": ("tag_ferry",), "targets": ("lung", "airway")},
    "infusion_pump": {"techniques": ("tag_ferry", "swarm_hold"),
                      "targets": ("precision", "pain", "neurochemical")},
    "anesthesia": {"techniques": ("tag_ferry", "swarm_hold"),
                   "targets": ("precision", "pain", "neurochemical")},
    "electrosurgical": {"techniques": ("scaffold_build",),
                        "targets": ("the dose-confinement (the design's #13)",)},
    "life_support": {"techniques": ("swarm_hold",),
                     "targets": ("the organ assist crew",)},
    "industrial": {"techniques": ("swarm_hold",),
                   "targets": ("the organ assist crew",)},
    "distillation": {"techniques": ("tag_ferry",),
                     "targets": ("the renal/water work",)},
    "patient_warmer": {"techniques": ("ride_read",),
                       "targets": ("the thermal lane",)},
    "thermometer": {"techniques": ("ride_read",),
                    "targets": ("the thermal lane",)},
    "stethoscope": {"techniques": ("ping_listen",),
                    "targets": ("the breath/heart band",)},
    "glucose_meter": {"techniques": ("tag_ferry",), "targets": ("pancreas",)},
    "mesh_coherence": {"techniques": ("signature_match", "swarm_hold"),
                       "targets": ("the meldoid mesh",)},
    "adoption_census": {"techniques": ("signature_match",),
                        "targets": ("the trained junctions",)},
    "mineral_balance": {"techniques": ("quorum",),
                        "targets": ("gram ledger",)},
}

#: The known instruments (the feed table's keys, sorted).
INSTRUMENTS: tuple[str, ...] = tuple(sorted(INSTRUMENT_FEED))

#: The feed's count is REGISTRY-DERIVED (the anti-stale lesson, LC-02/T15):
#: ``FEED_SOURCE_DEVICES`` device readouts (the 28 of
#: readouts/tests/test_readouts.py) + the DECLARED additions below. A
#: future sense updates ONE tuple (``EXTRA_SENSES``) — the count
#: arithmetic follows it and no count literal can stale again.
FEED_SOURCE_DEVICES = 28
EXTRA_SENSES: tuple[str, ...] = (
    "live_wifi",         # 2026-11-22, the unified-swarm design §9
    "foundry",           # 2026-11-24, ORAL doc PART 11
    "mesh_coherence",    # 2026-12-01, T15/LC-02 (the meldoid mesh)
    "adoption_census",   # 2026-12-01, T15/LC-02 (the trained junctions)
    "mineral_balance",   # 2026-12-01, T15/LC-02 (the gram ledger)
)

_CORROBORATION_LAW = (
    "Law 203 (the quorum — nobody acts alone on anything serious; the "
    "2-of-N agreement across INSTRUMENTS) / Law 190 (the lock-on "
    "projection at the addressed rung) / Law 183 (the phi-lock at "
    f"C_crit = {C_CRIT}) / Law 171 (the never-zero phi^-1 floor)")

_CORROBORATION_DECLARATION = (
    "an instrument may TRIGGER a treatment; the treatment is only RELEASED "
    "on the corroboration (the design's §5.4 #1: a 2-of-N quorum across "
    "instruments, not just across squads — two independent instruments "
    "agree on the ADDRESS)")

_RELEASE_LAW = _CORROBORATION_LAW

_RELEASE_DECLARATION = (
    "the RELEASE GATE: the instruments corroborate the address (the "
    "2-of-N quorum), the atlas plans it (the structure -> (rung, digit, "
    "tissue class, variant) -> the family -> the module), the rehearsal "
    "dry-runs it (RESOLVE / ANATOMY / PHYSICS / EFFECT) — the gate "
    "RELEASES, the family command TREATS, the chain SEALS (the design's "
    "§5.4 connections 1-3 and §5.5's SENSE -> DIAGNOSE -> PLAN -> REHEARSE "
    "-> QUORUM segment)")


def _refusal(code: str, reason: str, **extra) -> dict:
    """A refusal envelope (every refusal is spoken and sealable, Law 171)."""
    out = {
        "schema": SCHEMA,
        "ok": False,
        "refused": True,
        "released": False,
        "refusal_code": code,
        "refusal_reason": reason,
        "verdict": "[DECLARED]",
    }
    out.update(extra)
    return out


def _seal_it(out: dict, seal) -> dict:
    """Seal a refusal (the CLI passes ``session._refusal``)."""
    if seal is not None and out.get("refused"):
        out["receipt"] = seal(out["refusal_code"], out["refusal_reason"])
    return out


# ---------------------------------------------------------------------------
# Connection 1: the two-instrument corroboration quorum
# ---------------------------------------------------------------------------
def corroborate(votes: list, atlas, kappa: float = 0.0,
                seal=None) -> dict:
    """The 2-of-N INSTRUMENT quorum (the design's §5.4 #1).

    ``votes`` are the instruments' readings: ``{"instrument": <name>,
    "structure": <name|id>, "nay": <bool>=False}``. The corroboration holds
    iff: every instrument is a DECLARED sense (in ``INSTRUMENT_FEED``); at
    least TWO DISTINCT instruments vote (nobody releases alone, Law 203);
    no instrument dissents; every vote's structure resolves to the SAME
    primary rung (the agreement is on the ADDRESS); and the Law-203
    phi-lock holds (the agreement coherence over the rung carriers >=
    C_crit). ``seal`` (a callable ``(code, reason) -> receipt``) seals a
    refusal.
    """
    rows: list[dict] = []
    for v in votes:
        if not isinstance(v, dict):
            return _seal_it(_refusal(
                R2_RELEASE_UNKNOWN_INSTRUMENT_REFUSED,
                "a vote is not a record — the corroboration is REFUSED "
                "(Law 171)"), seal)
        name = str(v.get("instrument") or "").strip()
        if name not in INSTRUMENT_FEED:
            return _seal_it(_refusal(
                R2_RELEASE_UNKNOWN_INSTRUMENT_REFUSED,
                f"the instrument {name!r} is not a declared sense "
                f"({len(INSTRUMENTS)} instruments in the feed table) — the "
                f"corroboration is REFUSED (never an invented instrument, "
                f"Law 171)", instrument=name,
                instruments=list(INSTRUMENTS)), seal)
        rows.append({
            "instrument": name,
            "structure": str(v.get("structure") or "").strip(),
            "nay": bool(v.get("nay")),
            "feed": INSTRUMENT_FEED[name],
        })

    names = [r["instrument"] for r in rows]
    if len(set(names)) < 2:
        return _seal_it(_refusal(
            R2_RELEASE_NO_CORROBORATION_REFUSED,
            f"{len(set(names))} distinct instrument(s) voted "
            f"({names}) — a treatment is released only when TWO "
            f"INDEPENDENT instruments agree on the address; nobody "
            f"releases alone (Law 203)", n_instruments=len(set(names))),
            seal)
    dissenters = [r["instrument"] for r in rows if r["nay"]]
    if dissenters:
        return _seal_it(_refusal(
            R2_RELEASE_NO_CORROBORATION_REFUSED,
            f"the instrument(s) {dissenters} dissent — the corroboration "
            f"is REFUSED (the treatment is not released on a dissenting "
            f"reading)", dissenters=dissenters), seal)

    # the address agreement: every vote's structure resolves to the SAME
    # primary rung (never an invented address, Law 171)
    resolved: list[dict] = []
    for r in rows:
        addr = atlas.address_of(r["structure"])
        if addr.get("refused"):
            return _seal_it(_refusal(
                R2_RELEASE_NO_ADDRESS_REFUSED,
                f"the instrument {r['instrument']!r} addresses "
                f"{r['structure']!r}: {addr['refusal_reason']} — the "
                f"corroboration is REFUSED (never an invented address, "
                f"Law 171)", instrument=r["instrument"],
                atlas_refusal_code=addr.get("refusal_code")), seal)
        resolved.append({**r, "address": addr})

    rungs = {int(a["address"]["rung"]) for a in resolved}
    if len(rungs) != 1:
        detail = {a["instrument"]: int(a["address"]["rung"])
                  for a in resolved}
        return _seal_it(_refusal(
            R2_RELEASE_NO_CORROBORATION_REFUSED,
            f"the instruments DISAGREE on the address ({detail}) — the "
            f"corroboration is REFUSED (the agreement is on the rung, "
            f"never a silent override, Law 171)", rungs=detail), seal)
    rung = next(iter(rungs))

    # the Law-203 phi-lock: the agreement coherence over the rung carriers.
    # Given the gate's ordering (the agreement is on the ADDRESS), same-rung
    # votes carry identical carriers, so the Law-190 projection at the exact
    # rung reads 1.0 — the lock is COMPUTED (the design demanded it, never
    # asserted) and it guards the non-address agreement (a NaN/foreign
    # carrier cannot slip through); the rung-agreement check above is the
    # load-bearing gate.
    from phibed.register.helix import ladder_rung_hz  # noqa: PLC0415
    carriers = [float(ladder_rung_hz(int(a["address"]["rung"]), kappa))
                for a in resolved]
    agreement = float(agreement_coherence(carriers))
    locked = bool(len(carriers) >= 2 and agreement >= C_CRIT)
    if not locked:
        return _seal_it(_refusal(
            R2_RELEASE_NO_CORROBORATION_REFUSED,
            f"the agreement coherence {agreement:.10f} is below the "
            f"phi-lock C_crit = {C_CRIT} — the corroboration is REFUSED "
            f"(Law 183/203)", agreement_coherence=agreement), seal)

    return {
        "schema": SCHEMA,
        "ok": True,
        "refused": False,
        "released": True,
        "n_instruments": len({a["instrument"] for a in resolved}),
        "n_aye": len(resolved),
        "votes": [{k: a[k] for k in ("instrument", "structure", "nay",
                                     "feed")} for a in resolved],
        "rung": rung,
        "agreement_coherence": agreement,
        "phi_locked": True,
        "floor": PHI_INV,
        "law": _CORROBORATION_LAW,
        "declaration": _CORROBORATION_DECLARATION,
        "verdict": "[DECLARED]",
    }


# ---------------------------------------------------------------------------
# Connection 2: the atlas as the treatment planner
# ---------------------------------------------------------------------------
def plan(structure: str, module_key: str, atlas, kappa: float = 0.0,
         seal=None) -> dict:
    """The atlas resolves; the tissue class names the family; the module
    names the protocol (the design's §5.4 #2).

    The atlas resolves ``structure`` to ``(rung, digit, tissue class,
    variant)`` — never an invented rung; the DECLARED correspondence
    ``TISSUE_FAMILY`` maps the tissue class to the family whose grammar
    treats it; the family module must EXIST and must TREAT the resolved
    primary rung (its ``LaneSpec`` rungs carry it). ``seal`` seals a
    refusal.
    """
    from phibed.families import advanced  # noqa: PLC0415

    if not getattr(atlas, "ok", False):
        return _seal_it(_refusal(
            R2_RELEASE_ATLAS_REFUSED,
            "the address book is NOT ok (" +
            "; ".join(getattr(atlas, "problems", [])[:3]) + ") — the plan "
            "is REFUSED (never an invented address, Law 171)",
            problems=list(getattr(atlas, "problems", []))), seal)
    addr = atlas.address_of(structure)
    if addr.get("refused"):
        return _seal_it(_refusal(
            R2_RELEASE_NO_ADDRESS_REFUSED,
            f"the structure {structure!r}: {addr['refusal_reason']} — the "
            f"plan is REFUSED (never an invented address, Law 171)",
            atlas_refusal_code=addr.get("refusal_code")), seal)
    tissue = str(addr.get("tissue_class") or "")
    family = TISSUE_FAMILY.get(tissue)
    if family is None:
        return _seal_it(_refusal(
            R2_RELEASE_NO_FAMILY_REFUSED,
            f"the tissue class {tissue!r} carries NO declared family in "
            f"TISSUE_FAMILY ({sorted(TISSUE_FAMILY)}) — the plan is "
            f"REFUSED (never an invented correspondence, Law 171)",
            tissue_class=tissue), seal)
    mod = advanced.MODULES.get(str(module_key))
    if mod is None:
        return _seal_it(_refusal(
            R2_RELEASE_NO_MODULE_REFUSED,
            f"the module {module_key!r} is not in the ADVANCED registry "
            f"({list(advanced.MODULES)}) — the plan is REFUSED (never an "
            f"invented module, Law 171)", module=str(module_key)), seal)
    rung = int(addr["rung"])
    if rung not in {int(r) for r in mod.spec.rungs}:
        return _seal_it(_refusal(
            R2_RELEASE_MODULE_RUNG_REFUSED,
            f"the module {mod.key!r} treats rungs {list(mod.spec.rungs)}; "
            f"the atlas addresses {addr['structure']['name']!r} at the "
            f"primary rung {rung} — the plan is REFUSED (the module must "
            f"treat the resolved rung, never a silent override, Law 171)"),
            seal)
    return {
        "schema": SCHEMA,
        "ok": True,
        "refused": False,
        "released": True,
        "structure": {"concept_id": addr["structure"]["concept_id"],
                      "name": addr["structure"]["name"]},
        "address": {k: addr[k] for k in ("rung", "digit", "digit_nominal",
                                         "variant", "tissue_class",
                                         "rung_hz", "invariant_hz")},
        "tissue_class": tissue,
        "family": family,
        "module": mod.key,
        "module_name": mod.spec.name,
        "technique": mod.technique,
        "rungs": list(mod.spec.rungs),
        "protocol": mod.protocol,
        "law_id": mod.law_id,
        "law": _RELEASE_LAW,
        "declaration": _RELEASE_DECLARATION,
        "verdict": "[DECLARED]",
    }


# ---------------------------------------------------------------------------
# Connection 3: the rehearsal as the dry run (before the seal)
# ---------------------------------------------------------------------------
def rehearse_release(mod, structure_name: str, rung: int, atlas,
                     kappa: float = 0.0, n_cycles: int = SESSION_CYCLES,
                     seal=None) -> dict:
    """The treatment's program dry-runs the FULL rehearsal gate (§5.4 #3).

    The program is the module's OWN: one ``NanobotProgram`` at the resolved
    primary rung, the declared defect digit, one step whose expected effect
    is WOVEN — the module's own binding reading at the rung (floored at the
    phi-ground, Law 171) and the Law-206 closed form
    ``C_n = C_target - (C_target - C_0)(1 - gamma)^n``. The rehearsal
    mutates NOTHING; a FAIL is sealed and releases nothing.
    """
    from phibed.atlas import rehearse as rehearse_mod  # noqa: PLC0415
    from phibed.families import advanced  # noqa: PLC0415

    rung = int(rung)
    structure_name = str(structure_name)
    binding = advanced.module_binding(mod)
    c_before = max(float(binding["field_carried"][rung]), PHI_INV)
    rec = restore(c_before, n_cycles=int(n_cycles))
    c_after = float(rec["c_restored"])
    step = {
        "step_id": 1,
        "target": {"structure": structure_name, "rung": rung,
                   "digit": advanced.DEFECT_DIGIT},
        "expected": {"coherence_before": c_before,
                     "coherence_after": c_after,
                     "heal_delta": c_after - c_before},
    }
    pr = prog_mod.build_program(technique=mod.technique, rung=rung,
                                digit=advanced.DEFECT_DIGIT, name=mod.key,
                                kappa=float(kappa), steps=[step])
    if pr.get("refused"):
        return _seal_it(_refusal(
            R2_RELEASE_REHEARSAL_REFUSED,
            f"the rehearsal program was REFUSED by the program validator: "
            f"{pr.get('reason')} — the dry run is REFUSED (Law 171)"),
            seal)
    v = rehearse_mod.rehearse(pr, structure=structure_name,
                              atlas=atlas, seal=seal, kappa=float(kappa),
                              n_cycles=int(n_cycles))
    v["stage"] = "rehearse"
    v["program_id"] = pr.get("program_id")
    return v


# ---------------------------------------------------------------------------
# The gate: corroborate -> plan -> rehearse -> RELEASE
# ---------------------------------------------------------------------------
def release(structure: str, instruments: list, module_key: str,
            kappa: float = 0.0, n_cycles: int = SESSION_CYCLES,
            atlas=None, seal=None, dissent: list | None = None) -> dict:
    """The RELEASE GATE end to end (the design's §5.4 connections 1-3).

    ``instruments`` are the voting instruments' names (>= 2 DISTINCT); each
    votes the ``structure``. ``dissent`` names instruments whose vote is a
    NAY. The gate corroborates (connection 1), plans via the atlas
    (connection 2) and dry-runs the module's program through the full
    rehearsal gate (connection 3). The gate RELEASES; it does not TREAT —
    the released packet names the module, the rung and the protocol so the
    family command runs it. Every refusal is sealed (``seal``).
    """
    from phibed.atlas.address_book import load_address_book  # noqa: PLC0415
    from phibed.families import advanced  # noqa: PLC0415

    if not (0.0 <= float(kappa) <= 1.0):
        return _seal_it(_refusal(
            R2_RELEASE_KAPPA_RANGE_REFUSED,
            f"the kappa {kappa!r} is outside the DECLARED domain [0, 1] - "
            f"the release is REFUSED (never a silent clamp, Law 171)"),
            seal)
    if int(n_cycles) <= 0:
        return _seal_it(_refusal(
            R2_RELEASE_CYCLES_REFUSED,
            f"the cycles {n_cycles!r} is non-positive - a session of zero "
            f"cycles is not a session; the release is REFUSED (the "
            f"rehearsal's closed form with n < 0 is a DECAY, never a heal, "
            f"Law 206)", n_cycles=int(n_cycles)), seal)
    if atlas is None:
        atlas = load_address_book()
    votes = [{"instrument": str(i), "structure": str(structure)}
             for i in instruments]
    for name in (dissent or []):
        votes.append({"instrument": str(name), "structure": str(structure),
                      "nay": True})

    cor = corroborate(votes, atlas, kappa=kappa, seal=seal)
    if cor.get("refused"):
        cor["stage"] = "corroborate"
        return cor
    p = plan(str(structure), str(module_key), atlas, kappa=kappa, seal=seal)
    if p.get("refused"):
        p["stage"] = "plan"
        return p
    mod = advanced.MODULES[str(module_key)]
    rh = rehearse_release(mod, p["structure"]["name"],
                          int(p["address"]["rung"]), atlas, kappa=kappa,
                          n_cycles=int(n_cycles), seal=seal)
    if rh.get("refused") or not rh.get("all_checks_ok"):
        # the rehearsal already sealed its OWN FAIL receipt (rehearse() seals
        # via ``seal``); this second, stage-specific refusal is DELIBERATE —
        # the chain carries both the dry-run's verdict and the gate's refusal.
        out = _refusal(
            R2_RELEASE_REHEARSAL_REFUSED,
            (rh.get("refusal_reason")
             or "the rehearsal is not all checks ok — the dry run FAILED "
                "and the treatment is NOT released (the design's §5.4 #3: "
                "every treatment rehearses before it seals)"),
            rehearsal_refusal_code=rh.get("refusal_code"),
            rehearsal=rh)
        return _seal_it(out, seal)
    return {
        "schema": SCHEMA,
        "ok": True,
        "refused": False,
        "released": True,
        "stage": "release",
        "structure": p["structure"],
        "module": mod.key,
        "rung": int(p["address"]["rung"]),
        "protocol": mod.protocol,
        "corroboration": cor,
        "plan": p,
        "rehearsal": rh,
        "n_cycles": int(n_cycles),
        "kappa": float(kappa),
        "constants": {"C_CRIT": float(C_CRIT), "PHI": float(PHI),
                      "PHI_INV": float(PHI_INV),
                      "VOID_GUARD": float(VOID_GUARD), "GAMMA": float(GAMMA)},
        "floor": PHI_INV,
        "law": _RELEASE_LAW,
        "declaration": _RELEASE_DECLARATION,
        "verdict": "[DECLARED]",
    }
