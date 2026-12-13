#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Seal the COMPETITOR BENCH RESEARCH pull into the XRF receipt chain.

Run from anywhere (file-relative):
    python tools/seal_competitor_bench.py

The model block is auto-filled by nanobot_plugin._seal_report; the XRF engine
and sniffer are untouched (freeze rule).
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
from nanobot_paths import NB_ROOT, PHYLLO_DIR, XRF_DIR, register_paths  # noqa: E402

register_paths()

import nanobot_plugin as NB

BENCHES = [
    {"type": "magnetic_swarm_mnp_assembly",
     "mechanism": "rotating/oscillating magnetic field (mT) + gradients; dipole chaining; swarm translation ~um/s; pN-nN",
     "tests": ["step-out frequency sweep", "chain length vs field", "swarm morphology/order",
               "translation speed vs field", "3D reconfiguration", "gradient-steering accuracy"],
     "metrics": {"step_out_f_hz": [17.7, 23.9], "step_out_mT": [2, 4],
                 "swarm_speed_um_s": 50, "order_band_hz": [60, 80]},
     "calibration": "Gaussmeter field/frequency; VSM magnetization; dipole simulation; vision tracking",
     "refs": ["Mahoney 2014 APL [VERIFIED]", "Zhang 2026 Sci Adv [VERIFIED]",
              "Cheang 2015 JNR [VERIFIED]", "arXiv 1908.06436 [VERIFIED]"]},
    {"type": "acoustic_assembly",
     "mechanism": "MHz ultrasonic standing wave; acoustic radiation force pN-nN; pressure nodes; phased-array holographic traps",
     "tests": ["single-particle localization", "node placement fidelity", "pattern reconfiguration speed",
               "force calibration", "throughput", "drift"],
     "metrics": {"patterning_s": 3, "force_range": "pN-nN", "lateral_force_pN": 650,
                 "force_resolution_fN": 10},
     "calibration": "hydrophone / holographic-optical-tweezers pressure mapping; frequency & power",
     "refs": ["Shi 2011 Lab Chip [VERIFIED]", "Marzo 2015 Nat Commun [VERIFIED]",
              "Yang 2023 Nat Protoc [VERIFIED]", "Li single-beam [VERIFIED]"]},
    {"type": "optical_tweezers_holographic",
     "mechanism": "focused laser gradient force; pN; diffractive/holographic multi-trap beam shaping",
     "tests": ["trap-stiffness calibration", "single-particle localization", "force-displacement calibration",
               "multi-trap uniformity", "drift"],
     "metrics": {"force_pN": [1, 100], "stiffness_pN_um": [60.2, 276.6],
                 "psd_calibration_error_pct": 1},
     "calibration": "power-spectrum Lorentzian; equipartition/Boltzmann; drag; step response; PSDM",
     "refs": ["Ashkin 1986 Opt Lett [VERIFIED]", "Grier 2003 Nature [VERIFIED]",
              "Berg-Sorensen 2004 [VERIFIED]", "JBO 2014 [VERIFIED]"]},
    {"type": "optoelectronic_tweezers",
     "mechanism": "projected light -> virtual electrodes on photoconductor -> DEP; massively parallel, low power",
     "tests": ["parallel trap count", "single-particle positioning", "trap stiffness",
               "throughput", "pattern fidelity", "conductivity range", "drift"],
     "metrics": {"traps": 15000, "trap_area_mm2": [1.3, 1.0], "particles_cm2": 100000,
                 "velocity_um_s": 3200, "dep_force_nN": 4.2, "mwcnt_stiffness_fN_um": 50},
     "calibration": "light-pattern -> DEP model (Clausius-Mossotti); virtual-electrode FEM; conductivity",
     "refs": ["Chiou 2005 Nature [VERIFIED]", "Zhang 2016 Sci Rep [VERIFIED]",
              "PMC2770014 [VERIFIED]", "PMC4778053 [VERIFIED]"]},
    {"type": "dna_origami_scaffolded",
     "mechanism": "scaffold + staple strands, thermal annealing; Watson-Crick complementarity",
     "tests": ["correct-fold yield (AFM/gel)", "shape fidelity (AFM/cryo-EM)", "protocol optimization",
               "failure modes", "batch repeatability"],
     "metrics": {"well_folded_pct": 74.8, "fold_yield_pct_85C": 27.6},
     "calibration": "gel band quantification; AFM/cryo-EM analysis; thermal-cycler protocol",
     "refs": ["Rothemund 2006 Nature [VERIFIED]", "Nat Commun 2026 [VERIFIED]",
              "Majikes 2021 ACS Nano [VERIFIED]", "PMC12648328 [VERIFIED]"]},
    {"type": "dna_tile_algorithmic",
     "mechanism": "tile sets with sticky ends; algorithmic crystal growth",
     "tests": ["per-tile error rate", "bit-copying error", "proofreading/self-healing",
               "crystal length/yield", "AFM/cryo-EM fidelity"],
     "metrics": {"per_tile_error_pct": 1.4, "bit_copy_error_pct": 0.2,
                 "crystal_nm": 300, "crystal_tiles": 300},
     "calibration": "tile concentration & temperature; gel/AFM quantification; seed design",
     "refs": ["Winfree 2003 [VERIFIED]", "Barish 2009 PNAS [VERIFIED]", "sierpinski PDF [VERIFIED]"]},
    {"type": "electrorotation",
     "mechanism": "rotating electric field; torque on induced dipole; reads imaginary Clausius-Mossotti",
     "tests": ["rotation-rate vs frequency (ROT spectrum)", "crossover frequency",
               "single-particle dielectric signature", "separation"],
     "metrics": {"crossover_MHz": [0.03, 0.1, 0.2, 0.25, 0.5, 1.0],
                 "medium_conductivity_mS_m": [0.8, 2.1, 6, 17, 43, 120]},
     "calibration": "electrode field simulation; medium conductivity; dielectric standards",
     "refs": ["Arnold 1988 J Electrostat [VERIFIED]", "PMC3364808 [VERIFIED]", "PMC5135715 [VERIFIED]"]},
    {"type": "dielectrophoresis",
     "mechanism": "AC field gradient; force prop Re[CM]; pN-nN",
     "tests": ["crossover frequency", "collection rate", "alignment order parameter",
               "DEP force profile", "single-nanowire yield", "trapping stiffness"],
     "metrics": {"single_NW_yield_pct": 70, "order_parameter": "S=<2cos^2(theta)-1>"},
     "calibration": "CM factor from conductivity/permittivity; electrode FEM; particle tracking",
     "refs": ["PMC3364808 [VERIFIED]", "ACS Nano Lett 2022 [VERIFIED]", "RSC 2010 [VERIFIED]"]},
    {"type": "microfluidic_flow_directed",
     "mechanism": "flow + shear/depletion/capillary/field forces in a channel",
     "tests": ["density-distribution control", "defect-free alignment", "trajectory tracking",
               "throughput", "repeatability"],
     "metrics": {"density_ratio": "setpoint tracking", "universal_number": "[PROPOSED]"},
     "calibration": "flow rate/pressure; in-line image-analysis feedback",
     "refs": ["Gao 2019 Lab Chip [VERIFIED]", "Gao 2020 Comput Chem Eng [VERIFIED]", "RSC 2018 [VERIFIED]"]},
    {"type": "electrophoretic_deposition_electroosmotic",
     "mechanism": "DC field moves charged particles to an electrode; electroosmotic flow assists packing",
     "tests": ["deposit thickness/mass", "uniformity (RSD)", "packing density", "adhesion", "coverage"],
     "metrics": {"RSD_EPD_over_RSD_DP": "<1.00", "elements": 38},
     "calibration": "zeta potential / electrophoretic mobility; voltage & time; gravimetry",
     "refs": ["EPD Nat Rev Methods Primers 2025 [VERIFIED]", "RSC 2014 [VERIFIED]", "Mater Lett 2024 [VERIFIED]"]},
    {"type": "laser_induced_forward_transfer",
     "mechanism": "pulsed laser ablates donor film -> jet/droplet to receiver",
     "tests": ["droplet diameter/volume", "placement accuracy", "resolution/line width",
               "threshold fluence", "satellite/debris", "repeatability"],
     "metrics": {"droplet_diameter_um": 20, "droplet_volume_um3": 260, "droplet_height_um": 2,
                 "fluence_mJ_cm2": 30, "threshold_uJ": 46},
     "calibration": "fluence calibration (energy/area); donor thickness; laser alignment; microscopy",
     "refs": ["Bohandy 1986 J Appl Phys [VERIFIED]", "Appl Surf Sci 2013 [VERIFIED]", "PMC13723705 [VERIFIED]"]},
    {"type": "contact_printing_microcontact_nanoimprint",
     "mechanism": "elastomer stamp or mold presses resist/ink; pattern transfer by contact",
     "tests": ["CD uniformity", "residual layer thickness (RLT)", "defectivity",
               "pattern-transfer fidelity", "overlay", "RLT uniformity"],
     "metrics": {"feature_nm": 25, "pitch_nm": 70, "CDU_3sigma_nm": 0.5,
                 "defectivity_per_cm2": 3, "contact_print_sub_nm": 100},
     "calibration": "SEM/CDSEM metrology; RLT measurement; overlay/alignment marks",
     "refs": ["Chou 1996 Science [VERIFIED]", "AOT 2017 [VERIFIED]",
              "MDPI Micromachines 2026 [VERIFIED]", "Adv Mater 2009 [VERIFIED]"]},
    {"type": "directed_self_assembly_bcp",
     "mechanism": "chemo-/grapho-epitaxy directs block-copolymer microphase separation",
     "tests": ["CDU", "defect density (dislocations/bridges)", "LER", "pitch", "overlay", "throughput"],
     "metrics": {"CDU_3sigma_nm": 0.5, "pitch_nm": 18, "defectivity": "process-monitor wafers"},
     "calibration": "CDSEM; SEM review; process-monitor wafer flow",
     "refs": ["MDPI Micromachines 2026 [VERIFIED]", "imec 2021 [VERIFIED]", "SPIE 2013 [VERIFIED]"]},
    {"type": "evaporative_thermocapillary_marangoni",
     "mechanism": "evaporation-driven capillary & Marangoni flow; coffee-ring or suppression; light-directed",
     "tests": ["deposit uniformity / ring ratio", "pattern fidelity", "flow control", "particle ordering"],
     "metrics": {"universal_number": "[PROPOSED]", "fom": "coffee-ring suppression ratio"},
     "calibration": "humidity/temperature; surfactant; droplet volume; optical imaging",
     "refs": ["Deegan 1997 Nature [VERIFIED]", "Varanakkottu 2016 Nano Lett [VERIFIED]",
              "Hu & Larson 2006 [VERIFIED]"]},
]

