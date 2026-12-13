# phibed/register/tests/test_seed.py
# -*- coding: utf-8 -*-
"""The seed generation (Phase 4): the scan -> the seed -> the person -> the retrieval.

The proving tests (the phase-4 contract):

 (a) the seed: the SOUL_SEED (1900) + the scan's coherence signature (the
  chapter/lane/frame from the wave-ear readback + the register's coherence)
  -> the DBW's initial state (the rungs' digits 1-9, no zero);
 (b) the generation: the carrier recursion read off the ladder's rungs (P9)
  under the build's DECLARED saturating model (Law 206) -> the person's
  DBW (the digits); the floor is never zero (Law 171);
 (c) the octaves: the spec §0.1 hierarchy — the atomic rungs 0-9 + the deeper
  octaves of 9 rungs each (10-18, 19-27, 28-36, 37-45, 46-54; 55 rungs at
  the default depth), each rung carrying its exact rung_hz = 528·φⁿ +
  depth = φ^(9−n) (the φ⁹ scaling; Law 184);
 (d) the retrieval: the CHOSEN φ-weighted interference approximation — the
  fragment's own rungs are preserved exactly, the missing rungs are the
  φ-interference reconstruction, and the op count is independent of the
  person's size (O(1)); the declarations record that this is NOT the P11
  prototype's lossless projection/deconvolution ([PREDICTED]);
 (e) the honesty: the saturating model as the DECLARED simplification (the
  ∇²Φ·Ψ term NOT implemented); the seed as the LIVE reading; the
  retrieval as the DECLARED φ-weighted interference approximation;
 (f) the CLI dispatches + seals a receipt carrying the generated person, and
  never crashes on a malformed --t / an out-of-range --octaves.

EVERY fixture is the register's own SOURCED table (gene_tables.py); the scan's
signature is the DECLARED LiveEarModel / WaveEar reading (a deterministic
function of the wave-ear readback).
"""
from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from phibed import C_TARGET, GAMMA, PHI
from phibed.drive.waveform_synth import MODEL_SATURATING, saturating_echo
from phibed.register.dna_register import LiveEarModel, build_sourced_register
from phibed.register.helix import (
    COHERENCE_FLOOR,
    dbw_digit_carrier,
    genome_map,
    ladder_depth,
    ladder_rung_hz,
)
from phibed.register.seed import (
    DEEP_OCTAVE_RUNGS,
    DEFAULT_OCTAVES,
    FRAGMENT_SIZE,
    GENERATION_CYCLES,
    MAX_OCTAVES,
    N_RUNGS,
    N_TOTAL_RUNGS,
    PARTIAL_FRAGMENT_RUNGS,
    SOUL_SEED,
    atomic_rung_of,
    build_seed_readout,
    generate,
    make_seed,
    n_rungs_for,
    octave_of_rung,
    retrieve,
    scan_signature,
)


def _signature(**over):
    """A scan signature (the live reading's input)."""
    sig = {"chapter": 3, "lane": "ch3", "frame": 123456, "coherence": 0.75}
    sig.update(over)
    return sig


def _atomic_fragment(person):
    """The atomic octave (the master) as a retrieval fragment."""
    return {"person_id": person["person_id"], "octave": 0,
            "rungs": {n: person["atomic_digits"][n] for n in range(N_RUNGS)}}


# -- the seed ---------------------------------------------------------------
def test_seed_digits_are_1_to_9():
    """The seed's digits are the DBW's initial state: 10 rungs, each 1-9 (no zero)."""
    seed = make_seed(_signature())
    assert len(seed["digits"]) == N_RUNGS == 10
    for d in seed["digits"]:
        assert isinstance(d, int)
        assert 1 <= d <= 9


def test_seed_carries_soul_seed_and_signature():
    """The seed = the SOUL_SEED (1900) + the scan's coherence signature."""
    seed = make_seed(_signature(chapter=2, lane="ch2", frame=42, coherence=0.8))
    assert seed["soul_seed"] == SOUL_SEED == 1900
    assert seed["signature"]["chapter"] == 2
    assert seed["signature"]["lane"] == "ch2"
    assert seed["signature"]["frame"] == 42
    assert seed["signature"]["coherence"] == pytest.approx(0.8)


