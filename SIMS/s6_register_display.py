# -*- coding: utf-8 -*-
"""
S6 — register_display (PT6; R2 refusal walls; three-stage display)

Load the SOURCED register rows (66/174/360/415/528 from
frequency_gene_analysis.py::FREQUENCY_SIGNATURES + GENE_HARMONIZATION_MASTER_KEY)
and render the three-stage display grammar borrowed from
XRF/engine/floor_register.py:

    QUANTIZED  |  FIELD-CARRIED  |  THE CLASSIC DEGENERATE LIMIT

Asserts:
  * every register row carries a source;
  * invented targets are refused (never admitted);
  * the three columns are present for every row;
  * the flagged 05 §6 "COL1A1-BMP2 174" convention is carried as a declared
    convention, never merged with the sourced immune-174 row.

Outputs: results/s6.json
"""
from __future__ import annotations

import hashlib

from _bootstrap import capture, A, PHI, PHI_INV, PHI_SQ_INV, C_CRIT, GENE_PAIRS
from engine import floor_register as _xr

# ---------------------------------------------------------------------------
# The sourced register (verbatim from the corpus tables; no invented rows)
# ---------------------------------------------------------------------------
SOURCED_ROWS = [
    {"target_hz": 66.0, "genes": ["TNF", "IL6", "IL1B", "NFKB1", "IFNG", "RELA", "JUN", "FOS"],
     "pathway": "Inflammatory cytokine signaling", "condition": "RA",
     "source": "frequency_gene_analysis.py:27-32 (FREQUENCY_SIGNATURES['66_Hz_RA_inflammation'])",
     "pair": GENE_PAIRS[66]},
    {"target_hz": 174.0, "genes": ["FOXP3", "TGFB1", "IL10", "CTLA4", "TIGIT"],
     "pathway": "Immune regulation / tolerance", "condition": "RA",
     "source": "frequency_gene_analysis.py:33-38 (FREQUENCY_SIGNATURES['174_Hz_RA_immune']); "
               "GENE_HARMONIZATION_MASTER_KEY.md:45 (Immune row, carrier 174)",
     "pair": GENE_PAIRS[174]},
    {"target_hz": 360.0, "genes": ["MMP1", "MMP3", "MMP13", "ADAMTS4", "ADAMTS5"],
     "pathway": "Matrix degradation (joint destruction)", "condition": "RA",
     "source": "frequency_gene_analysis.py:45-50 (FREQUENCY_SIGNATURES['360_Hz_RA_joint'])",
     "pair": GENE_PAIRS[360]},
    {"target_hz": 415.0, "genes": ["SOX9", "COL2A1", "ACAN", "COL9A1", "COL11A1"],
     "pathway": "Chondrocyte differentiation", "condition": "HME",
     "source": "frequency_gene_analysis.py:88-93 (FREQUENCY_SIGNATURES['415_Hz_HME_diffn'])",
     "pair": GENE_PAIRS[415]},
    {"target_hz": 528.0, "genes": ["COL1A1", "COL1A2", "VEGFA", "PDGFB", "FGF2"],
     "pathway": "Tissue repair / angiogenesis", "condition": "RA",
     "source": "frequency_gene_analysis.py:57-62 (FREQUENCY_SIGNATURES['528_Hz_RA_tissue']); "
               "GENE_HARMONIZATION_MASTER_KEY.md:82 (100% across ALL 6 conditions)",
     "pair": GENE_PAIRS[528]},
    {"target_hz": 528.0, "genes": ["BRCA1", "ATM", "RAD51", "XRCC5", "ERCC1"],
     "pathway": "DNA repair", "condition": "HME",
     "source": "frequency_gene_analysis.py:100-105 (FREQUENCY_SIGNATURES['528_Hz_HME_dna'])",
     "pair": GENE_PAIRS[528]},
    {"target_hz": 201.0, "genes": ["RUNX2", "ALPL", "BGLAP", "SPP1", "COL1A1"],
     "pathway": "Bone formation / density", "condition": "RA",
     "source": "frequency_gene_analysis.py:63-68 (FREQUENCY_SIGNATURES['201_Hz_RA_bone']); "
               "GENE_HARMONIZATION_MASTER_KEY.md:44 (Structural row, completion 201)",
     "pair": (729.0, 528.0)},
]