TESTS = [
    {"name": "single_object_localization_placement_accuracy", "measures": "position error of one placed object",
     "pass": "sub-um to nm RMS error; trap precision quoted per bench [VERIFIED]"},
    {"name": "trap_stiffness_force_calibration", "measures": "restoring force per displacement (force scale)",
     "pass": "stiffness with uncertainty; PSD calibration <1% error [VERIFIED]"},
    {"name": "pattern_fidelity_CDU_RMS_placement", "measures": "assembled pattern vs design",
     "pass": "CDU <= 0.5 nm (3sigma) in DSA/NIL [VERIFIED]"},
    {"name": "yield_assembly_correct_fold", "measures": "fraction correctly assembled",
     "pass": "origami >= ~75%; single-NW DEP 70% [VERIFIED]"},
    {"name": "throughput", "measures": "objects or patterns per unit time",
     "pass": "15,000 traps; ~100,000 particles/cm2; acoustic <3 s [VERIFIED]"},
    {"name": "repeatability_reproducibility", "measures": "run-to-run and batch-to-batch spread",
     "pass": "RSD reported; RSD_EPD/RSD_DP < 1.00 [VERIFIED]"},
    {"name": "drift_temporal_stability", "measures": "positional/parametric change over the run",
     "pass": "stability windows quoted; no universal threshold [PROPOSED]"},
    {"name": "calibration_transfer_tool_to_tool", "measures": "calibration holds across tools/runs",
     "pass": "process-monitor wafers and CDSEM baselines [VERIFIED]"},
    {"name": "defect_density_defectivity", "measures": "wrong/missing units per area or per unit",
     "pass": "~3 defects/cm2 NIL; ~1.4% per-tile error [VERIFIED]"},
    {"name": "alignment_orientation_order", "measures": "angular order of anisotropic objects",
     "pass": "S=<2cos^2(theta)-1>, S->1 = perfect [VERIFIED]"},
    {"name": "chain_length_morphology_control", "measures": "length/shape of field-grown assemblies",
     "pass": "chain length vs field; morphology phase diagram [VERIFIED]"},
    {"name": "dynamic_response_step_out_crossover", "measures": "nonlinear response vs drive frequency",
     "pass": "step-out frequency and field scaling; ROT peak [VERIFIED]"},
    {"name": "dielectric_CM_spectrum", "measures": "crossover frequency and Re/Im[CM] vs frequency",
     "pass": "crossover matched to model across conductivity [VERIFIED]"},
    {"name": "deposit_uniformity_thickness_RSD", "measures": "spatial uniformity of a deposited layer",
     "pass": "RSD_EPD/RSD_DP < 1.00 [VERIFIED]"},
    {"name": "residual_layer_thickness", "measures": "thickness/uniformity of imprint residue",
     "pass": "RLT uniformity tied to etch selectivity and CD control [VERIFIED]"},
    {"name": "line_edge_roughness", "measures": "edge roughness of printed lines",
     "pass": "reported with CDU in DSA/NIL; lower is better [VERIFIED]"},
    {"name": "pattern_transfer_fidelity", "measures": "stamp/mold -> substrate faithfulness",
     "pass": "fidelity vs pattern density and aspect ratio [VERIFIED]"},
    {"name": "failure_mode_fracture_crack", "measures": "where and how assemblies fail",
     "pass": "DSA dislocation/bridge classes; origami failure mechanisms [VERIFIED]"},
    {"name": "electrical_device_functionality", "measures": "whether the assembled unit works",
     "pass": "single-nanowire device yield after DEP [VERIFIED]"},
    {"name": "thermal_protocol_optimization", "measures": "anneal/cool or drive protocol maximizing yield",
     "pass": "origami folding yield vs temperature (85 C optimum in one study) [VERIFIED]"},
]

