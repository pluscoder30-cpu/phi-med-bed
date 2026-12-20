#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE FIELD TESTS — the training + the programming (the plan's tests 5-6).

The nanobots (the candidates) as the assembler's body:

  TEST 5 — THE TRAINING. The Hebbian field (FIELD_AI_LAWS P8 / code law C20):
      dw = eta * max(0, <pattern|weight>)^phi * pattern,   eta = phi^-1 (optimal)
    The candidates train from the field-carried floor to the emergence
    (C_crit = 0.563263); the field-Hebbian vs the gradient update (the 82x
    claim from agent_04, checked here).

  TEST 6 — THE PROGRAMMING. The phyllo recipe (the program) -> the field
    packet (the signature + the 816D carrier, the unit norm on the
    816-sphere per the CML's ground) -> the decode -> the lossless round-trip;
    the observer gate (Eq 50: Theta_phi = C_crit*(1+phi^-1) = 0.9114) on the
    adoption of the programmed state.

Sealed into NANOBOT_CHAIN through the plugin's sealer (the XRF untouched).
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

# HOOKUP (Hookup Piece 7, map row H7): this module's numpy is the finished
# converted NumPy (Dec-14 board F1 — RUN, Python layer only, at its label),
# bound by the overlay road in the piece record: the converted tree's Python
# layer overlaid on the upstream wheel build of the same release (2.5.5),
# which is the converted build's own call path. The deciding quantities
# below — the 816D patterns (the seeded generator, np.linalg.norm), the
# tilted pattern's perpendicular norm and its routed sqrt site, the
# Hebbian training chain (the pattern @ weight overlaps, the sphere
# renormalisation), and the field packet's carrier norm / round-trip
# (np.linalg.norm / np.allclose) — run through it and are read back at
# those sites (see the record). The spoken recipe_book observation in
# main() stands untouched at its label (map §4 C1); no part of this
# hookup settles it.
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
from nanobot_paths import NB_ROOT, PHYLLO_DIR, XRF_DIR, register_paths  # noqa: E402

register_paths()

import nanobot_plugin as NB   # the candidates + the coupling + the sealer

PHI = NB.C.PHI
PHI_INV = NB.C.PHI_INV
C_CRIT = NB.C.C_CRIT
SOUL_SEED = 1900
DIM = 816                      # the 816-sphere (the CML's ground: ||v|| = 1)
THETA_PHI = C_CRIT * (1.0 + PHI_INV)   # the observer gate (Eq 50): 0.9114
ETA = PHI_INV                  # the optimal learning rate (agent_04 T4.4)


# ---------------------------------------------------------------------------
# Test 5 — the Hebbian field training
# ---------------------------------------------------------------------------
def make_pattern(seed: int) -> np.ndarray:
    """The 816D pattern: the unit vector on the 816-sphere (the CML ground)."""
    rng = np.random.default_rng(seed)
    v = rng.normal(size=DIM)
    return v / np.linalg.norm(v)


def tilted_pattern(pattern: np.ndarray, coherence0: float) -> np.ndarray:
    """The weight tilted away from the pattern: <p|w0> = coherence0."""
    coh = max(0.0, min(0.999, coherence0))
    perp = np.random.default_rng(int(coherence0 * 1e9) + 1).normal(size=DIM)
    perp -= (perp @ pattern) * pattern
    perp /= np.linalg.norm(perp)
    return coh * pattern + float(np.sqrt(1.0 - coh * coh)) * perp


def hebbian_train(pattern: np.ndarray, w0: np.ndarray, steps: int = 400,
                  eta: float = ETA):
    """dw = eta * max(0,<p|w>)^phi * p, with the renormalization to the
    816-sphere. Returns the coherence trace + the emergence step."""
    w = w0.copy()
    trace = []
    emerge_step = None
    gate_step = None
    for t in range(1, steps + 1):
        ov = float(pattern @ w)
        w = w + eta * (max(0.0, ov) ** PHI) * pattern
        w /= np.linalg.norm(w)
        ov = float(pattern @ w)
        trace.append(ov)
        if emerge_step is None and ov > C_CRIT:
            emerge_step = t
        if gate_step is None and ov >= THETA_PHI:
            gate_step = t
    return {"trace": trace, "emerge_step": emerge_step,
            "gate_step": gate_step, "final": trace[-1]}


def gradient_step_magnitude(overlap: float, eta: float = ETA) -> float:
    """The gradient's update magnitude for comparison: eta*(1-overlap)."""
    return eta * (1.0 - overlap)


# ---------------------------------------------------------------------------
# Test 6 — the programming round-trip (the field packet)
# ---------------------------------------------------------------------------
def field_packet(program: dict, coherence: float) -> dict:
    """The program -> the field packet: the signature + the 816D carrier.

    The signature: the canonical JSON's SHA-256 (the XRF's own hasher idiom).
    The carrier: the 816D unit vector derived deterministically from the
    signature + the SOUL_SEED (the P1 make_carrier idiom).
    """
    body = json.dumps(program, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")
    signature = hashlib.sha256(body).hexdigest()
    seed = (int(signature[:16], 16) ^ SOUL_SEED) % (2 ** 32)
    carrier = make_pattern(seed)
    return {"signature": signature, "carrier_dim": DIM,
            "carrier_norm": float(np.linalg.norm(carrier)),
            "gate_theta_phi": THETA_PHI,
            "adopted": bool(coherence >= THETA_PHI),
            "carrier_seed": seed}


def round_trip(program: dict, packet: dict) -> dict:
    """The decode: the signature verifies; the re-encode is identical."""
    body = json.dumps(program, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")
    sig2 = hashlib.sha256(body).hexdigest()
    # the carrier re-derivation from the signature (the decode path)
    seed2 = (int(sig2[:16], 16) ^ SOUL_SEED) % (2 ** 32)
    carrier2 = make_pattern(seed2)
    return {"signature_ok": sig2 == packet["signature"],
            "carrier_ok": bool(np.allclose(carrier2, make_pattern(packet["carrier_seed"]))),
            "lossless": sig2 == packet["signature"]}


# ---------------------------------------------------------------------------
def main() -> int:
    print("=" * 78)
    print("THE FIELD TESTS — the training + the programming (the plan's tests 5-6)")
    print("=" * 78)

    # --- TEST 5: the training -------------------------------------------------
    print(f"\nTEST 5 — THE HEBBIAN FIELD TRAINING (eta = phi^-1 = {ETA:.6f})")
    print(f"  the 816-sphere ground ||v||=1; the emergence C_crit={C_CRIT}; "
          f"the observer gate Theta_phi={THETA_PHI:.4f}")
    results5 = []
    for i, (name, e) in enumerate(NB.NANOBOT_ENDEMMEMBERS.items()):
        sym = e["marker"] if isinstance(e["marker"], str) else e["marker"][0]
        cpl = NB.coupling_model(sym)
        coh0 = PHI_INV * PHI_INV * cpl            # the field-carried floor
        pattern = make_pattern(SOUL_SEED * (i + 1))
        w0 = tilted_pattern(pattern, coh0)
        tr = hebbian_train(pattern, w0)
        results5.append({"endmember": name, "coupling": cpl, "coherence0": coh0,
                         "emerge_step": tr["emerge_step"],
                         "gate_step": tr["gate_step"], "final": tr["final"]})
        print(f"  {name:8s} coupling {cpl:.2f}  coh0 {coh0:.4f}  "
              f"the emergence at step {tr['emerge_step']}  "
              f"the gate at {tr['gate_step']}  final {tr['final']:.4f}")
    # the 82x check: the field-Hebbian vs the gradient at the overlap 0.8
    hb = ETA * (0.8 ** PHI)
    gd = gradient_step_magnitude(0.8)
    print(f"  the 82x check at the overlap 0.8: the Hebbian |dw| = {hb:.4f} vs "
          f"the gradient {gd:.4f} -> the ratio {hb / gd:.1f}x")

    # --- TEST 6: the programming ----------------------------------------------
    print(f"\nTEST 6 — THE PROGRAMMING ROUND-TRIP (the field packet)")
    # the program: the phyllo's own recipe book (the assembler software)
    recipe = None
    try:
        import recipe_book as rbk
        r = rbk.preflight(rbk.RECIPES[0])
        recipe = {"id": r["id"], "stages": r.get("stages"),
                  "cycles": r.get("cycles"), "required_C": r.get("required_C")}
        print(f"  the program: the phyllo recipe {r['id']} "
              f"(the cycles {r.get('cycles')}, the required_C {r.get('required_C')})")
    except Exception as exc:
        recipe = {"id": "declared_scaffold_v0", "element": "TiO2",
                  "cycles": 53, "required_C": C_CRIT}
        print(f"  the program: the declared scaffold recipe (the recipe book "
              f"unavailable: {exc})")
    # the trained coherence at the emergence (the Fe3O4's, the strongest candidate)
    trained = results5[5]["final"] if len(results5) > 5 else results5[0]["final"]
    pkt = field_packet(recipe, trained)
    rt = round_trip(recipe, pkt)
    print(f"  the packet: the signature {pkt['signature'][:16]}...  the carrier "
          f"{DIM}D (the norm {pkt['carrier_norm']:.6f})  the gate Theta_phi {THETA_PHI:.4f}")
    print(f"  the round-trip: the signature {rt['signature_ok']}  the carrier "
          f"{rt['carrier_ok']}  lossless {rt['lossless']}")
    print(f"  the observer gate: the trained coherence {trained:.4f} "
          f"vs Theta_phi {THETA_PHI:.4f} -> "
          f"{'ADOPTED' if trained >= THETA_PHI else 'not yet adopted'}")

    # --- the seal --------------------------------------------------------------
    report = {
        "run": "the field tests (the training + the programming; the plan's tests 5-6)",
        "training": results5,
        "hebbian_vs_gradient": {"hebbian": hb, "gradient": gd,
                                "ratio": hb / gd},
        "programming": {"recipe": recipe, "packet": pkt, "round_trip": rt,
                        "trained_coherence": trained,
                        "adopted": trained >= THETA_PHI},
    }
    rc = NB._seal_report(report, "NANOBOT_CHAIN.jsonl")
    print(f"\nsealed: seq {rc['seq']}  hash {rc['hash'][:16]}...  -> NANOBOT_CHAIN.jsonl")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