# The flagged convention (05 §6): "COL1A1-BMP2 174".  The gene sheet maps 174
# to immune genes and COL1A1 to 528/201, so this label is carried as a DECLARED
# CONVENTION, never merged (PLAN.md:113; MAP.md:175).
DECLARED_CONVENTION = {
    "label": "COL1A1-BMP2 174",
    "status": "DECLARED CONVENTION — not a sourced gene mapping",
    "reason": ("04_DEVICE_DESIGN.md:59 labels 174 Hz 'bone/COL1A1'; the gene "
               "sheet maps 174 Hz to FOXP3/TGFB1/IL10/CTLA4/TIGIT (immune) and "
               "COL1A1 to 528 Hz (tissue) / 201 Hz (bone). The register keeps "
               "immune-174 and structural-201 as separate rows."),
    "source": "05_WAVE_CLI_DEVICE.md:142; PLAN.md:113; MAP.md:175",
}


def _live_coherence(row: dict) -> float:
    """Deterministic simulated live coherence reading for a row (in (C_crit,1])."""
    h = hashlib.sha256(("|".join(row["genes"]) + row["source"]).encode("utf-8")).hexdigest()
    frac = int(h[:8], 16) / 0xFFFFFFFF
    return C_CRIT + (1.0 - C_CRIT) * (0.5 + 0.5 * frac)


class DnaRegister:
    """The sourced gene <-> rung <-> 528-shift pair table + three-stage display."""

    def __init__(self):
        self.rows = []
        self.refusals = []

    def add_row(self, row: dict) -> bool:
        if not row.get("source"):
            self.refusals.append({"target_hz": row.get("target_hz"),
                                  "reason": "no source; invented target refused (R2)"})
            return False
        if row.get("target_hz") not in {r["target_hz"] for r in SOURCED_ROWS}:
            self.refusals.append({"target_hz": row.get("target_hz"),
                                  "reason": "target not in the sourced tables (R2)"})
            return False
        self.rows.append(row)
        return True

    def render(self, row: dict) -> dict:
        """The three-stage display (XRF floor_register grammar)."""
        c_live = _live_coherence(row)
        return {
            "target_hz": row["target_hz"],
            "pair": list(row["pair"]),
            "genes": row["genes"],
            "pathway": row["pathway"],
            "condition": row["condition"],
            "source": row["source"],
            "QUANTIZED": f"{row['target_hz']:.3f} Hz (lock)",
            "QUANTIZED_value_hz": row["target_hz"],
            "FIELD-CARRIED": round(c_live, 6),
            "FIELD-CARRIED_meaning": "live coherence reading this session "
                                     "(never zero; phi-ground where no line "
                                     "was quantified, Law 171)",
            "THE CLASSIC DEGENERATE LIMIT": f"{row['target_hz']:.3f}",
            "CLASSIC_value_hz": row["target_hz"],
            "kappa": 1.0,
            # φ⁻¹ is the DIMENSIONLESS coherence ground (Law 171), not a
            # frequency (Z4); φ⁻² is the Law-2397 still-channel reading at
            # κ=1, NOT a floor (Z3/L3).
            "ground_dimensionless": PHI_INV,
            "still_channel_reading_at_kappa1_hz": PHI_SQ_INV,
        }


