#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SC_RELEASE — the release-integrity check (the system-checks receipt's command).

Verifies the FROZEN instrument is byte-identical to the release zip:
the 7 core files under engine/ and sniffer/, compared byte-for-byte against
XRF_RELEASE_2026-11-09.zip (04_INSTRUMENT_PYTHON/...).

The instrument root is resolved by the shared walk-up resolver
(core/nanobot_paths.py): it walks up from the plugin's own root until it finds
XRF/engine, and the XRF_DIR env override wins. The instrument is never edited;
it is read-only.

Run from anywhere:  python tools/sc_release.py
Exit 0 = all identical; 1 = a mismatch (the freeze is broken).
"""
from __future__ import annotations

import hashlib
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
from nanobot_paths import NB_ROOT, XRF_DIR as XRF, register_paths  # noqa: E402

register_paths()
ZIP = os.path.join(XRF, "XRF_RELEASE_2026-11-09.zip")
CORE = ["sniffer/cli.py", "sniffer/receipt.py", "sniffer/session.py",
        "engine/constants.py", "engine/forward.py", "engine/inversion.py",
        "engine/elements.py"]


def main() -> int:
    if not os.path.exists(ZIP):
        print(f"the release zip is absent: {ZIP}")
        return 1
    z = zipfile.ZipFile(ZIP)
    ok = True
    for rel in CORE:
        disk = os.path.join(XRF, rel)
        try:
            a = open(disk, "rb").read()
        except OSError as exc:
            print(f"FAIL {rel}: {exc}")
            ok = False
            continue
        b = z.read("04_INSTRUMENT_PYTHON/" + rel)
        same = a == b
        ok = ok and same
        print(f"{'PASS' if same else 'FAIL'} {rel:24s} disk_len {len(a):6d} "
              f"zip_len {len(b):6d} sha {hashlib.sha256(a).hexdigest()[:16]}")
    print(f"ALL_7_IDENTICAL {ok}   (the instrument: {XRF})")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