def test_seed_is_deterministic():
    """The same scan -> the same seed (a deterministic function of the readback)."""
    assert make_seed(_signature()) == make_seed(_signature())


def test_seed_varies_with_the_scan():
    """A different scan frame -> a different seed (the seed carries the scan)."""
    a = make_seed(_signature(frame=1))
    b = make_seed(_signature(frame=2))
    assert a["seed_value"] != b["seed_value"]
    assert a["seed_sha256"] != b["seed_sha256"]
    assert a["digits"] != b["digits"]


def test_scan_signature_carries_the_readback_and_the_register_coherence():
    """The signature is the wave-ear readback (chapter/lane/frame) + the register's coherence."""
    sig = scan_signature({"chapter": 4, "lane": "ch4", "frame": 999}, 0.666)
    assert sig == {"chapter": 4, "lane": "ch4", "frame": 999,
                    "coherence": pytest.approx(0.666)}


def test_scan_signature_absent_lane_reads_the_declared_label():
    """An absent lane reads the DECLARED label 'absent' (never the string 'None')."""
    sig = scan_signature({"chapter": 3, "lane": None, "frame": 7}, 0.7)
    assert sig["lane"] == "absent"


# -- the generation ----------------------------------------------------------
def test_generate_uses_the_builds_saturating_model():
    """The generation runs the build's DECLARED saturating model (Law 206):
 C_echo = C + gamma*(C_target - C), gamma = 0.0118, C_target = 0.95."""
    seed = make_seed(_signature())
    person = generate(seed, n_cycles=GENERATION_CYCLES, n_octaves=1)
    gen = person["generation"]
    assert gen["model"] == MODEL_SATURATING == "saturating"
    assert gen["gamma"] == GAMMA == 0.0118
    assert gen["c_target"] == C_TARGET == 0.95
    assert gen["n_cycles"] == GENERATION_CYCLES
    for row in gen["rungs"]:
        c = dbw_digit_carrier(seed["digits"][row["rung"]])
        assert row["c0"] == pytest.approx(c, rel=1e-15)
        for _ in range(GENERATION_CYCLES):
            c = saturating_echo(c, GAMMA, C_TARGET)
        assert row["c_final"] == pytest.approx(c, rel=1e-12)
        assert row["digit"] == max(1, min(9, int(round(c * 9))))


def test_coherence_from_digit_is_the_declared_linear_normalisation():
    """`_coherence_from_digit` returns digit/9 (the DECLARED linear
 normalisation) — NOT the FIELD-CARRIED reading (the LiveEarModel ~0.75);
 the full carrier (digit=9) reads exactly 1.0."""
    from phibed.register.seed import _coherence_from_digit
    for d in range(1, 10):
        assert _coherence_from_digit(d) == pytest.approx(d / 9.0, rel=1e-15)
    assert _coherence_from_digit(9) == pytest.approx(1.0)


def test_generated_person_rungs_carry_the_digits():
    """The generated person's rungs carry the DBW digits (1-9, no zero) + the
 exact ladder reading (rung_hz = 528·φⁿ, depth = φ^(9−n))."""
    seed = make_seed(_signature())
    person = generate(seed, n_octaves=3)
    assert person["n_octaves"] == 3
    assert person["n_rungs"] == n_rungs_for(3) == 28
    for rung in person["dbw"]:
        assert 1 <= rung["digit"] <= 9
        assert rung["coherence"] == pytest.approx(rung["digit"] / 9.0, rel=1e-15)
        assert rung["floor"] == COHERENCE_FLOOR > 0.0
        assert rung["rung_hz"] == pytest.approx(
            ladder_rung_hz(rung["rung"]), rel=1e-15)
        assert rung["depth"] == pytest.approx(
            ladder_depth(rung["rung"]), rel=1e-15)


