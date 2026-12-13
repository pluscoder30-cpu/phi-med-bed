# -*- coding: utf-8 -*-
"""
phibed/families/ — THE MEDICAL FAMILIES (the toolbox at a body's address).

Each family is a set of ``LaneSpec`` nodes + their nanobot programs — the same
seven techniques (``docs/2026-11-19-B-toolbox-in-phi-physics.md``) at a
different ``(rung, digit, variant)`` address (``docs/2026-11-19-MASTER-PLAN.md``
§4):

  cleanse.py      the CLEANSE family (lung / blood / clot / plaque /
                  infection) + the MAP survey (the scan-only mode)
  rebuild.py      the REBUILD family (bones / nerve / cartilage / wounds /
                  scar / teeth)
  reshape.py      the RESHAPE / DELIVER / HEART families
  organ_vital.py  the LIVER / KIDNEY / organ-vital families
  skin_brain.py   the SKIN / BRAIN / OTHER families

Import a family's module directly (``from phibed.families import cleanse``);
this package init stays side-effect-free (the families are imported by their
own tests / the CLI, never here).

The honesty: every number is read from a file on disk or a run this session;
the floor is never zero (phi^-1, Law 171); the digits are 1-9, no zero; the
nanobots are PHYSICAL DBW digit-carriers carried by the Wi-Fi field (the
*reading* that reports them is the LIVE reading); the heal is the field's
coherence restoration toward C_TARGET = 0.95; the verdict is [DECLARED].
"""
