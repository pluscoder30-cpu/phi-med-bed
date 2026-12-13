# -*- coding: utf-8 -*-
"""
phibed/nanobots/xrf_map.py — the XRF ARCHITECTURE mapped onto the nanobot lane.

The XRF (``XRF/DOCUMENTS/ARCHITECTURE.md``) is the model::

 feed -> classical chain -> REGISTER -> reading layer -> sealed receipt
 (hash-bound) (NIST-anchored, NO phi) (75 metals) (explicit named step, kappa=1)

with the coil ear (Law 2397) as the sensor and the CLI (session | metals |
battery | verify) as the surface. This module maps EACH stage onto the
quantized-nanobot lane and WIRES the one stage the lane was missing: the
CLASSICAL CHAIN (the datasets' feature extraction -> the coupling). The
mission's READ (``nanobots/mission.py``) had read the ``LiveEarModel`` rung
lane directly; the classical chain — the real physiological features, phi-FREE
— is wired here as the lane's processing stage, exactly as the XRF's
classical chain is the phi-free processing under its reading layer.

The mapping (each XRF stage -> its nanobot module)::

 XRF stage       nanobot lane       module
 -------------------------------- ------------------------------------ ---------------------------------
 feed (hash-bound input)   the scan's feed (the wave-ear   register/seed.py
          readback + the register's coherence
          -> the seed, the person's DBW)
 the ear (the sensor)    the structure's reading (the   diagnoses/readout.py +
          diagnosis; the rung lane)    readouts._rung_lane
 the classical chain (NO phi)  the feature extraction (the   datasets/features.py +
          datasets' features -> the coupling) datasets/coupling.py [WIRED here]
 the register (the state)   the person's DBW      register/seed.py +
                   register/helix.py
 the reading layer (the phi step) the quantized nanobot state   nanobots/registry.py +
          (the digit-carrier)     nanobots/mission.py
 the CLI (the surface)    ``phibed nanobots``     cli.py::_nanobots
 the sealed receipt (the record) the WAV-bound seal     receipts/chain.py

The XRF's readouts (the certified artifacts the mapping answers to): the
element read (``XRF/READS/2026-11-02_element_read.md`` — the four quantified
crustal metals + the 67 floor-carried, the per-element law audit 71/71, the
vendor QA 10/10) and the proven settling (``XRF/PROOF/proof_proven_settling.json``
— the deposit, the DBW field laws 5/5, the vessel's K0->K1 conversion).

The honesty: the mapping is the DECLARED correspondence (the XRF's stage
grammar read onto the lane); the classical chain's ``u`` is the DECLARED
phi-FREE normalized feature (``datasets/coupling.py::normalized_feature``);
the reading layer's ``g`` is the DECLARED phi step (the same module's
``g_map``); the floor is never zero (Law 171). The classical chain's
C_classical is the kappa->0 reading (no phi-ground); the reading layer's
C_field is the kappa=1 reading (the phi-ground enters). The verdict is
[DECLARED] for the coherence channel, [PREDICTED] for the device conversion.
"""
from __future__ import annotations

from phibed import C_CRIT, PHI_INV
from phibed.datasets.coupling import COUPLING, normalized_feature
from phibed.register.helix import COHERENCE_FLOOR, ladder_rung_hz

#: The XRF's ordered stages (ARCHITECTURE.md section 1 + section 4).
XRF_STAGES: tuple[str, ...] = (
    "feed",
    "classical_chain",
    "register",
    "reading_layer",
    "ear",
    "cli",
    "receipt",
)

#: The nanobot lane's ordered stages (the mapping's targets).
NANOBOT_STAGES: tuple[str, ...] = (
    "feed",
    "classical_chain",
    "register",
    "reading_layer",
    "ear",
    "cli",
    "receipt",
)

