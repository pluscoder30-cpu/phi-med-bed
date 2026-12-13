#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE NANOBOT PATHS — the one shared resolver for the plugin at its campaign home.

The plugin is a COPY. It used to resolve its siblings RELATIVELY from
``assembler/nanobot`` (``../../XRF``, ``../phyllo/...``); from the campaign home
those guesses are wrong. This module walks UP from the plugin's own root until
it finds each sibling, so the same code runs from any home in the estate:

  NB_ROOT        this plugin's root (the folder holding core/ batteries/ ...).
  XRF_DIR        the estate's XRF instrument root — the dir that holds
                 ``XRF/engine`` (the frozen engine/ + sniffer/).
  PHYLLO_DIR     the assembler's phyllo grow-sim root — the dir that holds
                 ``assembler/phyllo/phyllo_portable/sim`` (recipe_book,
                 corpus_transport, ship_growth_sim, phyllo_lsystem).
  CAMPAIGN_ROOT  the campaign root (this plugin's parent).

ENV OVERRIDES (each wins over the walk-up):
  XRF_DIR        the XRF instrument root.
  PHYLLO_DIR     the phyllo grow-sim root (the legacy PHYLLO_SIM is honoured).
  NANOBOT_ROOT   this plugin's root (rarely needed).

``register_paths()`` puts NB_ROOT + its subdirs + XRF_DIR + PHYLLO_DIR + the
campaign root on ``sys.path`` so ``engine``, ``sniffer``, ``recipe_book``,
``corpus_transport``, ``ship_growth_sim``, ``phyllo_lsystem`` and the plugin's
own modules import from any cwd. Every module calls it once at import.
"""
from __future__ import annotations

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))            # .../nanobot/core
NB_ROOT = os.path.dirname(_HERE)                               # .../nanobot
_root_override = os.environ.get("NANOBOT_ROOT")
if _root_override:
    NB_ROOT = os.path.normpath(_root_override)

CAMPAIGN_ROOT = os.path.dirname(NB_ROOT)

#: the plugin's own import roots (its modules are imported by bare name)
PLUGIN_DIRS = tuple(
    os.path.join(NB_ROOT, d)
    for d in ("core", "programs", "simulations", "batteries", "tools")
)


def _env(*names: str) -> str | None:
    """The first non-empty env override among ``names``."""
    for name in names:
        value = os.environ.get(name)
        if value:
            return value
    return None


def _walk_up(start: str, rel: str, verify: str | None) -> str | None:
    """Walk up from ``start`` until ``start/rel`` exists (and holds ``verify``).

    Returns the resolved path, or None when the walk reaches the filesystem
    root without a match (the caller then falls back to the legacy guess).
    """
    rel_parts = rel.split("/")
    d = os.path.abspath(start)
    while True:
        candidate = os.path.join(d, *rel_parts)
        if os.path.isdir(candidate):
            if verify is None or os.path.exists(os.path.join(candidate, verify)):
                return os.path.normpath(candidate)
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def _resolve(env_names, start, rel, verify, legacy) -> str:
    """The env override wins; else the walk-up; else the legacy relative guess."""
    override = _env(*env_names)
    if override:
        return os.path.normpath(override)
    found = _walk_up(start, rel, verify)
    if found:
        return found
    return os.path.normpath(legacy)


#: The XRF instrument root (the frozen engine/ + sniffer/). Env override XRF_DIR.
XRF_DIR = _resolve(("XRF_DIR",), NB_ROOT, "XRF", os.path.join("engine"),
                   os.path.join(NB_ROOT, "..", "..", "XRF"))

#: The phyllo grow-sim root (recipe_book / corpus_transport / ship_growth_sim /
#: phyllo_lsystem). Env override PHYLLO_DIR (legacy PHYLLO_SIM).
PHYLLO_DIR = _resolve(
    ("PHYLLO_DIR", "PHYLLO_SIM"), NB_ROOT,
    os.path.join("assembler", "phyllo", "phyllo_portable", "sim"),
    "recipe_book.py",
    os.path.join(NB_ROOT, "..", "phyllo", "phyllo_portable", "sim"))


def register_paths() -> None:
    """Put every import root on ``sys.path`` (idempotent)."""
    for path in (XRF_DIR, PHYLLO_DIR, CAMPAIGN_ROOT) + PLUGIN_DIRS + (NB_ROOT, _HERE):
        if path and path not in sys.path:
            sys.path.insert(0, path)


register_paths()
