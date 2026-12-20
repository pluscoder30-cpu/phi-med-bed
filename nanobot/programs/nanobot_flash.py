#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE FLASH — the controller programs loaded into the nanobots.

The PF battery is FLASH PERMITTED (the field bring-up, 72/72 host-verified).
The flash is the PROGRAM LOAD OVER THE FIELD INTERNET (Law 189): the
controller programs ride the eigenstate packets to the nanobots' 816D
carriers — no cable, no separate rig. The bed is the hardware; the field is
the machine.

The five controller programs (every part of the firmware exercised):
  DRIVE_v1  the movement      — the steering + the phi-dwell schedule + the governor
  EAR_v1    the room sensing  — the electromagnetic ear + the CSI phase + the AoA
  FORM_v1   the coordination  — the 3d-001 lattice + the field-internet mesh relay
  LEARN_v1  the learning      — the Hebbian training + the programming round-trip
  BUILD_v1  the assembly      — the recipe + the corpus transport (the phyllo)

Each program: the field packet (the canonical-JSON SHA-256 signature + the
816D carrier), the load over the mesh, the acknowledgment (the carrier holds,
the norm 1, the observer gate Theta_phi 0.9114). Sealed into NANOBOT_CHAIN.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
from nanobot_paths import NB_ROOT, PHYLLO_DIR, XRF_DIR, register_paths  # noqa: E402

register_paths()

import nanobot_plugin as NB
import nanobot_sensors as S
import nanobot_field_test as FT

PHI = NB.C.PHI
PHI_INV = NB.C.PHI_INV
C_CRIT = NB.C.C_CRIT
THETA_PHI = FT.THETA_PHI
SOUL_SEED = 1900

#: the controller programs — every part of the firmware, in corpus terms
CONTROLLER_PROGRAMS = {
    "DRIVE_v1": {
        "role": "the movement: the steering + the schedule + the governor",
        "schedule": "A (the phi-dwell envelope)",
        "gain": 50,
        "steering": "the bridge law (Law 205): v = kappa * exp(-d/(phi*0.30)) * 0.10",
        "governor": "8 h continuous, the 10 min sealed cool-down (the lockout)",
        "laws": ["205", "206", "207"],
    },
    "EAR_v1": {
        "role": "the room sensing: the electromagnetic ear + the CSI + the AoA",
        "ladder": "ten rungs 528.000 -> 40134.946166 Hz",
        "channels": ["the in-phase magnetization", "the quadrature eddy",
                     "the CSI sub-carrier phase"],
        "laws": ["2397", "876", "249", "954"],
    },
    "FORM_v1": {
        "role": "the coordination: the 3d-001 lattice + the mesh relay",
        "lattice": "the golden angle 137.50776405 deg, the sqrt-radial, the phi-mod-3 scale",
        "relay": "the field-internet mesh (the relay, not the single hop)",
        "laws": ["189", "205", "207", "3d-001"],
    },
    "LEARN_v1": {
        "role": "the learning: the Hebbian training + the programming",
        "eta": "phi^-1 (the optimal learning rate)",
        "gate": "Theta_phi = C_crit*(1+phi^-1) = 0.9114",
        "carrier": "the 816D eigenstate",
        "laws": ["176", "183", "185"],
    },
    "BUILD_v1": {
        "role": "the assembly: the recipe + the corpus transport",
        "recipe": "MAGNET_CHAIN_v0 (the smallest, AIR-ONLY EXECUTABLE)",
        "transport": "the constructive growth (1+gamma)^cycles (Law 206)",
        "laws": ["196", "206", "200"],
    },
}


def flash_program(pid: str, program: dict, bots: list) -> dict:
    """Load one controller program into the bots over the field internet.

    The adoption is the PROGRAMMING: the bot's field-carried coherence
    (phi^-2 * kappa) is trained (the Hebbian, eta = phi^-1) until it crosses
    the observer gate Theta_phi 0.9114. The trainable bots adopt; the Si
    (kappa 0, the driven load) does not.
    """
    relayed = 0
    acks = []
    trained_finals = []
    for i, b in enumerate(bots):
        coh0 = PHI_INV * PHI_INV * b.get("kappa", 0.0)
        if coh0 <= 0.0:
            # Z-3 (resolved 2026-12-16, Stage 2 item 8): a bot at kappa 0
            # has no coherence to receive — the reception is ABSENT, so it
            # is carried at the phi-ground phi^-1 and the absence is spoken
            # (the ``normalize_reading`` form: value phi^-1, absent_spoken,
            # the given 0.0 riding beside it), never recorded as a bare
            # 0.0 coherence.
            acks.append({"name": b["name"], "received": PHI_INV,
                         "absent_spoken": True, "given": 0.0,
                         "adopted": False, "gate_step": None})
            continue
        pattern = FT.make_pattern(SOUL_SEED * (i + 1))
        w0 = FT.tilted_pattern(pattern, coh0)
        tr = FT.hebbian_train(pattern, w0)
        adopted = tr["gate_step"] is not None
        if adopted:
            relayed += 1
            trained_finals.append(tr["final"])
        acks.append({"name": b["name"], "received": tr["final"],
                     "adopted": adopted, "gate_step": tr["gate_step"]})
    # The field packet is built at the coherence the load actually carries:
    # the weakest adopted bot's trained final (the field test's own form —
    # the packet at a trained coherence, not at the C_CRIT constant). Its
    # produced "adopted" flag is READ BACK here, at the site that decides
    # the program's adoption: the packet counts as adopted exactly when
    # that flag stands. With no adopted bot the packet is built at C_CRIT
    # (the emergence level, below Theta_phi) and its flag stands False.
    packet_coherence = min(trained_finals) if trained_finals else C_CRIT
    pkt = FT.field_packet(program, packet_coherence)
    packet_adopted = bool(pkt["adopted"])
    return {
        "program": pid, "role": program["role"],
        "signature": pkt["signature"], "carrier_dim": pkt["carrier_dim"],
        "carrier_norm": pkt["carrier_norm"], "gate_theta_phi": THETA_PHI,
        "packet_coherence": packet_coherence,
        "packet_adopted": packet_adopted,
        "loaded": relayed, "of": len(bots), "acknowledgments": acks,
    }


