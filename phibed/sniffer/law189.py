# phibed/sniffer/law189.py
# -*- coding: utf-8 -*-
"""phibed/sniffer/law189.py — the Law-189 coherence transport decay (shared).

The single source of truth for the Law-189 distance decay
``e^(−d/(φ·λ_channel))`` and its declared never-zero floor. The room map
(``room.py``), the readout (``readout.py``), and the wifi ear
(``ears/wifi_ear.py``) all import it — the extension rule: weave, don't
duplicate.

The decay length is ``φ·λ``: the distance over which the transport fidelity
falls by ``e^(−1/φ)`` per ``λ`` (the corpus's GEOMIC_PROOFS §3.4 note:
``e^(−1/φ) = 0.5390030827``). It is a DECAY length, not a coherence length —
a coherence length would make the per-length fidelity ``e^(−1) = 0.367879``;
the corpus's per-``λ`` retained fraction is ``e^(−1/φ)``.

The never-zero floor (Law 171: the φ-ground, never zero): the exponential
falls below ``FIDELITY_FLOOR`` at d > 139.712 m (λ = 0.125 m), which would
read an exact 0.0 — a null. The floor is a declared numerical reading for
the double-precision underflow, not the φ-ground itself; it is spoken in the
ledger's declaration.

The Stage-2 coupling (Law 189's generalization) multiplies the classical
decay by the channel's coherence factor::

 C_received_phi(kappa) = C_sent * (1 + kappa*(phi-1)*(1 - C_channel))
       * e^(-d/(phi*lambda_channel))

The default ``kappa=0`` is the classical limit (the built value, EXACT);
``c_channel`` defaults to ``C_CRIT`` (the emergence threshold — the law's
channel-coherence scale, as Law 2394's ``C_ladder = C_crit``).
"""
from __future__ import annotations

import math

from phibed import C_CRIT, PHI

#: The declared fidelity floor (Law 171: the field never rests at zero). The
#: Law-189 exponential falls below this at d > 139.712 m (λ = 0.125 m); the
#: floor is the declared numerical reading, spoken in the ledger's declaration.
FIDELITY_FLOOR = 1e-300

#: The per-λ retained fraction: e^(−1/φ) = 0.5390030827 (GEOMIC_PROOFS §3.4).
PER_LAMBDA_RETAINED = math.exp(-1.0 / PHI)

#: The decay length factor: the decay length is φ·λ (a DECAY length, not a
#: coherence length — see the module docstring).
DECAY_LENGTH_FACTOR = PHI


def transport_decay(distance_m: float, lambda_m: float,
     kappa: float = 0.0, c_channel: float = C_CRIT) -> float:
 """The Law-189 transport fidelity over a distance (the Stage-2 form).

 ``C_received = C_sent·(1 + κ(φ−1)(1 − C_channel))·e^(−d/(φ·λ))`` with
 ``C_sent = 1`` (the fidelity). The default ``kappa=0`` reproduces the
 built value ``e^(−d/(φ·λ))`` EXACTLY (the classical limit — the laws'
 Stage-3 degenerate proof); ``c_channel`` defaults to ``C_CRIT`` (the
 emergence threshold, the channel-coherence scale).

 Floored at ``FIDELITY_FLOOR`` so a long-range channel never reads an exact
 zero (Law 171: the field never rests at zero); the floor is declared,
 never a silent null.
 """
 factor = 1.0 + float(kappa) * (PHI - 1.0) * (1.0 - float(c_channel))
 return max(factor * math.exp(-float(distance_m) / (PHI * float(lambda_m))),
    FIDELITY_FLOOR)
