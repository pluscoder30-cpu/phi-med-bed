# phibed/tests/test_verify_delta.py
# -*- coding: utf-8 -*-
"""MEASURED DIRECTION-OF-CHANGE (T10; LC-09; DoD Stage 5).

The owner's Stage-5 words (verbatim): "After the nanoids do their work, the
bed MEASURES whether the subject moved in the planned direction — rung by
rung, structure by structure — and shows the measured delta."  The claim of
healing is VERIFIED BY MEASUREMENT, never asserted: the before/after map
readings are compared against the plan's target and the field's own ladder
law, and the measured delta is what the record shows.  Wrong direction or no
movement → UNVERIFIED (spoken, flagged), never dressed up as progress.

The verdict ladder pinned here (lane-owned vocabulary — the honest middle):

  VERIFIED    sign(delta) matches sign(target − before) with |delta| ≥ γ,
              OR the achieved reading sits AT the target within γ (the
              lamp reads the AT-TARGET arrival even though the float
              missed it — rung-law tie, gap spoken "at-target within γ");
  COASTED     right direction, |delta| < γ = 0.0118 (Law 206) — technically
              moved, physically noise; named, never claimed as healing;
  UNVERIFIED  wrong direction or no motion (incl. sub-floor wrong-lean);
  REGRESSED   measured motion AWAY from the target (named harder);
  UNMEASURED  a MISSING or ABSENT-marker reading in either map (the bed
              never compares a number to a ghost), or an unparseable
              target_state grammar (never guessed).

These five are NEW lane vocabulary beside ``phibed.campaign.VERDICT_CODES``
(which carries the provenance class [VERIFIED]/[PREDICTED]/[DECLARED]/
[MEASURED]); the distinction is asserted below so the two never blur.

γ = 0.0118 and C_TARGET = 0.95 are IMPORTED from the phibed namespace
(Law 206 / the coherence-target law) — never re-spelled literals here.

NOTE on the plan sketch: its ``r["heart"]["delta"]`` reads through the
implementation contract's ``r["structures"]["heart"]["delta"]``.

ENV ISOLATION: the root conftest isolates ``PHIBED_FIELD_STATE`` tree-wide;
this lane is a PURE comparator — the SessionMaps it builds for the adapter
test are constructed in memory (constructor = the Law-171 sweep only, no
store IO), so no extra env fixtures are required.
"""
from __future__ import annotations

import ast
import inspect

import pytest

from phibed import C_TARGET, GAMMA, PHI_INV
from phibed.session_map import SessionMap, normalize_reading


# -- the T03 SessionMap construction patterns (test_session_map.py shape) ----
def _room_dict() -> dict:
    """A minimal-but-real room half (the build_room_map shape, trimmed)."""
    return {
        "kappa": 0.0,  # the Law-0030 classical limit — a CONTROL, not a reading
        "boundaries": {"bounded": True, "first_tap_m": 14.9896229,
                       "last_tap_m": 22.4844344, "delay_spread_m": 7.4948114},
        "coherence_transport": {
            "law": "Law 189", "n_reflectors": 2,
            "reflectors": [
                {"tap": 2, "range_m": 14.9896229, "power": 1.0,
                 "law189_fidelity": 0.29, "coherence": 0.29},
                {"tap": 3, "range_m": 22.4844344, "power": 0.6,
                 "law189_fidelity": 0.20, "coherence": 0.12},
            ],
        },
        "declaration": "the room map is the coherence ledger (Law 189)",
    }


def _body_dict(readings: dict) -> dict:
    """A minimal-but-real body half: {name: rung_coherence} → structures.

    ``None`` readings ride the REAL T03 path: the constructor's Law-171
    sweep hardens them to the φ-floor marker sibling form.
    """
    return {
        "schema": "phibed/session-map-body-v1",
        "n_structures": len(readings),
        "structures": [
            {"name": name, "concept_id": f"FMA{name.upper()}",
             "primary_rung": 5, "rung_coherence": coh}
            for name, coh in readings.items()
        ],
    }


