# phibed/tests/test_nanoid_roster.py
# -*- coding: utf-8 -*-
"""The NANOID ROSTER + CENSUS (T07; LC-07; DoD Stage 4 accounting / S5
close-out).

The owner's accounting law (verbatim intent): every nanoid the bed sends
gets a row and a fate. Nothing is issued into the void; the swarm must
BALANCE — served + owed == granted (Law 7) — and the census proves the
dose crossed both ways: ``census_balanced()`` → out == in, sealed as a
``nanoid-census`` receipt when the working set closes. Digit 0 NEVER
issues: φ replaces zero — an address with digit 0 is not an address in
this physics; the refusal is SPOKEN at issuance (``R2_NANOID_ZERO_REFUSED``),
never a silent clamp.

THE COUNTS COLUMNS (settled against the campaign's own contracts): T07's
probe pins one mid-flight nanoid at ``{"out": 1, "in": 0}``; the T11
recall contract pins three recalled working nanoids at
``{"out": 3, "in": 3}`` — together they fix ``out`` = the GRANTED column
(every row this roster issued, ever) and ``in`` = the SERVED column
(rows RETURNED). Balance ⇔ out == in ⇔ owed (granted − served) == 0 ⇔
every issued soul came home.

TESTS:

 1. plan-verbatim: issue → ISSUED; IN_FLIGHT → WORKING; out=1/in=0;
 2. plan-verbatim: digit 0 refused, ``R2_NANOID_ZERO_REFUSED`` in the str;
 3. the state ladder is FORWARD ONLY (backward/sideways/skip/unknown refused);
 4. bound-map transition events stamp map_tick + map_sha (captured ONCE);
    an unbound roster stamps ``"map-unbound"`` — spoken;
 5. a balanced census SEALS a ``nanoid-census`` receipt through a sealer;
 5b. the sealer may be a real (chain-isolated) ``ReceiptChain``;
 5c. a NO-sealer balanced close SPEAKS its unsealed state on the returned
    report — the Law-171 utterance is observable at the call site, never
    a dead write inside a frame nobody hands back; both faces carry
    ``report`` (the DoD-S6 UI symmetry);
 6. an unbalanced close is REFUSED with the typed census refusal, counts spoken;
 7. save/load roundtrips the ledger exactly and appends FORWARD after reload;
 8. the id mint is collision-proof (identical issuances → distinct ids)
    and deterministic (the same sequence re-mints byte-identically);
 9. the store dir is campaign-anchored, env-overridable (never live files);
 10. the whole unlawful-address family (None/float/bool/out-of-alphabet
     digits, rung 0) is refused under the same spoken law;
 11. the load face accepts T08's rider events (``packet_sha256`` dispatch
     records bolt onto the same rows) — transition-shaped events still
     validated, count AND ladder order, and a reordered ladder refuses;
 12. duplicate nanoid ids and a floating (absent) plan_id in the store
     refuse as malformed;
 13. a disk-corrupted address (digit 0 / rung 0 / non-int) refuses at load
     through the SAME gate issuance uses (single source of the law);
 14. the terminal rung SPEAKS ``top rung`` — never interpolates None;
 15. the default store filename is content-tied (the ledger digest rides
     the stem — same-plan same-count rosters never clobber);
 16/17. ``record()`` — the T08 rider-append face (sanctioned by the T07
     judge's rider grammar): opaque dict riders land VERBATIM via the
     lane's API, the ladder + census untouched, and the unlawful rider
     family (unknown nid / non-dict / a smuggled ``state`` key) is
     refused with the ledger holding its breath.

 T09 — LIVE MAP TICKS OVER THE WORKING SWARM (map freshness rides the
 census, DoD Stage 4): the owner's words — the echolocation map stays
 live the whole session, so the bed knows where every nanoid is at every
 moment. The judgment is LAZY-BY-DESIGN: a transition stamps WHICH map
 it saw once (T07 capture-once); the flag judges that recorded deed
 against the LIVING map's current tick AT READ time (budget =
 ``LIVE_BUDGET_S`` = 30.0, imported from session_map, never retyped):

 18. a WORKING row's flag judged at read: fresh under the tick it
     stamped; stale once the living tick trails past the budget (the
     watchdog's refresh enters as an injected ``touch`` — no sleeps);
     exactly AT the budget still fresh (the strictly-past law);
 19. the OR-branch: a bound map that itself reads ``is_stale()`` at
     read time flags every stamped row even at ZERO lag (a dying map
     makes every witness stale);
 19b. the duck-map degradation arm: a bound map WITHOUT an ``is_stale``
     face is judged by the lag clause ALONE (fresh within budget, stale
     past it — nothing invented for the missing face), and the judged
     faces wobble no fact (the digest is byte-stable across reads);
 20. an unbound roster's rows carry ``map_stale_flag: None`` with
     ``"map-unbound"`` SPOKEN (absent is spoken — never a silent False);
 21. ``census_face()`` — the mixed-state census: stale list, map_state,
     Law-7 counts spread VERBATIM from ``counts()`` (arithmetic frozen);
 22. the census-close receipt gains ``map_state`` + ``map_stale``
     ADDITIVELY (every legacy key/key-value survives; the sealed report
     carries the same keys);
 23. an ISSUED-not-marked row is judged from its ISSUE event's stamp;
 24. the flag is a VIEW: flagging/census faces touch NOTHING (the
     append-only ledger and its digest stand inviolate).

ENV ISOLATION: every test points the roster store at a per-test tmp dir
via ``PHIBED_NANOID_ROSTER_DIR`` (the ``test_session_map`` fixture
pattern) — the live ``datasets/`` files are never touched.
"""
from __future__ import annotations

import json
import re

import pytest

from phibed.nanoid.roster import (
    DEFAULT_STORE,
    IN_FLIGHT,
    ISSUED,
    RETURNED,
    R2_NANOID_CENSUS_UNBALANCED_REFUSED,
    R2_NANOID_TRANSITION_REFUSED,
    R2_NANOID_ZERO_REFUSED,
    STATE_ORDER,
    WORKING,
    CensusUnbalancedRefused,
    Roster,
    RosterStoreError,
    TransitionRefused,
    store_dir,
)
from phibed.session_map import LIVE_BUDGET_S, SessionMap


@pytest.fixture(autouse=True)
def _isolated_roster_env(tmp_path, monkeypatch):
    """Per-test roster store dir (never the live files)."""
    monkeypatch.setenv("PHIBED_NANOID_ROSTER_DIR",
                       str(tmp_path / "nanoid_rosters"))


