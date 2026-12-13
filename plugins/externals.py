# plugins/externals.py
# -*- coding: utf-8 -*-
"""The P0 EXTERNALS RECORD — the four engines' sources, probed 2026-12-05.

Every fetched artifact's real bytes + SHA-256 are recorded here (the binaries
live under ``externals/``, which is gitignored; this module is the committed
provenance).  The two artifacts that were NOT fetched are recorded with the
exact fetch command + the expected size + the reason (the OpenSim GUI is over
the 300 MB line; the FEBio installer is behind a registration).

Deterministic: a static table; no wall-clock, no network.
"""
from __future__ import annotations

#: The four engines' records.  Keys:
#:   version / path / bytes / sha256 / format / fetched / engine_kind
EXTERNALS: dict[str, dict] = {
    "humangem": {
        "version": "2.1.1",
        "path": "externals/humangem-v2.1.1.zip",
        "bytes": 9216252,
        "sha256": "62a99070bc017a0b46cdb34a1d1cb9fc3391be9f3171cf0756ebd9c7f789ee9f",
        "format": "SBML L3V1 (model/Human-GEM.xml; 8,374 species / 12,748 "
                  "reactions / 2,870 genes / 9 compartments)",
        "fetched": True,
        "engine_kind": "COBRApy (pip) — INSTALLED (0.32.1) and importable in "
                       "this environment; the writer's primary path",
        "fetch": "curl -sL -o externals/humangem-v2.1.1.zip "
                 "https://github.com/SysBioChalmers/Human-GEM/archive/refs/"
                 "tags/v2.1.1.zip",
    },
    "physicell": {
        "version": "1.14.2",
        "path": "externals/physicell-1.14.2.zip",
        "bytes": 12390760,
        "sha256": "48b7d1f3f0209f1af3666ec50586797df1943640e4c47ceb7a1c56013fecf176",
        "format": "C++ source: BioFVM/ + core/PhysiCell.h + sample_projects/ "
                  "(the samples' mechanics_voxel_size = 30 um)",
        "fetched": True,
        "engine_kind": "C++ binary (Makefile build) — BUILT "
                       "(heterogeneity.exe, 1,804,335 B) in the approved temp "
                       "build dir; not run here",
        "fetch": "curl -sL -o externals/physicell-1.14.2.zip "
                 "https://github.com/MathCancer/PhysiCell/archive/refs/tags/"
                 "1.14.2.zip",
    },
    "febio": {
        "version": "4.13.0",
        "path": "externals/febio-develop.zip",
        "bytes": 56443484,
        "sha256": "367e23249f39bfc7d4ee0e0a582dc59854176e4b5bb433eeab39ad1f181403ce",
        "format": "C++ source: FEBio-develop/FEBioLib/ + "
                  "FEBio-develop/FEBioMech/ + FEBio-develop/FEBioFluid/ + "
                  "... + CMakeLists.txt (the material families FEMooneyRivlin, "
                  "FEActiveFiberContraction, ...)",
        "fetched": True,
        "engine_kind": "C++ binary (CMake build) — NOT built in this environment",
        "fetch": "curl -sL -o externals/febio-develop.zip "
                 "https://github.com/febiosoftware/FEBio/archive/refs/heads/"
                 "develop.zip",
    },
    "opensim": {
        "version": "4.6",
        "path": "externals/opensim-4.6-2-cp311-cp311-win_amd64.whl",
        "bytes": 78012930,
        "sha256": "fe836f983c268bd6283f65563e33ddf153a2456e734d9d645cafe6b7397cc52c",
        "format": "Python wheel (win_amd64 cp311); the API reports "
                  "4.6-2026-06-22-85aaf64",
        "fetched": True,
        "engine_kind": "Python API (pip install opensim) — INSTALLED and "
                       "importable in this environment",
        "fetch": "python -m pip download opensim --no-deps "
                 "-d externals  # opensim-4.6-2-cp311-cp311-win_amd64.whl",
    },
}

#: The artifacts that were PROBED and SKIPPED (over the line / registration).
SKIPPED: dict[str, dict] = {
    "opensim_gui": {
        "version": "4.6",
        "url": "https://github.com/opensim-org/opensim-gui/releases/download/"
               "4.6/OpenSim-4.6-win64.exe",
        "bytes": 530391291,
        "reason": "the Windows GUI is 505.8 MiB — over the ~300 MB line; the "
                  "owner fetches it (the Linux zip is 967 MiB, the pkg 469 MiB)",
        "sha256": None,
        "fetched": False,
    },
    "febio_installer": {
        "version": "4.13.0",
        "url": "https://febio.org/downloads/",
        "bytes": None,
        "reason": "the ready installer is behind a free febio.org "
                  "registration (no anonymous link) — the owner fetches it; "
                  "the SOURCE (the record above) is fetched instead",
        "sha256": None,
        "fetched": False,
    },
}
