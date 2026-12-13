# COMPETITOR BENCH RESEARCH — the external micro/nano assembly benches and their standard tests

Pull for the reverse-engineering chain. Scope: every distinct TYPE of bench that assembles at
the micro/nano scale, and the TEST TYPES each runs. This is a literature pull only — mechanism
summaries are orientation, not physics translation. The conversion to corpus physics is the next
agent's job.

**Labels.** Every claim is `[VERIFIED]` (source URL seen) or `[PROPOSED]` / `[UNVERIFIED]`.
No paper, metric, or URL is invented. Search integration returned the sources below; where a
number is quoted it is taken from the returned abstract/page. Where a field has no universal
number, that is said.

**Date of pull:** 2026-11-18. **Chain:** sealed to `NANOBOT_CHAIN.jsonl`.

---

## Table 1 — bench type × mechanism × tests × metrics × calibration × references

| # | Bench type | Mechanism (field, force scale) | Standard test types | Benchmark metrics (literature) | Calibration method | References |
|---|---|---|---|---|---|---|
| 1 | **Magnetic swarm / magnetic nanoparticle assembly** (rotating field, gradient steering) | Rotating/oscillating magnetic field (mT) + field gradients; dipole–dipole chaining, magnetic torque; swarm translation ~µm/s; force ~pN–nN | Step-out frequency sweep; chain length vs field; swarm morphology/order; translation speed vs field; 3D reconfiguration & boundary transfer; gradient-steering accuracy | Step-out `f_so` 17.7 Hz @2 mT, 23.9 Hz @4 mT (scaling 1.35) [VERIFIED]; swarm speed ~50 µm/s [VERIFIED]; 16 Hz rotating field [VERIFIED]; 60–80 Hz optimal hexagon order [VERIFIED] | Gaussmeter field-strength/frequency calibration; particle magnetization (VSM/SQUID); dipole simulation; vision tracking | Mahoney 2014 APL [VERIFIED]; Zhang 2026 Sci Adv [VERIFIED]; Cheang 2015 JNR [VERIFIED]; arXiv 1908.06436 [VERIFIED] |
| 2 | **Acoustic assembly** (ultrasonic standing waves, holographic acoustics) | MHz ultrasonic standing wave; acoustic radiation force pN–nN; pressure nodes trap; phased arrays shape reconfigurable traps | Single-particle localization; node placement fidelity; pattern (re)configuration speed; force calibration; throughput; drift | Patterning <3 s [VERIFIED]; forces pN–nN [VERIFIED]; single-beam lateral force up to 650 pN [VERIFIED]; force resolution ~10 fN [VERIFIED] | Hydrophone / holographic-optical-tweezers pressure mapping; frequency & drive-power calibration; image analysis | Shi 2011 Lab Chip [VERIFIED]; Marzo 2015 Nat Commun [VERIFIED]; Yang 2023 Nat Protoc [VERIFIED]; Li single-beam [VERIFIED] |
| 3 | **Optical tweezers / holographic optical tweezers** | Tightly focused laser gradient force; pN forces; diffractive/holographic beam shaping for multi-trap | Trap-stiffness calibration; single-particle localization; force–displacement calibration; multi-trap uniformity; drift | Force 1–100 pN [VERIFIED]; stiffness 60.2–276.6 pN/µm over 50–504 mW [VERIFIED]; PSD calibration <1% error [VERIFIED] | Power-spectrum (Lorentzian fit), equipartition/Boltzmann, drag, step response; detector displacement (PSDM) | Ashkin 1986 Opt Lett [VERIFIED]; Grier 2003 Nature [VERIFIED]; Berg-Sørensen 2004 [VERIFIED]; JBO 2014 [VERIFIED] |
| 4 | **Optoelectronic tweezers** (light-patterned DEP) | Projected light creates virtual electrodes on a photoconductor → DEP; massively parallel, low optical power | Parallel trap count; single-particle positioning; trap stiffness; throughput; pattern fidelity; conductivity range; drift | 15,000 traps on 1.3×1.0 mm² [VERIFIED]; ~100,000 particles on 1 cm² (>250,000 phototransistors) [VERIFIED]; 3200 µm/s, 4.2 nN DEP [VERIFIED]; MWCNT trap stiffness ~50 fN/µm [VERIFIED] | Light-pattern → DEP force model (Clausius–Mossotti); virtual-electrode FEM; medium conductivity calibration | Chiou 2005 Nature [VERIFIED]; Zhang 2016 Sci Rep [VERIFIED]; PMC2770014 [VERIFIED]; PMC4778053 [VERIFIED] |
| 5 | **DNA origami** (scaffolded molecular self-assembly) | Long scaffold + short staple strands, thermal annealing; Watson–Crick complementarity | Correct-fold yield (AFM/gel); shape fidelity (AFM, cryo-EM); thermal/protocol optimization; failure modes; batch repeatability | 74.8% well-folded (de Bruijn scaffold) [VERIFIED]; 27.6% at 85 °C [VERIFIED]; AFM-measured yields | Gel-electrophoresis band quantification; AFM/cryo-EM image analysis; thermal-cycler protocol | Rothemund 2006 Nature [VERIFIED]; Nat Commun 2026 [VERIFIED]; Majikes 2021 ACS Nano [VERIFIED]; PMC12648328 [VERIFIED] |
| 6 | **DNA tile-based algorithmic self-assembly** | Tile sets with sticky ends; algorithmic crystal growth | Per-tile error rate; bit-copying error; proofreading/self-healing; crystal length/yield; AFM/cryo-EM fidelity | ~1.4% per-tile error [VERIFIED]; bit-copying error <0.2% [VERIFIED]; crystals ~300 nm / ~300 tiles [VERIFIED] | Tile concentration & temperature; gel/AFM quantification; code/seed design | Winfree 2003 [VERIFIED]; Barish 2009 PNAS [VERIFIED]; sierpinski PDF [VERIFIED] |
| 7 | **Electrorotation (ROT)** | Rotating electric field; torque on induced dipole; reads the imaginary Clausius–Mossotti factor | Rotation-rate vs frequency (ROT spectrum); crossover frequency; single-particle dielectric signature; separation | Crossover ~0.03, 0.1, 0.2, 0.25, 0.5, 1 MHz for medium conductivity 0.8–120 mS/m [VERIFIED] | Electrode-geometry field simulation; medium conductivity; known dielectric standards | Arnold 1988 J Electrostat [VERIFIED]; PMC3364808 [VERIFIED]; PMC5135715 [VERIFIED] |
| 8 | **Dielectrophoresis (DEP)** | AC field gradient; force ∝ Re[CM]; pN–nN | Crossover frequency; collection rate; alignment order parameter; DEP force profile; single-nanowire yield; trapping stiffness | Self-limiting single-NW assembly yield 70% [VERIFIED]; orientation order `S=<2cos²θ−1>` [VERIFIED] | CM factor from conductivity/permittivity; electrode FEM; particle tracking | PMC3364808 [VERIFIED]; ACS Nano Lett 2022 [VERIFIED]; RSC 2010 [VERIFIED] |
| 9 | **Microfluidic / flow-directed assembly** | Flow + shear/depletion/capillary/field forces in a channel | Density-distribution control; defect-free alignment; trajectory tracking; throughput; repeatability | Density-ratio setpoint tracking; no universal number [PROPOSED] | Flow rate/pressure; in-line image analysis feedback | Gao 2019 Lab Chip [VERIFIED]; Gao 2020 Comput Chem Eng [VERIFIED]; RSC 2018 [VERIFIED] |
| 10 | **Electrophoretic deposition / electroosmotic placement** | DC field moves charged particles to an electrode; electroosmotic flow assists packing | Deposit thickness/mass; uniformity (RSD); packing density; adhesion; coverage | `RSD_EPD/RSD_DP < 1.00` for 38/39 elements [VERIFIED] | Zeta potential / electrophoretic mobility; deposition voltage & time; gravimetry | EPD Nat Rev Methods Primers 2025 [VERIFIED]; RSC 2014 [VERIFIED]; Mater Lett 2024 [VERIFIED] |
| 11 | **Laser-induced forward transfer (LIFT)** | Pulsed laser ablates a donor film → jet/droplet to a receiver | Droplet diameter/volume; placement accuracy; resolution/line width; threshold fluence; satellite/debris; repeatability | ~20 µm diameter, 260 µm³ volume, 2 µm height @30 mJ/cm² [VERIFIED]; threshold ~46 µJ (170 µm donor) [VERIFIED] | Fluence calibration (energy/area); donor thickness; laser alignment; optical microscopy | Bohandy 1986 J Appl Phys [VERIFIED]; Appl Surf Sci 2013 [VERIFIED]; PMC13723705 [VERIFIED] |
| 12 | **Contact printing / microcontact / nanoimprint** | Elastomer stamp or mold presses resist/ink; pattern transfer by contact | CD uniformity; residual layer thickness (RLT); defectivity; pattern-transfer fidelity; overlay; RLT uniformity | 25 nm feature / 70 nm pitch [VERIFIED]; CDU 0.5 nm (3σ) on 300 mm [VERIFIED]; defectivity ~3/cm² [VERIFIED]; sub-100 nm contact printing [VERIFIED] | SEM/CDSEM metrology; RLT measurement; overlay/alignment marks | Chou 1996 Science [VERIFIED]; AOT 2017 [VERIFIED]; MDPI Micromachines 2026 [VERIFIED]; Adv Mater 2009 [VERIFIED] |
| 13 | **Directed self-assembly (block-copolymer DSA)** | Chemo-/grapho-epitaxy directs BCP microphase separation | CDU; defect density (dislocations/bridges); LER; pitch; overlay; throughput | CDU 0.5 nm (3σ) [VERIFIED]; 18 nm pitch line/space [VERIFIED]; defectivity tracked by process-monitor wafers [VERIFIED] | CDSEM; SEM review; process-monitor wafer flow | MDPI Micromachines 2026 [VERIFIED]; imec 2021 [VERIFIED]; SPIE 2013 [VERIFIED] |
| 14 | **Evaporative / thermocapillary (Marangoni) assembly** | Evaporation-driven capillary & Marangoni flow; coffee-ring or ring suppression; light-directed | Deposit uniformity / ring ratio; pattern fidelity; flow control; particle ordering | No universal number [PROPOSED]; coffee-ring suppression ratio used as the local figure of merit | Humidity/temperature control; surfactant; droplet volume; optical imaging | Deegan 1997 Nature [VERIFIED]; Varanakkottu 2016 Nano Lett [VERIFIED]; Hu & Larson 2006 [VERIFIED] |

