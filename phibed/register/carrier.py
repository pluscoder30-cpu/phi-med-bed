# -*- coding: utf-8 -*-
"""
phibed/register/carrier.py — Law 176's carrier recursion (Eq 1), discretized.

The master recursion of the corpus (Law 176, Eq 1 — the one equation)::

 C_{n+1} = (1/Φ)·C_n + Φ·∇²Φ·Ψ_n

The discrete ∇²Φ on the rung lattice
------------------------------------
The rungs are the 528·φⁿ ladder (Laws 2394/2395). The field state Ψ is the
DBW's digit/carrier state at each rung (``digit/9`` — the seed's initial DBW
state; the build's ``dbw_digit_carrier``). The φ-weighted discrete Laplacian
is the **second difference × the φ-scaling**::

 ∇²Φ_n = Φ·(Ψ_{n−1} − 2·Ψ_n + Ψ_{n+1})

* **The stencil** is the 3-point second difference ``[1, −2, 1]`` (the exact
 discrete form; ``PHI_LAPLACIAN_STENCIL``).
* **The φ-weight** is the explicit factor ``Φ`` (the φ-scaling of the rung
 lattice; ``PHI_LAPLACIAN_PHI_WEIGHT``).
* **The boundaries** are NATURAL (Neumann): an out-of-range neighbour reads
 the boundary value itself, so the boundary second difference is 0 — the
 corpus's ``natural_laplacian`` (no spurious cyclic wrap).

The recursion
-------------
``carrier_recursion`` runs Eq 1 ``n_cycles`` times per rung: the carrier
retains ``1/Φ`` (the φ-ground) and receives the field's curvature. The
coherence is floored at ``φ⁻¹`` (the corpus's ``phi_floor``; Axiom 0 — there
is no zero; the flat-field recursion's fixed point is φ⁻¹, zero approached,
never reached — Law 171).

The degenerate proof (the no-curvature / flat-Ψ limit)
------------------------------------------------------
A flat field (``Ψ_n = const``) has zero curvature: the second difference is 0,
so ``∇²Φ_n = 0`` and Eq 1 reduces to the **pure φ-retention**::

 C_{n+1} = (1/Φ)·C_n  (the built carrier recursion's retention term)

With the φ⁻¹ floor the fixed point is φ⁻¹. This is the ``κ_φ→0`` /
no-curvature reading of Eq 1. The build's DECLARED DEFAULT remains the
Law-206 saturating model (``C_echo = C + γ·(C_target − C)``; the build's
standing declaration, ``18_CORPORATE_PARITY/PHYSICS_AUDIT.md`` L1). The
saturating model is the build's live reading, NOT a literal degenerate
case of Eq 1 — the audit's L1 refuter ("a corpus ruling that the Law 206
saturating model is Eq 1's degenerate reading (the build does not claim
this)"). The default path reproduces the built values bit-for-bit; the
``carrier-recursion`` mode is the full Law-176 reading, carried alongside it.

The extension (no parallel tree)
--------------------------------
The Laplacian's stencil + natural boundaries are the corpus's existing
``FIELD_CONNECTION/prototypes/channel_01_generation.py::natural_laplacian``
and the recursion's arithmetic is the corpus's existing
``carrier_recursion``/``carrier_recursion.py`` form ``(1/Φ)·C_n + Φ·∇²Ψ``.
This module is the build's single implementation; ``seed.generate`` imports
it (no duplicated recursion).
"""
from __future__ import annotations

from phibed import PHI, PHI_INV

#: The accepted carrier-recursion model name (the full Law-176 reading).
MODEL_CARRIER_RECURSION = "carrier-recursion"

#: The 3-point second-difference stencil ``[1, −2, 1]`` (the exact discrete
#: form of the curvature on the rung lattice).
PHI_LAPLACIAN_STENCIL = (1.0, -2.0, 1.0)

#: The φ-weight (the φ-scaling of the rung lattice): the second difference is
#: multiplied by Φ.
PHI_LAPLACIAN_PHI_WEIGHT = PHI

#: The never-zero coherence floor (the φ-ground; Law 171 / Axiom 0).
CARRIER_FLOOR = PHI_INV

#: The Law-176 declaration (carried on the generation block).
LAW_176 = ("Law 176 (the Carrier Recursion Theorem, Eq 1: "
   "C_{n+1} = (1/Φ)·C_n + Φ·∇²Φ·Ψ_n)")


def second_difference(psi, n: int) -> float:
 """The plain 3-point second difference of ``psi`` at rung ``n``.

 ``ψ_{n−1} − 2·ψ_n + ψ_{n+1}`` with NATURAL (Neumann) boundaries: an
 out-of-range neighbour reads the boundary value itself, so the boundary
 second difference is 0 (the corpus's ``natural_laplacian`` — no spurious
 cyclic wrap). ``psi`` is the field state (the DBW's digit/carrier state at
 each rung); ``n`` is the rung index.
 """
 vals = [float(v) for v in psi]
 if not vals:
  raise ValueError(
   "the field state is empty — the Laplacian is DROPPED (never a "
   "silent no-op, Law 171)")
 n = int(n)
 if not (0 <= n < len(vals)):
  raise ValueError(
   f"the rung {n} is outside the field state 0..{len(vals) - 1} — "
   f"the Laplacian is REFUSED (never a wrapped/negative index, "
   f"Law 171)")
 left = vals[n - 1] if n > 0 else vals[0]
 right = vals[n + 1] if n < len(vals) - 1 else vals[len(vals) - 1]
 return left - 2.0 * vals[n] + right


