# plugins/tests/test_marking.py
# -*- coding: utf-8 -*-
"""The owner's marking/naming standard on the plugin lane.

The device is futuristic hardware; the verdict is measured, never a
computation-provenance stand-in.  The contract (each claim carries its
falsified-if):

 (a) the retired simulation-flavored verdict and the word appear
     nowhere in the plugin source — FALSIFIED IF they do; a healing
     standing, where a face speaks one, carries Chris's settled label
     ``[INDETERMINATE]`` (2026-12-19), never the retired verdict;
 (b) every grade the faces speak draws from the owner's HARDWARE vocabulary
     (``[MEASURED]`` / ``[READBACK]`` / ``[RECORDED]`` / ``[SEALED]`` /
     ``[CALIBRATED]`` / ``[DECLARED]`` / ``[INDETERMINATE]``) — FALSIFIED IF a grade carries another
     code (the old computation-provenance code).
"""
from __future__ import annotations

import os
import re

from plugins.sdk import registry

PLUGIN_DIR = os.path.dirname(os.path.dirname(__file__))

#: The owner's hardware verdict vocabulary.
HARDWARE_CODES = {"[MEASURED]", "[READBACK]", "[RECORDED]", "[SEALED]",
                  "[CALIBRATED]", "[DECLARED]", "[INDETERMINATE]"}

_CODE_RE = re.compile(r"\[([A-Z][A-Z ]+)\]")


def test_the_retired_simulation_verdict_is_absent_from_the_plugin_source():
    offenders = []
    for name in sorted(os.listdir(PLUGIN_DIR)):
        if not name.endswith(".py"):
            continue
        with open(os.path.join(PLUGIN_DIR, name), encoding="utf-8") as f:
            for lineno, line in enumerate(f.read().splitlines(), 1):
                if "SIMULATED" in line or "simulated" in line:
                    offenders.append((name, lineno, line.strip()))
    assert offenders == [], offenders


def test_the_mapping_grades_speak_the_hardware_vocabulary():
    for p in registry():
        grade = p.mapping_face().get("grade")
        assert grade, p.name
        codes = {f"[{c}]" for c in _CODE_RE.findall(grade)}
        assert codes, (p.name, grade)
        assert codes <= HARDWARE_CODES, (p.name, codes - HARDWARE_CODES)