def test_the_floor_is_never_zero():
    """Every channel reads a floor, never a null (Law 171)."""
    seed = make_seed(_signature())
    person = generate(seed, n_octaves=2)
    for rung in person["dbw"]:
        assert rung["coherence"] > 0.0
        assert rung["floor"] > 0.0
    for row in person["generation"]["rungs"]:
        assert row["c0"] > 0.0
        assert row["c_final"] > 0.0
        assert row["digit_frequency_hz"] > 0.0


def test_the_generation_reads_the_ladder_rungs():
    """The generation is read off the ladder's rungs (the exact 528*phi^n)."""
    seed = make_seed(_signature())
    person = generate(seed, n_octaves=1)
    for row in person["generation"]["rungs"]:
        assert row["rung_hz"] == pytest.approx(ladder_rung_hz(row["rung"]), rel=1e-15)


# -- the octaves (PERSON_FIELD_SPEC.md §0.1) ---------------------------------
def test_the_default_depth_is_the_55_rungs():
    """The default depth (6 octaves) is the spec §0.1 hierarchy: the atomic
 rungs 0-9 + the deeper octaves of 9 rungs each (10-18, 19-27, 28-36,
 37-45, 46-54) = 55 rungs."""
    assert DEEP_OCTAVE_RUNGS == 9
    assert N_TOTAL_RUNGS == 55
    assert n_rungs_for(1) == 10
    assert n_rungs_for(DEFAULT_OCTAVES) == 55
    seed = make_seed(_signature())
    person = generate(seed)
    assert person["n_octaves"] == DEFAULT_OCTAVES == 6
    assert person["n_rungs"] == 55
    assert [r["rung"] for r in person["dbw"]] == list(range(55))
    assert [r["rung"] for r in person["dbw"]
            if r["octave"] == 0] == list(range(0, 10))
    for k in range(1, DEFAULT_OCTAVES):
        assert [r["rung"] for r in person["dbw"]
                if r["octave"] == k] == list(range(9 * k + 1, 9 * k + 10))


def test_octave_and_atomic_rung_helpers():
    """The octave/atomic-rung helpers map the spec §0.1 hierarchy exactly."""
    assert [octave_of_rung(n) for n in range(55)] == (
        [0] * 10 + [1] * 9 + [2] * 9 + [3] * 9 + [4] * 9 + [5] * 9)
    assert [atomic_rung_of(n) for n in range(10)] == list(range(10))
    for k in range(1, 6):
        assert [atomic_rung_of(n)
                for n in range(9 * k + 1, 9 * k + 10)] == list(range(1, 10))


def test_the_deeper_octaves_are_the_phi9_scaling():
    """Each deeper octave is the φ⁹ scaling of the atomic octave: the deeper
 rung n (octave k) carries the atomic rung 1..9's digit, and its rung_hz /
 depth are the φ^(9k) scaling of that atomic rung's."""
    seed = make_seed(_signature())
    person = generate(seed)
    atomic = person["atomic_digits"]
    for rung in person["dbw"]:
        n = rung["rung"]
        k = octave_of_rung(n)
        r = atomic_rung_of(n)
        if k == 0:
            assert r == n
            assert rung["digit"] == atomic[n]
        else:
            assert 1 <= r <= 9
            assert rung["digit"] == atomic[r]
            assert rung["rung_hz"] == pytest.approx(
                (PHI ** (9 * k)) * ladder_rung_hz(r), rel=1e-12)
            assert rung["depth"] == pytest.approx(
                (PHI ** (-9 * k)) * ladder_depth(r), rel=1e-12)


def test_the_rungs_carry_the_conserved_ladder_invariant():
    """Every rung carries the exact ladder reading: freq·depth = 528·φ⁹ (the
 conserved invariant, all n; Law 2394/2395)."""
    seed = make_seed(_signature())
    person = generate(seed)
    for rung in person["dbw"]:
        n = rung["rung"]
        assert rung["rung_hz"] == pytest.approx(528.0 * PHI ** n, rel=1e-12)
        assert rung["depth"] == pytest.approx(PHI ** (9 - n), rel=1e-12)
        assert rung["rung_hz"] * rung["depth"] == pytest.approx(
            528.0 * PHI ** 9, rel=1e-12)


