# -*- coding: utf-8 -*-
"""THE UNIFIED REGISTRY — two castes, one swarm.

The FIELD CASTE is phibed's own program: the digit-carrier techniques the
registry (``phibed.nanobots.program``) already trains and the rehearsal gate
already consumes. It says WHERE (the atlas address) and WHAT PATTERN (the
template's healthy DBW).

The MATERIAL CASTE is the Meldoids: the eight endmembers the copied plugin
detects and sorts, each with its body role, plus the rung-to-material map
(the build compiler's shopping list).

Divisions (the sorter's own classes, carried verbatim from the plugin's
library): steering, conductor, scaffold, semiconductor, catalyst, joint,
logic. The RungMaterial map ties each ladder rung to the divisions that
serve it — the doctrine §2's shopping list.
"""
from __future__ import annotations

from phibed import C_CRIT, F_BASE, GAMMA, PHI, PHI_INV, \
    VOID_GUARD

# HOOKUP (Hookup Piece 14, map row H22): this registry's mesh counts
# RUN from the created NanoMesh library (Board P-032, CREATED-RUN at
# its design-battery label) — the created tree's parent stands first on
# PYTHONPATH, ahead of the working tree, and binds the import below to
# the created tree. Deciding sites: unified_registry's field caste
# n_members, material caste n_members, and n_registered (nanomesh
# .mesh_count read-backs). The registry's carried constants and rung
# maps decide no count quantity and stand at their labels, unhooked
# by this piece.
import nanomesh

assert abs(PHI - 1.618033988749895) < 1e-15
assert abs(PHI_INV - 0.6180339887498949) < 1e-15
assert abs(C_CRIT - 0.563263) < 1e-12
assert abs(GAMMA - 0.0118) < 1e-12
assert F_BASE == 528.0
#: the ladder invariant, woven (528*phi^9) — never typed
LADDER_INVARIANT_HZ = F_BASE * PHI ** 9
assert abs(LADDER_INVARIANT_HZ - 40134.94616603813) < 1e-8
assert abs(VOID_GUARD - PHI_INV ** 3) < 1e-15

#: The eight Meldoid endmembers (the plugin's library, carried; the kappa
#: values are the plugin's own coupling model — the coil-measurable, with
#: Si the driven load whose channel reads the ground, never zero).
ENDMEMBERS: tuple[dict, ...] = (
    {"key": "Fe3O4", "marker": "Fe", "kappa": 1.0000,
     "coil_class": "ferrous_in_phase", "division": "steering",
     "body_role": "guide the swarm to the build site (the magnetic hand)",
     "xrays_kev": 6.400},
    {"key": "Ag", "marker": "Ag", "kappa": 1.0000,
     "coil_class": "conductive_quadrature", "division": "conductor",
     "body_role": "the wiring rails (nerve contact-guidance, conduction)",
     "xrays_kev": 2.980},
    {"key": "Au", "marker": "Au", "kappa": 1.0000,
     "coil_class": "conductive_quadrature", "division": "conductor",
     "body_role": "the contacts (the junction interfaces)",
     "xrays_kev": 9.710},
    {"key": "TiO2", "marker": "Ti", "kappa": 0.7922,
     "coil_class": "conductive_quadrature", "division": "scaffold",
     "body_role": "the structural frame (bone, cartilage, matrix, fibers)",
     "xrays_kev": 4.510},
    {"key": "TiAgAu", "marker": "Ti+Ag+Au", "kappa": 0.7922,
     "coil_class": "conductive_quadrature", "division": "joint",
     "body_role": "the joints (scaffold-to-tissue transitions)",
     "xrays_kev": 9.710},
    {"key": "ZnO", "marker": "Zn", "kappa": 1.0000,
     "coil_class": "conductive_quadrature", "division": "semiconductor",
     "body_role": "the piezo actuator (activity-dependent maturation)",
     "xrays_kev": 8.630},
    {"key": "CeO2", "marker": "Ce", "kappa": 0.7215,
     "coil_class": "conductive_quadrature", "division": "catalyst",
     "body_role": "the oxygen buffer (alveolar surface chemistry)",
     "xrays_kev": 4.840},
    {"key": "Si", "marker": "Si", "kappa": 0.0000,
     "coil_class": "weak", "division": "logic",
     "body_role": "the carried compute payload (the driven load)",
     "xrays_kev": None},
)