def _map(readings: dict) -> SessionMap:
    """A real joint SessionMap from plain per-structure readings (T03 pattern)."""
    return SessionMap(room=_room_dict(), body=_body_dict(readings),
                      roster=["operator"], created_ts=1000.0, tick=1000.0)


# -- 1&2. the plan's verbatim semantics ---------------------------------------
def test_after_map_moves_in_planned_direction():
    """PLAN-VERBATIM: heart 0.749654 → 0.949966 against heal_to_0.95 (rung 5)
    → measured delta > 0 and VERIFIED.  0.949966 sits within γ of 0.95, so
    the lamp reads the AT-TARGET arrival and speaks 'at-target within γ'."""
    from phibed.verify_delta import verify
    before = {"heart": 0.749654}
    after = {"heart": 0.949966}
    plan = {"heart": {"target_state": "heal_to_0.95", "rung": 5}}
    r = verify(before, after, plan)
    heart = r["structures"]["heart"]  # the sketch's r["heart"], through the contract
    assert heart["delta"] > 0
    assert heart["verdict"] == "VERIFIED"
    assert r["verdict"] == "VERIFIED"
    # the measured delta is SHOWN, the rung-law tie is SPOKEN
    assert "at-target within γ" in heart["spoken"]
    assert abs(heart["gap_to_target"] - 3.4e-05) < 1e-9
    assert heart["before"] == pytest.approx(0.749654)
    assert heart["after"] == pytest.approx(0.949966)
    assert heart["target"] == pytest.approx(0.95)
    assert heart["rung"] == 5
    # the carried law faces (imported constants, exact)
    assert r["C_TARGET"] == C_TARGET == 0.95
    assert r["gamma"] == GAMMA == 0.0118
    assert "0.95" in r["spoken"]


def test_wrong_direction_is_unverified_not_asserted():
    """PLAN-VERBATIM SEMANTICS: delta negative against a heal target →
    UNVERIFIED + spoken + flagged, NEVER asserted as progress.  (Sub-floor
    wrong-direction motion, |delta| < γ — a real measured RETREAT, |delta| ≥ γ,
    is named harder: REGRESSED, the next test.)"""
    from phibed.verify_delta import verify
    before = {"heart": 0.85}
    after = {"heart": 0.845}
    plan = {"heart": {"target_state": "heal_to_0.95", "rung": 5}}
    r = verify(before, after, plan)
    heart = r["structures"]["heart"]
    assert heart["delta"] < 0
    assert abs(heart["delta"]) < GAMMA
    assert heart["verdict"] == "UNVERIFIED"
    assert "UNVERIFIED" in heart["spoken"]
    assert heart["spoken"]  # the face is SPOKEN, not silent
    assert r["verdict"] == "UNVERIFIED"


# -- 3. REGRESSED is named harder ----------------------------------------------
def test_moving_away_is_named_regressed():
    """Measured motion AWAY from the target is REGRESSED — said plainly,
    harder than a mere 'unverified': the plan's move went backwards."""
    from phibed.verify_delta import verify
    r = verify({"heart": 0.70}, {"heart": 0.62},
               {"heart": {"target_state": "heal_to_0.95"}})
    heart = r["structures"]["heart"]
    assert heart["delta"] == pytest.approx(-0.08)
    assert heart["verdict"] == "REGRESSED"
    assert "REGRESSED" in heart["spoken"]
    assert r["verdict"] == "REGRESSED"


# -- 4. COASTED: the honest middle verdict -------------------------------------
def test_sub_floor_right_direction_motion_is_coasted():
    """Right direction, |delta| = 0.005 < γ = 0.0118 → COASTED: technically
    moved, physically noise — the γ threshold is NAMED in the speech, and
    the per-structure lamp stays COASTED even though the aggregate reads
    VERIFIED (all VERIFIED/COASTED → VERIFIED; the spoken face carries the
    coast count so nothing is dressed up silently)."""
    from phibed.verify_delta import verify
    r = verify({"heart": 0.700000}, {"heart": 0.705000},
               {"heart": {"target_state": "heal_to_0.95"}})
    heart = r["structures"]["heart"]
    assert heart["delta"] == pytest.approx(0.005)
    assert heart["verdict"] == "COASTED"
    assert "COASTED" in heart["spoken"]
    assert "0.0118" in heart["spoken"]  # γ named, imported value
    assert r["verdict"] == "VERIFIED"  # aggregate lamp per contract
    assert "COASTED" in r["spoken"]  # ...and the aggregate SPEAKS the coast