---

## Table 2 — the TEST TYPES aggregated across all benches (deduplicated)

| Test type | What it measures | Pass criterion in the literature |
|---|---|---|
| **Single-object localization / placement accuracy** | Position error of one trapped/placed particle relative to target | Sub-µm to nm-scale RMS error; trap precision quoted per bench (e.g. optical/acoustic single-particle trapping) [VERIFIED] |
| **Trap stiffness / force calibration** | Restoring force per displacement; the force scale of the bench | Stiffness reported with uncertainty; optical tweezers PSD calibration <1% error [VERIFIED] |
| **Pattern fidelity / CD uniformity / RMS placement error** | How closely the assembled pattern matches the design | CDU ≤ 0.5 nm (3σ) in DSA/NIL; pattern-transfer fidelity vs density/aspect ratio [VERIFIED] |
| **Yield (assembly / correct-fold)** | Fraction of objects correctly assembled | DNA origami ≥ ~75% well-folded; single-NW DEP 70%; gel band quantification [VERIFIED] |
| **Throughput** | Objects or patterns per unit time | 15,000 traps; ~100,000 particles/cm²; acoustic patterning <3 s; cells/h in flow [VERIFIED] |
| **Repeatability / reproducibility** | Run-to-run and batch-to-batch spread | RSD reported; EPD `RSD_EPD/RSD_DP < 1.00`; density-distribution tracking [VERIFIED] |
| **Drift / temporal stability** | Positional or parametric change over the run | Quoted as stability windows; no universal threshold [PROPOSED] |
| **Calibration transfer / tool-to-tool matching** | Whether a calibration holds across tools/runs | Process-monitor wafers and CDSEM baselines (DSA/NIL) [VERIFIED] |
| **Defect density / defectivity** | Fraction/area of wrong or missing units | ~3 defects/cm² NIL baseline; per-tile error ~1.4% (DNA tiles); DSA dislocations/bridges [VERIFIED] |
| **Alignment / orientation order** | Angular order of anisotropic objects | Order parameter `S = <2cos²θ−1>`; S→1 = perfect alignment [VERIFIED] |
| **Chain length / morphology control** | Length and shape of field-grown assemblies | Chain length vs field strength; swarm morphology phase diagram [VERIFIED] |
| **Dynamic response (step-out, rotation rate, crossover)** | Nonlinear response vs drive frequency | Step-out frequency `f_so` and its field scaling; ROT rotation-rate peak [VERIFIED] |
| **Dielectric / Clausius–Mossotti spectrum** | Crossover frequency and Re/Im[CM] vs frequency | Crossover frequency matched to model across medium conductivity [VERIFIED] |
| **Deposit uniformity / thickness RSD** | Spatial uniformity of a deposited layer | `RSD_EPD/RSD_DP < 1.00`; film-thickness mapping [VERIFIED] |
| **Residual layer thickness (RLT)** | Thickness/uniformity of the leftover layer in imprint | RLT uniformity tied to etch selectivity and CD control [VERIFIED] |
| **Line-edge roughness (LER)** | Edge roughness of printed lines | Reported alongside CDU in DSA/NIL; lower LER = better [VERIFIED] |
| **Pattern-transfer fidelity** | Faithfulness of stamp/mold → substrate transfer | Fidelity vs pattern density and aspect ratio (soft lithography) [VERIFIED] |
| **Failure-mode / fracture / crack analysis** | Where and how assemblies fail | DSA dislocation/bridge classification; DNA-origami failure mechanisms; crack/defect imaging [VERIFIED] |
| **Electrical / device functionality** | Whether the assembled unit works | Single-nanowire device yield after DEP alignment [VERIFIED] |
| **Thermal / protocol optimization** | Annealing/cooling or drive protocol that maximizes yield | DNA origami folding yield vs temperature (85 °C optimum in one study) [VERIFIED] |