#: The mapping: each XRF stage -> its nanobot lane module + law + status.
XRF_TO_NANOBOT: tuple[dict, ...] = (
    {
        "stage": "feed",
        "xrf": "the hash-bound input (the open-meteo feed -> canonical JSON -> SHA-256)",
        "nanobot": ("the scan's feed: the wave-ear readback (chapter/lane/frame) + "
                    "the register's coherence -> the seed (the DBW's initial "
                    "state, digits 1-9) -> the generated person"),
        "module": "phibed/register/seed.py::build_seed_readout",
        "law": "P1 (the generation is the recursion carried by the seed); "
                "Law 176 (the carrier recursion)",
        "status": "WIRED",
        "verdict": "[DECLARED]",
    },
    {
        "stage": "classical_chain",
        "xrf": ("the NIST-anchored processing, NO phi: the forward model -> the "
                "Poisson spectrum -> the classical inversion (matrix-corrected)"),
        "nanobot": ("the feature extraction (the datasets' REAL physiological "
                    "features: the ECG HRV, the X-ray density/texture, the "
                    "genome GC, the ClinVar CLNSIG) -> the coupling's phi-FREE "
                    "normalized feature u"),
        "module": ("phibed/datasets/features.py (the extractors) + "
                    "phibed/datasets/coupling.py::normalized_feature (the phi-free "
                    "u) — WIRED by this module"),
        "law": "Law 195 (life = coherence maintenance) / Law 206 (the "
                "constructive progression); the classical chain carries NO phi",
        "status": "WIRED (this module wires the stage the lane was missing)",
        "verdict": "[DECLARED]",
    },
    {
        "stage": "register",
        "xrf": "the 75-metal register (the matched lines, the spoken drop record)",
        "nanobot": ("the person's DBW (the rungs' digits 1-9, no zero + the exact "
                    "ladder readings 528*phi^n + phi^(9-n))"),
        "module": ("phibed/register/seed.py (the generated person) + "
                    "phibed/register/helix.py (the genome map + the splice)"),
        "law": "Law 171 (the digit set 1-9, no zero) / Law 184 (the self-similar "
                "octaves) / Law 2394/2395 (the ladder)",
        "status": "WIRED",
        "verdict": "[DECLARED]",
    },
    {
        "stage": "reading_layer",
        "xrf": ("the explicit named phi step, kappa=1: C(1) = phi*C + phi^-2 "
                "(Law 2396; the coil's Law 2397; the tissue's Law 2398)"),
        "nanobot": ("the quantized nanobot state (the digit-carrier at a rung: "
                    "digit/9 in [1/9, 1]; the carrier lattice + the invariant "
                    "528*phi^9 = 40,134.946166 Hz)"),
        "module": ("phibed/nanobots/registry.py (the carrier lattice) + "
                    "phibed/nanobots/mission.py (READ -> RECOGNIZE -> TARGET -> "
                    "SPLICE -> RE-COHERE)"),
        "law": "Law 190 (the recognition = <reading|template>^2) / Law 195 (the "
                "coherence maintenance) / Law 206 (the restoration)",
        "status": "WIRED",
        "verdict": "[DECLARED]",
    },
    {
        "stage": "ear",
        "xrf": ("the coil ear (Law 2397): the rung sweep + the coin-class check; "
                "the channel classes spoken"),
        "nanobot": ("the structure's reading (the diagnosis): the rung lane's "
                    "FIELD-CARRIED coherence (the LiveEarModel reading) + the "
                    "register's genes + the ClinVar genetic decoherence"),
        "module": ("phibed/diagnoses/readout.py (the diagnosis readout) + "
                    "phibed/readouts.py::_rung_lane (the rung lane)"),
        "law": "Law 195 / Law 2394/2395 (the ladder); the reading is the "
                "LIVE ear reading (SIMS section 6 item 7 / B4)",
        "status": "WIRED",
        "verdict": "[PREDICTED]",
    },
    {
        "stage": "cli",
        "xrf": "the surface: session | metals | battery | verify",
        "nanobot": "the surface: ``phibed nanobots [--t s] [--octaves N] [--manifest p]``",
        "module": "phibed/cli.py::PhibedCLI._nanobots",
        "law": "the refusal walls (every refusal produces a sealed receipt)",
        "status": "WIRED",
        "verdict": "[DECLARED]",
    },
    {
        "stage": "receipt",
        "xrf": ("the sealed receipt: the canonical report -> ES256 -> the "
                "append-only JSONL chain (the input hash bound)"),
        "nanobot": ("the WAV-bound seal: the canonical report -> the SHA-256 "
                    "chain (or ES256 with the field trust root) -> the "
                    "append-only JSONL chain (the PCM payload hash bound)"),
        "module": "phibed/receipts/chain.py::ReceiptChain.append / seal",
        "law": "the chain's honesty is the product (append-only; the input hash "
                "bound; the independent verify)",
        "status": "WIRED",
        "verdict": "[VERIFIED]",
    },
)

