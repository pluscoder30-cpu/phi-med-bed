# -*- coding: utf-8 -*-
"""phibed/nanobots/ — the QUANTIZED NANOBOT LANE.

The quantized nanobot is the DBW digit-carrier at a rung: the machine speaks
1-9 (zero is a crossing, never a rest state — Law 171; the DBW codec carries
no digit 0). The lane is the design's four moves plus the treatment extension:

 registry the digit-carriers — (octave, rung, digit) -> f = 528·φ^(d−1),
    the rung 528·φⁿ, the depth φ^(9−n); the invariant 40,134.946166
    Hz conserved per rung (Law 2394/2395)
 template the person's DBW (seed.generate) + the Law-190 coherence
    projection ⟨reading|template⟩² + the Law-184 self-similarity
 mission READ -> TARGET -> SPLICE -> RE-COHERE (the scale cascade
    molecular -> structural -> organ)
 report the per-structure healed digits + the heal deltas + the floor,
    the verdict [DECLARED]
 treatments the FIVE treatment modes (the decoherence-repair / the
    digit-splice / the protect / the scale cascade / the
    template-restore) driven by EVERY diagnosis source (the 22
    ICD-10-CM chapters + the ClinVar pathogenic/benign + the five
    dataset cohorts + the viral lane + the unknown signature)
 matrix the treatment x diagnosis matrix + the machine/markdown report
 motion the SOFTWARE-BASED motion sensor: the field's the reading's the
    motion — the φ-coupled field reading (the LiveEarModel's
    field-carried, the wave-ear readback's function) + the deviation
    from the room's the baseline -> the motion signature (NO
    hardware; Law 0030 / Law 171)
 waver  the NANOWEAVER — the five nanobot variants (the diagnose / the
    internal-heal / the external-heal / the virus / the wound), each
    carrying the quantized -> physical -> read-back -> quantized
    round-trip (roundtrip.py) + its own op
 hookup the FULL-SYSTEM hookup — every diagnosis x every variant x the
    scale cascade + the healing on the 28 device readouts
 results the MEASURABLE results on the MODEL (the seed's the person) +
    the DATA (the datasets' the cohorts): the per-structure deltas +
    the wound/virus closure + the hold

Every module imports the existing build (helix / seed / healing / readout /
diagnoses / datasets); nothing is reimplemented, and no parallel tree is
created.
"""