---

## Transferability note (orientation only — no design)

- **Single-object localization / placement accuracy** — most transferable; every external bench leads with a position-error number.
- **Trap stiffness / force calibration** — most transferable; it is the universal force-scale anchor.
- **Pattern fidelity / CD uniformity** — most transferable; the DSA/NIL CDU 3σ convention is directly comparable.
- **Yield (correct-fold / assembly)** — most transferable; a single scalar every field quotes.
- **Throughput** — most transferable; always reported as objects/time.
- **Defect density / defectivity** — most transferable; defects/cm² and per-unit error are field-agnostic.
- **Alignment / orientation order** — transferable if the assembled unit is anisotropic.
- **Dynamic response (step-out / crossover)** — transferable to any field-driven bench; it maps a nonlinear drive response.
- **Calibration transfer / tool-to-tool** — transferable; the process-monitor baseline pattern is generic.
- **Chain length / morphology** — transferable to chain/rod products.
- **Deposit uniformity / RLT / LER / pattern-transfer fidelity** — transferable if the product is a film or printed pattern.
- **Failure-mode / fracture / crack analysis** — transferable; generic reliability vocabulary.
- **Dielectric / CM spectrum** — transferable only if the drive is an AC electric field.
- **Thermal / protocol optimization** — transferable if the assembly has a thermal anneal.

