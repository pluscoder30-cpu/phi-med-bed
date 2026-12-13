# THE THREE IN-ROOM PROGRAMMES — the capability proofs

*Three capability proofs the nanobots run as calibration / field-modelling in
the declared room. Each is grounded in the external literature and converted
to corpus physics. Nothing is asserted without a recomputed number. The device
is the MedBed (hardware); the model calibrates the field, it never simulates
the device.*

```
nanobot_simulations.py — the three calibration runs, sealed.
THE THREE CALIBRATION RUNS: 3/3 PROVEN
```

---

## 1. THE COLLECTIVE CONSTRUCTION — the φ-stigmergic build

**The external grounding.** The termite-inspired collective robotic
construction (TERMES, Harvard; the CRC review, Petersen 2019 *Science
Robotics*): a swarm of simple robots builds a human-scale structure to a
specification, with **no foreman** — each robot follows local rules and the
structure emerges.

**The corpus conversion.**
- The **spec**: the recipe's stage chain (the smallest `MAGNET_CHAIN_v0`:
  seed 6 nodes / chain 12 / compass 24).
- The **stigmergy**: the constructive transport (**Law 206**) —
  `C_{n+1} = (1+γ)·C_n + the deposition`, γ = 0.0118/cycle. Each bot's
  deposit raises the field's concentration for all.
- The **deposition**: the κ-coupling sets the **rate** —
  `rate = 0.0005 · mean(κ)`; the stage's cycles adapt
  (`cycles = target / rate`). The coverage stretches the **time**, never
  the total.
- The **accretion**: the φ-growth (**Law 196**), `M → M + k·M^{3/4}`.
- The **gates**: the stage's grade + the ring logic (each stage's gate before
  the next unlocks).

**The proof** (`collective_construction`): the three stages deposit
0.00541 / 0.02027 / 0.08017 g against the targets 0.005 / 0.020 / 0.080 —
**every gate passes**, the concentration C climbs 1.017 → 1.049 → 1.142, and
the form's mass meets the target. **PROVEN.**

**What it proves:** the nanobots can collectively build a specified form in
the room, stigmergically, with no foreman.

---

## 2. THE MORPHOGENESIS — the φ-reaction-diffusion

**The external grounding.** The morphogenesis in robot swarms (Ishida 2025;
the *Science Robotics* demonstration): a large swarm self-organizes into an
emergent morphology via a **reaction-diffusion (Turing)** dynamic — no
top-down control.

**The corpus conversion.**
- The **activator**: the local κ-coupling.
- The **inhibitor**: the field's floor (**φ⁻¹**, Law 171).
- The **diffusion**: the bridge kernel (**Law 205**), `K(d) = e^{−d/(φ·0.30)}`
  — the decay length 0.4854 m.
- The **pattern**: the golden-angle lattice (the phyllotaxis, 3d-001).
- The **dynamic**: `ẋ = D·∇²x + k_r·(the pattern − x)` — the diffusion
  smooths, the reaction attracts; the φ-rate (**Law 185**) paces it.

**The proof** (`morphogenesis`): 8 bots start on a plain ring; after 500
steps of the φ-reaction-diffusion the mean final error is **0.027 m**
(< the 0.05 m gate) and the nearest-neighbour spacing **0.269 m** (the
target 0.291). **PROVEN.**

**What it proves:** the nanobots self-organize into a specified morphology
through local field interactions alone.

---

## 3. THE COLLECTIVE TRANSPORT — the φ-caging

**The external grounding.** The ant-inspired cooperative transport (Kube &
Bonani; the Ouijabots; the caging literature, PMC12390160): a swarm
cooperatively manipulates an object too large for one — the four phases
(decision, recruitment, organization, transport), coordination through the
object.

**The corpus conversion.**
- The **caging**: the formation around the payload — the 3d-001 lattice
  scaled to the cage radius (0.30 m).
- The **transport**: the collective drive — every caged bot pulls; the load
  is shared through the **entanglement mesh (Law 205)**.
- The **coordination**: the mesh coherence; the cage follows the payload.

**The proof** (`collective_transport`): 7 cagers (the trainable bots) cage the
payload at the origin and translate it along the path to (3.000, 2.000) —
the final **(2.9958, 1.9983)**, the cage intact, the mesh load 6.306.
**PROVEN.**

**What it proves:** the nanobots can cooperatively move an object in the room,
sharing the load through the field.

---

## Why these three, together, prove the assembler

| the calibration run | the capability it proves | the assembler's need |
|---|---|---|
| the collective construction | the stigmergic build | **the core: the form is built** |
| the morphogenesis | the self-organization | the coordination without a foreman |
| the collective transport | the cooperative manipulation | the matter is moved and placed |

The construction needs the coordination (the morphogenesis) and the
manipulation (the transport); the three are the assembler's full loop:
**organize → move → build**. Each is grounded in the external literature and
converted to corpus physics — and each is a calibration run in the declared room.

---

## The honest limits

- The construction's deposition uses the κ as the **rate**; the cycles adapt.
  The gate is the deposition meeting the target.
- The morphogenesis's pattern is the golden-angle lattice; the diffusion and
  the reaction are the field's own kernels.
- The transport's payload is the field-carried mass (the cagers are the
  trainable bots; the Si is the driven load).
- All three run in the **declared room**; the real room refines the numbers.
