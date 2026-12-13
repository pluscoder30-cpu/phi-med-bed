#!/usr/bin/env python3
"""
EM-FEILD — shared constants.
Mirrors 32_PHI_PHYSICS/sim/harness.py conventions exactly.
"""
import math

PHI = (1.0 + math.sqrt(5.0)) / 2.0          # 1.618033988749895
PHI_INV = PHI - 1.0                          # 0.6180339887498949
PHI_SQ = PHI * PHI                           # 2.618033988749895
C_CRIT = PHI_INV                             # consciousness threshold base
C_EMERGENCE = 0.563263                       # validated emergence threshold

# SI constants
C_LIGHT = 299792458.0
MU_0 = 4.0e-7 * math.pi                      # 1.256637e-6 H/m
EPS_0 = 1.0 / (MU_0 * C_LIGHT**2)            # 8.854188e-12 F/m

# Earth field: 25-65 uT across the surface; 50 uT is the mid-latitude canonical
EARTH_B_U_T = 50.0
EARTH_B = EARTH_B_U_T * 1e-6                 # 50e-6 T

# 528 Hz ladder anchor (modern number on ancient ratios - per ledger label)
BASE_FREQUENCY = 528.0

def phi_ladder(f0=BASE_FREQUENCY, n=8):
    """The frequency ladder f_n = f0 * phi^n."""
    return [f0 * PHI**k for k in range(n)]
