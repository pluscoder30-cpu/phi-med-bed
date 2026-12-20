# -*- coding: utf-8 -*-
"""THE BUILD COMPILER — template → staged recipe (the blueprint → the hands).

The doctrine (§2 of the design): the healthy structure ALREADY exists as an
addressed pattern — the atlas resolves it, ``build_template`` produces the
healthy self-similar DBW, and the template_restore engine regenerates from
it. The compiler turns that template into STAGES:

  * the node lattice doubles per stage (6 → 12 → 24 → 48 → …), the proven
    3d-001 recipe grammar transplanted from room coordinates to the
    structure's anatomical extent;
  * each stage carries its element REGISTER (the divisions the rungs call
    for: rung 3 → scaffold/joint = Ti; rung 4 → conductor = Ag/Au; …) and
    its grams (the conservative need, grown by the node count);
  * each stage carries its required coherence (Law 206: the cycles the
    stage needs to grow from its entry coherence to C_crit under γ);

PRE-FLIGHT VIABILITY (the MAGNET_CHAIN_v0 refusal discipline, in vivo): a
stage is AIR/BODY-EXECUTABLE only if its required concentration is reachable
by the Law-206 growth within the stage's declared cycles — a run short by
even one cycle is REFUSED with the shortfall spoken (the corpus refused a
build short by 8.5 cycles; the same gate refuses in vivo). The stage count
follows the node-doubling exactly (P-ORG-1): no off-lattice builds.
"""
from __future__ import annotations

import math

# HOOKUP (Med Bed Work-Up, Nanobot Hookup Stage, Piece 8 — map row H11):
# this module's staged-recipe graph quantities run from the finished
# NetworkX library in its field form — NetworkX (F4), LANDED, RUN, at its
# label (Dec-14 board; ~/workspace/opencode-field/field-stack-libraries-
# 2026-12-14/networkx/converted/). The binding road is the map's stated
# road: the converted tree's parent stands first on the run wiring's
# PYTHONPATH, so the import below binds the converted library (pure
# Python layer; its _field.py carries the field form — ResidentMapping
# caches, the FieldClock stepped on graph mutation). Deciding sites:
# compile() builds the staged-recipe graph in the bound library (stage
# nodes in doubling order, stage->stage edges carrying the node ratio,
# stage->element edges carrying the register grams) and the plan's
# lattice quantities — stage_nodes, n_stages, node_doubling_exact — are
# READ BACK from that graph at the plan's site. The per-stage grams and
# Law-206 cycle quantities are this file's own law-forms, standing at
# their labels; they are not graph quantities and are not carried as
# hooked. No plain-value shadow of the lattice quantities decides beside
# the graph: the plan reads them from the graph alone.
import networkx as nx

from phibed import C_CRIT, C_TARGET, GAMMA, VOID_GUARD
from phibed.gateway.eigenstate_client import profile_transport
from phibed.meldoids.castes import RUNG_MATERIALS, unified_registry
from phibed.meldoids.ledger import MineralLedger

assert abs(C_CRIT - 0.563263) < 1e-12
assert abs(GAMMA - 0.0118) < 1e-12

R2_BUILD_CYCLE_SHORTFALL = "R2_BUILD_CYCLE_SHORTFALL_REFUSED"
R2_BUILD_NODES_OFF_LATTICE = "R2_BUILD_NODES_OFF_LATTICE_REFUSED"

#: the stage lattice's seeding count (the recipe grammar's first stage).
FIRST_NODES = 6


def cycles_to_reach(c_from: float, c_to: float, gamma: float = GAMMA) -> float:
    """The Law-206 cycle count to grow c_from -> c_to (inverse of the
    saturating recursion C_{n+1} = C_n + gamma*(C_target - C_n))."""
    if c_to <= c_from:
        return 0.0
    if c_to >= C_TARGET:
        # the recursion asymptotes at C_target; ask to C_TARGET exactly
        c_to = C_TARGET
    denom = math.log(1.0 - gamma)
    return math.log((C_TARGET - c_to) / (C_TARGET - c_from)) / denom