def _room_dict(**overrides) -> dict:
    """A minimal-but-real room half (the ``test_session_map`` pattern)."""
    room = {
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
        "detected": {"count": 0, "sources": []},
        "declaration": "the room map is the coherence ledger (Law 189)",
    }
    room.update(overrides)
    return room


def _body_dict(**overrides) -> dict:
    """A minimal-but-real body half (the ``test_session_map`` pattern)."""
    body = {
        "schema": "phibed/session-map-body-v1",
        "n_structures": 1,
        "structures": [
            {"name": "heart", "concept_id": "FMA7088", "primary_rung": 5,
             "rung_coherence": 0.75},
        ],
    }
    body.update(overrides)
    return body


# -- 1. the plan-verbatim probe: issue → forward ladder → census ---------------
def test_issue_transition_and_census_row():
    from phibed.nanoid.roster import Roster
    r = Roster(plan_id="P1")
    nid = r.issue(step_seq=1, technique="ping_listen", rung=5, digit=4,
                  structure="heart", variant="external-heal")
    assert r.row(nid)["state"] == "ISSUED"
    r.mark(nid, "IN_FLIGHT"); r.mark(nid, "WORKING")
    assert r.counts()["out"] == 1 and r.counts()["in"] == 0


# -- 2. the plan-verbatim law: digit 0 never issues ----------------------------
def test_digit_zero_never_issues():                # our law, enforced at issuance
    import pytest
    from phibed.nanoid.roster import Roster, R2_NANOID_ZERO_REFUSED
    with pytest.raises(Exception, match=R2_NANOID_ZERO_REFUSED):
        Roster(plan_id="P").issue(step_seq=1, technique="ping_listen",
                                  rung=5, digit=0, structure="heart",
                                  variant="external-heal")


# -- 3. the forward-only ladder -------------------------------------------------
def test_states_only_advance_forward():
    """The ladder ISSUED → IN_FLIGHT → WORKING → RETURNED is crossed one
    rung at a time: sideways (same state), backward, stage-skipping, and
    unknown states all raise the typed ``R2_NANOID_TRANSITION_REFUSED``
    naming from→to; the NEXT rung always advances, and a walked nanoid
    comes home balancing the census (out == in)."""
    r = Roster(plan_id="P3")
    nid = r.issue(step_seq=1, technique="ping_listen", rung=5, digit=4,
                  variant="external-heal", structure="heart")

    # sideways: the rung never walks twice
    with pytest.raises(TransitionRefused) as sideways:
        r.mark(nid, ISSUED)
    assert R2_NANOID_TRANSITION_REFUSED in str(sideways.value)
    assert "ISSUED" in str(sideways.value)

    r.mark(nid, IN_FLIGHT)

    # backward: a nanoid's story never falls
    with pytest.raises(TransitionRefused) as back:
        r.mark(nid, ISSUED)
    assert R2_NANOID_TRANSITION_REFUSED in str(back.value)
    msg = str(back.value)
    assert "IN_FLIGHT" in msg and "ISSUED" in msg

    # skipping: every stage is crossed, never jumped
    with pytest.raises(TransitionRefused) as skip:
        r.mark(nid, RETURNED)
    assert R2_NANOID_TRANSITION_REFUSED in str(skip.value)

    # unknown state: the ladder has exactly four rungs
    with pytest.raises(TransitionRefused) as unknown:
        r.mark(nid, "TRANSMUTED")
    assert R2_NANOID_TRANSITION_REFUSED in str(unknown.value)

    # the forward walk completes; the soul comes home and the census balances
    r.mark(nid, WORKING)
    assert r.row(nid)["state"] == WORKING
    r.mark(nid, RETURNED)
    assert r.row(nid)["state"] == RETURNED
    assert r.counts() == {"out": 1, "in": 1}
    assert r.census_balanced() is True


# -- 4. the transition-event stamps (map-bound vs map-unbound) ------------------
def test_transition_events_stamp_tick_when_map_bound():
    """With a bound SessionMap, every transition event carries the map's
    tick + sha CAPTURED ONCE at the stamping instant (the roster is a
    reader, never a map-writer; a later ``touch`` evolves the map but
    never rewrites a past stamp). Without a map the event says
    ``"map-unbound"`` — spoken, never a silent zero (Law 171)."""
    from phibed.session_map import SessionMap

    sm = SessionMap(room=_room_dict(), body=_body_dict(),
                    roster=["operator"], created_ts=1000.0, tick=1700.0)
    r = Roster(plan_id="P4", map=sm)
    nid = r.issue(step_seq=1, technique="ping_listen", rung=5, digit=4,
                  variant="external-heal", structure="heart")

    issued_ev = r.row(nid)["events"][0]
    assert issued_ev["state"] == ISSUED
    assert issued_ev["map_tick"] == 1700.0
    assert issued_ev["map_sha"] == sm.sha256

    r.mark(nid, IN_FLIGHT)
    sha_before_working = sm.sha256          # the map has not been touched yet
    r.mark(nid, WORKING)
    ev = r.row(nid)["events"][-1]
    assert ev["state"] == WORKING
    assert ev["map_tick"] == 1700.0
    assert ev["map_sha"] == sha_before_working

    # CAPTURE-ONCE: ticking the map afterwards must not rewrite the stamp
    sm.touch(2000.0)
    assert sm.tick == 2000.0
    assert r.row(nid)["events"][-1]["map_tick"] == 1700.0
    assert r.row(nid)["events"][-1]["map_sha"] == sha_before_working

    # the unbound face: the absence of a map is SPOKEN on every event
    u = Roster(plan_id="P4-unbound")
    uid = u.issue(step_seq=1, technique="ping_listen", rung=5, digit=4,
                  variant="external-heal", structure="heart")
    u.mark(uid, IN_FLIGHT)
    uev = u.row(uid)["events"][-1]
    assert uev["map_tick"] == "map-unbound"
    assert "map_sha" not in uev
    # the map was never mutated by the roster (read-only capture, thread law)
    assert sm.tick == 2000.0 and sm.created_ts == 1000.0