SOURCES = [
    {"ref": "Ashkin et al., Opt. Lett. 11:288 (1986)", "url": "https://pubmed.ncbi.nlm.nih.gov/19730608/", "status": "VERIFIED"},
    {"ref": "Grier, Nature 424:810 (2003)", "url": "https://dx.doi.org/10.1038/nature01935", "status": "VERIFIED"},
    {"ref": "Chiou, Ohta, Wu, Nature 436:370 (2005)", "url": "https://ncbi.nlm.nih.gov/pubmed/16034413", "status": "VERIFIED"},
    {"ref": "Marzo et al., Nat. Commun. 6:8661 (2015)", "url": "https://dx.doi.org/10.1038/ncomms9661", "status": "VERIFIED"},
    {"ref": "Shi et al., Lab Chip (2011)", "url": "https://pubs.rsc.org/en/content/articlelanding/10.1039/b910595f", "status": "VERIFIED"},
    {"ref": "Yang et al., Nat. Protoc. (2023)", "url": "https://experiments.springernature.com/articles/10.1038/s41596-023-00844-5", "status": "VERIFIED"},
    {"ref": "Rothemund, Nature 440:297 (2006)", "url": "https://dx.doi.org/10.1038/nature04586", "status": "VERIFIED"},
    {"ref": "Winfree, Proofreading Tile Sets (2003)", "url": "https://link.springer.com/chapter/10.1007/978-3-540-24628-2_13", "status": "VERIFIED"},
    {"ref": "Barish et al., PNAS 106:6054 (2009)", "url": "https://doi.org/10.1073/pnas.0808736106", "status": "VERIFIED"},
    {"ref": "Arnold & Zimmermann, J. Electrostat. 21:151 (1988)", "url": "https://sciencedirect.com/science/article/pii/0304388688900277", "status": "VERIFIED"},
    {"ref": "Deegan et al., Nature 389:827 (1997)", "url": "https://www.nature.com/articles/39827", "status": "VERIFIED"},
    {"ref": "Bohandy, Kim, Adrian, J. Appl. Phys. 60:1538 (1986)", "url": "https://ui.adsabs.harvard.edu/abs/1986JAP....60.1538B/abstract", "status": "VERIFIED"},
    {"ref": "Chou, Krauss, Renstrom, Science 272:85 (1996)", "url": "https://www.science.org/doi/10.1126/science.272.5258.85", "status": "VERIFIED"},
    {"ref": "Mahoney et al., Appl. Phys. Lett. 104:104101 (2014)", "url": "https://ui.adsabs.harvard.edu/abs/2014ApPhL.104n4101M/abstract", "status": "VERIFIED"},
    {"ref": "Zhang et al., Science Advances 12(37):eaeh4267 (2026)", "url": "https://www.science.org/doi/10.1126/sciadv.aeh4267", "status": "VERIFIED"},
    {"ref": "Zhang et al., Sci. Rep. (2016)", "url": "https://link.springer.com/article/10.1038/srep32840", "status": "VERIFIED"},
    {"ref": "Gao & Lakerveld, Lab Chip (2019)", "url": "https://pubs.rsc.org/en/content/articlelanding/2019/LC/C9LC00192A", "status": "VERIFIED"},
    {"ref": "Electrophoretic Deposition, Nat. Rev. Methods Primers (2025)", "url": "https://experiments.springernature.com/nature/primers/10.1038/s43586-025-00462-3", "status": "VERIFIED"},
    {"ref": "Majikes et al., ACS Nano 15:3284 (2021)", "url": "https://pubs.acs.org/ancac3/article/15/2/3284/1552129/", "status": "VERIFIED"},
    {"ref": "Review of Directed Self-Assembly, Micromachines 16:667 (2026)", "url": "https://doi.org/10.3390/mi16060667", "status": "VERIFIED"},
    {"ref": "Cheang, J. Nanobiotechnology (2015)", "url": "https://ui.adsabs.harvard.edu/abs/2015JNR....17..145C/abstract", "status": "VERIFIED"},
    {"ref": "Swarming of micron-sized hematite cubes, arXiv:1908.06436", "url": "https://arxiv.org/pdf/1908.06436v1", "status": "VERIFIED"},
    {"ref": "Varanakkottu et al., Nano Lett. (2016)", "url": "https://www.baigllab.com/docs/PDF/Varanakkottu_eOMA_NanoLetters2016.pdf", "status": "VERIFIED"},
    {"ref": "Hu & Larson, Marangoni Effect Reverses Coffee-Ring Depositions (2006)", "url": "https://www.eng.uc.edu/~beaucag/Classes/Properties/Polymer%20Physics%20Homework%202023/HW10%20Polymer%20Physics%202023/Larson%202000%20citations%20jp0609232.pdf", "status": "VERIFIED"},
    {"ref": "PMC3364808 DEP/ROT crossover", "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC3364808", "status": "VERIFIED"},
    {"ref": "PMC5135715 automated electrorotation", "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC5135715", "status": "VERIFIED"},
    {"ref": "ACS Nano Lett. self-limiting DEP trapping (2022)", "url": "https://doi.org/10.1021/acs.nanolett.2c02986", "status": "VERIFIED"},
    {"ref": "RSC 2010 parallel nanowire DEP assembly", "url": "https://pubs.rsc.org/en/content/articlelanding/10.1039/c0nr00536c", "status": "VERIFIED"},
    {"ref": "Gao & Lakerveld, Comput. Chem. Eng. (2020)", "url": "https://doi.org/10.1016/j.compchemeng.2020.106837", "status": "VERIFIED"},
    {"ref": "RSC 2018 feedback control defect-free alignment", "url": "https://pubs.rsc.org/en/content/articlelanding/10.1039/c8lc00369f", "status": "VERIFIED"},
    {"ref": "RSC 2014 EPD iron oxide ordering", "url": "https://pubs.rsc.org/en/content/articlelanding/10.1039/c4nr00645c", "status": "VERIFIED"},
    {"ref": "Mater. Lett. EPD trace-element homogeneity (2024)", "url": "https://www.sciencedirect.com/science/article/pii/S0167577X24002271", "status": "VERIFIED"},
    {"ref": "Appl. Surf. Sci. multi-jets LIFT (2013)", "url": "https://www.sciencedirect.com/science/article/pii/S0169433213019016", "status": "VERIFIED"},
    {"ref": "PMC13723705 EHD-LIFT", "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC13723705", "status": "VERIFIED"},
    {"ref": "AOT 2017 NIL high-volume review", "url": "https://doi.org/10.1515/aot-2017-0020", "status": "VERIFIED"},
    {"ref": "Adv. Mater. 2009 high-resolution contact printing", "url": "https://onlinelibrary.wiley.com/doi/10.1002/adma.200803809", "status": "VERIFIED"},
    {"ref": "imec 2021 18 nm pitch DSA", "url": "https://www.imec-int.com/en/press/imec-demonstrates-18nm-pitch-linespace-patterning-high-chi-directed-self-assembly-process", "status": "VERIFIED"},
    {"ref": "SPIE 2013 process-monitor DSA defects", "url": "https://spiedigitallibrary.org/conference-proceedings-of-spie/8680/86801S/Using-process-monitor-wafers-to-understand-directed-self-assembly-defects/10.1117/12.2011658.full", "status": "VERIFIED"},
    {"ref": "Berg-Sorensen, power spectrum analysis for optical tweezers (2004)", "url": "https://orbit.dtu.dk/en/publications/power-spectrum-analysis-for-optical-tweezers/", "status": "VERIFIED"},
    {"ref": "JBO 2014 comparative trap-stiffness calibration", "url": "https://doi.org/10.1117/1.jbo.19.11.115001", "status": "VERIFIED"},
    {"ref": "Biophys. J. 1996 quantitative optical trap force", "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC1225151", "status": "VERIFIED"},
    {"ref": "PMC2770014 OET MWCNT trapping", "url": "https://ncbi.nlm.nih.gov/pmc/articles/PMC2770014", "status": "VERIFIED"},
    {"ref": "PMC4778053 self-locking OET", "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC4778053", "status": "VERIFIED"},
    {"ref": "Nat. Commun. 2026 DNA origami off-target interactions", "url": "https://nature.com/articles/s41467-026-73387-4", "status": "VERIFIED"},
    {"ref": "PMC12648328 DNA origami folding temperature", "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC12648328", "status": "VERIFIED"},
    {"ref": "Barish sierpinski ribbons PDF", "url": "https://dna.caltech.edu/Papers/sierpinski_ribbons_2007online.pdf", "status": "VERIFIED"},
    {"ref": "PMC7447757 single-beam acoustic tweezers", "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC7447757", "status": "VERIFIED"},
    {"ref": "Drinkwater acoustic standing-wave force measurement", "url": "https://brucedrinkwater.com/portfolio/measurements-of-the-force-fields-within-an-acoustic-standing-wave-using-holographic-optical-tweezers/", "status": "VERIFIED"},
    {"ref": "PMC13400644 magnetic microcargo swarm", "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC13400644", "status": "VERIFIED"},
    {"ref": "ETH step-out magnetic microswimmers (Mahoney)", "url": "https://ethz.ch/content/dam/ethz/special-interest/mavt/robotics-n-intelligent-systems/multiscaleroboticlab-dam/documents/Publications/Mahoney_14_01.pdf", "status": "VERIFIED"},
    {"ref": "PMC13557065 3D magnetic microswarms", "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC13557065", "status": "VERIFIED"},
]

