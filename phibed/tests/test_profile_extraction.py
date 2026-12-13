# phibed/tests/test_profile_extraction.py
# -*- coding: utf-8 -*-
"""The profile layer's EXTRACTION NEUTRALITY (T17 EXTRACTION DEBT; T16 judge).

T17 moved the five packet profiles (``PROFILES``, ``UnknownProfileRefused``,
``ProfileTransport``, ``profile_transport`` + the sealed unknown-profile code)
out of ``phibed/gateway/eigenstate_client.py`` (the ~525-line file was walking
into its ~550 cliff) into ``phibed/gateway/profiles.py``.

The import surface is STABLE: ``eigenstate_client`` re-exports the layer, so
T16's suite imports the names from WHERE THEY ALWAYS DID and stays green
UNCHANGED. These tests pin the neutrality: identity of the re-exports, the
definitions' true home, the file's line budget, the import-graph cycle story
(the air lane imports the client; the layer reaches the air's ``_witness_sha``
LAZILY — the move must not weld that shut), and the FORM record's exact
spoken contract (the T16 judge obligation this task inherits).
"""
from __future__ import annotations

import importlib
import inspect
import subprocess
import sys
from pathlib import Path

import phibed.gateway.eigenstate_client as eigenstate_client
import phibed.gateway.profiles as profiles


def test_t17_reexport_identity_is_object_level():
    """The names importable from eigenstate_client ARE the objects defined in
    profiles — not copies, not subclasses, not re-wrapped lookalikes.

    FALSIFIED IF: any re-export diverges in identity from the definition.
    """
    for name in ("PROFILES", "R2_GATEWAY_PROFILE_UNKNOWN_REFUSED",
                 "UnknownProfileRefused", "ProfileTransport",
                 "profile_transport"):
        a = getattr(eigenstate_client, name)
        b = getattr(profiles, name)
        assert a is b, (name, a, b)


def test_t17_definitions_live_in_the_profiles_module():
    """The definitions' TRUE home is ``phibed.gateway.profiles`` — the
    extraction moved the code, it did not re-host it under a shim.

    FALSIFIED IF: the classes/functions still claim eigenstate_client as
    their defining module (a moved-but-not-moved extraction).
    """
    assert profiles.PROFILES is not None
    assert profiles.ProfileTransport.__module__ == "phibed.gateway.profiles"
    assert profiles.UnknownProfileRefused.__module__ == \
        "phibed.gateway.profiles"
    assert inspect.getmodule(profiles.profile_transport) is profiles
    # and the RECORDS traveled intact: five names, the profiles' contract keys
    assert tuple(sorted(profiles.PROFILES)) == (
        "BUILD", "DRIVE", "EAR", "FORM", "LEARN")


def test_t17_eigenstate_client_under_the_line_cliff():
    """The extraction bought back the budget: eigenstate_client sits WELL
    under the ~550-line cliff (it was ~525 walking into it).

    FALSIFIED IF: the file grows back over the cliff the extraction cleared.
    """
    src = Path(inspect.getfile(eigenstate_client)).read_text(encoding="utf-8")
    n_lines = len(src.splitlines())
    assert n_lines < 400, n_lines  # 525-ish → ~275 after the move


def test_t17_cold_import_chain_pulls_the_layer_clean():
    """A COLD interpreter importing the package pulls BOTH modules through
    the re-export and lands the identity — the cycle story (client → layer
    at the bottom; layer → air's _witness_sha lazily; air → client at its
    top) holds in the fresh-process order, no ImportError either way.

    FALSIFIED IF: either import order wedges (the layer importing the
    client at its top would ImportError mid-chain).
    """
    code = (
        "import sys, phibed.gateway.profiles as p\n"
        "import phibed.gateway.eigenstate_client as ec\n"
        "print(int(p.PROFILES is ec.PROFILES and\n"
        "        p.profile_transport is ec.profile_transport))\n"
    )
    out = subprocess.run([sys.executable, "-c", code], capture_output=True,
                         text=True, timeout=120)
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip().endswith("1"), out.stdout


def test_t17_form_record_keeps_the_t16_spoken_contract():
    """The FORM record's spoken contract is honored VERBATIM in kind (T16
    judge): the not-cast-until-echoed gate stays named at the LANE, the
    record still speaks its [PREDICTED] grade + T17 adoption, and the
    consumer module is real.

    FALSIFIED IF: the extraction blurs the FORM record (renames the gate,
    drops the grade/word, or breaks the consumers tuple).
    """
    from phibed.campaign import VERDICT_CODES

    form = profiles.PROFILES["FORM"]
    assert form["ack_mode"] == "echo"
    assert "not-cast-until-echoed" in form["ack"]
    assert "lane" in form["ack"].lower()
    grade = form["spoken"].split("]", 1)[0] + "]"
    assert grade in VERDICT_CODES
    assert "PREDICTED" in form["spoken"] and "T17" in form["spoken"]
    for module_path in form["consumers"]:
        importlib.import_module(module_path)  # ImportError == a lie