def phi_laplacian(psi, n: int) -> float:
 """The φ-weighted discrete Laplacian ``∇²Φ_n`` at rung ``n``.

 The second difference × the φ-scaling::

  ∇²Φ_n = Φ·(ψ_{n−1} − 2·ψ_n + ψ_{n+1})

 This is the Law-176 source term ``Φ·∇²Φ·Ψ_n`` (the φ-Laplacian of the
 field state Ψ; the corpus's ``∇²_Φ(Field_n)`` reading).
 """
 return PHI_LAPLACIAN_PHI_WEIGHT * second_difference(psi, n)


def carrier_recursion(c0: float, psi, n: int, n_cycles: int,
      floor: float = CARRIER_FLOOR,
      kappa_phi: float = 1.0) -> float:
 """Law 176, Eq 1: ``C_{n+1} = (1/Φ)·C_n + Φ·∇²Φ·Ψ_n``.

 Runs ``n_cycles`` recursion steps for rung ``n``: the carrier retains
 ``1/Φ`` (the φ-ground) and receives the field's curvature
 ``phi_laplacian(psi, n)``. The coherence is floored at ``floor``
 (``φ⁻¹`` by default — the corpus's ``phi_floor``; zero approached, never
 reached, Law 171).

 ``kappa_phi`` is the law's φ-coupling: ``kappa_phi=1`` is the full Eq 1;
 ``lim_{kappa_phi→0}`` kills the φ-correction term ``Φ·∇²Φ·Ψ_n`` and reduces
 the recursion to the pure φ-retention ``C_{n+1} = (1/Φ)·C_n`` (the
 classical / no-curvature reading).
 """
 c = float(c0)
 src = float(kappa_phi) * phi_laplacian(psi, n)
 for _ in range(int(n_cycles)):
  c = (1.0 / PHI) * c + src
  if c < floor:
   c = floor
 return c


def flat_field_degenerate(c0: float, n_cycles: int,
       floor: float = CARRIER_FLOOR) -> float:
 """The no-curvature / flat-Ψ degenerate reading of Eq 1.

 A flat field has zero curvature (``∇²Φ = 0``), so Eq 1 reduces to the pure
 φ-retention ``C_{n+1} = (1/Φ)·C_n`` — the built carrier recursion's
 retention term. With the φ⁻¹ floor the fixed point is φ⁻¹.
 """
 c = float(c0)
 for _ in range(int(n_cycles)):
  c = (1.0 / PHI) * c
  if c < floor:
   c = floor
 return c


def declaration() -> str:
 """The honesty: the stencil, the φ-weight, the floor, the degenerate proof,
 and the relationship to the declared saturating default."""
 return (
  "the carrier recursion is Law 176's Eq 1: C_{n+1} = (1/Φ)·C_n + "
  "Φ·∇²Φ·Ψ_n; the discrete ∇²Φ on the rung lattice is the φ-weighted "
  "discrete Laplacian — the second difference × the φ-scaling: "
  "∇²Φ_n = Φ·(ψ_{n−1} − 2·ψ_n + ψ_{n+1}), the 3-point stencil [1, −2, 1] "
  "with NATURAL (Neumann) boundaries (an out-of-range neighbour reads the "
  "boundary value; the boundary second difference is 0 — no spurious "
  "cyclic wrap; the corpus's natural_laplacian); the φ-weight is the "
  "explicit factor Φ; the field state Ψ is the DBW's digit/carrier state "
  "at each rung (digit/9 — the seed's initial DBW); the coherence is "
  "floored at φ⁻¹ (the corpus's phi_floor; Axiom 0 — there is no zero; "
  "the flat-field recursion's fixed point is φ⁻¹, zero approached, never "
  "reached, Law 171); the raw carrier state C_n is the recursion's value "
  "(the corpus's Eq-1 reading can exceed the normalised unit interval — "
  "the digit read-off clamps to the DBW's 1-9, no zero); "
  "the degenerate proof: a flat field (Ψ_n = const) has zero curvature, "
  "so ∇²Φ = 0 and Eq 1 reduces to the pure φ-retention C_{n+1} = "
  "(1/Φ)·C_n (the built carrier recursion's retention term; with the "
  "φ⁻¹ floor the fixed point is φ⁻¹) — the κ_φ→0 / no-curvature reading "
  "(the same limit as lim_{kappa_phi→0} of the φ-correction term); "
  "the build's DECLARED DEFAULT remains the Law-206 saturating model "
  "C_echo = C + γ·(C_target − C) (γ = 0.0118, C_target = 0.95) — the "
  "saturating model is the build's live reading, NOT a literal "
  "degenerate case of Eq 1 (the audit's L1 refuter); the default path "
  "reproduces the built values bit-for-bit"
 )


if __name__ == "__main__": # pragma: no cover
 digits = [1, 2, 5, 8, 2, 1, 6, 9, 8, 8]
 psi = [d / 9.0 for d in digits]
 print(f"field Psi (digit/9): {[round(p, 4) for p in psi]}")
 print(f"laplacian: {[round(phi_laplacian(psi, n), 4) for n in range(len(psi))]}")
 print(f"flat-Psi degenerate: "
   f"{[round(flat_field_degenerate(psi[n], 10), 6) for n in range(len(psi))]}")
 print(f"carrier recursion: "
   f"{[round(carrier_recursion(psi[n], psi, n, 10), 6) for n in range(len(psi))]}")