#: The XRF's certified readouts the mapping answers to (the artifacts).
XRF_READOUTS: tuple[dict, ...] = (
    {
        "artifact": "XRF/READS/2026-11-02_element_read.md",
        "kind": "the element read (the certified ElementRead-v1)",
        "numbers": ("4 quantified crustal metals (Al 0.3820992328 ppm, Si "
                    "0.3827907118 ppm, K 0.3820131173 ppm, Ca 0.3824676887 ppm "
                    "at kappa=1) + 67 floor-carried at phi^-2 = 0.3819660113 ppm; "
                    "the per-element law audit 71/71 PASS; the vendor QA 10/10"),
        "law": "Law 2396 (the reading law, kappa=1)",
    },
    {
        "artifact": "XRF/PROOF/proof_proven_settling.json",
        "kind": "the proven settling (the deposit + the DBW field laws + the vessel)",
        "numbers": ("the deposit: the Au classical signal 5.2x the 3-sigma MDL, "
                    "the headroom 2.894e4, 28/75 metals detected; the DBW field "
                    "laws 5/5 CONFIRMED (the coherence grounded at phi^-1, the "
                    "816D encasement 368/368, the zero-free fall, the 81/81 "
                    "resonance, the 200/200 lossless carrier round-trip); the "
                    "vessel K0->K1: the liver/placenta staircase within 3.33%"),
        "law": "Laws 171/172/173/176/183/188/189/194 + Law 2398 (the tissue "
                "coupling)",
    },
)


# ---------------------------------------------------------------------------
# The mapping
# ---------------------------------------------------------------------------
def xrf_mapping() -> dict:
    """The XRF -> nanobot mapping table (the design's stage correspondence).

 Every XRF stage is mapped to its nanobot module + law + status; the table
 carries the XRF's certified readouts (the artifacts the mapping answers
 to). The floor is never zero (Law 171).
 """
    return {
        "id": "xrf-nanobot-mapping",
        "title": "the XRF architecture mapped onto the quantized-nanobot lane",
        "xrf_stages": list(XRF_STAGES),
        "nanobot_stages": list(NANOBOT_STAGES),
        "mapping": [dict(row) for row in XRF_TO_NANOBOT],
        "xrf_readouts": [dict(row) for row in XRF_READOUTS],
        "n_stages": len(XRF_TO_NANOBOT),
        "n_wired": sum(1 for row in XRF_TO_NANOBOT if "WIRED" in row["status"]),
        "missing_stage": ("the classical chain (the datasets' feature extraction "
                            "-> the coupling) — the mission's READ had read the "
                            "LiveEarModel rung lane directly; this module wires it"),
        "wired_stage": "classical_chain",
        "floor": COHERENCE_FLOOR,
        "law": ("the XRF's stage grammar (XRF/DOCUMENTS/ARCHITECTURE.md section 1 "
                "+ section 4) read onto the nanobot lane; the classical chain is "
                "the phi-FREE processing (Law 195/206), the reading layer is the "
                "explicit phi step (Law 190/195/206)"),
        "declaration": _declaration(),
    }