# -- 5. the balanced census seals a nanoid-census receipt ------------------------
def test_census_close_balanced_seals():
    """issue → … → RETURNED, then ``close(sealer)``: the balanced census is
    TRUE and a ``nanoid-census`` report reaches the sealer carrying the
    plan id, the counts, and the full event-ledger hash; the returned
    receipt is what the sealer handed back."""
    seals = []

    def sealer(report):
        seals.append(report)
        return {"seq": 1, "hash": "stubbed", "report": report}

    r = Roster(plan_id="P5")
    nid = r.issue(step_seq=1, technique="ping_listen", rung=5, digit=4,
                  variant="external-heal", structure="heart")
    r.mark(nid, IN_FLIGHT)
    r.mark(nid, WORKING)
    r.mark(nid, RETURNED)

    out = r.close(receipt_sealer=sealer)
    assert out["balanced"] is True
    assert out["counts"] == {"out": 1, "in": 1}
    assert r.census_balanced() is True
    assert len(out["ledger_sha256"]) == 64

    assert len(seals) == 1
    report = seals[0]
    assert report["kind"] == "nanoid-census"
    assert report["plan_id"] == "P5"
    assert report["counts"] == {"out": 1, "in": 1}
    assert report["balanced"] is True
    assert report["ledger_sha256"] == out["ledger_sha256"]
    assert report["model"]["physics"] == "classical"
    assert out["receipt"] == {"seq": 1, "hash": "stubbed", "report": report}
    # IMPORTANT-1 closure: the census report RIDES THE RETURN — the sealed
    # frame and the returned frame are the same truth (DoD-S6 UI symmetry),
    # and no absence-speech is welded onto a report that WAS sealed.
    assert out["report"] == seals[0]
    assert "sealer" not in out["report"]


# -- 5c. the no-sealer close SPEAKS (Law 171: observable, never a dead write) ---
def test_census_close_no_sealer_speaks():
    """Without a sealer the balanced census STILL returns its report — with
    the ``report["sealer"]`` speech reachable at the call site (the old
    bug: the utterance landed inside a dict that never came back — a
    silent absence, forbidden by this lane's own doctrine)."""
    r = Roster(plan_id="P5c")
    nid = r.issue(step_seq=1, technique="ping_listen", rung=5, digit=4,
                  variant="external-heal", structure="heart")
    for st in (IN_FLIGHT, WORKING, RETURNED):
        r.mark(nid, st)
    out = r.close()
    assert out["balanced"] is True
    assert out["receipt"] is None
    report = out["report"]
    assert report["kind"] == "nanoid-census"
    assert report["counts"] == {"out": 1, "in": 1}
    speech = report["sealer"]
    assert "none bound" in speech.lower()
    assert "unsealed" in speech.lower()


# -- 5b. the sealer may be the real (chain-isolated) ReceiptChain ----------------
def test_census_close_seals_through_real_chain(tmp_path):
    """The CLI/chain pattern: pass a real ``ReceiptChain`` — ``close`` routes
    through its ``.append`` and the SEALED receipt lands in the chain file,
    readable back from disk with the ``nanoid-census`` kind."""
    from phibed.receipts.chain import ReceiptChain

    chain = ReceiptChain(tmp_path / "chain.jsonl")
    r = Roster(plan_id="P5b")
    nid = r.issue(step_seq=1, technique="ping_listen", rung=2, digit=7,
                  variant="external-heal", structure="lung")
    r.mark(nid, IN_FLIGHT)
    r.mark(nid, WORKING)
    r.mark(nid, RETURNED)

    out = r.close(receipt_sealer=chain)
    assert out["balanced"] is True
    assert out["receipt"]["hash"]          # sealed: a real receipt envelope

    lines = [ln for ln
             in (tmp_path / "chain.jsonl").read_text(
                 encoding="utf-8").splitlines() if ln.strip()]
    tail = json.loads(lines[-1])
    assert tail["report"]["kind"] == "nanoid-census"
    assert tail["report"]["plan_id"] == "P5b"
    assert tail["report"]["counts"] == {"out": 1, "in": 1}
    assert tail["input"]["sha256"] is None    # report-only (no WAV binding)


# -- 6. the unbalanced close is refused, counts spoken ---------------------------
def test_census_close_unbalanced_refused():
    """One nanoid still WORKING → ``close`` raises the typed
    ``R2_NANOID_CENSUS_UNBALANCED_REFUSED`` with BOTH counts spoken (Law 7:
    served + owed == granted does not balance, so the set cannot close)."""
    r = Roster(plan_id="P6")
    nid = r.issue(step_seq=1, technique="ping_listen", rung=5, digit=4,
                  variant="external-heal", structure="heart")
    r.mark(nid, IN_FLIGHT)
    r.mark(nid, WORKING)

    with pytest.raises(CensusUnbalancedRefused) as caught:
        r.close()
    msg = str(caught.value)
    assert R2_NANOID_CENSUS_UNBALANCED_REFUSED in msg
    assert "out=1" in msg and "in=0" in msg
    assert r.census_balanced() is False


# -- 7. persistence: save → load roundtrips; the ledger appends forward ----------
def test_roundtrip_save_load(tmp_path):
    """save → load → the rows come back EQUAL (addresses, states, events),
    the counts agree, and the reloaded roster keeps APPENDING FORWARD: the
    mint counter returns with the rows (no re-minted duplicate) and the
    state ladder continues."""
    r = Roster(plan_id="PX")
    n1 = r.issue(step_seq=1, technique="ping_listen", rung=3, digit=2,
                 variant="external-heal", structure="lung")
    n2 = r.issue(step_seq=2, technique="soak_pulse", rung=7, digit=9,
                 variant="deep-sweep", structure="liver")
    r.mark(n1, IN_FLIGHT)
    r.mark(n1, WORKING)
    r.mark(n1, RETURNED)
    r.mark(n2, IN_FLIGHT)

    path = r.save()                     # the env-pointed default dir
    assert path.is_file()
    assert path.parent == store_dir()

    r2 = Roster.load(path)
    assert r2.plan_id == "PX"
    assert r2.rows() == r.rows()                  # rows equal, events intact
    assert r2.row(n1)["events"] == r.row(n1)["events"]
    assert r2.counts() == r.counts() == {"out": 2, "in": 1}

    # append continues FORWARD after the reload
    r2.mark(n2, WORKING)
    assert r2.row(n2)["state"] == WORKING
    n3 = r2.issue(step_seq=3, technique="trace", rung=1, digit=1,
                  variant="light", structure="skin")
    assert n3 not in (n1, n2)
    assert r2.counts() == {"out": 3, "in": 1}