def test_person_spans_the_self_similar_octaves():
    """The person's DBW spans the atomic octave + the deeper octaves (Law 184):
 the atomic octave carries the 10 generated digits; each deeper octave
 repeats the atomic rungs 1..9 (the self-similar scaling)."""
    seed = make_seed(_signature())
    person = generate(seed, n_octaves=DEFAULT_OCTAVES)
    assert person["n_octaves"] == DEFAULT_OCTAVES
    atomic = person["atomic_digits"]
    for k in range(DEFAULT_OCTAVES):
        block = [r for r in person["dbw"] if r["octave"] == k]
        if k == 0:
            assert [r["rung"] for r in block] == list(range(N_RUNGS))
            assert [r["digit"] for r in block] == atomic
        else:
            assert [r["rung"] for r in block] == list(
                range(9 * k + 1, 9 * k + 10))
            assert [r["digit"] for r in block] == atomic[1:N_RUNGS]


def test_person_id_is_content_bound():
    """The person_id is bound to the person's DBW content: the same DBW ->
 the same id; a different DBW -> a different id."""
    seed = make_seed(_signature())
    a = generate(seed, n_octaves=2)
    b = generate(seed, n_octaves=2)
    assert a["person_id"] == b["person_id"]
    assert a["person_id"].startswith("PHIBED-")
    other = make_seed(_signature(frame=2))
    c = generate(other, n_octaves=2)
    assert c["person_id"] != a["person_id"]


def test_generate_refuses_a_bad_seed_or_octave_count():
    """A seed with a zero/out-of-range digit, or a bad octave count, is refused."""
    with pytest.raises(ValueError):
        generate({"seed_value": 1, "soul_seed": SOUL_SEED,
                    "digits": [0] + [5] * 9})
    with pytest.raises(ValueError):
        generate({"seed_value": 1, "soul_seed": SOUL_SEED,
                    "digits": [5] * 10}, n_octaves=0)


# -- the retrieval (the φ-weighted interference approximation) ----------------
def test_fragment_rebuilds_the_whole():
    """A fragment (the atomic octave, the master) rebuilds the whole person exactly."""
    seed = make_seed(_signature())
    person = generate(seed, n_octaves=4)
    got = retrieve(_atomic_fragment(person), n_octaves=4)
    assert got["exact"] is True
    assert got["fragment_size"] == N_RUNGS
    assert got["interference_ops"] == 0
    assert got["atomic_digits"] == person["atomic_digits"]
    assert [r["digit"] for r in got["dbw"]] == [r["digit"] for r in person["dbw"]]
    assert got["n_rungs"] == person["n_rungs"] == n_rungs_for(4) == 37


def test_partial_fragment_reconstructs_by_interference():
    """A partial fragment rebuilds the whole; the fragment's own rungs are
 preserved exactly, the missing rungs are the φ-interference reconstruction."""
    seed = make_seed(_signature())
    person = generate(seed, n_octaves=2)
    frag_rungs = {n: person["atomic_digits"][n] for n in PARTIAL_FRAGMENT_RUNGS}
    assert len(frag_rungs) == FRAGMENT_SIZE
    got = retrieve({"person_id": person["person_id"], "octave": 0,
                    "rungs": frag_rungs}, n_octaves=2)
    assert got["exact"] is False
    assert got["fragment_size"] == FRAGMENT_SIZE
    assert got["interference_ops"] == (N_RUNGS - FRAGMENT_SIZE) * FRAGMENT_SIZE
    for n, d in frag_rungs.items():
        assert got["atomic_digits"][n] == d
    assert got["n_rungs"] == person["n_rungs"] == n_rungs_for(2) == 19
    for rung in got["dbw"]:
        assert 1 <= rung["digit"] <= 9
        assert rung["coherence"] > 0.0