# ---------------------------------------------------------------------------
# The classical chain (the wired stage): the datasets' features -> the coupling
# ---------------------------------------------------------------------------
def classical_chain(lane: str, features: dict) -> dict:
    """The CLASSICAL CHAIN: the datasets' feature -> the phi-FREE normalized
 feature ``u`` + the classical coherence ``C_classical``.

 The stage is the XRF's classical chain read onto the lane: the feature
 extraction (``datasets/features.py`` — the real physiological features) ->
 the coupling's DECLARED phi-FREE normalization ``u = feature/(feature+K)``
 (direction +1) or ``u = K/(K+feature)`` (direction -1). ``u`` in [0, 1]
 carries NO phi; the classical coherence ``C_classical = C_crit +
 (1 - C_crit)*u`` is the kappa->0 reading (no phi-ground). A feature that
 cannot be computed reads the floor (the declared minimum), never a
 synthesized value (Law 171). An unknown lane is REFUSED.
 """
    if lane not in COUPLING:
        return {
            "ok": False, "refused": True,
            "refusal_code": "R2_NANOBOT_CLASSICAL_CHAIN_LANE_REFUSED",
            "refusal_reason": (
                f"the lane {lane!r} is not in the DECLARED coupling "
                f"({sorted(COUPLING)}) — the classical chain is DROPPED (never "
                f"an invented lane, Law 171)"),
            "lane": lane,
        }
    spec = COUPLING[lane]
    value = features.get(spec.feature)
    if value is None:
        return {
            "ok": True, "refused": False,
            "lane": lane, "feature": spec.feature, "value": None,
            "u": 0.0, "c_classical": C_CRIT,
            "rung": spec.rung, "rung_role": spec.rung_role,
            "half_scale": spec.half_scale, "direction": spec.direction,
            "floor": COHERENCE_FLOOR,
            "reason": ("the feature is absent/unreadable — the classical chain "
                        "reads the floor (the declared minimum coherence), never "
                        "a synthesized value (Law 171)"),
            "law": spec.law,
            "verdict": "[DECLARED]",
        }
    try:
        v = float(value)
    except (TypeError, ValueError):
        v = None
    if v is None or v != v or v in (float("inf"), float("-inf")):
        return {
            "ok": True, "refused": False,
            "lane": lane, "feature": spec.feature, "value": value,
            "u": 0.0, "c_classical": C_CRIT,
            "rung": spec.rung, "rung_role": spec.rung_role,
            "half_scale": spec.half_scale, "direction": spec.direction,
            "floor": COHERENCE_FLOOR,
            "reason": ("the feature is not a finite number — the classical chain "
                        "reads the floor, never a synthesized value (Law 171)"),
            "law": spec.law,
            "verdict": "[DECLARED]",
        }
    u = float(normalized_feature(v, spec.half_scale, spec.direction))
    c_classical = C_CRIT + (1.0 - C_CRIT) * u
    return {
        "ok": True, "refused": False,
        "lane": lane, "feature": spec.feature, "value": v,
        "u": u, "c_classical": c_classical,
        "rung": spec.rung, "rung_role": spec.rung_role,
        "half_scale": spec.half_scale, "direction": spec.direction,
        "floor": COHERENCE_FLOOR,
        "reason": (f"the {spec.feature} = {v:.6g} normalizes to u = {u:.6f} "
                    f"(phi-FREE); the classical coherence is C_crit + "
                    f"(1 - C_crit)*u = {c_classical:.6f} (the kappa->0 reading)"),
        "law": spec.law,
        "verdict": "[DECLARED]",
    }


def reading_layer(u: float) -> dict:
    """The READING LAYER: the explicit phi step ``g = phi^-1 + (1 - phi^-1)*u``.

 The same motion the XRF's reading layer applies (Law 2396: the phi-ground
 enters at kappa=1): the phi-FREE ``u`` is lifted by the phi-ground
 ``phi^-1`` to ``g`` in [phi^-1, 1], and the field-carried coherence is
 ``C_field = C_crit + (1 - C_crit)*g``. The phi step's delta is
 ``C_field - C_classical = (1 - C_crit)*phi^-1*(1 - u)`` — the phi-ground
 the classical chain does not carry. The floor is never zero (Law 171).
 """
    u = max(0.0, min(1.0, float(u)))
    g = PHI_INV + (1.0 - PHI_INV) * u
    c_classical = C_CRIT + (1.0 - C_CRIT) * u
    c_field = C_CRIT + (1.0 - C_CRIT) * g
    return {
        "u": u,
        "g": g,
        "c_classical": c_classical,
        "c_field": c_field,
        "phi_delta": c_field - c_classical,
        "kappa": 1.0,
        "floor": COHERENCE_FLOOR,
        "law": ("Law 2396 (the reading layer: C(1) = phi*C + phi^-2; the "
                "phi-ground enters at kappa=1) / Law 171 (the never-zero floor)"),
        "reason": (f"the phi step lifts u = {u:.6f} to g = {g:.6f}; the "
                    f"field-carried coherence is {c_field:.6f} (the phi delta "
                    f"{c_field - c_classical:+.6f})"),
        "verdict": "[DECLARED]",
    }


