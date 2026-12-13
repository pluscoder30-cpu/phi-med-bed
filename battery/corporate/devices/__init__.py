# -*- coding: utf-8 -*-
"""corporate/devices/ — the PER-DEVICE corporate batteries (Phase 6).

Every one of the 21 NEW device readouts gets its own corporate battery at the
end of the build (PERSON_FIELD_PLAN.md Phase 6; PERSON_FIELD_SPEC.md §5).  The
battery is the device's IEC/ISO standards converted to the φ-physics
equivalents (the field's coherence at the rung), run as assertions against the
build's OWN artifacts — the readouts' metrics, the field view, the comb, the
register, the D-cap, the ears:

    the device's standard (IEC/ISO)  ->  the φ-physics equivalent (the rung's
        coherence)  ->  the assertion (the proving test)  ->  the verdict

The pattern is inherited from the 76-item catalog + the 11 parity modules: the
standard's test measures a physical quantity; in the φ physics that quantity is
the κ→0 reading of a field quantity; the build's assertion checks the equivalent
ceiling.  The apparatus rows go QUIET in wave mode (each device's battery
carries its spoken drop + its wave-mode substitute); a row is never a silent
pass.

This package is the registry + the engine.  Each per-device module is a thin
declarative spec (``KEY`` + ``SPEC`` + ``run()``); ``_device_battery`` runs the
checks against ``phibed.readouts.READOUTS``.  No second source of truth: the
constants come from ``phibed``, the ladder from the build's rung lane, the
floor from the build's ``COHERENCE_FLOOR``.
"""
from __future__ import annotations

from ._device_battery import CHECKS, perf, run_device_battery, spec, std
from ._cross_cutting import CROSS_CUTTING, CROSS_CUTTING_STANDARDS
from . import (  # noqa: E402  (the registry imports the per-device modules)
    xray, ophthalmoscope, otoscope,
    ekg, defibrillator, heart_lung, iabp,
    anesthesia, oxygen_concentrator, nebulizer, suction, abg,
    blood_glucose, glucose_meter, thermometer, patient_warmer, distillation,
    infusion_pump, electrosurgical, stethoscope,
    pulse_oximeter,
)

#: The 21 per-device battery modules, in the spec §3 table's order.
DEVICE_MODULES = (
    # the imaging
    xray, ophthalmoscope, otoscope,
    # the cardiac
    ekg, defibrillator, heart_lung, iabp,
    # the respiratory
    anesthesia, oxygen_concentrator, nebulizer, suction, abg,
    # the metabolic / thermal
    blood_glucose, glucose_meter, thermometer, patient_warmer, distillation,
    # the infusion / surgical
    infusion_pump, electrosurgical, stethoscope,
    # the life support
    pulse_oximeter,
)

#: The registry: the readout key -> the module (``KEY`` / ``SPEC`` / ``run``).
DEVICE_BATTERIES = tuple((m.KEY, m) for m in DEVICE_MODULES)

#: The readout keys, in order (the 21 NEW devices of the spec §3 table).
DEVICE_KEYS = tuple(key for key, _ in DEVICE_BATTERIES)

__all__ = [
    "CHECKS", "CROSS_CUTTING", "CROSS_CUTTING_STANDARDS",
    "DEVICE_BATTERIES", "DEVICE_KEYS", "DEVICE_MODULES",
    "perf", "run_device_battery", "spec", "std",
]