class BuildCompiler:
    """Compiles an addressed structure's healthy template into a staged,
    mineral-metered, coherence-gated build plan."""

    def __init__(self, structure: str, rungs: tuple[int, ...],
                 extent_mm: float, target_nodes: int):
        self.structure = str(structure)
        self.rungs = tuple(int(r) for r in rungs)
        self.extent_mm = float(extent_mm)
        self.target_nodes = int(target_nodes)
        self.registry = unified_registry()

    # -- the stage lattice (node-doubling; P-ORG-1's law) --------------------
    def _stage_nodes(self) -> list[int]:
        n = FIRST_NODES
        nodes = []
        while n <= self.target_nodes:
            nodes.append(n)
            n *= 2
        # the remainder stage: the last doubling's tail (off-lattice counts
        # are SNAPPED UP to the next lattice node — a build never ends
        # mid-lattice; the surplus serves the margin)
        if not nodes or nodes[-1] < self.target_nodes:
            nodes.append(nodes[-1] * 2 if nodes else FIRST_NODES * 2)
        return nodes

    # -- the registers per stage (the shopping list) --------------------------
    def _stage_register(self, stage_idx: int, nodes: int) -> dict[str, float]:
        # the rungs this stage's depth serves (deeper stages reach the
        # finer rungs); the conservative per-node need grows sqrt(n)
        depth_rungs = self.rungs[:min(len(self.rungs), stage_idx + 1)]
        per_node = VOID_GUARD * math.sqrt(nodes)  # grams, never zero
        regs: dict[str, float] = {}
        for rung in depth_rungs:
            for div in RUNG_MATERIALS.get(int(rung), ()):
                # the division's marker element need (the conservative
                # declared need: the division's share of the stage mass)
                share = {"steering": 0.10, "conductor": 0.25, "scaffold": 0.30,
                         "semiconductor": 0.10, "catalyst": 0.15,
                         "joint": 0.05, "logic": 0.05}[div]
                grams = per_node * share * len(depth_rungs)
                element = {"steering": "Fe", "conductor": "Ag",
                           "scaffold": "Ti", "semiconductor": "Zn",
                           "catalyst": "Ce", "joint": "Ti",
                           "logic": "Si"}[div]
                regs[element] = regs.get(element, 0.0) + max(grams, 0.0)
        return regs

    # -- the compile -----------------------------------------------------------
    def compile(self, c_entry: float, cycles_per_stage: float,
                stock: dict[str, float],
                gateway_profile: str | None = None,
                transport=None) -> dict:
        """The BuildPlan: stages, registers, viability, the mineral ledger
        charged; refusals sealed-in (spoken, never clamped).

        THE LC-03 OPT-IN (T16, additive): ``gateway_profile`` names the
        packet profile the compiled plan publishes over (BUILD is this
        lane's declared route). ``None`` (the default) preserves the
        legacy behavior BYTE-FOR-BYTE — no send, no extra keys; a plan
        compiled without the opt-in is indistinguishable from the
        pre-T16 plan. With the opt-in, the plan AS COMPILED crosses the
        profile's transport (witnessed by the sha256 of the actual wire
        bytes, no moment fields added — replay-safe) and the ack
        envelope rides the RETURNED dict under ``gateway_publish`` (the
        envelope decorates the return, never the sent bytes). An unknown
        profile name refuses, sealed ``R2_GATEWAY_PROFILE_UNKNOWN_
        REFUSED``; a dropped vehicle on an ack-required profile dies
        LOUD (never a silent unpublish).
        """
        c_entry = float(c_entry)
        cycles_per_stage = float(cycles_per_stage)
        nodes = self._stage_nodes()
        ledger = MineralLedger(stock)
        stages = []
        c = c_entry
        for i, n in enumerate(nodes):
            regs = self._stage_register(i, n)
            need_cycles = cycles_to_reach(c, C_CRIT)
            viable = need_cycles <= cycles_per_stage
            granted: dict[str, float] = {}
            refusals = []
            if viable:
                for el, grams in regs.items():
                    g = ledger.grant(el, grams)
                    if g["ok"]:
                        granted[el] = grams
                        ledger.owe(el, grams)
                    else:
                        refusals.append({"element": el, **{k: g[k]
                            for k in ("refusal_code", "reason")}})
            # the refusal gates the coherence: a stage that could not
            # grant its register NEVER claims an exit coherence
            stage_viable = bool(viable) and not refusals
            exit_c = round(min(C_TARGET,
                               c + (C_TARGET - c) *
                               (1.0 - (1.0 - GAMMA) **
                                cycles_per_stage)), 12) \
                if stage_viable else None
            stages.append({
                "stage": i + 1, "nodes": n,
                "register_need_g": {k: round(v, 12)
                                    for k, v in regs.items()},
                "granted_g": {k: round(v, 12) for k, v in granted.items()},
                "entry_C": round(c, 12),
                "cycles_needed_to_CCrit": round(need_cycles, 4),
                "cycles_declared": cycles_per_stage,
                "viable": stage_viable,
                "refusals": refusals,
                "exit_C": exit_c,
            })
            if stage_viable:
                c = stages[-1]["exit_C"]
        # the staged-recipe graph, in the bound library's field form
        # (HOOKUP, Piece 8 — see the binding block at the head): stage
        # nodes in doubling order, a stage->stage edge per lattice step
        # carrying the node ratio, and a stage->element edge per register
        # entry carrying the stage's register grams as staged. The
        # plan's lattice quantities are read back from this graph.
        graph = nx.DiGraph()
        for s in stages:
            graph.add_node(f"stage:{s['stage']}", kind="stage",
                           nodes=s["nodes"])
            for el, grams in s["register_need_g"].items():
                graph.add_node(f"element:{el}", kind="element")
                graph.add_edge(f"stage:{s['stage']}", f"element:{el}",
                               grams=grams)
        for k in range(len(stages) - 1):
            graph.add_edge(f"stage:{stages[k]['stage']}",
                           f"stage:{stages[k + 1]['stage']}",
                           ratio=stages[k + 1]["nodes"] / stages[k]["nodes"])
        stage_nodes = [graph.nodes[f"stage:{s['stage']}"]["nodes"]
                       for s in stages]
        node_doubling_exact = all(
            graph[f"stage:{stages[k]['stage']}"]
                 [f"stage:{stages[k + 1]['stage']}"]["ratio"] == 2.0
            for k in range(len(stages) - 1))
        plan = {
            "structure": self.structure,
            "rungs": list(self.rungs),
            "extent_mm": self.extent_mm,
            "target_nodes": self.target_nodes,
            "n_stages": len(stage_nodes),
            "stage_nodes": stage_nodes,
            "stages": stages,
            "ledger": ledger.snapshot(),
            "registry_members": self.registry["n_registered"],
            "node_doubling_exact": node_doubling_exact,
            "verdict": "[DECLARED]",
            "law": ("Law 206 (the constructive growth; the viability gate) "
                    "+ Law 7 (the mineral ledger, grams) + the 3d-001 node "
                    "doubling (the stage lattice) + Law 171 (the never-zero "
                    "per-node floor)"),
        }
        if gateway_profile is not None:
            # the LC-03 opt-in: the plan AS COMPILED (above, sans this
            # envelope) crosses its named route; the ack envelope then
            # decorates the RETURNED dict under ``gateway_publish``.
            publisher = profile_transport(gateway_profile, vehicle=transport)
            envelope = publisher.send(plan)
            envelope["published_shape"] = (
                "the published bytes were this plan AS COMPILED — this "
                "envelope decorates the returned dict, it never rode the "
                "wire (replay-safe: the packet bytes gained nothing)")
            plan["gateway_publish"] = envelope
        return plan