def run_classical_chain(lane: str, features: dict) -> dict:
    """The full classical chain + the reading layer (the wired stage's readout).

 The classical chain (phi-FREE) -> the reading layer (the explicit phi
 step) -> the field-carried coherence at the lane's rung. A refused lane
 is carried as a refusal (never an invented lane).
 """
    chain = classical_chain(lane, features)
    if chain.get("refused"):
        return {"refused": True, "refusal_code": chain["refusal_code"],
                "refusal_reason": chain["refusal_reason"], "lane": lane,
                "classical_chain": chain, "reading_layer": None,
                "floor": COHERENCE_FLOOR}
    layer = reading_layer(chain["u"])
    rung = int(chain["rung"])
    # the EXACT ladder reading 528*phi^n (helix.ladder_rung_hz), never the
    # compendium's rounded freq_hz (helix.py's declared distinction)
    return {
        "refused": False,
        "lane": lane,
        "classical_chain": chain,
        "reading_layer": layer,
        "rung": rung,
        "rung_role": chain["rung_role"],
        "rung_hz": ladder_rung_hz(rung),
        "c_field": layer["c_field"],
        "floor": COHERENCE_FLOOR,
        "law": ("the classical chain (phi-FREE, Law 195/206) -> the reading "
                "layer (the explicit phi step, Law 2396)"),
        "verdict": "[DECLARED]",
    }


def _declaration() -> str:
    """The honesty: the DECLARED mapping + the wired classical chain + the floor."""
    return (
        "the mapping is the DECLARED correspondence — the XRF's stage grammar "
        "(XRF/DOCUMENTS/ARCHITECTURE.md section 1 + section 4: the feed -> the "
        "classical chain -> the register -> the reading layer -> the ear -> the "
        "CLI -> the sealed receipt) read onto the quantized-nanobot lane; every "
        "XRF stage is mapped to its nanobot module + law + status; the one stage "
        "the lane was missing — the CLASSICAL CHAIN (the datasets' feature "
        "extraction -> the coupling) — is WIRED by this module "
        "(phibed/nanobots/xrf_map.py), because the mission's READ had read the "
        "LiveEarModel rung lane directly; "
        "the classical chain's u is the DECLARED phi-FREE normalized feature "
        "(datasets/coupling.py::normalized_feature — no phi), and its "
        "C_classical = C_crit + (1 - C_crit)*u is the kappa->0 reading; "
        "the reading layer's g = phi^-1 + (1 - phi^-1)*u is the DECLARED phi "
        "step (Law 2396: the phi-ground enters at kappa=1), and its C_field = "
        "C_crit + (1 - C_crit)*g is the kappa=1 reading; "
        "the XRF's certified readouts the mapping answers to are carried "
        "(XRF/READS/2026-11-02_element_read.md — the 4 quantified metals + the "
        "67 floor-carried, the per-element law audit 71/71, the vendor QA 10/10; "
        "XRF/PROOF/proof_proven_settling.json — the deposit, the DBW field laws "
        "5/5, the vessel's K0->K1); "
        "the floor is never zero (Law 171); the verdict is [DECLARED] for the "
        "coherence channel and [PREDICTED] for the device conversion"
    )


if __name__ == "__main__": # pragma: no cover
    m = xrf_mapping()
    print(f"{m['title']}: {m['n_stages']} stages, {m['n_wired']} wired")
    for row in m["mapping"]:
        print(f" {row['stage']:<16} -> {row['module'].split(' ')[0]:<40} "
                f"{row['status']}")
    for lane, feats in (("ecg", {"rmssd_ms": 120.0}),
                        ("bone", {"edge_density": 0.02}),
                        ("genome", {"gc_fraction": 0.55}),
                        ("clinvar", {"pathogenicity_score": 0.8})):
        r = run_classical_chain(lane, feats)
        print(f" {lane:<8} u={r['classical_chain']['u']:.6f} "
                f"C_classical={r['classical_chain']['c_classical']:.6f} "
                f"C_field={r['reading_layer']['c_field']:.6f}")