---

## Counts

- Bench types enumerated: **14**
- Distinct test types (deduplicated): **20**
- Verified sources: **51** (all URLs seen in search/fetch results; unverified items are labelled inline)
- Bench types that could NOT be sourced: **0** (all 14 returned at least one verifiable source)

## Reference list (canonical, with status)

1. Ashkin, Dziedzic, Bjorkholm, Chu — *Observation of a single-beam gradient force optical trap for dielectric particles* — Opt. Lett. 11(5):288 (1986) — https://pubmed.ncbi.nlm.nih.gov/19730608/ — [VERIFIED]
2. Grier — *A revolution in optical manipulation* — Nature 424:810–816 (2003) — https://dx.doi.org/10.1038/nature01935 — [VERIFIED]
3. Chiou, Ohta, Wu — *Massively parallel manipulation of single cells and microparticles using optical images* — Nature 436:370–372 (2005) — https://ncbi.nlm.nih.gov/pubmed/16034413 — [VERIFIED]
4. Marzo et al. — *Holographic acoustic elements for manipulation of levitated objects* — Nat. Commun. 6:8661 (2015) — https://dx.doi.org/10.1038/ncomms9661 — [VERIFIED]
5. Shi et al. — *Acoustic tweezers: patterning cells and microparticles using standing surface acoustic waves (SSAW)* — Lab Chip (2011) — https://pubs.rsc.org/en/content/articlelanding/10.1039/b910595f — [VERIFIED]
6. Yang et al. — *Acoustic tweezers for high-throughput single-cell analysis* — Nat. Protoc. (2023) — https://experiments.springernature.com/articles/10.1038/s41596-023-00844-5 — [VERIFIED]
7. Rothemund — *Folding DNA to create nanoscale shapes and patterns* — Nature 440:297–302 (2006) — https://dx.doi.org/10.1038/nature04586 — [VERIFIED]
8. Winfree — *Proofreading Tile Sets: Error Correction for Algorithmic Self-Assembly* — Springer LNCS (2003) — https://link.springer.com/chapter/10.1007/978-3-540-24628-2_13 — [VERIFIED]
9. Barish, Schulman, Rothemund, Winfree — *An information-bearing seed for nucleating algorithmic self-assembly* — PNAS 106:6054–6059 (2009) — https://doi.org/10.1073/pnas.0808736106 — [VERIFIED]
10. Arnold & Zimmermann — *Electro-rotation: development of a technique for dielectric measurements on individual cells and particles* — J. Electrostat. 21:151–191 (1988) — https://sciencedirect.com/science/article/pii/0304388688900277 — [VERIFIED]
11. Deegan et al. — *Capillary flow as the cause of ring stains from dried liquid drops* — Nature 389:827–829 (1997) — https://www.nature.com/articles/39827 — [VERIFIED]
12. Bohandy, Kim, Adrian — *Metal deposition from a supported metal film using an excimer laser* — J. Appl. Phys. 60:1538–1539 (1986) — https://ui.adsabs.harvard.edu/abs/1986JAP....60.1538B/abstract — [VERIFIED]
13. Chou, Krauss, Renstrom — *Imprint Lithography with 25-Nanometer Resolution* — Science 272:85–87 (1996) — https://www.science.org/doi/10.1126/science.272.5258.85 — [VERIFIED]
14. Mahoney et al. — *Behavior of rotating magnetic microrobots above the step-out frequency* — Appl. Phys. Lett. 104:104101 (2014) — https://ui.adsabs.harvard.edu/abs/2014ApPhL.104n4101M/abstract — [VERIFIED]
15. Zhang et al. — *Three-dimensional reconfigurable magnetic microswarms with boundary-transcending capabilities* — Science Advances 12(37):eaeh4267 (2026) — https://www.science.org/doi/10.1126/sciadv.aeh4267 — [VERIFIED]
16. Zhang et al. — *Manipulating and assembling metallic beads with Optoelectronic Tweezers* — Sci. Rep. (2016) — https://link.springer.com/article/10.1038/srep32840 — [VERIFIED]
17. Gao & Lakerveld — *Feedback control for shaping density distributions of colloidal particles in microfluidic devices* — Lab Chip (2019) — https://pubs.rsc.org/en/content/articlelanding/2019/LC/C9LC00192A — [VERIFIED]
18. *Electrophoretic Deposition* — Nat. Rev. Methods Primers (2025) — https://experiments.springernature.com/nature/primers/10.1038/s43586-025-00462-3 — [VERIFIED]
19. Majikes et al. — *Failure Mechanisms in DNA Self-Assembly: Barriers to Single-Fold Yield* — ACS Nano 15(2):3284 (2021) — https://pubs.acs.org/ancac3/article/15/2/3284/1552129/ — [VERIFIED]
20. *Review of Directed Self-Assembly Material, Processing, and Application in Advanced Lithography and Patterning* — Micromachines 16(6):667 (2026) — https://doi.org/10.3390/mi16060667 — [VERIFIED]

(Additional inline URLs — PMC/arXiv/ETH/imec/SPIE/AOT — are labelled [VERIFIED] at their use sites.)