# -- 8. the id mint: collision-proof + deterministic ------------------------------
def test_id_collision_proof_counter():
    """Two IDENTICAL issuances are two distinct souls (the monotone counter
    rides the hash material); the same payload sequence re-mints
    BYTE-IDENTICAL ids (deterministic by contract, the LC-17 lesson —
    never wall-clock in the mint); a different payload mints differently.
    Format follows the estate grammar ``PREFIX-HEX`` (cf.
    ``PHIBED-XXXXXXXXXXXX``): ``N-`` + 8 upper-hex."""
    args = dict(step_seq=1, technique="ping_listen", rung=5, digit=4,
                variant="external-heal", structure="heart")
    a = Roster(plan_id="PD")
    n1 = a.issue(**args)
    n2 = a.issue(**args)
    assert n1 != n2                                  # collision-proof
    assert re.fullmatch(r"N-[0-9A-F]{8}", n1)
    assert re.fullmatch(r"N-[0-9A-F]{8}", n2)
    assert len(a.rows()) == 2                        # both rows exist

    b = Roster(plan_id="PD")                          # same plan, same sequence
    m1 = b.issue(**args)
    m2 = b.issue(**args)
    assert (m1, m2) == (n1, n2)                      # deterministic mint

    c = Roster(plan_id="PD")
    k1 = c.issue(step_seq=1, technique="ping_listen", rung=5, digit=4,
                 variant="external-heal", structure="lung")   # different payload
    assert k1 != n1 and k1 != n2


# -- 9. the store dir: campaign-anchored default, env override --------------------
def test_store_dir_campaign_anchor_and_env_override(tmp_path, monkeypatch):
    """``DEFAULT_STORE`` is campaign-root anchored (the
    ``session_map.DEFAULT_STORE`` pattern — parents[1] of THIS file, never
    the process CWD) under ``datasets/live/nanoid_rosters/``;
    ``PHIBED_NANOID_ROSTER_DIR`` overrides it (the fixture points it at
    this test's tmp dir)."""
    assert DEFAULT_STORE.name == "nanoid_rosters"
    assert DEFAULT_STORE.is_absolute()
    from pathlib import Path

    assert DEFAULT_STORE.parents[2].name == Path(__file__).resolve().parents[2].name
    assert DEFAULT_STORE.parents[1].name == "datasets"
    assert DEFAULT_STORE.parents[0].name == "live"
    assert store_dir().is_absolute()
    assert str(tmp_path) in str(store_dir())
    monkeypatch.delenv("PHIBED_NANOID_ROSTER_DIR", raising=False)
    assert store_dir() == DEFAULT_STORE              # the anchored default returns


# -- 10. the whole unlawful-address family ----------------------------------------
def test_unlawful_address_family_refused():
    """Beyond the plan's digit=0: digit ``None``, a non-int digit, a bool,
    a digit outside the 1..9 DBW alphabet, and rung 0 are ALL the same law
    (φ replaces zero — a 0/not-a-digit is not an address); each is refused
    at issuance with ``R2_NANOID_ZERO_REFUSED`` in the str, and NOTHING is
    issued (no row into the void)."""
    good = dict(step_seq=1, technique="ping_listen", rung=5,
                variant="external-heal", structure="heart")
    unlawful = [
        dict(good, digit=0),            # the plan's case: digit 0
        dict(good, digit=None),         # a missing digit is not a digit
        dict(good, digit=4.0),          # non-int digit
        dict(good, digit=True),         # a boolean is not a digit
        dict(good, digit=-3),           # negative: outside the alphabet
        dict(good, digit=10),           # the DBW alphabet ends at 9
        dict(good, digit=4, rung=0),    # rung 0: the standby coast, not a dest
        dict(good, digit=4, rung=None),
        dict(good, digit=4, rung=5.5),
    ]
    r = Roster(plan_id="P10")
    for kwargs in unlawful:
        with pytest.raises(Exception, match=R2_NANOID_ZERO_REFUSED):
            r.issue(**kwargs)
    assert r.rows() == []               # nothing issued into the void


# -- 11. the load face tolerates T08's riders, never a corrupted ladder ----------
def test_load_accepts_t08_rider_events(tmp_path):
    """T08's plan mandate (verbatim): 'record packet_sha256 into the census
    row event log'. The load face therefore counts only TRANSITION-shaped
    events against the ladder; opaque dict riders ride the events list
    verbatim (the later lanes bolt onto the same rows — the module's own
    promise). Corrupting the transition LADDER ORDER still refuses: count
    AND order, both checked, both spoken."""
    r = Roster(plan_id="T08")
    nid = r.issue(step_seq=1, technique="ping_listen", rung=5, digit=4,
                  variant="external-heal", structure="heart")
    r.mark(nid, IN_FLIGHT)
    r.mark(nid, WORKING)
    r.mark(nid, RETURNED)
    path = r.save()

    # inject TWO riders: one interleaved BEFORE WORKING, one at the end —
    # the T08 dispatch-record shape carries a packet_sha256 key.
    doc = json.loads(path.read_text(encoding="utf-8"))
    row = doc["rows"][0]
    row["events"].insert(2, {"directive": "DISPATCH",
                             "packet_sha256": "ab" * 32})
    row["events"].append({"directive": "ACK", "ack_seq": 7})
    rider_path = tmp_path / "with_riders.json"
    rider_path.write_text(json.dumps(doc), encoding="utf-8")

    r2 = Roster.load(rider_path)
    events = r2.row(nid)["events"]
    transitions = [e["state"] for e in events
                   if isinstance(e.get("state"), str)
                   and e["state"] in STATE_ORDER]
    assert transitions == [ISSUED, IN_FLIGHT, WORKING, RETURNED]
    riders = [e for e in events if e.get("state") not in STATE_ORDER
              or not isinstance(e.get("state"), str)]
    assert len(riders) == 2
    assert riders[0]["packet_sha256"] == "ab" * 32   # the T08 record rode
    assert riders[1]["ack_seq"] == 7
    assert r2.row(nid)["state"] == RETURNED
    assert r2.counts() == {"out": 1, "in": 1}
    assert r2.census_balanced() is True
    # tamper evidence unchanged and FULL: the digest covers the whole
    # ledger — riders included — so a rider-bearing store digests
    # DIFFERENTLY from its bare twin (nothing on disk is invisible) and
    # re-saving re-derives the same content-tied name (deterministic).
    assert r2.ledger_sha256() != r.ledger_sha256()
    r2.save()
    assert json.loads(r2.save().read_text(encoding="utf-8"))[
        "rows"][0]["events"] == events
    # ...and a rider-bearing row keeps appending forward
    n2 = r2.issue(step_seq=2, technique="trace", rung=1, digit=1,
                  variant="light", structure="skin")
    assert r2.row(n2)["state"] == ISSUED

    # the corrupted ladder: swapping two transitions' POSITIONS (count is
    # right, order is not) refuses as malformed
    doc_bad = json.loads(path.read_text(encoding="utf-8"))
    ev = doc_bad["rows"][0]["events"]
    ev[0], ev[1] = ev[1], ev[0]          # WORKING before ISSUED
    bad_path = tmp_path / "bad_order.json"
    bad_path.write_text(json.dumps(doc_bad), encoding="utf-8")
    with pytest.raises(RosterStoreError) as bad:
        Roster.load(bad_path)
    assert "malformed" in str(bad.value)
    assert "ladder" in str(bad.value)


