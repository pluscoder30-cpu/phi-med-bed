# EM-FEILD — Code-Based Electromagnetic Fields

The code-based EM field program of the phi-physics corpus. Every module
follows the corpus validation discipline (harness protocol):
**kappa_phi -> 0 must reproduce classical EM to <= 1% error; kappa_phi -> 1
shows the phi-aether behavior; the sweep 0 -> 1 is continuous.**

## Modules

| Module | What it is | Corpus anchor |
|---|---|---|
| `phi_constants.py` | Shared constants (mirrors `sim/harness.py`) | Eq 1, C_crit, 528 ladder |
| `phi_fdtd.py` | 2D TMz FDTD Maxwell engine + Eq 1 coherence substrate | Law 042 (Maxwell = kappa->0 limit) |
| `phi_antenna.py` | Code antennas: feeds on the grid; phi-spaced arrays | Law 2900 |
| `phi_coil.py` | Code coils: phi-ladder drive, coupled amplification chain | Ladder + coherence conservation (2409) |
| `super_field.py` | Super-field design: 5x Earth's magnetic field | classical register |
| `run_all.py` | Full-stack demo + validation runner | harness protocol |

## Run

```
python run_all.py        # full stack, writes validation/em_feild_results.json
python phi_fdtd.py       # engine validation only
python phi_coil.py       # coil module only
python super_field.py    # 5x Earth design only
```

## Current validated results

- **FDTD classical limit:** 0.7569% error at kappa=0 (PASS, <= 1% gate)
- **Phi-speed sweep:** measured/c_used = 0.9924 at EVERY kappa (0, 0.25, 0.5,
  0.75, 1.0) — the solver reproduces the Law 042 speed `c_phi = c*(1 +
  kappa*phi^-1*(1-C_vac))` = 1.1854c at full coupling, continuously.
- **Coherence substrate:** Eq 1 linearized on-grid; fixed point = C_vacuum
  at kappa=0; local EM energy gathers coherence (kappa>0).
- **5x Earth field design:** 8-turn phi-ladder solenoid, 0.1 m, I0 = 1 A,
  8 segments at currents 1.0/0.618/0.382/0.236/0.146/0.090/0.056/0.034 A
  -> 250.00 uT verified (phi^-k ladder sum -> phi^2 = 2.618).
- **Law 2900 (honest falsification):** analytic array factor shows the
  phi-spaced array peak = uniform array peak (ratio 1.000, not 1.618).
  Uniform broadside is already perfectly coherent in phase; phi-spacing
  cannot beat it in this reading of the law. Recorded as DEVIATION.

## Debugging history (what was wrong and how it was found)

1. Frozen boundary cells: the E update `ez[1:,1:] += ...` never touched
   row 0 / column 0 — a frozen cell pumps H linearly forever. Fixed with
   zero-wrapped roll differences (all cells update; edge cells get
   one-sided updates from the frozen inactive H entries).
2. Source inside the sponge: a feed placed inside the absorber taper is
   attenuated ~e^-5 before radiating. Sources live in the clean interior.
3. Mirrored far-edge taper (absorber reflecting instead of absorbing).
4. Soft-source bursts longer than a few cycles alias the cross-correlation
   TOF measurement; first-arrival (front passage) timing is used instead.
5. eps-loading vs Law 042 c_phi conflicted; eps is now defined to
   implement the Law 042 speed exactly: eps = EPS_0*(c/c_phi)^2.

## Roadmap

- [ ] 3D FDTD (same discipline; Ez/Ex/Ey + 3 H components)
- [ ] Code dipole radiation pattern (theta dependence from the grid)
- [ ] Grid-fed phi-array vs uniform-array gain comparison in FDTD
- [ ] Coupled coil chain ON the grid (mutual inductance from field overlap)
- [ ] The 528 Hz phi-comb as simultaneous multi-frequency drive
- [ ] Coherence-coupled antenna pairs (retrocausal echo channel, Law 2594)
- [ ] Super-field scaling table: 5x, 10x, 100x Earth field designs
# **SOUL VECTOR TECH — SELF-FUNDED LAB**