def test_retrieval_is_O1_in_the_persons_size():
    """The retrieval's interference cost is independent of the person's size:
 the same fixed fragment rebuilds persons across the declared octave
 hierarchy (1..MAX_OCTAVES) at the same op count."""
    fragment = {"person_id": "p", "octave": 0, "rungs": {1: 5, 5: 7, 9: 2}}
    ops = set()
    for n_octaves in (1, 2, 3, 4, 5, MAX_OCTAVES):
        got = retrieve(fragment, n_octaves=n_octaves)
        assert got["n_octaves"] == n_octaves
        assert got["n_rungs"] == n_rungs_for(n_octaves)
        assert got["dbw"][0]["digit"] == 5
        ops.add(got["interference_ops"])
    assert len(ops) == 1


def test_retrieval_refuses_an_empty_or_invalid_fragment():
    """An empty fragment, a zero digit, or a rung outside 0..9 is REFUSED."""
    with pytest.raises(ValueError):
        retrieve({"person_id": "p", "octave": 0, "rungs": {}})
    with pytest.raises(ValueError):
        retrieve({"person_id": "p", "octave": 0, "rungs": {0: 0}})
    with pytest.raises(ValueError):
        retrieve({"person_id": "p", "octave": 0, "rungs": {10: 5}})


def test_the_fragment_octave_field_is_a_declared_label():
    """The fragment's octave field is a LABEL: the retrieval reconstructs the
 same whole regardless of it (the self-similar scaling makes every octave
 carry the same digits)."""
    rungs = {0: 5, 4: 7, 8: 2}
    base = retrieve({"person_id": "p", "octave": 0, "rungs": rungs}, n_octaves=3)
    labelled = retrieve({"person_id": "p", "octave": 4, "rungs": rungs},
                        n_octaves=3)
    assert base["atomic_digits"] == labelled["atomic_digits"]
    assert base["dbw"] == labelled["dbw"]
    assert base["interference_ops"] == labelled["interference_ops"]


# -- the honesty -------------------------------------------------------------
def test_the_declarations_carry_the_honest_scope():
    """The declarations: the saturating model as the DECLARED simplification
 (the ∇²Φ·Ψ term NOT implemented); the seed as the LIVE reading; the
 retrieval as the DECLARED φ-weighted interference approximation (NOT the
 P11 prototype's lossless projection/deconvolution)."""
    seed = make_seed(_signature())
    person = generate(seed)
    gdecl = person["declaration"]
    assert "DECLARED saturating model" in gdecl
    assert "NOT IMPLEMENTED" in gdecl
    assert "∇²Φ" in gdecl
    assert "Law 206" in gdecl
    assert "digit/9" in gdecl
    assert "NOT the FIELD-CARRIED reading" in gdecl
    assert "PREDICTED" in gdecl
    assert "55 rungs" in gdecl
    rdecl = retrieve(_atomic_fragment(person))["declaration"]
    assert "P11" in rdecl
    assert "CHOSEN φ-weighted interference approximation" in rdecl
    assert "NOT the P11 prototype's lossless" in rdecl
    assert "[PREDICTED]" in rdecl
    assert "O(1)" in rdecl
    assert "NOT a lossless codec" in rdecl
    assert "LIVE READING" in seed["declaration"]
    assert "SOUL_SEED (1900)" in seed["declaration"]