# -- 12. duplicate ids / floating plan_id refuse as malformed ---------------------
def test_load_duplicate_id_and_missing_plan_refused(tmp_path):
    """A repeated ``nanoid_id`` row is a corrupt store (an accounting lane
    never double-counts a soul); a store without ``plan_id`` floats
    plan-free (the T06 wall hangs on the field). Both refuse TYPED."""
    base = Roster(plan_id="DUP")
    base.issue(step_seq=1, technique="ping_listen", rung=5, digit=4,
               variant="external-heal", structure="heart")
    path = base.save()
    good_doc = json.loads(path.read_text(encoding="utf-8"))

    doc_dup = json.loads(json.dumps(good_doc))    # deep copy
    doc_dup["rows"].append(json.loads(json.dumps(doc_dup["rows"][0])))
    dup_path = tmp_path / "dup.json"
    dup_path.write_text(json.dumps(doc_dup), encoding="utf-8")
    with pytest.raises(RosterStoreError) as dup:
        Roster.load(dup_path)
    msg = str(dup.value)
    assert "duplicate" in msg.lower()
    assert base.rows()[0]["nanoid_id"] in msg     # the doubled soul, named

    doc_np = json.loads(json.dumps(good_doc))
    del doc_np["plan_id"]
    np_path = tmp_path / "no_plan.json"
    np_path.write_text(json.dumps(doc_np), encoding="utf-8")
    with pytest.raises(RosterStoreError) as noplan:
        Roster.load(np_path)
    assert "plan_id" in str(noplan.value)
    assert "required" in str(noplan.value)


# -- 13. the disk address passes the SAME gate issuance does ----------------------
def test_load_corrupt_address_refused(tmp_path):
    """Single source of the address law: a disk-corrupted ``digit: 0`` /
    ``rung: 0`` / non-int digit / None rung refuses at LOAD through
    :meth:`Roster._validate_address` — the wrapped malformed error still
    carries the issuance gate's ``R2_NANOID_ZERO_REFUSED`` speech."""
    r = Roster(plan_id="ADR")
    r.issue(step_seq=1, technique="ping_listen", rung=5, digit=4,
            variant="external-heal", structure="heart")
    path = r.save()
    good_doc = json.loads(path.read_text(encoding="utf-8"))

    corruptions = [{"digit": 0}, {"rung": 0}, {"digit": "4"},
                   {"rung": None}, {"digit": True}]
    for i, corrupt in enumerate(corruptions):
        doc = json.loads(json.dumps(good_doc))    # fresh deep copy
        doc["rows"][0]["address"].update(corrupt)
        p = tmp_path / f"corrupt_addr_{i}.json"
        p.write_text(json.dumps(doc), encoding="utf-8")
        with pytest.raises(RosterStoreError) as caught:
            Roster.load(p)
        msg = str(caught.value)
        assert "malformed" in msg
        assert R2_NANOID_ZERO_REFUSED in msg      # the same law, spoken

    # the GOOD address loads clean (the gate is strict, not hostile)
    r2 = Roster.load(path)
    assert r2.row(r.rows()[0]["nanoid_id"])["address"]["digit"] == 4


# -- 14. the terminal rung speaks 'top rung' (never a None interpolation) ---------
def test_terminal_rung_speaks_top_rung():
    """Marking PAST the ladder's end (from RETURNED) refuses with the
    terminal truth SPOKEN — 'RETURNED is the top rung' — and never the
    silent-absence interpolation 'the lawful next step from RETURNED is
    None'."""
    r = Roster(plan_id="TOP")
    nid = r.issue(step_seq=1, technique="ping_listen", rung=5, digit=4,
                  variant="external-heal", structure="heart")
    for st in (IN_FLIGHT, WORKING, RETURNED):
        r.mark(nid, st)
    with pytest.raises(TransitionRefused) as top:
        r.mark(nid, WORKING)
    msg = str(top.value)
    assert R2_NANOID_TRANSITION_REFUSED in msg
    assert "top rung" in msg
    assert "None" not in msg                      # no None ever interpolated
    assert r.row(nid)["state"] == RETURNED        # the story holds


# -- 15. the default store filename is content-tied --------------------------------
def test_default_filename_content_tied(tmp_path):
    """Two distinct same-plan rosters at the same row count produce
    DIFFERENT default store files (the ledger digest rides the stem), and
    the name is deterministic given the ledger (resaving the same ledger
    re-derives the same name — the resume contract)."""
    args = dict(step_seq=1, technique="ping_listen", rung=5, digit=4,
                variant="external-heal", structure="heart")
    a = Roster(plan_id="FN")
    a.issue(**args)
    b = Roster(plan_id="FN")
    nb = b.issue(**args)
    b.mark(nb, IN_FLIGHT)               # different ledger, same plan+count
    pa, pb = a.save(), b.save()
    assert pa != pb                     # never clobber
    assert pa.parent == pb.parent == store_dir()
    m = re.fullmatch(r"nanoid_roster_FN-1-([0-9a-f]{8})\.json", pa.name)
    assert m is not None
    assert m.group(1) == a.ledger_sha256()[:8]
    # determinism: the same ledger re-derives the same name
    assert a.save().name == pa.name
    # and the digest distinguishes the ledgers (that is WHY the names do)
    assert a.ledger_sha256() != b.ledger_sha256()