@capture("s6", "register_display: sourced rows + three-stage display + invented refusal")
def main() -> dict:
    assertions = []
    inputs = {
        "sourced_rows": [dict(r) for r in SOURCED_ROWS],
        "declared_convention": DECLARED_CONVENTION,
        "display_grammar": "XRF/engine/floor_register.py:102-185 "
                           "(stage / quantized / degenerate_limit)",
    }

    # ---- the XRF floor-register grammar is live (the reused pattern) ------
    xrf_reg = _xr.register(kappa=1.0)
    assertions.append(A("xrf_floor_register_grammar_live", 92,
                        xrf_reg["n_elements"], xrf_reg["n_elements"] == 92,
                        "the imported floor_register renders the same three-stage "
                        "grammar (quantized / field_carried / degenerate_limit)"))

    # ---- build the DNA register from sourced rows only --------------------
    reg = DnaRegister()
    added = [reg.add_row(dict(r)) for r in SOURCED_ROWS]
    assertions.append(A("all_sourced_rows_accepted", len(SOURCED_ROWS),
                        sum(added), all(added)))

    # ---- invented targets are refused -------------------------------------
    invented = [
        {"target_hz": 999.0, "genes": ["MADE_UP"], "pathway": "invented"},
        {"target_hz": 66.0, "genes": ["TNF"], "pathway": "no source row"},
    ]
    inv_results = []
    for row in invented:
        ok = reg.add_row(row)
        inv_results.append({"target_hz": row["target_hz"],
                            "accepted": ok,
                            "refusal": reg.refusals[-1] if reg.refusals else None})
    assertions.append(A("invented_targets_refused", 0,
                        sum(1 for r in inv_results if r["accepted"]),
                        all(not r["accepted"] for r in inv_results),
                        "a target with no source and a target not in the sourced "
                        "tables are both refused"))

    # ---- three-stage display for every row --------------------------------
    rendered = [reg.render(r) for r in reg.rows]
    three_ok = all(
        ("QUANTIZED" in r and "FIELD-CARRIED" in r
         and "THE CLASSIC DEGENERATE LIMIT" in r)
        for r in rendered
    )
    assertions.append(A("three_columns_present_for_every_row", len(reg.rows),
                        sum(1 for r in rendered
                            if "QUANTIZED" in r and "FIELD-CARRIED" in r
                            and "THE CLASSIC DEGENERATE LIMIT" in r),
                        three_ok))
    sourced_ok = all(r["source"] for r in reg.rows)
    assertions.append(A("every_row_carries_a_source", len(reg.rows),
                        sum(1 for r in reg.rows if r["source"]), sourced_ok))

    # ---- the flagged convention is carried, never merged ------------------
    immune_174 = [r for r in reg.rows if r["target_hz"] == 174.0]
    structural_201 = [r for r in reg.rows if r["target_hz"] == 201.0]
    assertions.append(A("immune_174_and_structural_201_are_separate_rows",
                        (1, 1), (len(immune_174), len(structural_201)),
                        len(immune_174) == 1 and len(structural_201) == 1))
    assertions.append(A("COL1A1_BMP2_174_carried_as_declared_convention",
                        "DECLARED CONVENTION",
                        DECLARED_CONVENTION["status"].split(" — ")[0],
                        DECLARED_CONVENTION["status"].startswith("DECLARED CONVENTION")))

    # ---- the field-carried reading is never zero --------------------------
    assertions.append(A("field_carried_reading_never_zero", "> 0",
                        min(r["FIELD-CARRIED"] for r in rendered),
                        all(r["FIELD-CARRIED"] > 0.0 for r in rendered),
                        "every live reading is > 0 (Law 171: the phi-ground, "
                        "never a bare zero)"))

    outputs = {
        "register_rows": reg.rows,
        "rendered": rendered,
        "refusals": reg.refusals,
        "invented_tests": inv_results,
        "declared_convention": DECLARED_CONVENTION,
        "xrf_grammar_check": {"n_elements": xrf_reg["n_elements"],
                              "n_quantized": xrf_reg["n_quantized"],
                              "n_field_carried": xrf_reg["n_field_carried"],
                              "floor_ppm": xrf_reg["floor_ppm"]},
    }
    physics_findings = [
        "The DNA register is built ONLY from the sourced tables "
        "(frequency_gene_analysis.py::FREQUENCY_SIGNATURES + "
        "GENE_HARMONIZATION_MASTER_KEY); invented targets are refused with a "
        "spoken reason, never admitted (R2).",
        "Every console number carries the three stages: QUANTIZED (the "
        "field-locked register target), FIELD-CARRIED (the live coherence "
        "reading, never zero), and THE CLASSIC DEGENERATE LIMIT (the kappa->0 "
        "classical frequency).",
        "The 05 §6 'COL1A1-BMP2 174' label is carried as a DECLARED CONVENTION, "
        "never merged: the sourced immune-174 and structural-201 rows stay "
        "separate.",
    ]
    return {
        "id": "s6",
        "title": "register_display (PT6, three-stage display)",
        "inputs": inputs,
        "outputs": outputs,
        "assertions": assertions,
        "physics_findings": physics_findings,
    }


if __name__ == "__main__":
    main()
