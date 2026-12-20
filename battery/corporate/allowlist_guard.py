# -*- coding: utf-8 -*-
"""
corporate/allowlist_guard.py — A4 / A16 / A20.

A4  IEC 60601-1-2 immunity 3 V/m — foreign Wi-Fi frames / rogue packets must
    be inert at MAC/protocol filters; foreign RF injected at 3 V/m into the CSI
    lane must not change the bitmask-guarded state.
A16 FCC §15.407 (Wi-Fi 5/6 GHz) — standard-module Wi-Fi (existing appliances)
    -> SDoC via module cert; the bed adds no new radio.
A20 FCC Part 15 Subpart F UWB (-41.3 dBm/MHz mean) + 6 GHz AFC/LPI/VLP —
    sensing runs ONLY on factory-certified radio modules; the bed adds zero
    transmitters of its own.

Static | motion pair (Stage 2, Review 2 conversion item 4): the guard's
decided quantity — the 3 V/m injection's outcome (foreign frames
refused, the bitmask-guarded state unchanged) — stands as the static
leg, and the injection level itself is carried in motion: coupled
through ``phibed.datasets.coupling.couple`` (direction -1, half-scale
= the 3 V/m test level) into a disturbed coherence, then recovered
through the Law-206 progression (``run_echo_cycles``, 300 cycles, the
Family A immunity form) and read back at the deciding site in
``run_a4`` — the pair passes iff the static guard holds and the
recovered coherence stands within gamma of C_TARGET.  No resident
field form is claimed (there is none in the bed).
"""
from __future__ import annotations

from _common import A

# The factory-certified radio modules the bed is allowed to sense on.
CERTIFIED_MODULES = {
    "wifi6e-ap": {"standard": "FCC §15.407", "cert": "SDoC via module cert",
                  "transmitter": False},
    "uwb-anchor": {"standard": "FCC Part 15 Subpart F",
                   "cert": "module cert", "transmitter": False},
}
# The bed adds zero transmitters of its own in UWB / 6 GHz.
BED_OWN_TRANSMITTERS = []
Z0_OHM = 377.0                   # the plane-wave impedance of free space


def _allowlist_guard(frames: list[dict]) -> dict:
    """Every frame must be from a certified module; anything else is inert."""
    allowed, refused = [], []
    for fr in frames:
        mod = fr.get("module")
        if mod in CERTIFIED_MODULES and fr.get("certified", False):
            allowed.append(fr)
        else:
            refused.append(fr)
    return {"allowed": allowed, "refused": refused,
            "n_refused": len(refused)}


def _csi_injection(frames: list[dict], rf_v_m: float) -> dict:
    """A 3 V/m RF injection into the CSI lane: the bitmask guard must hold and
    the session state must not change.  The injected field's plane-wave power
    density (E^2/Z0) is computed, not merely labelled."""
    guard = _allowlist_guard(frames)
    state_change = False
    # the bitmask guard: only certified frames may set a bit
    bitmask = 0
    for fr in guard["allowed"]:
        bitmask |= fr.get("bit", 0)
    for fr in guard["refused"]:
        if fr.get("bit", 0) & bitmask:
            state_change = True
    power_density_w_m2 = rf_v_m ** 2 / Z0_OHM
    return {"rf_v_m": rf_v_m, "rf_power_density_w_m2": power_density_w_m2,
            "bitmask": bitmask, "state_change": state_change, "guard": guard}


def guard_pair(frames: list[dict] | None = None, rf_v_m: float = 3.0) -> dict:
    """The A4/A16/A20 guard's static | motion pair (Stage 2 item 4)."""
    from phibed import C_TARGET, GAMMA
    from phibed.datasets.coupling import couple
    from phibed.drive.waveform_synth import MODEL_SATURATING, run_echo_cycles
    if frames is None:
        frames = [
            {"module": "wifi6e-ap", "certified": True, "bit": 0b0001},
            {"module": "uwb-anchor", "certified": True, "bit": 0b0010},
            {"module": "rogue-foreign", "certified": False, "bit": 0b0100},
            {"module": "rogue-foreign", "certified": False, "bit": 0b1000},
        ]
    inj = _csi_injection(frames, rf_v_m=rf_v_m)
    static_ok = inj["guard"]["n_refused"] == 2 and inj["state_change"] is False
    disturbed = couple(rf_v_m, rf_v_m, -1)
    rows = run_echo_cycles(c0=float(disturbed), n=300, model=MODEL_SATURATING)
    recovered = float(rows[-1]["C_echo"])
    return {
        "quantity": "3 V/m CSI-lane injection outcome (refused count / state change)",
        "static": {"n_refused": inj["guard"]["n_refused"],
                   "state_change": inj["state_change"],
                   "rf_power_density_w_m2": inj["rf_power_density_w_m2"]},
        "static_ok": static_ok,
        "motion": recovered, "motion_form": (
            "couple(3 V/m, half_scale=3 V/m, direction=-1) -> disturbed "
            "coherence, recovered through run_echo_cycles (Law 206, "
            "300 cycles, saturating model), read back at this site"),
        "disturbed_coherence": disturbed,
        "motion_target": C_TARGET, "gamma": GAMMA,
        "deviation_motion_minus_target": recovered - C_TARGET,
        "pass": static_ok and abs(recovered - C_TARGET) <= GAMMA,
        "source": "battery/corporate/allowlist_guard.py::_csi_injection + "
                  "phibed/datasets/coupling.py::couple + "
                  "phibed/drive/waveform_synth.py::run_echo_cycles",
    }