# -- 16. record(): the T08 rider-append face (the T07-judge grammar) --------------
def test_record_appends_an_opaque_rider_via_the_lane_api():
    """``record(nid, event)`` is the ONE sanctioned write face for opaque
    ledger riders (call the lane's API, never hand-edit stores).  A
    lawful rider ``{"directive", "packet_sha256"}`` lands VERBATIM at the
    tail of the row's events — no ``state`` key, the ladder and the
    census untouched, the tamper digest moving with the rider (nothing in
    the ledger is invisible)."""
    r = Roster(plan_id="P16")
    nid = r.issue(step_seq=1, technique="ping_listen", rung=5, digit=4,
                  variant="external-heal", structure="heart")
    r.mark(nid, IN_FLIGHT)

    digest_before = r.ledger_sha256()
    rider = {"directive": "BEGIN", "packet_sha256": "ab" * 32}
    row = r.record(nid, rider)
    # verbatim at the tail, copied (the caller never aliases the ledger):
    assert row["events"][-1] == rider
    assert row["events"][-1] is not rider
    assert r.row(nid)["events"][-1] == rider
    # the ladder holds: state unchanged, subsequence clean, census intact
    assert r.row(nid)["state"] == IN_FLIGHT
    assert r.counts() == {"out": 1, "in": 0}
    transitions = [e["state"] for e in r.row(nid)["events"]
                   if isinstance(e.get("state"), str)
                   and e["state"] in STATE_ORDER]
    assert transitions == [ISSUED, IN_FLIGHT]
    # the digest MOVED with the rider (tamper evidence covers everything)
    assert r.ledger_sha256() != digest_before
    # the digest is stable once written (append-only, no rewrite)
    assert r.ledger_sha256() == r.ledger_sha256()

    # riders interleave legally across the NEXT transition (T07 test 11's
    # alive-path twin): mark forward after a rider, the ladder still walks
    rider2 = {"directive": "HOLD", "packet_sha256": "cd" * 32}
    r.record(nid, rider2)
    r.mark(nid, WORKING)
    events = r.row(nid)["events"]
    transitions = [e["state"] for e in events
                   if isinstance(e.get("state"), str)
                   and e["state"] in STATE_ORDER]
    assert transitions == [ISSUED, IN_FLIGHT, WORKING]
    assert r.row(nid)["state"] == WORKING
    assert r.counts() == {"out": 1, "in": 0}

    # and the rider-bearing ledger roundtrips through the store
    path = r.save()
    r2 = Roster.load(path)
    assert r2.row(nid)["events"] == events
    assert r2.counts() == r.counts()


def test_record_refuses_unknown_nid_and_non_dict_events():
    """Unknown nid → spoken refusal (the ledger names every soul it
    issued); a non-dict event → refused (``R2_NANOID_RIDER_REFUSED`` in
    the str); a rider smuggling a ``state`` key → refused as the ladder
    corruption it is (``R2_NANOID_TRANSITION_REFUSED`` — the load face
    counts state-shaped events, so a state-valued rider would corrupt the
    ladder count).  Refused calls append NOTHING."""
    r = Roster(plan_id="P17")
    nid = r.issue(step_seq=1, technique="ping_listen", rung=5, digit=4,
                  variant="external-heal", structure="heart")
    from phibed.nanoid.roster import (NanoidRefused,
                                      R2_NANOID_RIDER_REFUSED)

    with pytest.raises(KeyError, match="no-such-soul"):
        r.record("no-such-soul", {"directive": "BEGIN"})

    for bad in ("BEGIN", ["BEGIN"], None, 42):
        with pytest.raises(NanoidRefused) as shape:
            r.record(nid, bad)
        assert R2_NANOID_RIDER_REFUSED in str(shape.value)
        assert type(bad).__name__ in str(shape.value)

    with pytest.raises(TransitionRefused) as hijack:
        r.record(nid, {"state": RETURNED, "note": "claim the homelcoming"})
    assert R2_NANOID_TRANSITION_REFUSED in str(hijack.value)

    # nothing landed: the ledger holds exactly the ISSUED event
    assert len(r.row(nid)["events"]) == 1
    assert r.row(nid)["state"] == ISSUED


# ============================================================================
# T09 — LIVE MAP TICKS OVER THE WORKING SWARM (map freshness rides the
# census, DoD Stage 4). The judgment is READ-TIME: the stamp records the
# deed (WHICH map a transition witnessed — T07 capture-once); the flag
# judges that deed against the LIVING map's current tick at READ time.
# No daemon re-stamps, no sleep ever runs: the watchdog's refresh cadence
# enters these tests as injected ``touch`` calls, and every subsequent
# read sees the advanced tick through the living map.
# ============================================================================

_ISSUE_KW = dict(step_seq=1, technique="ping_listen", rung=5, digit=4,
                 variant="external-heal", structure="heart")


def _live_map(tick=None) -> SessionMap:
    """A real SessionMap bound to the wall clock — the T04 now-seam
    pattern: ticks are injected (built with ``tick=now``), staleness
    movements are made by explicit ``touch(<absolute ts>)`` calls, and no
    test ever sleeps."""
    import time
    now = time.time()
    return SessionMap(room=_room_dict(), body=_body_dict(),
                      roster=["operator"], created_ts=now - 60.0,
                      tick=(now if tick is None else float(tick)))