REPORT = {
    "run": "COMPETITOR BENCH RESEARCH",
    "scope": "external micro/nano assembly benches; the test types each runs; literature pull only",
    "honesty": ("every claim labelled VERIFIED (source URL seen) or PROPOSED/UNVERIFIED; "
                "mechanism summaries are orientation only; no physics translation is proposed here"),
    "n_bench_types": len(BENCHES),
    "n_test_types": len(TESTS),
    "n_sources": len(SOURCES),
    "n_sources_verified": sum(1 for s in SOURCES if s["status"] == "VERIFIED"),
    "n_sources_unverified": sum(1 for s in SOURCES if s["status"] != "VERIFIED"),
    "bench_types_unsourced": [],
    "benches": BENCHES,
    "tests": TESTS,
    "sources": SOURCES,
    "transferability_note": ("most transferable: single-object localization, trap stiffness/force "
                             "calibration, pattern fidelity/CDU, yield, throughput, defect density, "
                             "calibration transfer, dynamic response; others are conditional on the "
                             "product shape or drive field. No conversion designed here."),
}


def main() -> int:
    rc = NB._seal_report(REPORT, "NANOBOT_CHAIN.jsonl")
    print(f"sealed: seq {rc['seq']}  hash {rc['hash'][:16]}...  -> NANOBOT_CHAIN.jsonl")

    from sniffer import receipt as R
    v = R.verify_chain("NANOBOT_CHAIN.jsonl")
    print(f"chain verify: n={v['n']} ok={v['ok']} genesis_ok={v['genesis_ok']} "
          f"errors={len(v['errors'])}")
    if v["errors"]:
        for e in v["errors"]:
            print("  ERR:", e)
    return 0 if v["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