# -- 5. UNMEASURED: ghosts are never compared -----------------------------------
def test_missing_before_face_is_unmeasured():
    """A MISSING reading in the before map → UNMEASURED, the missing face
    SPOKEN — the bed never compares a number to a ghost."""
    from phibed.verify_delta import verify
    r = verify({}, {"heart": 0.80}, {"heart": {"target_state": "heal_to_0.95"}})
    heart = r["structures"]["heart"]
    assert heart["verdict"] == "UNMEASURED"
    assert heart["delta"] is None
    assert heart["measured"] is False
    assert "before" in heart["spoken"].lower()
    assert r["verdict"] == "MEASURE_PARTIAL"


def test_absent_marker_shapes_are_unmeasured():
    """The φ-floor ABSENT-markers — the REAL shapes session_map emits — are
    UNMEASURED with absence SPOKEN.  Two real shapes are accepted:

      * the hardened MAP-BODY sibling form  {"coherence": PHI_INV,
        "absent_spoken": True}  (what _harden_readings stores), and
      * the raw normalize_reading record  {"value": PHI_INV,
        "absent_spoken": True}.
    """
    from phibed.verify_delta import verify
    plan = {"heart": {"target_state": "heal_to_0.95"}}
    # the map-body sibling shape (the REAL stored form)
    r = verify({"heart": 0.70},
               {"heart": {"coherence": PHI_INV, "absent_spoken": True}}, plan)
    heart = r["structures"]["heart"]
    assert heart["verdict"] == "UNMEASURED"
    assert "absent" in heart["spoken"].lower()
    # the raw normalize_reading product, fed straight from the source
    marker = normalize_reading(None)
    assert marker == {"value": PHI_INV, "absent_spoken": True}
    r2 = verify({"heart": marker}, {"heart": 0.80}, plan)
    assert r2["structures"]["heart"]["verdict"] == "UNMEASURED"
    assert r2["verdict"] == "MEASURE_PARTIAL"
    # the normalized record must NOT be mistaken for a 0.618... READING face
    assert "absent" in r2["structures"]["heart"]["spoken"].lower()


def test_garbage_target_grammar_is_never_guessed():
    """An unknown target grammar → UNMEASURED with the GRAMMAR NAMED —
    the comparator never guesses what 'eternal_flourish' meant."""
    from phibed.verify_delta import verify
    r = verify({"heart": 0.70}, {"heart": 0.80},
               {"heart": {"target_state": "eternal_flourish"}})
    heart = r["structures"]["heart"]
    assert heart["verdict"] == "UNMEASURED"
    assert "eternal_flourish" in heart["spoken"]
    assert heart["target"] is None


# -- 5b. non-str plan keys speak STRING keys (no aggregate crash) ---------------
def test_non_string_plan_keys_are_judged_as_strings():
    """An int-keyed plan ({3: step}) is judged under str(key): the
    structures table AND every aggregate join (the ghost join and the
    away join) speak STRINGS — a verdict comes back, never a TypeError
    (the lane speaks every junk type, this one included).  Three probes:
    the UNMEASURED face (exercises the ghost join), the MEASURED face,
    and the REGRESSED face (exercises the away join).  Also pins the
    'measured' insurance key on both sides of the ladder."""
    from phibed.verify_delta import verify
    step = {"target_state": "heal_to_0.9", "rung": 5}
    # UNMEASURED: before missing → MEASURE_PARTIAL joins the (string) name
    r = verify({}, {"3": 0.85}, {3: dict(step)})
    assert list(r["structures"].keys()) == ["3"]
    assert r["structures"]["3"]["verdict"] == "UNMEASURED"
    assert r["structures"]["3"]["measured"] is False
    assert r["verdict"] == "MEASURE_PARTIAL"
    assert "3" in r["spoken"]
    # MEASURED: the maps are keyed by the same STRING the plan keys speak
    r2 = verify({"3": 0.70}, {"3": 0.85}, {3: dict(step)})
    assert r2["structures"]["3"]["verdict"] == "VERIFIED"
    assert r2["structures"]["3"]["measured"] is True
    assert r2["verdict"] == "VERIFIED"
    # REGRESSED: the aggregate's away-join also speaks strings
    r3 = verify({"3": 0.85}, {"3": 0.70}, {3: dict(step)})
    assert r3["verdict"] == "REGRESSED"
    assert "3" in r3["spoken"]