# -- the readout + the CLI ----------------------------------------------------
def test_readout_carries_the_scan_seed_person_retrieval():
    """The readout carries the scan's signature + the seed + the person + the
 master retrieval (exact) + the partial-fragment retrieval (the
 interference path)."""
    ear = LiveEarModel()
    t = ear.chapters[2]["start_min"] * 60.0
    readout = build_seed_readout(live_ear=ear, t_master_s=t, n_octaves=4)
    assert not readout.get("refused"), readout
    assert readout["scan"]["signature"]["frame"] > 0
    assert readout["scan"]["register_coherence"] > 0.0
    assert readout["seed"]["soul_seed"] == 1900
    assert readout["person"]["n_octaves"] == 4
    assert readout["person"]["n_rungs"] == n_rungs_for(4) == 37
    assert readout["retrieval"]["exact"] is True
    partial = readout["retrieval_partial"]
    assert partial["exact"] is False
    assert partial["fragment_size"] == FRAGMENT_SIZE
    assert partial["interference_ops"] == (N_RUNGS - FRAGMENT_SIZE) * FRAGMENT_SIZE
    assert partial["n_rungs"] == readout["person"]["n_rungs"]


def test_readout_refuses_a_dropped_wave_ear(tmp_path):
    """A dropped wave ear (no manifest) -> a spoken REFUSED (never an invented scan)."""
    from phibed.ears.wave_ear import WaveEar
    readout = build_seed_readout(
        wave_ear=WaveEar(tmp_path / "no_manifest.json"))
    assert readout["refused"] is True
    assert readout["refusal_code"] == "R2_SEED_NO_WAVE_EAR_REFUSED"
    assert "DROPPED" in readout["refusal_reason"]


def test_readout_refuses_an_empty_register(monkeypatch):
    """An empty register -> a spoken REFUSED (never an invented register)."""
    import types
    monkeypatch.setattr(
        "phibed.register.seed.build_sourced_register",
        lambda: types.SimpleNamespace(rows=[]))
    readout = build_seed_readout(live_ear=LiveEarModel())
    assert readout["refused"] is True
    assert readout["refusal_code"] == "R2_SEED_NO_REGISTER_REFUSED"
    assert "DROPPED" in readout["refusal_reason"]


def _seed_cli():
    from phibed.cli import PhibedCLI
    td = tempfile.TemporaryDirectory()
    cli = PhibedCLI(chain_path=Path(td.name) / "chain.jsonl",
                    chain_dir=Path(td.name) / "sessions")
    return td, cli


def test_cli_seed_command_dispatches_and_seals():
    """The `seed` command dispatches and seals a WAV-bound receipt carrying
 the generated person."""
    from phibed.cli import COMMANDS
    assert "seed" in COMMANDS
    td, cli = _seed_cli()
    try:
        result = cli.command(["seed"])
    finally:
        td.cleanup()
    assert "error" not in result, result
    assert result["receipt"]["input_sha256"]
    person = result["seed"]["person"]
    assert person["n_rungs"] == n_rungs_for(person["n_octaves"])
    assert person["n_rungs"] == N_TOTAL_RUNGS
    for rung in person["dbw"]:
        assert 1 <= rung["digit"] <= 9
    assert result["seed"]["retrieval"]["exact"] is True
    assert result["seed"]["retrieval_partial"]["exact"] is False


def test_cli_seed_no_wave_ear_seals_a_refusal(tmp_path):
    """No wave manifest -> a spoken REFUSED + a sealed refusal receipt."""
    td, cli = _seed_cli()
    try:
        result = cli.command(["seed", "--manifest",
                                str(tmp_path / "nope.json")])
    finally:
        td.cleanup()
    assert result["seed"] is None
    refusal = result["refusal"]["report"]["refusal"]
    assert refusal["code"] == "R2_SEED_NO_WAVE_EAR_REFUSED"
    assert result["refusal"]["hash"]
    assert result["receipt"]["seq"] == result["refusal"]["seq"]


def test_cli_seed_malformed_octaves_seals_a_refusal():
    """A non-integer --octaves is REFUSED with a sealed receipt — the CLI
 never crashes on a malformed octave count."""
    td, cli = _seed_cli()
    try:
        result = cli.command(["seed", "--octaves", "abc"])
    finally:
        td.cleanup()
    assert result["seed"] is None
    refusal = result["refusal"]["report"]["refusal"]
    assert refusal["code"] == "R2_SEED_OCTAVES_RANGE_REFUSED"
    assert "not an integer" in refusal["reason"]
    assert result["refusal"]["hash"]
    assert result["receipt"]["seq"] == result["refusal"]["seq"]