# -- 18. the plan-verbatim WORKING-freshness wall (mandates 1 + 2) ------------
def test_working_row_requires_fresh_map_tick():
    """DoD Stage 4, the owner's words: *the bed knows where every nanoid
    is at every moment*. A WORKING row is FRESH while its latest map
    stamp sits within ``LIVE_BUDGET_S`` (imported = 30.0, never retyped)
    of the LIVING map's current tick, and STALE once the living tick has
    trailed past the budget — flagged on the view (``map_stale_flag is
    True``, spoken ``"stale"``), a flag being DATA that halts nothing.
    Exactly AT the budget the row is still fresh (the strictly-past law,
    the session_map convention). The watchdog's refresh (an injected
    ``touch``) advances the living tick and every subsequent READ sees
    it — the lazy-evaluation equivalence: the stamp records the deed,
    the flag judges it against the living map."""
    sm = _live_map()
    r = Roster(plan_id="T09", map=sm)
    nid = r.issue(**_ISSUE_KW)
    r.mark(nid, IN_FLIGHT)
    r.mark(nid, WORKING)

    # the FRESH path (mandate 2): the stamp's tick IS the living tick
    row = r.row(nid)
    assert row["map_stale_flag"] is False
    assert row["map_freshness"] == "fresh"
    assert r.map_stale_flag(nid) is False

    # the watchdog's refresh cadence, injected (no sleep): the map moves,
    # the row's stamp stays where it was, the READ judges the gap
    stamp_tick = sm.tick
    sm.touch(stamp_tick + 45.0)
    row = r.row(nid)
    assert row["map_stale_flag"] is True            # plan-verbatim shape
    assert row["map_freshness"] == "stale"
    assert r.map_stale_flag(nid) is True
    # the stamp records the DEED: the WORKING event still carries the
    # tick it witnessed — capture-once (T07), never rewritten by the flag
    ev = [e for e in r.row(nid)["events"]
          if e.get("state") == WORKING][-1]
    assert ev["map_tick"] == stamp_tick

    # a worker minted UNDER the refreshed map rides the new tick: fresh
    n2_kw = dict(_ISSUE_KW, step_seq=2)
    n2 = r.issue(**n2_kw)
    r.mark(n2, IN_FLIGHT)
    r.mark(n2, WORKING)
    assert r.row(n2)["map_stale_flag"] is False

    # the budget's EDGE: exactly 30.0s behind is still fresh; a hair
    # past it is stale (strictly-past, the session_map law inherited)
    edge = r.issue(**dict(_ISSUE_KW, step_seq=3))
    r.mark(edge, IN_FLIGHT)
    r.mark(edge, WORKING)
    t_edge = sm.tick
    sm.touch(t_edge + LIVE_BUDGET_S)
    assert r.row(edge)["map_stale_flag"] is False
    sm.touch(t_edge + LIVE_BUDGET_S + 0.5)
    assert r.row(edge)["map_stale_flag"] is True


# -- 19. the OR-branch: the MAP itself reads dead at read time ----------------
def test_map_aged_at_read_flags_every_stamped_row():
    """Even a ZERO-lag witness is stale when the BOUND MAP itself reads
    past the budget at read time (``is_stale()`` — the T04 semantics):
    a dying map makes every stamped row stale, because whatever a row
    witnessed, it witnessed a map that is no longer alive. The ancient
    tick (1700.0 vs the wall epoch, the T07 stamp-test pattern) makes
    the staleness deterministic without a single sleep."""
    sm = SessionMap(room=_room_dict(), body=_body_dict(),
                    roster=["operator"], created_ts=1700.0, tick=1700.0)
    r = Roster(plan_id="T09-AGED", map=sm)
    nid = r.issue(**_ISSUE_KW)
    r.mark(nid, IN_FLIGHT)
    r.mark(nid, WORKING)

    # zero lag: the latest stamp tick IS the map's current tick…
    assert r.row(nid)["events"][-1]["map_tick"] == sm.tick
    # …yet the row reads STALE, because the map itself has aged
    assert r.row(nid)["map_stale_flag"] is True
    assert r.row(nid)["map_freshness"] == "stale"
    assert r.flag_stale_rows() == [nid]
    face = r.census_face()
    assert face["map_state"] == "stale"
    assert "stale" in face["spoken"].lower()


# -- 19b. the duck-map degradation arm: no is_stale face → the lag alone -----
def test_duck_map_without_is_stale_judged_by_lag_alone():
    """The getattr-MISS branch (``map lacks is_stale`` → the tick-lag
    clause judges ALONE, nothing invented): a DUCK map bound with
    ``.tick`` + ``.sha256`` (the T07 capture face) but NO ``is_stale``
    attribute. The row is fresh at zero lag, stale once the living tick
    trails 45 s past its stamp (past the imported 30 s budget — the lag
    clause alone, short-circuiting the absent face), and every JUDGED
    read wobbles NO fact: the ledger digest is byte-stable across
    ``row`` / ``rows`` / ``flag_stale_rows`` / ``census_face``."""
    import types
    duck = types.SimpleNamespace(tick=1000.0, sha256="duck-sha")
    assert not hasattr(duck, "is_stale")        # the arm's precondition
    r = Roster(plan_id="T09-DUCK", map=duck)
    nid = r.issue(**_ISSUE_KW)
    r.mark(nid, IN_FLIGHT)
    r.mark(nid, WORKING)
    assert r.row(nid)["map_stale_flag"] is False    # fresh at zero lag
    assert r.row(nid)["map_freshness"] == "fresh"

    duck.tick = 1045.0                  # the living tick moves (injected)
    assert r.row(nid)["map_stale_flag"] is True     # 45.0 > 30.0: lag alone
    assert r.row(nid)["map_freshness"] == "stale"
    assert r.flag_stale_rows() == [nid]
    stamp_ev = [e for e in r.row(nid)["events"]
                if e.get("state") == WORKING][-1]
    assert stamp_ev["map_tick"] == 1000.0           # the deed, unre-written

    # judged reads never wobble the facts (T07 copy-on-read sanctity)
    digest = r.ledger_sha256()
    r.row(nid); r.rows(); r.flag_stale_rows(); r.census_face()
    assert r.ledger_sha256() == digest
    assert r.counts() == {"out": 1, "in": 0}


# -- 20. the unbound roster: None + SPOKEN, never a silent False --------------
def test_unbound_roster_rows_speak_map_unbound():
    """No map bound → the freshness judgment is ABSENT, and absent is
    SPOKEN (Law 171): ``map_stale_flag`` is ``None`` — never a silent
    False — and the row speaks ``"map-unbound"`` (the exact word the T07
    event stamps use). After a late ``bind_map`` the NEXT transition
    witnesses the bound map, and the LATEST stamp decides the judgment."""
    r = Roster(plan_id="T09-UB")
    nid = r.issue(**_ISSUE_KW)
    r.mark(nid, IN_FLIGHT)
    r.mark(nid, WORKING)

    row = r.row(nid)
    assert row["map_stale_flag"] is None
    assert row["map_freshness"] == "map-unbound"
    assert "map-unbound" in json.dumps(row)   # spoken, grep/receipt-visible
    assert r.map_stale_flag(nid) is None
    assert r.flag_stale_rows() == []          # unjudged is not "stale"

    face = r.census_face()
    assert face["map_state"] == "unbound"
    assert "map-unbound" in face["spoken"]
    assert face["stale"] == []

    # the late binding: the next transition witnesses the map, and the
    # LATEST stamp (RETURNED, freshly bound) decides — judged at last
    r.bind_map(_live_map())
    r.mark(nid, RETURNED)
    assert r.row(nid)["map_stale_flag"] is False
    assert r.row(nid)["map_freshness"] == "fresh"