# -- 6. the aggregate ladder -----------------------------------------------------
def test_aggregate_verdict_ladder():
    """all VERIFIED/COASTED → VERIFIED; any REGRESSED → REGRESSED; mixed
    VERIFIED/UNVERIFIED → PARTIAL with COUNTS; any UNMEASURED →
    MEASURE_PARTIAL naming which; an empty plan measures nothing."""
    from phibed.verify_delta import verify
    heal = lambda n: {n: {"target_state": "heal_to_0.95"}}  # noqa: E731

    # all-good (one clean mover, one coaster) → VERIFIED
    r = verify({"heart": 0.70, "lung": 0.80},
               {"heart": 0.85, "lung": 0.8060},  # lung delta 0.006 < γ
               {"heart": heal("heart")["heart"],
                "lung": heal("lung")["lung"]})
    assert r["verdict"] == "VERIFIED"

    # regressed mix → REGRESSED (regression outranks everything measured)
    r = verify({"heart": 0.70, "lung": 0.80},
               {"heart": 0.85, "lung": 0.70},
               {"heart": heal("heart")["heart"],
                "lung": heal("lung")["lung"]})
    assert r["verdict"] == "REGRESSED"

    # mixed VERIFIED / UNVERIFIED → PARTIAL, counts NAMED (knee drifts
    # AGAINST the plan, sub-floor |δ| < γ — unverified, not regressed)
    r = verify({"heart": 0.70, "knee": 0.60},
               {"heart": 0.90, "knee": 0.599},
               {"heart": heal("heart")["heart"],
                "knee": heal("knee")["knee"]})
    assert r["verdict"] == "PARTIAL"
    assert "1/2" in r["spoken"]
    assert r["structures"]["heart"]["measured"] is True

    # any UNMEASURED → MEASURE_PARTIAL, the unmeasured structure SPOKEN
    r = verify({"heart": 0.70, "spleen": 0.50}, {"heart": 0.90},
               {"heart": heal("heart")["heart"],
                "spleen": heal("spleen")["spleen"]})
    assert r["verdict"] == "MEASURE_PARTIAL"
    assert "spleen" in r["spoken"]

    # an empty plan measures NOTHING (vacuous VERIFIED would be a dressing)
    r = verify({}, {}, {})
    assert r["verdict"] == "UNMEASURED"
    assert r["structures"] == {}


# -- 7. both reading faces accepted --------------------------------------------
def test_plain_number_and_coherence_nested_both_accepted():
    """A plain float and a {'coherence': x} nested record yield the IDENTICAL
    measured verdict — the comparator accepts both map bodies honestly."""
    from phibed.verify_delta import verify
    plan = {"heart": {"target_state": "heal_to_0.95", "rung": 5}}
    plain = verify({"heart": 0.749654}, {"heart": 0.949966}, plan)
    nested = verify({"heart": {"coherence": 0.749654}},
                    {"heart": {"coherence": 0.949966}}, plan)
    assert plain["structures"]["heart"]["verdict"] == "VERIFIED"
    assert plain == nested  # same measurements, same everything