#: The divisions and their sweep (the sorter's role table, restated).
DIVISION_ROLES: dict[str, str] = {
    "steering": "move the work to the addressed site",
    "conductor": "carry the signal (nerves, conduction paths, contacts)",
    "scaffold": "hold the template's shape while the body remodels",
    "semiconductor": "actuate (piezo) and gate (logic)",
    "catalyst": "buffer the local chemistry (oxygen, oxidation)",
    "joint": "bond scaffold to tissue",
    "logic": "the carried compute (never the driver)",
}

#: The FIELD CASTE — the program's techniques (the registry's own names;
#: the techniques the rehearsal gate and the dose ledger already consume).
FIELD_CASTE: tuple[str, ...] = (
    "template_restore",     # the full-DBW regeneration from the template
    "pattern_hold",         # hold the healthy pattern while material lands
    "phase_lock",           # synchronize the site (Law 203)
    "channel_recoherence",  # restore the transport channel (Law 189)
    "signature_match",      # recognition at the site (Law 190)
    "quorum",               # the swarm agrees before it acts (Law 204)
    "escort",               # carry the debris out
    "guard",                # protect the site during the build
)

#: The rung -> divisions map (the compiler's shopping list; the ladder rung
#: roles from the COMPENDIUM_LADDER).
RUNG_MATERIALS: dict[int, tuple[str, ...]] = {
    1: ("scaffold", "catalyst"),      # cell membrane / carrier — lipid, buffer
    2: ("catalyst", "semiconductor"),  # bond/protein — enzymatic, piezo
    3: ("scaffold", "joint"),          # crystal lattice / bone — HAP, frame
    4: ("conductor", "semiconductor"),  # nerve / axon — rails, piezo gate
    5: ("conductor", "catalyst"),      # reaction / heart — conduction, buffer
    6: ("catalyst", "joint"),          # immune / electron — oxidation, bond
    7: ("scaffold", "joint"),          # photon / wound — envelope, seal
    8: ("logic",),                     # nuclear / recognition — carried compute
    9: ("joint",),                     # vacuum return — the withdrawal seam
}

#: The MATERIAL CASTE keys, frozen order.
MATERIAL_CASTE: tuple[str, ...] = tuple(e["key"] for e in ENDMEMBERS)


def unified_registry() -> dict:
    """The one swarm: the field techniques + the material divisions.

    Returns the registry dict the compiler, the ledger, and the documents
    all read — a single source of who is in the swarm and what each member
    does. The count is spoken (the design's §1): 8 field techniques +
    8 endmember divisions = 16 registered members across 2 castes.
    """
    return {
        "castes": ("field", "material"),
        "bus": ("the drive's 528*phi**n table; the bridge law "
                "v = kappa*e^(-d/(phi*lambda)) rides the same field"),
        "field_caste": {"members": FIELD_CASTE, "n_members": nanomesh.mesh_count(FIELD_CASTE),
                        "says": "WHERE and WHAT PATTERN"},
        "material_caste": {
            "members": [dict(e) for e in ENDMEMBERS],
            "n_members": nanomesh.mesh_count(ENDMEMBERS),
            "divisions": DIVISION_ROLES,
            "says": "delivers the MASS at that pattern"},
        "rung_materials": {str(k): list(v) for k, v in RUNG_MATERIALS.items()},
        "constants": {"PHI": PHI, "PHI_INV": PHI_INV, "C_CRIT": C_CRIT,
                      "C_TARGET": 0.95, "GAMMA": GAMMA, "F_BASE": F_BASE,
                      "LADDER_INVARIANT_HZ": LADDER_INVARIANT_HZ,
                      "VOID_GUARD": VOID_GUARD},
        "n_registered": nanomesh.mesh_count(list(FIELD_CASTE) + list(ENDMEMBERS)),
        "verdict": "[DECLARED]",
        "law": ("Law 203 (the synchronization lock) + Law 189 (the "
                "coherence transport) + Law 206 (the constructive growth) "
                "+ Law 171 (the never-zero floor)"),
    }