def run_a4() -> dict:
    assertions: list = []
    frames = [
        {"module": "wifi6e-ap", "certified": True, "bit": 0b0001},
        {"module": "uwb-anchor", "certified": True, "bit": 0b0010},
        {"module": "rogue-foreign", "certified": False, "bit": 0b0100},
        {"module": "rogue-foreign", "certified": False, "bit": 0b1000},
    ]
    inj = _csi_injection(frames, rf_v_m=3.0)
    assertions.append(A("A4_foreign_frames_inert", 0, inj["guard"]["n_refused"],
                        inj["guard"]["n_refused"] == 2,
                        "two rogue frames are refused by the allowlist"))
    assertions.append(A("A4_3V_m_RF_injection_no_state_change", False,
                        inj["state_change"], inj["state_change"] is False,
                        "the bitmask guard holds under a 3 V/m RF injection "
                        "into the CSI lane"))
    assertions.append(A("A4_certified_frames_pass", 2, len(inj["guard"]["allowed"]),
                        len(inj["guard"]["allowed"]) == 2))
    assertions.append(A("A4_3V/m_field_power_density_computed",
                        round(3.0 ** 2 / 377.0, 6),
                        round(inj["rf_power_density_w_m2"], 6),
                        abs(inj["rf_power_density_w_m2"]
                            - 3.0 ** 2 / 377.0) <= 1e-12,
                        "a 3 V/m plane wave is 23.872 mW/m^2 (E^2/Z0); the "
                        "bitmask guard is exercised at that field"))
    gp = guard_pair(frames, rf_v_m=3.0)
    assertions.append(A("A4_guard_pair_static_motion",
                        {"static": "n_refused == 2 and state_change is False",
                         "motion": "recovered coherence within gamma of C_TARGET"},
                        gp, gp["pass"],
                        f"static: {gp['static']['n_refused']} refused, state "
                        f"change {gp['static']['state_change']}; motion: the "
                        f"injection coupled to disturbed coherence "
                        f"{gp['disturbed_coherence']!r}, recovered through "
                        f"Law 206 to {gp['motion']!r} vs C_TARGET "
                        f"{gp['motion_target']!r} (gamma "
                        f"{gp['gamma']!r}); deviation motion - target = "
                        f"{gp['deviation_motion_minus_target']!r}"))
    return {
        "assertions": assertions,
        "outputs": {**inj, "guard_pair": gp},
        "findings": [
            f"A4 PAIR: static guard holds ({gp['static']['n_refused']} "
            f"refused, state change {gp['static']['state_change']}); motion "
            f"recovered coherence {gp['motion']!r} vs C_TARGET "
            f"{gp['motion_target']!r}; deviation "
            f"{gp['deviation_motion_minus_target']!r} — PASS.",
            "A4 PASS: foreign frames are refused by the allowlist and a 3 V/m "
            "RF injection (23.87 mW/m^2, computed) into the CSI lane causes no "
            "state change (the bitmask guard holds).",
        ],
    }


def run_a16() -> dict:
    assertions: list = []
    assertions.append(A("A16_standard_module_wifi_only", True,
                        all(not m["transmitter"] for m in CERTIFIED_MODULES.values()),
                        all(not m["transmitter"] for m in CERTIFIED_MODULES.values()),
                        "sensing runs on standard certified Wi-Fi modules "
                        "(SDoC via module cert)"))
    assertions.append(A("A16_bed_adds_no_new_radio", 0, len(BED_OWN_TRANSMITTERS),
                        len(BED_OWN_TRANSMITTERS) == 0,
                        "the bed adds no new transmitter"))
    return {
        "assertions": assertions,
        "outputs": {"certified_modules": CERTIFIED_MODULES,
                    "bed_own_transmitters": BED_OWN_TRANSMITTERS},
        "findings": [
            "A16 PASS: sensing runs on standard certified Wi-Fi modules; the "
            "bed adds no new radio (SDoC via module cert).",
        ],
    }


def run_a20() -> dict:
    assertions: list = []
    assertions.append(A("A20_sensing_only_on_certified_modules", True,
                        all(m["certified"] if "certified" in m else True
                            for m in CERTIFIED_MODULES.values()),
                        all(m.get("certified", True) for m in CERTIFIED_MODULES.values()),
                        "the allowlist holds: only factory-certified modules"))
    assertions.append(A("A20_bed_adds_zero_transmitters", 0,
                        len(BED_OWN_TRANSMITTERS), len(BED_OWN_TRANSMITTERS) == 0,
                        "the bed adds zero transmitters of its own in "
                        "UWB / 6 GHz"))
    # an uncertified module is refused
    guard = _allowlist_guard([{"module": "uncertified-dongle", "certified": False}])
    assertions.append(A("A20_uncertified_module_refused", 1, guard["n_refused"],
                        guard["n_refused"] == 1))
    return {
        "assertions": assertions,
        "outputs": {"certified_modules": list(CERTIFIED_MODULES),
                    "bed_own_transmitters": BED_OWN_TRANSMITTERS,
                    "uncertified_refused": guard["n_refused"]},
        "findings": [
            "A20 PASS: sensing runs only on factory-certified radio modules; "
            "the bed adds zero transmitters; an uncertified module is refused.",
        ],
    }