# -- 8. the wire face: verify_from_sessions --------------------------------------
def test_verify_from_sessions_adapter():
    """Two REAL SessionMaps (T03 construction) → the same verdict as the
    inline dicts; and a genuinely ABSENT map reading (hardened to the
    φ-floor marker by the constructor's Law-171 sweep) surfaces as
    UNMEASURED through the adapter."""
    from phibed.verify_delta import verify, verify_from_sessions
    plan = {"heart": {"target_state": "heal_to_0.95", "rung": 5}}

    sm_before = _map({"heart": 0.749654})
    sm_after = _map({"heart": 0.949966})
    from_session = verify_from_sessions(sm_before, sm_after, plan)
    inline = verify({"heart": 0.749654}, {"heart": 0.949966}, plan)
    assert from_session == inline
    assert from_session["verdict"] == "VERIFIED"

    # the absent path through a REAL map: rung_coherence None is hardened by
    # SessionMap.__post_init__ to the φ-floor marker (Law 171) — the adapter
    # carries the marker and the verdict speaks the absence.
    sm_ghost = _map({"heart": None})
    ghost = verify_from_sessions(sm_before, sm_ghost, plan)
    gh = ghost["structures"]["heart"]
    assert gh["verdict"] == "UNMEASURED"
    assert "absent" in gh["spoken"].lower()

    # the adapter is THIN: a non-SessionMap is refused, naming the face
    with pytest.raises(TypeError) as err:
        verify_from_sessions({"heart": 0.7}, sm_after, plan)
    assert "SessionMap" in str(err.value)


# -- 9. PURITY: no IO, no clock (inspection + constants only) --------------------
def test_module_is_pure_no_io_no_clock():
    """The comparator is a PURE lane: its imports and calls touch no IO and
    no clock — AST inspection over the module source, constants aside."""
    import phibed.verify_delta as vd

    tree = ast.parse(inspect.getsource(vd))
    modules = set()
    calls = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module.split(".")[0])
        elif isinstance(node, ast.Call):
            fn = node.func
            if isinstance(fn, ast.Name):
                calls.add(fn.id)
            elif isinstance(fn, ast.Attribute):
                calls.add(fn.attr)
    forbidden_modules = {"time", "datetime", "os", "io", "random", "socket",
                         "urllib", "pathlib", "subprocess", "tempfile",
                         "shutil", "json"}
    assert not (modules & forbidden_modules), sorted(modules & forbidden_modules)
    forbidden_calls = {"open", "getenv", "environ", "perf_counter",
                       "monotonic", "time", "time_ns", "mkdir", "save",
                       "write_text", "read_text", "unlink", "remove"}
    assert not (calls & forbidden_calls), sorted(calls & forbidden_calls)


# -- the vocabulary stays distinct ---------------------------------------------
def test_lane_verdicts_distinct_from_provenance_codes():
    """The five lane verdicts are NEW vocabulary beside the provenance
    VERDICT_CODES — the provenance class wears brackets ([VERIFIED] et al.,
    the record-carry seals); the lane's verdicts are bare states.  The two
    honesties never blur into one set."""
    from phibed.campaign import VERDICT_CODES
    from phibed import verify_delta as vd
    lane = {vd.V_VERIFIED, vd.V_COASTED, vd.V_UNVERIFIED, vd.V_REGRESSED,
            vd.V_UNMEASURED}
    assert lane.isdisjoint(set(VERDICT_CODES))  # bare VERIFIED != [VERIFIED]
    assert "[VERIFIED]" in VERDICT_CODES and vd.V_VERIFIED == "VERIFIED"


# -- the γ-coasting threshold, proven in numbers ---------------------------------
def test_gamma_threshold_boundaries():
    """The γ floor is the φ-ground of motion: δ = γ itself is REAL measured
    motion (VERIFIED), δ just below γ is COASTED — the imported constant
    carries the line, the numbers prove it."""
    from phibed.verify_delta import verify
    plan = {"heart": {"target_state": "heal_to_0.95"}}
    at = verify({"heart": 0.80}, {"heart": 0.80 + GAMMA}, plan)
    assert at["structures"]["heart"]["verdict"] == "VERIFIED"
    under = verify({"heart": 0.80}, {"heart": 0.80 + GAMMA - 1e-9}, plan)
    assert under["structures"]["heart"]["verdict"] == "COASTED"