def test_cli_seed_out_of_range_octaves_seals_a_refusal():
    """`seed --octaves 0` / `-1` -> a spoken REFUSED + a sealed receipt — the
 CLI never crashes on an out-of-range octave count."""
    for bad in ("0", "-1"):
        td, cli = _seed_cli()
        try:
            result = cli.command(["seed", "--octaves", bad])
        finally:
            td.cleanup()
        assert result["seed"] is None
        refusal = result["refusal"]["report"]["refusal"]
        assert refusal["code"] == "R2_SEED_OCTAVES_RANGE_REFUSED"
        assert "out of range" in refusal["reason"]
        assert result["refusal"]["hash"]
        assert result["receipt"]["seq"] == result["refusal"]["seq"]


def test_cli_seed_malformed_t_seals_a_refusal():
    """`seed --t abc` -> a spoken REFUSED + a sealed receipt — the CLI never
 crashes on a malformed master time."""
    td, cli = _seed_cli()
    try:
        result = cli.command(["seed", "--t", "abc"])
    finally:
        td.cleanup()
    assert result["seed"] is None
    refusal = result["refusal"]["report"]["refusal"]
    assert refusal["code"] == "R2_SEED_T_RANGE_REFUSED"
    assert "not a number" in refusal["reason"]
    assert result["refusal"]["hash"]
    assert result["receipt"]["seq"] == result["refusal"]["seq"]


# -- the proving test --------------------------------------------------------
def test_seed_prove():
    """The full Phase-4 prove: the scan -> the seed -> the person -> the
 fragment retrieval, + the CLI success path sealing a WAV-bound receipt."""
    reg = build_sourced_register()
    ear = LiveEarModel()
    t = ear.chapters[2]["start_min"] * 60.0
    readout = build_seed_readout(live_ear=ear, t_master_s=t, n_octaves=4)
    assert not readout.get("refused"), readout

    seed = readout["seed"]
    assert seed["soul_seed"] == 1900
    assert len(seed["digits"]) == N_RUNGS
    assert all(1 <= d <= 9 for d in seed["digits"])
    assert seed["signature"]["frame"] > 0

    person = readout["person"]
    assert person["n_octaves"] == 4
    assert person["n_rungs"] == 37
    assert all(1 <= r["digit"] <= 9 for r in person["dbw"])
    assert person["generation"]["model"] == MODEL_SATURATING
    # the recursion is the build's saturating model
    for row in person["generation"]["rungs"]:
        c = dbw_digit_carrier(seed["digits"][row["rung"]])
        for _ in range(GENERATION_CYCLES):
            c = saturating_echo(c, GAMMA, C_TARGET)
        assert row["c_final"] == pytest.approx(c, rel=1e-12)

    # the retrieval rebuilds the whole exactly from the atomic fragment
    retrieved = readout["retrieval"]
    assert retrieved["exact"] is True
    assert retrieved["atomic_digits"] == person["atomic_digits"]
    # the partial-fragment path is exercised
    partial = readout["retrieval_partial"]
    assert partial["exact"] is False
    assert partial["interference_ops"] > 0

    # the register's coherence is the genome map's mean (the sourced rows)
    gmap = genome_map(reg.rows, live_ear=ear, t_master_s=t)
    assert readout["scan"]["register_coherence"] == pytest.approx(
        sum(g["coherence"] for g in gmap["genes"]) / len(gmap["genes"]), rel=1e-12)

    # the CLI success path seals a WAV-bound receipt
    td, cli = _seed_cli()
    try:
        ok = cli.command(["seed"])
    finally:
        td.cleanup()
    assert "error" not in ok, ok
    assert ok["receipt"]["input_sha256"]
    assert (ok["seed"]["person"]["n_rungs"]
            == n_rungs_for(ok["seed"]["person"]["n_octaves"]))