# -- 21. census_face(): the mixed-state census (mandate 4) ---------------------
def test_census_face_mixed_states_law7_arithmetic_untouched():
    """Two WORKING (one stale, one fresh) + one RETURNED: the face's
    ``stale`` list names exactly the stale witness, ``map_state`` reads
    ``"live"`` (the MAP is young — it is the ROW that fell behind), and
    the Law-7 columns are the ``counts()`` values SPREAD VERBATIM — the
    arithmetic is Law-7-frozen and never recomputed by the face."""
    sm = _live_map()
    r = Roster(plan_id="FACE", map=sm)
    n_stale = r.issue(**_ISSUE_KW)
    r.mark(n_stale, IN_FLIGHT)
    r.mark(n_stale, WORKING)
    sm.touch(sm.tick + 45.0)                    # the watchdog's refresh
    n_fresh = r.issue(**dict(_ISSUE_KW, step_seq=2))
    r.mark(n_fresh, IN_FLIGHT)
    r.mark(n_fresh, WORKING)
    n_home = r.issue(**dict(_ISSUE_KW, step_seq=3))
    for st in (IN_FLIGHT, WORKING, RETURNED):
        r.mark(n_home, st)

    face = r.census_face()
    # Law-7 arithmetic: the face's columns ARE counts(), untouched
    assert face["out"] == r.counts()["out"] == 3
    assert face["in"] == r.counts()["in"] == 1
    # the stale list: exactly the stale witness, in issuance order
    assert face["stale"] == [n_stale]
    assert r.flag_stale_rows() == [n_stale]
    # the MAP is live (freshly refreshed) even while a ROW is stale
    assert face["map_state"] == "live"
    assert isinstance(face["spoken"], str) and face["spoken"]
    # every user-facing row carries the computed judgment
    for row in r.rows():
        assert "map_stale_flag" in row
    assert r.row(n_fresh)["map_stale_flag"] is False
    assert r.row(n_home)["map_stale_flag"] is False


# -- 22. the close receipt gains the map truth ADDITIVELY (mandate 5) --------
def test_census_close_receipt_gains_map_state_additive():
    """``close()`` passes the census-face truth through to the
    ``nanoid-census`` report: ``"map_state"`` and the stale nids
    (``"map_stale"``) ride the SEALED report — additive keys only; every
    legacy key and value survives untouched, so the T05/T05b/T05c/T11
    receipt consumers stay green unchanged. An unbound roster's close
    speaks ``"unbound"`` — the absence is on the receipt, never silent."""
    sm = _live_map()
    seals = []

    def sealer(report):
        seals.append(report)
        return {"seq": 1, "hash": "stubbed", "report": report}

    r = Roster(plan_id="CLOSE", map=sm)
    nid = r.issue(**_ISSUE_KW)
    for st in (IN_FLIGHT, WORKING, RETURNED):
        r.mark(nid, st)
    sm.touch(sm.tick + 45.0)       # the homelcoming's stamp now trails

    out = r.close(receipt_sealer=sealer)
    assert out["balanced"] is True
    assert out["counts"] == {"out": 1, "in": 1}
    rep = out["report"]
    # the additive keys, on BOTH the returned frame and the sealed one
    assert rep["map_state"] == "live"
    assert rep["map_stale"] == [nid]
    assert seals[0]["map_state"] == "live"
    assert seals[0]["map_stale"] == [nid]
    # ADDITIVE PROOF: the legacy receipt grammar survives verbatim
    for key in ("kind", "provenance", "model", "plan_id", "counts",
                "balanced", "n_rows", "ledger_sha256", "law"):
        assert key in rep
    assert rep["kind"] == "nanoid-census"
    assert rep["plan_id"] == "CLOSE"
    assert rep["balanced"] is True
    assert rep["n_rows"] == 1
    assert len(rep["ledger_sha256"]) == 64

    # the unbound close: the map truth is SPOKEN absent, not silently gone
    u = Roster(plan_id="CLOSE-U")
    uid = u.issue(**dict(_ISSUE_KW, step_seq=1))
    for st in (IN_FLIGHT, WORKING, RETURNED):
        u.mark(uid, st)
    out_u = u.close()
    assert out_u["report"]["map_state"] == "unbound"
    assert out_u["report"]["map_stale"] == []


# -- 23. the issued-not-marked row is judged from its ISSUE stamp (mandate 6) --
def test_issued_not_marked_row_judged_from_issue_stamp():
    """A row still ISSUED (never marked) is judged by the SAME rule from
    its ISSUE event's stamp — issuance witnesses the map too (T07 stamped
    it there on purpose): fresh under the living tick it saw, stale once
    the living tick trails past the budget, with NO mark ever landing."""
    sm = _live_map()
    r = Roster(plan_id="T09-ISS", map=sm)
    nid = r.issue(**_ISSUE_KW)
    assert r.row(nid)["state"] == ISSUED
    assert r.row(nid)["map_stale_flag"] is False

    sm.touch(sm.tick + 60.0)
    assert r.row(nid)["map_stale_flag"] is True
    # and NO mark happened: the judgment rode the issue stamp alone
    assert [e["state"] for e in r.row(nid)["events"]] == [ISSUED]


# -- 24. the flag is a VIEW: the append-only ledger stands inviolate ----------
def test_flag_is_view_ledger_append_only_inviolate():
    """Flags/judgments/faces READ the ledger and the map; they mutate
    NOTHING: the digest, the events, the states, the counts — all
    identical before and after every judging face (the T07 copy-on-read
    sanctity, and the refusal wall stays where T04/T06 put it)."""
    sm = _live_map()
    r = Roster(plan_id="VIEW", map=sm)
    nid = r.issue(**_ISSUE_KW)
    r.mark(nid, IN_FLIGHT)
    r.mark(nid, WORKING)
    sm.touch(sm.tick + 31.0)       # guarantee a NON-trivial judgment exists

    digest_before = r.ledger_sha256()
    rows_before = r.rows()
    events_before = r.row(nid)["events"]

    r.map_stale_flag(nid)
    r.flag_stale_rows()
    r.census_face()
    r.row(nid)
    r.rows()

    assert r.ledger_sha256() == digest_before
    assert r.rows() == rows_before
    assert r.row(nid)["events"] == events_before
    assert r.row(nid)["state"] == WORKING
    assert r.counts() == {"out": 1, "in": 0}
    assert r.census_balanced() is False     # the Law-7 truth, unmoved