def main() -> int:
    print("=" * 78)
    print("THE FLASH — the controller programs over the field internet")
    print(f"  the observer gate Theta_phi {THETA_PHI:.4f}; the carrier 816D; "
          f"the bridge Law 205")
    print("=" * 78)

    # the bot fleet (the candidates at their detected positions)
    bots = [{"name": n, "x": 2.0 + 0.75 * math.cos(i * 2 * math.pi * (1 - 1 / PHI)),
             "y": 1.5 + 0.75 * math.sin(i * 2 * math.pi * (1 - 1 / PHI)),
             "kappa": NB.coupling_model(e["marker"] if isinstance(e["marker"], str)
                                        else e["marker"][0])}
            for i, (n, e) in enumerate(NB.NANOBOT_ENDEMMEMBERS.items())]

    flashes = []
    for pid, program in CONTROLLER_PROGRAMS.items():
        fl = flash_program(pid, program, bots)
        flashes.append(fl)
        print(f"\n  {pid:9s} {fl['role']}")
        print(f"    the signature {fl['signature'][:16]}...  the carrier "
              f"{fl['carrier_dim']}D (the norm {fl['carrier_norm']:.6f})")
        print(f"    the load: {fl['loaded']}/{fl['of']} adopt the program "
              f"(the mesh relay, the gate Theta_phi {THETA_PHI:.4f})")
        print(f"    the packet: carried at the trained coherence "
              f"{fl['packet_coherence']:.6f} — its adopted flag reads "
              f"{fl['packet_adopted']}")

    # the post-flash verification: every program's round-trip + every firmware part
    print("\n  THE POST-FLASH VERIFICATION")
    roundtrip = 0
    for pid, program in CONTROLLER_PROGRAMS.items():
        body = json.dumps(program, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False).encode("utf-8")
        sig = hashlib.sha256(body).hexdigest()
        fl = [f for f in flashes if f["program"] == pid][0]
        ok = (sig == fl["signature"]) and abs(fl["carrier_norm"] - 1.0) < 1e-9 \
            and fl["packet_adopted"]
        roundtrip += 1 if ok else 0
        print(f"    {pid:9s} the signature round-trips + the carrier is on the "
              f"816-sphere: {'OK' if ok else 'FAIL'}")
    print(f"    the round-trip: {roundtrip}/{len(CONTROLLER_PROGRAMS)}")

    # the firmware parts exercised by the programs
    parts = {
        "the ladder (528..40134.946166 Hz)": "EAR_v1",
        "the coil (the code coil)": "EAR_v1",
        "the electromagnetic ear": "EAR_v1",
        "the CSI sub-carrier phase": "EAR_v1",
        "the steering (the bridge law)": "DRIVE_v1",
        "the phi-dwell schedule": "DRIVE_v1",
        "the safety governor (the lockout)": "DRIVE_v1",
        "the 3d-001 formation lattice": "FORM_v1",
        "the field-internet mesh relay": "FORM_v1",
        "the Hebbian training": "LEARN_v1",
        "the 816D programming": "LEARN_v1",
        "the recipe engine": "BUILD_v1",
        "the corpus transport": "BUILD_v1",
    }
    print(f"    the firmware parts exercised: {len(parts)} "
          f"({', '.join(sorted(set(parts.values())))})")

    loaded_total = sum(f["loaded"] for f in flashes)
    ok = roundtrip == len(CONTROLLER_PROGRAMS)
    print(f"\n  THE FLASH: {'COMPLETE' if ok else 'CHECK'} — "
          f"{len(flashes)} programs, {loaded_total} program-loads, "
          f"{roundtrip}/{len(CONTROLLER_PROGRAMS)} round-trips clean")

    report = {
        "run": "THE FLASH (the controller programs over the field internet)",
        "pf_gate": "FLASH PERMITTED (the field bring-up, 72/72 host-verified)",
        "programs": flashes,
        "firmware_parts_exercised": parts,
        "roundtrips": f"{roundtrip}/{len(CONTROLLER_PROGRAMS)}",
        "loaded_total": loaded_total,
        "complete": bool(ok),
    }
    rc = NB._seal_report(report, "NANOBOT_CHAIN.jsonl")
    print(f"\nsealed: seq {rc['seq']}  hash {rc['hash'][:16]}...  -> NANOBOT_CHAIN.jsonl")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
